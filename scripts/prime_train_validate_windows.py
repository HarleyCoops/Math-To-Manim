# Run `prime train validate CONFIG` on Windows.
# The Prime CLI (0.32) strips PATHEXT from the environment it gives uv, so uv cannot find git.exe while
# it builds the schema environment. This wrapper keeps PATHEXT. Run it with the Python of the prime tool:
#   & "$env:APPDATA\uv\tools\prime\Scripts\python.exe" scripts\prime_train_validate_windows.py CONFIG.toml
import os, sys
import prime_cli.utils.training_compiler as t
_orig = t._credential_free_environment
t._credential_free_environment = lambda: _orig() | {k: os.environ[k] for k in ("PATHEXT", "ProgramFiles") if k in os.environ}
from prime_cli.main import run
sys.argv = ["prime", "--plain", "train", "validate", sys.argv[1], "--output", "json"]
sys.exit(run())
