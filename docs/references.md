# What is out there, what we show, and what we should borrow

> **Hook.** If a school coordinator searches for "timetable generator" today, they find dozens of options: a free application with decades of development, a university system used in international competitions, commercial packages evaluating millions of possibilities, and, since 2024, papers that use language models to build schedules. Finding *a* timetable is no longer the hard problem. The hard problem—and the story this repository tells—is being able to answer: **"Why does this timetable break no rules, what valid alternatives existed, and how do I know I will get exactly the same result tomorrow?"**
>
> **Conflict.** Almost no public tool puts those three answers on the same table. Some optimize an aggregated score and return one table; others publish algorithm comparisons on private data nobody can download; commercial products run in real operations but keep their engine and logs closed. Recent literature grows in scale and neural models exactly where this project declares limits.
>
> **What was done.** This document maps the external landscape with verified URLs (checked: **2026-12-29**), compares seven projects against No-Clash Schedules across eight dimensions, and separates two questions honestly: *where we are better* (because we chose to measure that) and *where others win* (because they have decades of work or real data we do not have). It closes with a concrete adaptation backlog prioritized by effort and value.
>
> **Golden rule:** no figure or third-party feature is invented here. When a property is not publicly documented, the text says "not publicly documented" or "not verifiable from an open source," not "does not exist." All project figures come from `data/results.json`, `data/benchmark_moea.json`, `data/determinism_benchmark.json`, `data/seed_benchmark.json`, `docs/moeas.md`, `docs/determinism.md`, `docs/decisions.md`, and `docs/kit.md`.

**Research scope:** **14 distinct verified external projects/tools** and **8 verified 2023–2026 papers**, plus local portals and supporting technical documentation. Sources that could not be fully opened are listed at the end and were not used as evidence.

---

## 1. What is out there and why none tells our story

### 1.1 The open giants: FET and UniTime

The story of automatic school timetabling did not start with an LLM. It starts with **FET (Free Timetabling Software)** by Liviu Lalescu, described on its official page as free software for generating timetables for schools, high schools, and universities, under **GNU AGPL v3**, with version `FET-7.14.2` published on 2026-12-28. Its feature list is a lesson in institutional realism: flexible year/group/subgroup structure, time constraints (availability, "max gaps per day/week", "min resting hours", "max room/building changes", "break periods") and space constraints (preferred rooms, "home room", "max simultaneous in selected time slots"), each with **0.0% to 100.0% weight** (some allow only 100%), XML/CSV input and HTML/XML/CSV export, Spanish localization, and automatic/semi-automatic/manual generation. The site also links a third-party ecosystem of viewers, printers, and substitution managers.

**UniTime** tells another story: the complex campus. It started as a collaborative effort by universities in North America and Europe, is an Apereo Foundation sponsored project, and covers *course timetabling*, exams, event management, and student sectioning, with multiple departmental managers coordinated. Its **CPSolver** library (LGPL) relies on iterative local search over **feasible but incomplete solutions**: "all hard constraints on assigned variables must be satisfied," allowing users to see meaningful progress instead of a complete but invalid timetable; it also supports the *minimal perturbation problem* to minimize changes. It was a finalist in all three ITC 2007 tracks and won two, and application version 4.x is distributed under **Apache 2.0** (3.x was GPL-3.0).

Neither publishes an **explicit Pareto front of feasible solutions with reproducible dominance metrics**. FET weights criteria; UniTime optimizes and offers partial feasible solutions and (per its documentation) multi-user coordination. They are strong products for *operating* an institution; they are not an auditable experiment on trade-offs among six objectives.

### 1.2 Engines and quickstarts: OR-Tools, Timefold, Pyomo, PySCIPOpt

**OR-Tools CP-SAT** (Apache 2.0) is the same solver used by our pipeline, but as a general library rather than a school case: its Python examples include `shift_scheduling_sat.py`, `bus_driver_scheduling_sat.py`, and `gate_scheduling_sat.py`, not a school timetable generator with capacity, shift, or accessibility rules. In `sat_parameters.proto`, the parameters that enable our determinism mode are verifiable (`num_workers`, `random_seed`, `max_deterministic_time`), and the *CP-SAT Primer* documents LNS as "destroy and repair" over subproblems. OR-Tools' advantage is maturity and scale; its limit is that the multi-objective front and audit must be built by the modeler.

**Timefold Solver** (Apache 2.0) is the continuation of Red Hat **OptaPlanner** (forked in April 2023 by the original team, according to the project). It has a *School Timetabling* quickstart in Java/Quarkus with **3 hard constraints** (room conflict, teacher conflict, student-group conflict) and **3 soft constraints** (teacher room stability, teacher time efficiency, subject variety), plus an *Employee Shift Scheduling* quickstart, live coding, and optional Enterprise edition. Its strength is integration with production applications and a declarative *score* model; it does not expose an auditable Pareto front over 6 objectives.

As a toolbox comparison, **Pyomo** (open algebraic modeling, with documentation on near-optimal alternative solution generation) and **PySCIPOpt** (Python interface for SCIP, MIT) are modeling/solving libraries, not school timetabling applications; they appear in recent research (see §1.4).

### 1.3 School GitHub projects and Spanish-speaking ecosystem

On GitHub the landscape is uneven: `UniTime/unitime` has 369 stars and recent activity, while the `school-timetabling` topic is mostly populated by small projects. Two verified examples show different purposes than ours:

- **`rocristoi/openTimetables`** (2 stars, no declared license, last push Dec. 2024): Python backend with OR-Tools for Central/Eastern European schools where **students stay in one room and teachers rotate**, with PDF export. It is a good reminder that the "teacher moves" model is not universal.
- **`bonafide-ngo/opentimetable-cloud`** (AGPL-3.0, activity Dec. 2026): does not compete on the solver; it solves *publication and access*—integration with own databases, API, Open Timetable Format (OTF), WCAG 2.1 AA accessibility, Microsoft Entra ID SSO, and mobile apps.

In the Spanish-speaking and Mexican commercial world, the logic is different: **aSc TimeTables** (Slovak application, 2027 version, "30 years of experience", "200,000 schools" per its global site) evaluates "more than 5,000,000 possibilities", offers substitutions, class register, calendar, room booking, mobile app, and an AI panel that can suggest or apply changes; the trial is unlimited but disables export. Its Mexican face, **aSc Horarios** (`aschorarios.com`, with +52 477 phone/WhatsApp and training courses), translates pain into local terms: "stop making timetables in Excel", "teacher overlaps", "one change ruins all the work". **Untis** (Austrian, >30,000 institutions, ISO 27001, 3-month trial) offers load assistant, weighted criteria, generation of "different timetables" to choose from, inconsistency diagnosis, and manual editing; in Chile, distributor Alexia sells GP-Untis integrated with its Digital Class Book and claims up to 70 diagnostic points and 10 timetable versions (distributor figures, not verified in the engine).

Three more examples complete the local map:

- **SyncroTime** (`syncrotime.com/es`), online, loads teachers, courses, rooms, and constraints and offers "0 clashes", PDF/Excel export, and a 7-day trial; its Chilean partner **BE Academic** pairs it with **SyncroEdu**, which validates specific Chilean regulations (Laws 20.903, 21.625, and 19.070, 65/35 rule, PIE hours from Decree 170). That coupling to *country regulation* is something our model does not have.
- **SIIAU UDG** (Universidad de Guadalajara): not a solver, but the university's integrated information and administration system with course catalog, academic offer, and teacher-schedule query; it is one of the real data layers an optimization tool would need to connect to.
- **EsculEasy** (`softwarecontrolescolar.com.mx`): school-timetable module tied to groups, subjects, teachers, and attendance in Mexican school-control software.

### 1.4 What 2023–2026 research publishes

The literature confirms our comparison is current, not a strawman:

| Year | Work (verified link) | What it contributes and how it relates to this repo |
|---|---|---|
| 2023 | **Hafsa, Wattebled, Jacques & Jourdan**, *Solving a multiobjective professional timetabling problem using evolutionary algorithms at Mandarine Academy*, **International Transactions in Operational Research**, DOI `10.1111/itor.13276` | Real-company model with **18 constraints (hard/soft)** and **5 objectives (2 in conflict)**; compares **NSGA-II, NSGA-III, MOEA/D, IBEA, and SPEA2**, with custom operators and tuning phase, on real company-catalog data published for the community. Academic mirror of our `moea_benchmark`, but with private company data and no declared determinism mode. |
| 2024 | **Moreira & de Freitas**, *A CP-SAT Approach for Academic Resource Timetabling in Higher Education Institutions*, IEEE **ITHET**, DOI `10.1109/ithet61869.2024.10837617` | Interactive OR-Tools CP-SAT model tested on **11 real instances** from a public university. Shows CP-SAT is already a standard real-world path; no multi-objective front. |
| 2024 | **Abgaryan, Harutyunyan & Cazenave**, *LLMs can Schedule*, [arXiv:2408.06993](https://arxiv.org/abs/2408.06993) | Trains LLMs with a supervised dataset of **120k** *job shop scheduling* instances and reports performance comparable to other neural approaches. Context for our ADR-5: with enough data and the right task, an LLM can compute; here there is neither dataset nor hard-rule guarantee. |
| 2024 | **Opris, Dang, Neumann & Sudholt**, *Runtime Analyses of NSGA-III on Many-Objective Problems*, [arXiv:2404.11433](https://arxiv.org/abs/2404.11433) (GECCO 2024) | Theoretical analysis of NSGA-III for an arbitrary number of objectives; gives guidance for scaling **reference-point count and population size**. Supports the `docs/moeas.md` discussion on `n_partitions=2 → 21 directions` in 6D. |
| 2025 | **Gu, Krish, Sohail, Thakur, Sabrina & Fan**, *From Integer Programming to Machine Learning: A Technical Review on Solving University Timetabling Problems*, **Computation** 13(1):10, DOI `10.3390/computation13010010` | Review of **95 integer-programming models (1990–2023)**: CPLEX is the most frequent solver and OR-Tools CP-SAT appears in 1 model; identifies ML hybrids as future work. Places our CP-SAT + LightGBM hybrid cautiously within the trend. |
| 2025 | **Atias & Doychev**, *LLM Implementation for Multi-Objective University Timetabling: Technical Description*, IEEE **ICAI**, DOI `10.1109/icai67591.2025.11325059` | Evaluates **11 LLMs (1B–27B)** on CPU with a LangGraph state machine over **5 timetable dimensions**; reports better consistency from Gemma3:12B vs. Llama. A real attempt to *optimize* with LLMs, exactly the role ADR-5 forbids here due to lack of feasibility verification. |
| 2026 | **Oukhouya, Oukhouya & Azami Hassani**, *A three-phase constraint programming approach for school timetabling*, **Scientific African**, DOI `10.1016/j.sciaf.2026.e03806` | Sequential 3-phase decomposition with CP-SAT on instances inspired by **real Moroccan schools** (from <13 rooms/9 groups to ≥31 rooms/20 groups). Shows the value of decomposing the model as instances grow: one of the adaptations recommended in §3. |
| 2026 | **Antunes-Batista, Atta, Basto-Fernandes, Yevseyeva & Emmerich**, *Multiobjective Optimization Approaches for Room Allocation in University Course Timetabling*, **Procedia Computer Science** DOI `10.1016/j.procs.2026.03.037` / [arXiv:2612.17350](https://arxiv.org/abs/2612.17350) | **4 objectives + 2 hard constraints**; compares **NSGA-II, NSGA-III, and MOEA/D** variants (jMetal + local search) against an ILP in **Pyomo + Gurobi** with real semester data: **~10,000 students, >26,000 sessions, >120 rooms, and >20 room types**. Valuable uncomfortable reference: at real institutional scale, they have data we do not. |

**Reading of this map:** academia already compares MOEAs in timetabling, already uses CP-SAT + LNS, and already experiments with LLMs. What is unusual in a portfolio case study is *closing the evidence loop*: common feasible seed, equal budget, independent validator, bit-identical repeatable mode, and published negative results. That—not algorithm novelty—is our story.

---

### 1.5 Comparison table (7 external + this project)

Cells describe **what is documented and could be verified**; "not verifiable" means the software is closed or public documentation does not declare that property, **not** that the feature is absent.

| Project | Hard constraints | Multi-objective / Pareto | Reproducibility | Data / provenance | Explainability | Deployment | License |
|---|---|---|---|---|---|---|---|
| **FET 7.14.2** (Liviu Lalescu) | Very broad catalog of time and space constraints; each with 0–100% weight (some only 100%) | Weighted criteria, automatic/semi-automatic/manual generation; **no documented Pareto front** | Not publicly documented | XML/CSV input; HTML/XML/CSV output; no included institutional dataset | Constraints named in `.fet` file; external ecosystem (e.g., `fetrunner` to isolate difficult constraints) | Qt on Linux/Windows/macOS, `fet-cl`, admin GUI, and third-party viewers | **AGPL-3.0** |
| **UniTime 4.x** | Courses, exams, events, and sectioning; **CPSolver** models CSP/COP with hard constraints on assigned variables and operates on **partial feasible solutions** | Optimization by institutional criteria and student conflicts; **no published Pareto front** | Public benchmark datasets on official site and ITC 2007 results; bit-identical repeatability not declared | XML interfaces; public course timetabling, student sectioning, and exam datasets | Partial feasible solutions visualizable (CPSolver), manager-oriented; extensive documentation | Distributed multi-department web app, SIS integration, public demo | **Apache 2.0** (4.x); CPSolver **LGPL**; 3.x **GPL-3.0** |
| **aSc TimeTables 2027** | Closed engine; "evaluates >5,000,000 possibilities"; detects teacher, group, and room clashes | "Balanced timetable" by user criteria; **no documented Pareto front** | Not verifiable (proprietary) | Data loaded by school; no public dataset; trial disables export | Administration UI, conflict diagnosis, substitution module | Windows and online (EduPage), mobile app, class register, calendar, room booking; support and courses (in MX, `aschorarios.com`) | **Proprietary** (license + maintenance after 2 years) |
| **Untis Timetabling** | Criteria and availability with coordinator-defined weights; inconsistency diagnosis | Generates "different timetables" to choose among several results; **no documented Pareto front or metrics** | Not verifiable (proprietary) | School-year, subject, teacher, room, and availability setup assistant | Built-in diagnosis tool after manual corrections; manual editing | Browser and Desktop, >30,000 institutions, ISO 27001, mobile apps, multi-week and MultiUser modules | **Proprietary** (3-month trial, quote) |
| **Timefold Solver** (OptaPlanner fork) | School quickstart: **3 hard** (room, teacher, group) and **3 soft**; declarative constraints with Hard/Soft level | Score maximization with hard/soft hierarchy; **no multi-objective front** | Bit-identical equality not declared in consulted documentation | Open-source quickstarts; no Mexican school dataset | Explicit constraints in code with level and description (`README` in quickstart) | Java/Kotlin + Quarkus, *live coding*, container, Community and Enterprise editions | **Apache 2.0** (Solver) + paid Enterprise |
| **OR-Tools CP-SAT** (examples) | General modeling: hard/soft constraints of the programmed problem; `shift_scheduling_sat.py` as shift example | Scalar objective / satisfaction; **no native Pareto front** | `sat_parameters.proto` documents `num_workers`, `random_seed`, and `max_deterministic_time` (deterministic time, not bit-identical guarantee across versions) | Open examples on GitHub; no school institutional data | Solver logs and INFO/INFEASIBLE; explanation depends on modeling | Python/C++/Java/.NET library; no school-coordination UI | **Apache 2.0** |
| **openTimetables** (`rocristoi`) | Python backend + OR-Tools; fixed-room / rotating-teacher model (Central/Eastern Europe) | Automatic generation of one timetable; **no documented Pareto** | Not publicly documented | School data; no public dataset; PDF export | Simple web table UI | Web app (`open-timetables.tech`), 2 stars, no activity since Dec. 2024 | **No declared license** on GitHub |
| **No-Clash Schedules** (this repository) | **30 hard rules H01–H30** modeled in CP-SAT and revalidated by `validate()`; **0 violations** (baseline 485 → 0) | **6 conflicting objectives O1–O6**; auditable non-dominated front; **4 MOEAs with equal budget** | `evaluaciones` mode: **3/3 bit-identical** and stable with `PYTHONHASHSEED`; `reloj` mode: 1/3 (declared) | Optimization **100% synthetic** (`seed=42`); ingestion/audit of **57 real public anonymized rows** from UNAM FI, never mixing institutions and never feeding the optimizer | `validator.counts` per rule, objective vectors, `contingency` with move diff, `explainer` with grounding stamp | Streamlit (8 tabs) and self-contained static site; local CPU, no network or keys | **MIT** |

**Why none tells our story:** FET, UniTime, aSc, and Untis solve *operations*; OR-Tools, Timefold, and Pyomo provide *the engine*; papers compare algorithms but do not deliver a reproducible artifact with Mexican public provenance. None puts the triad **certified feasibility → multi-objective Pareto front → bit-identical repeatability** in one place, together with explicit documentation of what *could not* be done.

---

## 2. Why our project is better at X (with precision)

> We are not "better" at generating timetables for a real school: we do not have a real school. We are better at **evidence quality**. Each advantage below is a measurable design choice, with scope and limits.

### X1 · Auditable Pareto front with 30 hard rules and guaranteed 0 violations

In the base run (`data/results.json`, `seed=42`, `time_limit=25.0 s`), the simulated handcrafted baseline accumulates **485 violations across 15 rules** (H14 with 310, H03 and H04 with 42 each) and the validated schedule closes at **0 violations across all 30 rules H01–H30**, with `cpsat_status = "FEASIBLE"`. The golden rule is architectural: hard rules go to the solver **and** to the validator before and after each transformation; objectives are explored only over feasible individuals and a penalty is never reported as a solution.

The contrast is concrete, not rhetorical: Timefold's school quickstart declares **3 hard + 3 soft**, Antunes-Batista et al. (2026) work with **2 hard + 4 objectives** on the room-allocation subproblem, and Hafsa et al. (2023) model **18 hard/soft constraints and 5 objectives** on a company dataset. Our model is not "more real": it is **more explicit about the boundary between non-negotiable and negotiable**, and publishes per-rule counts for any schedule, including an external one. That allows answering *"what broke and where?"* without opening the engine.

### X2 · 4-MOEA comparison with equal budget and common seed

`docs/moeas.md` and `data/benchmark_moea.json` do not say "NSGA-II wins." They say something more useful: **a fair experiment was designed**. The four `pymoo` 0.6.1 algorithms (NSGA-II, NSGA-III, RVEA, MOEA/D) receive **exactly the same 9 already-feasible schedules** (CP-SAT + 12 LNS iterations, revalidated), the same integer operators, and **120 evaluations each** (9 seed + 111 MOEA) over the 6 normalized objectives:

| Algorithm | Evaluations | `front_size` | `hv_2d` | `spacing` | `violaciones_max` |
|---|---:|---:|---:|---:|---:|
| NSGA-II | 120 | 8 | **0.530573** | 0.004168 | 0 |
| NSGA-III | 120 | 6 | 0.530573 | 0.003352 | 0 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | 0 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | 0 |

**Actual conclusion:** no clear winner at 120 evaluations; all four tie in 2D hypervolume to the sixth decimal and differences are in front breadth and uniformity (RVEA gets the best `spacing`). The document also explains why `hv_6d = None`: there is no agreed 6D reference point and computing one would produce a misleading comparison, and it documents three concrete `pymoo` 0.6.1 limitations (MOEA/D requires explicit `ref_dirs` for >3 objectives, does not support constraints natively, and uses `LoopwiseAlgorithm`, so budget is cut from the `Problem`). Compared with Hafsa et al. (2023)—who tune five MOEAs—the value here is in the **controlled design and the nature of the tie**, not in a medal.

### X3 · 3/3 determinism mode and evaluation-based budget

`docs/determinism.md` shows why "fixing the seed" is not enough: the main optimizer cuts by `time.monotonic()`, so with the same seed 42 and the same nominal 25 s limit it produced **1/3 identical repetitions** (fronts of 3, 14, and 7 solutions; `hv_2d` from 0.5134 to 0.5306). The additive `determinism` mode replaces wall clock with **160 exact evaluations**, sorts every CP-SAT model iteration (`sorted`) to remove `PYTHONHASHSEED` dependence, uses `num_workers=1`, `random_seed`, and `max_deterministic_time=1.0` (OR-Tools deterministic unit, *not* wall seconds), and caches the canonical seed:

| Mode | Repetitions identical to first | `front_size` | `hv_2d` |
|---|---:|---:|---:|
| `evaluaciones` (160 eval.) | **3/3** | 18, 18, 18 | 0.5155098321033789 in all 3 |
| `reloj` (`time_limit=25.0`) | 1/3 | 3, 14, 7 | 0.513380… / 0.524878… / 0.530584… |

Stability across processes was also verified with `PYTHONHASHSEED=1`, `42`, and `777` (same seed signature and same 18 vectors). The migration proposed in the document is **additive** and does not break existing tests. Declared limit: `max_deterministic_time` is reproducible for the same OR-Tools version, not guaranteed bit-identical across solver versions. None of the projects compared in §1.5 publishes a measurement of this kind.

### X4 · Mexican public provenance without inventing an institution

While most academic work uses private data or historical benchmarks (Hafsa 2023, Moreira 2024, Oukhouya 2026, Antunes-Batista 2026), here **optimization** and **real ingestion** were cleanly separated:

- The optimizer runs on a **100% synthetic** instance (`seed=42`, 26 groups, 61 sessions, 220 students, 14 teachers, 11 rooms, 30 hard rules).
- `data/real/` contains **57 real public anonymized rows** from UNAM Facultad de Ingeniería (semester 2027-1, teachers `DOC-###`, no student PII), with URL, query date, documented normalization, and informative overlap audit.
- Level 6 adds the bridge (`mexico_bridge.py`, `docs/mexico-data-bridge.md`): each Mexican source is analyzed **separately**, `cobertura_agregada` and `brecha_para_school_instance` are published (missing real enrollment per group, same-campus capacity, teacher availability, per-room equipment, complete days), and **no fake `SchoolInstance` is built**.

The advantage is not "having real data from a school": it is **being able to show exactly what was verified and what is missing** for a real campus to feed the model. That discipline is what makes the other figures trustworthy.

### X5 · Reusable kit with the same audit outside the school domain

`docs/kit.md` and `noclash/kit/` separate domain vocabulary from the engine: two templates—hospital guard shifts across two sites and exam scheduling in rooms—are solved with **0 violations across all 30 hard rules** and fronts of **46** and **43** solutions (`seed=42`), with the same validation and the same ML contract. The kit declares its limits instead of selling them as strengths: discrete 9-position blocks, two fixed shifts, one fixed actor per task, one-free-resource buffer per site. None of the §1.5 projects offers a generic JSON adapter over an already-audited engine with that level of assumption explicitness.

### X6 · Negative results: DL discarded, RL and LLM outside the decision

ADR-3 trains a 2-layer NumPy MLP on **320 samples / 62 features / 130 epochs** to estimate objectives and compares it against mean and LightGBM. Result: **it does not beat LightGBM**, validation loss worsens at the end (while training loss drops, an overfitting signal), and `uses_dl = False` in **10/10 seeds** of `data/seed_benchmark.json`. It also documents why **RL is not used** (static and discrete rules, no calibrated simulator) and why the **LLM only narrates** already-validated figures with a `grounding` stamp (ADR-4, ADR-5).

This does not contradict Abgaryan et al. (2024), who train LLMs with 120k *job shop* instances, nor Atias & Doychev (2025), who evaluate 11 LLMs in a multi-objective framework: the conclusion is scoped to **our label volume and our 0-violation contract**. The portfolio difference is publishing the failed experiment with its MAEs in `data/results.json` instead of hiding it.

---

## 3. Where others win and what to adapt

> Ego check: a reproducible case study on CPU with 61 synthetic sessions **is not a school product**. If a real coordination office asked to deploy this tomorrow, FET, UniTime, aSc, Untis, and Timefold would win in almost everything that is not method evidence.

### 3.1 Where others win (no euphemisms)

| Actor | Verified real advantage | Why it beats us today |
|---|---|---|
| **FET** | Decades of institutional constraints (availability, rest, gaps, building changes, preferred rooms), 0–100% weights, CSV/XML, Spanish, GUI, and viewer/substitution ecosystem; version 7.14.2 (2026-12-28) | Our 30-rule catalog is fixed and written for *one* synthetic high school; no per-campus configurable profile and no admin capture UI. |
| **UniTime** | Distributed web system for multiple departments, courses + exams + events + student sectioning; partial feasible solutions and public benchmark datasets | We do not model student sectioning or multi-department coordination; one instance, one pair of shifts, 5 days × 9 blocks. |
| **Timefold / OptaPlanner** | Real integration in Java/Kotlin applications, ConstraintStreams, *live coding*, documentation, community, and Enterprise support edition; school and shift quickstarts | We offer JSON/Streamlit and a static site, with no production API, no support, and no multi-user operation. |
| **aSc / Untis** | Massive deployment (>200,000 schools per aSc; >30,000 institutions and ISO 27001 per Untis), mobile apps, substitutions, class register, family publication, diagnosis, and manual editing; in Mexico and Chile there are distributors, phone, WhatsApp, and training | Zero institutional deployment, zero support, zero family publication, zero school-control integration; the demo "user" is the portfolio reader. |
| **SyncroTime / SyncroEdu (BE Academic)** | Coupling to **local regulation** (in Chile: Law 20.903, 21.625, 19.070, 65/35 rule, PIE hours) and drag-and-drop editor with clash detection | H01–H30 include no country regulation or teacher-law module; Mexican inspiration is documentary, not a legal module. |
| **OR-Tools / Pyomo / Gurobi in research** | Solver scale and maturity: Antunes-Batista et al. (2026) solve room allocation with ~10,000 students and >26,000 sessions; Oukhouya et al. (2026) decompose real schools in 3 CP-SAT phases | Our instance has 61 sessions and runs with `time_limit=25.0 s` on CPU; the measured scaling (`scale_benchmark.py`) uses **disjoint campuses**, not one giant campus nor shared resources across sites. |

### 3.2 Adaptation backlog (prioritized by value ÷ effort)

The logic is not "copy features until we look like aSc." It is to take **concrete, verifiable ideas** from previous projects without breaking the frozen `domain.py` contract or the portfolio scope.

| Priority | Adaptation (from whom) | Value | Effort | How it fits without breaking what we have |
|---|---|---|---|---|
| **P0 · 1** | **Per-institution rule profiles + custom constraints** (FET, Timefold ConstraintStreams, SyncroEdu) | **High**: turns fixed 30 rules into a declarative profile (mandatory / activatable / threshold parameters) and opens the door to local regulation | **Low–medium**: configuration layer over `validator` and `optimizer`, without touching `domain.py` | A `prepa-general` profile reproduces exactly H01–H30 with 0 violations; a `campus-X` profile enables/disables allowed rules and declares in the report which profile was used. A rule is never silently relaxed: the profile is part of the evidence. |
| **P0 · 2** | **Bulk CSV/Excel import + assisted mapping** (FET CSV/XML, SyncroTime, `mexico_bridge.esquema_importacion`) | **High**: this is the step that currently prevents feeding the optimizer with real Mexican data | **Low**: `real_ingest.py` already validates CSV, anonymizes to `DOC-###`, and records `Procedencia`; missing pieces are column adapter and per-field gap report | Reuse `esquema_importacion` and `brecha_para_school_instance` to generate a *preview* "field → source → available/missing" before running `optimize()`. Never merge rows from different institutions. |
| **P0 · 3** | **Shadow mode + change log** (Untis diagnosis/history, aSc substitutions, `contingency.py`) | **High**: lets coordination compare the front against the current timetable *without publishing anything*, and keep a record of each move | **Low–medium**: `validator.validate()` already audits external schedules and `contingency.py` already produces move diffs | Run the front in shadow mode over an anonymized current timetable, report `counts` per rule and delta of the 6 objectives; add date, profile, and seed to the log. Authority remains human. |
| **P1 · 4** | **Coordination export and views** (FET HTML/CSV, SyncroTime PDF/Excel, OpenTimetable Cloud OTF/SSO/WCAG) | **Medium**: makes the chosen alternative usable outside the demo | **Medium**: table generators by group/teacher/room, CSV for Excel, and an accessible viewer | Reuse `site/` and `build_site.py` as the base for a self-contained export; no external dependencies in the static page. |
| **P1 · 5** | **Decomposition by shift/building when CP-SAT finds no seed** (UniTime multi-department, Oukhouya 2026 3-phase CP-SAT) | **Medium–high**: addresses the feasibility limit declared in ADR-1 | **Medium–high**: requires coordinating submodels and revalidating globally | Keep `validate().valid == True` as a mandatory gate; document that decomposition is not equivalent to one giant campus. |
| **P2 · 6** | **Scale with multi-worker CP-SAT / native LNS** (OR-Tools, Antunes-Batista 2026) | **High in production, low in portfolio** | **High**: would mean abandoning 3/3 bit-identical mode or making it opt-in | Make the *trade-off* explicit instead of hiding it: evaluation-based determinism mode for evidence, multi-worker mode for scale, with the same H01–H30 audit in both. |

**What not to copy:** aSc's AI that edits data without a verification layer (ADR-5: LLM only narrates validated data), dozens of inherited FET constraints without a profile that justifies them (rule inflation without Mexican evidence), or an UNTIS module marketplace before having a single real campus with authorized anonymized data.

---

## 4. Verified sources (checked: 2026-12-29)

All URLs returned HTTP 200 (or a valid API/GitHub API response) when checked. For Wiley, IEEE, and Elsevier articles whose publisher pages block automated access, verification of title, year, authors, venue, DOI, and abstract was done in **OpenAlex**; both the DOI and OpenAlex record are included so any reader can cross-check.

### Projects and technical documentation

1. FET — main page (AGPL-3.0, version 7.14.2, 2026-12-28): https://lalescu.ro/liviu/fet/
2. FET — features (constraints, weights, formats, languages): https://lalescu.ro/liviu/fet/features.html
3. FET — tools and related projects (AURORA, KHE, `fetrunner`, viewers): https://lalescu.ro/liviu/fet/toolslinks.html
4. UniTime — official site (components, Apereo, ITC 2019): https://www.unitime.org/
5. UniTime — CPSolver library (local search over partial feasible solutions, LGPL): https://www.unitime.org/index.php?tab=1
6. UniTime — licenses (Apache 2.0 in 4.x, GPL-3.0 in 3.x): https://www.unitime.org/uct_license.php
7. UniTime — repository (GitHub API, 369 stars, Apache-2.0): https://github.com/UniTime/unitime
8. aSc TimeTables — global site (2027 version, 5,000,000 possibilities, substitutions, AI): https://www.asctimetables.com/
9. aSc TimeTables — pricing and trial: https://www.asctimetables.com/a/des-prix
10. aSc Horarios Mexico — Spanish site with local contact: https://aschorarios.com/
11. Untis Timetabling — product (weighted criteria, multiple results, diagnosis): https://www.untis.com/en/timetabling-substitutions/timetabling
12. Untis — platform (>30,000 institutions, ISO 27001, 3-month trial): https://www.untis.com/en
13. Untis — Spanish help: https://webhelp.untis.com/HTML/WebHelp/sp/untis/index.html
14. Timefold Solver (Apache 2.0, continuation of OptaPlanner): https://timefold.ai/solver
15. Timefold — *School Timetabling* quickstart (3 hard + 3 soft): https://github.com/TimefoldAI/timefold-quickstarts/blob/stable/use-cases/school-timetabling/README.md
16. Timefold — blog *OptaPlanner continues as Timefold*: https://timefold.ai/blog/optaplanner-fork
17. OR-Tools — repository (GitHub API, Apache-2.0): https://github.com/google/or-tools
18. OR-Tools — example `shift_scheduling_sat.py`: https://github.com/google/or-tools/blob/stable/examples/python/shift_scheduling_sat.py
19. OR-Tools — `sat_parameters.proto` (`num_workers`, `random_seed`, `max_deterministic_time`): https://github.com/google/or-tools/blob/stable/ortools/sat/sat_parameters.proto
20. The CP-SAT Primer — LNS chapter: https://d-krupke.github.io/cpsat-primer/lns.html
21. Pyomo — official documentation: https://pyomo.readthedocs.io/en/stable/
22. PySCIPOpt — official tutorials: https://pyscipopt.readthedocs.io/en/latest/tutorials/
23. `rocristoi/openTimetables` (Python + OR-Tools, fixed room / rotating teachers): https://github.com/rocristoi/openTimetables
24. `bonafide-ngo/opentimetable-cloud` (AGPL-3.0, OTF, SSO, WCAG 2.1 AA): https://github.com/bonafide-ngo/opentimetable-cloud
25. `briansimpo/pytimetable` (MIT constraint-programming framework): https://github.com/briansimpo/pytimetable
26. SyncroTime — Spanish generator: https://syncrotime.com/es/
27. BE Academic (Chile) — SyncroEdu (regulation) + SyncroTime (timetables): https://beacademics.com/
28. Alexia Educación (Chile) — GP-Untis distributor: https://alexiaeducacion.cl/untis/
29. SIIAU — Universidad de Guadalajara: https://siiau.udg.mx/
30. EsculEasy — school timetable module: https://softwarecontrolescolar.com.mx/horarios-escolares/

### Papers and benchmarks (2023–2026)

31. Hafsa, Wattebled, Jacques & Jourdan (2023), *International Transactions in Operational Research*, DOI: https://doi.org/10.1111/itor.13276 · record and abstract: https://openalex.org/works/W4324153641
32. Moreira & de Freitas (2024), IEEE ITHET, DOI: https://doi.org/10.1109/ithet61869.2024.10837617 · record and abstract: https://openalex.org/works/W4406459954
33. Abgaryan, Harutyunyan & Cazenave (2024), *LLMs can Schedule*: https://arxiv.org/abs/2408.06993
34. Opris, Dang, Neumann & Sudholt (2024), *Runtime Analyses of NSGA-III on Many-Objective Problems*: https://arxiv.org/abs/2404.11433
35. Gu et al. (2025), *Computation* 13(1):10, DOI: https://doi.org/10.3390/computation13010010
36. Atias & Doychev (2025), IEEE ICAI, DOI: https://doi.org/10.1109/icai67591.2025.11325059 · record and abstract: https://openalex.org/works/W7124179462
37. Oukhouya, Oukhouya & Azami Hassani (2026), *Scientific African*, DOI: https://doi.org/10.1016/j.sciaf.2026.e03806 · record and abstract: https://openalex.org/works/W7249370872
38. Antunes-Batista et al. (2026), *Procedia Computer Science*, DOI: https://doi.org/10.1016/j.procs.2026.03.037 · open preprint: https://arxiv.org/abs/2612.17350 · record: https://openalex.org/works/W7140220268

### Sources that could not be fully opened

For transparency, **none of these were used as evidence for features or figures**; they are listed only as indexed snippets or discarded:

- `https://onlinelibrary.wiley.com/doi/full/10.1111/itor.13276` → **HTTP 403** (bot verification); article verified by DOI + OpenAlex (source 31).
- `https://ieeexplore.ieee.org/document/10837617` and `https://ieeexplore.ieee.org/document/11325059` → **HTTP 202** with empty body (anti-bot challenge); verified by DOI + OpenAlex (sources 32 and 36).
- `https://www.sciencedirect.com/science/article/pii/S2468227626006319` and `https://www.sciencedirect.com/science/article/pii/S1877050926006290` → **HTTP 403**; metadata and abstracts verified by OpenAlex (sources 37 and 38).
- `https://www.untis.at/en/products/untis-timetable-scheduling` → redirects to **HTTP 404**; current `untis.com` page was used (source 11).
- `https://www.grupologiclatam.com/productos/unticloud/` (UntiCloud, LATAM Untis distributor) → **connection timeout**; only appeared in search index, so **no feature is claimed from it**.
- `https://api.crossref.org/works/...` and `https://export.arxiv.org/api/query` returned **HTTP 429** rate limit; OpenAlex and `arxiv.org/abs/...` pages (HTTP 200) were used instead.

---

## 5. Closing note for an interview reader

A timetable generator can be a product (aSc, UNTIS, FET, UniTime), a solver (OR-Tools, Timefold), or a research line (Hafsa 2023, Antunes-Batista 2026). This repository chose to be **an auditable case study**: it shows that 30 hard rules, 6 conflicting objectives, 4 MOEAs compared under the same budget, and 3 bit-identical repetitions can be reconciled, *and* it states out loud that DL did not work, that optimizer data is synthetic, and that a real campus still needs to collect enrollment, capacity, and availability before turning the engine on.

Portfolio maturity is not measured by how many tools it claims to beat, but by whether it can point, with verifiable links, to **where others win and what it would need to adapt to stop being a case study**. That is the story this document tells.
