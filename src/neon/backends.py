"""Pluggable Gemini 4 Neon backends: Interactions API, Decisions API, CLI, Antigravity, and operator."""

from __future__ import annotations

import base64
import hashlib
import json
import re
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from neon.charter import NEON_SYSTEM_CHARTER
from neon.models import (
    PLAN_FILE,
    SCENE_FILE,
    NeonPlan,
    ToolEvent,
    VisualAuditCriterion,
    VisualAuditReport,
)
from neon.settings import (
    default_decision_model,
    default_max_output_tokens,
    default_model,
    default_service_tier,
    default_thinking_level,
    has_gemini_api_cli,
    redact_secret,
    resolve_api_key,
)
from neon.tools import check_scene, verify_math

_MAX_TOOL_ROUNDS = 8
_SERVER_TOOL_TYPES = {"code_execution", "google_search", "url_context"}


class NeonBackendError(RuntimeError):
    """Raised when a Gemini 4 Neon backend cannot complete a turn."""


@dataclass
class GenerationResult:
    plan: NeonPlan
    source: str
    tool_events: list[ToolEvent] = field(default_factory=list)
    backend_name: str = "operator"
    interaction_id: str | None = None
    interaction_ids: list[str] = field(default_factory=list)
    thought_summaries: list[str] = field(default_factory=list)
    usage: dict[str, Any] = field(default_factory=dict)


def _extract_json_block(text: str) -> dict[str, Any]:
    raw = text.strip()
    if raw.startswith("{"):
        return json.loads(raw)
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, flags=re.DOTALL)
    if fenced:
        try:
            return json.loads(fenced.group(1))
        except json.JSONDecodeError:
            pass
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end > start:
        return json.loads(raw[start : end + 1])
    raise ValueError("no JSON object found in model output")


def _extract_python_block(text: str) -> str:
    fenced = re.search(r"```python\s*(.*?)```", text, flags=re.DOTALL)
    if fenced:
        return fenced.group(1).strip() + "\n"
    return text.strip() + "\n"


def _build_user_prompt(prompt: str, slug: str | None) -> str:
    schema_hint = json.dumps(NeonPlan.model_json_schema(), indent=2)
    slug_line = f"Preferred slug: {slug}\n" if slug else ""
    return (
        f"Topic / Production Request:\n{prompt}\n\n"
        f"{slug_line}"
        "Use `verify_math` to verify all key numerical constants and `check_scene` "
        "to validate your Manim ThreeDScene before returning your final JSON object "
        "with top-level keys `plan` (matching the schema below) and `source` (the "
        "complete neon_scene.py Python code).\n\n"
        f"NeonPlan JSON schema:\n{schema_hint}\n"
    )


def _response_payload_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "plan": NeonPlan.model_json_schema(),
            "source": {"type": "string", "minLength": 1},
        },
        "required": ["plan", "source"],
    }


def _neon_function_declarations() -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "name": "verify_math",
            "description": (
                "Safely evaluate a real or complex mathematical expression using "
                "math, cmath, and numpy to verify constants, zeros, and geometry."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Python mathematical expression to evaluate.",
                    }
                },
                "required": ["expression"],
            },
        },
        {
            "type": "function",
            "name": "check_scene",
            "description": (
                "Statically validate Manim ThreeDScene Python source for syntax, "
                "banned imports/calls, 3D camera discipline, and HUD safety."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Complete neon_scene.py Python source.",
                    }
                },
                "required": ["source"],
            },
        },
    ]


def _attr_or_key(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _extract_interaction_details(
    interaction: Any,
) -> tuple[list[Any], list[str], str, dict[str, Any]]:
    """Return ``(function_calls, thought_summaries, output_text, usage_dict)``."""
    steps = _attr_or_key(interaction, "steps") or []
    function_calls: list[Any] = []
    thought_summaries: list[str] = []
    text_parts: list[str] = []

    for step in steps:
        stype = _attr_or_key(step, "type")
        if stype == "function_call":
            function_calls.append(step)
        elif stype == "thought":
            summary = _attr_or_key(step, "summary")
            if isinstance(summary, str) and summary.strip():
                thought_summaries.append(summary.strip())
            elif isinstance(summary, list):
                for part in summary:
                    t = _attr_or_key(part, "text")
                    if isinstance(t, str) and t.strip():
                        thought_summaries.append(t.strip())
        elif stype == "model_output":
            for part in _attr_or_key(step, "content") or []:
                if _attr_or_key(part, "type") == "text":
                    t = _attr_or_key(part, "text", "")
                    if t:
                        text_parts.append(t)

    output_text = "".join(text_parts)
    if not output_text:
        direct = _attr_or_key(interaction, "output_text")
        if isinstance(direct, str):
            output_text = direct

    usage_obj = _attr_or_key(interaction, "usage")
    usage_dict: dict[str, Any] = {}
    if isinstance(usage_obj, dict):
        usage_dict = dict(usage_obj)
    elif usage_obj is not None:
        for key in (
            "total_input_tokens",
            "total_output_tokens",
            "total_thought_tokens",
            "total_tokens",
        ):
            val = getattr(usage_obj, key, None)
            if val is not None:
                usage_dict[key] = val

    return function_calls, thought_summaries, output_text, usage_dict


def _execute_local_tool(name: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], ToolEvent]:
    if name == "verify_math":
        expr = str(arguments.get("expression", ""))
        out = verify_math(expr)
        ev = ToolEvent(
            tool="verify_math",
            ok=bool(out.get("ok")),
            input={"expression": expr},
            output=out,
        )
        return out, ev
    if name == "check_scene":
        src = str(arguments.get("source", ""))
        out = check_scene(src)
        ev = ToolEvent(
            tool="check_scene",
            ok=bool(out.get("passed")),
            input={"line_count": len(src.splitlines())},
            output=out,
        )
        return out, ev
    out = {"ok": False, "error": f"unknown tool: {name}"}
    ev = ToolEvent(tool=name, ok=False, input=dict(arguments), output=out)
    return out, ev


def _consume_interaction_stream(
    stream_iter: Any,
    *,
    progress: Callable[[str], None] | None = None,
) -> Any:
    """Consume an Interactions SSE stream and return the final Interaction object."""
    final_interaction = None
    for event in stream_iter:
        etype = _attr_or_key(event, "event_type")
        if etype == "step.delta" and progress is not None:
            delta = _attr_or_key(event, "delta")
            dtype = _attr_or_key(delta, "type")
            if dtype == "thought_summary":
                summary_text = _attr_or_key(delta, "text", "")
                if summary_text:
                    progress(f"  [neon:thought] {summary_text.strip()}")
        elif etype == "interaction.completed":
            final_interaction = _attr_or_key(event, "interaction")
    if final_interaction is None:
        raise NeonBackendError("streaming interaction ended without interaction.completed event")
    return final_interaction


def _encode_image_part(image_path: Path) -> dict[str, Any]:
    raw = Path(image_path).read_bytes()
    suffix = Path(image_path).suffix.lower()
    mime_type = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
    return {
        "type": "image",
        "data": base64.b64encode(raw).decode("ascii"),
        "mime_type": mime_type,
    }


def _answer_field(answer: Any, key: str, default: Any = None) -> Any:
    if isinstance(answer, dict):
        return answer.get(key, default)
    return getattr(answer, key, default)


class GenAINeonBackend:
    """Native google-genai (>=3.5.0) Interactions & Decisions API backend for gemini-4-neon."""

    name = "genai"

    def __init__(
        self,
        *,
        model: str | None = None,
        thinking_level: str | None = None,
        max_output_tokens: int | None = None,
        service_tier: str | None = None,
        stream: bool = False,
        background: bool = False,
        server_tools: tuple[str, ...] | list[str] = (),
        decision_model: str | None = None,
        api_key: str | None = None,
        client_factory: Callable[..., Any] | None = None,
        progress: Callable[[str], None] | None = None,
        poll_interval_seconds: float = 2.0,
    ):
        self.model = model or default_model()
        self.thinking_level = thinking_level or default_thinking_level()
        self.max_output_tokens = max(
            32768,
            max_output_tokens if max_output_tokens is not None else default_max_output_tokens(),
        )
        self.service_tier = service_tier or default_service_tier()
        self.stream = stream
        self.background = background or (self.max_output_tokens > 65536)
        self.server_tools = tuple(t for t in server_tools if t in _SERVER_TOOL_TYPES)
        self.decision_model = decision_model or default_decision_model()
        resolved_key, key_source = resolve_api_key(api_key)
        self.api_key = resolved_key
        self.key_source = key_source
        self._client_factory = client_factory
        self._progress = progress
        self._poll_interval = poll_interval_seconds

    def _build_client(self, *, api_version: str | None = None) -> Any:
        if self._client_factory is not None:
            return self._client_factory(api_key=self.api_key, api_version=api_version)
        if not self.api_key:
            raise NeonBackendError("GEMINI_API_KEY is not set")
        try:
            from google import genai
        except ImportError as exc:
            raise NeonBackendError("google-genai >= 3.5.0 is not installed") from exc

        kwargs: dict[str, Any] = {"api_key": self.api_key}
        if api_version:
            kwargs["http_options"] = {"api_version": api_version}
        elif self.background:
            kwargs["http_options"] = {"timeout": 1_200_000}
        return genai.Client(**kwargs)

    def _generation_config(self, *, thinking_level: str | None = None) -> dict[str, Any]:
        return {
            "thinking_level": thinking_level or self.thinking_level,
            "thinking_summaries": "auto",
            "max_output_tokens": self.max_output_tokens,
        }

    def _tools_payload(self) -> list[dict[str, Any]]:
        tools = _neon_function_declarations()
        for tool_type in self.server_tools:
            tools.append({"type": tool_type})
        return tools

    def _poll_if_background(self, client: Any, interaction: Any) -> Any:
        status = _attr_or_key(interaction, "status")
        while status in ("in_progress", "queued"):
            if self._poll_interval > 0:
                time.sleep(self._poll_interval)
            interaction = client.interactions.get(_attr_or_key(interaction, "id"))
            status = _attr_or_key(interaction, "status")
        if status == "failed":
            err = _attr_or_key(interaction, "errors") or _attr_or_key(interaction, "error")
            raise NeonBackendError(f"interaction failed: {err}")
        return interaction

    def _create_interaction(
        self,
        client: Any,
        *,
        user_input: Any,
        system_instruction: str,
        tools: list[dict[str, Any]] | None = None,
        previous_interaction_id: str | None = None,
        response_format: dict[str, Any] | None = None,
        thinking_level: str | None = None,
    ) -> Any:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "input": user_input,
            "system_instruction": system_instruction,
            "generation_config": self._generation_config(thinking_level=thinking_level),
            "service_tier": self.service_tier,
        }
        if tools:
            kwargs["tools"] = tools
        if previous_interaction_id:
            kwargs["previous_interaction_id"] = previous_interaction_id
        if response_format is not None:
            kwargs["response_format"] = response_format
        if self.background:
            kwargs["background"] = True
        elif self.stream:
            kwargs["stream"] = True

        resp = client.interactions.create(**kwargs)
        if self.stream and not self.background:
            return _consume_interaction_stream(resp, progress=self._progress)
        return self._poll_if_background(client, resp)

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        try:
            client = self._build_client()
            tools = self._tools_payload()
            events: list[ToolEvent] = []
            interaction_ids: list[str] = []
            thought_summaries: list[str] = []
            usage: dict[str, Any] = {}

            interaction = self._create_interaction(
                client,
                user_input=_build_user_prompt(prompt, slug),
                system_instruction=NEON_SYSTEM_CHARTER,
                tools=tools,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": _response_payload_schema(),
                },
            )
            iid = _attr_or_key(interaction, "id")
            if iid:
                interaction_ids.append(str(iid))

            for _ in range(_MAX_TOOL_ROUNDS):
                calls, thoughts, output_text, turn_usage = _extract_interaction_details(interaction)
                thought_summaries.extend(thoughts)
                if turn_usage:
                    usage = turn_usage

                if not calls:
                    payload = _extract_json_block(output_text)
                    plan = NeonPlan.model_validate(payload["plan"])
                    source = str(payload["source"])
                    return GenerationResult(
                        plan=plan,
                        source=source,
                        tool_events=events,
                        backend_name=self.name,
                        interaction_id=interaction_ids[-1] if interaction_ids else None,
                        interaction_ids=interaction_ids,
                        thought_summaries=thought_summaries,
                        usage=usage,
                    )

                function_results: list[dict[str, Any]] = []
                for call in calls:
                    name = str(_attr_or_key(call, "name", ""))
                    call_id = str(_attr_or_key(call, "id", ""))
                    args = _attr_or_key(call, "arguments") or {}
                    if isinstance(args, str):
                        args = json.loads(args)
                    result_obj, ev = _execute_local_tool(name, dict(args))
                    events.append(ev)
                    function_results.append(
                        {
                            "type": "function_result",
                            "name": name,
                            "call_id": call_id,
                            "result": json.dumps(result_obj),
                            "is_error": not ev.ok,
                        }
                    )

                interaction = self._create_interaction(
                    client,
                    user_input=function_results,
                    system_instruction=NEON_SYSTEM_CHARTER,
                    tools=tools,
                    previous_interaction_id=str(iid) if iid else None,
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": _response_payload_schema(),
                    },
                )
                iid = _attr_or_key(interaction, "id")
                if iid:
                    interaction_ids.append(str(iid))

            raise NeonBackendError(f"exceeded max tool rounds ({_MAX_TOOL_ROUNDS}) without final JSON payload")
        except NeonBackendError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise NeonBackendError(redact_secret(str(exc), self.api_key)) from exc

    def repair(
        self,
        source: str,
        errors: list[str],
        *,
        previous_interaction_id: str | None = None,
        render_log_tail: str | None = None,
    ) -> tuple[str, list[ToolEvent], str | None]:
        try:
            client = self._build_client()
            events: list[ToolEvent] = []
            repair_prompt = (
                "Repair this Manim ThreeDScene so it passes check_scene and renders cleanly. "
                "Return ONLY the complete repaired Python file inside a ```python block.\n\n"
                "ERRORS:\n"
                + "\n".join(f"- {e}" for e in errors)
                + (f"\n\nRENDER LOG TAIL:\n{render_log_tail}" if render_log_tail else "")
                + "\n\nCURRENT SOURCE:\n```python\n"
                + source
                + "\n```"
            )
            interaction = self._create_interaction(
                client,
                user_input=repair_prompt,
                system_instruction=NEON_SYSTEM_CHARTER,
                tools=self._tools_payload(),
                previous_interaction_id=previous_interaction_id,
                thinking_level="high" if self.thinking_level == "xhigh" else self.thinking_level,
            )
            _, _, output_text, _ = _extract_interaction_details(interaction)
            repaired = _extract_python_block(output_text)
            check = check_scene(repaired)
            events.append(
                ToolEvent(
                    tool="check_scene",
                    ok=bool(check.get("passed")),
                    input={"repair": True, "previous_interaction_id": previous_interaction_id},
                    output=check,
                )
            )
            iid = _attr_or_key(interaction, "id")
            return repaired, events, str(iid) if iid else None
        except NeonBackendError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise NeonBackendError(redact_secret(str(exc), self.api_key)) from exc

    def audit_visuals(self, contact_sheet_path: Path, plan: NeonPlan) -> VisualAuditReport:
        """Score a rendered contact sheet using Gemini Decisions API (v1beta, 0 output tokens)."""
        sheet = Path(contact_sheet_path)
        if not sheet.is_file():
            raise NeonBackendError(f"contact sheet does not exist: {sheet}")
        sheet_sha256 = hashlib.sha256(sheet.read_bytes()).hexdigest()

        try:
            client = self._build_client(api_version="v1beta")
            formula_summary = ", ".join(plan.key_formulas[:6]) or "none listed"
            context_block = (
                f"Title: {plan.title}\n"
                f"Core thesis: {plan.core_thesis}\n"
                f"Key formulas: {formula_summary}\n"
                f"Acts: {len(plan.acts)}"
            )
            result = client.decisions.create(
                model=self.decision_model,
                input=[
                    _encode_image_part(sheet),
                    {"type": "text", "text": context_block},
                ],
                questions={
                    "framing": {
                        "type": "score",
                        "instructions": "Rate framing and margin discipline across the contact sheet.",
                        "criteria": [
                            "Severe off-frame clipping or cut-off formulas/objects",
                            "Minor edge clipping or cramped borders",
                            "Balanced framing with clean margins",
                            "Crisp studio composition with generous safe margins",
                        ],
                    },
                    "legibility": {
                        "type": "score",
                        "instructions": "Rate typography, contrast, and formula readability.",
                        "criteria": [
                            "Illegible, tiny, or overlapping text",
                            "Partially readable but crowded or low contrast",
                            "Readable captions and formulas",
                            "High-contrast, sharp, well-paced HUD and LaTeX",
                        ],
                    },
                    "focus": {
                        "type": "score",
                        "instructions": "Rate 3D camera choreography and visual focus progression.",
                        "criteria": [
                            "Static or misplaced camera missing active geometry",
                            "Limited camera variation across frames",
                            "Clear 3D camera progression highlighting key structures",
                            "Cinematic 3D camera choreography guiding attention seamlessly",
                        ],
                    },
                    "crowding_detected": {
                        "type": "noul",
                        "instructions": "Is there overlapping text or excessive simultaneous clutter in any frame?",
                    },
                    "math_preserved": {
                        "type": "noul",
                        "instructions": "Do the rendered frames visibly communicate the listed mathematical concepts and formulas?",
                    },
                },
            )
        except Exception as exc:  # noqa: BLE001
            raise NeonBackendError(redact_secret(str(exc), self.api_key)) from exc

        answers = _attr_or_key(result, "answers") or {}

        def _norm_score(key: str) -> tuple[float, VisualAuditCriterion]:
            ans = _answer_field(answers, key, {})
            raw_score = float(_answer_field(ans, "score", 0.0) or 0.0)
            norm = max(0.0, min(1.0, raw_score / 3.0))
            conf = float(_answer_field(ans, "confidence", 0.0) or 0.0)
            probs = _answer_field(ans, "probabilities")
            crit = VisualAuditCriterion(
                name=key,
                kind="score",
                score=round(norm, 4),
                confidence=round(conf, 4),
                value=_answer_field(ans, "value"),
                probabilities=probs,
            )
            return norm, crit

        def _noul(key: str, default_prob: float) -> tuple[float, VisualAuditCriterion]:
            ans = _answer_field(answers, key, {})
            prob = float(_answer_field(ans, "noul", default_prob) or default_prob)
            prob = max(0.0, min(1.0, prob))
            conf = float(_answer_field(ans, "confidence", 0.0) or 0.0)
            crit = VisualAuditCriterion(
                name=key,
                kind="noul",
                score=round(prob, 4),
                confidence=round(conf, 4),
                value=prob >= 0.5,
            )
            return prob, crit

        framing_s, c_framing = _norm_score("framing")
        legibility_s, c_leg = _norm_score("legibility")
        focus_s, c_focus = _norm_score("focus")
        crowd_p, c_crowd = _noul("crowding_detected", 0.5)
        math_p, c_math = _noul("math_preserved", 0.5)

        composite = max(
            0.0,
            min(
                1.0,
                0.30 * framing_s
                + 0.30 * legibility_s
                + 0.25 * focus_s
                + 0.15 * (1.0 - crowd_p),
            ),
        )
        return VisualAuditReport(
            model=self.decision_model,
            contact_sheet_sha256=sheet_sha256,
            framing_score=round(framing_s, 4),
            legibility_score=round(legibility_s, 4),
            focus_score=round(focus_s, 4),
            crowding_probability=round(crowd_p, 4),
            math_preserved_probability=round(math_p, 4),
            composite_score=round(composite, 4),
            criteria=[c_framing, c_leg, c_focus, c_crowd, c_math],
        )


class AntigravityNeonBackend:
    """Managed Antigravity agent backend (`v1beta`, `antigravity-preview-09-2026`) on Gemini 4 Neon."""

    name = "antigravity"

    def __init__(
        self,
        *,
        model: str | None = None,
        agent: str = "antigravity-preview-09-2026",
        api_key: str | None = None,
        client_factory: Callable[..., Any] | None = None,
    ):
        self.model = model or default_model()
        self.agent = agent
        resolved_key, _ = resolve_api_key(api_key)
        self.api_key = resolved_key
        self._client_factory = client_factory

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        try:
            if self._client_factory is not None:
                client = self._client_factory(api_key=self.api_key, api_version="v1beta")
            else:
                if not self.api_key:
                    raise NeonBackendError("GEMINI_API_KEY is not set")
                from google import genai

                client = genai.Client(
                    api_key=self.api_key,
                    http_options={"api_version": "v1beta"},
                )
            interaction = client.interactions.create(
                agent=self.agent,
                agent_config={"type": "antigravity", "model": self.model},
                input=_build_user_prompt(prompt, slug),
                system_instruction=NEON_SYSTEM_CHARTER,
                environment="remote",
            )
            _, thoughts, output_text, usage = _extract_interaction_details(interaction)
            payload = _extract_json_block(output_text)
            plan = NeonPlan.model_validate(payload["plan"])
            source = str(payload["source"])
            events = GeminiApiCliBackend._replay_tools(plan, source)
            iid = _attr_or_key(interaction, "id")
            return GenerationResult(
                plan=plan,
                source=source,
                tool_events=events,
                backend_name=self.name,
                interaction_id=str(iid) if iid else None,
                interaction_ids=[str(iid)] if iid else [],
                thought_summaries=thoughts,
                usage=usage,
            )
        except NeonBackendError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise NeonBackendError(redact_secret(str(exc), self.api_key)) from exc


class GeminiApiCliBackend:
    """Shells out to the official `gemini-api` CLI targeting `gemini-4-neon`."""

    name = "gemini-api"

    def __init__(
        self,
        *,
        model: str | None = None,
        thinking_level: str | None = None,
        max_output_tokens: int | None = None,
    ):
        self.model = model or default_model()
        self.thinking_level = thinking_level or default_thinking_level()
        self.max_output_tokens = max(
            32768,
            max_output_tokens if max_output_tokens is not None else default_max_output_tokens(),
        )

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        if not has_gemini_api_cli():
            raise NeonBackendError("`gemini-api` CLI is not installed on PATH")
        user_prompt = _build_user_prompt(prompt, slug)
        body = {
            "generation_config": {
                "thinking_level": self.thinking_level,
                "thinking_summaries": "auto",
                "max_output_tokens": self.max_output_tokens,
            },
            "response_format": {
                "type": "text",
                "mime_type": "application/json",
                "schema": _response_payload_schema(),
            },
        }
        proc = subprocess.run(
            [
                "gemini-api",
                "generate",
                "-m",
                self.model,
                "--system",
                NEON_SYSTEM_CHARTER,
                "--body",
                json.dumps(body),
                "--stream=false",
                "-o",
                "json",
                "--stdin",
            ],
            input=user_prompt,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise NeonBackendError(f"gemini-api failed (exit {proc.returncode}): {proc.stderr[:300]}")
        data = json.loads(proc.stdout)
        interaction_id = data.get("id")
        chunks: list[str] = []
        for step in data.get("steps", []):
            if step.get("type") == "model_output":
                for part in step.get("content", []):
                    if part.get("type") == "text":
                        chunks.append(part.get("text", ""))
        payload = _extract_json_block("\n".join(chunks))
        plan = NeonPlan.model_validate(payload["plan"])
        source = str(payload["source"])
        events = self._replay_tools(plan, source)
        return GenerationResult(
            plan=plan,
            source=source,
            tool_events=events,
            backend_name=self.name,
            interaction_id=interaction_id,
            interaction_ids=[interaction_id] if interaction_id else [],
        )

    def repair(
        self,
        source: str,
        errors: list[str],
        *,
        previous_interaction_id: str | None = None,
        render_log_tail: str | None = None,
    ) -> tuple[str, list[ToolEvent], str | None]:
        if not has_gemini_api_cli():
            raise NeonBackendError("`gemini-api` CLI is not installed on PATH")
        cmd = [
            "gemini-api",
            "generate",
            "-m",
            self.model,
            "--system",
            NEON_SYSTEM_CHARTER,
            "--body",
            json.dumps(
                {
                    "generation_config": {
                        "thinking_level": self.thinking_level,
                        "max_output_tokens": self.max_output_tokens,
                    }
                }
            ),
            "--stream=false",
            "-o",
            "json",
            "--stdin",
        ]
        if previous_interaction_id:
            cmd.extend(["--previous-interaction-id", previous_interaction_id])
        repair_prompt = (
            "Repair this Manim ThreeDScene so it passes check_scene and renders cleanly. "
            "Return ONLY the complete repaired Python file inside a ```python block.\n\n"
            "ERRORS:\n"
            + "\n".join(f"- {e}" for e in errors)
            + (f"\n\nRENDER LOG TAIL:\n{render_log_tail}" if render_log_tail else "")
            + "\n\nCURRENT SOURCE:\n```python\n"
            + source
            + "\n```"
        )
        proc = subprocess.run(cmd, input=repair_prompt, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            raise NeonBackendError(f"gemini-api repair failed (exit {proc.returncode}): {proc.stderr[:300]}")
        data = json.loads(proc.stdout)
        chunks: list[str] = []
        for step in data.get("steps", []):
            if step.get("type") == "model_output":
                for part in step.get("content", []):
                    if part.get("type") == "text":
                        chunks.append(part.get("text", ""))
        repaired = _extract_python_block("\n".join(chunks))
        check = check_scene(repaired)
        ev = ToolEvent(tool="check_scene", ok=bool(check.get("passed")), input={"repair": True}, output=check)
        iid = data.get("id")
        return repaired, [ev], str(iid) if iid else None

    @staticmethod
    def _replay_tools(plan: NeonPlan, source: str) -> list[ToolEvent]:
        events: list[ToolEvent] = []
        for chk in plan.math_checks:
            out = verify_math(chk.expression)
            events.append(
                ToolEvent(
                    tool="verify_math",
                    ok=bool(out.get("ok")),
                    input={"label": chk.label, "expression": chk.expression},
                    output=out,
                )
            )
        sc = check_scene(source)
        events.append(
            ToolEvent(
                tool="check_scene",
                ok=bool(sc.get("passed")),
                input={"line_count": len(source.splitlines())},
                output=sc,
            )
        )
        return events


class OperatorNeonBackend:
    """Session-driven Gemini 4 Neon operator backend.

    Consumes ``01_neon_plan.json`` and ``neon_scene.py`` from a workspace directory
    authored by an active Gemini 4 Neon session, replays every ``verify_math``
    and ``check_scene`` tool call live, and feeds the validated artifacts directly
    into Manim rendering, visual auditing, RL export, and showcase publishing.
    """

    name = "operator"

    def __init__(self, workspace: Path):
        self.workspace = Path(workspace).resolve()

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        self.workspace.mkdir(parents=True, exist_ok=True)
        plan_path = self.workspace / PLAN_FILE
        scene_path = self.workspace / SCENE_FILE
        if not plan_path.is_file() or not scene_path.is_file():
            next_prompt = self.workspace / "NEXT_PROMPT.txt"
            next_prompt.write_text(
                "SYSTEM CHARTER:\n" + NEON_SYSTEM_CHARTER + "\n\nUSER PROMPT:\n" + _build_user_prompt(prompt, slug),
                encoding="utf-8",
            )
            raise NeonBackendError(
                f"operator workspace needs {PLAN_FILE} and {SCENE_FILE}; wrote prompt to {next_prompt}"
            )

        plan = NeonPlan.model_validate(json.loads(plan_path.read_text(encoding="utf-8")))
        source = scene_path.read_text(encoding="utf-8")
        events = GeminiApiCliBackend._replay_tools(plan, source)
        return GenerationResult(plan=plan, source=source, tool_events=events, backend_name=self.name)


def select_backend(
    backend: str,
    *,
    model: str,
    thinking_level: str = "high",
    max_output_tokens: int = 65536,
    service_tier: str = "standard",
    stream: bool = False,
    background: bool = False,
    server_tools: tuple[str, ...] | list[str] = (),
    thinking_budget: int | None = None,  # legacy keyword accepted & ignored when thinking_level set
    workspace: Path | None = None,
    progress: Callable[[str], None] | None = None,
) -> GenAINeonBackend | GeminiApiCliBackend | AntigravityNeonBackend | OperatorNeonBackend:
    del thinking_budget
    if backend == "operator":
        if workspace is None:
            raise NeonBackendError("--workspace is required when --backend operator is selected")
        return OperatorNeonBackend(workspace)
    if backend == "antigravity":
        return AntigravityNeonBackend(model=model)
    if backend == "gemini-api":
        return GeminiApiCliBackend(
            model=model,
            thinking_level=thinking_level,
            max_output_tokens=max_output_tokens,
        )
    if backend == "genai":
        return GenAINeonBackend(
            model=model,
            thinking_level=thinking_level,
            max_output_tokens=max_output_tokens,
            service_tier=service_tier,
            stream=stream,
            background=background,
            server_tools=server_tools,
            progress=progress,
        )
    # auto resolution: operator workspace if supplied -> google-genai SDK -> gemini-api CLI
    if workspace is not None:
        return OperatorNeonBackend(workspace)
    key, _ = resolve_api_key()
    if key:
        return GenAINeonBackend(
            model=model,
            thinking_level=thinking_level,
            max_output_tokens=max_output_tokens,
            service_tier=service_tier,
            stream=stream,
            background=background,
            server_tools=server_tools,
            progress=progress,
        )
    if has_gemini_api_cli():
        return GeminiApiCliBackend(
            model=model,
            thinking_level=thinking_level,
            max_output_tokens=max_output_tokens,
        )
    raise NeonBackendError(
        "no Neon backend available: pass --workspace <dir> for operator mode, "
        "set GEMINI_API_KEY for google-genai, or install `gemini-api`"
    )
