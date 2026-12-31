# Shadow mode and change log

> **The story in one sentence:** the best way to sell a new schedule to a school
> is not to replace theirs: run in parallel for one week and show the diff.
>
> Nobody signs a new schedule on the spot when told "the one you have today is
> wrong". Shadow mode flips the conversation: the official schedule stays posted
> at coordination, and a validated proposal runs next to it. At the end, no
> promise is delivered — a concrete list is delivered: which sessions would move,
> who would be affected, and which rules would stop being broken.

## 1. Hook and conflict

A school does not change its schedule because of a nice PDF: it changes it when
it can answer three questions without confusion — *what moves, who is affected,
and what is gained?* The conflict is that most tools require "publishing" to
compare: they overwrite the current schedule or mix the baseline with the
proposal. Then the discussion becomes ideological ("the algorithm wants to move
everyone to another room") instead of auditable.

Here **nothing is published**. `shadow_mode` takes the current schedule as a
read-only input, audits it with `validator.validate()`, and in parallel runs
`optimizer.optimize()` on the same instance and the same forecast. The only
durable side effect is one entry appended to a JSONL log.

## 2. How to run it (reproducible demo)

```bash
cd No-Clash Schedules
python3 -m noclash.shadow_mode
pytest tests/test_shadow_mode.py -q
```

`main()` loads **read-only** `data/school_instance.json` (the synthetic instance
with `seed=42` and its handcrafted baseline) and `data/results.json` (the
`demand.forecast` already exported by the pipeline). It labels the run as
**synthetic handcrafted baseline** in `procedencia`. It does not write or modify
either JSON: its only destination is **`data/bitacora_demo.jsonl`**, in append
mode. If the file already exists, each run adds one line; it never deletes
previous ones.

## 3. Real demo evidence (figures from `seed=42`, `time_limit=30.0`)

These figures correspond to the entry recorded in `data/bitacora_demo.jsonl`.
Because `optimizer.optimize` stops by wall-clock budget (see
[determinism.md](determinism.md)), repeating the demo may produce a different
Pareto-front point: violations remain **485 → 0**, but the exact number of
moves and deltas may vary across machines or CPU loads. On the simulated
handcrafted baseline (intentionally defective):

| Metric | Before | After (shadow proposal) |
|---|---:|---:|
| `H01`–`H30` violations | **485** | **0** |
| Moved sessions | — | **60 of 61** |
| Affected students (`group.student_ids`) | — | **217** |
| Affected teachers | — | **14** |
| Affected rooms | — | **11** |

Comparison of the **6 raw objectives** (`evaluate`, all minimized;
`delta = after - before`, negative = improvement):

| Objective | Before | After | Delta |
|---|---:|---:|---:|
| `huecos_alumno` | 0.04945 | 0.22303 | **+0.17358** (worse) |
| `preferencias_docente` | 33.5 | -3.5 | -37.0 |
| `traslados` | 462.0 | 212.0 | -250.0 |
| `equidad_carga` | 4.67791 | 1.97952 | -2.69839 |
| `eficiencia_salas` | 2.00155 | 1.96551 | -0.03603 |
| `fragilidad` | 0.46279 | 0.24859 | -0.21420 |

**The clear conclusion is in the table:** the proposal removes 485 violations
and improves 5 of 6 objectives, but **increases student gaps**. It is not hidden
or smoothed over: the log stores all six pairs with their deltas so coordination
can decide whether that trade-off is acceptable. The Pareto front has more
alternatives; `shadow_mode` shows `front[0]` (lowest equal-weight sum across the
six objectives), not the minimum-perturbation option — for that, use
`noclash/contingency.py`.

## 4. How to read the diff

`ModoSombraResult.diff` uses **exactly the same format as `contingency.cambios`**
and includes only sessions whose `(day, block, room_id)` changed:

```json
{
  "session_id": "G01-S1",
  "group_id": "G01",
  "antes": {"dia": "Lun", "dia_indice": 0, "bloque": 0, "aula": "A-101", "docente": "P01", "hora": "07:00-07:50"},
  "despues": {"dia": "Mar", "dia_indice": 1, "bloque": 3, "aula": "L-103", "docente": "P01", "hora": "10:00-10:50"}
}
```

- `antes` and `despues` always have the same 6 keys (`dia`, `dia_indice`,
  `bloque`, `aula`, `docente`, `hora`), making the diff comparable with
  contingency diffs and with the static-site grid.
- `afectados` groups `alumnos` (ordered union of `group.student_ids` for moved
  session groups), `docentes`, `aulas`, and `sesiones` (`== len(diff)`). No
  students are invented: if the catalog has no `student_ids`, the list is empty.
- `comparacion_objetivos` has one entry per `OBJECTIVE_NAMES` item with `antes`,
  `despues`, and `delta`. When there is no proposal, `despues` and `delta` are
  `null`.

## 5. How to read the log

Each line in `data/bitacora_demo.jsonl` is an independent UTF-8 object
(`ensure_ascii=False`, readable accents); it can be processed with `jq` or
Python without loading the full file:

```bash
tail -n 1 data/bitacora_demo.jsonl | python3 -m json.tool
wc -l data/bitacora_demo.jsonl
```

`BitacoraEntry` fields:

| Field | Meaning |
|---|---|
| `fecha` | ISO run date `YYYY-MM-DD`. |
| `accion` | Always `"shadow_mode"`. |
| `perfil` | Declared profile name (`"por_defecto"` when none is passed). |
| `semilla` | Integer seed used to reproduce optimization. |
| `procedencia` | Declared origin of the current schedule; in the demo it explicitly says "synthetic". |
| `violaciones_antes` / `violaciones_despues` | `validate` counts. **`-1` in `violaciones_despues` means "no proposal was produced"**, not "zero violations". |
| `movimientos` | `len(diff)`: sessions that changed position. |
| `resumen` | `horario_publicado: false`, `counts` by rule, profile `reglas_despachadas`, `propuesta_valida`, `afectados` totals, `comparacion_objetivos`, `causa`, `nota`, and `firma_sha256`. |

`firma_sha256` is the SHA-256 hash of the entry's canonical content (without the
signature): it helps detect accidental edits or manual tampering of a line, but
it is **not** a cryptographic seal and not a hash chain across entries.
`registrar_bitacora` always opens in `"a"` mode: it never truncates or rewrites.

### When there is no proposal

If the current schedule does not fit the instance — a catalog `session_id` is
missing, an unknown one appears, or a dictionary key does not match
`Meeting.session_id` — `validate` returns `H01` violations and `shadow_mode`
returns `propuesta=None`, `validacion_propuesta=None`, `diff=[]`, empty
`afectados`, and `violaciones_despues=-1`. `resumen.causa` explains the reason
and no schedule or diff is fabricated to fill the gap. The same happens if the
optimizer cannot produce a feasible front in the given time: the cause is
written to the log with the optimizer `reason`.

### Rule profiles

`shadow_mode(..., perfil=...)` forwards the profile to `validator.validate()`
(respecting the Level 7 backwards-compatible contract) and records
`perfil` and `reglas_despachadas` in `resumen.validacion_actual`, so a run with
`hospital` or `examenes` is auditable. Parallel optimization still uses the
engine's base rules; if a stricter profile rejects the proposal,
`validacion_propuesta` states it explicitly.

## 6. API

```python
from noclash.shadow_mode import (
    BitacoraEntry, ModoSombraResult, shadow_mode, registrar_bitacora, main,
)

resultado = shadow_mode(
    instance, schedule_actual, forecast=forecast, seed=42,
    time_limit=30.0, perfil=None, procedencia="anonymized current schedule",
)
registrar_bitacora(resultado.bitacora, "data/bitacora.jsonl")
```

`shadow_mode` does not mutate `schedule_actual` or `instance`, and `to_dict()`
for both dataclasses produces flat JSON-serializable structures. Audit and
optimization run in a `ThreadPoolExecutor(max_workers=2)`; if optimization
raises an unexpected exception, it is captured and reported as the log cause
instead of taking down the audit.

## 7. Limits

- **The demo is 100 % synthetic.** The baseline is a handcrafted schedule
  simulated with *greedy first-fit without validation*, intentionally defective
  (485 violations); the 61 sessions, 26 groups, 14 teachers, 11 rooms, and 220
  students do not exist. There is no personal data and no real names. A real
  one-week shadow run at a site requires its own current schedule and catalog,
  not this snapshot.
- **Real data requires the bridge.** No verified Mexican public source brings
  together, for the same site, group enrollment, teaching-room capacity and
  equipment, teacher availability, and a PII-free baseline. The **10 concrete
  items** are in [mexico-data-bridge.md](mexico-data-bridge.md); until they are
  covered, `shadow_mode` can only demonstrate the method on the synthetic
  instance.
- **Shadow mode ≠ live pilot.** It does not publish, send emails, or alter
  enrollment systems: it is a reproducible comparison to prepare the
  coordination conversation, not a replacement for the academic authorization
  process.