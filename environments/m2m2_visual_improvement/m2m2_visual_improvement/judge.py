"""Blinded A/B and B/A pairwise vision preference judge (supports Gemini Decisions API)."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Literal, Protocol

from pydantic import Field

from .schemas import EducationalContract, NonEmpty, StrictFrozenModel, UnitFloat

Verdict = Literal["loss", "tie", "win"]


class InfrastructureJudgeError(RuntimeError):
    """The judge service failed independently of candidate quality."""


class JudgeRequest(StrictFrozenModel):
    task_id: NonEmpty
    image_a_path: Path
    image_b_path: Path
    original_request: NonEmpty
    required_concepts: tuple[NonEmpty, ...]
    required_formulas: tuple[NonEmpty, ...]
    temperature: float = Field(default=0.0, ge=0.0, le=0.0)


class JudgeVote(StrictFrozenModel):
    winner: Literal["A", "B", "tie"]
    rationale: str = ""
    confidence: UnitFloat = 1.0


class PairwiseJudgment(StrictFrozenModel):
    orders: tuple[
        Literal["candidate_baseline", "baseline_candidate"],
        Literal["candidate_baseline", "baseline_candidate"],
    ]
    verdicts: tuple[Verdict, Verdict]
    order_consistent: bool
    score: UnitFloat
    prompt_sha256: str


class PairwiseJudgeClient(Protocol):
    def compare(self, request: JudgeRequest) -> JudgeVote: ...


_JUDGE_SYSTEM_PROMPT = (
    "You are a blinded mathematical animation evaluator. Compare contact sheet A "
    "against contact sheet B for composition, margin framing, text/formula legibility, "
    "camera focus, and mathematical clarity. Output ONLY A, B, or tie."
)


def judge_prompt_sha256() -> str:
    return hashlib.sha256(_JUDGE_SYSTEM_PROMPT.encode("utf-8")).hexdigest()


def _encode_image(path: Path) -> dict[str, str]:
    raw = Path(path).read_bytes()
    suffix = Path(path).suffix.lower()
    mime = "image/jpeg" if suffix in (".jpg", ".jpeg") else "image/png"
    return {
        "type": "image",
        "data": base64.b64encode(raw).decode("ascii"),
        "mime_type": mime,
    }


class GeminiDecisionJudgeClient:
    """Blinded pairwise judge powered by ``gemini-decision-1`` (0 output tokens, v1beta)."""

    def __init__(self, *, model: str = "gemini-decision-1", api_key: str | None = None):
        self.model = model
        self._api_key = api_key

    def compare(self, request: JudgeRequest) -> JudgeVote:
        try:
            from google import genai
        except ImportError as exc:
            raise InfrastructureJudgeError("google-genai >= 3.2.0 is required for GeminiDecisionJudgeClient") from exc

        try:
            kwargs: dict[str, object] = {"http_options": {"api_version": "v1beta"}}
            if self._api_key:
                kwargs["api_key"] = self._api_key
            client = genai.Client(**kwargs)
            res = client.decisions.create(
                model=self.model,
                input=[
                    {"type": "text", "text": _JUDGE_SYSTEM_PROMPT},
                    {"type": "text", "text": f"Topic: {request.original_request}\nConcepts: {', '.join(request.required_concepts)}"},
                    {"type": "text", "text": "Contact Sheet A:"},
                    _encode_image(request.image_a_path),
                    {"type": "text", "text": "Contact Sheet B:"},
                    _encode_image(request.image_b_path),
                ],
                questions={
                    "preferred": {
                        "type": "choice",
                        "instructions": "Which contact sheet communicates the math animation more clearly without crowding or clipping?",
                        "criteria": {
                            "A": "Contact sheet A has better framing, legibility, and visual clarity.",
                            "B": "Contact sheet B has better framing, legibility, and visual clarity.",
                            "tie": "Both contact sheets are visually equivalent.",
                        },
                    }
                },
            )
            ans = res.answers["preferred"]
            val = str(getattr(ans, "value", "tie"))
            if val not in ("A", "B", "tie"):
                raise InfrastructureJudgeError(f"unexpected judge choice: {val!r}")
            conf = float(getattr(ans, "confidence", 1.0) or 1.0)
            return JudgeVote(winner=val, confidence=max(0.0, min(1.0, conf)))  # type: ignore[arg-type]
        except InfrastructureJudgeError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise InfrastructureJudgeError(f"gemini-decision-1 judge failed: {exc}") from exc


class PrimeEvaluationJudgeClient:
    """Text-telemetry pairwise judge via Prime Inference `/v1/evaluations` (`typesafe-ai/jev`).

    Important: Evaluation models on `/v1/evaluations` receive structured text telemetry
    only (never raw images).
    """

    def __init__(
        self,
        *,
        model: str = "typesafe-ai/jev",
        api_key: str | None = None,
        inference_url: str = "https://api.pinference.ai/api/v1",
        http_client: object | None = None,
    ):
        self.model = model
        self._api_key = api_key
        self._inference_url = inference_url.rstrip("/")
        self._http_client = http_client

    def compare(self, request: JudgeRequest) -> JudgeVote:
        import os

        from PIL import Image, ImageStat

        def _text_telemetry(path: Path) -> dict[str, float]:
            img = Image.open(path).convert("L")
            st = ImageStat.Stat(img)
            return {
                "width": float(img.width),
                "height": float(img.height),
                "contrast_stddev": round(float(st.stddev[0]), 4),
                "luminance_mean": round(float(st.mean[0]), 4),
            }

        try:
            import httpx
        except ImportError as exc:
            raise InfrastructureJudgeError("httpx is required for PrimeEvaluationJudgeClient") from exc

        key = self._api_key or os.environ.get("PRIME_API_KEY", "").strip()
        if not key and self._http_client is None:
            raise InfrastructureJudgeError("PRIME_API_KEY is required for PrimeEvaluationJudgeClient")

        state_text = json.dumps(
            {
                "modality": "text_telemetry_only",
                "task_id": request.task_id,
                "original_request": request.original_request,
                "required_concepts": list(request.required_concepts),
                "sheet_A_telemetry": _text_telemetry(request.image_a_path),
                "sheet_B_telemetry": _text_telemetry(request.image_b_path),
            },
            indent=2,
        )
        payload = {
            "model": self.model,
            "state": state_text,
            "questions": [
                {
                    "id": "preferred",
                    "type": "choice",
                    "instructions": "Based strictly on the text telemetry summary, which sheet shows stronger visual contrast and clarity?",
                    "options": {"A": "Sheet A", "B": "Sheet B", "tie": "Equivalent"},
                }
            ],
        }
        try:
            client = self._http_client or httpx.Client(
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                timeout=30.0,
            )
            resp = client.post(f"{self._inference_url}/evaluations", json=payload)  # type: ignore[attr-defined]
            if resp.status_code >= 400:
                raise InfrastructureJudgeError(f"Prime /v1/evaluations failed ({resp.status_code}): {resp.text[:200]}")
            ans = (resp.json().get("answers") or {}).get("preferred") or {}
            choice = str(ans.get("choice", ans.get("value", "tie")))
            if choice not in ("A", "B", "tie"):
                raise InfrastructureJudgeError(f"unexpected /v1/evaluations choice: {choice!r}")
            probs = ans.get("probabilities") or {}
            conf = float(probs.get(choice, 1.0)) if isinstance(probs, dict) else 1.0
            return JudgeVote(winner=choice, confidence=max(0.0, min(1.0, conf)))  # type: ignore[arg-type]
        except InfrastructureJudgeError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise InfrastructureJudgeError(f"Prime /v1/evaluations judge failed: {exc}") from exc


class DeterministicVisualJudge:
    """Offline/dry-run blinded judge using symmetrical contact-sheet sharpness & contrast heuristics."""

    def compare(self, request: JudgeRequest) -> JudgeVote:
        from PIL import Image, ImageStat

        def _stats(path: Path) -> tuple[float, float]:
            img = Image.open(path).convert("L")
            st = ImageStat.Stat(img)
            return float(st.stddev[0]), float(st.mean[0])

        std_a, _ = _stats(request.image_a_path)
        std_b, _ = _stats(request.image_b_path)
        if abs(std_a - std_b) < 0.25:
            return JudgeVote(winner="tie", rationale="visually comparable contrast", confidence=0.8)
        winner = "A" if std_a > std_b else "B"
        return JudgeVote(winner=winner, rationale="higher visual contrast/detail", confidence=0.9)  # type: ignore[arg-type]


def _map_vote(winner: Literal["A", "B", "tie"], candidate_is_a: bool) -> Verdict:
    if winner == "tie":
        return "tie"
    if candidate_is_a:
        return "win" if winner == "A" else "loss"
    return "win" if winner == "B" else "loss"


def _verdict_to_score(verdict: Verdict) -> float:
    return {"loss": 0.0, "tie": 0.5, "win": 1.0}[verdict]


def evaluate_pairwise(
    *,
    task_id: str,
    baseline_sheet: Path,
    candidate_sheet: Path,
    contract: EducationalContract,
    client: PairwiseJudgeClient,
) -> PairwiseJudgment:
    """Run blinded A/B and B/A passes at temperature=0 and neutralize disagreements."""
    req_ab = JudgeRequest(
        task_id=task_id,
        image_a_path=candidate_sheet,
        image_b_path=baseline_sheet,
        original_request=contract.original_request,
        required_concepts=contract.required_concepts,
        required_formulas=contract.required_formulas,
        temperature=0.0,
    )
    req_ba = JudgeRequest(
        task_id=task_id,
        image_a_path=baseline_sheet,
        image_b_path=candidate_sheet,
        original_request=contract.original_request,
        required_concepts=contract.required_concepts,
        required_formulas=contract.required_formulas,
        temperature=0.0,
    )

    try:
        vote_ab = client.compare(req_ab)
        vote_ba = client.compare(req_ba)
    except InfrastructureJudgeError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise InfrastructureJudgeError(f"judge failed: {exc}") from exc

    verdict_ab = _map_vote(vote_ab.winner, candidate_is_a=True)
    verdict_ba = _map_vote(vote_ba.winner, candidate_is_a=False)
    consistent = verdict_ab == verdict_ba
    score = _verdict_to_score(verdict_ab) if consistent else 0.5
    return PairwiseJudgment(
        orders=("candidate_baseline", "baseline_candidate"),
        verdicts=(verdict_ab, verdict_ba),
        order_consistent=consistent,
        score=score,
        prompt_sha256=judge_prompt_sha256(),
    )


def run_calibration(
    pairs: list[tuple[str, Path, Path, EducationalContract, Verdict]],
    client: PairwiseJudgeClient,
) -> dict[str, object]:
    """Run order-reversal calibration on known clean-vs-corrupted pairs."""
    if not pairs:
        return {"pair_count": 0, "order_consistency": 1.0, "accuracy": 1.0, "passed": True}
    consistent_count = 0
    correct_count = 0
    for task_id, baseline_sheet, candidate_sheet, contract, expected in pairs:
        j = evaluate_pairwise(
            task_id=task_id,
            baseline_sheet=baseline_sheet,
            candidate_sheet=candidate_sheet,
            contract=contract,
            client=client,
        )
        if j.order_consistent:
            consistent_count += 1
        if j.verdicts[0] == expected and j.verdicts[1] == expected:
            correct_count += 1
    consistency = consistent_count / float(len(pairs))
    accuracy = correct_count / float(len(pairs))
    return {
        "pair_count": len(pairs),
        "order_consistency": consistency,
        "accuracy": accuracy,
        "passed": consistency >= 0.90,
    }


def load_calibration_pairs(path: Path) -> list[dict[str, object]]:
    if not Path(path).is_file():
        return []
    rows: list[dict[str, object]] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


__all__ = [
    "DeterministicVisualJudge",
    "GeminiDecisionJudgeClient",
    "InfrastructureJudgeError",
    "JudgeRequest",
    "JudgeVote",
    "PairwiseJudgeClient",
    "PairwiseJudgment",
    "PrimeEvaluationJudgeClient",
    "Verdict",
    "evaluate_pairwise",
    "judge_prompt_sha256",
    "load_calibration_pairs",
    "run_calibration",
]
