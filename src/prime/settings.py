"""Environment, credential scrubbing, and Prime CLI configuration helpers."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from prime import (
    DEFAULT_API_URL,
    DEFAULT_EVAL_MODEL,
    DEFAULT_INFERENCE_URL,
    DEFAULT_MODEL,
    DEFAULT_SANDBOX_IMAGE,
)

_SENSITIVE_SUBSTRINGS = (
    "API_KEY",
    "TOKEN",
    "SECRET",
    "PASSWORD",
    "CREDENTIAL",
    "AUTHORIZATION",
    "PRIME_API_KEY",
)


def prime_config_path() -> Path:
    custom = os.environ.get("PRIME_CONFIG_PATH", "").strip()
    if custom:
        return Path(custom).expanduser()
    return Path.home() / ".prime" / "config.json"


def _load_prime_cli_config() -> dict[str, str]:
    cfg_file = prime_config_path()
    if not cfg_file.is_file():
        return {}
    try:
        raw = json.loads(cfg_file.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            return {str(k): str(v) for k, v in raw.items() if v is not None}
    except Exception:
        return {}
    return {}


def resolve_prime_api_key() -> tuple[str | None, str | None]:
    """Return ``(api_key, source_name)`` without ever printing secret values."""
    env_key = os.environ.get("PRIME_API_KEY", "").strip()
    if env_key:
        return env_key, "env:PRIME_API_KEY"
    cfg = _load_prime_cli_config()
    cfg_key = cfg.get("api_key", "").strip()
    if cfg_key:
        return cfg_key, "file:~/.prime/config.json"
    return None, None


def resolve_team_id() -> str | None:
    env_team = os.environ.get("PRIME_TEAM_ID", "").strip()
    if env_team:
        return env_team
    cfg = _load_prime_cli_config()
    team = cfg.get("team_id", "").strip()
    return team or None


def default_model() -> str:
    return os.environ.get("M2M_PRIME_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL


def default_eval_model() -> str:
    return os.environ.get("M2M_PRIME_EVAL_MODEL", DEFAULT_EVAL_MODEL).strip() or DEFAULT_EVAL_MODEL


def default_inference_url() -> str:
    cfg = _load_prime_cli_config()
    return (
        os.environ.get("PRIME_INFERENCE_URL", "").strip()
        or cfg.get("inference_url", "").strip()
        or DEFAULT_INFERENCE_URL
    ).rstrip("/")


def default_api_url() -> str:
    cfg = _load_prime_cli_config()
    base = (
        os.environ.get("PRIME_API_URL", "").strip()
        or cfg.get("base_url", "").strip()
        or DEFAULT_API_URL
    ).rstrip("/")
    if not base.endswith("/api/v1"):
        base = f"{base}/api/v1"
    return base


def default_sandbox_image() -> str:
    return os.environ.get("M2M_PRIME_SANDBOX_IMAGE", DEFAULT_SANDBOX_IMAGE).strip() or DEFAULT_SANDBOX_IMAGE


def has_prime_cli() -> bool:
    return shutil.which("prime") is not None


def scrubbed_env() -> dict[str, str]:
    """Return child subprocess environment with all API keys and secrets removed."""
    clean: dict[str, str] = {}
    for key, val in os.environ.items():
        upper = key.upper()
        if any(tok in upper for tok in _SENSITIVE_SUBSTRINGS):
            continue
        clean[key] = val
    clean["PYTHONUTF8"] = "1"
    clean["PYTHONIOENCODING"] = "utf-8"
    return clean
