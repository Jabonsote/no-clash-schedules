# Contributing

This is a small portfolio demo. Useful contributions improve clarity, reproducibility, or real bug fixes.

## Before opening an issue
- Read the [README](README.md) and [problem definition](docs/problem.md).
- For bugs, include steps to reproduce, expected vs. actual behavior, and the command/output.
- Do not add real personal data. Public data must be anonymized and documented in `data/real/README.md`.

## Local setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e ".[dev]"
python3 -m pytest -q
python3 -m ruff check .
```

## Project rules
- **Hard rules = deterministic validator.** Do not hide a violation by relaxing `validator.py`.
- **Traceable claims:** numbers in README/docs should come from a reproducible JSON/artifact or be labeled synthetic.
- **No PII:** no real names, emails, IDs, or sensitive data.

## Pull requests
1. Create a branch from `main`.
2. Keep the change focused.
3. Run tests/lint.
4. Describe the change, why, and how it was verified.
