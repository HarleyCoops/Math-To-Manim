"""Bounded Manim subprocess rendering with typed failure attribution."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Literal, Protocol

from pydantic import Field

from .schemas import NonEmpty, Sha256, StrictFrozenModel

RenderRole = Literal["baseline", "candidate"]


class ProcessResult(StrictFrozenModel):
    returncode: int | None
    stdout: str
    stderr: str
    timed_out: bool


class ProcessRunner(Protocol):
    def run(
        self,
        args: tuple[str, ...],
        *,
        cwd: Path,
        timeout_seconds: float,
        env: dict[str, str],
    ) -> ProcessResult: ...


class PrimeSandboxRunner:
    """Ephemeral Prime Sandboxes microVM process runner (`prime-sandboxes>=0.5.0`)."""

    def __init__(
        self,
        *,
        docker_image: str = "manimcommunity/manim:v0.19.0",
        api_key: str | None = None,
        sandbox_client: object | None = None,
    ):
        self.docker_image = docker_image
        self._api_key = api_key
        self._sandbox_client = sandbox_client

    def _get_client(self) -> tuple[object, object | None]:
        if self._sandbox_client is not None:
            return self._sandbox_client, None
        try:
            from prime_sandboxes import APIClient, CreateSandboxRequest, SandboxClient  # type: ignore[import-not-found]
        except ImportError as exc:
            raise InfrastructureRenderError("prime-sandboxes>=0.5.0 is required for PrimeSandboxRunner") from exc
        key = self._api_key or os.environ.get("PRIME_API_KEY", "").strip()
        if not key:
            raise InfrastructureRenderError("PRIME_API_KEY is required for PrimeSandboxRunner")
        return SandboxClient(APIClient(api_key=key)), CreateSandboxRequest

    def run(
        self,
        args: tuple[str, ...],
        *,
        cwd: Path,
        timeout_seconds: float,
        env: dict[str, str],
    ) -> ProcessResult:
        client, req_cls = self._get_client()
        sandbox_id: str | None = None
        try:
            if req_cls is not None:
                sb = client.create(  # type: ignore[attr-defined]
                    req_cls(
                        name="m2m2-rl-rollout",
                        docker_image=self.docker_image,
                        cpu_cores=2,
                        memory_gb=4,
                        timeout_minutes=15,
                    )
                )
            else:
                sb = client.create({"name": "m2m2-rl-rollout", "docker_image": self.docker_image})  # type: ignore[attr-defined]
            sandbox_id = str(getattr(sb, "id", None) or sb["id"])  # type: ignore[index]
            client.wait_for_creation(sandbox_id)  # type: ignore[attr-defined]
            client.execute_command(sandbox_id, command="mkdir -p /workspace/media /workspace/frames")  # type: ignore[attr-defined]

            # Sync local source/video inputs in cwd to /workspace
            for local_f in Path(cwd).glob("*"):
                if local_f.is_file():
                    client.upload_file(  # type: ignore[attr-defined]
                        sandbox_id,
                        file_path=f"/workspace/{local_f.name}",
                        local_file_path=str(local_f),
                    )

            # Rewrite host cwd references in args to /workspace
            cwd_str = str(Path(cwd).resolve())
            mapped_args = [
                a.replace(cwd_str, "/workspace").replace(str(cwd), "/workspace").replace("\\", "/")
                for a in args
            ]
            cmd_line = " ".join(
                f"'{a}'" if (" " in a or "(" in a or ")" in a) else a for a in mapped_args
            )
            res = client.execute_command(  # type: ignore[attr-defined]
                sandbox_id,
                command=cmd_line,
                working_dir="/workspace",
                env=env,
                timeout=int(max(10.0, timeout_seconds)),
            )
            rc = getattr(res, "exit_code", getattr(res, "returncode", 0))
            out = str(getattr(res, "stdout", "") or "")
            err = str(getattr(res, "stderr", "") or "")

            # If a render or frame extraction succeeded, pull generated output back to host cwd
            if rc == 0:
                if "manim" in cmd_line:
                    scene_name = args[-1]
                    find_r = client.execute_command(  # type: ignore[attr-defined]
                        sandbox_id,
                        command=f"find /workspace/media -name '{scene_name}.mp4' -not -path '*/partial_movie_files/*' | head -n 1",
                        working_dir="/workspace",
                    )
                    remote_mp4 = str(getattr(find_r, "stdout", "") or "").strip()
                    if remote_mp4:
                        dst = Path(cwd) / "media" / "videos" / "scene" / "480p15" / f"{scene_name}.mp4"
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        client.download_file(sandbox_id, file_path=remote_mp4, local_file_path=str(dst))  # type: ignore[attr-defined]
                elif args and args[-1].endswith(".png"):
                    out_png = Path(args[-1])
                    out_png.parent.mkdir(parents=True, exist_ok=True)
                    client.download_file(  # type: ignore[attr-defined]
                        sandbox_id,
                        file_path=f"/workspace/{out_png.name}",
                        local_file_path=str(out_png),
                    )
            return ProcessResult(returncode=int(rc), stdout=out, stderr=err, timed_out=False)
        finally:
            if sandbox_id is not None:
                try:
                    client.delete(sandbox_id)  # type: ignore[attr-defined]
                except Exception:
                    pass


class SubprocessRunner:
    """Production process boundary; tests replace only this external edge."""

    def run(
        self,
        args: tuple[str, ...],
        *,
        cwd: Path,
        timeout_seconds: float,
        env: dict[str, str],
    ) -> ProcessResult:
        process_env = os.environ.copy()
        process_env.update(env)
        try:
            completed = subprocess.run(
                list(args),
                cwd=cwd,
                env=process_env,
                text=True,
                capture_output=True,
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            return ProcessResult(
                returncode=None,
                stdout=_coerce_output(exc.stdout),
                stderr=_coerce_output(exc.stderr),
                timed_out=True,
            )
        return ProcessResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            timed_out=False,
        )


def _coerce_output(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


class RenderSettings(StrictFrozenModel):
    manim_command: tuple[NonEmpty, ...] = ("python", "-m", "manim")
    width: int = Field(default=854, gt=0)
    height: int = Field(default=480, gt=0)
    fps: int = Field(default=15, gt=0)
    quality: Literal["l", "m", "h", "p", "k"] = "l"
    timeout_seconds: float = Field(default=180.0, gt=0)
    max_log_chars: int = Field(default=8_000, gt=0)
    environment: dict[str, str] = {}


class RenderRequest(StrictFrozenModel):
    task_id: NonEmpty
    source_code: str = Field(min_length=1)
    scene_name: NonEmpty
    role: RenderRole
    output_dir: Path


class RenderOutcome(StrictFrozenModel):
    status: Literal["completed"]
    task_id: NonEmpty
    role: RenderRole
    video_path: Path
    command: tuple[str, ...]
    source_sha256: Sha256
    stdout: str
    stderr: str


class CandidateRenderError(ValueError):
    """Candidate code caused a zero-reward render outcome."""


class InfrastructureRenderError(RuntimeError):
    """The render platform failed independently of candidate quality."""


_SECRET_PATTERN = re.compile(
    r"(?i)\b([a-z0-9_-]*(?:api[_-]?key|authorization|password|secret|token)"
    r"[a-z0-9_-]*)(\s*[:=]\s*)([^\r\n]+)"
)


def redact_and_truncate_log(value: str, *, max_chars: int) -> str:
    redacted = _SECRET_PATTERN.sub(
        lambda match: f"{match.group(1)}{match.group(2)}[REDACTED]",
        value,
    )
    if len(redacted) <= max_chars:
        return redacted
    return redacted[:max_chars] + "\n...[truncated]"


def write_json_atomic(path: Path, payload: object) -> None:
    """Atomically replace a JSON artifact with deterministic formatting."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _write_source_atomic(path: Path, source: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(source, encoding="utf-8")
    temporary.replace(path)


def parse_ffprobe_duration(output: str) -> float:
    try:
        payload = json.loads(output)
        duration = float(payload["format"]["duration"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        raise InfrastructureRenderError("ffprobe returned an invalid duration") from None
    if duration < 0:
        raise InfrastructureRenderError("ffprobe returned an invalid duration")
    return duration


class Renderer:
    def __init__(
        self,
        *,
        runner: ProcessRunner,
        settings: RenderSettings | None = None,
    ):
        self.runner = runner
        self.settings = settings or RenderSettings()

    def _command(self, request: RenderRequest, source_path: Path) -> tuple[str, ...]:
        media_dir = request.output_dir / "media"
        return (
            *self.settings.manim_command,
            f"-q{self.settings.quality}",
            "-r",
            f"{self.settings.width},{self.settings.height}",
            "--fps",
            str(self.settings.fps),
            "--format",
            "mp4",
            "--media_dir",
            str(media_dir),
            str(source_path),
            request.scene_name,
        )

    def render(self, request: RenderRequest) -> RenderOutcome:
        output_dir = request.output_dir.resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
        source_path = output_dir / "scene.py"
        _write_source_atomic(source_path, request.source_code)
        command = self._command(request, source_path)
        try:
            result = self.runner.run(
                command,
                cwd=output_dir,
                timeout_seconds=self.settings.timeout_seconds,
                env=dict(self.settings.environment),
            )
        except FileNotFoundError as exc:
            raise InfrastructureRenderError(
                f"render executable is unavailable: {exc}"
            ) from None
        except OSError as exc:
            raise InfrastructureRenderError(
                f"render process could not start: {exc}"
            ) from None

        stdout = redact_and_truncate_log(
            result.stdout,
            max_chars=self.settings.max_log_chars,
        )
        stderr = redact_and_truncate_log(
            result.stderr,
            max_chars=self.settings.max_log_chars,
        )
        if result.timed_out:
            message = (
                f"{request.role} render timed out after "
                f"{self.settings.timeout_seconds:g}s"
            )
            if request.role == "candidate":
                raise CandidateRenderError(message)
            raise InfrastructureRenderError(message)
        if result.returncode != 0:
            message = (
                f"{request.role} render failed with exit code "
                f"{result.returncode}: {stderr or stdout}"
            )
            if request.role == "candidate":
                raise CandidateRenderError(message)
            raise InfrastructureRenderError(message)

        videos = sorted(
            p
            for p in (output_dir / "media").rglob("*.mp4")
            if "partial_movie_files" not in p.parts
        )
        if len(videos) != 1:
            raise InfrastructureRenderError(
                "successful render did not produce exactly one MP4"
            )
        digest = __import__("hashlib").sha256(
            request.source_code.encode("utf-8")
        ).hexdigest()
        return RenderOutcome(
            status="completed",
            task_id=request.task_id,
            role=request.role,
            video_path=videos[0].resolve(),
            command=command,
            source_sha256=digest,
            stdout=stdout,
            stderr=stderr,
        )


__all__ = [
    "CandidateRenderError",
    "InfrastructureRenderError",
    "PrimeSandboxRunner",
    "ProcessResult",
    "RenderOutcome",
    "RenderRequest",
    "RenderSettings",
    "Renderer",
    "SubprocessRunner",
    "parse_ffprobe_duration",
    "redact_and_truncate_log",
    "write_json_atomic",
]
