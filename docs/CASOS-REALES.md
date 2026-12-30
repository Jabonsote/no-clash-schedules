# Real documented cases and mapping to the model

> **Documented inspiration, zero personal data in this repo.**
> The sources below explain real, public scheduling pain in Mexican schools/universities. **No personal names, student IDs, or private data were copied into this repository.** The executable instance is 100% synthetic and reproducible (`generate_instance(seed=42)`). The only real public fragments stored in `data/real/` (**57 anonymized UNAM FI rows** and **60 UNAM FM group-capacity rows**) include provenance, contain no PII, and **do not feed the optimizer**. Performance numbers come from `data/resultados.json`.

## Why this exists (real Mexico context)

Public Mexican documents show the same pattern:
- **Schedules change in waves / late.** UNAM Engineering publishes groups/schedules by division and warns they can change; final rooms appear after enrollment and late changes do not validate overlaps. (F3)
- **Enrollment is a short, conflict-sensitive window.** IPN ESIQIE asks students to bring several complete schedule proposals because the appointment lasts 60 minutes and cannot overlap/overfill. (F4)
- **Published schedules can have gaps.** CONALEP Coyoacán publishes group schedules with `VACANTE` (unassigned teacher). (public timetable example)
- **Two shifts share resources.** CECyT 7 publishes morning/afternoon schedules sharing rooms/labs; secondary schools build schedules by turn with local constraints. (F5, F6/F7)

These cases motivate the **30 hard rules (H01–H30)** (no clashes, capacity, availability, shift/buffer, accessibility, lab/equipment, completeness) and the **6 conflicting objectives** (student gaps, teacher preferences, room changes, load balance, room efficiency, fragility/backup). The optimizer returns a valid **Pareto front** so a human decision maker chooses.

## Real data (honest)

Public data exists but is fragmented. We use real public/anonymized rows as evidence/bridge only:
- `data/real/unam_fi_2027_1.csv` — 57 UNAM Engineering schedule rows (public HTML SSA, 2027-1; teacher names anonymized to `DOC-###`).
- `data/real/unam_fm_cupo_grupos_2017.csv` — 60 UNAM Medicine group-capacity rows.
- `data/real/puente_mexico.json` — 11 verified Mexican sources, 117 tabular rows, 10 documented gaps.

No single public source provides, for the same campus, real enrollment + room capacity + teacher availability + equipment. Therefore optimization runs on a **synthetic instance that simulates Mexican 2-shift structure** (morning/afternoon, 8 blocks, lunch/cleaning block, shared rooms/labs). No invented data.

## Verified sources (links)

| ID | Institution | Document | Link | Status |
|---|---|---|---|---|
| F1 | UNAM ENP (Prepa 8) | Reinscription process 2025–2026 / 2026–2027 | http://prepa8.unam.mx/p8a/insc2026/Inscripcion_de_alumnos_2025.pdf | Public PDF (index-verified) |
| F2 | UNAM ENP (Prepa 9) | Reinscriptions 2025–2026 | https://www.prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf | Public PDF (HTTP 200) |
| F3 | UNAM Engineering | Schedules / SSA | https://www.ssa.ingenieria.unam.mx/horarios.html | Public page (HTTP 200) |
| F4 | IPN ESIQIE | Reinscription call 2026-1 | https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf | Public PDF (HTTP 200) |
| F5 | IPN CECyT 7 | Group schedules 2026-1 | https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf | Public PDF (HTTP 200) |
| F6 | EdoMex EPO 34 | Institution (morning/afternoon shifts) | https://epo34.edomex.gob.mx/acerca_institucion | Public page (index-verified) |
| F7 | EdoMéx EPOANCI | Organization by shift | https://epoanci.edomex.gob.mx/organigrama | Public page (index-verified) |
| F8 | UDG SIIAU | SIIAU portal | https://siiau.udg.mx/ | Public page (HTTP 200) |
| F9 | UDG SIIAU Escolar | Teacher schedule query | https://siiauescolar.siiau.udg.mx/wse/siphora.pcodigo | Public page (HTTP 200) |
| F10 | UDG Consulta SIIAU | Academic offer query | http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta | Public page (index-verified) |

## Mapping: real pain -> rules/objectives

| Real case | Pain | Model mapping |
|---|---|---|
| UNAM ENP reinscription by blocks (F1/F2) | capacity/choice windows, group balance, prerequisites | H05/H21 capacity, H20 all sessions assigned, H19 no duplicates, cohort consistency; objectives: room efficiency/fragility |
| UNAM FI schedule waves (F3) | rooms published late, late changes can create overlaps | H01-H04 no clashes, H23 allowed domain, H10/H08 blocked slots; contingency/shadow mode |
| IPN ESIQIE 60-min enrollment (F4) | must bring conflict-free proposals fast | valid schedule (all hard rules), exportable proposal, decision maker |
| CONALEP `VACANTE` | unassigned teacher in published schedule | H28 teacher compatibility, H20 all assigned, audit/reporting |
| CECyT/EPO two shifts (F5/F6/F7) | shared rooms/labs, shift boundaries | H11 shift respected, H12 shift buffer, H06 lab features, H27/H30 room/lab limits |
| UDG SIIAU (F8-F10) | public offer/schedule queries, fragmented systems | real-data bridge/import format; no fake full instance |

## Hard rules reference

See the visual summary: [`docs/reglas_duras_30.svg`](reglas_duras_30.svg).  
Full rule text is in `data/resultados.json` (`hard_rules`) and enforced by `horarios_pareto/validator.py`.

## Notes

- This is a portfolio/demo case study. The synthetic instance simulates Mexican school structure; it is not an institutional dataset.
- For other countries, the same pattern applies (university course timetabling / nurse rostering: hard constraints + optimization + human decision), but local constraints and data availability differ.
