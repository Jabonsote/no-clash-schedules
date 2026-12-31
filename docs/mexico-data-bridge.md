# Mexico real-data bridge: what was verified, by which institution, and what is still missing

> **One-sentence summary:** Mexico does publish schedules, quotas, and capacities, but in fragments across different institutional documents. This note records what was verified with provenance and clearly lists what still prevents running `optimizer.optimize()` with real data from a single campus.

## 1. Context and conflict

A Mexican university website may show group schedules, rooms, quotas, and even auditorium capacities. It may look like the only remaining step is "download and run the optimizer." Reading the documents shows the conflict: **no single verified public source provides, for the same campus,** real enrollment per group, teaching-room capacity, equipment for those rooms, and teacher availability.

What does exist is verifiable pieces distributed across UNAM, IPN, and SEP. This bridge does not assemble a false puzzle from different campuses: **each document is analyzed separately, with its provenance and missing fields declared**. The executable output is `data/real/mexico_bridge.json`, generated with `python3 -m noclash.mexico_bridge`.

## 2. What was done (verifiable evidence)

The seven files in `data/real/` were read: the two real tabular fragments (`unam_fi_2027_1.csv` and `unam_fm_cupo_grupos_2017.csv`), their companion JSON files, `unam_fi_audit.json`, `README.md`, and `fuentes_capacidad.md`.

- **UNAM FI (SSA), 57 rows:** the schema fits `real_ingest.validar_registros` and `real_audit.auditar_registros`. Recalculation confirmed 57/57 valid rows, 0 discarded rows, and **0 findings** for room/anonymous-teacher/group simultaneity or out-of-range times (07:00–22:00). This is an informative audit of the public source, not an institutional validation and not an optimizer failure. Teachers are deterministically anonymized as `DOC-###`.
- **UNAM FM, 60 rows (`cupo=40`):** **the parser was not forced**. The PDF provides only a numeric `BLOQUE HORARIO` (1..11) with ranges `7-9`, `9-11`, ..., `19-21`, with no weekday, no room, and no teacher; such a block is neither `B0`..`B8` nor `HH:MM-HH:MM`. Literal transcription, CSV/JSON consistency, and the meaning of `CUPO` were verified: **authorized group quota, not enrollment and not room capacity**.
- **Capacity-source records F2–F10 from `fuentes_capacidad.md`:** each entry is recorded as an independent source with `rows=0` because no rows were transcribed into the repository; cited values (capacities, rules) are read literally from the record verified with HTTP 200. F1 is omitted as a duplicate entry because it is already represented by the UNAM FM CSV.
- **Failed attempts:** 9 documented URLs returned HTTP 403, 404, 504, or 521 (SIGED SEP, SIIAU UDG, SIAA BUAP, CONALEP availability forms, SEP planning). No unverified content was transcribed.

## 3. Verified Mexican sources (separately)

All were checked with `web_fetch` (HTTP 200) and none were merged with another. `Rows` counts rows extracted into `data/real/`; `0` means documented source with no transcribed rows.

| ID | Institution / unit | Document and URL | Check date | Rows | Verified fields | Main limitation |
|---|---|---|---|---:|---|---|
| CSV-FI | UNAM · Facultad de Ingeniería (SSA) | [Horarios 2027-1](https://www.ssa.ingenieria.unam.mx/horarios.html) | 2026-12-28 | 57 | `codigo_asignatura`, `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `docente_anonimizado` | No quota, enrollment, room capacity, equipment, or availability; partial fragment |
| CSV-FM (F1) | UNAM · Facultad de Medicina (Secretaría de Servicios Escolares) | [RELACIÓN DE GRUPOS, 2017](https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf) | 2026-12-29 | 60 | `codigo_asignatura`, `asignatura`, `grupo`, `bloque`, `cupo_grupo_numerico` (`40`) | No day, room, or teacher; 2017 validity; quota ≠ enrollment and ≠ room capacity |
| F2 | UNAM · Facultad de Ingeniería | [Horarios del programa de Posgrado, Plan 4108](https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf) | 2026-12-29 | 0 | `codigo_asignatura`, `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `cupo_grupo_indicador` | Quota is only a color-based boolean; many rooms are `COMÚN ACUERDO`; teacher names are PII and were not transcribed |
| F3 | IPN · CECyT 6 "Miguel Othón de Mendizábal" | [RELACIÓN DE HORARIOS POR GRUPO, 2025_2](https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf) | 2026-12-29 | 0 | `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `turno` | No quota or enrollment; teacher names are PII and were not transcribed; `L-*` does not imply equipment |
| F4 | UNAM · CCH Naucalpan | [Horarios y salones ETES 2027-1](https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf) | 2026-12-29 | 0 | `grupo`, `dia`, `bloque`, `aula` | No quota, enrollment, teacher, or equipment |
| F5 | UNAM · Dirección General de Difusión Cultural | [Renta de espacios](https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf) | 2026-12-29 | 0 | `aforo_espacios`, `equipamiento` | 11 event/rental spaces, **not teaching classrooms** |
| F6 | UNAM · Facultad de Ciencias | [Auditorios y salas](https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas) | 2026-12-29 | 0 | `aforo_espacios` | 8 spaces (420, 190, 169, 87, 50 and 34×3; total 1033), **not group classrooms** |
| F7 | IPN · Dirección de Difusión Cultural | [Nuestros Espacios](https://www.ipn.mx/cultura/espacios/) | 2026-12-29 | 0 | `aforo_espacios`, `equipamiento` | Cultural spaces (864, 304, 48, 20–30); schedule is front-desk hours, not teacher availability |
| F8 | SEP · Dirección General del Bachillerato | [Anexo RVOE 2025](https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc) | 2026-12-29 | 0 | *(none)* | **Empty template**: documents the official schema (`aula`, `capacidad`, `m²`, ventilation, lighting), but contains no data for any campus |
| F9 | UNAM · Facultad de Ingeniería, SSA | [Ubicación Salones y Laboratorios](https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf) | 2026-12-29 | 0 | *(none)* | Room-code convention only; no capacity or equipment per room |
| F10 | UNAM · Facultad de Ingeniería, Administración Escolar | [CTP intersemestral 2027-1](https://escolar.ingenieria.unam.mx/ctp/) | 2026-12-29 | 0 | *(none)* | CTP rules (maximum authorized quota, minimum 10 registered), not numeric quotas per regular group |

**Total:** 11 sources from 11 distinct institutional origins, 117 rows in the two CSV fragments, and 33 informative findings recorded in the JSON.

## 4. Aggregated field coverage

Each cell lists **only** institutions that verify the field in their own document; an empty list means **no** verified source publishes it. This table is provenance aggregation, **not a row merge**.

| Field | Institutions that verify it |
|---|---|
| `codigo_asignatura` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado) |
| `asignatura` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6 |
| `grupo` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `dia` | UNAM FI (SSA), UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `bloque` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `aula` | UNAM FI (SSA), UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `docente_anonimizado` | UNAM FI (SSA) — only fragment with `DOC-###` in the repo |
| `cupo_grupo_numerico` | UNAM FM (`40`, 2017) |
| `cupo_grupo_indicador` | UNAM FI (Posgrado, color-based boolean) |
| `aforo_espacios` | UNAM DGDC, UNAM FCiencias, IPN Difusión Cultural (auditoriums/event spaces) |
| `equipamiento` | UNAM DGDC, IPN Difusión Cultural (cultural/rental spaces) |
| `turno` | IPN CECyT 6 (`VESPERTINO`) |
| **`matricula`** | **None** |
| **`disponibilidad_docente`** | **None** |
| **`prerrequisitos`** | **None** |

## 5. The gap: why the optimizer still cannot run with real data

`SchoolInstance` (in `noclash/domain.py`) requires rooms with `capacity`, groups with `enrollment`, and professors with `unavailable`, plus sessions with coherent day/block values. No verified source provides that full set for **the same campus**. `brecha_para_school_instance` in the JSON lists the 10 concrete missing items; in plain terms:

1. **A single campus** with coherent identifiers across schedules, quotas, and capacities. Today the pieces are in FM, FI, CECyT 6, CCH Naucalpan, DGDC, FCiencias, and IPN Cultura; merging them would invent a non-existent school.
2. **`Group.enrollment` (real enrollment = enrolled students):** not present in any source. UNAM FM `CUPO=40` is an authorized administrative limit, **not** the number of enrolled students; using it as enrollment would be false.
3. **`Group.min_enrollment`:** the "minimum 10" rule from F10 applies to FI CTP, not to regular groups and not to FM.
4. **Weekday and sessions:** the FM PDF gives only a numeric block and time range; without a weekday, `SessionSpec` or `Meeting` cannot be built.
5. **`Room.capacity` per teaching classroom:** capacities from F5/F6/F7 are for auditoriums and event spaces, not for rooms such as `J205`, `B404`, or `01`..`40` in the schedules. FM `CUPO=40` also cannot be copied as room capacity.
6. **`Room.equipment` and `Room.accessible`:** documented only for cultural/rental spaces; F8 is the empty template a campus could fill.
7. **`Professor.unavailable`, `preferred`, `avoided`, load limits, building, and seniority:** no availability declaration exists (CONALEP availability forms returned 403/404). `unavailable` is also not derived from already assigned schedules.
8. **Teacher identifiers without PII in sources that include day and room:** F2 and F3 publish full names that were not transcribed; they would need deterministic anonymization to `DOC-###` with authorization before any mapping.
9. **`Course` attributes** (`semester`, `area`, `is_elective`, `prerequisites`, `requires_lab`, `equipment`): not declared for those groups; they are not inferred from subject names or room codes.
10. **`Student`, `SchoolEvent`, `HistoricalRecord`, and `baseline`:** no verifiable public data without PII; `Group.student_ids` must remain empty.

### A real row to illustrate mapping (without building the instance)

Literal row from `data/real/unam_fi_2027_1.csv` (no PII):

| `codigo` | `asignatura` | `grupo` | `dia` | `bloque` | `aula` | `docente` |
|---|---|---|---|---|---|---|
| `1433` | `ANALISIS NUMERICO` | `1` | `Lun` | `07:00-09:00` | `J205` | `DOC-001` |

Illustrative mapping: `Course.id=1433`, `Course.name=ANALISIS NUMERICO`, `Group.id=1433-1`, `Group.professor_id=DOC-001`, `Room.id=J205`, session `(Lun, 07:00-09:00)`. **Still missing:** `Room.capacity`, `Room.equipment`, `Group.enrollment`, and `Professor.unavailable` because the source does not publish them. The full field → required source → status (`disponible_en_algunos_documentos` / `falta`) dictionary is in `esquema_importacion` in the JSON.

## 6. What a campus would need to provide or authorize

To move from demo to a real instance, **one single unit** must provide, with institutional authorization for academic use and cross-linkable identifiers:

1. **Teaching-room catalog** (`room -> capacity, building, equipment, accessibility, shift`), filling the schema already documented by F8. Auditorium capacity or a group `CUPO` is not enough.
2. **Real enrollment per group** (enrolled students and minimum authorized), with no student names or IDs: integers only per `group/code`.
3. **Complete period schedule** (`group/code -> day, block, room, teacher`), with `teacher` deterministically anonymized to `DOC-###` before writing; and weekday for groups that currently publish only a numeric block.
4. **Teacher availability and load declaration** (`unavailable`, preferences, daily/weekly limits), signed by the academic coordination; not inferred from assigned schedules.
5. **Academic rules** (prerequisites, electives, labs, events, and current baseline) and explicit data-reuse authorization, which the consulted pages do not declare.

## 7. Conclusion

The bridge shows that real ingestion works and is auditable, but also that **public Mexican data still does not close the optimizer loop**. Therefore no fake `SchoolInstance` is built and no campuses are merged: the instance that runs `optimizer.optimize()` remains 100% synthetic and reproducible (`generate_instance(seed=42)`), and this bridge remains verifiable evidence of what exists, where it comes from, and what still needs to be collected.
