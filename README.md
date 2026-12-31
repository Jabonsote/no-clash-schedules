# No-Clash Schedules

Build valid schedules for schools, hospitals, or exams, then choose from a **Pareto front** of trade-offs.

> **[🟢 Try the live demo](https://jabonsote.github.io/no-clash-schedules/)** — click a Pareto point, inspect the schedule, compare options, and pick a trade-off.

## What it does
- Builds a feasible timetable with **CP-SAT** (hard rules H01–H30: no clashes, capacity, availability, shifts, labs, accessibility, completeness).
- Improves it with **LNS + NSGA-III/SMS-EMOA** and compares **MOEA/D** and **RVEA** under the same budget.
- Shows multiple valid options (Pareto front) so a person can pick a trade-off (priorities or knee point), instead of one hidden "best" answer.
- Includes a JSON kit (school / hospital shifts / exams) and shadow mode.

## Real context
- **Mexico (primary):** public cases from UNAM, IPN, CONALEP, CECyT (wave-based changes, short enrollment windows, unassigned slots like `VACANTE`, two-shift shared resources). See [`docs/real-cases.md`](docs/real-cases.md).
- **Real data used:** 57 UNAM FI schedule rows (`data/real/unam_fi_horarios_2026_1_I.csv`) + 60 UNAM FM group-capacity rows (`data/real/unam_fm_cupo_grupos_2017.csv`) + source bridge (`data/real/mexico_bridge.json`). Public/anonymized. No single public source gives enrollment + room capacity + teacher availability + equipment for the same campus, so optimization runs on a **synthetic instance that simulates Mexican structure** (2 shifts, shared rooms/labs).
- **Other countries:** university course timetabling (ITC) and nurse rostering (INRC) use the same pattern (hard constraints + optimization + human decision), with different local context.

## Demo
**[▶ Open the interactive demo (GitHub Pages)](https://jabonsote.github.io/no-clash-schedules/)** — explore the schedule, click Pareto points, compare options.

- Local interactive: `streamlit run noclash/app.py`
- Static source: `site/index.html`

![Pipeline](docs/pipeline.svg)

![MOEA comparison](docs/moea-results.svg)

## Quick start
```bash
pip install -r requirements.txt
python3 -m noclash.pipeline      # build results
streamlit run noclash/app.py     # open interactive demo
```

Run a kit example:
```bash
python3 -m noclash.kit noclash/kit/examples/school_template.json --out result.json
```

## Evidence (synthetic case, reproducible artifacts)
- `data/results.json` (seed 42): baseline breaks hard rules; generated schedule passes all 30. In the selected solution, teacher preference, room changes, workload balance, room use, and backup-room need improve; student gaps get worse. The Pareto front shows other valid options.
- `data/benchmark_moea_31.json`: 31 runs per algorithm, same starting point and budget, compared by HV (2D). No clear winner among NSGA-III, SMS-EMOA, MOEA/D, RVEA (results overlap; pairwise differences not significant after Holm correction). One synthetic case, one budget.
- `data/seed_benchmark.json`: 10/10 seeds produce a valid schedule.
- ML (`data/results.json`): demand forecast (LightGBM) beat the naive last-value baseline on a time holdout, so it is used only to set group capacity. It does not assign schedules.

## How to review / use
1. Run `streamlit run noclash/app.py`.
2. Upload a JSON (or use `noclash/kit/examples/school_template.json`), run, and check rule violations.
3. Click a point on the Pareto front to inspect that schedule; compare two options.
4. Change priorities (decision maker) and export (JSON/CSV/ICS/HTML). Shadow mode tests changes without replacing the base schedule.

## Limits
- Optimization case is synthetic (Mexican structure). Real public data is evidence only; no single public source gives one complete campus dataset.
- MOEA comparison is on one synthetic case/budget (HV 2D, same reference/seed pool). No general winner claim.

## Quality
```bash
python3 -m pytest -q
python3 -m ruff check .
```

