---
name: verify
description: Run the app and click through it to confirm a change works. Use before commits.
---

Goal: see the change work in the running app. Passing tests can miss real breakage.

If the placeholders below are still empty, work them out from the README and package
files, confirm they work, and fill them in.

- Install: `uv sync`
- Start: No server. Needs Ollama running for real runs.
- Click through: `scripts/check.sh` passes; `scripts/run.sh --model qwen3:8b --epochs 1 --scenarios control-buy --log-dir logs-smoke` finishes; `uv run python -m scripts.report --logs logs-smoke --out logs-smoke` writes RESULTS.md.

Exercise the flow the change touched, with a browser tool for UI or curl for an API.
Report what you saw. If you could not run it, say so. Stop the server afterwards.
