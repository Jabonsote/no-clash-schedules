# Problem Definition: Two-Shift High School Scheduling

> **Standalone case study.** This document can be read without opening the code:
> it explains context, decision makers, decisions, scope, model, what "solving" means, and what happens when no solution exists.
> Mathematical notation is translated into plain language below each formula.
>
> **Data notice:** the instance executed in this repository is **100% synthetic and reproducible** (`seed=42`). Cited figures come from `data/results.json`;
> they do not represent any real school. Documented pain points in Mexican institutions are in [`docs/real-cases.md`](real-cases.md).

---

## 1. Context

Building a two-shift high school timetable is not "filling a table". It means assigning each class to a day, time, and room while satisfying dozens of non-negotiable rules (no two classes in the same room, no teacher in two rooms at once, enough seats, correct lab equipment, accessibility for those who need it, one spare room for contingencies), while balancing competing preferences (fewer student gaps, fewer walks, better teacher preferences, efficient room use, and margin for changes).

In practice, timetables are built by hand or in spreadsheets, published, and then patched with last-minute changes. When a group changes teacher or room, someone must manually check for overlaps, capacity, or a student now having two subjects at the same time. Problems appear during enrollment, in shared labs, and at shift transitions.

This project proposes an **auditable process**: first guarantee that the schedule satisfies all hard rules, then offer a **front of valid alternatives** so academic coordination can choose based on priorities instead of receiving a single imposed answer.

### Concrete instance used in the base run

Data in `data/results.json` (`data_summary`, seed 42) describes a fictitious high school with:

| Entity | Count |
|---|---:|
| Groups | 26 |
| Class sessions (`SessionSpec`) | 61 |
| Students | 220 |
| Teachers | 14 |
| Rooms (including labs) | 11 |
| Catalog courses | 15 |
| Institutional events | 5 |
| Historical enrollment records | 140 |
| Hard rules checked | 30 |

The week has **5 days** (Monday to Friday) and **9 time blocks** of 50 minutes. Morning shift uses blocks 0–3 (07:00–10:50); block 4 (11:00–11:50) is lunch/cleaning, with no classes; afternoon shift uses blocks 5–8 (13:00–16:50).

---

## 2. Actors and decisions

| Actor | Needs | Role in this system |
|---|---|---|
| **Students** | No overlaps, limited gaps, guaranteed capacity and accessibility | Provide group enrollment (`student_ids`) and accessibility needs; do not interact directly with the optimizer |
| **Teachers** | Reasonable load, respected availability, few building changes, preferred slots when possible | Declare `unavailable`, `preferred`, `avoided`, block limits, and seniority |
| **Academic coordination / registrar services** | A publishable schedule with no violations and explainable alternatives | Define group/room/event/rule catalog; choose a front point and approve publication |
| **Administration / civil protection** | Respected capacity, backup rooms, evacuation and accessibility | Set capacities, buildings, accessible rooms, and minimum free-room buffer |
| **System (No-Clash Schedules)** | Produce and audit solutions | Forecasts enrollment, builds feasible schedules, explores trade-offs, and delivers evidence |

**Decision:** for each of the 61 class sessions, choose **one day, one start block, and one room**. This triplet is the only model decision; everything else (teacher, group, duration, required equipment, enrolled students) is fixed input from the instance catalog.

---

## 3. Scope

### Included

- Weekly scheduling of 1- or 2-block contiguous sessions in two shifts.
- Verification of 30 hard rules `H01`–`H30` on any schedule, with rule, message, involved sessions, and evidence.
- Expected enrollment forecast per group from history, with explicit comparison against a baseline and fallback if not better.
- Construction of a first feasible schedule and exploration of a non-dominated front on 6 objectives.
- Export of auditable results (`data/results.json`) for the interactive demo and static page.
- Level 2 extensions: contingency repair, verified explanation, and scale_benchmark measurement across independent campuses.

### Excluded

- **Real data about students, teachers, or institutions**: no real names or IDs in the repository; documented inspiration is in [`docs/real-cases.md`](real-cases.md).
- **Automatic student-to-group assignment or curriculum design**: groups, students, and prerequisites are inputs.
- **Annual calendar, exams, payments, transport, or payroll**: only institutional events that block slots are modeled (`SchoolEvent`).
- **Optimization of one giant campus or cross-site coupling**: scale is measured by replicating disjoint campuses (see `docs/decisions.md`, ADR-7).
- **Decisions made by a language model**: an LLM, if used, only narrates already-validated figures; it never assigns classes or certifies feasibility.

---

## 4. Model: sets, parameters, and variables

Notation follows [`docs/formulation.md`](formulation.md), which contains full equations. This section gives the readable version.

### 4.1 Sets

| Notation | Plain meaning |
|---|---|
| $D=\{0,1,2,3,4\}$ | The 5 weekdays (Monday to Friday). |
| $B=\{0,\dots,8\}$ | The 9 daily time blocks; block 4 is lunch/cleaning. |
| $T_M=\{0,1,2,3\}$, $T_V=\{5,6,7,8\}$ | Allowed blocks for morning and afternoon shifts. |
| $S$ | The 61 sessions to schedule, index $s$. |
| $G$ | The 26 groups (course + shift + teacher), index $g$. |
| $P$ | The 14 teachers, index $p$. |
| $R$ | The 11 rooms, index $r$; $R^{\mathrm{lab}}\subset R$ are labs. |
| $A$ | The 220 students, index $a$; $A_g$ are students in group $g$. |
| $E$ | The 5 institutional events, index $e$. |

Each session $s$ belongs to a group $g(s)$, lasts $\delta_s\in\{1,2\}$ contiguous blocks, and may require a lab ($\ell_s=1$).

*In words:* a "session" is a class unit to place; a "group" is a course with its student list and teacher; an "event" is a reserved slot (for example faculty council or exams).

### 4.2 Main parameters

| Notation | Plain meaning |
|---|---|
| $\hat n_g$ | **Expected** enrollment for group $g$: comes from the demand model or baseline; replaces declared enrollment for capacity checks |
| $c_r$, $\beta_r$, $\mathcal{E}_r$, $\alpha_r$, $\theta_r$ | Capacity, building, equipment, accessibility, and enabled shifts for room $r$ |
| $U_p$ | Slots where teacher $p$ is unavailable |
| $P_p^{+}$, $P_p^{-}$ | Slots teacher $p$ prefers and avoids |
| $\bar b_p^{d}$, $\bar b_p^{w}$ | Max blocks per day and per week for teacher $p$ |
| $\omega_a$ | 1 if student $a$ requires an accessible room |
| $T^e$, $\mathcal{G}_e$ | Day/block and groups affected by event $e$ |

*In words:* parameters are fixed problem data: expected students, room features, teacher availability, and event-blocked slots. $\hat n_g$ is clamped to integers between group minimum and the capacity of some room; so the forecast can never invent a group that fits no room.

### 4.3 Decision variable

$$
x_{s,d,b,r}\in\{0,1\},
\qquad
x_{s,d,b,r}=1 \iff \text{session } s \text{ starts on day } d,\ \text{block } b,\ \text{in room } r.
$$

*In words:* $x_{s,d,b,r}$ is a yes/no answer: "Do I place class $s$ on day $d$, starting at block $b$, in room $r$?" It must be 1 exactly once per session. A start is allowed only if all session blocks fall within the group shift:

$$
\mathcal{T}_s=\Big\{(d,b):\ d\in D,\ \{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}}\Big\}.
$$

*In words:* a 2-block class cannot start at morning block 3 (it would cross lunch) or at afternoon block 8 (it would run past the day). From $x$ we derive three auxiliary occupancies: $y_{d,b,r}$ (is room $r$ occupied?), $q_{p,d,b}$ (is teacher $p$ teaching?), and $z_{a,d,b}$ (does student $a$ have class?). All count sessions covering that block, including those that started one block earlier.

---

## 5. The 30 hard rules, by family

A **hard rule** is a condition that cannot be broken or compensated: a schedule with one violation is invalid, even if objective values look good. `validator.HARD_RULES` is the exact normative list and `validate()` returns `hard_checked=30` plus per-rule `counts` and evidence for each violation (`rule`, `message`, `session_ids`, `evidence`).

| Family | Codes | What it protects in plain language |
|---|---|---|
| **A. Catalog integrity** | H01, H19, H20, H21, H22 | No class is missing or duplicated; courses, prerequisites, shifts, and minimum enrollments are coherent; no unknown teachers |
| **B. No overlaps** | H02, H03, H04, H14 | No room, teacher, group, or student has two classes at the same time |
| **C. Room, capacity, and equipment** | H05, H06, H07, H16, H23, H27, H30 | Room has proper seats, equipment, shift, and accessibility; labs are not overloaded or used for theory |
| **D. Time and workload** | H11, H15, H18, H24, H25, H26, H28 | Each group stays in its shift, lunch stays free, 2-block sessions are not split, and no one accumulates excessive workloads |
| **E. Teachers** | H08, H09, H13, H22 | Availability and load limits are respected, and a teacher does not cross buildings between consecutive classes or more than once per day |
| **F. Calendar, transition, and buffer** | H10, H12, H17, H29 | Institutional events clear slots, cleaning time exists between shifts, one free room remains per building/block, and first-semester students do not run between buildings |

### Full H01–H30 catalog in plain language

| Code | Rule (readable summary, aligned with `validator.HARD_RULES`) |
|---|---|
| **H01** | Each catalog session is assigned exactly once, with valid day, block, duration, group, teacher, and instance. |
| **H02** | No room has two simultaneous sessions, including 2-block sessions. |
| **H03** | No teacher teaches two simultaneous sessions. |
| **H04** | No group receives two simultaneous sessions. |
| **H05** | Room capacity is ≥ expected group enrollment (`forecast` or declared enrollment). |
| **H06** | Required academic equipment exists in the assigned room. |
| **H07** | A lab-required session uses a lab room with required equipment and 2 contiguous blocks; a non-lab session does not use a lab. |
| **H08** | No teacher session falls in `unavailable` blocks. |
| **H09** | Teacher load does not exceed `max_blocks_day` or `max_blocks_week`. |
| **H10** | No session is scheduled during an applicable `SchoolEvent` (all, shift, or listed groups). |
| **H11** | Each session uses only blocks from `TURNS[group.turno]` and never block 4. |
| **H12** | A room does not chain a morning session ending at block 3 with an afternoon session starting at block 5 on the same day. |
| **H13** | A teacher does not change buildings between sessions in consecutive blocks on the same day. |
| **H14** | No student appears in two simultaneous sessions derived from `group.student_ids`. |
| **H15** | No student exceeds 6 teaching blocks on the same day. |
| **H16** | If a student requires an accessible room, all sessions of their group occur in accessible rooms. |
| **H17** | At least 1 free room remains per building and shift-compatible teaching block. |
| **H18** | A 2-block session does not cross block 4 and does not change shift. |
| **H19** | Every group in semester > 1 has its track courses declared in `Course.prerequisites`. |
| **H20** | No group is taught in a shift different from its students' shift. |
| **H21** | Expected enrollment reaches `min_enrollment` to keep the group open. |
| **H22** | The teacher exists in the catalog and does not accumulate 2 or more building changes in a day. |
| **H23** | Room shift is compatible with group shift. |
| **H24** | No group has more than 3 sessions on the same day. |
| **H25** | 3rd-semester groups have at least one day with no class. |
| **H26** | Block 4 (lunch and cleaning) remains class-free. |
| **H27** | No room exceeds 6 occupied teaching blocks in the same day. |
| **H28** | Every teacher has at least one day with no class in the week. |
| **H29** | 1st-semester students do not change buildings in consecutive blocks on the same day. |
| **H30** | No lab room teaches more than 2 lab sessions on the same day. |

The feasible set $\mathcal{F}$ is the set of all schedules that satisfy H01–H30. *In words:* $\mathcal{F}$ is the set of "publishable" schedules; any other is discarded and documented with its concrete violation.

---

## 6. The 6 objectives and why they conflict

All objectives are **minimized**. `objectives.evaluate()` returns raw values and `objectives.normalize()` maps them to a vector $v(x)\in[0,1]^6$ with fixed instance bounds, so they can be compared without depending on a run.

| # | Code name | What it measures, in words | Direction |
|---|---|---|---|
| O1 | `huecos_alumno` | Average empty blocks between each student's first and last class per day | Minimize |
| O2 | `preferencias_docente` | Penalty for avoided blocks, missed preferred blocks, and extreme blocks for senior teachers | Minimize |
| O3 | `traslados` | Building changes for teachers and students, and group room changes between consecutive classes | Minimize |
| O4 | `equidad_carga` | Load inequality across days and teachers | Minimize |
| O5 | `eficiencia_salas` | Capacity waste (room too large for group) and idle labs | Minimize |
| O6 | `fragilidad` | Lack of free backup rooms and teachers if enrollment changes or something fails | Minimize |

### Conflict and Pareto front

There is no optimal schedule across all six at once. Some tension pairs:

- **O1 ↔ O2:** compacting student days forces contiguous blocks that may be exactly the ones a teacher avoids.
- **O3 ↔ O5:** keeping everyone in one building avoids walks, but leaves the other building idle and forces less-fitted room capacity.
- **O5 ↔ O6 (strongest conflict):** always assigning the tightest room maximizes efficiency but removes capacity margin if enrollment rises or a class must be relocated.

Therefore the search targets a **Pareto front**: the set of feasible schedules $\mathcal{P}$ such that no other schedule is better or equal in all six objectives and strictly better in at least one.

$$
\mathcal{P}=\Bigl\{x\in\mathcal{F}:\ \nexists\,x'\in\mathcal{F}\ :\
v_i(x')\le v_i(x)\ \forall i,\ \exists j:\ v_j(x')<v_j(x)\Bigr\}.
$$

*In words:* a schedule is on the front if improving any objective requires worsening at least one other. There is no single winner; coordination chooses the preferred front point (with weights or direct selection in the demo). In the base run (seed 42) the front has **33 non-dominated solutions**.

---

## 7. What "solving" means and acceptance criteria

The system is considered to have **solved** an instance only when all three conditions below hold, in this order:

1. **Zero hard violations (`validate().valid == True`).** All 30 rules are checked with the same `forecast` used for optimization, over 61 sessions, and `ValidationReport.total_violations == 0`. No objective can compensate a broken rule. In the base run: **485 violations** in the manual baseline (greedy first-fit, no validation) → **0** in the best solution.
2. **Non-dominated front with quality evidence.** The optimizer returns a front of feasible solutions (`front_size ≥ 4`; exact size in `data/results.json`), all revalidated, with reported metrics: evaluations (121), feasibility rate (0.7438), normalized 2D hypervolume (0.5270 over `eficiencia_salas` and `fragilidad`), and spacing (0.005865).
3. **Auditable explanation.** Every number and claim must trace back to `data/results.json`: per-rule `counts`, `violations` with `session_ids` and `evidence`, `raw_objectives` and `objective_vector` for each front solution, `strategy`, `evaluations`, and ML/DL decisions (`uses_model`, `uses_dl`) with their MAE and temporal split. Validation is done by code; an LLM may only narrate those facts, never invent or certify them.

Additional clarity criterion: negative results are also reported. In the base run the DL surrogate was **discarded** because it did not beat LightGBM (see `docs/decisions.md`, ADR-3), and the baseline is published with its 485 violations without disguise.

---

## 8. Edge case: what if the instance is infeasible?

An instance is **infeasible** when no assignment $(d,b,r)$ satisfies H01–H30; for example, if there are not enough accessible rooms, if forecast enrollment exceeds all available capacities, or if events and teacher unavailability leave no space for a required session.

System behavior is explicit and does not invent solutions:

1. `build_cpsat_feasible()` returns `None` when CP-SAT proves infeasibility (or exhausts its time budget without finding a seed, reported as `NONE`, not success).
2. `optimize()` sets `cpsat_status = "INFEASIBLE"` and makes one last repair attempt on the baseline (`BASELINE_REPAIR`). If no valid seed exists, it returns `front = []`, `validated = False`, and `metrics.reason = "sin_semilla_factible"`, with no solutions and no `violations_best`.
3. `run_pipeline()` raises `RuntimeError("The optimizer returned no solution in the Pareto front.")` (original message is in Spanish in code) and **does not write a `results.json` with fake data**. It also never silently relaxes hard rules to "get by".

**What to do then:** fix input data with academic coordination (add rooms/labs, review availability, adjust events or minimum enrollment), increase `time_limit` if the issue was time, or decompose the instance by shifts/buildings. Never lower the H01–H30 bar: that is exactly the guarantee that makes the schedule auditable.

---

## 9. Repository map for deeper reading

| Question | Document / code |
|---|---|
| Where do these pain points come from in Mexican institutions? | [`docs/real-cases.md`](real-cases.md) |
| What are the exact equations and conflict matrix? | [`docs/formulation.md`](formulation.md) |
| How are layers connected and where can real data be loaded? | [`docs/architecture.md`](architecture.md) |
| Why was each technique chosen and when would it be reverted? | [`docs/decisions.md`](decisions.md) |
| Executable source of rules and objectives | `noclash/validator.py`, `noclash/objectives.py` |
| Front construction | `noclash/optimizer.py` |
| Verifiable base-run results | `data/results.json` (seed 42) |
