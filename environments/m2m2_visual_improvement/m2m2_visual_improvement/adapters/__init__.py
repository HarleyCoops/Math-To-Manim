"""Filesystem-only provider adapters."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from .common import AdapterError, TaskBundle
from .mythos import export_mythos_run
from .neon import export_neon_run
from .prime_silo import export_prime_run
from .sol import export_sol_run


def detect_provider(run_dir: Path) -> Literal["mythos", "sol", "neon", "prime"]:
    run_dir = Path(run_dir)
    found: list[Literal["mythos", "sol", "neon", "prime"]] = []
    if (run_dir / "mythos_scene.py").is_file():
        found.append("mythos")
    if (run_dir / "sol_scene.py").is_file():
        found.append("sol")
    if (run_dir / "neon_scene.py").is_file():
        found.append("neon")
    if (run_dir / "prime_scene.py").is_file():
        found.append("prime")
    if len(found) != 1:
        raise AdapterError(
            "run must contain exactly one of mythos_scene.py, sol_scene.py, neon_scene.py, or prime_scene.py"
        )
    return found[0]


def export_run(run_dir: Path) -> TaskBundle:
    provider = detect_provider(run_dir)
    if provider == "mythos":
        return export_mythos_run(run_dir)
    if provider == "sol":
        return export_sol_run(run_dir)
    if provider == "prime":
        return export_prime_run(run_dir)
    return export_neon_run(run_dir)


__all__ = [
    "AdapterError",
    "TaskBundle",
    "detect_provider",
    "export_mythos_run",
    "export_neon_run",
    "export_prime_run",
    "export_run",
    "export_sol_run",
]
