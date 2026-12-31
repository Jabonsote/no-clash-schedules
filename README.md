# No-Clash Schedules

Build valid schedules (school / hospital / exams) and choose a trade-off from a **Pareto front**.

**[🟢 Live demo](https://jabonsote.github.io/no-clash-schedules/)** — click a Pareto point, inspect the schedule, compare options.

## What it does
- Builds a feasible timetable with **CP-SAT** (30 hard rules: no clashes, capacity, availability, shifts, labs, accessibility, completeness).
- Improves it with **LNS + NSGA-III/SMS-EMOA** and compares **MOEA/D / RVEA** (same budget).
- Shows multiple valid options so a person picks a trade-off (not one hidden “best”).
- JSON kit + shadow mode.

## Real context
- Mexico public cases (UNAM/IPN/CONALEP/CECyT): schedule waves, short enrollment windows, unassigned slots (`VACANTE`), 2 shifts. See [`docs/real-cases.md`](docs/real-cases.md).
- Real data (public/anonymized): 57 UNAM FI schedule rows + 60 UNAM FM group-capacity rows + [`data/real/mexico_bridge.json`](data/real/mexico_bridge.json). No single public source gives a complete campus dataset, so optimization uses a synthetic Mexican-structure instance.

## Evidence (synthetic, reproducible)
- `data/results.json` (seed 42): baseline breaks hard rules; generated schedule passes all 30. One selected trade-off improves preference/room moves/load balance/room use/backup need but worsens student gaps — the Pareto front shows alternatives.
- `data/benchmark_moea_31.json`: 31 runs/algorithm, same seed pool/budget, HV (2D). No clear winner (NSGA-III, SMS-EMOA, MOEA/D, RVEA) after Holm correction; medians overlap. One case/budget.
- ML: LightGBM demand forecast beat last-value baseline on a time holdout; used only for capacity (not assignment).

## Run
```bash
pip install -r requirements.txt
python3 -m noclash.pipeline
streamlit run noclash/app.py
```
Kit example: `python3 -m noclash.kit noclash/kit/examples/school_template.json --out result.json`

## Limits
Synthetic optimization case. Real public data is fragmented evidence only. MOEA result is not a general winner claim.
