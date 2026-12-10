"""Keep the computer awake while a film is made.

A run takes a long time. A PC that goes to sleep stops the agent sessions
and the renders. ``keep_awake`` asks the system to stay awake for the time
of the ``with`` block. It does not change a system setting. The request
ends when the block ends or when the process ends.

Limit: a closed laptop lid can still put the PC to sleep. Keep the lid open,
or continue the run with ``math-to-manim-fable resume``.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
from contextlib import contextmanager
from typing import Iterator

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_AWAYMODE_REQUIRED = 0x00000040

#: Seconds between two renewals of the Windows request.
RENEW_SECONDS = 30.0
#: Seconds to wait for the helper thread at the start and at the end.
_HANDSHAKE_SECONDS = 5.0


class _WindowsAwake:
    """One helper thread that holds the Windows execution state.

    The execution state belongs to the thread that sets it. The helper thread
    sets it, renews it, and clears it before it ends.
    """

    def __init__(self, reason: str) -> None:
        self.active = False
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._thread = threading.Thread(
            target=self._work, name=f"fable-keep-awake {reason}".strip(), daemon=True)

    def start(self) -> bool:
        self._thread.start()
        self._ready.wait(_HANDSHAKE_SECONDS)
        return self.active

    def stop(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(_HANDSHAKE_SECONDS)

    def _work(self) -> None:
        try:
            import ctypes

            set_state = ctypes.windll.kernel32.SetThreadExecutionState  # type: ignore[attr-defined]
            try:
                set_state.argtypes = [ctypes.c_uint]
                set_state.restype = ctypes.c_uint
            except Exception:  # noqa: BLE001 - the default types also work
                pass
            flags = ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
            # The call returns the previous state; 0 means that it failed.
            self.active = bool(set_state(flags))
            if not self.active:
                # Some PCs refuse away mode. The plain request is enough.
                flags = ES_CONTINUOUS | ES_SYSTEM_REQUIRED
                self.active = bool(set_state(flags))
        except Exception:  # noqa: BLE001 - keep-awake must never stop a run
            self.active = False
            self._ready.set()
            return
        self._ready.set()
        try:
            while not self._stop.wait(RENEW_SECONDS):
                set_state(flags)
        except Exception:  # noqa: BLE001
            pass
        finally:
            try:
                set_state(ES_CONTINUOUS)
            except Exception:  # noqa: BLE001
                pass


def _start_caffeinate() -> "subprocess.Popen[bytes] | None":
    """Start ``caffeinate -i`` (macOS). It ends when this process ends."""
    binary = shutil.which("caffeinate")
    if not binary:
        return None
    try:
        return subprocess.Popen(
            [binary, "-i", "-w", str(os.getpid())],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:  # noqa: BLE001
        return None


def _stop_process(process: "subprocess.Popen[bytes]") -> None:
    try:
        process.terminate()
        process.wait(_HANDSHAKE_SECONDS)
    except Exception:  # noqa: BLE001
        try:
            process.kill()
        except Exception:  # noqa: BLE001
            pass


@contextmanager
def keep_awake(reason: str = "") -> Iterator[bool]:
    """Ask the system not to sleep inside the ``with`` block.

    It yields ``True`` when a method is active and ``False`` when none is.

    - Windows: ``SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED |
      ES_AWAYMODE_REQUIRED)`` in a helper thread. The thread renews the request
      every 30 seconds and clears it at the end.
    - macOS: a ``caffeinate -i`` child process.
    - Other systems: nothing is done.

    The function itself never raises. An error in the block passes through. It
    does not change a system setting. The display can still go dark.

    Limit: a closed laptop lid can still put the PC to sleep. The run then
    stops. ``math-to-manim-fable resume`` continues it.
    """
    windows: _WindowsAwake | None = None
    process: "subprocess.Popen[bytes] | None" = None
    active = False
    try:
        if sys.platform == "win32":
            windows = _WindowsAwake(reason)
            active = windows.start()
        elif sys.platform == "darwin":
            process = _start_caffeinate()
            active = process is not None
    except Exception:  # noqa: BLE001 - keep-awake must never stop a run
        active = False
    try:
        yield active
    finally:
        try:
            if windows is not None:
                windows.stop()
            if process is not None:
                _stop_process(process)
        except Exception:  # noqa: BLE001
            pass
