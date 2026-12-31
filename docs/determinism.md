# Determinism by budget (M3)

This document reports **real** repeatability evidence on the synthetic instance
`prepa-sintetica-42` (26 groups, 61 sessions, 14 teachers, 11 rooms, 220 students,
30 hard rules), with `seed=42`, 3 repetitions per mode, and the fixed 2D hypervolume
pair `('eficiencia_salas', 'fragilidad')` with reference `(1.1, 1.1)`. Source:
`data/determinism_benchmark.json`, generated with `python3 -m noclash.determinism`.
Environment: Python 3.12.2, OR-Tools 9.15.6755, pymoo 0.6.1.6, NumPy 2.4.6, Linux x86_64.

M3 is a **parallel evidence module**: it does not modify `optimizer.py`, `pipeline.py`,
`domain.py`, `validator.py`, or `objectives.py`.

## 1. What is reproducible today

| Component | Status | Mechanism |
|---|---|---|
| `domain.py`, `generator.py`, `io.py` | Reproducible | `generate_instance(42)` and `data/school_instance.json` produce the same instance. |
| `validator.py` (`validate`, H01–H30) | Reproducible | Deterministic traversal of lists/dicts in catalog order; no randomness or clock. |
| `objectives.py` (`evaluate`, `objective_vector`, `normalize`) | Reproducible | Fixed normalization bounds derived from the instance, no run state. |
| `optimizer.dominates`, `pareto_front`, `hypervolume_2d` | Reproducible | Pure functions over vectors. |
| `optimizer.optimize(...)` with `time_limit` | **Not reproducible** | Cuts by `time.monotonic()` and by `max_time_in_seconds` (see §3). |
| `determinism.correr_determinismo("evaluaciones")` | **Bitwise reproducible** | Cached canonical CP-SAT seed + LNS with exact evaluation budget. |

### `evaluaciones` mode design (`noclash/determinism.py`)

1. **Deterministic cached feasible seed.** `_semilla_factible()` builds in `_construir_modelo_semilla()` a CP-SAT model over the domains and costs of `optimizer._Context`, but with **all iteration ordered** (`sorted` over sessions, rooms, buildings, occupancy keys, and cuts), so the model does not depend on `PYTHONHASHSEED`. The solver uses `num_workers=1`, `random_seed=seed`, and **`max_deterministic_time=1.0`** (OR-Tools deterministic unit, *not* wall-clock seconds); no wall-time limit is set. If the model relaxes a rule, cuts derived from `validate()` are added in a loop capped at 12 rounds, also without clock use. The resulting assignment is stored in `_SEMILLA_CACHE` (key: `(instance.id, seed, forecast, dtime)`) and **reused across the 3 repetitions**; no hand-crafted schedule or per-repetition seed is used. For `seed=42` the seed is obtained in round 1 (~2 s wall time) and passes `validate()` with 0 violations.
2. **Exact budget.** `_EvaluadorExacto` increments `evaluations` on each `validate()` of a new assignment (repeats are served from cache without counting). Fixed budget: `PRESUPUESTO_EVALUACIONES = 160`, and `_PresupuestoAgotado` stops `_busqueda_lns` exactly at budget exhaustion.
3. **Deterministic LNS without clock.** `_busqueda_lns` uses `random.Random(seed)`, teacher/day/building/random neighborhoods, and `_Context.quick_conflicts()` + `position_cost()` to rank candidates; no stop condition reads `time.monotonic()`. The non-dominated front is computed over all archived valid schedules and each solution is revalidated with `validate()` (0 violations).

The `identical_to_first` equality compares **bitwise** `(evaluaciones, front_size, hv_2d, front vectors)`; first-repetition vectors for each mode are recorded in `frentes_auditoria` in the JSON.

Cross-process repeatability was also verified with `PYTHONHASHSEED=1`, `42`, and `777`: all three produce the same seed signature and the same front of 18 identical vectors.

## 2. Real 3-repetition measurement

### `evaluaciones` mode (fixed budget = 160 evaluations)

| Rep | Evaluations | `front_size` | `hv_2d` | `runtime_s` | `identical_to_first` |
|---:|---:|---:|---:|---:|:---:|
| 1 | 160 | 18 | 0.5155098321033789 | 3.274 | Yes |
| 2 | 160 | 18 | 0.5155098321033789 | 1.226 | Yes |
| 3 | 160 | 18 | 0.5155098321033789 | 1.232 | Yes |

**3/3 identical**, 0 violations across the whole front. Wall time varies (3.274 s → 1.226 s) because the first repetition computes and caches the CP-SAT seed; that variation **does not affect** the result. Out of 160 evaluations, 52 are feasible and 18 survive in the non-dominated front.

### `reloj` mode (`optimizer.optimize(seed=42, time_limit=25.0)` unchanged)

| Rep | Evaluations | `front_size` | `hv_2d` | `runtime_s` | `identical_to_first` |
|---:|---:|---:|---:|---:|:---:|
| 1 | 13 | 3 | 0.5133802278121329 | 24.730 | Yes (baseline) |
| 2 | 72 | 14 | 0.5248781111735071 | 24.663 | **No** |
| 3 | 48 | 7 | 0.5305841792454344 | 24.589 | **No** |

**1/3 identical** (only the reference by definition; **2/2 later repetitions differ**). With the same nominal 25 s budget and same seed, the front oscillates between 3 and 14 solutions and hypervolume between 0.5134 and 0.5306. In an earlier independent run of the same comparator, different fronts were observed (for example 39/41/42 solutions, `hv_2d` 0.5287/0.5193/0.5243), consistent with expected variation. A front of only 3 solutions also fails the `optimize` contract expectation (`front >= 4`) when the clock cuts before populating the archive. In both modes, **all** returned solutions have 0 H01–H30 violations.

**Conclusion:** variability does not come from the validator or objectives, but from the wall-clock stop criterion in the optimizer.

## 3. What remains clock-dependent in `optimizer.optimize()`

> **Later improvement (product closure):** `_solve_model` now also sets
> `solver.parameters.max_deterministic_time = max(1.0, min(6.0, time_limit * 0.4))`
> when `time_limit >= 5.0` (with `max_time_in_seconds = 1.6 * time_limit` only as a
> safety cap). The CP-SAT seed no longer depends on CPU load: real measurements with
> `build_cpsat_feasible(..., time_limit=15.0)` and forecast: seed 1 → 1.87 s, 2 → 3.58 s,
> 42 → 5.68 s, 2026 → 6.07 s, all with 0 H01–H30 violations. Point 1 below is therefore
> mitigated for calls with ≥ 5 s; the rest of the `optimize()` loop is still clock-governed.

References to `noclash/optimizer.py`:

1. **`_solve_model` (lines 855–871):** sets `solver.parameters.max_time_in_seconds = max(0.05, time_limit)` (line 859) with `num_workers=1` and `random_seed`. The number of improvements found before cutoff depends on machine speed and system load.
2. **`build_cpsat_feasible` (lines 1100–1147):** `started = time.monotonic()`, `deadline = started + time_limit`, and each attempt computes `remaining = deadline - time.monotonic()` with time slices. The feasible seed can change across repetitions.
3. **Repair and LNS (`_repair_assignment` 1003/1017, `_cpsat_repair` 1063, `_run_lns` 1338/1351/1366):** `while time.monotonic() < deadline` loops and CP-SAT subproblems with 0.03–0.45 s slices. The number of explored neighborhoods varies.
4. **NSGA-II (`_ScheduleProblem._evaluate` 1256–1286, `_run_nsga2` 1388–1422):** raises `_BudgetExceeded` when `time.monotonic() >= self.deadline`, plus repairs with 0.03 s windows and a 0.03 s CP-SAT solve with seed `int(self.rng.random() * 100000)`.
5. **Phase planning and baselines (`optimize` 1569–1673, `_greedy_baseline` 1481, `_random_baseline` 1527–1533, `_fallback_assignment` 1445):** `cpsat_budget`, `diverse_genes`, `lns_deadline`, `moea_deadline`, `greedy_deadline`, and baseline loops are all derived from wall-clock time.

A second **cross-process reproducibility risk** (not only clock-related) also exists: `_Context` builds `str` sets (`semester3_groups`, `first_semester_students`) and `_build_model` iterates `set(h12_morning) | set(h12_afternoon)`. Constraint insertion order varies with `PYTHONHASHSEED`, changing CP-SAT trajectory even with fixed deterministic time. M3's canonical model avoids precisely those set iterations.

## 4. Concrete migration proposal (without breaking the 159 tests)

Principle: **additive, phased migration**, preserving current signature `optimize(instance, forecast=None, weights=None, seed=42, time_limit=25.0, pop_size=40, generations=35)` and the meaning of `time_limit` as default. No existing test (`tests/test_optimizer.py`, `test_pipeline.py`, `test_validator.py`, etc.) changes interface or expectations.

1. **Phase 1 — CP-SAT by deterministic limits.**
   - In `_Context`, expose `sorted(self.semester3_groups)` and `sorted(self.first_semester_students)`; in `_build_model`, replace iterations over set unions with `sorted(...)` (identical to `_construir_modelo_semilla` in M3). This stabilizes the model across processes with different `PYTHONHASHSEED`.
   - Add optional `deterministic_time: float | None = None` to `_solve_model`; when provided, set `num_workers=1`, `random_seed=seed`, and `max_deterministic_time`, **without** touching `max_time_in_seconds`.
   - In `build_cpsat_feasible`, optionally accept `deterministic_time` (and `max_cut_rounds`) and replace the `deadline` (`time.monotonic()`) loop with a fixed number of rounds with deterministic cuts, caching the seed by `(instance.id, seed, forecast)`.
   - Existing tests calling `build_cpsat_feasible(..., time_limit=...)` keep using the temporal branch until new parameters are enabled.

2. **Phase 2 — Evaluation budget in LNS, MOEA, and baselines.**
   - Generalize `_BudgetExceeded` to a numeric budget: `_Evaluator` already has `evaluations`, `budget`, and `get_meta()` as the single evaluation point; allow `budget` in main phases too.
   - `_run_lns`: replace `while time.monotonic() < deadline` with `while evaluator.evaluations < budget_lns` and set max `n_iter`; each CP-SAT subproblem uses fixed `deterministic_time` instead of `min(0.45, deadline - time.monotonic())`.
   - `_run_nsga2` / `_ScheduleProblem._evaluate`: replace `deadline` check with `if evaluator.evaluations >= budget_moea: raise _BudgetExceeded()`, remove random seed in internal `_cpsat_repair` (derive it from `random.Random(seed)`), and fix `n_gen` and `pop_size`.
   - `_greedy_baseline`, `_random_baseline`, and `_fallback_assignment`: bound by evaluation/iteration counter instead of `time.monotonic()`.
   - `optimize(..., evaluation_budget: int | None = None, cpsat_deterministic_time: float | None = None)`: when `evaluation_budget` is `None`, keep current clock-based flow (full compatibility with `pipeline.run_pipeline`, `app.py`, and the 159 tests); when provided, activate deterministic mode and split budget across phases (e.g., 45% LNS, 40% NSGA-II, 15% baselines) respecting the exact global counter.

3. **Phase 3 — Verification and adoption.**
   - Add a regression test (without touching the existing 159) that runs `optimize(..., evaluation_budget=160)` twice and requires bitwise-identical fronts, `metrics['evaluations'] <= 160`, `validated=True`, and `violations_best=0`; also verify cross-process stability with different `PYTHONHASHSEED`.
   - Keep `runtime_s` in `metrics` **as information only**, never as a stop criterion. Full migration allows `pipeline.run_pipeline` to offer an optional reproducible mode without changing `data/results.json` or the static site.

**Trade-offs and limits:** `max_deterministic_time` is reproducible for the same OR-Tools version, but it is not equivalent to wall-clock seconds and does not guarantee bitwise identity across solver versions; a fixed evaluation budget makes two runs comparable, but does not maximize front quality per CPU second on heterogeneous machines. Results here refer to a single synthetic instance and do not validate behavior on real institutional data.

## 5. Reproduction

```bash
python3 -m noclash.determinism
python3 -m pytest tests/test_determinismo.py -q
ruff check noclash/determinism.py tests/test_determinismo.py
```