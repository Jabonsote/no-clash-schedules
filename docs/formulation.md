# Mathematical Formulation and Hybrid Method

This document describes the scheduling problem for the synthetic high school in No-Clash Schedules, its 30 hard constraints, its six conflicting objectives, and the technique decision map. The executable source of truth is `HARD_RULES` and `validate()` in `noclash/validator.py`, and `OBJECTIVE_NAMES` and `evaluate()` in `noclash/objectives.py`; the notation below formalizes those rules so any schedule can be audited by hand and by code.

---

## 1. Formal problem definition

### 1.1 Sets

| Symbol | Set | Domain meaning |
|---|---|---|
| $D=\{0,1,2,3,4\}$ | days | Monday to Friday (`DAYS`), index $d$ |
| $B=\{0,\dots,8\}$ | teaching blocks | 9 time slots (`BLOCK_TIMES`), index $b$ |
| $B^{M}=\{0,1,2,3\}$ | morning shift | 07:00–10:50 |
| $B^{V}=\{5,6,7,8\}$ | afternoon shift | 13:00–16:50 |
| $\{4\}$ | lunch and cleaning | non-teaching slot separating shifts |
| $S$ | sessions | indivisible class units (`SessionSpec`), index $s$ |
| $G$ | groups | course-subject groups with shift and teacher (`Group`), index $g$ |
| $P$ | teachers | academic staff (`Professor`), index $p$ |
| $R$ | rooms | rooms and labs (`Room`), index $r$; $R^{\mathrm{lab}}\subset R$ |
| $E$ | events | faculty council, exams, tutoring (`SchoolEvent`), index $e$ |
| $A$ | students | enrolled students (`Student`), index $a$ |

Each session $s\in S$ belongs to a single group $g(s)\in G$ and has duration $\delta_s\in\{1,2\}$ contiguous blocks and an indicator $\ell_s\in\{0,1\}$ for lab requirement. Group $g$ has shift $\tau_g\in\{M,V\}$, teacher $p(g)\in P$, observed enrollment $n_g$, minimum enrollment $n_g^{\min}$, semester $\sigma_g$, and student set $A_g\subseteq A$. A meeting $m$ is a concrete assignment $(s,d,b,r)$ covering blocks $b,\dots,b+\delta_s-1$.

### 1.2 Parameters

| Parameter | Definition |
|---|---|
| $\hat n_g$ | **expected/forecast** enrollment for group $g$ (`demand_ml` output or baseline, clamped to $[n_g^{\min},\,\max_r c_r]$); replaces $n_g$ for capacity checks |
| $c_r$ | room capacity (`Room.capacity`) |
| $\beta_r$ | room building (`Room.building`) |
| $\mathcal{E}_r$ | equipment installed in room $r$ (`Room.equipment`) |
| $\alpha_r\in\{0,1\}$ | $1$ if room $r$ is accessible (`Room.accessible`) |
| $\theta_r\subseteq\{M,V\}$ | shifts enabled for room $r$ (`Room.turno`, `"MV"` = both) |
| $\mathcal{E}_c$ | equipment required by course $c$ (`Course.equipment`) |
| $\Pi_c$ | prerequisites of course $c$ (`Course.prerequisites`) |
| $U_p\subseteq D\times B$ | slots where teacher $p$ is unavailable |
| $P_p^{+}, P_p^{-}\subseteq D\times B$ | preferred and avoided slots for teacher $p$ |
| $\bar b_p^{d}, \bar b_p^{w}$ | max blocks per day and per week for teacher $p$ |
| $\omega_a\in\{0,1\}$ | $1$ if student $a$ requires an accessible room |
| $\tau_a$ | student shift (`Student.turno`) |
| $T^e\subseteq D\times B$, $\mathcal{G}_e\subseteq G$ | slot and affected groups for event $e$ (`SchoolEvent.scope`) |
| $b_{\text{cleaning}}=4$ | lunch/cleaning block between shifts |

### 1.3 Decision variables and $(d,b)$ domain

$$
x_{s,d,b,r}\in\{0,1\},
\qquad
x_{s,d,b,r}=1 \iff \text{session } s \text{ starts on day } d,\ \text{block } b,\ \text{in room } r.
$$

The **feasible start domain** for each session is constrained by shift and duration:

$$
\mathcal{T}_s=\Big\{(d,b): d\in D,\ \{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}}\Big\},
\qquad
T_M=\{0,1,2,3\},\quad T_V=\{5,6,7,8\}.
$$

This prevents, by construction, a session from crossing lunch/cleaning block 4 or entering the opposite shift. The full variable domain is

$$
\mathcal{X}=\Big\{(s,d,b,r): s\in S,\ (d,b)\in\mathcal{T}_s,\
\tau_{g(s)}\in\theta_r,\
\ell_s=1\Rightarrow r\in R^{\mathrm{lab}}\Big\}.
$$

From $x$ we define room **occupancy** in a block (summing sessions that cover it, whether they start there or earlier):

$$
y_{d,b,r}=\sum_{s\in S}\ \sum_{k=\max(0,\,b-\delta_s+1)}^{b} x_{s,d,k,r}\in\{0,1\},
$$

and aggregated occupancy for teachers, groups, and students:

$$
q_{p,d,b}=\sum_{s:\,p(g(s))=p}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r},
\qquad
z_{a,d,b}=\sum_{s:\,a\in A_{g(s)}}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r}.
$$

---

## 2. Hard constraints (H01–H30)

Every accepted solution must have **0 violations** in `validate()`. Any violation is reported with `rule`, `message`, `session_ids`, and `evidence`, and counted in `ValidationReport.counts`. The feasible set is $\mathcal{F}=\{x:\ \text{H01–H30}\}$; a violation is never compensated by a good objective value.

**H01 — Complete and valid sessions.** Every catalog session is scheduled exactly once, with dict key equal to `session_id`, valid duration, group, teacher, day, and blocks:

$$
\sum_{(d,b,r):\,(s,d,b,r)\in\mathcal{X}} x_{s,d,b,r}=1
\quad \forall s\in S,
\qquad
\delta_m=\delta_s,\ g(m)=g(s),\ p(m)=p(g(s)),\ \text{Schedule.instance\_id}=\text{instance.id}.
$$

*In words:* no class may be missing or duplicated, and each meeting must point to an existing session, group, teacher, and instance.

**H02 — No room overlap.** A room hosts at most one session per block:

$$
y_{d,b,r}\le 1 \quad \forall d\in D,\ b\in B,\ r\in R.
$$

*In words:* two classes never share the same room at the same time, including 2-block sessions.

**H03 — No teacher overlap.** A teacher teaches at most one session per block:

$$
q_{p,d,b}\le 1 \quad \forall p\in P,\ d\in D,\ b\in B.
$$

*In words:* no teacher can be in two rooms at the same time.

**H04 — No group overlap.** A group has at most one session per block:

$$
\sum_{s\in S_g}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r}\le 1
\quad \forall g\in G,\ d\in D,\ b\in B.
$$

*In words:* a group cannot receive two subjects at once.

**H05 — Sufficient capacity.** Expected enrollment does not exceed assigned room capacity:

$$
\hat n_{g(s)}\,x_{s,d,b,r}\le c_r
\quad \forall (s,d,b,r)\in\mathcal{X}.
$$

*In words:* the room must have seats for all expected students; forecast $\hat n_g$ is used when the pipeline activates it.

**H06 — Required academic equipment.** Non-lab equipment required by the course must exist in the room:

$$
\{e\in\mathcal{E}_{c(g(s))}:\ e\ \text{is not lab equipment}\}\subseteq\mathcal{E}_r
\quad \text{if } x_{s,d,b,r}=1.
$$

*In words:* projector, board, or special course equipment must actually exist in the assigned room.

**H07 — Lab in two contiguous blocks; no lab for theory.**

$$
\ell_s=1 \implies r\in R^{\mathrm{lab}},\ \delta_s=2,\ \text{contiguous blocks},\ 4\notin\{b,b+1\};
\qquad
\ell_s=0 \implies r\notin R^{\mathrm{lab}}.
$$

*In words:* practice goes to a lab and uses 2 consecutive blocks within the same shift; a theory session does not "steal" a lab.

**H08 — Teacher availability.** A teacher cannot be assigned in unavailable slots:

$$
x_{s,d,b,r}=0
\quad \text{if } (d,b+k)\in U_{p(g(s))}\ \text{for some } k\in\{0,\dots,\delta_s-1\}.
$$

*In words:* if the teacher reported `unavailable` (meeting, other campus, leave), no class is scheduled there.

**H09 — Maximum teacher load.** Assigned blocks per day and per week do not exceed contract limits:

$$
|\{b:\ q_{p,d,b}=1\}|\le \bar b_p^{d}\ \forall p,d,
\qquad
\sum_{d\in D}|\{b:\ q_{p,d,b}=1\}|\le \bar b_p^{w}\ \forall p.
$$

*In words:* no one gets infinite days or more weekly blocks than allowed.

**H10 — Institutional events.** No session for affected groups is scheduled in event slot $T^e$:

$$
x_{s,d,b,r}=0
\quad \forall e\in E,\ (d,b)\in T^e,\ s\in S_g,\ g\in\mathcal{G}_e,
$$

where $\mathcal{G}_e=G$ if `scope="all"`, groups in the shift if `scope` is a shift, and `event.group_ids` if event is group-scoped.

*In words:* faculty council, exams, and tutoring clear exactly the slots and groups they apply to.

**H11 — Correct shift.** All group sessions fall within $T_{\tau_g}$ and never in block 4:

$$
\{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}},\qquad 4\notin\{b,\dots,b+\delta_s-1\}
\quad \text{if } x_{s,d,b,r}=1.
$$

*In words:* a morning group does not get afternoon classes and vice versa; there is no class at 11:00.

**H12 — Buffer between shifts in the same room.** A room that ends a morning session at block 3 cannot start an afternoon session at block 5 on the same day:

$$
\neg\Big(\exists m_M:\ \tau_{g(m_M)}=M,\ m_M.\text{end\_block}=3
\ \land\ \exists m_V:\ \tau_{g(m_V)}=V,\ m_V.\text{block}=5\Big)
\quad \text{in the same }(d,r).
$$

*In words:* block 4 (lunch/cleaning) is reserved to clear and clean the room before the other shift enters.

**H13 — No teacher building jump in consecutive blocks.** If a teacher teaches in blocks $b$ and $b+1$ on the same day, both are in the same building:

$$
\beta_{r(p,d,b)}=\beta_{r(p,d,b+1)}
\quad \text{if } q_{p,d,b}=q_{p,d,b+1}=1 .
$$

*In words:* a teacher does not cross buildings between two consecutive classes because there would be no time.

**H14 — No student overlap.** A student does not appear in two simultaneous sessions, even across different groups:

$$
z_{a,d,b}\le 1 \quad \forall a\in A,\ d\in D,\ b\in B.
$$

*In words:* if a student is enrolled in two groups (elective and workshop), their schedules do not collide.

**H15 — Daily block cap per student.** A student's teaching day does not exceed 6 blocks:

$$
\sum_{b\in B\setminus\{4\}} z_{a,d,b}\le 6 \quad \forall a\in A,\ d\in D.
$$

*In words:* excessive student workloads are avoided.

**H16 — Accessibility.** If a student in the group requires an accessible room, all sessions of that group are taught in accessible rooms:

$$
\omega_a=1,\ a\in A_{g(s)},\ x_{s,d,b,r}=1 \implies \alpha_r=1 .
$$

*In words:* a student who needs ramp or elevator access is never sent to an inaccessible room.

**H17 — Free-room buffer.** In each building and each shift-compatible teaching block, at least one room remains free:

$$
\sum_{r\in\mathcal{R}_{\beta,\tau}}\bigl(1-y_{d,b,r}\bigr)\ge 1
\quad \forall d\in D,\ b\in B\setminus\{4\},\ \beta,\ \tau=\text{shift}(b),
$$

where $\mathcal{R}_{\beta,\tau}=\{r\in R:\ \beta_r=\beta,\ \tau\in\theta_r\}$.

*In words:* not all rooms in a building are filled at once; one is always free for replacement or emergency.

**H18 — 2-block sessions do not cross lunch or shift.** For $\delta_s=2$:

$$
\{b,b+1\}\cap\{4\}=\varnothing,\qquad
\{b,b+1\}\subseteq B^M\ \text{or}\ \{b,b+1\}\subseteq B^V.
$$

*In words:* a 2-block class is a contiguous block inside one shift only; it is never split by lunch.

**H19 — Prerequisites in catalog.** Every course in semester $>1$ has its prerequisites declared in the course catalog:

$$
\sigma_{c(g)}>1 \implies \Pi_{c(g)}\subseteq C .
$$

*In words:* the curriculum for advanced-semester groups is complete and references existing courses.

**H20 — Shift consistent with students.** All students in a group belong to the group shift:

$$
a\in A_g \implies \tau_a=\tau_g .
$$

*In words:* morning-shift students are not mixed into an afternoon group, or vice versa.

**H21 — Minimum enrollment to open group.** Expected enrollment reaches the institutional minimum:

$$
\hat n_g \ge n_g^{\min}\quad \forall g\in G.
$$

*In words:* if demand forecast leaves a group below minimum, the instance is reported as unviable to open it; forecast is clamped to this lower bound when exported.

**H22 — Catalog teacher and building-change cap.** Every assigned teacher exists and accumulates at most 1 building change per day:

$$
p(m)\in P,\qquad
\Big|\big\{i:\ \beta_{r_i}\ne\beta_{r_{i+1}}\big\}\Big|\le 1
\quad \text{in the ordered meeting sequence of }(p,d).
$$

*In words:* there are no phantom teachers and no teacher "bounces between buildings" more than once per day.

**H23 — Room shift compatibility.** The room enables the group shift:

$$
x_{s,d,b,r}=0 \quad \text{if } \theta_r\ne\text{"MV"}\ \text{and}\ \tau_{g(s)}\notin\theta_r .
$$

*In words:* a morning-only room is not used in the afternoon, and vice versa.

**H24 — Daily session cap per group.** A group teaches at most 3 sessions on the same day:

$$
\sum_{s\in S_g}\sum_{b\in B}\sum_r x_{s,d,b,r}\le 3 \quad \forall g\in G,\ d\in D.
$$

*In words:* subjects are spread across the week, not piled into Monday.

**H25 — Free day for third-semester groups.** A 3rd-semester group does not have classes on all 5 days:

$$
\sigma_{c(g)}=3 \implies \big|\{d:\ \exists s\in S_g,\ x_{s,d,\cdot,\cdot}=1\}\big|\le |D|-1 .
$$

*In words:* third-semester groups keep at least one free day for study and tutoring.

**H26 — Block 4 free of classes.** The lunch/cleaning slot stays empty:

$$
y_{d,4,r}=0 \quad \forall d\in D,\ r\in R.
$$

*In words:* there are no classes at 11:00; rooms are used for lunch and cleaning.

**H27 — Daily room block cap.** No room exceeds 6 occupied teaching blocks in a day:

$$
\big|\{b:\ y_{d,b,r}=1\}\big|\le 6 \quad \forall d\in D,\ r\in R.
$$

*In words:* daily margin is reserved in each room for maintenance and unexpected events.

**H28 — At least one class-free day per teacher.** No teacher teaches on all 5 weekdays:

$$
\big|\{d:\ \exists b,r:\ q_{p,d,b}=1\}\big|\le |D|-1 \quad \forall p\in P.
$$

*In words:* every teacher has at least one free day per week.

**H29 — Building coherence for first-semester students.** If a 1st-semester student has classes in consecutive blocks on the same day, both are in the same building:

$$
\omega^{(1)}_a=1,\ b_2=b_1+1 \implies \beta_{r(a,d,b_1)}=\beta_{r(a,d,b_2)} .
$$

*In words:* first-year students are not forced to run between buildings between two consecutive classes.

**H30 — Daily lab-session cap.** A lab room teaches at most 2 lab sessions on the same day:

$$
\sum_{s:\,\ell_s=1}\sum_{b} x_{s,d,b,r}\le 2 \quad \forall d\in D,\ r\in R^{\mathrm{lab}}.
$$

*In words:* lab overload during the full day is avoided.

> Audit note: the exact normative list (code → description) is in `validator.HARD_RULES`; `validate()` executes it and returns `hard_checked=30`.

---

## 3. Objectives (all **minimized**)

`objectives.OBJECTIVE_NAMES` fixes the order of the normalized vector $v(x)=(v_1,\dots,v_6)\in[0,1]^6$ used by the MOEA. `evaluate()` returns raw values $f_1,\dots,f_6$ and `normalize()` maps them to $[0,1]$ with fixed deterministic instance bounds (independent of the run).

### O1 · `huecos_alumno` — gaps in student day

For each student $a$ (or group if no students) and day $d$, with $B_{a,d}=\{b\in B\setminus\{4\}: z_{a,d,b}=1\}$, if $|B_{a,d}|\ge 2$ measure the number of empty teaching blocks between first and last class:

$$
f_1=\underset{a,d:\,|B_{a,d}|\ge 2}{\operatorname{mean}}
\Bigl|\bigl[\min B_{a,d},\,\max B_{a,d}\bigr]\setminus B_{a,d}\Bigr|.
$$

*Direction:* **minimize**. Fewer gaps = more compact student days.

### O2 · `preferencias_docente` — preference penalty

Sum over all occupied blocks of each meeting $m$, with teacher $p$:

$$
f_2=\sum_{m}\sum_{b\in \text{blocks}(m)}
\Bigl[
2\,\mathbb{1}[(m.d,b)\in P_p^{-}]
-\mathbb{1}[(m.d,b)\in P_p^{+}]
+1.5\,\mathbb{1}[\text{seniority}_p\ge 3\ \land\ b\in\{0,8\}]
\Bigr].
$$

*Direction:* **minimize** (a preferred block contributes $-1$, an avoided one $+2$, and senior teachers are penalized in first/last block).

### O3 · `traslados` — building and room changes

Counts building changes between consecutive meetings of the same teacher and same student on a day, plus room changes between consecutive sessions of the same group:

$$
f_3=\sum_{(p,d)}\sum_{i}\mathbb{1}[\beta_{r_i}\ne\beta_{r_{i+1}}]
+\sum_{(a,d)}\sum_{i}\mathbb{1}[\beta_{r_i}\ne\beta_{r_{i+1}}]
+\sum_{(g,d)}\sum_{i}\mathbb{1}[r_i\ne r_{i+1}] .
$$

*Direction:* **minimize**. Fewer walks, less time lost between classes.

### O4 · `equidad_carga` — load inequality

Standard deviation of occupied teaching blocks per day plus standard deviation of blocks assigned per teacher:

$$
f_4=\sigma\Bigl(\big\{\,|\{b:\ \exists r:\ y_{d,b,r}=1\}| : d\in D\,\bigr\}\Bigr)
+\sigma\Bigl(\big\{\,\sum_{m:\,p(m)=p}\delta_{s(m)} : p\in P\,\bigr\}\Bigr).
$$

*Direction:* **minimize**. Distributes load more evenly across days and teachers.

### O5 · `eficiencia_salas` — capacity waste and idle labs

$$
f_5=\underset{m}{\operatorname{mean}}
\Bigl[w_{r(m)}\max\Bigl(0,\frac{c_{r(m)}-\hat n_{g(m)}}{c_{r(m)}}\Bigr)\Bigr]
+\sum_{r\in R^{\mathrm{lab}}}\left(1-\frac{|\{b:\ \exists d,\ y_{d,b,r}=1\}|}{8\,|D|}\right),
\qquad
w_r=\begin{cases}2 & r\in R^{\mathrm{lab}}\\ 1 & \text{otherwise}\end{cases}.
$$

*Direction:* **minimize**. Assigning each group to the tightest-fitting room and using labs frees capacity for others.

### O6 · `fragilidad` — lack of contingency buffer

Penalizes scarcity of free rooms per building/block and free teachers per block (capacity to substitute or relocate a class if something fails):

$$
f_6=0.6\,\underset{\beta,\tau,b}{\operatorname{mean}}\frac{1}{1+\text{free}_{\beta,\tau,b}}
\;+\;0.4\,\underset{b}{\operatorname{mean}}\frac{1}{1+\text{free teachers}_b}.
$$

*Direction:* **minimize**. More backup rooms and teachers = more resilient schedule against enrollment changes, absences, or equipment failures.

### 3.1 Explicit conflict matrix

`✓` means the two objectives **conflict**: improving one tends to worsen the other. `—` means weak or compatible relation.

| | O1 gaps | O2 teacher pref. | O3 moves | O4 equity | O5 efficiency | O6 fragility |
|---|---|---|---|---|---|---|
| **O1 gaps** | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| **O2 teacher pref.** | ✓ | — | ✓ | ✓ | ✓ | — |
| **O3 moves** | ✓ | ✓ | — | ✓ | ✓ | ✓ |
| **O4 equity** | ✓ | ✓ | ✓ | — | ✓ | ✓ |
| **O5 efficiency** | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| **O6 fragility** | ✓ | — | ✓ | ✓ | ✓ | — |

Why they conflict, pair by pair:

| Pair | Conflict mechanism |
|---|---|
| O1 ↔ O2 | Compacting student day forces contiguous blocks that may match avoided or extreme slots for the teacher. |
| O1 ↔ O3 | Closing gaps without room/teacher overlap may require moving a session to another building, increasing building changes. |
| O1 ↔ O4 | Concentrating blocks on "comfortable" days for students unbalances daily load across teachers and days. |
| O1 ↔ O5 | Packing many classes into few blocks needs more rooms at once and forces less-fitted group-room matches; spreading reduces gaps but consumes more rooms. |
| O1 ↔ O6 | Compressing days uses free rooms in that block, draining buffer (H17) and increasing fragility. |
| O2 ↔ O3 | A teacher's preferred blocks may be in a different building from their previous or next class. |
| O2 ↔ O4 | Serving preferences of senior teachers concentrates load in their favorite slots and leaves more blocks to others. |
| O2 ↔ O5 | The preferred or more comfortable room does not always match group capacity, wasting capacity. |
| O3 ↔ O4 | Minimizing moves pins a teacher to one building; balancing load requires spreading sessions across teachers in other buildings. |
| O3 ↔ O5 | Keeping everyone in the same building avoids walks but saturates that building and leaves the other idle; using the best-fitted room in the opposite building increases moves. |
| O3 ↔ O6 | Reserving rooms with capacity slack may force building changes; staying in base building reduces slack. |
| O4 ↔ O5 | Balancing across teachers and days may force using large rooms for small groups, lowering efficiency. |
| O4 ↔ O6 | Spreading load evenly may fill more blocks and reduce the number of free rooms and teachers. |
| O5 ↔ O6 | **Strongest conflict:** always assigning the tightest possible room maximizes efficiency but removes margin against $\hat n_g$ forecast error, driving fragility up. |

Since all six objectives are minimized and there are direct tension pairs (especially O5 ↔ O6 and O3 ↔ O5), **there is no single optimum**: no schedule is simultaneously best in all. What exists is a **Pareto front**: feasible solutions such that no other is better or equal in all six objectives and strictly better in at least one:

$$
\mathcal{P}=\Bigl\{x\in\mathcal{F}:\ \nexists\,x'\in\mathcal{F}\ :\
v_i(x')\le v_i(x)\ \forall i,\ \exists j:\ v_j(x')<v_j(x)\Bigr\}.
$$

The front lets academic coordination choose a point by priorities (via `weights` in `weighted_score` or by selecting a solution in the demo), instead of imposing an arbitrary weighting disguised as "the optimal solution".

---

## 4. Technique decision map

The architecture does not use "one AI for everything": each technique is applied to the subproblem where it is competent and explicitly discarded where it is not.

| Subproblem | Technique used | What it provides | **When NOT to use it** |
|---|---|---|---|
| Auditing any schedule | **Deterministic validation** (`validator.validate`) | Verifies H01–H30 and produces per-rule `counts`; entry and exit gate of the whole pipeline | Never skipped; not replaced by a model that "looks valid" or by LLM judgment |
| Enrollment forecast $\hat n_g$ | **Tabular ML** (LightGBM; fallback `HistGradientBoostingRegressor`) on `HistoricalRecord` with temporal split | Adjusts capacity parameter for electives; accepted only if it lowers MAE vs baseline on temporal split | With little history (<2–3 periods), if it does not beat baseline (`uses_model=False`, baseline used), or if data has no demand signal |
| Hard-constraint feasibility | **CP-SAT** (`ortools.sat.python.cp_model`) with $x_{s,d,b,r}$ | Finds a guaranteed feasible seed (or returns `None` if none exists) | With massive soft preferences or hard-to-linearize nonlinear objectives; also not for enumerating the full Pareto front |
| Repair and local improvement | **LNS** (Large Neighborhood Search / neighborhoods over feasible schedules) | Destroys and rebuilds neighborhoods to improve objectives without breaking what was already valid | For proving **global infeasibility**: LNS is heuristic and incomplete, it only explores from a feasible seed |
| Multi-objective Pareto front | **MOEA / NSGA-III/SMS-EMOA** (`pymoo`) over **already-feasible** individuals, with repair and revalidation | Generates ≥ 4 non-dominated solutions and explores the front in 6 dimensions | **Never start from scratch** with hard constraints: a random initial population violates H01–H30 and crossover/mutation operators do not preserve feasibility |
| Multi-objective evaluation surrogate | **DL: 2-layer MLP with backpropagation and Adam** (`dl_surrogate.py`, NumPy) | Trains on synthetic candidate schedules from the optimizer to estimate 6 normalized objectives and competes against LightGBM and mean on the same validation split; adopted only if it wins by ≥ 2% margin | Discarded if it does not beat LightGBM on validation (real MAE in `data/results.json`, `uses_dl`); **never** for hard-rule prediction or assignment decisions: deterministic validator is the only source of truth |
| Interactive loop tuning | **RL** | Only with a faithful campus simulator, verified rewards, and a continuous real-execution loop | **Not applicable today**: no calibrated simulator and no online environment; hard rules are better solved with CP-SAT |
| Narration, explanation, and UI help | **LLM** | Explain an already-validated `results.json` in plain language, draft text, and answer method questions | **NEVER compute schedules, decide assignments, or "invent" violations**: only narrates data validated by code ("code computes, LLM only narrates") |

### 4.1 Three hybridization rules

1. **Hard to solver, soft to metaheuristic.** H01–H30 are modeled as hard constraints in CP-SAT and verified with `validate()`; teacher preferences, gaps, moves, equity, efficiency, and fragility enter as Pareto-front objectives. Capacity or overlap is never "relaxed" to gain an objective point.
2. **Feasible seed before MOEA.** Flow is `CP-SAT → LNS → NSGA-III/SMS-EMOA (with repair) → validate() == 0`. Every individual entering or leaving the MOEA passes validation; if a mutation breaks a hard rule, it is repaired or discarded. The MOEA never has to learn to obey the law.
3. **ML only provides parameters.** `demand_ml` outputs $\hat n_g$ and, if it does not beat baseline, returns baseline. The model never decides $(d,b,r)$ and never modifies capacities, availability, or rules; the optimizer consumes $\hat n_g$ as data and the validator audits the result.

### 4.2 Local hardware viability (CPU, no GPU)

Per ADR-3 (`docs/decisions.md`) and `README.md`, the full pipeline runs on **local CPU, no GPU, no CUDA/PyTorch, and no external services**:

- **All computation is CPU.** CP-SAT (combinatorial search), LNS, NSGA-III/SMS-EMOA, `validate()`, LightGBM, and the DL experiment run on one or a few CPU threads; no stage uses GPU acceleration.
- **Tabular ML and measured DL on CPU:** with 140 synthetic history rows, LightGBM trains on CPU; the neural surrogate is implemented with NumPy (backprop + Adam) and trained on **synthetic candidate schedules generated** by the optimizer (320 samples). It was measured and **discarded** against LightGBM with real MAE from `data/results.json` (ADR-3). A **GNN in PyTorch is only a future hypothesis, not implemented**: it would require many more labeled instances and graph-structured features to justify adding PyTorch/CUDA.
- **Bounded time budgets:** `run_pipeline(seed=42, time_limit=25.0, dl_samples=320)`, `build_cpsat_feasible(instance, forecast=None, seed=42, time_limit=30.0)`, and `optimize(..., time_limit=25.0)` bound search; `seed=42` makes results reproducible on the same machine.
- **No network or heavy inference:** all `requirements.txt` libraries are local; the Streamlit demo and static page read `data/results.json`.

---

## 5. Evaluation metrics and baseline

### 5.1 What is measured

| Metric | Where reported | Interpretation |
|---|---|---|
| Per-rule violations (`counts`) and `valid` | `ValidationReport`, `data/results.json` | Hard audit: accepted solution must have **0** violations |
| Manual baseline vs best solution | `data/results.json` (baseline and best-solution sections) | Greedy first-fit schedule **without validation**, compared with best validated solution |
| Model MAE vs baseline MAE and `uses_model` | `DemandResult`, `data/results.json` | Forecast check: if model does not lower MAE on temporal split, it is not used |
| Mean, LightGBM, and MLP MAE, R², and `uses_dl` | `SurrogateResult`, `data/results.json` | DL check: adopted as surrogate only if it beats LightGBM on validation split; otherwise negative result is reported |
| Normalized 2D hypervolume and spacing | `OptimizationResult.metrics` | Pareto front coverage and distribution |
| Evaluations, feasibility rate, and time | `OptimizationResult.metrics`, `runtime_s` | Computational cost and hybrid stability |
| Six raw and normalized values per front solution | `Schedule.meta`, `data/results.json` | Enables solution comparison and weight selection |

### 5.2 Clear baseline and synthetic data

**This repository contains no real data from any school.** The instance is generated with `generate_instance(seed=42)`: names, enrollments, events, availability, and history are synthetic and reproducible. The "baseline" is a simulated manual schedule built with greedy first-fit **without validation**, explicitly labeled as such; its violations are real against H01–H30 and must not be presented as an achievement on real high-school data.

Therefore **no invented performance figures are reported** in this documentation: concrete figures (baseline violations by rule, ML MAE, hypervolume, front size, times) are read from `data/results.json` or from `python3 -m noclash.pipeline` output and regenerated with that seed.

### 5.3 How it would be measured with real data

1. **Ingestion and anonymization:** load real catalogs into `SchoolInstance` with `noclash.io.load_instance`, replacing names with identifiers and applying privacy policies; never mix personal data into the repository.
2. **Temporal split:** train demand model on past periods and always validate on the most recent period; compare against "last known value / moving average" baseline before activating `uses_model`.
3. **Mandatory hard acceptance:** `validate()` with 0 violations is a publication requirement, not an average; any violation is reported by code and evidence for correction with academic coordination.
4. **Multi-objective and robustness evaluation:** compare front against current schedule on all six objectives, perturb $\hat n_g$ with realistic noise to measure how many solutions still satisfy H05, and verify moves and gaps with real student and teacher schedules.
5. **Human validation:** front solutions reviewed by academic coordination before deployment; results documented with exact instance and seed, without generalizing from a single run or synthetic data.
