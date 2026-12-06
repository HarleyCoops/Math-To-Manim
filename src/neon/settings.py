"""Environment settings and secret-handling helpers for the Neon silo."""

from __future__ import annotations

import os
import shutil

from neon import DEFAULT_DECISION_MODEL, DEFAULT_MODEL

API_KEY_ENV_VARS = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "NEON_API_KEY")
SCRUBBED_ENV_VARS = API_KEY_ENV_VARS + (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "HF_TOKEN",
    "HUGGING_FACE_HUB_TOKEN",
    "PRIME_API_KEY",
    "TYPESAFE_API_KEY",
)
VALID_THINKING_LEVELS = ("low", "medium", "high", "xhigh")
VALID_SERVICE_TIERS = ("flex", "standard", "priority")


def default_model() -> str:
    return os.getenv("NEON_MODEL", DEFAULT_MODEL)


def default_decision_model() -> str:
    return os.getenv("NEON_DECISION_MODEL", DEFAULT_DECISION_MODEL)


def default_backend() -> str:
    return os.getenv("NEON_BACKEND", "auto")


def map_budget_to_thinking_level(budget: int | None) -> str:
    """Map legacy numeric thinking budgets onto Gemini 4 Neon thinking_level."""
    if budget is None:
        return "high"
    if budget <= 2048:
        return "low"
    if budget <= 6144:
        return "medium"
    if budget <= 16384:
        return "high"
    return "xhigh"


def default_thinking_level() -> str:
    raw = os.getenv("NEON_THINKING_LEVEL", "").strip().lower()
    if raw in VALID_THINKING_LEVELS:
        return raw
    legacy_budget = os.getenv("NEON_THINKING_BUDGET", "").strip()
    if legacy_budget:
        try:
            return map_budget_to_thinking_level(max(0, int(legacy_budget)))
        except ValueError:
            pass
    return "high"


def default_thinking_budget() -> int:
    """Deprecated compatibility helper retained for external callers."""
    raw = os.getenv("NEON_THINKING_BUDGET", "8192")
    try:
        return max(0, int(raw))
    except ValueError:
        return 8192


def default_max_output_tokens() -> int:
    raw = os.getenv("NEON_MAX_OUTPUT_TOKENS", "65536")
    try:
        return max(32768, int(raw))
    except ValueError:
        return 65536


def default_service_tier() -> str:
    raw = os.getenv("NEON_SERVICE_TIER", "standard").strip().lower()
    return raw if raw in VALID_SERVICE_TIERS else "standard"


def default_hf_namespace() -> str:
    return os.getenv("NEON_HF_NAMESPACE", "HarleyCooper").strip() or "HarleyCooper"


def resolve_api_key(explicit: str | None = None) -> tuple[str, str]:
    """Return ``(key, source)`` without logging or exposing the secret."""
    if explicit and explicit.strip():
        return explicit.strip(), "explicit"
    for name in API_KEY_ENV_VARS:
        val = os.getenv(name, "").strip()
        if val:
            return val, name
    return "", API_KEY_ENV_VARS[0]


def has_gemini_api_cli() -> bool:
    return shutil.which("gemini-api") is not None


def scrubbed_env() -> dict[str, str]:
    """Environment copy with all provider/platform secrets removed for Manim execution."""
    env = dict(os.environ)
    for var in SCRUBBED_ENV_VARS:
        env.pop(var, None)
    return env


def redact_secret(text: str, secret: str | None) -> str:
    if not text or not secret or not secret.strip():
        return text
    return text.replace(secret.strip(), "[redacted]")
