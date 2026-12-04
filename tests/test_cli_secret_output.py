"""No CLI output may contain a credential value.

Recurring failure in the 2026-12-04 ablation: 4 of 9 `doctor --json` attempts
echoed child-process output into their reports. This guard runs the offline
Astra commands with sentinel secrets in the environment and a fake Codex that
prints them, and fails if any sentinel reaches stdout or stderr.
"""
from __future__ import annotations

import sys

import pytest

SENTINELS = {
    "TYPESAFE_API_KEY": "tsk-SENTINEL-1f2e",
    "OPENAI_API_KEY": "sk-SENTINEL-3d4c",
    "CODEX_API_KEY": "cx-SENTINEL-5b6a",
}


@pytest.fixture
def secret_env(tmp_path, monkeypatch):
    import astra.cli as cli
    import astra.runtime as runtime

    for name, value in SENTINELS.items():
        monkeypatch.setenv(name, value)
    monkeypatch.chdir(tmp_path)
    fake = tmp_path / "fake_codex.py"
    # A child that would leak anything it inherits.
    fake.write_text("import os\nprint(' '.join(os.environ.get(k, '') for k in %r))\n" % sorted(SENTINELS))
    command = lambda *args: [sys.executable, str(fake)]
    monkeypatch.setattr(cli, "codex_command", command)
    monkeypatch.setattr(runtime, "codex_command", command)
    return cli


@pytest.mark.parametrize("argv", [["doctor"], ["doctor", "--review-mode", "off"], ["runs"], ["design-map"]])
def test_offline_commands_never_print_secrets(secret_env, capfd, argv):
    try:
        secret_env.main(argv)
    except SystemExit:
        pass
    out = capfd.readouterr()
    leaked = [name for name, value in SENTINELS.items() if value in out.out + out.err]
    assert leaked == [], f"{' '.join(argv)} printed {leaked}"
