# Three institutions, one wall · Rule profiles (Level 7, P1)

> **Hook.** A school, a hospital, and an exam center do not share rules, but they do
> share the wall: **hard rules are not negotiated, only parameterized**. As the
> adaptation backlog stated ([`docs/references.md`](references.md), P0·1), a school,
> a hospital, and an exam center do not have the same rules, but they do share the same
> engine.
>
> **Conflict.** Through Level 6 the validator had 30 hard rules written for a synthetic
> two-shift school: 4 daily blocks per teacher, 6 teaching blocks per student, one free
> room per building, and one no-class day. A surgeon does not work like a teacher; an
> exam group does not take three tests in one day; neither has a “first semester”.
> Copying the engine per institution would break auditability: three different engines,
> three H01–H30 catalog versions, and no way to compare evidence.
>
> **What was done.** `noclash/profiles.py` declares a serializable `PerfilReglas`
> (`nombre`, `descripcion`, `parametros`, `reglas_despachadas`) and
> `validator.validate(..., perfil=None)` applies that profile over **ten real limits**
> in the validator. Without a profile, behavior is identical to the frozen contract:
> same 30 rules, same `counts`, same `hard_checked=30`, and no `"perfil"` key in
> `to_dict()`. With a profile, the report adds `"perfil"` and `"reglas_despachadas"`,
> and `hard_checked` counts only active rules.
>
> **Evidence.** `prepa_mx` exactly reproduces the base audit of the synthetic
> `seed=42` instance (485 violations of the hand-crafted baseline, same list, counts,
> and evidence as `perfil=None`). The `hospital` and `examenes` profiles, applied to
> templates in `noclash/kit/examples/`, validate **0 violations** on a feasible
> CP-SAT schedule (`seed=42`, `time_limit=20.0`), with `hard_checked=28` because they
> explicitly dispatch H25 and H29. The 32 tests in `tests/test_profiles.py` verify each
> of the 10 parameters with a minimal mutation that triggers exactly its rule.
>
> **Conclusion.** The profile governs *the validator*, not yet the CP-SAT model
> (`build_cpsat_feasible` and `optimize` do not accept `perfil`). If a profile tightens
> a limit unknown to the solver, `validate()` detects and reports it; it does not hide
> it. Nothing is silently relaxed: H01–H05 are outside any profile's reach.

---

## 1. The wall: what never changes

| Rule | Short statement | Why it is non-negotiable |
|---|---|---|
| **H01** | Each session assigned once, with valid references | Without this there is no comparable or auditable schedule |
| **H02** | No room overlap | Two sessions cannot occupy the same space |
| **H03** | No teacher overlap | One person cannot teach two sessions at once |
| **H04** | No group overlap | One group cannot attend two sessions at once |
| **H05** | `capacity >= expected_enrollment` | A room cannot hold more students than its capacity |

`validar_perfil` returns an error and `validate(..., perfil=...)` raises `ValueError`
for any attempt to include H01–H05 in `reglas_despachadas`. The wall is not a
documentation convention: it is enforced in code before any session is evaluated.

---

## 2. Real levers (profile × parameter × why)

The ten parameters in the `PARAMETROS_PERMITIDOS` catalog connect to concrete constants
or thresholds in `noclash/validator.py`. A value absent from `parametros` keeps the
current limit.

| Parameter | Rule | Real limit in `validator.py` (base) | Range | `prepa_mx` | `hospital` | `examenes` | Why it changes |
|---|---|---|---|---:|---:|---:|---|
| `max_blocks_day` | H09 | `Professor.max_blocks_day` (4 in generator) | 1–9 | — | **5** | — | A surgeon may chain a longer shift than a school teacher |
| `max_blocks_week` | H09 | `Professor.max_blocks_week` (12 in generator) | 1–45 | — | **14** | **10** | Different weekly load: more clinical coverage, bounded exam supervision |
| `min_free_days_professor` | H28 | `len(days_with_class) >= days_count` (≥ 1 free) | 1–3 | — | **2** | — | Stronger clinical rest: at least two days without shifts |
| `buffer_turnos` | H12 | `_BUFFER_TURNOS = 2` free blocks between M and V | 2–4 | — | **3** | — | Operating-room sterilization between shifts needs one more clear block |
| `min_free_rooms` | H17 | `_MIN_FREE_ROOMS = 1` free room per building and block | 0–5 | — | **1** | — | One free operating room per site for emergencies |
| `max_daily_student_blocks` | H15 | `_MAX_DAILY_STUDENT_BLOCKS = 6` | 1–9 | — | — | **4** | A participant should not sit long exam days |
| `max_daily_group_sessions` | H24 | `_MAX_DAILY_GROUP_SESSIONS = 3` | 1–4 | — | — | **1** | A group takes at most one exam per day |
| `max_daily_room_blocks` | H27 | `_MAX_DAILY_ROOM_BLOCKS = 6` | 1–8 | — | — | **4** | Less wear and more exam-room review time |
| `max_daily_lab_sessions` | H30 | `_MAX_DAILY_LAB_SESSIONS = 2` | 0–4 | — | — | — | No change: shift template uses 2 operating rooms per site |
| `max_daily_professor_building_changes` | H22 | `_MAX_DAILY_PROFESSOR_BUILDING_CHANGES = 1` | 0–4 | — | — | — | No change: one move between Central/Norte sites |

“—” means **no override**: the current validator value or the value declared in the
instance entity is preserved. `prepa_mx` has `parametros={}` on purpose: it reproduces
base behavior even on instances with different `Professor.max_blocks_day`. Full base
values are published in `VALORES_BASE` (`noclash/profiles.py`).

### Explicitly dispatched rules

| Profile | `reglas_despachadas` | Declared justification |
|---|---|---|
| `prepa_mx` | `()` | Applies full H01–H30 catalog |
| `hospital` | `("H25", "H29")` | H25 (3rd-semester day off) and H29 (1st-semester students without building change) assume school semesters; they do not exist in a hospital |
| `examenes` | `("H25", "H29")` | An exam center has no semesters and no first-year students |

Dispatch is not a shortcut: `ValidationReport.hard_checked` drops from 30 to 28,
`counts` contains only the 28 active rules, and `to_dict()` exposes
`"reglas_despachadas": ["H25", "H29"]` together with `"perfil"`. Any report reader
knows exactly what was checked and what was omitted.

---

## 3. How to use a profile and record it in the log

```python
from noclash import validator
from noclash.profiles import cargar_perfil, perfil_por_defecto, validar_perfil

perfil = perfil_por_defecto("hospital")          # or cargar_perfil("my_campus.json")
assert validar_perfil(perfil) == []               # [] = catalog, ranges, and wall OK
reporte = validator.validate(instancia, horario, perfil=perfil.to_dict())

firma = reporte.to_dict()
# firma["perfil"] == "hospital"
# firma["reglas_despachadas"] == ["H25", "H29"]
# firma["hard_checked"] == 28
```

An external profile is a JSON with the same shape as `to_dict()`:

```json
{
  "nombre": "plantel_x",
  "descripcion": "Extended shift with reinforced buffer",
  "parametros": {"max_blocks_day": 5, "min_free_rooms": 2},
  "reglas_despachadas": ["H30"]
}
```

**Log (P3 · `shadow_mode.py`).** `BitacoraEntry` carries the `perfil` field; for an
auditable log without invented metadata:

1. Set `entry.perfil` to `reporte.to_dict().get("perfil", "base")` for both
   `validacion_actual` and `validacion_propuesta`.
2. Include in `entry.resumen` the report's `hard_checked` and `reglas_despachadas`,
   plus `counts` and violation counts before/after.
3. If a different profile is used in the optimizer run, also record `perfil.to_dict()`
   in the summary: the append-only JSONL log then preserves the full declaration that
   produced the change, with date, seed, and provenance.

No profile is applied by default inside `validate()` (default remains `perfil=None`),
so an old run does not change result or schema when the repository is updated.

---

## 4. Limits

1. **Profile does not enter the solver.** `build_cpsat_feasible` and `optimize` still
   model base limits; `validate(..., perfil=...)` is the audit gate. If a profile
   tightens a parameter (for example `min_free_rooms=2` on a site with only 3 rooms per
   floor), a CP-SAT-feasible schedule may trigger H17 under that profile. Integrating the
   profile into the CP-SAT model is future work and must go through the same validator.
2. **H06–H30 are dispatched only with explicit declaration.** The `HARD_RULES` catalog
   always keeps all 30 rules; active codes are computed in the report. Dispatching H06
   (equipment), H07 (lab), H08 (unavailability), H10 (events), H11 (shift), H13
   (buildings), H16 (accessibility), or H26 (recess) is possible by declaration, but
   contradicts base domain assumptions and breaks the engine's feasibility guarantee; it
   must be justified in `descripcion` and recorded in the log.
3. **Frozen `domain.py` is not parameterized.** 5 days, 9 blocks, `M = 0..3`,
   `V = 5..8`, free block 4 (`H11`, `H18`, `H26`), 2 contiguous blocks for `needs_lab`
   (`H07`), one fixed actor per task, and one shift per student (`H20`). A profile cannot
   create night shifts or continuous minutes.
4. **No profiles calibrated with real institutional data.** The three included profiles
   are explicit declarations inspired by synthetic templates in `noclash/kit/examples/`;
   they do not represent real hospital or exam-center regulations, and
   `PARAMETROS_PERMITIDOS` ranges are engine safety limits, not legal standards.
5. **An invalid profile is never partially applied.** Unknown key, out-of-range value,
   boolean where integer is expected, unknown/duplicate code, or attempt to disable
   H01–H05 produces `ValueError` in `validate()`; `validar_perfil()` returns the full
   Spanish error list to fix the JSON before running anything.