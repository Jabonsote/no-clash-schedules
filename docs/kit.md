# The problem was never just schools · K1, reusable scheduling kit

> **Hook.** A hospital has no students, subjects, or semesters. It has doctors,
> operating rooms, patient teams, and cleaning windows. An exam center does not
> teach classes: it runs tests with proctors, rooms, and groups that cannot sit
> at the same time. Yet the pain is the same: **fit people, resources, and time
> without breaking rules**.
>
> **Conflict.** Every domain that needs a schedule ends up rewriting the same
> puzzle in spreadsheets, and at the first last-minute change someone manually
> rechecks overlaps, room capacity, or availability. Rewriting an optimizer from
> scratch for each domain is worse: the engine already exists, is audited, and
> has 30 verified hard rules.
>
> **What was built.** This kit separates *domain vocabulary* from the *solver
> engine*. You write a JSON file with your resources, actors, participants,
> tasks, and blocked windows; the adapter maps it to the project's
> `SchoolInstance` and runs the same mature pipeline: **CP-SAT → LNS →
> NSGA-III/SMS-EMOA + H01–H30 validator + demand ML when history exists**. It
> then returns generic schedule rows and an audit report, without changing any
> engine code.
>
> **Evidence.** Two realistic synthetic templates — hospital shifts across two
> sites and exam-room assignment — solve with **0 violations across all 30 hard
> rules** and a front of dozens of valid alternatives (real figures at the end).
>
> **Conclusion.** The kit reuses the engine with its assumptions; it does not
> hide them: discrete blocks, two shifts, one fixed actor per task, and five
> days. If your problem needs continuous minutes or reassigning doctors across
> shifts, the current engine does not cover it; see "Limits".

---

## 1. Three commands to get a schedule

No new installation or code: use the repository environment.

```bash
# 1. Copy a template as a starting point
cp noclash/kit/examples/hospital_shifts.json mi_dominio.json

# 2. Edit mi_dominio.json with your data (synthetic or without PII)
# 3. Run the command; if --out is omitted, it writes mi_dominio-horario.json next to the JSON
python3 -m noclash.kit mi_dominio.json --out mi_horario.json --time-limit 30
```

To verify the included templates without editing anything:

```bash
python3 -m noclash.kit noclash/kit/examples/hospital_shifts.json --out hospital-horario.json
python3 -m noclash.kit noclash/kit/examples/exam_rooms.json --out examenes-horario.json
python3 -m pytest tests/test_kit.py -q
```

You can also use the Python API:

```python
from noclash.kit import load_config, validate_config, adaptar, ejecutar, desadaptar

config = load_config("mi_dominio.json")
errores = validate_config(config)        # [] means a coherent domain
resultado = ejecutar("mi_dominio.json", "mi_horario.json", time_limit=30.0, seed=42)
assert resultado["validacion"]["valid"]  # 0 H01–H30 violations
```

---

## 2. Step-by-step adaptation guide

**Step 1 · Translate the nouns.** Before editing JSON, map your domain:

| Your domain | In the kit |
|---|---|
| Operating room, classroom, office, booth | `resources` |
| Site, floor, building | `site` (inside `resources`) |
| Doctor, proctor, teacher, technician | `actors` |
| Patient team, student group, person served | `participants` |
| Shift, exam, care slot, session | `tasks` |
| Block inside that shift or exam | `sessions` (inside `tasks`) |
| Cleaning, maintenance, drill, meeting | `events` |
| Previous-period records (optional) | `historical` |

**Step 2 · Set the calendar.** `days` are **5 names** (you may use `Mon`...`Fri`, `Day 1`...`Day 5`, or any operation-specific labels); `turnos` is `["M", "V"]` or only one of them. `block_times` maps block `0`..`8` to `[start, end]`. Block `4` is reserved as break/cleanup, blocks `0`–`3` belong to `M`, and `5`–`8` to `V`. If your workday does not fit these blocks, adjust the time labels, not the indices.

**Step 3 · Declare resources.** Each `ResourceSpec` has `id`, `name`, `capacity`, `site`, `equipment`, `accessible`, and `turno` (`"MV"`, `"M"`, or `"V"`). Practical rules: provide **at least 2 resources per site and shift** (H17 requires always leaving one free), and if a resource is an operating room or lab, include `lab` or `laboratorio` in `id`, `name`, or `equipment` so the engine recognizes the H07 semantics.

**Step 4 · Declare actors.** Each `ActorSpec` has `id`, `name`, `group`, `unavailable`, `preferred`, `avoided`, `max_blocks_day`, `max_blocks_week`, `home_site`, and `seniority`. Slots are `[day, block]` pairs with day `0`..`4` and block `0`..`8` (excluding block `4`). `unavailable` is a hard constraint; `preferred` and `avoided` only affect objectives, never validity.

**Step 5 · Declare participants.** `ParticipantSpec` has `id`, `turno`, `needs_accessible`, and `works`. If a participant requires access, **all** tasks they appear in must be assigned to `accessible: true` resources (H16). Their `turno` must match their tasks (H20).

**Step 6 · Declare tasks and sessions.** `TaskSpec` has `id`, `label`, `actor_id`, `participant_ids`, `turno`, `enrollment`, `min_enrollment`, `sessions`, `equipment`, `needs_lab`, `category`, `semester`, `is_elective`, and `prerequisites`. `enrollment` is the team/group size to fit and must be ≤ the capacity of some compatible resource. If a session has `needs_lab: true`, use `duration: 2` and declare equipment with `lab` in `task.equipment` (for example `"lab_cirugia"`) matching the resource equipment.

**Step 7 · Declare windows and, if available, history.** `EventSpec` has `id`, `name`, `day`, `block`, `scope` (`"all"`, `"M"`, `"V"`, or `"group"`), and `group_ids` (task ids when `scope == "group"`). `historical` is optional: if empty, the pipeline **falls back to the baseline** and reports it in `demanda.note`; if it contains at least 2 periods, the demand model is trained with a temporal split and **is adopted only if MAE improves by ≥ 2 %** over the last-known-value baseline.

**Before running**, `validate_config` checks broken references (actor, participant, prerequisite, event), inconsistent shifts, impossible equipment, and missing compatible resources for a task. It is better to get that list early than to wait for `None` from the solver.

---

## 3. Field-by-field mapping

| Domain JSON (`DomainConfig`) | Engine entity (`domain.py`) | Note |
|---|---|---|
| `name`, `domain` | `SchoolInstance.name`, `SchoolInstance.id` | `id` is generated as normalized `kit-<domain>-<name>` |
| `days` | `SchoolInstance.days` | Exactly 5 names |
| `block_times` | `SchoolInstance.block_times` | `dict[int, tuple[str, str]]` |
| `resources[]` → `id, name, capacity, site, equipment, accessible, turno` | `Room(id, name, capacity, building=site, equipment, accessible, turno)` | `site` becomes `building` for H13/H17/H22/H29 |
| `actors[]` → `id, name, group, unavailable, preferred, avoided, max_blocks_day, max_blocks_week, home_site, seniority` | `Professor(id, name, department=group, unavailable, preferred, avoided, max_blocks_day, max_blocks_week, home_building=home_site, seniority)` | `group` becomes `department` |
| `participants[]` → `id, turno, needs_accessible, works` | `Student(id, turno, needs_accessible, works)` | No personal names |
| `tasks[]` → `id, label, category, semester, is_elective, prerequisites, equipment, needs_lab` | `Course(id, name=label, area=category, semester, is_elective, prerequisites, requires_lab, equipment)` | `requires_lab` is derived from sessions and `needs_lab` |
| `tasks[]` → `id, turno, actor_id, participant_ids, enrollment, min_enrollment` | `Group(id, course_id=id, turno, professor_id=actor_id, enrollment, min_enrollment, student_ids=participant_ids, sessions)` | One `TaskSpec` = one `Course` + one `Group` |
| `tasks[].sessions[]` → `id, duration, needs_lab` | `SessionSpec(id="<task_id>-<id>", duration, needs_lab)` | Prefix guarantees global uniqueness |
| `events[]` → `id, name, day, block, scope, group_ids` | `SchoolEvent(id, name, day, block, scope, group_ids)` | `group_ids` are task ids |
| `historical[]` | `HistoricalRecord` | If `turno`, `semester`, `area`, `capacity`, or `is_elective` is missing, it is inferred from the task and its resources |
| output `Schedule.meetings` | `desadaptar()` → `filas[]` | `{task_id, label, actor_id, resource_id, day, day_name, block, block_label, time, duration, turno, participants}` |

---

## 4. H01–H30 rules: which apply and which are configurable

The validator **always runs all 30 rules**. What changes by domain is how each rule is interpreted and which JSON fields control it.

| Rules | Meaning in a non-school domain | Configurable from JSON |
|---|---|---|
| **H01** | Each task session is assigned once with a valid day, block, and duration | No (structural) |
| **H02, H03, H04** | No resource, actor, or task overlap in the same block | No (structural) |
| **H05** | `resource.capacity ≥ task.enrollment` (or forecast when adopted history exists) | Yes: `capacity`, `enrollment` |
| **H06** | `task.equipment` must be present in `resource.equipment` | Yes: equipment on both sides |
| **H07** | `needs_lab` requires 2 contiguous blocks and a resource with `lab` and matching `lab_*` equipment | Partial: enable `needs_lab` and equipment name; the 2-block semantics are fixed |
| **H08** | Actor is not scheduled in `unavailable` | Yes: `actors[].unavailable` |
| **H09** | Actor daily and weekly load | Yes: `max_blocks_day`, `max_blocks_week` |
| **H10** | No session falls in an applicable `EventSpec` | Yes: `events[]` (`scope`, `group_ids`) |
| **H11, H12, H18, H26** | Shift blocks, buffer between shifts in the same resource, 2-block sessions cannot cross break, block 4 free | No (engine-fixed: M = 0..3, V = 5..8, break = 4) |
| **H13, H22** | Actor does not jump sites in consecutive blocks and changes site ≤ 1 time per day | Indirectly: `site` and `home_site` (1-change limit is fixed) |
| **H14, H15** | Participant has no overlap and ≤ 6 teaching blocks per day | No (fixed limit) |
| **H16** | Participant with `needs_accessible` → `accessible` resource | Yes: flags on participants and resources |
| **H17** | Cushion of ≥ 1 free resource per site and block | Indirectly: add resources; `validate_config` requires ≥ 2 per site and shift |
| **H19** | If `semester > 1`, `prerequisites` must exist in the catalog | Yes: `semester`, `prerequisites` |
| **H20** | Participant `turno` matches task `turno` | Yes: `participants[].turno`, `tasks[].turno` |
| **H21** | Expected enrollment ≥ `min_enrollment` | Yes: `min_enrollment` |
| **H23** | Compatible resource shift (`MV`, `M`, `V`) | Yes: `resources[].turno` |
| **H24** | ≤ 3 sessions of the same task per day | No (fixed limit) |
| **H25** | Tasks with `semester == 3` have at least one free day | Yes: use `semester: 2` when not applicable |
| **H27** | ≤ 6 occupied blocks per resource per day | No (fixed limit) |
| **H28** | Every actor has at least one day without a task | No (engine-fixed) |
| **H29** | `semester == 1` participants do not change site in consecutive blocks | Yes: use `semester: 2` when not applicable |
| **H30** | ≤ 2 `needs_lab` sessions per lab resource per day | No (fixed limit) |

**Practical tip for non-school domains:** `semester` does not mean "school grade" in the kit; it is a switch for H19, H25, and H29. Both templates use `semester: 2` because neither patient teams nor exam groups have "first year" or "third semester".

---

## 5. Output format

`ejecutar()` and the CLI write a JSON with:

- `filas`: one row per session, with the 12 generic keys `task_id`, `label`, `actor_id`, `resource_id`, `day`, `day_name`, `block`, `block_label`, `time`, `duration`, `turno`, `participants`.
- `validacion`: full `validator.validate()` report (`valid`, `total_violations`, `counts` per H01–H30 code, and `violations` with evidence).
- `resumen`: `filas`, `tareas`, `recursos_usados`, `violaciones`, `reglas_verificadas`.
- `demanda`: ML result (`uses_model`, `mae_model`, `mae_baseline`, `split_info`, `note`, `forecast`).
- `optimizacion`: engine metrics (`front_size`, `evaluations`, `hv_2d`, `cpsat_status`, `runtime_s`, `violations_best`, ...).
- `frente_pareto`: normalized objective vector and weight for each non-dominated solution, to choose trade-offs without losing feasibility.

---

## 6. Limits

1. **Discrete blocks, not continuous minutes.** The engine decides over 9 blocks of 50 minutes (or the time labels you provide, but over the same indices). A 12-hour shift or a 90-minute exam cannot be modeled exactly today.
2. **Two shifts and five days.** `TURNS` is frozen in `domain.py`: `M = 0..3`, `V = 5..8`, block `4` free. There is no night shift or weekend without changing the core (frozen contract).
3. **One fixed actor per task.** `actor_id` is chosen in JSON; the optimizer decides *when and where*, not *who* covers each shift. Rotating doctors across shifts would require model changes.
4. **Inherited lab semantics.** `needs_lab` requires exactly 2 contiguous blocks and a resource whose `id`, `name`, or `equipment` contains `lab` or `laboratorio`; sessions without `needs_lab` cannot use that resource. This fits an operating room; it does not fit a 3-hour procedure room.
5. **Mandatory cushion.** Each site needs ≥ 2 compatible resources per shift (H17), and each actor needs ≥ 1 free day (H28). In operations with a single room or 7-day coverage, the engine will report infeasibility instead of relaxing a hard rule.
6. **No invented baseline.** Unlike the high-school instance, the kit does not fabricate a "defective handcrafted schedule" for comparison: `baseline` stays empty and the report focuses on the validated solution.
7. **ML only when it truly wins.** With empty `historical` data or a model that does not beat the last-known value by ≥ 2 % MAE, `uses_model` is `False` and the forecast uses the baseline. No unearned advantage is reported.
8. **Synthetic data and no PII.** Templates are realistic fiction; before using real operational data, replace any person name with an identifier.

---

## 7. Verifiable evidence (real runs, `seed=42`, `--time-limit 30`)

Commands run on this repository:

```bash
python3 -m noclash.kit noclash/kit/examples/hospital_shifts.json --out <scratchpad>/hospital_salida.json
python3 -m noclash.kit noclash/kit/examples/exam_rooms.json --out <scratchpad>/examenes_salida.json
python3 -m pytest tests/test_kit.py -q
```

| Template | Tasks / sessions | Resources / actors / participants | Pareto front | H01–H30 audit | Demand |
|---|---:|---:|---:|---:|---|
| `hospital_shifts.json` | 8 / 14 | 8 / 5 / 6 | 46 solutions (1164 evaluations, CP-SAT `FEASIBLE`) | **0 violations** (30 rules) | `baseline` (no history; direct declaration) |
| `exam_rooms.json` | 10 / 10 | 6 / 5 / 6 | 43 solutions (1255 evaluations, CP-SAT `FEASIBLE`) | **0 violations** (30 rules) | `baseline` with 30 historical rows: model MAE 0.9951 vs baseline 1.0000 → 0.49 % improvement, below the 2 % threshold, model discarded with explicit note |

In the second case, history exists, the LightGBM model is trained with a temporal split (20 training rows, 10 test rows), and it is **not adopted** because error does not improve enough: the same contract as the main pipeline, applied to a non-school domain.

`tests/test_kit.py` covers 13 tests: broken references in `validate_config`, `adaptar` round-trip with `io`, CP-SAT feasibility with 0 violations for both templates, `desadaptar` consistency, and valid JSON output from `ejecutar`.