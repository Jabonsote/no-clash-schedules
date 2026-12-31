# Assisted importer: bring your Excel/CSV, see the traffic light before running anything

> **Hook.** You have a schedule in Excel, export it to CSV, and want the
> optimizer to return a proposal in minutes. Before pressing "run", this module
> shows a traffic light: it tells you which columns were recognized, where they
> came from, how many rows contain real data, and what is missing. **It does not
> guess or fill anything in.**

## 1. The conflict: a header is not a schedule

In Mexico, schedules are published with different names across institutions:
`Clave asig.` or `CLAVE`, `Asignatura` or `Materia`, `Hora`, `Horario` or
`Bloque`, `Salón` or `Aula`, `Profesor` or `Docente`, `Cupo`, `Aforo` or
`Capacidad`; sometimes uppercase, accented, or with odd Excel spacing. If the
optimizer received that file "as is", it would have to invent the weekday, room,
or enrollment to build a `Meeting`. That would be a schedule-shaped lie.

That is why `noclash/importer.py` first creates a **preview**:
it maps headers to a canonical schema, measures real coverage, and sets
`bloqueante=True` if any of the four critical fields is missing (`materia`,
`grupo`, `dia`, `bloque`). Without day there is no `Meeting(day, block)`;
without block there is no session; without subject or group there is no known
meeting.

## 2. How to use it

From the repository root:

```bash
python3 -m noclash.importer data/real/unam_fi_2027_1.csv
python3 -m noclash.importer data/real/unam_fm_cupo_grupos_2017.csv
# Structured output:
python3 -m noclash.importer data/real/unam_fi_2027_1.csv --json
```

In Python:

```python
from noclash.importer import vista_previa_csv

vista = vista_previa_csv("mi_plantel.csv")
print(vista.bloqueante, vista.faltantes_criticos, vista.cobertura)
print(vista.recomendacion)
```

The API exposes `ColumnaMapeada`, `VistaPreviaImportacion` (with `to_dict()`),
`detectar_delimitador`, `mapear_columnas`, `vista_previa_csv`, and `main`. The
delimiter is detected among `,`, `;`, tab, and `|` by comparing how many
columns the header produces and how many rows keep that structure; if the file
is empty or broken, it falls back to `,` and turns the traffic light red without
raising exceptions.

### Assisted mapping (normalizes case, accents, and spaces)

| Target | Recognized aliases (Spanish / English) | Role |
|---|---|---|
| `codigo` | `clave`, `codigo`, `codigo_asignatura`, `clave_asignatura`, `clave_asig`, `code`, `course_code` | Course identifier |
| `materia` | `materia`, `asignatura`, `subject`, `course` | **Critical** |
| `grupo` | `grupo`, `group`, `seccion` | **Critical** |
| `dia` | `dia`, `day`, `dia_semana`, `weekday` | **Critical** |
| `bloque` | `hora`, `horario`, `bloque`, `block`, `hour`, `rango_horario` | **Critical** |
| `salon` | `salon`, `aula`, `room`, `classroom` | Site room |
| `profesor` | `profesor`, `docente`, `teacher`, `professor` | Anonymized |
| `cupo` | `cupo`, `matricula`, `enrollment`, `cupo_autorizado` | **Not enrollment and not room capacity** |
| `aforo` | `aforo`, `capacidad`, `capacity` | Physical room capacity |

You can also pass `alias={target: [names]}` to `mapear_columnas` or
`vista_previa_csv` to add institution-specific headers. If two columns point to
the same target, the first one is kept and the other is reported as duplicate:
nothing is silently overwritten.

`cobertura` is the percentage of non-empty rows per field (0.0 % when the column
does not exist or there are no rows). `muestra` contains the **first 3 rows
already normalized**: days to `Lun`..`Vie`, `HH:MM a HH:MM` ranges to
`HH:MM-HH:MM`, trimmed spaces, and anonymized instructors.

## 3. Evidence from the two real CSV files (analyzed separately)

These two fragments belong to **different institutions** and are never mixed:
each run reads one file only, and one sample contains no rows from the other.

| File | Rows | Traffic light | Real coverage | Missing critical fields |
|---|---:|---|---|---|
| `data/real/unam_fi_2027_1.csv` (UNAM FI, 2027-1) | 57 | **Green** for preview | 100 % in `codigo`, `materia`, `grupo`, `dia`, `bloque`, `salon`, `profesor`; 0 % in `cupo` and `aforo` | none |
| `data/real/unam_fm_cupo_grupos_2017.csv` (UNAM FM, 2017) | 60 | **Red (blocking)** | 100 % in `codigo`, `materia`, `grupo`, `bloque`, `cupo`; 0 % in `dia`, `salon`, `profesor`, `aforo` | `dia` |

Why is UNAM FM red even with 60 complete rows? Its `bloque` column is a numeric
index (`1`..`11`) with ranges `7-9`, `9-11`, etc., with no weekday, and there is
no room or instructor. The optimizer cannot know whether that block is Monday or
Thursday; **inventing the day would be outside the contract**. UNAM FI does
include day, `HH:MM-HH:MM` block, room, and an already anonymized instructor, so
its traffic light is green *for preview*, not as a replacement for the optimizer
instance.

## 4. The `cupo` trap: authorized quota ≠ enrollment ≠ room capacity

This is the most important mapping nuance. When the CSV contains `cupo` (UNAM FM
publishes `CUPO = 40` in all 60 rows), the importer names it `cupo` and adds an
explicit note: **it is an authorized group quota**, an administrative limit,
**not** the number of enrolled students (`Group.enrollment`) and **not** the
physical room capacity (`Room.capacity`). Likewise, a header named `matrícula`
must not be copied without checking whether the source means enrolled students
or an authorized quota.

The evidence is in `data/real/fuentes_capacidad.md` and
`noclash/mexico_bridge.py`: verified capacities (F5, F6, F7) belong to
auditoriums and event/rental rooms, **not to teaching classrooms** from those
schedules; they are not transferred to those rooms. No verified public source
publishes real enrollment per group. That is why the importer recommendation
points to the `mexico_bridge` gap without inventing new fields: one single site
is still needed with coherent identifiers, real enrollment, teaching-room
capacity and equipment, and declared instructor availability.

## 5. Privacy: the sample does not expose people

If the `profesor`/`docente` column contains a real name, the sample replaces it
with a deterministic `DOC-###` pseudonym (SHA-256 of the normalized name, the
same function as `real_ingest._anonimizar_docente`): the same instructor gets
the same code across files and runs, and the original name is never printed or
stored. `DOC-###` pseudonyms that are already anonymized are kept as-is.

Also, any value containing an email address, a long ID number (8–12 digits), or
a CURP is redacted to `[REDACTADO]` before entering `muestra`. Provenance
fields (URL, institution, license notes) are **not** copied into the sample:
only mapped targets are shown. `Group.student_ids` must remain empty `()`; no
personal student data is stored.

## 6. Limits

- **One source per run.** UNAM FI and UNAM FM fragments are not combined:
  joining rows from different sites would produce impossible schedules.
- **Green does not mean "optimizable".** A green importer traffic light only
  validates that the four critical fields are present and populated; the instance
  executed by `optimizer.optimize()` remains synthetic until a single site
  provides real enrollment, teaching-room capacity, equipment, and instructor
  availability with coherent identifiers (`docs/mexico-data-bridge.md`).
- **Coverage is not validity.** 100 % coverage measures non-empty cells, not
  that day is within `Lun` to `Vie`, that block is `B0`..`B8` or `HH:MM-HH:MM`,
  or that there are no overlaps. Those validations live in
  `real_ingest.validar_registros`, `real_audit`, and `validator.py`.
- **No invention or filling.** If a column is missing, `origen=None`,
  `estado="falta"`, `cobertura=0.0`, and the field enters `faltantes_criticos`
  when critical. An empty or malformed CSV returns a blocking preview instead of
  raising an exception.

**Conclusion.** The traffic light turns a foreign Excel file into a verifiable
conversation: "this was read, this does not exist, and this cannot be inferred".
With that evidence on the table, running the optimizer stops being an act of
faith and becomes a decision with provenance.