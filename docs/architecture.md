# No-Clash Schedules Architecture

> Layer, contract, and extension-point documentation. Executable contracts are
> frozen in [`CONTRATO.md`](../README.md) and [`CONTRATO-NIVEL2.md`](../README.md):
> **`noclash/domain.py` is not modified**. For the formal formulation, see
> [`docs/formulation.md`](formulation.md); for the readable case study,
> [`docs/problem.md`](problem.md).

---

## 1. Guiding principle

**Code computes and audits; the model only forecasts enrollment; the LLM only narrates what was already validated.**

The architecture separates two requirement types that must not be mixed:

- **Hard rules (H01–H30):** binary, non-negotiable conditions verified by `validator.validate()` and modeled as CP-SAT constraints. A single violation invalidates a schedule, regardless of objective quality.
- **Soft objectives (O1–O6):** preferences and quality measures to minimize; they compete with each other and are explored with local search and a multi-objective genetic algorithm **only over already feasible schedules**.

This separation makes “solved” evidence-based: `valid == True` is an entry and exit gate, not an average or a weight.

---

## 2. Data flow (pipeline)

```mermaid
flowchart TD
    subgraph DATA["Data layer"]
        GEN["generator.py · generate_instance(seed=42)"]
        IO["io.py · load_instance / save_instance / schedule_to_rows"]
        FILE["data/school_instance.json and .csv"]
        BASE["instance.baseline · greedy first-fit without validation"]
    end

    subgraph FORECAST["Forecast layer"]
        ML["demand_ml.py · LightGBM with temporal split"]
        FC["forecast · group_id to expected enrollment"]
        FB["fallback · uses_model=False uses last known value"]
    end

    subgraph OPT["Optimization layer"]
        CP["optimizer.build_cpsat_feasible · feasible seed H01-H30"]
        LNS["LNS · repair and local improvement"]
        MOEA["NSGA-III/SMS-EMOA / pymoo · non-dominated front"]
    end

    subgraph AUDIT["Audit and objectives layer"]
        VAL["validator.validate · 30 rules, counts and evidence"]
        OBJ["objectives.evaluate / normalize / objective_vector"]
    end

    subgraph ORCH["Orchestration and output"]
        PIPE["pipeline.run_pipeline / export_results"]
        RES["data/results.json"]
        APP["app.py · Streamlit, 7 tabs"]
        SITE["build_site.py · site/data.js and site/index.html"]
    end

    subgraph EXT["Level 2 extensions · read validated results"]
        DL["dl_surrogate.py · MLP measured and discarded"]
        CONT["contingency.py · repairs incidents"]
        EXPL["explainer.py · verified narration"]
        ESC["scale_benchmark.py · benchmark by campuses"]
    end

    GEN --> IO --> FILE
    GEN --> BASE
    IO --> ML
    ML -->|"beats baseline on MAE"| FC
    ML -->|"does not beat"| FB
    FC --> CP
    FB --> CP
    CP -->|"feasible seed or None"| LNS --> MOEA
    CP --> VAL
    LNS --> VAL
    MOEA --> VAL
    VAL --> OBJ --> PIPE
    BASE --> VAL
    PIPE --> RES
    RES --> APP
    RES --> SITE
    RES -.-> CONT
    RES -.-> EXPL
    RES -.-> DL
    GEN -.-> ESC
```

**Arrow reading:**

```
generator.py (seed=42, synthetic data)
  → io.py (serializable instance)
  → demand_ml.py (expected enrollment n_hat_g, or fallback)
  → optimizer.py: CP-SAT (H01–H30 seed) → LNS → NSGA-III/SMS-EMOA (feasible only)
  → validator.py + objectives.py (0 violations + 6-objective vector)
  → pipeline.py → data/results.json
  → app.py (Streamlit)  |  build_site.py → site/ (GitHub Pages)
```

**Flow notes:**

- `validate()` runs on the baseline and on the best solution, and every solution entering or leaving `optimizer.optimize()` is validated.
- `dl_surrogate.py` trains an MLP on candidate schedules and compares it against LightGBM and the mean; it would be adopted only if it wins by at least 2% on validation. In the base run `uses_dl = false` and it does not intercept the pipeline.
- If CP-SAT returns `None` and there is no repairable seed, the pipeline **fails without inventing a schedule**: `run_pipeline()` raises `RuntimeError`. See `docs/problem.md`, section 8.

---

## 3. Entity model

```mermaid
erDiagram
    SCHOOL_INSTANCE ||--o{ ROOM : contains
    SCHOOL_INSTANCE ||--o{ PROFESSOR : employs
    SCHOOL_INSTANCE ||--o{ COURSE : offers
    SCHOOL_INSTANCE ||--o{ GROUP : groups
    SCHOOL_INSTANCE ||--o{ STUDENT : enrolls
    SCHOOL_INSTANCE ||--o{ SCHOOL_EVENT : reserves
    SCHOOL_INSTANCE ||--o{ HISTORICAL_RECORD : records
    SCHOOL_INSTANCE ||--o{ MEETING : baseline
    GROUP ||--o{ SESSION_SPEC : defines
    GROUP }o--o{ STUDENT : enrolls
    GROUP }o--|| COURSE : takes
    GROUP }o--|| PROFESSOR : taught_by
    SCHEDULE ||--o{ MEETING : contains
    MEETING }o--|| SESSION_SPEC : instance_of
    MEETING }o--|| GROUP : belongs_to
    MEETING }o--|| PROFESSOR : taught_by
    MEETING }o--|| ROOM : occupies
    VALIDATION_REPORT ||--o{ VIOLATION : reports
    SCHOOL_INSTANCE {
        string id PK
        string name
        int seed
        tuple days
        dict block_times
    }
    ROOM {
        string id PK
        string name
        int capacity
        string building
        tuple equipment
        bool accessible
        string turno
    }
    PROFESSOR {
        string id PK
        string name
        string department
        tuple unavailable
        tuple preferred
        tuple avoided
        int max_blocks_day
        int max_blocks_week
        string home_building
        int seniority
    }
    COURSE {
        string id PK
        string name
        int semester
        string area
        bool is_elective
        tuple prerequisites
        bool requires_lab
        tuple equipment
    }
    SESSION_SPEC {
        string id PK
        int duration
        bool needs_lab
    }
    GROUP {
        string id PK
        string course_id FK
        string turno
        string professor_id FK
        int enrollment
        int min_enrollment
        tuple student_ids
        tuple sessions
    }
    STUDENT {
        string id PK
        string turno
        bool needs_accessible
        bool works
    }
    SCHOOL_EVENT {
        string id PK
        string name
        int day
        int block
        string scope
        tuple group_ids
    }
    HISTORICAL_RECORD {
        string period PK
        string group_id FK
        string course_id FK
        string turno
        int semester
        string area
        int capacity
        int enrolled
        int prior_enrolled
        bool is_elective
    }
    MEETING {
        string session_id PK
        string group_id FK
        string professor_id FK
        string room_id FK
        int day
        int block
        int duration
    }
    SCHEDULE {
        string instance_id PK
        dict meetings
        string strategy
        dict meta
    }
    VIOLATION {
        string rule
        string message
        tuple session_ids
        dict evidence
    }
    VALIDATION_REPORT {
        bool valid
        list violations
        dict counts
        int hard_checked
    }
```

**Invariants respected by every module**:

- `Schedule.instance_id == instance.id`.
- `Meeting.session_id` matches `SessionSpec.id`; `Meeting.group_id` matches `Group.id`; `Meeting.professor_id` matches `Group.professor_id`; `Meeting.room_id` matches `Room.id`.
- `Meeting.duration == SessionSpec.duration`; `Meeting.block` is the start block and `Meeting.blocks = (block, ..., block + duration - 1)`.
- All blocks are inside `TURNS[group.turno]` (`M` = 0..3, `V` = 5..8); block 4 never has class.

---

## 4. Layers and contracts

| Layer | Modules | Responsibility | Main contract |
|---|---|---|---|
| **1. Domain** | `domain.py` (frozen) | Immutable entities, shift constants, result containers | `SchoolInstance`, `Schedule`, `Meeting`, `Violation`, `ValidationReport`, `DAYS`, `TURNS`, `BLOCK_TIMES` |
| **2. Data** | `generator.py`, `io.py` | Deterministic synthetic instance (`seed=42`) and JSON/CSV serialization | `generate_instance(seed=42)`, `save_instance`, `load_instance`, `save_schedule`, `load_schedule`, `schedule_to_rows`, `io.main()` |
| **3. Forecast** | `demand_ml.py` | Expected enrollment $\hat n_g$ per group with temporal split and fallback | `train_demand_model(instance) -> DemandResult(mae_model, mae_baseline, uses_model, forecast, feature_importance, note, split_info)` |
| **4. Optimization** | `optimizer.py` | CP-SAT feasible seed, LNS, and NSGA-III/SMS-EMOA over feasible solutions | `build_cpsat_feasible(instance, forecast=None, seed=42, time_limit=30.0) -> Schedule \| None`, `optimize(...) -> OptimizationResult(front, baselines, metrics, runtime_s, validated)`, `dominates`, `pareto_front`, `hypervolume_2d` |
| **5. Audit and evaluation** | `validator.py`, `objectives.py` | Single source of truth for H01–H30 and the 6 objectives | `HARD_RULES`, `validate(instance, schedule, forecast=None) -> ValidationReport`, `OBJECTIVE_NAMES`, `evaluate`, `normalize`, `objective_vector`, `weighted_score` |
| **6. Orchestration** | `pipeline.py` | Runs all stages and exports a self-contained JSON | `run_pipeline(seed=42, time_limit=25.0, dl_samples=320) -> PipelineResult`, `export_results`, `main()` |
| **7. Presentation** | `app.py`, `build_site.py`, `site/` | Interactive demo and static page for GitHub Pages | Streamlit with 7 tabs; `build_data_js()` writes `window.HORARIOS_DATA` from `data/results.json` |
| **8. Extension (Level 2)** | `dl_surrogate.py`, `contingency.py`, `explainer.py`, `scale_benchmark.py` | Measured DL experiment, incident repair, grounded explanation, campus benchmark | Consume `SchoolInstance`/`Schedule` or `data/results.json` |

**Hybridization rules** (details in `docs/formulation.md`, §4.1):

1. **Hard rules in solver and validator; soft objectives in metaheuristic.** Never relax capacity, overlap, or accessibility to gain an objective.
2. **Feasible seed before MOEA.** CP-SAT → LNS → NSGA-III/SMS-EMOA → `validate() == 0`. The MOEA does not learn to satisfy rules: it is born and stays inside $\mathcal{F}$.
3. **ML only provides parameters.** It outputs $\hat n_g$; if MAE does not beat the baseline on the temporal split by at least 2%, `uses_model=False` and the baseline is used. It never decides $(d,b,r)$ or modifies rules.

---

## 5. Why separate hard rules and objectives

This is a **correctness** decision, not style:

- **They cannot be traded off.** A schedule with two simultaneous classes for the same student is not acceptable because it has fewer gaps. If H01–H30 were penalty terms in a weighted function, the optimizer could “buy” a cheap violation. With CP-SAT + `validate()`, `total_violations == 0` is a binary, auditable condition end to end.
- **Some rules are legal or safety commitments.** H05 (capacity, civil protection), H16 (accessibility), H14 (student overlaps), and H26 (lunch/cleaning block) do not admit trade-offs with teaching preferences.
- **CP-SAT provides guarantees a metaheuristic does not.** If no feasible schedule exists, the solver can return `None`; an evolutionary algorithm alone would only return “the least bad”, which is not publishable.
- **Objectives do compete and need exploration.** O5 (efficiency) vs. O6 (fragility), or O1 (gaps) vs. O2 (preferences), have no single winner: separating them enables a Pareto front and lets academic coordination choose with explicit weights.
- **The separation makes results auditable.** `ValidationReport` reports `counts` and `violations` by code; `Schedule.meta` stores `objective_vector`, `raw_objectives`, `weighted_score`, `strategy`, and `evaluations`. Any decision can be reconstructed from `results.json`.

---

## 6. Extension points for real data import

The system can replace the synthetic instance without touching `domain.py`, `validator.py`, or `optimizer.py`. Recommended flow:

1. **Anonymize before touching code.** Replace personal names with opaque IDs (`P001`, `A0001`), keep only required attributes (shift, `needs_accessible`, availability, capacities). **Do not version personal data in the repository.**
2. **Build a `SchoolInstance` with the `domain.py` contract.** Required fields are `rooms`, `professors`, `courses`, `groups`, `students`, `events`, and optionally `historical` and `baseline`; or load a JSON with the same schema:

   ```python
   from noclash import io
   from noclash.validator import validate
   from noclash.optimizer import optimize
   from noclash.demand_ml import train_demand_model

   instance = io.load_instance("path/anonymized.json")
   demand = train_demand_model(instance)   # temporal split + fallback
   result = optimize(instance, forecast=demand.forecast, seed=42, time_limit=25.0)
   report = validate(instance, result.front[0], forecast=demand.forecast)
   assert report.valid and report.hard_checked == 30
   io.save_schedule(result.front[0], "path/validated_schedule.json")
   rows = io.schedule_to_rows(instance, result.front[0])  # CSV/tabular export
   ```

   Note: `io.save_schedule` expects a `Schedule` object with `instance_id` and `meetings`; if working from `data/results.json`, the entry point is `contingency.schedule_from_resultados()` (Level 2).
3. **Adjust demand policy to the real context.** If there are fewer than 2 periods or fewer than 8 records, `demand_ml` uses declared enrollment directly (`uses_model=False`). With sufficient history, it requires at least 2% improvement over “last known value” on the last period before activating the model; otherwise it reports the negative result.
4. **Audit before publishing.** Require `validate(...).valid == True` with the same `forecast` used in optimization; review `counts` and `violations` with academic authority; compare the six objectives against the current schedule before replacing it.
5. **Extend without breaking contracts.** Level 2 modules rely on the same contract: `contingency.py` modifies a `SchoolInstance` copy with `dataclasses.replace` and revalidates; `explainer.py` only narrates figures present in `results.json` (`valida_grounding`); `scale_benchmark.py` replicates instances with `P1-`, `P2-`, … prefixes without cross-campus coupling.
6. **Regenerate presentation artifacts.** `python3 -m noclash.pipeline` updates `data/results.json`; `python3 -m noclash.build_site` regenerates `site/data.js` (and adds optional contingency, explanation, and scale_benchmark keys if those JSON files exist).

**Clear scalability limit:** the campus benchmark measures CP-SAT and hybrid model growth over disjoint campuses, **not** a single giant school or cross-campus interaction. See [`docs/scalability.md`](scalability.md) and [`docs/decisions.md`](decisions.md) (ADR-7).
