# MOEA comparison in pymoo (Level 5 · M1)

This document reports a **real** comparison of four multi-objective algorithms from
`pymoo` 0.6.1 on the school timetabling domain: **NSGA-II**, **NSGA-III**,
**RVEA**, and **MOEA/D**. No simulated algorithms and no interpolated figures: the
tables below reproduce exactly `data/benchmark_moea.json`, generated with
`python3 -m noclash.moea_benchmark`.

## 1. Experimental design (common to all four)

- **Instance**: `generate_instance(seed=42)` — one synthetic two-shift school
  (5 days × 8 teaching blocks, 61 sessions, 24 groups, 14 teachers, 11 rooms),
  no personal data.
- **Six minimization objectives** (`OBJECTIVE_NAMES` and `objective_vector` from
  `objectives.py`): `huecos_alumno`, `preferencias_docente`, `traslados`,
  `equidad_carga`, `eficiencia_salas`, `fragilidad`, all normalized to `[0, 1]`
  with fixed instance bounds.
- **Common already-feasible seed**: 9 schedules generated with
  `build_cpsat_feasible(seed=42)` + a short 12-iteration LNS (10 improvements),
  cached in `POOL_SEMILLA_42` for `seed=42` and **revalidated with `validate()`
  in each run** (0 violations). For other seeds the pool is computed live with
  CP-SAT + LNS. The same 9 individuals are passed **identically** to all four
  MOEAs (same initial gene matrix). Caching removes CP-SAT clock and
  `PYTHONHASHSEED` dependence in the seed, making all metrics reproducible except
  `runtime_s`.
- **Integer representation**: one integer gene per session, index into
  `ctx.domains[sid]`, the enumerated list of valid `(day, block, room)` positions.
  The decoder maps each gene to `(day, block, room)` and builds `Meeting` objects.
- **Common operators**: `pop_size=21`, `UniformCrossover(prob=0.75)`,
  element-wise integer mutation (`prob=0.85`, `prob_var=0.10`), pymoo seed `42`.
- **Repair and validation**: if a decoded individual violates constraints, it is
  repaired by boundedly reverting genes toward the nearest feasible seed until
  `validate()` returns 0 violations (≤ 8 internal validations). If repair fails,
  pymoo receives a penalty vector **only as a transient guide**; that individual
  never enters the front. Every front solution is explicitly revalidated with
  `validate()` before reporting.
- **Equal budget**: 120 evaluations per algorithm (9 from common seed + 111 from
  MOEA); stop occurs when budget or time limit is exhausted (`time_limit=30.0 s`
  for the full benchmark).

### Exact per-algorithm configuration

| Algorithm | pymoo class | Relevant configuration |
|---|---|---|
| NSGA-II | `pymoo.algorithms.moo.nsga2.NSGA2` | `pop_size=21`, no references; `RankAndCrowding` survival over 6 objectives (non-dominated front + 6D crowding distance), `eliminate_duplicates=True`. |
| NSGA-III | `pymoo.algorithms.moo.nsga3.NSGA3` | `ref_dirs=get_reference_directions("das-dennis", 6, n_partitions=2)` → 21 6D directions, `pop_size=21` (equal to `len(ref_dirs)`), `ReferenceDirectionSurvival`, `eliminate_duplicates=True`. |
| RVEA | `pymoo.algorithms.moo.rvea.RVEA` | Same 21 Das-Dennis 6D directions, `pop_size=21`, `alpha=2.0`, `adapt_freq=0.1`, `APDSurvival` (angular reference adaptation), `eliminate_duplicates=True`. |
| MOEA/D | `pymoo.algorithms.moo.moead.MOEAD` | Same 21 directions, `pop_size=21`, `decomposition=PBI(theta=5.0)` (pymoo default for >2 objectives), `n_neighbors=7`, `prob_neighbor_mating=0.9`. |

Metrics: `front_size` = number of **unique non-dominated** objective vectors among
all evaluated feasible solutions (using `optimizer.dominates` and
`optimizer.pareto_front`); `hv_2d` = `optimizer.hypervolume_2d` over the fixed pair
`('eficiencia_salas', 'fragilidad')` with reference point `(1.1, 1.1)`;
`spacing` = standard deviation of each point's distance to its nearest neighbor in
6D (`optimizer._spacing`); `mejoras_lns` = LNS improvements of the shared seed (10 in
this run).

`hv_6d` is intentionally reported as `None`: there is no agreed 6D reference point for
this domain and exact 6D hypervolume is costly and sensitive to that choice;
inventing it would produce a misleading comparison.

## 2. Statistical test (31 runs) and consolidated front

One run is not enough: it can win by luck. We ran **31 independent repetitions per algorithm** (124 runs) with the same validated feasible pool and 120 budget; only the MOEA seed changes (1..31). We report median/IQR/min/max and build a **consolidated front** (union of fronts, filtered by non-dominance).

- Command: `python3 -m noclash.moea_estadistico`
- Outputs: `data/benchmark_moea_31.json`, `data/benchmark_moea_31_corridas.csv`, `data/benchmark_moea_31_frente_consolidado.csv`

**Real result (31/algorithm, 124 runs, all valid):**

| Algorithm | HV median | HV IQR [q1, q3] | HV min–max | Spacing median | Median front size |
|---|---:|---:|---:|---:|---:|
| NSGA-II | 0.530573 | [0.530572, 0.530589] | 0.530572–0.530637 | 0.003503 | 8 |
| NSGA-III | 0.530573 | [0.530572, 0.530590] | 0.530572–0.531156 | 0.003423 | 8 |
| RVEA | 0.530600 | [0.530573, 0.530962] | 0.530572–0.531156 | 0.003412 | 9 |
| MOEA/D | 0.530572 | [0.530572, 0.530578] | 0.530572–0.530612 | 0.003423 | 7 |

**Consolidated non-dominated front:** 94 solutions (union of 124 runs, dominance-filtered), HV_2D = 0.534738 (ref 1.1, 1.1).

**Clear reading:** medians and IQRs overlap → **no clear winner**. RVEA shows a slight upper tail (max 0.531156) and larger median front, but with this instance/budget it is not enough to declare it superior. The consolidated front does improve HV over individual runs because it gathers non-dominated solutions from multiple runs. Limitation: one synthetic instance, 2D HV.

## 3. Real results (1 comparative run)

Run `seed=42, budget=120, time_limit=30.0`, pymoo `0.6.1.6`, OR-Tools `9.15.6755`,
UTC date `2026-12-29T06:45:37+00:00`, total time `11.580 s`, common seed of **9 feasible
schedules** (`10` LNS improvements).

| Algorithm | Evaluations | `front_size` | `hv_2d` | `spacing` | `all_valid` | `max_violations` | `runtime_s` |
|---|---:|---:|---:|---:|:---:|---:|---:|
| NSGA-II | 120 | 8 | **0.530573** | 0.004168 | True | 0 | 2.925 |
| NSGA-III | 120 | 6 | 0.530573 | 0.003352 | True | 0 | 2.912 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | True | 0 | 2.854 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | True | 0 | 2.674 |

All four exhausted the exact budget (120 evaluations), produced a non-empty front with
**0 violations** across the 30 hard rules, and took between 2.6 and 2.9 s each. With
the cached seed, metrics are reproducible across processes and different
`PYTHONHASHSEED` values; only `runtime_s` varies (times in this table correspond to the
exported JSON run).

## 4. Clear analysis

**There is no clear winner at 120 evaluations.** All four tie on `hv_2d` to the sixth
decimal place (0.530572–0.530573; `resumen.mejor_algoritmo_hv_2d` marks NSGA-II by
`max` tie-break, not by a real advantage), while `front_size` ranges from 5 to 8 and
`spacing` from `0.001031` to `0.004168`. In this very short budget, all four MOEAs
explore essentially the same neighborhood of the CP-SAT/LNS seed: 111 MOEA evaluations
are ~5 generations at `pop_size=21`, and repair-by-reversion to the seed tends to keep
individuals close to already-feasible schedules. Therefore:

- **NSGA-II** (no references) and **RVEA** tied for the largest front (`front_size=8`),
  and NSGA-II reached the highest `hv_2d` by 0.000001.
- **RVEA** achieved the most uniform distribution (`spacing=0.001031`): angular APD
  survival helped space the 8 front points.
- **NSGA-III** kept 6 solutions with `spacing=0.003352`, between RVEA and
  NSGA-II/MOEA/D; fixed 21 directions did not translate into higher coverage with so few
  generations.
- **MOEA/D** produced the smallest front (5) and lowest `runtime_s` (2.674 s): PBI
  decomposition with only ~5 neighborhood steps did not expand the 6D front further in
  this budget.

Also, the front must be interpreted **in 6D**: `hv_2d` only measures the
`eficiencia_salas` × `fragilidad` projection, so identical `hv_2d` does not imply equal
fronts on the other four objectives; `front_size` and `spacing` do differ across
algorithms. In exploratory experiments with non-cached LNS seeds (variable clock),
`hv_2d` values around ~0.511–~0.530 and fronts of 5 to 14 were observed, confirming
that in this budget quality depends more on the initial feasible seed than on MOEA
choice; within **one** run all four algorithms compete over exactly the same initial
set.

## 5. Why each MOEA fits (or not) 6 discrete objectives and hard constraints

- **NSGA-II (no references)**: requires no reference parameters and scales well in 2–3
  objectives; in 6D with small `pop_size`, crowding density loses resolution and favors
  irregular fronts. Useful as a baseline with no assumption about front shape.
- **NSGA-III (ref_dirs)**: for ≥3 objectives it distributes the population toward
  reference directions, which helps maintain 6D coverage; cost is choosing
  `n_partitions` (here 2 → 21 directions, equal to `pop_size`). With `n_partitions=3`
  there would be 56 directions and `pop_size ≥ 56` would be needed.
- **RVEA (ref_dirs + APD)**: adapts directions with search progress and uses angular
  scaling; in short budgets it can explore differently than NSGA-III, but `adapt_freq`
  and `alpha` add parameter sensitivity.
- **MOEA/D (decomposition)**: converts the problem into scalar subproblems weighted by
  direction; in pymoo 0.6.1 **there is no `default_ref_dirs` for more than 3 objectives**
  (`default_ref_dirs` raises `Exception`), so `ref_dirs` must be passed explicitly, and
  for >2 objectives it uses `PBI` by default. It also warns it does not natively support
  constraints (`assert not problem.has_constraints()`), so hard constraints are handled
  exclusively outside pymoo via decode/repair + `validate()`. It is efficient when
  weight-directed coverage is desired.

### pymoo 0.6.1 limitations found

1. `MOEAD._setup`: `default_ref_dirs` only covers 1–3 objectives; for 6 objectives
   `ref_dirs` is mandatory. The same 21 Das-Dennis directions as NSGA-III/RVEA were
   reused for comparable configuration.
2. `MOEAD` uses `LoopwiseAlgorithm` (evaluates one offspring per step, not a full
   generation) and `NoDuplicateElimination`; with `("n_gen", ...)` generation counting
   does not advance like genetic algorithms, so **real budget control** was implemented
   in `Problem` via an internal `_BudgetExceeded` exception at evaluation limit.
3. All four algorithms assume continuous variables by default (`SBX`, `PM`);
   `vars=[Integer(...)]`, `UniformCrossover`, and bounded integer mutation were
   configured to respect the discrete representation.
4. `pymoo` does not know the 30 hard rules: feasibility is guaranteed before and after
   each evaluation with `validate()`; penalties are never reported as solutions.

## 6. When to choose each one

| Situation | Recommendation |
|---|---|
| Fast baseline without choosing references, 2–3 objectives | **NSGA-II** |
| 4–10 objectives with moderate budget and desired uniform coverage | **NSGA-III** (choose `n_partitions` to match `pop_size`) |
| Objectives with unknown angular geometry and larger budget | **RVEA** (validate `alpha`/`adapt_freq`) |
| Weighted preferences / scalar decomposition and expensive evaluations | **MOEA/D** (always with explicit `ref_dirs`) |
| Complex hard constraints like this domain | **CP-SAT + LNS first** (feasible seed); MOEA refines over already-feasible individuals, never replaces the validator |

## 7. Limits

- A **single synthetic instance** (`generate_instance(42)`), no institutional
  validation and no real data; no MOEA advantage can be generalized to other schools.
- **Short budget** (120 evaluations ≈ 5 generations at `pop_size=21`): insufficient to
  claim convergence; results reflect local exploration around the seed.
- **2D HV only** over `('eficiencia_salas','fragilidad')`, `ref=(1.1,1.1)`;
  `hv_6d=None`. Better `hv_2d` does not imply dominance across all six objectives.
- **Partial determinism**: for `seed=42` all metrics except `runtime_s` are reproducible
  across processes because the CP-SAT/LNS seed is cached and revalidated; for other
  seeds the seed is computed live with CP-SAT clock limits and may vary. MOEA budget is
  by evaluations. See `docs/determinism.md` (M3) for pipeline determinism analysis.
- Bounded repair consumes extra internal validations not charged to the objective
  evaluation budget; they are reported in `MoeaRun.nota` so cost is auditable.

## 8. Reproduction

```bash
python3 -m noclash.moea_benchmark
python3 -m pytest tests/test_moea_benchmark.py -q
```