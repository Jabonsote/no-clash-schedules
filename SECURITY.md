# Security

This project is a local schedule-optimization prototype (no production service).

## Reporting
If you find a vulnerability (unsafe file handling, CSV/HTML injection, data exposure), do not open a public issue with exploit details. Report it privately to the repository maintainer.

- Include: description, reproduction steps, impact, and a suggested fix if possible.

## Scope and practices
- Input CSV/JSON is treated as untrusted; import/export should escape CSV formulas and HTML.
- No real personal data should be committed.
- Dependencies should be kept reasonably up to date (`pip` / `ruff` / `pytest`).
