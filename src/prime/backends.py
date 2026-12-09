"""Pluggable Prime Intellect Model Factory backends (`src/prime/backends.py`).

Supports:
  1. `PrimeInferenceBackend`: OpenAI-compatible `https://api.pinference.ai/api/v1/chat/completions`
     with tool calling (`verify_math`, `check_scene`), Model Factory RL checkpoint routing
     (`<base_model>:<adapter_id>` or `servedModelAlias`), stateful repair, and
     `POST /v1/evaluations` text-observation evaluation (`typesafe-ai/jev`).
  2. `PrimeCliBackend`: shells out to `prime --plain inference chat` / `evaluate`.
  3. `OperatorPrimeBackend`: consumes `01_prime_plan.json` + `prime_scene.py` from a workspace.
  4. `OfflinePrimeBackend`: zero-network rehearsal backend for testing & CI.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

from prime import DEFAULT_EVAL_MODEL, DEFAULT_MODEL
from prime.charter import PRIME_SYSTEM_CHARTER
from prime.models import (
    PLAN_FILE,
    SCENE_FILE,
    PrimeEvalAnswer,
    PrimeEvalReport,
    PrimePlan,
    ToolEvent,
)
from prime.settings import (
    default_inference_url,
    has_prime_cli,
    resolve_prime_api_key,
    resolve_team_id,
)
from prime.tools import check_scene, verify_math

_MAX_TOOL_ROUNDS = 6


class PrimeBackendError(RuntimeError):
    """Raised when a Prime Inference or CLI call fails."""


@dataclass
class GenerationResult:
    plan: PrimePlan
    source: str
    tool_events: list[ToolEvent] = field(default_factory=list)
    backend_name: str = "operator"
    usage: dict[str, Any] = field(default_factory=dict)
    messages: list[dict[str, Any]] = field(default_factory=list)
    calls: list[dict[str, Any]] = field(default_factory=list)


def _tool_schemas() -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": "verify_math",
                "description": "Evaluate a real or complex mathematical expression safely using math/cmath/numpy.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Python/NumPy expression such as 'round(-8 * sqrt(2) * pi, 5)'.",
                        }
                    },
                    "required": ["expression"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "check_scene",
                "description": "Statically validate a Manim ThreeDScene Python source file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source": {
                            "type": "string",
                            "description": "Complete Python source code for prime_scene.py.",
                        }
                    },
                    "required": ["source"],
                },
            },
        },
    ]


def _strip_code_fence(text: str) -> str:
    raw = str(text or "").strip()
    m = re.match(r"^```[a-zA-Z0-9_-]*\s*\n(.*?)\n?```\s*$", raw, flags=re.DOTALL)
    return m.group(1).strip() if m else raw


def _extract_json_block(text: str) -> dict[str, Any]:
    raw = str(text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, flags=re.DOTALL)
    candidate = fenced.group(1) if fenced else raw
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise PrimeBackendError("model response did not contain a JSON object with {plan, source}")
    try:
        return json.loads(candidate[start : end + 1])
    except json.JSONDecodeError as exc:
        raise PrimeBackendError(f"invalid JSON object in model response: {exc}") from exc


def _extract_plan_and_source(text: str) -> dict[str, Any]:
    """Parse either dual-tag `<plan>...</plan><manim_code>...</manim_code>` or legacy `{plan, source}` JSON."""
    raw = str(text or "").strip()
    plan_match = re.search(r"<plan>\s*(.*?)\s*</plan>", raw, flags=re.DOTALL | re.IGNORECASE)
    code_match = re.search(r"<manim_code>\s*(.*?)\s*</manim_code>", raw, flags=re.DOTALL | re.IGNORECASE)

    if plan_match:
        plan_obj = _extract_json_block(plan_match.group(1))
        if code_match:
            source = _strip_code_fence(code_match.group(1))
        else:
            after_plan = raw[plan_match.end() :]
            py_block = re.search(r"```(?:python)?\s*(.*?)```", after_plan, flags=re.DOTALL | re.IGNORECASE)
            if not py_block:
                raise PrimeBackendError("model response contained <plan> without <manim_code> or ```python block")
            source = py_block.group(1).strip()
        if isinstance(plan_obj, dict) and "plan" in plan_obj and isinstance(plan_obj["plan"], dict):
            plan_obj = plan_obj["plan"]
        return {"plan": plan_obj, "source": source}

    parsed = _extract_json_block(raw)
    if "plan" in parsed and "source" in parsed:
        return parsed
    raise PrimeBackendError("model response did not contain <plan>/<manim_code> or JSON {plan, source}")


def _extract_python_block(text: str) -> str:
    raw = str(text or "").strip()
    tagged = re.search(r"<manim_code>\s*(.*?)\s*</manim_code>", raw, flags=re.DOTALL | re.IGNORECASE)
    if tagged:
        return _strip_code_fence(tagged.group(1))
    fenced = re.search(r"```(?:python)?\s*(.*?)```", raw, flags=re.DOTALL)
    return fenced.group(1).strip() if fenced else raw


def _execute_tool(name: str, args: dict[str, Any]) -> tuple[dict[str, Any], ToolEvent]:
    if name == "verify_math":
        expr = str(args.get("expression", ""))
        res = verify_math(expr)
        return res, ToolEvent(tool="verify_math", ok=bool(res.get("ok")), input={"expression": expr}, output=res)
    if name == "check_scene":
        src = str(args.get("source", ""))
        res = check_scene(src)
        return res, ToolEvent(
            tool="check_scene",
            ok=bool(res.get("passed")),
            input={"line_count": len(src.splitlines())},
            output=res,
        )
    err = {"ok": False, "error": f"unknown tool: {name}"}
    return err, ToolEvent(tool=name, ok=False, input=args, output=err)


def _replay_tools(plan: PrimePlan, source: str) -> list[ToolEvent]:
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


class PrimeInferenceBackend:
    """Native HTTP client for Prime Inference (`/v1/chat/completions` & `/v1/evaluations`)."""

    name = "pinference"

    def __init__(
        self,
        *,
        model: str = DEFAULT_MODEL,
        api_key: str | None = None,
        team_id: str | None = None,
        inference_url: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 16384,
        http_client: httpx.Client | None = None,
    ):
        resolved_key, _ = resolve_prime_api_key()
        self.api_key = api_key if api_key is not None else resolved_key
        if not self.api_key:
            raise PrimeBackendError(
                "No Prime API key configured. Run `prime login`, `prime config set-api-key`, or set PRIME_API_KEY."
            )
        self.model = model
        self.team_id = team_id if team_id is not None else resolve_team_id()
        self.inference_url = (inference_url or default_inference_url()).rstrip("/")
        self.temperature = temperature
        self.max_tokens = max_tokens

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        if self.team_id:
            headers["X-Prime-Team-ID"] = self.team_id
        self._client = http_client or httpx.Client(
            headers=headers,
            timeout=httpx.Timeout(connect=10.0, read=600.0, write=60.0, pool=60.0),
        )

    def _post_chat(self, payload: dict[str, Any]) -> tuple[dict[str, Any], float, float]:
        url = f"{self.inference_url}/chat/completions"
        t0 = time.time()
        resp = self._client.post(url, json=payload)
        t1 = time.time()
        if resp.status_code >= 400:
            raise PrimeBackendError(f"POST {url} failed ({resp.status_code}): {resp.text[:300]}")
        return resp.json(), t0, t1

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        user_msg = (
            f"Create a complete 3D Manim film (`ThreeDScene`) for:\n{prompt}\n\n"
            f"Use slug `{slug or 'prime-math-film'}`. Call `verify_math` and `check_scene` "
            "if tools are supported, then return ONLY `<plan>{...}</plan>` followed by "
            "`<manim_code>...</manim_code>`."
        )
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": PRIME_SYSTEM_CHARTER},
            {"role": "user", "content": user_msg},
        ]
        events: list[ToolEvent] = []
        calls: list[dict[str, Any]] = []
        usage_totals = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        use_tools = True
        for round_idx in range(_MAX_TOOL_ROUNDS):
            payload: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }
            if use_tools and round_idx < _MAX_TOOL_ROUNDS - 1:
                payload["tools"] = _tool_schemas()
            elif use_tools and round_idx == _MAX_TOOL_ROUNDS - 1:
                messages.append(
                    {
                        "role": "user",
                        "content": "You have finished tool checks. Output ONLY `<plan>{...}</plan>` followed by `<manim_code>...</manim_code>` now.",
                    }
                )
            try:
                data, t0, t1 = self._post_chat(payload)
            except PrimeBackendError as exc:
                if use_tools and "(400)" in str(exc):
                    # Retry cleanly without OpenAI tool schemas (matches RL single-turn protocol).
                    use_tools = False
                    messages = messages[:2]
                    continue
                raise
            usage = data.get("usage") or {}
            for k in usage_totals:
                usage_totals[k] += int(usage.get(k, 0) or 0)

            choice = (data.get("choices") or [{}])[0]
            msg = choice.get("message") or {}
            finish_reason = choice.get("finish_reason")
            calls.append(
                {
                    "call_idx": round_idx,
                    "node_idx": len(messages),
                    "time_start": t0,
                    "time_end": t1,
                    "model": self.model,
                    "endpoint": f"{self.inference_url}/chat/completions",
                    "finish_reason": finish_reason,
                }
            )
            tool_calls = msg.get("tool_calls") or []
            clean_assistant: dict[str, Any] = {"role": "assistant", "content": msg.get("content") or ""}
            if tool_calls:
                clean_assistant["tool_calls"] = tool_calls
            messages.append(clean_assistant)
            if not tool_calls:
                parsed = _extract_plan_and_source(str(msg.get("content") or ""))
                plan = PrimePlan.model_validate(parsed["plan"])
                source = str(parsed["source"])
                if not events:
                    events.extend(_replay_tools(plan, source))
                return GenerationResult(
                    plan=plan,
                    source=source,
                    tool_events=events,
                    backend_name=self.name,
                    usage=usage_totals,
                    messages=messages,
                    calls=calls,
                )

            for tc in tool_calls:
                fn = tc.get("function") or {}
                name = str(fn.get("name", ""))
                raw_args = fn.get("arguments") or "{}"
                try:
                    args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
                except json.JSONDecodeError as exc:
                    result_obj = {
                        "ok": False,
                        "error": (
                            f"malformed JSON arguments for {name}: {exc}. "
                            "Avoid huge source blobs in tool JSON; output <plan>{...}</plan> and <manim_code>...</manim_code> directly."
                        ),
                    }
                    ev = ToolEvent(tool=name or "tool", ok=False, input={"raw_len": len(str(raw_args))}, output=result_obj)
                else:
                    result_obj, ev = _execute_tool(name, args)
                events.append(ev)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": str(tc.get("id", f"call_{round_idx}")),
                        "name": name,
                        "content": json.dumps(result_obj),
                    }
                )

        raise PrimeBackendError("exceeded max tool-calling rounds without final {plan, source} JSON")

    def repair(
        self,
        source: str,
        errors: list[str],
        *,
        render_log_tail: str | None = None,
    ) -> tuple[str, list[ToolEvent]]:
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
        data, _, _ = self._post_chat(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": PRIME_SYSTEM_CHARTER},
                    {"role": "user", "content": repair_prompt},
                ],
                "temperature": 0.1,
                "max_tokens": self.max_tokens,
            }
        )
        content = str(((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
        repaired = _extract_python_block(content)
        check = check_scene(repaired)
        ev = ToolEvent(tool="check_scene", ok=bool(check.get("passed")), input={"repair": True}, output=check)
        return repaired, [ev]

    def evaluate_telemetry(
        self,
        telemetry_text: str,
        *,
        eval_model: str = DEFAULT_EVAL_MODEL,
    ) -> PrimeEvalReport:
        """Evaluate text-only run observations via `POST /v1/evaluations` (e.g. `typesafe-ai/jev`)."""
        state_sha = hashlib.sha256(telemetry_text.encode("utf-8")).hexdigest()
        payload = {
            "model": eval_model,
            "state": telemetry_text,
            "questions": {
                "math_verified": {
                    "type": "boolean",
                    "instructions": "Do all verify_math numerical checks and core formulas pass without contradiction?",
                },
                "camera_discipline": {
                    "type": "boolean",
                    "instructions": "Does the ThreeDScene pass static camera and fixed-in-frame HUD checks with zero errors?",
                },
                "pedagogical_clarity": {
                    "type": "score",
                    "instructions": "Rate the pedagogical structure and act progression described in the text state.",
                    "criteria": ["Poor", "Fair", "Good", "Excellent"],
                },
            },
        }
        url = f"{self.inference_url}/evaluations"
        resp = self._client.post(url, json=payload)
        if resp.status_code >= 400:
            raise PrimeBackendError(f"POST {url} failed ({resp.status_code}): {resp.text[:300]}")
        body = resp.json()
        ans = body.get("answers") or {}

        math_prob = float((ans.get("math_verified") or {}).get("probability", 0.5))
        cam_prob = float((ans.get("camera_discipline") or {}).get("probability", 0.5))
        ped_raw = (ans.get("pedagogical_clarity") or {}).get("score", 0.5)
        ped_score = max(0.0, min(1.0, float(ped_raw) if float(ped_raw) <= 1.0 else float(ped_raw) / 3.0))

        composite = round(0.40 * math_prob + 0.35 * cam_prob + 0.25 * ped_score, 4)
        return PrimeEvalReport(
            model=eval_model,
            state_sha256=state_sha,
            math_verified_probability=round(math_prob, 4),
            camera_discipline_probability=round(cam_prob, 4),
            pedagogical_clarity_score=round(ped_score, 4),
            composite_score=composite,
            answers=[
                PrimeEvalAnswer(question_id="math_verified", kind="boolean", score=round(math_prob, 4), raw=ans.get("math_verified") or {}),
                PrimeEvalAnswer(question_id="camera_discipline", kind="boolean", score=round(cam_prob, 4), raw=ans.get("camera_discipline") or {}),
                PrimeEvalAnswer(question_id="pedagogical_clarity", kind="score", score=round(ped_score, 4), raw=ans.get("pedagogical_clarity") or {}),
            ],
        )


class PrimeCliBackend:
    """Delegates inference calls to `prime --plain inference chat`."""

    name = "prime-cli"

    def __init__(self, *, model: str = DEFAULT_MODEL, max_tokens: int = 16384):
        self.model = model
        self.max_tokens = max_tokens

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        if not has_prime_cli():
            raise PrimeBackendError("`prime` CLI not found on PATH")
        user_msg = (
            f"Create a complete 3D Manim film (`ThreeDScene`) for:\n{prompt}\n\n"
            f"Use slug `{slug or 'prime-math-film'}`. Return ONLY `<plan>{...}</plan>` followed by "
            "`<manim_code>...</manim_code>`."
        )
        proc = subprocess.run(
            [
                "prime",
                "--plain",
                "inference",
                "chat",
                self.model,
                "--system",
                PRIME_SYSTEM_CHARTER,
                "--max-tokens",
                str(self.max_tokens),
                "--output",
                "json",
            ],
            input=user_msg,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if proc.returncode != 0:
            raise PrimeBackendError(f"`prime inference chat` failed ({proc.returncode}): {proc.stderr[:300]}")
        data = json.loads(proc.stdout.lstrip("\ufeff"))
        content = str(((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
        parsed = _extract_plan_and_source(content)
        plan = PrimePlan.model_validate(parsed["plan"])
        source = str(parsed["source"])
        events = _replay_tools(plan, source)
        return GenerationResult(
            plan=plan,
            source=source,
            tool_events=events,
            backend_name=self.name,
            usage=data.get("usage") or {},
        )


class OperatorPrimeBackend:
    """Session-driven operator backend reading `01_prime_plan.json` and `prime_scene.py`."""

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
                f"SYSTEM CHARTER:\n{PRIME_SYSTEM_CHARTER}\n\nPROMPT ({slug or 'prime-film'}):\n{prompt}\n",
                encoding="utf-8",
            )
            raise PrimeBackendError(
                f"operator workspace needs {PLAN_FILE} and {SCENE_FILE}; wrote prompt to {next_prompt}"
            )
        plan = PrimePlan.model_validate(json.loads(plan_path.read_text(encoding="utf-8")))
        source = scene_path.read_text(encoding="utf-8")
        events = _replay_tools(plan, source)
        return GenerationResult(plan=plan, source=source, tool_events=events, backend_name=self.name)


class OfflinePrimeBackend:
    """Deterministic zero-network rehearsal backend for Prime Model Factory verification."""

    name = "offline"

    def generate(self, prompt: str, *, slug: str | None = None) -> GenerationResult:
        active_slug = slug or "prime-factory-rehearsal"
        plan = PrimePlan(
            title="Prime Model Factory Rehearsal: Hopf Linked Tori",
            slug=active_slug,
            subtitle="Deterministic 3D Manim & Verifiers v1 Closed-Loop Smoke Scene",
            core_thesis=f"Offline rehearsal for prompt: {prompt}",
            verification_status="Deterministic offline smoke check; all numerical checks verified via verify_math.",
            prerequisites=[],
            key_formulas=[r"S^3 \xrightarrow{h} S^2,\quad \mathrm{lk}(C_1, C_2) = 1"],
            math_checks=[
                {"label": "unit_three_sphere_norm", "expression": "round(cos(pi/4)**2 + sin(pi/4)**2, 6)", "expected_note": "1.0"},
                {"label": "yamabe_ratio_check", "expression": "round((8 * sqrt(6) * pi) / (8 * sqrt(2) * pi), 5)", "expected_note": "sqrt(3) ~= 1.73205"},
            ],
            palette={"background": "#0b0e14", "cyan": "#38bdf8", "coral": "#f97316", "ink": "#faf9f5"},
            acts=[
                {
                    "act": 1,
                    "title": "Linked Fibers in R^3",
                    "duration_seconds": 6.0,
                    "camera_move": "set_camera_orientation(phi=62*DEGREES, theta=-45*DEGREES)",
                    "geometry": "Two linked 3D tori with fixed-in-frame HUD equation",
                    "equations": [r"h(z_1, z_2) = (2z_1\bar{z}_2,\;|z_1|^2 - |z_2|^2)"],
                    "caption": "Prime Model Factory deterministic ThreeDScene rehearsal.",
                }
            ],
            scene_class="PrimeFactoryRehearsalScene",
            target_duration_seconds=6.0,
        )
        source = (
            "from manim import *\n\n"
            "class PrimeFactoryRehearsalScene(ThreeDScene):\n"
            "    def construct(self):\n"
            "        self.camera.background_color = '#0b0e14'\n"
            "        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES)\n"
            "        hdr = MathTex(r'S^3 \\xrightarrow{h} S^2', font_size=34, color='#38bdf8').to_corner(UL, buff=0.4)\n"
            "        cap = Tex(r'Prime Model Factory Rehearsal', font_size=26, color='#faf9f5').to_edge(DOWN, buff=0.35)\n"
            "        self.add_fixed_in_frame_mobjects(hdr, cap)\n"
            "        t1 = Torus(major_radius=1.1, minor_radius=0.14).set_color('#38bdf8')\n"
            "        t2 = Torus(major_radius=1.1, minor_radius=0.14).set_color('#f97316').rotate(PI / 2, axis=RIGHT).shift(RIGHT * 0.9)\n"
            "        self.play(Create(t1), Create(t2), run_time=1.4)\n"
            "        self.move_camera(phi=58 * DEGREES, theta=-15 * DEGREES, run_time=1.6)\n"
            "        self.wait(1.0)\n"
        )
        events = _replay_tools(plan, source)
        return GenerationResult(plan=plan, source=source, tool_events=events, backend_name=self.name)


def select_backend(
    backend: str,
    *,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.2,
    max_tokens: int = 16384,
    workspace: Path | None = None,
) -> PrimeInferenceBackend | PrimeCliBackend | OperatorPrimeBackend | OfflinePrimeBackend:
    if backend == "offline":
        return OfflinePrimeBackend()
    if backend == "operator":
        if workspace is None:
            raise PrimeBackendError("--workspace is required when --backend operator is selected")
        return OperatorPrimeBackend(workspace)
    if backend == "pinference":
        return PrimeInferenceBackend(model=model, temperature=temperature, max_tokens=max_tokens)
    if backend == "prime-cli":
        return PrimeCliBackend(model=model, max_tokens=max_tokens)

    # auto resolution: operator workspace -> PrimeInferenceBackend -> PrimeCliBackend
    if workspace is not None:
        return OperatorPrimeBackend(workspace)
    key, _ = resolve_prime_api_key()
    if key:
        return PrimeInferenceBackend(model=model, temperature=temperature, max_tokens=max_tokens)
    if has_prime_cli():
        return PrimeCliBackend(model=model, max_tokens=max_tokens)
    raise PrimeBackendError(
        "No Prime backend available: run `prime login`, set PRIME_API_KEY, pass --workspace <dir>, or pass --backend offline"
    )
