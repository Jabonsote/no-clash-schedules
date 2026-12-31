# Multi-Seed Pipeline Validation

## Method

- Reproducible command: `python3 -m noclash.seed_benchmark` (writes `data/seed_benchmark.json` in UTF-8 with `ensure_ascii=False`). No network.
- For each seed in `(1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)`, run `pipeline.run_pipeline(seed=s, time_limit=30.0)` once: generate the synthetic instance with `generate_instance(s)`, forecast enrollment with `demand_ml.train_demand_model` (temporal split, LightGBM vs "last known value", clamped by the largest room actually compatible with each group), build the front with `optimizer.optimize` (CP-SAT → LNS → NSGA-III/SMS-EMOA, `num_workers=1`, **wall-clock** budget), train and compare DL surrogate against LightGBM, and audit baseline and best solution with `validator.validate` over **30 hard rules H01–H30**.
- `runtime_s` is `optimization.runtime_s` (optimization phase time, bounded by `time_limit`); each row `note` also includes total `run_pipeline` time (adds ML, optimization, and DL).
- `hv_2d` is 2D hypervolume over the **fixed objective pair** `('eficiencia_salas', 'fragilidad')`, recorded in `metrics["hv_objectives"]`, with reference point `(1.1, 1.1)`. Because it is fixed and independent of the attained front, all ten runs are comparable on that pair.
- `valid=True` requires simultaneously non-empty front, `best_report.valid == True`, `violations_best == 0`, and `optimization.validated == True`. If `run_pipeline` throws an exception or there is no front, the seed is **not omitted**: it is recorded with `valid=False`, exact reason in `note`, and `-1` / `-1.0` as "not measured" sentinel (no invented figures).
- Actual environment (read from `meta` in `data/seed_benchmark.json`): UTC date `2026-12-29T05:31:08+00:00`, Python 3.12.2, OR-Tools 9.15.6755, pymoo 0.6.1.6, LightGBM 4.6.0, Linux x86_64, seeds `(1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)`, `time_limit=30.0 s` per seed.

## Real table for the 10 seeds

All figures come from `runs` in `data/seed_benchmark.json` (no extra rounding beyond JSON).

| Seed | `valid` | `baseline_violations` | `best_violations` | `front_size` | `mae_ml` | `mae_ml_baseline` | `uses_model` | `mae_dl` | `mae_lgbm` | `uses_dl` | `runtime_s` | `hv_2d` |
|---:|:---:|---:|---:|---:|---:|---:|:---:|---:|---:|:---:|---:|---:|
| 1 | yes | 483 | 0 | 46 | 0.7583 | 1.0857 | yes | 0.00535 | 0.00458 | no | 29.966 | 0.540708 |
| 2 | yes | 500 | 0 | 92 | 0.8681 | 1.0571 | yes | 0.00547 | 0.00516 | no | 30.069 | 0.546025 |
| 3 | yes | 490 | 0 | 31 | 1.0604 | 1.3143 | yes | 0.00462 | 0.00432 | no | 29.831 | 0.537865 |
| 4 | yes | 491 | 0 | 46 | 0.9987 | 1.2857 | yes | 0.00559 | 0.00546 | no | 29.976 | 0.524916 |
| 5 | yes | 492 | 0 | 52 | 0.8682 | 1.1429 | yes | 0.00485 | 0.00457 | no | 30.025 | 0.528855 |
| 6 | yes | 496 | 0 | 22 | 0.8906 | 1.2571 | yes | 0.00510 | 0.00505 | no | 29.860 | 0.522256 |
| 7 | yes | 498 | 0 | 70 | 0.9300 | 1.2571 | yes | 0.00463 | 0.00447 | no | 30.178 | 0.533709 |
| 42 | yes | 485 | 0 | 67 | 0.8043 | 1.0000 | yes | 0.00483 | 0.00461 | no | 29.869 | 0.527701 |
| 99 | yes | 485 | 0 | 61 | 0.8881 | 1.1143 | yes | 0.00529 | 0.00493 | no | 29.983 | 0.544535 |
| 2026 | yes | 484 | 0 | 25 | 0.9349 | 1.2000 | yes | 0.00484 | 0.00447 | no | 29.602 | 0.542864 |

Verifiable per-note details (actual solver status and counters):

| Seed | `CP-SAT` | LNS | NSGA-III/SMS-EMOA | Evaluations | `run_pipeline` time (s) | DL decision |
|---:|:---|---:|---:|---:|---:|:---|
| 1 | `FEASIBLE` | 153 | 11 | 305 | 34.030 | discarded |
| 2 | `FEASIBLE` | 166 | 11 | 365 | 33.795 | discarded |
| 3 | `FEASIBLE` | 19 | 9 | 106 | 50.650 | discarded |
| 4 | `FEASIBLE` | 182 | 10 | 232 | 34.310 | discarded |
| 5 | `FEASIBLE` | 127 | 9 | 296 | 34.499 | discarded |
| 6 | `FEASIBLE` | 14 | 10 | 78 | 56.375 | discarded |
| 7 | `FEASIBLE` | 170 | 9 | 264 | 34.348 | discarded |
| 42 | `FEASIBLE` | 138 | 6 | 222 | 34.592 | discarded |
| 99 | `FEASIBLE` | 174 | 13 | 315 | 34.915 | discarded |
| 2026 | `FEASIBLE` | 44 | 13 | 113 | 42.459 | discarded |

Seed 42 in this benchmark (front 67, `hv_2d` 0.527701, 222 evaluations) differs from the frozen base run in `data/results.json` (front 42, `time_limit=25.0`): same generator and seed, but different budget and different wall-clock load. This variation is documented, not hidden.

## Fixed finding: root cause for seed 2026

In a previous validation, `run_pipeline(seed=2026, time_limit=30.0)` failed after ~1 s with `RuntimeError` ("optimizer returned no solution in the Pareto front"; message text is in Spanish in code). Diagnosis showed this was **not clock exhaustion**: the CP-SAT model with forecast was `INFEASIBLE` in ~0.2 s, while without forecast it was `OPTIMAL`. The root cause was in `demand_ml._capacity_bound`: it capped forecast enrollment by *global* shift max capacity (45), ignoring that groups with lab sessions and `needs_accessible` students only have accessible labs with capacity **24**. The model forecast 25 students in `G02` and `G24`, leaving empty CP-SAT domains.

**Fix:** cap forecast to the largest capacity of a room *actually compatible* with each group (shift H23, equipment H06, lab H07, accessibility H16), documenting each clip in `DemandResult.note` (e.g., `G02 25→24`, `G24 25→24`). With this fix, **all 10 seeds validate** with 0 violations, and the `hv_2d` pair is fixed to `('eficiencia_salas', 'fragilidad')` to make runs comparable.

## Dispersion analysis: what varies and why

1. **The synthetic instance changes with seed.** `generate_instance(s)` produces different enrollments, availability, events, history, and baseline: that is why `baseline_violations` ranges from **483 to 500** and baseline MAE from **1.0000 to 1.3143**. The model-chosen forecast (`uses_model=True` in all 10 runs) also changes expected enrollment per group and, with it, H05/H21 capacity constraints.
2. **Wall-clock budget governs exploration depth.** `optimize()` sets a time window (`min(0.7 * time_limit, 20.0)` for CP-SAT seed) and splits the rest between LNS and NSGA-III/SMS-EMOA until the limit. With 30 s, optimization runs finish between **29.602 and 30.178 s** but perform between **78 and 365 evaluations**, **14 to 182 LNS improvements**, and **6 to 13 NSGA-III/SMS-EMOA improvements**. Hence front dispersion (**22 to 92 solutions**) and `hv_2d` (**0.522256 to 0.546025**). This variability is exploration-related, not correctness-related; total `run_pipeline` time (33.795–56.375 s) also includes ML and DL.
3. **What does NOT change: 0 violations in all 10 runs.** All pass `validate()` with **0 H01–H30 violations** against 483–500 from the simulated manual baseline (100% reduction), because no solution is published without passing the deterministic validator.
4. **ML and DL adoption by rule, not trend.** Tabular ML beats its baseline in all 10 runs (`uses_model=True`; e.g., 0.7583 vs 1.0857 in seed 1). The MLP surrogate **does not beat LightGBM in any of the 10** and is discarded in all with its MAE recorded, in line with `docs/DECISIONES.md` (ADR-3): no stable DL advantage on this scale.

## Verified acceptance criteria

| Criterion | Verification over `data/seed_benchmark.json` | Result |
|---|---|---|
| All 10 seeds recorded, no hidden failures | `summary.total_runs == 10`, `summary.invalid_seeds == []` | ✅ |
| Zero violations in best solution of each seed | `best_violations == 0` and `valid == True` in all 10 | ✅ (10/10) |
| Audit of 30 hard rules and improvement vs baseline | `baseline_violations` 483–500 → `best_violations` 0 | ✅ |
| Non-dominated front, comparable hypervolume, bounded time | `front_size` 22–92, `hv_2d` 0.522256–0.546025 (fixed pair), `runtime_s` 29.602–30.178 | ✅ |
| ML with temporal split vs explicit baseline | `uses_model == True` and `mae_ml < mae_ml_baseline` in all 10 | ✅ |
| DL measured and clearly discarded | `uses_dl == False` in all 10, with `mae_dl` and `mae_lgbm` recorded | ✅ |
| No network, no personal data, real metadata | `meta` with python/ortools/pymoo/lightgbm/seeds/budget/date; tests block `socket.create_connection` | ✅ |
| Consistency with `docs/scalability.md` | Same sensitivity to CP-SAT and wall-clock budget; limits and negatives reported without interpolation | ✅ |

## What CANNOT be claimed

- **Synthetic data in optimization.** No figure in this table describes a real institutional schedule: the instance is generated with `generate_instance`, the "baseline" is a simulated manual greedy-first-fit schedule without validation, and there is no personal student data. `data/real/` contains 57 real public UNAM FI rows only as ingestion and informative-audit demo, not as benchmark input.
- **One instance family only.** Always a synthetic two-shift high school (26 groups, 61 sessions, 11 rooms, 14 teachers, 220 students, 30 rules). Do not extrapolate to other schools, different rules, single large campuses, or cross-site transfers; see limits in [`docs/scalability.md`](scalability.md).
- **No institutional validation.** No agreement, authorization, or comparison against a real school's current schedule; therefore no claim is made that the model "solves" an institutional case or is production-ready.
- **No universal feasibility guarantee.** Ten seeds from one family do not prove every instance or budget is sufficient; the compatible-room forecast ceiling fixes the found cause, but other rules or real data could make an instance infeasible. The pipeline never silently relaxes a hard rule.
- **No statistical or asymptotic inference.** Ten point runs on one machine and one `time_limit` do not estimate mean, variance, or asymptotic complexity; times and front sizes will vary when rerunning due to wall-clock dependence and machine load. To reproduce the table, run `python3 -m noclash.seed_benchmark` and read the generated JSON, without comparing figures from different executions as if identical.
- **No proven advantage of DL or of the front over single-objective.** DL was discarded in all 10 seeds; no claim is made that MLP stably speeds up or improves the optimizer, and the front is useful only if the decision maker values the 6 conflicting objectives.
