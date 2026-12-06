"""Prime Intellect Model Factory pipeline silo for Math-To-Manim.

Connects Prime Inference (`https://api.pinference.ai/api/v1` catalog models and
Model Factory RL-deployed checkpoints), Prime Sandboxes microVM execution,
Prime Traces (`prime traces upload`), and the `harleycooper/math-to-manim-visual-improvement`
Verifiers v1 environment in one zero-cross-import silo.
"""

from __future__ import annotations

__version__ = "0.3.0"

DEFAULT_MODEL = "deepseek/deepseek-v4-pro"
DEFAULT_EVAL_MODEL = "typesafe-ai/jev"
DEFAULT_INFERENCE_URL = "https://api.pinference.ai/api/v1"
DEFAULT_API_URL = "https://api.primeintellect.ai/api/v1"
DEFAULT_ENVIRONMENT_ID = "harleycooper/math-to-manim-visual-improvement"
DEFAULT_SANDBOX_IMAGE = "manimcommunity/manim:v0.19.0"

__all__ = [
    "DEFAULT_API_URL",
    "DEFAULT_ENVIRONMENT_ID",
    "DEFAULT_EVAL_MODEL",
    "DEFAULT_INFERENCE_URL",
    "DEFAULT_MODEL",
    "DEFAULT_SANDBOX_IMAGE",
    "__version__",
]
