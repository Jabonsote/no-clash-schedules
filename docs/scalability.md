# Scalability and clear limits

## Note

This measurement **replicates independent campuses with no coupling between them**. It
shows how model size and compute time grow when adding complete units, but it **does
NOT simulate a single giant campus**, cross-campus travel, shared teachers or rooms, or
resource contention between campuses. Any “scalability” conclusion is bounded to this
experiment.

## Method

- Base instance: `generator.generate_instance(42)` (26 groups, 61 sessions, 11 rooms,
  14 teachers, 220 students, 15 courses, 5 events, 140 historical records).
- `scale_benchmark.instancia_scale_benchmarkda(factor, seed=42)`:
  - For `factor == 1.0` returns the base instance unchanged.
  - For `factor > 1` builds `planteles = ceil(factor)` disjoint copies with IDs
    prefixed `P1-`, `P2-`, ... in `rooms`, `professors`, `courses`, `groups`,
    `students`, `events`, `historical`, and `baseline`; `SessionSpec.id` and
    `Course.prerequisites` are remapped to the same campus.
  - Group fraction per campus `j`: `min(1.0, factor - (j - 1))`; trimming is
    deterministic (first `round(26 * fraction)` groups ordered by ID). Thus,
    `factor = 1.5` gives P1=26 and P2=13 groups (39 total) and `factor = 2.0` gives
    P1=26 and P2=26 (52 total).
  - Resources (rooms, teachers, students, courses, events) of each campus are fully
    replicated and **never shared**; group events and history are limited to retained
    groups in that campus.
  - Everything is serializable with `io.save_instance` / `io.load_instance` (exact round-trip).
- `scale_benchmark.benchmark_scale_benchmark(factores=(1.0, 1.5, 2.0), seed=42, time_limit=30.0)`:
  runs `optimizer.optimize` with the same seed and same budget per factor,
  **without demand forecasting** (to compare the same underlying problem), and validates
  the best front solution with `validator.validate()`.
- Each `EscalaRun` note includes this limitation and real CP-SAT, LNS, and NSGA-II
  counters. No figures are interpolated or invented.

## Real results

Read from `data/benchmark_scale_benchmark.json` (UTC date `2026-12-28T07:21:01+00:00`,
Python 3.12.2, OR-Tools 9.15.6755, NumPy 2.4.6, pymoo 0.6.1.6, Linux x86_64,
seed 42, `time_limit=30.0` per factor):

| Factor | Campuses | Groups | Sessions | Feasible | Front | Time (s) | Best violations | Status | LNS | NSGA-II | Evaluations |
|---:|---:|---:|---:|:---:|---:|---:|---:|:---|---:|---:|---:|
| 1.0 | 1 | 26 | 61 | yes | 56 | 30.266 | 0 | `FEASIBLE` | 124 | 6 | 221 |
| 1.5 | 2 | 39 | 93 | **no** | 0 | 27.593 | -1 (*) | `SIN_FACTIBLE/BASELINE_REPAIR` (`CP-SAT=BASELINE_REPAIR`) | 0 | 0 | 0 |
| 2.0 | 2 | 52 | 122 | yes | 5 | 31.466 | 0 | `FEASIBLE` | 3 | 1 | 20 |

(*) `-1` is the sentinel for “no solution to validate”; it does not mean a solution
with 1 violation. Total time for the three runs: 89.325 s. Both found solutions passed
`validate()` with **0 violations** across the 30 hard rules.

## Where the bottleneck appears

1. **CP-SAT for the feasible seed (critical, non-monotonic bottleneck).**
   `optimize()` reserves up to `min(0.7 * time_limit, 20.0)` s for
   `build_cpsat_feasible`. The model includes a soft position-cost objective, so the
   solver may spend budget improving that solution instead of certifying saturation;
   `_solve_model` discards `UNKNOWN` states. In this run factor 1.5 did not reach a
   feasible seed within budget even though `build_cpsat_feasible(instancia_scale_benchmarkda(1.5), seed=42, time_limit=30.0)`
   did return a valid solution in 14.7 s in a diagnostic test: the instance is not
   infeasible, **the seed-phase time limit is**. In another run with identical seed,
   factors, and budget, all three factors were feasible with fronts of 70, 8, and 1
   solutions (times 29.806, 30.994, and 31.089 s). That variability is reported to avoid
   presenting one run as a scalability guarantee.
2. **LNS / NSGA-II run out of budget.** When CP-SAT consumes the budget, evaluation
   count drops (221 at factor 1.0 vs. 20 at factor 2.0), LNS improvements from 124 to 3,
   and the Pareto front from 56 to 5 solutions. The observable bottleneck as size grows
   is not instance feasibility but **multi-objective exploration depth** under a fixed
   budget: less time remains to propose and validate neighborhoods after the CP-SAT phase.
3. **Validator.** `validate()` is invoked on every candidate evaluation and traverses
   all 30 hard rules (several with pairwise meeting comparison). Its time was not
   isolated with a separate timer, so it is **not claimed** to be the dominant bottleneck;
   it is measured that all 30 rules are fully checked on the best solution of each run.

## When to decompose

- **By campus:** useful when sites do not share teachers, rooms, or students (exactly
  this experiment's assumption). Decomposition is *exact*: solving each campus separately
  (even in parallel) yields the same quality as solving the union, with smaller
  subsystems and a per-site front. It is not valid when teachers travel between sites or
  rooms are shared; that would require coupling constraints this model **does not implement**.
- **By shift (M/V):** can help shrink the model when CP-SAT is the bottleneck, but it is
  **approximate**: rule H12 (buffer between shifts in the same room) and weekly teacher
  load (H09) couple morning and afternoon, so an explicit reconciliation or relaxation
  step is required. Not measured in this benchmark.

## Measurement limits

- 100% synthetic and reproducible data; no real institutional data.
- Only factors 1.0, 1.5, and 2.0 were measured (up to 2 campuses and 122 sessions),
  one seed and one hardware setup. No asymptotic complexity or behavior at 10 or 100
  campuses is inferred.
- Times depend on wall clock and machine load; CP-SAT with `num_workers=1` and time
  limits can give different results across runs even with the same seed. To reproduce the
  table, use `python3 -m noclash.scale_benchmark` and read the generated JSON.
- Demand forecasting (`demand_ml`), contingencies, and cross-campus interaction are not
  included in the benchmark. Therefore these numbers **do not** support claims about a
  single large campus or cross-campus travel.