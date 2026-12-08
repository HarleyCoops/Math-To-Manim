"""Run the Studio pipeline on prompt.txt in this folder (agents mode).

    .venv\\Scripts\\python.exe papers\\abc-rationals\\run_studio.py
"""

import json
from pathlib import Path

from studio.machine import run_film
from studio.runtime import get_runtime

question = Path(__file__).with_name("prompt.txt").read_text(encoding="utf-8")
manifest = run_film(question, runtime=get_runtime(None))
print(json.dumps({key: manifest.get(key) for key in (
    "run_id", "status", "title", "film", "film_seconds", "contact_sheet", "error")}, indent=2))
