# No-Clash Schedules (Horarios-Pareto)

Build **valid schedules** (0 hard-rule violations) for schools, hospitals, or exams, then choose the best option from a **Pareto front** of trade-offs.

## Why
Scheduling fails in real life because of hard conflicts (room/teacher/group clashes, capacity, availability, shifts) and conflicting goals (fewer student gaps vs. better room use vs. teacher preferences). This project makes those trade-offs explicit and auditable.

**30 hard rules:** every solution must pass H01–H30 (no clashes, capacity, availability, shifts, labs, accessibility, completeness). See [`docs/reglas_duras_30.svg`](docs/reglas_duras_30.svg).

## What it does
- Generates a feasible timetable with **CP-SAT** (satisfies all 30 hard rules) and improves it with **LNS + NSGA-III/SMS-EMOA** (indicator-based). For evidence, it also compares **MOEA/D** and **RVEA** under the same budget.
- Returns multiple valid solutions (Pareto front) instead of one “perfect” answer.
- Lets a human decision maker pick by priorities (students/teachers/operations/custom) or knee point.
- Supports other domains via a JSON kit (school / hospital shifts / exams) and **shadow mode** (test changes without touching the official schedule).

## Real context
- **Mexico (primary):** public cases show wave-based schedule changes (UNAM), short enrollment windows (IPN), unassigned slots like `VACANTE` (CONALEP), and two-shift shared resources (CECyT/secondary). Sources/rule mapping: [`docs/CASOS-REALES.md`](docs/CASOS-REALES.md).
- **Real data used (honest):** 57 UNAM FI schedule rows (`data/real/unam_fi_horarios_2026_1_I.csv`) + 60 UNAM FM group-capacity rows (`data/real/unam_fm_cupo_grupos_2017.csv`), public/anonymized, plus Mexico source bridge (`data/real/puente_mexico.json`). Still fragmented: no single public source gives enrollment + room capacity + teacher availability + equipment for the same campus. The optimizer runs on a **synthetic instance that simulates Mexican structure** (2 shifts, shared rooms/labs). No invented data.
- **Other countries (same problem, different context):** university course timetabling (ITC benchmarks) and nurse rostering (INRC) use the same pattern—hard constraints + optimization + human decision—but Mexico adds shift-based secondary/prepa scheduling and fragmented public data.

## Demo / visualization
- Interactive (recommended): `streamlit run horarios_pareto/app.py` — schedule grid, Pareto front (click a point to inspect), Decision Maker, rules audit, real-data bridge.
- Static: open `site/index.html`.

![Results summary](docs/resultados_resumen.svg)

![Pipeline](docs/pipeline_animado.svg)

![ML evidence](docs/ml_evidencia.svg)

![MOEA comparison (31 runs/algorithm, consolidated non-dominated front, HV 2D)](docs/moea_31_resultados.svg)

## Quick start
```bash
pip install -r requirements.txt
python3 -m horarios_pareto.pipeline          # generates data/resultados.json
streamlit run horarios_pareto/app.py         # upload JSON, run, see progress + schedule + Pareto + decision maker
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out /tmp/result.json
```

Dataset template (fill and run): `horarios_pareto/kit/ejemplos/plantilla_horario_escolar.json` (school instance) or `horarios_pareto/kit/ejemplos/*.json` (hospital/exams kit).

## Evidence (reproducible, with trade-offs)
- `data/resultados.json` (seed 42): **485 → 0 hard-rule violations** across 30 hard rules. Trade-offs (baseline → selected valid solution): teacher-preference 33.5→2.5, room changes 462→142, load std 4.68→2.67, room efficiency 2.00→1.92, fragility 0.463→0.267; student gaps 0.049→0.399 (worse in this pick — that’s why a Pareto front is shown).
- `data/benchmark_semillas.json`: 10/10 seeds valid (0 violations).
- `data/benchmark_moea_31.json` (+ CSVs/POFs): 31 paired runs/algorithm, same feasible seed pool, consolidated non-dominated front, **HV 2D only**. Statistical test (Friedman + Wilcoxon-Holm): global p=0.0075, but **no pairwise difference remains significant after Holm correction** (smallest adjusted p=0.0546); medians/IQR overlap (0.53057–0.53060) => **no clear winner**. Limitation: one synthetic instance/budget.
- ML: LightGBM demand forecast used only when it beats baseline; DL surrogate tested and discarded (negative result reported).

![30 hard rules](docs/reglas_duras_30.svg)

## What an institution can do
1. Fill/export data in the JSON kit format (groups, teachers, rooms, availability/preferences).
2. Generate a feasible schedule and review the rule audit.
3. Compare Pareto trade-offs and pick a solution (DM).
4. Test changes in shadow mode and export (JSON/CSV/ICS/HTML).

## Quality
```bash
python3 -m pytest -q
python3 -m ruff check .
```

Portfolio/demo project. Not a production school system.
