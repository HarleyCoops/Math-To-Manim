"""Grade a captured completion using the same evaluation as a Model Factory rollout."""
from dataclasses import dataclass

from m2m_openai_math.sandbox_render import DEFAULT_SANDBOX_IMAGE, SandboxRenderResult, render_and_probe_in_sandbox
from m2m_openai_math.scoring import DeterministicScore, evaluate_deterministic


@dataclass
class RolloutEval:
    det: DeterministicScore
    sandbox: SandboxRenderResult
    render_reward: float


async def evaluate_submission(completion, task, *, enable_sandbox_render=True,
                              sandbox_image=DEFAULT_SANDBOX_IMAGE, sandbox_timeout_seconds=120):
    det = evaluate_deterministic(completion, task)
    if not enable_sandbox_render:
        sb = SandboxRenderResult(attempted=False, rendered=False, combined_score=det.static_render_readiness)
        return RolloutEval(det=det, sandbox=sb, render_reward=det.static_render_readiness)

    if not det.eligible_for_sandbox or not det.scene_class:
        sb = SandboxRenderResult(attempted=False, rendered=False, combined_score=0.0, error="gated_out_by_static_check")
        return RolloutEval(det=det, sandbox=sb, render_reward=0.0)

    sb = await render_and_probe_in_sandbox(
        source_code=det.source,
        scene_class=det.scene_class,
        docker_image=sandbox_image,
        timeout_seconds=sandbox_timeout_seconds,
    )
    # If sandbox infrastructure itself errored (not candidate Manim failure), fall back
    # conservatively to 0.5 * static readiness while logging `sandbox_infra_error = 1.0`.
    if sb.infra_error:
        render_reward = round(0.5 * det.static_render_readiness, 4)
    else:
        render_reward = sb.combined_score
    return RolloutEval(det=det, sandbox=sb, render_reward=render_reward)
