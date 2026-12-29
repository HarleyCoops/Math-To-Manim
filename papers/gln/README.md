# gln explainers

Inputs of three Mythos-chain films about the Lean library `gln` (copy of `constantterm/gln`, commit `9924a35`, Apache 2.0).

- `prompt_*.txt`: the prompt of each run. It is the request word for word, then source text. The prompts of films 2 and 3 also have a section about the look, added at 17:40 UTC on 29 December 2026, after the first drafts of film 1.
- `anc/gln_numbers.py`, `anc/gln_numbers.json`: known examples computed for the films. They do not test the library.
- `run_queue.ps1`: runs the three films one after another; status in `runs/gln_queue/status.log`.
