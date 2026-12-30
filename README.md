# No-Clash Schedules

Build valid schedules for schools, hospitals, or exams, then choose from a **Pareto front** of trade-offs.

## Why
Scheduling fails in real life because of hard conflicts (room/teacher/group clashes, capacity, availability, shifts) and conflicting goals (fewer student gaps vs. better room use vs. teacher preferences). This project makes those trade-offs explicit and auditable.

**Hard rules (H01–H30):** no clashes, capacity limits, availability, shifts, labs, accessibility, completeness.

## What it does
- Builds a feasible timetable with **CP-SAT**, then improves it with **LNS + NSGA-III/SMS-EMOA**. It also compares **MOEA/D** and **RVEA** under the same budget.
- Returns multiple valid solutions (Pareto front), not one answer.
- Lets a decision maker pick by priorities or knee point.
- Includes a JSON kit (school / hospital shifts / exams) and **shadow mode**.

## Real context
- **Mexico (primary):** public cases from UNAM, IPN, CONALEP, CECyT (wave-based changes, short enrollment windows, unassigned slots like `VACANTE`, two-shift shared resources). See [`docs/real-cases.md`](docs/real-cases.md).
- **Real data used:** 57 UNAM FI schedule rows (`data/real/unam_fi_horarios_2026_1_I.csv`) + 60 UNAM FM group-capacity rows (`data/real/unam_fm_cupo_grupos_2017.csv`) + source bridge (`data/real/mexico_bridge.json`). Public/anonymized. No single public source gives enrollment + room capacity + teacher availability + equipment for the same campus, so optimization runs on a **synthetic instance that simulates Mexican structure** (2 shifts, shared rooms/labs).
- **Other countries:** university course timetabling (ITC) and nurse rostering (INRC) use the same pattern (hard constraints + optimization + human decision), with different local context.

## Demo
- Interactive: `streamlit run noclash/app.py` (schedule grid, Pareto front, decision maker, rule check).
- Static: open `site/index.html`.

![Pipeline](docs/pipeline.svg)

![MOEA comparison](docs/moea-results.svg)

## Quick start
```bash
pip install -r requirements.txt
python3 -m noclash.pipeline      # build results
streamlit run noclash/app.py     # open interactive demo
```

Optional (run a kit example):
```bash
python3 -m noclash.kit noclash/kit/examples/school_template.json --out result.json
```

## Evidence
- `data/results.json` (seed 42): the baseline schedule breaks hard rules; the generated one passes all 30. It improves teacher preference, room changes, workload balance, room use, and backup-room need, but makes student gaps worse in that pick — so the Pareto front offers other valid trade-offs.
- `data/benchmark_moea_31.json`: 31 runs per algorithm, same starting point and budget, compared by HV (2D). The statistical test shows no clear winner among NSGA-III, SMS-EMOA, MOEA/D, and RVEA (results overlap; pairwise differences are not significant after correction). One synthetic case.
- ML: demand forecast (LightGBM) beat the naive “last known value” baseline on a time holdout, so it is used only to set group capacity (not to assign schedules).

## For an institution
1. Fill the JSON kit (groups, teachers, rooms, availability/preferences).
2. Generate a schedule and review the rule check.
3. Compare Pareto options and pick one.
4. Test in shadow mode and export (JSON/CSV/ICS/HTML).

## Quality
```bash
python3 -m pytest -q
python3 -m ruff check .
```

