"""The trace of a Fable run: one JSON line for each thing that happened.

``trace/events.jsonl`` in the run folder holds the turns of every agent, its
tool calls and what the pipeline decided. A line has the keys ``seq``, ``ts``,
``run_id``, ``agent``, ``event`` and then the fields of the event.

Every field is cleaned before it is written:

- a string longer than 4000 characters is clipped; images and long base64
  blobs are left out;
- the home folder becomes ``~``, the user name ``<user>``, an e-mail address
  ``<email>``, a key or token ``<secret>``.

So a trace can be published as a dataset. :func:`export_rows` gives the
events as flat rows for that.
"""

from __future__ import annotations

import dataclasses
import getpass
import json
import math
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TRACE_DIR = "trace"
EVENTS_FILE = "events.jsonl"
#: A string field is clipped to this many characters.
CLIP = 4000
#: Strings longer than this are cut before the scrub (the patterns stay fast).
_PRE_CLIP = 200_000
_MAX_DEPTH = 12
#: The keys of every line. A field with one of these names is kept as ``_name``.
RESERVED = ("seq", "ts", "run_id", "agent", "event")
#: The flat columns of an exported row.
EXPORT_COLUMNS = ("run_id", "seq", "ts", "agent", "event", "tool", "seconds", "turns",
                  "cost_usd", "payload")

# Names that are logins on many machines and also plain words ("square root").
_GENERIC_USERS = frozenset({
    "root", "user", "users", "admin", "administrator", "ubuntu", "runner", "claude",
    "home", "default", "public", "guest", "owner", "system", "docker", "vscode", "code",
    "dev", "test", "build", "app", "node", "python", "math", "manim", "fable",
})
_SECRET_ENV_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL)", re.I)
_SECRET_FIELD = re.compile(r"(key|token|secret|password|passwd|credential|authorization)", re.I)

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"sk-ant-[A-Za-z0-9_\-]{10,}"), "<secret>"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"), "<secret>"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "<secret>"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), "<secret>"),
    (re.compile(r"\bhf_[A-Za-z0-9]{20,}"), "<secret>"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "<secret>"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"), "<secret>"),
    (re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"), "<secret>"),
    (re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}"), "<secret>"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=\-]{16,}"), "Bearer <secret>"),
)
# 32 or more key-like characters after the word key, token, secret or password.
_AFTER_WORD = re.compile(
    r"(?i)(key|token|secret|password|passwd|credential)"
    r"(\s+is\s+|[\s\"'\\:=]{1,8})"
    r"([A-Za-z0-9+/_\-]{32,}={0,2})")
_KEY_LIKE = re.compile(r"[A-Za-z0-9+/=_\-.]{32,}")
_BASE64_BLOB = re.compile(r"[A-Za-z0-9+/=_\-]{512,}")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
# C:\Users\<name>, C:/Users/<name>, C:\\Users\\<name>, /home/<name>, /Users/<name>.
_HOME_PATTERNS = (
    re.compile(r"[A-Za-z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+[^\\/\s\"'<>:|*?]+", re.I),
    re.compile(r"(?<![A-Za-z0-9.])/(?:home|Users)/[^/\s\"'<>:]+"),
)


def _looks_like_key(text: str) -> bool:
    """True for a run of characters that can be a key and is not a path or a word."""
    if not any(c.isdigit() for c in text) or not any(c.isalpha() for c in text):
        return False
    # Base64 uses "+/" or "-_", never both. A string with "/" and "_" is a file path.
    return not ("/" in text and ("_" in text or "-" in text))


def _is_blob(text: str) -> bool:
    """True for encoded data (mixed case and digits), false for a long number or word."""
    head = text[:2000]
    return (any(c.isdigit() for c in head) and any(c.islower() for c in head)
            and any(c.isupper() for c in head))


class Scrubber:
    """Removes secrets and personal identifiers from text."""

    def __init__(self, *, home_dirs: tuple[str, ...] = (), user_names: tuple[str, ...] = (),
                 secrets: tuple[str, ...] = ()):
        homes = sorted({h for h in home_dirs if h and len(h) > 3}, key=len, reverse=True)
        self._homes = [re.compile(r"(?<![A-Za-z0-9.])" + re.escape(h) + r"(?![A-Za-z0-9_\-])", re.I)
                       for h in homes]
        names = sorted({n for n in user_names
                        if n and len(n) >= 3 and n.lower() not in _GENERIC_USERS},
                       key=len, reverse=True)
        self._names = [re.compile(rf"(?<![A-Za-z0-9]){re.escape(n)}(?![A-Za-z0-9])", re.I)
                       for n in names]
        self._secrets = sorted({s for s in secrets if s and len(s) >= 12},
                               key=len, reverse=True)

    @classmethod
    def from_environment(cls) -> "Scrubber":
        """The home folder, the login names and the secret values of this process."""
        names: set[str] = set()
        for variable in ("USERNAME", "USER", "LOGNAME"):
            if os.environ.get(variable):
                names.add(os.environ[variable])
        try:
            names.add(getpass.getuser())
        except Exception:  # noqa: BLE001 - no login name is fine
            pass
        homes: set[str] = set()
        try:
            home = str(Path.home())
            names.add(Path(home).name)
            homes = {home, home.replace("\\", "/"), home.replace("\\", "\\\\")}
        except Exception:  # noqa: BLE001 - no home folder is fine
            pass
        secrets = tuple(value for key, value in os.environ.items()
                        if _SECRET_ENV_NAME.search(key) and value and len(value) >= 12)
        return cls(home_dirs=tuple(homes), user_names=tuple(names), secrets=secrets)

    def text(self, value: str) -> str:
        for secret in self._secrets:
            value = value.replace(secret, "<secret>")
        for pattern, replacement in _SECRET_PATTERNS:
            value = pattern.sub(replacement, value)
        value = _AFTER_WORD.sub(
            lambda m: (m.group(1) + m.group(2) + "<secret>") if _looks_like_key(m.group(3))
            else m.group(0), value)
        value = _EMAIL.sub("<email>", value)
        for pattern in self._homes:
            value = pattern.sub("~", value)
        for pattern in _HOME_PATTERNS:
            value = pattern.sub("~", value)
        for pattern in self._names:
            value = pattern.sub("<user>", value)
        return value


_DEFAULT_SCRUBBER: Scrubber | None = None
_DEFAULT_LOCK = threading.Lock()


def _default_scrubber() -> Scrubber:
    global _DEFAULT_SCRUBBER
    with _DEFAULT_LOCK:
        if _DEFAULT_SCRUBBER is None:
            _DEFAULT_SCRUBBER = Scrubber.from_environment()
        return _DEFAULT_SCRUBBER


def scrub_text(text: str) -> str:
    """``text`` without secrets, e-mail addresses, the home folder and the user name."""
    try:
        return _default_scrubber().text(str(text))
    except Exception:  # noqa: BLE001 - a scrub that fails must not leak the text
        return "<unreadable>"


def _clean_text(value: str, scrubber: Scrubber, limit: int) -> str:
    if value.startswith("data:image/"):
        return "<image omitted>"
    size = len(value)
    if size > _PRE_CLIP:
        value = value[:_PRE_CLIP]
    if size >= 512:
        value = _BASE64_BLOB.sub(
            lambda m: (f"<{len(m.group(0))} chars of base64 omitted>"
                       if _is_blob(m.group(0)) else m.group(0)), value)
    value = scrubber.text(value)
    if len(value) > limit:
        value = value[:limit] + f"... <{size} chars>"
    return value


def clean(value: Any, scrubber: Scrubber | None = None, *, limit: int = CLIP,
          _depth: int = 0, _field: str = "") -> Any:
    """``value`` as JSON data, clipped and scrubbed (see the module text)."""
    scrubber = scrubber or _default_scrubber()
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value if abs(value) < 1 << 63 else _clean_text(str(value), scrubber, limit)
    if isinstance(value, float):
        return value if math.isfinite(value) else repr(value)
    if isinstance(value, str):
        if _field and _SECRET_FIELD.search(_field):
            bare = value.strip()
            if _KEY_LIKE.fullmatch(bare) and _looks_like_key(bare):
                return "<secret>"
        return _clean_text(value, scrubber, limit)
    if isinstance(value, (bytes, bytearray, memoryview)):
        return f"<{len(value)} bytes>"
    if _depth >= _MAX_DEPTH:
        return "<nested too deep>"
    if isinstance(value, dict):
        if value.get("type") == "image":
            return {"type": "image", "data": "<omitted>"}
        out: dict[str, Any] = {}
        for key, item in value.items():
            name = key if isinstance(key, str) else str(key)
            out[_clean_text(name, scrubber, 200)] = clean(
                item, scrubber, limit=limit, _depth=_depth + 1, _field=name)
        return out
    if isinstance(value, (list, tuple, set, frozenset)):
        items = list(value)
        cleaned = [clean(item, scrubber, limit=limit, _depth=_depth + 1, _field=_field)
                   for item in items[:400]]
        if len(items) > 400:
            cleaned.append(f"... <{len(items)} items>")
        return cleaned
    if isinstance(value, Path):
        return _clean_text(str(value), scrubber, limit)
    if hasattr(value, "model_dump"):
        return clean(value.model_dump(), scrubber, limit=limit, _depth=_depth + 1)
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return clean(dataclasses.asdict(value), scrubber, limit=limit, _depth=_depth + 1)
    return _clean_text(repr(value), scrubber, limit)


def _last_seq(path: Path) -> int:
    """The ``seq`` of the last line of an existing trace (0 for a new file)."""
    try:
        if not path.is_file():
            return 0
        with path.open("rb") as handle:
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(max(0, size - 65536))
            tail = handle.read().decode("utf-8", errors="replace")
        for line in reversed(tail.splitlines()):
            try:
                seq = json.loads(line).get("seq")
            except (json.JSONDecodeError, AttributeError):
                continue
            if isinstance(seq, int):
                return seq
        with path.open("rb") as handle:
            return sum(1 for _ in handle)
    except OSError:
        return 0


class TraceWriter:
    """Appends events to a JSONL file. Many threads may call :meth:`emit`."""

    def __init__(self, path: Path, *, run_id: str = ""):
        self.path = Path(path)
        self.run_id = run_id
        self._lock = threading.Lock()
        self._scrubber: Scrubber | None = None
        self._seq = 0
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            # A resumed run continues the numbers of the file that is there.
            self._seq = _last_seq(self.path)
            self._scrubber = Scrubber.from_environment()
        except Exception:  # noqa: BLE001 - the trace must never stop a run
            pass

    def emit(self, agent: str, event: str, /, **fields: Any) -> None:
        """Write one line. A failure is swallowed: this method never raises.

        ``agent`` and ``event`` are positional only, so a field may have one of
        those names (``emit("showrunner", "agent_done", **record.to_dict())``).
        Such a field is written as ``_agent`` or ``_event``.
        """
        try:
            scrubber = self._scrubber or _default_scrubber()
            body: dict[str, Any] = {}
            for name, value in fields.items():
                key = f"_{name}" if name in RESERVED else name
                body[key] = clean(value, scrubber, _field=name)
            head = {"agent": clean(str(agent), scrubber), "event": clean(str(event), scrubber)}
            with self._lock:
                self._seq += 1
                line = {"seq": self._seq, "ts": datetime.now(timezone.utc).isoformat(),
                        "run_id": self.run_id, **head, **body}
                text = json.dumps(line, ensure_ascii=False, default=repr)
                with self.path.open("a", encoding="utf-8", newline="\n") as handle:
                    handle.write(text + "\n")
        except Exception:  # noqa: BLE001 - see the docstring
            pass


def events_path(run_dir: Path) -> Path:
    return Path(run_dir) / TRACE_DIR / EVENTS_FILE


def read_events(run_dir: Path) -> list[dict[str, Any]]:
    """The events of ``run_dir/trace/events.jsonl``. Broken lines are skipped."""
    path = events_path(run_dir)
    if not path.is_file():
        return []
    events: list[dict[str, Any]] = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _number(value: Any, kind: type) -> Any:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return kind(value)
    except (ValueError, OverflowError):
        return None


def export_rows(run_dir: Path) -> list[dict[str, Any]]:
    """One flat row for each event (the columns are :data:`EXPORT_COLUMNS`).

    ``tool``, ``seconds``, ``turns`` and ``cost_usd`` are ``None`` when the
    event has no such field. ``payload`` is the JSON text of all other fields.
    """
    rows: list[dict[str, Any]] = []
    for event in read_events(run_dir):
        tool = event.get("tool")
        flat = {"seq", "ts", "run_id", "agent", "event", "tool", "seconds", "turns", "cost_usd"}
        payload = {key: value for key, value in event.items() if key not in flat}
        rows.append({
            "run_id": str(event.get("run_id") or ""),
            "seq": _number(event.get("seq"), int),
            "ts": str(event.get("ts") or ""),
            "agent": str(event.get("agent") or ""),
            "event": str(event.get("event") or ""),
            "tool": tool if isinstance(tool, str) else None,
            "seconds": _number(event.get("seconds"), float),
            "turns": _number(event.get("turns"), int),
            "cost_usd": _number(event.get("cost_usd"), float),
            "payload": json.dumps(payload, ensure_ascii=False, sort_keys=True),
        })
    return rows


def write_export(run_dir: Path, out: Path) -> int:
    """Write the rows of :func:`export_rows` to ``out`` as JSONL. Returns the row count."""
    rows = export_rows(run_dir)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows)
