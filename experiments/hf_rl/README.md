# Hugging Face Silo Visual-Improvement RL Experiment

This experiment runs **100% inside the Hugging Face ecosystem** with zero
Prime Intellect or Weights & Biases dependencies:

- **Environment**: `environments/hf_manim_openenv/` (OpenEnv FastAPI/WebSocket server & HF Space)
- **Datasets & Traces**: Hugging Face Datasets (`HarleyCooper/math-to-manim-neon-rl` & `HarleyCooper/math-to-manim-rl-traces`)
- **Trainer**: Hugging Face TRL `GRPOTrainer` (`report_to="trackio"`)
- **Tracing & Metrics**: Trackio Space (`HarleyCooper/math-to-manim-trackio`) + JSONL trace ledger
- **Compute**: Local GPU or Hugging Face Jobs (`hf jobs`)

Use `python scripts/hf_visual_experiment.py --help` to run `prepare`, `validate`,
`push-dataset`, `push-space`, `eval`, `train`, and `compare`.
