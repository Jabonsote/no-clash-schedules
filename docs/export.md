# Useful export: from the solver to the people who operate it

> **A solver does not end in a JSON: it ends in the CSV the coordinator opens,
> the calendar imported on a phone, and the report signed by management.**

A feasible schedule with 0 H01–H30 violations is a mathematical result; it is
not yet a deliverable. Coordinators need filters and readable columns, staff
need to see their blocks on a phone, and approvers need a document explaining
what was generated, how much load each actor carries, and what changed relative
to the previous schedule. `noclash/export.py` converts an already solved
`Schedule` into those four artifacts, with no network, no new dependencies, and
no invented data.

## Exact usage from the kit

The declarative kit solves any domain (high school, hospital shifts, exams) and,
with `--exportar-dir`, delivers the four files in one run:

```bash
# Hospital shifts (synthetic two-site template)
python3 -m noclash.kit noclash/kit/examples/hospital_shifts.json \
  --exportar-dir data/export-hospital --time-limit 6 --seed 42

# Exam room assignment
python3 -m noclash.kit noclash/kit/examples/exam_rooms.json \
  --exportar-dir data/export-examenes --time-limit 6 --seed 42
```

In addition to the usual JSON (`<config>-horario.json`, or the `--out` path),
the target folder is created if needed and `horario_por_recurso.csv`,
`carga_por_actor.csv`, `horario.ics`, and `reporte.html` are written. Without
`--exportar-dir`, behavior and the `ejecutar()` API remain unchanged.

From Python, with an already solved instance and schedule:

```python
from noclash.export import exportar_salidas

archivos = exportar_salidas(
    schedule, instance, "data/export-hospital",
    titulo="Hospital shifts · Two sites",
    perfil="hospital",          # applied profile label; "" = base rules
    diff=resultado_shadow_mode.diff,  # optional, list of dicts
)
# {"horario_por_recurso.csv": "...", "carga_por_actor.csv": "...",
#  "horario.ics": "...", "reporte.html": "..."}
```

## The four files

| File | For whom | Contents |
|---|---|---|
| `horario_por_recurso.csv` | Coordination and daily operations | One row per session, sorted by **resource → day → block**, with columns `Recurso, Sede, Día, Bloque, Hora, Tarea/Asignatura, Grupo, Actor, Participantes, Turno`. `Bloque` uses `B0`…`B8` and `Hora` combines the block start with the end of the session's last block (lab sessions last 2 blocks). `Participantes` is the declared group enrollment/participants, not an estimate. |
| `carga_por_actor.csv` | Overload and transfer review | One row per actor with `Actor, Departamento/Área, Lun, Mar, Mié, Jue, Vie, Total semanal, Sedes, Cambios de sede, Detalle de sedes`. Blocks count the real duration of each session. `Sedes` is the number of distinct sites; `Cambios de sede` counts building changes between **contiguous** occupied blocks for the same actor on the same day (H13 rule). |
| `horario.ics` | Phone or mail calendar client | RFC 5545 iCalendar: `BEGIN:VCALENDAR`, `VERSION:2.0`, `PRODID`, `CALSCALE:GREGORIAN`, one `VEVENT` per session with `UID`, `DTSTAMP`, `DTSTART`/`DTEND`, `SUMMARY`, `LOCATION`, and `DESCRIPTION` (actor, group, participants, shift, block, profile, and instance). CRLF line breaks, 75-octet folding, and escaping for `,`, `;`, `\`, and line breaks. |
| `reporte.html` | Management and signed review | Single self-contained responsive page, no CDN, `fetch`, or `<script>`. It follows the flow **hook → what was generated → KPIs → assignments → diff (if provided) → clear note**. KPIs (sessions, resources, actors, H01–H30 violations, and profile) are computed from the delivered solution; all dynamic text goes through `html.escape`. |

### CSV safety

Cells starting with `=`, `+`, `-`, or `@` are prefixed with a single quote
(`'`) to prevent **formula injection** when opening the file in Excel or Sheets.
Legitimate negative numbers (`-5`, `-2.5`) are kept without the prefix. CSV is
written as UTF-8 without BOM and with `\n` line endings, so it is directly
parseable by `csv.DictReader` and analysis tools.

### The `diff` table

`diff` is optional. It accepts entries produced by `noclash/shadow_mode.py`
(`session_id`, `antes`, `despues`, with `dia`, `bloque`, `hora`, `aula`,
`docente`) and also generic change dictionaries. If `antes`/`despues` are
present, a movement table is shown; otherwise, a key/value table is shown. The
kit **does not invent a previous schedule**: when `diff` is not provided, the
section simply does not appear.

## Report storytelling

1. **Hook:** "a solver does not end in a JSON..." — the schedule only exists when
   someone can use it.
2. **What was generated:** instance name and id, strategy and declared profile,
   and the relationship between the four files and their audiences.
3. **KPIs:** sessions, used resources, actors with load, real H01–H30 validator
   violations, and profile. No invented figures: if the solution were invalid,
   the report would show the real violations.
4. **Assignments:** full session table, with horizontal scrolling on small
   screens.
5. **Changes:** `diff` table only when provided, to review movements before
   publishing.
6. **Note:** synthetic data, no PII, `.ics` reference week.

## Limits

- **Synthetic data:** kit templates and demo data are reproducible (`seed=42`),
  with no real person or institution names.
- **Generic week in `.ics`:** `DTSTART`/`DTEND` are anchored to Monday
  **2026-01-05** and the instance `block_times`. It is a reference for importing
  and reviewing weekly structure, **not** a calendar of real class, exam, or
  shift dates; it also includes no `RRULE` recurrence and no time zones (floating
  local time).
- **Profile:** `perfil` is a label declared by the caller of `exportar_salidas`.
  The current kit invocation does not select an optimizer profile, so the report
  states "base rules H01–H30 (no profile declared)" unless the argument is
  passed explicitly.
- **CSV and Excel:** the file is UTF-8 without BOM; when opening it in Excel
  versions that do not detect encoding, import it as UTF-8 to preserve accents.
- **No network:** the HTML loads no external fonts, styles, or scripts and can be
  opened offline; none of the files makes requests.

## Verification

```bash
python3 -m pytest tests/test_export.py tests/test_kit.py -q
ruff check noclash/export.py noclash/kit/cli.py tests/test_export.py
```