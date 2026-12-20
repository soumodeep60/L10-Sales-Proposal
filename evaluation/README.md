# Evaluation

The evaluator agent reads this repo every evening at 5:25 pm IST on the commit tagged `dayN-submit`.

1. It runs the automated checks in `progress/checks.yaml` (the same ones `python tools/check_progress.py` runs).
2. An LLM reviewer reads your changes since the `dayN` branch and scores the reviewer checks, citing `file:line`.
3. It commits `reports/dayN.md` and opens one GitHub issue per weak area, labelled `dayN` and `weak-area`.

Each check scores 0 (missing), 1 (partial) or 2 (done); 10 checks = /20 per day.
Fix an issue with a commit that mentions it (for example `fixes #4`); the next run checks it again.
