# Architecture Decisions (ADR)

Record of technical decisions with **context → decision → consequences → when to revert**. All figures come from `data/results.json` (base run, seed 42), Level 5 benchmarks (`data/seed_benchmark.json`, `data/benchmark_moea.json`, `data/determinism_benchmark.json`), or existing code. No estimates or invented numbers. For formal details, see [`docs/formulation.md`](formulation.md) §4; for the layer view, [`docs/architecture.md`](architecture.md); for full MOEA and determinism experiments, [`docs/moeas.md`](moeas.md) and [`docs/determinism.md`](determinism.md).

---

## ADR-1 · CP-SAT seed before MOEA

**Context.** The search space assigns 61 sessions to days, blocks, and 11 rooms under 30 non-negotiable hard rules (H01–H30). An evolutionary algorithm starting from random individuals produces schedules that break overlaps, capacity, lab, or accessibility constraints; crossover and mutation do not preserve feasibility. The manual baseline (greedy first-fit, no validation) accumulates **485 violations** across 15 rules (most frequent: H14 with 310, followed by H03 and H04 with 42 each).

**Decision.** Build a feasible seed with CP-SAT (`build_cpsat_feasible`, variables $x_{s,d,b,r}$), improve with LNS over feasible neighborhoods, then explore the front with NSGA-III/SMS-EMOA (`pymoo`) over already-valid individuals, revalidating every solution with `validate()`.

**Consequences (measured).**

- `cpsat_status = "FEASIBLE"`; `violations_best = 0` over `hard_rules_checked = 30` → **485 → 0 violations (100%)** in the best solution.
- Non-dominated front size, evaluations, feasibility rate, LNS/NSGA-III/SMS-EMOA improvements, 2D hypervolume over the fixed pair `eficiencia_salas` and `fragilidad`, spacing, and runtime: **read from `data/results.json`** (`metrics.*`, `comparison.optimization_runtime_s`), as they depend on wall-clock budget. CPU only, no GPU.
- In this instance, LNS provides almost all quality improvement; NSGA-III/SMS-EMOA provides front diversity, not feasibility. This is expected and reported without overstating the MOEA role.

**When to revert.** If hard rules become dynamic and not linearizable in real time, or if the instance grows beyond CP-SAT's seed budget. Then decompose the model (by shift, building, or campus) or use a repair approach with validation guarantees, **while still requiring `validate().valid == True`**.

---

## ADR-2 · Tabular ML with fallback for demand

**Context.** Capacity (H05) depends on expected enrollment $\hat n_g$ per group, especially electives with demand signal in 140 `HistoricalRecord` rows (4 periods). Any model worse than the simple baseline would degrade schedule quality and create false precision.

**Decision.** Train LightGBM (fallback: `HistGradientBoostingRegressor`) with a temporal split: train on the 3 previous periods, evaluate on the last. Compare MAE against the "last known value" baseline and **activate the model only if MAE drops by at least 2%** (`MIN_RELATIVE_GAIN = 0.02` in `demand_ml.py`). Otherwise `uses_model = False` and forecast uses the baseline. Forecast is always clamped to `[min_enrollment, ceiling]` and rounded to integer, where `ceiling` is the largest capacity of a room **actually compatible** with the group (shift H23, equipment H06, lab H07, accessibility H16), not the global maximum capacity. Clipping is documented in `DemandResult.note`.

**Consequences (measured).**

- **Model MAE 0.8043 vs baseline MAE 1.0000** → `uses_model = True` (≈19.6% relative improvement).
- Split: train on `2025-1, 2025-2, 2026-1` (**105 rows**), evaluate on `2026-2` (**35 rows**), **16 features**; top feature `prior_enrolled` (0.439189), followed by `enrolled_lag` (0.152027) and `period_index` (0.148649).
- The model only outputs $\hat n_g$: it does not touch $(d,b,r)$, rooms, availability, or rules. The validator audits H05 and H21 with the same `forecast`.
- **Root-cause fix (multi-seed validation):** clamping against global capacity (45) allowed forecasts of 25 students for lab groups with `needs_accessible` students (real ceiling 24), causing empty CP-SAT domains and seed failure for seed 2026. With the compatible-room ceiling, seed 2026 solves with 0 violations (documented clip `G02 25→24`, `G24 25→24`).

**When to revert.** If real-data history has fewer than 2 periods or fewer than 8 records (code already disables the model), if demand regime shifts, or if the latest temporal split does not beat baseline by the required margin: then `uses_model=False` becomes the active decision.

---

## ADR-3 · DL measured and discarded with real figures

**Context.** There was temptation to use deep learning to estimate the 6 normalized objectives of a candidate schedule and speed up MOEA filtering. To avoid trend-driven decisions, `dl_surrogate.py` trains a 2-layer NumPy MLP (backpropagation + Adam) on **real candidate schedules** from the optimizer and compares it, on the same validation split, against the mean and LightGBM. Adoption rule: use only if it beats LightGBM by at least 2% and beats the mean.

**Decision.** **Discard the MLP** for the base run and document the negative result (`uses_dl = False`); keep the reproducible experiment and exact `objectives.evaluate()` computation as the source of truth.

**Consequences (measured, latest run).**

| Model | Validation MAE |
|---|---:|
| Mean (baseline) | see `dl.mae_baseline` |
| **LightGBM** | see `dl.mae_lgbm` |
| **NumPy MLP (DL)** | see `dl.mae_dl` |

- **MLP does not beat LightGBM → discarded** (`uses_dl = False` in all 10 seeds of `data/seed_benchmark.json`): no error reduction and far from the required 2% margin. Exact MAE and `r2_dl` are in `data/results.json`.
- Actual configuration: **320 samples**, **62 features**, **256 train / 64 validation** (seed 42), **130 epochs**, `valid_rate = 0.0375`.
- Validation loss **worsens at the end** (from `8.5e-05` to `0.000115`) while training loss drops (from `2.048784` to `0.228613`): clear overfitting with very few examples.
- Positive effect: the pipeline does not depend on CUDA/PyTorch and clearly reports an experiment that **did not** work, instead of hiding it.

**When to revert.** When many labeled instances exist (multiple schools and periods), graph-structured features justify a GNN, and a validation-split measurement shows the neural model beats LightGBM by ≥ 2% stably; even then, **never** for hard-rule prediction or assignment decisions: `validate()` remains the only authority.

---

## ADR-4 · No RL for schedule decisions

**Context.** Reinforcement learning (RL) is often proposed for sequential assignment: decide class by class with feedback from constraints and objectives.

**Decision.** **Do not use RL** in the decision core. Rules H01–H30 are known, static, and discrete; CP-SAT provides verifiable feasibility and `validate()` provides deterministic auditing, while RL would require thousands of episodes, a faithful campus simulator, and would not guarantee 0 violations.

**Consequences.** Lower training cost, no calibrated simulator to maintain, and a verifiable feasibility guarantee in every run. The technique map (`technique_map` in `results.json`) explicitly records when NOT to use RL.

**When to revert.** If the problem becomes truly online and dynamic (frequent in-cycle changes), with a simulator calibrated on real data, verified rewards, and a **constraint-protection layer** that prevents publishing any solution with violations; even then, RL would be a repair policy, not a substitute for CP-SAT or the validator.

---

## ADR-5 · LLM narrates only, never decides

**Context.** A language model can write plain-language explanations, but it can also invent rules, figures, or justifications not present in the data. In a schedule, a false figure or invented violation destroys auditability.

**Decision.** The LLM (if integrated) **only narrates facts already validated** by `validator.py` and present in `data/results.json`. No API keys and no network by default; default provider is deterministic (`TemplateProvider`), and `explainer.valida_grounding()` requires every number in the text to appear in `facts_used` and derive from validated JSON, falling back to template on failure. Visible UI rule: *"code computes, LLM only narrates"*.

**Consequences.** Explanations are traceable to `counts`, `violations`, `objective_vector`, and `uses_model` / `uses_dl` decisions; no text can certify feasibility or assign classes.

**When to revert.** Only expand LLM role (e.g., policy drafts or preference-clustering summaries) if a formal grounding-verification layer exists, with no default network access and mandatory human review. **Never** for computing $(d,b,r)$ or replacing `validate()`.

---

## ADR-6 · 100% synthetic and reproducible data

**Context.** The repository has no agreement with any institution and must not contain personal student data or real institutional schedules. Still, a concrete instance is needed to test all 30 rules, forecasting, and the Pareto front end to end.

**Decision.** Generate the instance with `generate_instance(seed=42)`: names, groups, enrollments, availability, events, and history are fictitious and deterministic. The "baseline" is a simulated manual schedule built with greedy first-fit **without validation**, labeled as such; its **485 violations** are real against H01–H30 and serve to demonstrate auditing, not to measure success on a real school. Documented inspiration from public Mexican sources, without copying data: see [`docs/real-cases.md`](real-cases.md).

**Consequences.** Everything is reproducible with the same seed and there is no privacy risk; at the same time, **generalization cannot be claimed** to a real campus without repeating measurement on anonymized data (extension points in `docs/architecture.md`, §6).

**When to revert.** When anonymized real catalogs, institutional authorization, and a valid temporal split are available: load with `io.load_instance()`, compare results against the current schedule, and publish with the exact instance and seed, without mixing personal data into the repository.

---

## ADR-7 · Verifiable evidence (Cochrane-style) and scale_benchmark limits

**Context.** In optimization and ML it is easy to present one favorable run as "the solution" or extrapolate from a small instance to a giant campus. Here "Cochrane" means **evidence discipline**: compare each intervention against a baseline, declare measurement scope (a single synthetic instance), and publish negative results too.

**Decision.**

1. Every technique is evaluated against an explicit, reproducible comparator:
   - optimization → manual baseline of **485 → 0 violations**; front, evaluations, and 2D hypervolume in `data/results.json`;
   - demand ML → **0.8043 vs 1.0000** MAE with temporal split (deterministic);
   - DL surrogate → MAE in `data/results.json`, **discarded** and reported;
   - RL and LLM → documented as **not applicable / narration only**.
2. `scale_benchmark` limits are declared before making claims: `scale_benchmark.py` replicates **disjoint** campuses with prefixes `P1-`, `P2-`, … It measures CP-SAT model growth and hybrid behavior, **not** a single giant campus or cross-site interaction (see [`docs/scalability.md`](scalability.md)).
3. Budget is local CPU with `time_limit = 25.0 s` and `seed = 42`; no GPU is invoked and no constant-time claim is made outside that environment.

**Consequences.** The portfolio shows both what works (CP-SAT + LNS + NSGA-III/SMS-EMOA, tabular ML) and what was discarded with data (DL, RL, decision-making LLM), and avoids unmeasured generalizations.

**When to revert.** When a set of anonymized real instances from multiple campuses exists, with cross-site coupled resources and per-instance benchmarks (mean, spread, worst case), plus sensitivity analysis for seed and `time_limit`. Only then can scale_benchmark or generalization claims go beyond the base instance.

---

## ADR-8 · Four MOEAs in `pymoo` with the same 120-evaluation budget

**Context.** ADR-1 chose NSGA-III/SMS-EMOA for the pipeline, but choosing a metaheuristic by habit in **6 discrete objectives** is a blind bet: in `pymoo` 0.6.1 default operators assume continuous variables, NSGA-III/SMS-EMOA and RVEA need reference directions, and MOEA/D does not even provide `default_ref_dirs` above 3 objectives nor support native constraints. Before claiming one algorithm is "better", all four had to run **exactly the same problem, same seed, and same budget**, and a tie had to be published if it appeared.

**Decision.** Compare **NSGA-III/SMS-EMOA, NSGA-III/SMS-EMOAI, RVEA, and MOEA/D** with `noclash/moea_benchmark.py` on `generate_instance(seed=42)`: all four receive the **same 9 already-feasible individuals** (CP-SAT seed + brief LNS, 10 LNS improvements, cached for `seed=42` and revalidated with `validate()` on each run), integer-per-session representation, `pop_size=21`, the same 21 Das-Dennis 6D directions for the three that use them, common operators, and **120 evaluations per algorithm** (9 seed + 111 MOEA). Every front solution passes `validate()` with 0 violations; invalid-individual penalties guide search only and are never reported. 2D hypervolume over fixed pair `('eficiencia_salas', 'fragilidad')` with `ref=(1.1, 1.1)`; `hv_6d=None` because there is no agreed 6D reference point and exact computation is costly. **The main pipeline keeps NSGA-III/SMS-EMOA** (ADR-1): this benchmark is comparative evidence, not a change to `optimizer.py`.

**Consequences (real figures from `data/benchmark_moea.json`, `seed=42`, `budget=120`, `time_limit_s=30.0`, pymoo `0.6.1.6`, total time `11.580 s`).**

| Algorithm | Evaluations | `front_size` | `hv_2d` | `spacing` | `max_violations` | `runtime_s` |
|---|---:|---:|---:|---:|---:|---:|
| NSGA-III/SMS-EMOA | 120 | 8 | **0.530573** | 0.004168 | 0 | 2.925 |
| NSGA-III/SMS-EMOAI | 120 | 6 | 0.530573 | 0.003352 | 0 | 2.912 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | 0 | 2.854 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | 0 | 2.674 |

These numbers show a **tie**, not a podium: all four used 120 evaluations, all four returned valid fronts with 0 violations, and they tie on `hv_2d` to the sixth decimal (the `summary` marks NSGA-III/SMS-EMOA as "best" only by `max` tie-break, not by real advantage). With 111 MOEA evaluations (~5 generations of `pop_size=21`) and repair-by-revert-to-seed, all four explore the same neighborhood: **quality depends more on the initial CP-SAT/LNS seed than on the chosen MOEA**. Still, measurable nuances remain: NSGA-III/SMS-EMOA and RVEA produced the widest front (8), **RVEA** the most uniform distribution (`spacing=0.001031`, thanks to adapted angular survival), NSGA-III/SMS-EMOAI 6 points in between, and **MOEA/D** the smallest front (5) but fastest (2.674 s).

**When to choose each.** NSGA-III/SMS-EMOA as a no-front-assumption baseline and when you do not want to pick `ref_dirs`; NSGA-III/SMS-EMOAI when there are 4–10 objectives, moderate budget, and direction-guided coverage is desired (`n_partitions` aligned with `pop_size`); RVEA when angular geometry is unknown and there is budget to tune `alpha`/`adapt_freq`; MOEA/D when coordination already has weighted preferences and evaluations are expensive (always with explicit `ref_dirs` in pymoo >3 objectives). In all four cases, **CP-SAT + LNS first and `validate()` after**: no MOEA replaces hard constraints. Details and limits in [`docs/moeas.md`](moeas.md).

**When to revert.** If budget rises from hundreds to thousands of evaluations and a stable separation appears in `hv_2d`/`spacing`; if a 6D reference point is agreed and `hv_6d` is measured (currently `None`); if coordination defines explicit weights that justify MOEA/D decomposition; or if the benchmark is repeated on multiple anonymized campus instances and one algorithm wins consistently. Also revisit parameterization if `pymoo` changes its `ref_dirs` or constraints API. Today there is **no** basis to declare a winner or replace NSGA-III/SMS-EMOA in the pipeline.

---

## ADR-9 · Deterministic budget by evaluations, not by clock

**Context.** `optimizer.optimize()` cuts by `time.monotonic()` in CP-SAT, repair, LNS, NSGA-III/SMS-EMOA, and baselines, and `_Context` iterates over `str` sets whose order depends on `PYTHONHASHSEED`. The measured consequence in `data/determinism_benchmark.json`: three repetitions with the same seed 42 and same `time_limit=25.0 s` produced **13, 72, and 48 evaluations**, fronts of **3, 14, and 7 solutions**, and `hv_2d` of **0.5133802278121329, 0.5248781111735071, and 0.5305841792454344** → **1/3 identical** (only the first, by definition). Worse: the 3-solution front fails the `front >= 4` expectation in the `optimize` contract. In an auditable portfolio, "same seed, different result" is a defect, not an anecdote.

**Decision.** Create `noclash/determinism.py` as a **parallel evidence module** (without touching `optimizer.py`, `pipeline.py`, `domain.py`, `validator.py`, or `objectives.py`) that demonstrates a reproducible alternative: a **canonical** CP-SAT seed with ordered iterations (`sorted`), `num_workers=1`, `random_seed=seed`, and **`max_deterministic_time=1.0`** (OR-Tools deterministic unit, *not* wall-clock seconds), up to **12 rounds** of cuts derived from `validate()`, cached and reused; from there, LNS with `random.Random(seed)` and an **exact budget of 160 evaluations** (each evaluation = one new `validate()` call over H01–H30), with no `time.monotonic()` in the loop. `identical_to_first` compares bit-by-bit `(evaluations, front_size, hv_2d, front vectors)`; vectors are stored in `frentes_auditoria` in the JSON.

**Consequences (real figures from `data/determinism_benchmark.json`).**

- **`evaluations` mode: 3/3 bit-identical.** The three repetitions give `evaluations=160`, `front_size=18`, `hv_2d=0.5155098321033789` and the same front; **0 violations** in H01–H30, 52 feasible evaluations out of 160. Wall times (`3.274`, `1.226`, `1.232 s`) differ because the first run computes the cached seed, but **they do not affect the result**. The signature also remained stable across processes with `PYTHONHASHSEED=1`, `42`, and `777`.
- **`clock` mode (intact comparator): 1/3 identical**, with fronts 3/14/7 and `hv_2d` 0.513380…/0.524878…/0.530584… in ~24.6–24.7 s each. In both modes all returned solutions have 0 violations: the problem is not validity, but **front repeatability**.
- **3-phase migration plan** (detailed in [`docs/determinism.md`](determinism.md) §4, additive and without breaking the 159 tests): (1) order `_Context`/`_build_model` sets and add optional `deterministic_time` to `_solve_model` and `build_cpsat_feasible`; (2) add optional `evaluation_budget` to `optimize()` and replace LNS/MOEA/baseline clock cuts with a global evaluation counter; (3) bit-by-bit regression test and `PYTHONHASHSEED` stability test. While `evaluation_budget=None`, `pipeline.run_pipeline()`, `app.py`, and existing tests keep working as before.
- **Trade-off:** `max_deterministic_time` is reproducible for the **same OR-Tools version**, not across solver versions; a fixed evaluation budget makes two runs comparable, but **does not maximize** front per CPU second on heterogeneous machines. The result covers a single synthetic instance.

**When to revert.** Do not return to clock as the main criterion, but recalibrate the deterministic budget if (a) on real data CP-SAT cannot reach a seed with `max_deterministic_time=1.0` and 12 rounds (raise those limits, do not relax `validate()`), (b) a new OR-Tools version breaks bit-identical behavior (pin version in `requirements.txt` and re-verify), or (c) in a deployment with strict time windows the fixed budget is unusable; in that case clock may remain **only as an optional mode explicitly labeled non-reproducible**.

---

## ADR-10 · Reusable kit: separate machinery from schedule domain

**Context.** The transferable value of this project is not the list of 30 rules for a synthetic high school, but the pattern: verifiable hard constraints, feasible solver seed, multi-objective search over already-valid individuals, independent auditing, and baseline evidence. The same pattern appears in hospital shift scheduling, operating-room assignment, or routing with time windows; copy-pasting `optimizer.py` per domain would mix local rules with machinery and eventually break auditing.

**Decision.** Extract reusable machinery to `noclash/kit/` and document its contract in [`docs/kit.md`](kit.md) (Level 6, in preparation by K1), so each new domain provides its own entities, hard rules, objectives, and anonymized data, while the kit provides run structure, mandatory validation, and evidence generation. Comparisons with other projects and what to adapt from each live in [`docs/references.md`](references.md), and Mexican process context in [`docs/scheduling-mexico.md`](scheduling-mexico.md) (Level 6, in preparation by K2 and K3).

**Consequences.** The approach no longer depends on `H01`–`H30` names and can be reused without inheriting this instance's figures; at the same time, **no figure from this repository transfers automatically to another domain**: each domain must define its validator, measure against its own baseline, and verify 0 violations again. This ADR records an architecture decision and intended scope; it **does not** add a new benchmark or claim kit performance in hospitals until an anonymized evaluated instance exists.

**When to revert.** If the target domain has real-time dynamic constraints, continuous resources, or objectives that do not fit kit normalization and Pareto fronting, or if the abstraction layer hides `validate()` traceability and makes violation auditing harder: in that case prefer a domain-specific implementation over forcing the generic kit.

---

## Evidence summary

| Decision | Evidence | Result |
|---|---|---|
| ADR-1 CP-SAT → LNS → NSGA-III/SMS-EMOA | 485 → 0 violations; `cpsat_status=FEASIBLE`; front/time in `data/results.json` | Adopted |
| ADR-2 Tabular ML + fallback | MAE 0.8043 vs 1.0000; 105/35 rows; `uses_model=True` | Adopted |
| ADR-3 DL measured | MAE in `data/results.json`; `uses_dl=False` in 10/10 seeds | **Discarded** |
| ADR-4 RL | No calibrated simulator; static rules | Not used |
| ADR-5 LLM narrates only | Grounding contract over validated results | Narration only |
| ADR-6 Synthetic data | `seed=42`, 26 groups, 61 sessions, 220 students, 140 history rows | Adopted |
| ADR-7 Evidence and scale_benchmark | Explicit comparators; scale_benchmark by disjoint campuses | Limit declared |
| ADR-8 · 4 MOEAs, same budget | `data/benchmark_moea.json`: 120 evaluations each, `hv_2d` 0.530572–0.530573, fronts 5–8, 0 violations | Tie; NSGA-III/SMS-EMOA remains in pipeline |
| ADR-9 · Deterministic budget | `data/determinism_benchmark.json`: evaluations 3/3 identical (`front=18`, `hv_2d=0.5155098321033789`) vs clock 1/3 (fronts 3/14/7) | Adopted in parallel module; additive migration planned |
| ADR-10 · Reusable kit | Domain/machinery separation in `noclash/kit/` (Level 6, in preparation) | Planned architecture, no transferred figures |
