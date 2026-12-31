# Tutorial: how to use it in a school (or another real schedule)

> Short practical guide. You do not need to know optimization to try the flow; you do need your site's minimum data.

## The idea in one sentence

You provide your school's schedule and rules in a simple file, the system finds schedules that **do not break hard rules**, and it shows a **menu of options** (Pareto front) so coordination can choose the trade-off.

## What data do I need?

Think in four lists. You can start in Excel and export to CSV/JSON.

| List | Example | Minimum fields |
|---|---|---|
| Resources | classrooms, labs, operating rooms | name, capacity, site/building, equipment |
| People who teach/serve | teachers, doctors | name, availability, hour limit |
| Groups/participants | 2nd A morning, on-call team | name, shift, size |
| Tasks/sessions | Math 5 h/week, night shift | what, who, for whom, how many hours, what resource is needed |

Example format (JSON, reusable kit): `noclash/kit/examples/hospital_shifts.json` and `exam_rooms.json`.

### Minimum format (schema)

```json
{
  "name": "My site",
  "domain": "prepa",
  "days": ["Lun","Mar","Mie","Jue","Vie"],
  "turnos": {"M": {"label":"Matutino","blocks":[0,1,2,3,5,6,7,8]}},
  "block_times": [["07:00","07:50"], ["07:50","08:40"]],
  "resources": [{"id":"A1","name":"Room 1","capacity":35,"site":"A","turno":"M"}],
  "actors": [{"id":"D1","name":"Teacher 1","max_blocks_day":5,"max_blocks_week":20,"home_site":"A"}],
  "participants": [{"id":"G1","turno":"M"}],
  "tasks": [{"id":"MAT1","label":"Math","actor_id":"D1","participant_ids":["G1"],"turno":"M","enrollment":30,"sessions":[{"id":"S1","duration":1}]}]
}
```

Golden rule: **do not invent data**. If you do not have real capacity, availability, or equipment, declare it as missing; the system marks it in the gap (see `docs/PUENTE-REAL-MEXICO.md`).

## Step by step (shadow mode, recommended)

1. **Export your current schedule** (even if it is in Excel) and the list of rooms/teachers/groups.
2. **Map columns** with the importer: `python3 -m noclash.importer data/real/unam_fi_2027_1.csv` (real example).
3. **Run the kit** with an example close to yours:
   ```bash
   python3 -m noclash.kit noclash/kit/examples/hospital_shifts.json --out /tmp/resultado.json
   ```
4. **Review the report**: `horario_por_recurso.csv` (for coordination), `carga_por_actor.csv` (teacher/actor load), `horario.ics` (calendar), `reporte.html` (summary).
5. **Run shadow mode for 1 week**: compare the current schedule vs. the proposal without publishing it. Review the movement diff and the log.

## How to read results

- **0 H01–H30 violations** = the schedule respects all hard rules (no clashes, no capacity overflow, etc.). If it is not 0, do not publish.
- **Pareto front** = several valid options. Example: option A reduces student gaps; option B reduces transfers. Coordination chooses.
- **HV / spacing** = technical metrics for comparing algorithms (not for deciding a school's schedule).

## Limits

- This demo uses a synthetic instance; for a real site, enrollment, room capacity, teacher availability, and equipment are still missing in a single source.
- It does not replace production school systems (enrollment, substitutions, official publication).
- The recommended mode is **parallel/shadow**: never replace the official schedule without human review.