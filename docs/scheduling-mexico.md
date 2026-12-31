# How timetables are actually built in Mexico: Excel, calls, and last-minute changes

> **K3 · Real MX processes** · Web research verified with `web_search` / `web_fetch` (query window: 2026-12-29 to 2026-12-30).
> **35 unique documents verified with HTTP 200 and read content** (22 read in this investigation + 13 already verified in [`docs/real-cases.md`](real-cases.md) and [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md)); **19 URLs attempted without verification**, with HTTP codes listed in the final section.
> **Note:** this document describes **public processes and artifacts**; it does not copy student, teacher, or institutional personal data into the repository. Person names found in consulted PDFs are intentionally omitted (PII). The executable instance in this project remains 100% synthetic (`seed=42`). Where no public evidence exists, the text states **"not publicly documented"** instead of guessing.

---

## Opening: the week a semester is built

Three real scenes, with dates and times taken from public documents:

**July 1, 12:00.** UNAM Facultad de Ingeniería publishes *scheduled groups and timetables* for semester 2027-1. They are not built by Student Services: each **Academic Division** programs them and "may make changes at any time." From June 15–19, students completed a *Course Enrollment Survey* used by the faculty "to adjust the group offering"; on July 28, 29, and 30 they enroll online according to a turn calculated from academic performance; **assigned classrooms are published only on August 15**; classes start on August 17 and group changes continue on August 21 and 24. If a group runs out of seats, the faculty opens a query and sends the information to Divisions "so they can analyze and, where possible, expand quotas or open new groups." And if the Division changed a group the day before your enrollment, the page states it plainly: **"For last-minute changes, possible schedule overlaps are not validated"** ([V1], [V3]).

**The same month, at IPN.** The ESIQIE 2026-2 call asks: "Prepare and keep several **schedule proposals** ready; once your appointment time starts, you have **60 minutes** to complete your re-enrollment." It also warns that "the School Management Department **has no influence over the occupancy** offered by each academic department," that theory and lab will share the same group in SAES and LABSYS, and that "there are no changes or over-quota enrollments" ([V7]).

**Already in class, at CONALEP Coyoacán.** The published schedule for group 101, first semester, morning shift, lists the word **`VACANTE 17`** next to one subject; group 102 shows **`VACANTE 16`**, group 103 shows **`VACANTE 19`**. The PDF carries signatures from *Technical Training Project Head*, *Director*, and *Academic Coordination* ([V17]). This is not a formatting error: it is a published timetable with teaching hours still unassigned to a teacher.

At Escuela Preparatoria Oficial No. 87 in Estado de México, two different workplace codes serve morning (7:00–14:00) and afternoon (14:00–20:10) shifts: **one shift's end time is the other's start time**, with no explicit buffer in the published table ([V15]).

That is the real job of building a timetable in Mexico: **not filling a grid**, but coordinating publication waves, quotas, shifts, labs, teaching positions, and late changes. This document follows that process in three acts—university, high school, middle school—shows what breaks, what our model can do, and **what it cannot replace yet**.

---

## Act I · University: the offer is programmed by division and published in waves

### I.1 UNAM Engineering: chronology is part of the design

The governing source is the *Guía Escolar 2027-1* from Secretaría de Servicios Académicos (SSA), updated on 2026-09-04 by Technical Council agreement ([V3]). The documented sequence:

| Time | What happens | Who decides / participates |
|---|---|---|
| 2026-06-15 to 2026-06-19 | **Mandatory course-enrollment survey** (theory only); "the collected information is very useful to adjust the group offering" | Students → SSA / Divisions |
| 2026-06-22 to 2026-06-26 | Opinion questionnaire, data update, and DIMEI electives (with Career Coordination authorization in system) | Career Coordination |
| **2026-07-01, 12:00** | **Publication of scheduled groups and timetables** (no final room yet) | Academic Divisions |
| July (10:00–18:00) | **Query for courses with no seats**: collected information goes to Divisions to "expand quotas or open new groups" | Academic Divisions |
| 2026-07-27 | Enrollment number and **enrollment turn**, calculated from academic performance | Enrollment System |
| 2026-07-28 to 2026-07-30 (09:00–20:00) | Online enrollment; the "Change" button reserves the original seat while verifying the new one | Students / System |
| **2026-08-15** | **Class schedules with assigned rooms**; room clarifications for `SIN`, `LAB`, `CUB`, canceled group, modified schedule, or "teacher to be assigned" → Academic Secretary of the Division | Divisions / SSA |
| 2026-08-17 | Classes start | — |
| 2026-08-21 and 2026-08-24 | Group changes, adds, and drops (theory and lab) | Students / Divisions |
| 2026-08-31 | Late drops (no group changes or adds) | System |

Two details make this process special: (a) **demand is measured before scheduling** with a mandatory survey, and (b) **room and teacher assignment arrives after group enrollment**, forcing reconciliation of two publications. The *Course Schedules* page ([V1]) and the CTP intersemester page ([V2]) repeat the same authority: *"The Academic Divisions of the Faculty are responsible for group scheduling"*. For CTP, School Administration Coordination documents "maximum quota authorized by the divisions" and "minimum quota of 10 registered students" ([V35]).

**Last-minute changes:** [V1] is explicit —*"may make changes at any time"* and *"For last-minute changes, possible schedule overlaps resulting from those changes are not validated, so it is the student's responsibility to verify their schedule. Overlap is not grounds for automatic drop or justification for changing to a group with no seats"*. The Guide [V3] adds that Divisions "may have made last-minute adjustments" and recommends checking schedules the day before enrollment. **Overlap validation is not an automatic gate: it is delegated to the student.**

### I.2 IPN: schedule-proposal calls, quotas, and theory–lab linkage

At ESIQIE, the 2026-2 call ([V7]) and the already verified 2026-1 call ([V23]) show who controls each piece:

- **Academic departments** set "occupancy" for their learning units and labs; **School Management** generates appointments (by progress, GPA, and academic status), resolves loads below minimum / above maximum (32–56 credits for regular students), and may **modify the lab section** "due to School Management Department needs," always within the same theory group.
- **SAES** manages theory; **LABSYS** manages shared labs on the next business day after the appointment. No-exception rule: "The lab must be enrolled in the same group in which you enrolled theory in SAES"; "Overlaps are not allowed, without exception"; "overlap and over-quota are not allowed."
- Students must bring **several schedule proposals** because they have **60 minutes** and selection is subject to real-time seat availability. Recommendation: "enroll in a complete group and the same shift."

The published group schedules from CECyT 7 ([V24], morning `1IM…` 07:00–14:00 and afternoon `1IV…` 14:00–22:00, with room, learning unit, teacher, and blocks, including theory and lab assistants) and CECyT 6 ([V28], 93-page PDF, groups `2IV…`, rooms `01`–`40`, `SA`, `SB`, `L-1 BIO`, `L-4 ING`, `D-1`, `AH`) are the **final product** of that process. In CECyT, as in FI, teacher names are PII and are not transcribed into this repository.

### I.3 Other institutions: systems, PDFs, and one documented tool

| Institution | What was verified | Documented tool |
|---|---|---|
| **UNAM Facultad de Medicina** | "RELACIÓN DE GRUPOS" (2017): `BLOQUE HORARIO`, `GRUPO`, `CLAVE`, `ASIGNATURA`, **`CUPO = 40`** in the 60 extracted rows; no day, room, or teacher ([V26], fragment in `data/real/unam_fm_cupo_grupos_2017.csv`) | **PDF** output; authorship **not publicly documented** |
| **UNAM FI · Posgrado** | "Horarios del programa de Posgrado" (Plan 4108, stamp 9/1/26): `¿Cupo? Si hay cupo` (boolean indicator by blue/red color), `Horario` (day+range), `Salón`, `Profesor`; many rooms are `COMÚN ACUERDO` or empty ([V27]) | **PDF**; internal authorship **not publicly documented** |
| **UDG · SIIAU** | Portal with course, program, and academic-offer catalog ([V25]); *Teacher schedule* screen by code and school cycle ([V22]) | **SIIAU / SIIAU Escolar** (public query). **Who builds the grid and with what tool: not publicly documented** |
| **UABC · FIAD (Ensenada)** | *Horarios 2027-1* page by program, plus an explicit **"Horarios de salones"** link ([V9]) that opens an instance hosted at **`fiad.edupage.org/timetable/`**, with footer *"Powered by aSc EduPage"* and a link to *aSc Timetables* ([V10]) | **aSc EduPage / aSc TimeTables** (the only case of timetable software with public institutional evidence in this investigation). *Caveat:* the instance keeps default template contact data ("La dirección de su escuela va aquí"), so the public aSc deployment is verified, **not** the full scope of administrative use |
| **UAEMEX · UAEM Temascaltepec** | *Horario de clases 2024-A* for Accounting: one page per **room** (`AULA: 11`, `10`, `09`, `12`), Monday–Friday grid with 2-hour blocks and, at the bottom, table **`NOMBRE DEL PROFESOR / MATERIA / HORAS / TOTAL`** (28, 30, 32, 24 h) ([V8]) | **PDF**; the artifact itself reveals the logic: room is filled first, then teacher load is balanced. Authorship **not publicly documented** |
| **BUAP** | The *Programación Académica* page of the Higher Education Directorate was verified ([V4]) and the *Horario Dinámico* period selector was found in the search index, but the programming PDF and self-service page **could not be opened** (504, see final section) | **Not publicly documented** with read content |

> **Note on Excel:** the Mexican aSc distributor ([V12]) sells precisely against that practice —*"Stop making timetables in Excel and create school timetables without errors"*, *"There are always errors or teacher overlaps"*, *"One change ruins all the work"*— and the regional distributor ([V13]) offers export to Microsoft Excel. This is evidence that **Excel is the common market starting point**, but **no consulted public institution states "we build the timetable in Excel"**: the institutional authoring tool is **not publicly documented** except for the UABC/aSc case.

---

## Act II · High school: two shifts, blocks, and quotas that run out

### II.1 ENP and CCH (UNAM): staggered re-enrollment, prerequisites, and balance

ENP 9 "Pedro de Alba" ([V5]) documents the mechanism precisely:

- Pre-enrollment access is staggered: "The pre-enrollment system will allow you to register **only at the day and time indicated in your diagnostic**"; students are asked to "**plan your group options**" on a sheet because selection "is subject to available quota (art. 34 RGI)".
- "**Group assignment is done by computer** and based on request demand"; the system seeks "a balanced number of students in all groups" and academic-performance balance "in order to support measures indicated by **civil protection**." **Group-change requests are not accepted.**
- **Prerequisites:** if the previous course was not passed (e.g., Mathematics IV), "the system will not assign enrollment to the next course" (Mathematics V).
- **Electives and language:** 1 or 2 electives depending on interest area (Areas 1–2: one; Areas 3–4: two); changing language or enrolling it in another group is possible only "**as long as schedules are compatible**".

At CCH, the *2026-2027 school cycle calendar* was **approved by the Technical Council on 2026-04-28** ([V6]), and CCH Naucalpan publishes *Schedules and rooms for Specialized Technical Studies* 2027-1 with `ESTUDIO TÉCNICO`, `GRUPO`, `LUNES`–`VIERNES`, and `SALÓN` (`ACC "Z"`, `S24b "H"`, `Edif "I" Lab. de Opc. Técnicas`, `Bcc"Z" Centro de Computo`) ([V29]). **Who internally builds those CCH grids: not publicly documented**; what is verifiable is calendar approval by the Technical Council and schedule publication by campus.

### II.2 CECyTE, CONALEP, and state public high schools

| Institution | Verified finding | Timetable implication |
|---|---|---|
| **CECyTE Guanajuato** | Official *HORARIO DE CLASES* site: "DOWNLOAD THE SCHEDULE OF THE GROUP YOU BELONG TO" + **"CAMPUS MAP"** ([V19]) | The offer is published **by group** and accompanied by a building map: moving a student to another room requires being able to walk between blocks |
| **CECyTEM (Edomex)** | Existence of *Sistema de Control Escolar WEB (DEO Rev. 587)* and *Reinscripción* page was confirmed only by indexed snippet; both URLs returned **521 / 504** when opened (final section) | **Unread content is not transcribed**; school-control tool **not verified** |
| **CONALEP · Coyoacán** | 2026-2027 schedules by **semester and shift** (morning/afternoon PDFs for first, third, and fifth semesters) ([V16]); the 1st-semester morning PDF ([V17]) includes `CCT`, `TURNO`, `GRUPO`, `MATERIA`, `SIGLEMA`, `HRS`, `LUN`–`VIE` hour columns, `PROFESOR`, and a header with *Technical Training Project Head*, *Director*, and *Academic Coordinator* | One document mixes **group, subject, teacher, and workday**; labels **`VACANTE 6 / 10 / 16 / 17 / 19`** show published staffing gaps |
| **CONALEP · Magdalena Contreras** | *Special procedures calendar 125-26* ([V18]): "**ALL READMISSIONS AND CAMPUS CHANGES ARE ENROLLED IN THE AFTERNOON SHIFT (NO EXCEPTION)**"; "SHIFT CHANGES ARE SUBJECT TO SPACE AVAILABILITY"; signatures of *School Services Project Head*, *Technical Training Project Head*, and *Director* | **Shift is a capacity variable** decided by the school, not only a student preference; approval is a three-signature chain |
| **EPO 87 (Edomex)** | Two different CCT codes for morning and afternoon; entry/exit times **7:00–14:00** and **14:00–20:10** (Tuesday marks 13:10) ([V15]) | Shift-to-shift transition **with no visible margin** in the published table; any replacement or cleaning must be negotiated outside that clock |
| **EPO 34 and EPO anexa a la Normal de Cuautitlán Izcalli** | Already recorded in `real-cases.md` (F6, F7): shift-specific codes and management/teaching teams "in both shifts"; **site returned 521**, only indexed snippet | Two shifts with separate teams; **nothing additional is inferred** |

### II.3 Technical council, tutoring, teacher load, and union: what is and is not documented

- **Technical council:** documented as the authority that **approves the school calendar** at CCH ([V6]) and, in middle schools, as a consultative body chaired by the principal (Agreement 98, [V20]). For **CECyTE/CONALEP/state EPOs, no public document was found describing whether the Technical Council participates in weekly timetable construction**: **not publicly documented**.
- **Tutoring:** ENP 9 refers language review to the *group secretary* and CCH has a *Learning strategies tutorial* ([V6, link]), but **assignment of tutoring hours inside the grid is not publicly documented** in consulted sources. No teacher-availability form was verified either: CONALEP URLs attempted returned **403 / 404** ([data/real/fuentes_capacidad.md]).
- **Teacher load and union:** published PDFs let us *see the result* of load (UAEMEX `HORAS / TOTAL` table [V8]; CONALEP `HRS` and `VACANTE` [V17]; `TIT`/`AUX` in CECyT 7 [V24]). In SEP labor framework, the *Reglamento de las Condiciones Generales de Trabajo del Personal de la SEP* ([V21], 1946 text reprinted by a technological institute) states that the Secretariat handles collective matters with the **Sindicato de Trabajadores de la Educación** (art. 2), that each unit's workday is specified **"after hearing the Union's opinion"** (art. 33), and, in its internal regulation for technological-institute teachers, that teachers have the right to "keep the work schedule assigned to them" and must not "modify class schedules, except with authorization from authorities." **This is a historical labor framework, not a high-school timetabling manual**: how a local union section negotiates load or shift changes at a specific campus today is **not publicly documented** in this investigation.

---

## Act III · Middle school: the vice principal formulates the timetable

### III.1 The actor nobody names in the headlines: the vice principal

SEP **Agreement 98**, *establishing the organization and operation of secondary schools* (DOF 1982-12-07; full text read in [V20]), answers "who builds the timetable?" with surprising clarity:

> **Article 21, section XII** — It corresponds to the **vice principal**: *"To formulate schedules for the development of all school activities, in accordance with the provisions issued by educational authorities."*

It is surrounded by a precise role structure:

| Article | What it establishes | Timetable connection |
|---|---|---|
| Art. 4 | Day schools for adolescents operate in **morning and afternoon shifts**; also worker and private incorporated schools | Two shifts as planning unit |
| Arts. 12 and 17 | **One principal and one vice principal per shift** (unless otherwise ordered) | Each shift has its own formulation lead |
| Art. 19 | Principal "plans, organizes, directs, and evaluates" and **chairs the School Technical Council** | Final authority and convener |
| Art. 21 V, XII | Vice principal: oversees school-control documentation and **formulates schedules for all activities** | The person who builds the grid |
| Art. 15 and 19 XVIII | SEP appoints and assigns staff according to General Labor Conditions Regulation and **Escalafón Regulation**; principal proposes appointments/removals | The teacher is **not a free optimizer variable**: they arrive by assignment and seniority rules |
| Arts. 31–38 | **School Technical Council**: principal (chair), elected secretary, vice principals, **one local class head per area or subject**, counselor, and student/cooperative/parent representatives; ordinary sessions at the end of each evaluation period; **"under no circumstances shall they cause suspension of classes"** | CTE is an **event that blocks time slots without freeing rooms**; local heads are the subject-level link |
| Arts. 39–43 | **Local academies** by specialty or area, chaired by local head, for technical-pedagogical matters | Vertical subject coordination |
| Arts. 24 and 66 | Teachers with school-service hours follow Dirección General de Educación Secundaria rules; campus manages **staffing and payroll records** | Teacher load as administrative record |

*Validity caveat:* [V20] is a **1982** agreement still hosted by state authorities and is the rule that most clearly describes internal organization; current daily operation coexists with later curriculum agreements (2022 Study Plan, USICAMM) that **could not be fully read** (501/504/521 in final section). Therefore no weekly-hour figures by subject are cited: **no currently valid official weekly-distribution table with read content was verified**.

### III.2 Substitutions and software: the public-evidence boundary

- **Substitutions:** no current public SEP procedure was found detailing how a daily teacher absence is covered in middle school and how reassignment is revalidated to avoid overlap. The General Labor Conditions Regulation ([V21]) governs leaves, absences, and staff workdays, **not same-day timetable reassignment**. The only substitution flow verified with read content is the **commercial** aSc flow ([V13], [V11]): "aSc Substitution will advise the best cover teacher, but you are free to choose your own candidate" and reflects changes in records and calendars. **This is not evidence of use in Mexican public middle schools.**
- **Software used by SEP middle schools: not publicly documented.** No mention of UNTIS, aSc, FET, or another automatic generator appears in consulted official sources. Searches about UNTIS returned Chile/Latin America distributors, and FET returned the free-software project on SourceForge — **none with a verifiable Mexican client**. The only verifiable evidence in Mexico is: (i) UABC FIAD uses **aSc EduPage** at higher-education level ([V10]), (ii) there is **aSc resale and training in Spanish with a Mexican phone number** ([V12], [V13]), and (iii) the market describes the usual practice as "making timetables in Excel" ([V12], commercial claim). **No claim is made that SEP or public middle schools use aSc, UNTIS, or FET.**

---

## Conflict: what breaks in real life

Putting the three acts together makes the conflict concrete. This is what breaks, with evidence:

| # | What breaks | Verified public evidence | Real cost |
|---|---|---|---|
| 1 | **Overlap validation in late changes** | UNAM FI: "possible overlaps are not validated... student responsibility" ([V1]); Guide 2027-1 recommends checking the day before ([V3]) | Student discovers clash after enrollment, with no automatic drop and no move to a full group |
| 2 | **Offer vs. real demand** | UNAM FI survey "to adjust the offering" + "courses with no seats" query → expand quotas or open groups ([V3]); ESIQIE "60 minutes" and department-controlled "occupancy" ([V7]); ENP "balance student number and performance" for civil protection ([V5]) | A badly sized group fills in minutes or stays underused; fixing it means opening/closing groups, not just moving cells |
| 3 | **Theory–lab and cross-system consistency** | ESIQIE SAES + LABSYS, same group with no exception ([V7]); UNAM FI labs `L` (same group) and `L+` (code = theory + 5000) ([V3]); CECyT 7 TIT/AUX ([V24]); (in repo, `unam_fi_2027_1.csv` shows `codigo,asignatura,grupo,dia,bloque,aula,docente` with no quota or availability) | A timetable is not one table: it is a **family of views** that must match |
| 4 | **Shift transition and cleaning** | EPO 87: morning ends 14:00 and afternoon starts 14:00 ([V15]); CECyT 7: 07:00–14:00 and 14:00–22:00 ([V24]); CECyT 6 uses rooms `L-*`, `SA/SB`, `D-1`, `AH` on the same day ([V28]) | With no buffer, there is no time for cleaning or replacement margin |
| 5 | **Unfilled teacher positions** | CONALEP Coyoacán publishes `VACANTE 6/10/16/17/19` ([V17]); UNAM FI includes "teacher to be assigned" and `SIN/LAB/CUB` rooms ([V3]); UAEMEX balances `HORAS / TOTAL` per teacher ([V8]) | A "valid" timetable on paper can be **unexecutable** if no one teaches the class or the room is not identifiable |
| 6 | **Coherence across published views** | SIIAU offer + *Teacher schedule* by code and cycle ([V22], [V25]); UABC schedules by program + *Room schedules* ([V9], [V10]); UAEMEX room schedule + teacher load ([V8]) | A patch in one view makes others stale |
| 7 | **Calendar events that do not free the campus** | CCH: Technical Council approves 2026-2027 calendar ([V6]); Agreement 98 art. 36: CTE sessions **"shall under no circumstances cause suspension of classes"** ([V20]) | Events are not "free days": they are **blocked slots** with students present |

---

## What No-Clash Schedules contributes

Our model does not try to replace any of these institutions; it targets **the layer they all share and none validate together**: deciding `(day, block, room)` for each session while guaranteeing 30 hard rules and exploring measurable trade-offs. In the base run (`data/results.json`, seed 42, synthetic instance with 26 groups, 61 sessions, 14 teachers, 11 rooms, 220 students, 5 events): **485 violations** in the handcrafted baseline → **0 violations** in the best solution, with **42 non-dominated solutions**.

### Mapping to hard rules H01–H30

| Family (`docs/problem.md`) | Rules | Real pain covered (source) |
|---|---|---|
| **A · Catalog integrity** | **H01, H19, H20, H21, H22** | ENP prerequisites and FI enrollment requirements ([V5], [V3]); "complete group and same shift" ESIQIE ([V7]); max quota authorized by division and minimum 10 in FI CTP ([V35]) |
| **B · No overlaps** | **H02 (room), H03 (teacher), H04 (group), H14 (student)** | UNAM FI unvalidated overlap ([V1]); ESIQIE "no overlap and no over-quota" ([V7]); compatible schedules for language/electives in ENP ([V5]) |
| **C · Room, capacity, and equipment** | **H05, H06, H07, H16, H23, H27, H30** | FM `CUPO = 40` ([V26]) vs. missing room capacity; FI `L`/`L+` labs ([V3]) and CECyT 6 `L-*` ([V28]); CCH Naucalpan `Lab. de Opc. Técnicas` and `Centro de Computo` ([V29]); ENP civil protection ([V5]); official DGB RVOE schema `Room number | Capacity | m²` ([V33]) |
| **D · Time and workdays** | **H11, H15, H18, H24, H25, H26, H28** | UAEMEX 2-hour blocks ([V8]); Agreement 98 morning/afternoon shifts ([V20]); CONALEP lunch/break and workday ([V17]); `: TURNS` and block 4 in the model |
| **E · Teachers** | **H08, H09, H13, H22** | UAEMEX `HORAS / TOTAL` per teacher ([V8]); CONALEP/CECyT 7 `VACANTE` and `TIT`/`AUX` ([V17], [V24]); teacher availability **not public** (403/404 on CONALEP forms) |
| **F · Calendar, transition, and buffer** | **H10, H12, H17, H29** | EPO 87 14:00 → 14:00 ([V15]); calendars approved by Technical Council and CTE with no class suspension ([V6], [V20]); CECyTEG campus map ([V19]) and `Croquis_FI.pdf` ([V34]) for building distances |

The **6 conflicting objectives (O1–O6)** translate trade-offs that actors already negotiate manually: `huecos_alumno` (O1) ↔ `preferencias_docente` (O2); `traslados` (O3) ↔ `eficiencia_salas` (O5); and especially `eficiencia_salas` ↔ `fragilidad` (O6), which matches the tension between "fill every room" and "leave a backup room for last-minute changes" at UNAM FI.

### Mapping to the reusable kit

**Implementation note:** this mapping uses the real repository modules (`noclash/kit/`, `validator.py`, `domain.py`) and the data a school would need to export.

| Reusable piece (current module) | What it takes from real processes | For which institution / level |
|---|---|---|
| `domain.py` (`SchoolInstance`, `SchoolEvent`, `TURNS`, `Meeting`) | Two shifts and entry/exit times ([V15], [V20], [V24]); events approved by Technical Council ([V6], [V20]) | Two-shift high/middle schools; universities with blocks |
| `real_ingest.py` + `real_audit.py` | PDFs with `group, day, block, room, teacher, quota` ([V1], [V3], [V8], [V17], [V26], [V27], [V28], [V29]) — **never mixing institutions** | Public-data bridge, with `DOC-###` anonymization |
| `validator.py` (`HARD_RULES`, `validate()`) | UNAM FI overlaps, ENP/ESIQIE quota, SAES/LABSYS lab linkage, EPO 87 shift buffer | All three levels |
| `demand_ml.py` (LightGBM with temporal split + fallback) | FI pre-course survey ([V3]) and ESIQIE dynamic quota/occupancy ([V7]) as demand signals **if a campus shared them** | Universities and high schools with history |
| `optimizer.py` (CP-SAT → LNS → NSGA-III/SMS-EMOA) | Alternative generation (`several schedule proposals` from ESIQIE [V7]) with hard feasibility gate | All three levels |
| `objectives.py` (O1–O6) | Gaps, building walks (maps [V19], [V34]), teacher load ([V8]), and backup for disruptions ([V1]) | All three levels |
| `contingency.py` | Last-minute changes ([V1], [V3]), lab-section change by School Management ([V7]), opening groups when no seats ([V3]) | Universities and high schools |
| `explainer.py`, `pipeline.py`, `app.py`, `build_site.py` | Decision traceability and auditable evidence against calls and PDFs | Portfolio / demo |

---

## What it cannot replace yet

Clarity is the differentiator. Based on verified evidence, **No-Clash Schedules cannot replace**:

1. **Academic and collegiate authority.** FI Divisions ([V1], [V3]), IPN academic departments ([V7]), CONALEP Technical Training Project Head and Director ([V17], [V18]), and the middle-school principal and Technical Council ([V20]) make normative decisions, rulings, and approvals. Our model **proposes and audits**; it does not sign.
2. **Offer, quota, and hiring decisions.** Expanding quotas, opening a group, closing it due to low enrollment, or filling a `VACANTE 17` ([V3], [V17]) are budget/labor decisions (seniority/assignment, Union: [V20], [V21]) outside `SchoolInstance`.
3. **Enrollment, appointments, and cross-cutting systems.** It does not replace SIAE, SAES, LABSYS, DEO, SIIAU, or payment/document validation ([V3], [V7], [V22], [V25]); it does not assign students to groups or determine official prerequisites ([V5]).
4. **Daily substitutions and real-time notices.** Last-minute changes and cover assignments need a notification channel, attendance record, and shift responsible; today school staff handles that (and, where purchased, aSc *Substitution* [V13], [V11]).
5. **Running with real campus data today.** As [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md) shows, **there is no public source** that provides, for the same campus: real enrollment per group, **teaching-classroom** capacity, teacher availability, and equipment. Verified capacities are for auditoriums/rental spaces ([V30]–[V32]) and the RVOE form ([V33]) is an **empty template**. Without those data, a real `SchoolInstance` cannot be built without inventing fields.
6. **Multi-channel publication and user experience.** aSc EduPage ([V10], [V13]) offers web/mobile publishing, class book, and room booking; our static site is a portfolio demo, not a school service.
7. **Annual calendar, exams, payments, transport, or payroll** (explicit scope in `docs/problem.md`, section 3).

### Three actionable findings for the project

1. **Model the publication-wave calendar, not only the weekly block grid.** UNAM FI publishes groups on July 1, rooms on August 15, and allows changes on Aug 21/24 ([V3]); ESIQIE opens a "courses with no seats" query that leads to quota expansion or new groups ([V3], [V7]). Adding a **publication-cutoff** `SchoolEvent` and a contingency action "open group / expand quota" with evidence of who authorizes it would close the gap between "valid timetable" and "enrollable timetable."
2. **Treat "teacher not assigned" as a first-class contingency.** `VACANTE 6/10/16/17/19` at CONALEP ([V17]) and "teacher to be assigned" at FI ([V3]) mean H03/H09/H22 are checked against a teacher that may not exist yet. An explicit teacher-vacancy state and a teacher-fragility metric in O6 would make the model honest about the most visible pain in real PDFs.
3. **Export the views coordination already uses and make the shift buffer configurable.** UAEMEX publishes *room schedule* + *teacher load* ([V8]); SIIAU *teacher schedule* + *offer* ([V22], [V25]); UABC *program* + *rooms* ([V9], [V10]). A "schedule by room" and "teacher load" exporter, together with a parameterized `H12` (because EPO 87 publishes 14:00→14:00 [V15]), would allow comparing our result against real documentation **without asking the school to change its format**.

---

## Actor × decision × tool × verified source

| Actor | Decision made | Tool (evidence) | Verified source |
|---|---|---|---|
| **UNAM FI students** | Complete course-enrollment survey (to size offer); choose groups in their enrollment turn | Enrollment System via `ssa.ingenieria.unam.mx` / SIAE | [V3] (200), [V1] (200) |
| **Academic Divisions · UNAM FI** | Program groups, adjust schedules "at any time," analyze no-seat cases to expand quotas or open groups, handle room/teacher clarifications | `ssa.ingenieria.unam.mx` (query), advisor directory; **authoring tool: not publicly documented** | [V1] (200), [V2] (200), [V3] (200) |
| **Secretaría de Servicios Académicos / CAE · UNAM FI** | Publishes groups/schedules, assigned rooms, calendar, and guidelines; calculates enrollment number and turn | SSA portal, School Guide PDF; **grid authoring: not publicly documented** | [V3] (200), [V35] (200) |
| **Secretaría de Servicios Escolares · UNAM FM** | Publishes group list with numeric `CUPO` by time block | PDF (`GrupoAsignHoraFecha.pdf`, 2017); **authoring: not publicly documented** | [V26] (200) |
| **Coordination / Systems · UNAM FI Posgrado** | Publishes schedules with boolean quota indicator, room, and teacher | PDF (`Horarios.pdf`, 2026II); **authoring: not publicly documented** | [V27] (200) |
| **Academic departments · IPN ESIQIE** | Define "occupancy" of learning units and labs | SAES + LABSYS (enrollment); call PDF; **internal authoring: not publicly documented** | [V7] (200), [V23] (200) |
| **Departamento de Gestión Escolar · IPN ESIQIE** | Generates appointments by progress/GPA, validates load, and **may modify lab section** of same group | SAES + LABSYS, call PDF | [V7] (200), [V23] (200) |
| **School Management · IPN CECyT 6 and 7** | Publishes group schedules for two shifts with room, teacher, TIT/AUX, and blocks | Period PDFs (`horarios-2026-1.pdf`, `grupo-completo-vespertino.pdf`) | [V24] (200), [V28] (200) |
| **Servicios Escolares · UDG** | Publishes academic offer and teacher-schedule query by code and cycle | **SIIAU / SIIAU Escolar** (`siphora.pcodigo`); **who builds the grid: not publicly documented** | [V22] (200), [V25] (200) |
| **Horario Coordination · UABC FIAD** | Publishes schedules by program and "Room schedules" | **aSc EduPage / aSc TimeTables** (`fiad.edupage.org/timetable/`), program PDFs | [V9] (200), [V10] (200) |
| **Dirección / Secretaría Académica · UAEM Temascaltepec** | Publishes room schedule and teacher-hour balance | PDF (`HORARIO_DE_CLASES_2024_salones_1.pdf`); **authoring: not publicly documented** | [V8] (200) |
| **Dirección de Educación Superior · BUAP** | Academic programming (only the portal linking the PDF was verified) | Portal `des.buap.mx`; PDF **not verifiable (504)** → **not publicly documented** | [V4] (200); PDF 504 in final section |
| **Secretaries / Group Coordination · UNAM ENP 9** | Diagnostic-staggered pre-enrollment; balanced computerized assignment; prerequisites, languages, and electives | `escolaresp9.enp.unam.mx` + guide PDF; **internal generation rules: not publicly documented** | [V5] (200) |
| **Technical Council · UNAM CCH** | Approves 2026-2027 school-cycle calendar | CCH Gazette PDF; **campus grid authoring: not publicly documented** | [V6] (200), [V29] (200) |
| **CECyTE campuses (Guanajuato)** | Publish group schedules and campus map | Institutional Google Sites + Drive folders | [V19] (200) |
| **Technical Training Project Head / Academic Coordination / Director · CONALEP Coyoacán** | Publish schedules by semester and shift with hours, teachers, and **vacancies** | Semester/shift PDFs | [V16] (200), [V17] (200) |
| **School Services + Technical Training + Director · CONALEP Magdalena Contreras** | Assign **afternoon shift** to readmissions/campus changes; make shift changes subject to space | Special procedures calendar PDF (chain of preparation and authorization) | [V18] (200) |
| **Shift Director · EPO 87 (Edomex)** | Sets morning and afternoon entry/exit times with different CCT codes | Public campus page | [V15] (200) |
| **Principal · SEP middle school** | Highest authority; chairs School Technical Council; proposes appointments | Agreement 98; **tool: not publicly documented** | [V20] (200) |
| **Vice principal per shift · SEP middle school** | **Formulates schedules for all school activities** and oversees school control | Agreement 98 art. 21 XII; **tool: not publicly documented** | [V20] (200) |
| **Local class heads / Local academies · SEP middle school** | Technical-pedagogical coordination by area or subject; CTE members | Agreement 98 arts. 32, 39–43; **tool: not publicly documented** | [V20] (200) |
| **SEP + Sindicato de Trabajadores de la Educación** | Appointment and assignment by seniority rules; workdays "after hearing the Union's opinion" | Reglamento de las Condiciones Generales de Trabajo del Personal de la SEP (historical labor framework); **impact on weekly timetable: not publicly documented** | [V20] (200), [V21] (200) |
| **School staff / aSc (where adopted)** | Substitutions, room booking, and notices | **aSc Substitution / EduPage** (commercial product evidence, not evidence of adoption in Mexican public middle schools) | [V14] (200), [V12] (200), [V13] (200) |

---

## Tools: public evidence vs. "not publicly documented"

| Tool | Verifiable verdict | Source |
|---|---|---|
| **aSc TimeTables / aSc EduPage** | **Institutional evidence exists in Mexico (higher education):** UABC FIAD links `fiad.edupage.org/timetable/` with footer "Powered by aSc EduPage". There is also a Mexican distributor and reseller demo. **No use verified in middle schools or ENP/CONALEP.** | [V9], [V10], [V11], [V12], [V13], [V14] |
| **SIIAU / SIIAU Escolar** | **Yes, as a public query system** for academic offer and "Teacher schedule" by code and cycle at UDG. **Its internal scheduling engine: not publicly documented.** | [V22], [V25] |
| **SAES + LABSYS** | **Yes, enrollment platforms** at ESIQIE (theory and shared labs). They are not timetable generators. | [V7], [V23] |
| **DEO (Control Escolar WEB, CECyTEM)** | **Indexed snippet only** (`DEO Rev. 587`); URL returned 504 → **not verified**. | 504 in final section |
| **Excel** | **Not publicly documented as an institutional authoring tool.** A Mexican aSc reseller uses it as a market counterexample (*"Stop making timetables in Excel"*) and another documents export to Excel. | [V12], [V13] |
| **UNTIS** | **No evidence of adoption in a Mexican institution**; public results correspond to Chile/Latin America distributors. | focused search; no institutional MX source |
| **FET (Free Timetabling Software)** | **No evidence of adoption in a Mexican institution**; only the free-software project (SourceForge / Microsoft Store). | focused search; no institutional MX source |
| **PDF / web pages as publication artifact** | **Yes, dominant across verified sources**: UNAM FI/FM/Posgrado, IPN CECyT 6/7, UAEMEX, CONALEP, CCH Naucalpan, CECyTEG, EPO 87. | [V1], [V3], [V5], [V8], [V15]–[V19], [V24], [V26]–[V29] |

---

## Unverifiable sources (HTTP codes)

These URLs were attempted with `web_fetch` and **no content was extracted**; therefore **no fragments are transcribed from them** and they are not used to claim figures or processes.

| Exact URL | HTTP | Reason / scope |
|---|---|---|
| `https://des.buap.mx/sites/default/files/Programaci%C3%B3n%20Acad%C3%A9mica.pdf` | **504** | Timeout; BUAP academic-programming document could not be read |
| `https://secreacademica.cs.buap.mx/horarios/Primavera2025/PA_PRIMAVERA_2025_CUATRIMESTRAL.pdf` | **504** | Timeout |
| `http://escolares.prepa2.unam.mx/AsuntosEscolares/doc/GUIA_REINSCRIPCION_2026-2027.pdf` | **504** | Timeout; content not cited, only search result seen |
| `http://enp3.unam.mx/paginaprincipal/reinscripcion.html` | **504** | Timeout |
| `https://cecytem.edomex.gob.mx/reinscripcion` | **521** | Site unavailable; *Reinscripción* snippet remains unverified |
| `https://cecytem.mx/deo/gui/LogIn.jsp` | **504** | Timeout; DEO system content not confirmed |
| `https://www.aefcm.gob.mx/convivencia/conoce_marco/archivos/acuerdo98.pdf` | **504** | Timeout (full copy [V20] was used instead) |
| `https://www.seg.gob.mx/unidad_de_transparencia/wp-content/uploads/sites/18/2025/04/Acuerdo-98-org-fun-Escs-Educacion-Secundaria.pdf` | **504** | Timeout |
| `http://transparencia.setab.gob.mx/subsecretariadeeducacionbasica/Despacho/acuerdo98_sec_fed.pdf` | **504** | Timeout |
| `https://sites.google.com/site/normatividadsep/acuerdo-98` | **504** | Timeout |
| `https://www.coahuilatransparente.gob.mx/acuerdos/documentos_acuerdos/acuerdo98.pdf` | **504** | Timeout |
| `https://dof.gob.mx/nota_detalle.php?codigo=5661846&fecha=19/08/2022` | **521** | Unavailable; Agreement 592 teaching hours not verified |
| `https://educacionbasica.sep.gob.mx/wp-content/uploads/2023/01/Anexo-Secundaria-FINAL.pdf` | **504** | Timeout; workday-organization table not cited |
| `https://educacionbasica.sep.gob.mx/segunda-sesion-ordinaria/` | **521** | Unavailable |
| `http://www.seiem.edu.mx/web/sites/seiem.gob.mx/pdf/CARGA%20HORARIA%20SECUNDARIA%202022%20PDF%20.pdf` | **504** | Timeout; subject weekly-load table not transcribed |
| `https://usicamm.sep.gob.mx/usicamm_dsk08/2026-2027/compilacion/EB/Acuerdo_PromocionHrsAdc_EB.pdf` | **504** | Timeout; current additional-hours rules not verified |
| `https://www.gob.mx/cms/uploads/attachment/file/570784/Educacion_Secundaria.pdf` | **504** | Timeout |
| `https://www.planeacion.sep.gob.mx/Doc/CalendarioEscolar/calendario_escolar_2026_2027.pdf` | **501** | Method not implemented by server |
| `http://transparencia.sepen.gob.mx/1/manuales/SEPEN_MANUAL_34_20170908.pdf` | **504** | Timeout; *Manual de Organización de la Escuela de Educación Secundaria* not read |

**Already recorded as unverifiable in [`docs/real-cases.md`](real-cases.md) and [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md)** (not retried in this session, their codes are kept): ENP 8 Prepa 8 PDF (**504**), EPO 34 (**521**), EPO anexa a la Normal de Cuautitlán Izcalli (**521**), `consulta.siiau.udg.mx` (**504**), SIGED SEP (`escuelas.html`, `estadistica_educativa.html`, `sigedqa`: **521**), `webserver1.siiaa.siu.buap.mx` (**504**), CONALEP availability forms (**403** and **404**), `principales_cifras_2024_2025.pdf` (**504**).

---

## Verified-source index (HTTP 200, read content)

**Read in this investigation (22):**

| ID | Document | URL |
|---|---|---|
| [V1] | UNAM FI · SSA, *Horarios de Asignaturas* | `https://www.ssa.ingenieria.unam.mx/horarios.html` |
| [V2] | UNAM FI · SSA, *Programación CTP intersemestral 2027-1* | `https://www.ssa.ingenieria.unam.mx/programacion_ctp.html` |
| [V3] | UNAM FI · SSA, *Guía Escolar 2027-1* (updated 2026-09-04) | `https://escolar.ingenieria.unam.mx/_adicionales/escolar/Guia_2027-1%20(ACTUALIZACION%20POR%20ACUERDO%20DE%20CONSEJO%20TECNICO).pdf` |
| [V4] | BUAP · DES, *Programación Académica* (portal linking PDF) | `https://des.buap.mx/?q=pdf/programaci%C3%B3n-acad%C3%A9mica` |
| [V5] | UNAM · ENP 9 "Pedro de Alba", *Reinscripciones 2025-2026* | `https://www.prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf` |
| [V6] | UNAM · CCH, *Calendario escolar 2026-2027* (Gazette) | `https://gaceta.cch.unam.mx/sites/default/files/2026-05/calendario-cch-2026-2027-gaceta.pdf` |
| [V7] | IPN · ESIQIE, *Convocatoria de reinscripciones 2026-2* | `https://www.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-2/convocatoria-26-2.pdf` |
| [V8] | UAEM · UAEM Temascaltepec, *Horario de clases 2024-A (salones)* | `https://cutemascaltepec.uaemex.mx/images/HORARIOS2024-A/HORARIO_DE_CLASES_2024_salones_1.pdf` |
| [V9] | UABC · FIAD, *Horarios 2027-1* | `https://fiad.ens.uabc.mx/horarios/index.php` |
| [V10] | UABC · FIAD, *Horarios de salones* (aSc EduPage) | `https://fiad.edupage.org/timetable/` |
| [V11] | Mexican aSc distributor, *aSc TimeTables* | `https://software.com.mx/produto/asc-timetables/` |
| [V12] | *aSc Horarios* (MX reseller, Excel-counterexample message) | `https://aschorarios.com/` |
| [V13] | aSc Applied Software Consultants, *Home page (es)* | `https://www.asctimetables.com/timetables_es.html` |
| [V14] | Reseller demo (`horariosmexico.edupage.org` → `aschorarios.edupage.org`) | `https://aschorarios.edupage.org/timetable/` |
| [V15] | EPO No. 87 (Edomex), *Horarios de entrada y salida* | `https://epoem87.wixsite.com/prepa87/horarios-de-entrada-y-salida` |
| [V16] | CONALEP CDMX · Coyoacán, *Horarios de clase 2026-2027* | `https://cdmx.conalep.edu.mx/coyoacan/horarios` |
| [V17] | CONALEP CDMX · Coyoacán, *Horario 1.er semestre matutino 2027-1* | `https://cdmx.conalep.edu.mx/coyoacan/sites/default/files/2027-1/PRIMEROS/1-MAT.pdf` |
| [V18] | CONALEP CDMX · Magdalena Contreras, *Calendario de trámites especiales 125-26* | `https://cdmx.conalep.edu.mx/magdacon/sites/default/files/2025-07/CALENDARIO%20TRAMITES%20ESPECIALES%2012526.pdf` |
| [V19] | CECyTE Guanajuato, *Horario de clases* (by group + campus map) | `https://sites.google.com/cecyteg.edu.mx/horariodeclases/p%C3%A1gina-principal` |
| [V20] | SEP, *Acuerdo número 98* (organization and operation of secondary schools, DOF 1982) | `https://iebem.edu.mx/sites/iebem.edu.mx/files/ACUERDO%2098%20POR%20EL%20QUE%20SE%20ESTABLECE%20LA%20ORGANIZACION%20Y%20EL%20FUNCIONAMIENTO%20DE%20LAS%20ESCUELAS%20DE%20EDUCACION%20SECUNDARIA.pdf` |
| [V21] | SEP, *Reglamento de las Condiciones Generales de Trabajo del Personal de la SEP* (historical labor framework) | `https://itsanjuan.edu.mx/images/Docentes/reglamento_docentes_itsjr.pdf` |
| [V22] | UDG · SIIAU Escolar, *Horario del profesor* | `https://siiauescolar.siiau.udg.mx/wse/siphora.pcodigo` |

**Already verified in `real-cases.md` and `fuentes_capacidad.md` (13 additional, HTTP 200):**

| ID | Document | URL |
|---|---|---|
| [V23] | IPN · ESIQIE, *Convocatoria 2026-1* (CASOS F4) | `https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf` |
| [V24] | IPN · CECyT 7, *Horarios grupales 2026-1* (CASOS F5) | `https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf` |
| [V25] | UDG · SIIAU, portal (CASOS F8) | `https://siiau.udg.mx/` |
| [V26] | UNAM · FM, *Relación de grupos* 2017, `CUPO = 40` (M2 F1) | `https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf` |
| [V27] | UNAM · FI, *Horarios del programa de Posgrado* 2026II (M2 F2) | `https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf` |
| [V28] | IPN · CECyT 6, *Relación de horarios por grupo* 2025_2 (M2 F3) | `https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf` |
| [V29] | UNAM · CCH Naucalpan, *Horarios y salones ETES 2027-1* (M2 F4) | `https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf` |
| [V30] | UNAM · DGDC, *Renta de espacios* (M2 F5) | `https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf` |
| [V31] | UNAM · Facultad de Ciencias, *Auditorios y salas* (M2 F6) | `https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas` |
| [V32] | IPN · Difusión Cultural, *Nuestros Espacios* (M2 F7) | `https://www.ipn.mx/cultura/espacios/` |
| [V33] | SEP · DGB, *Anexo Instalaciones, Equipamiento y Material Didáctico* (RVOE 2025, empty template) (M2 F8) | `https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc` |
| [V34] | UNAM · FI SSA, *Ubicación Salones y Laboratorios* (`Croquis_FI.pdf`) (M2 F9) | `https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf` |
| [V35] | UNAM · FI CAE, *CTP intersemestral 2027-1* (M2 F10) | `https://escolar.ingenieria.unam.mx/ctp/` |

---

## Closing

In Mexico, a timetable is not born from an algorithm: it is born from **a survey, a call, a 60-minute appointment, an authorization signature, and a last-minute patch**. Excel and PDFs are only the visible surface of a process where real authority is distributed across divisions, project heads, academic departments, vice principals, and technical councils. Our model does not replace that structure; it offers something that is missing almost everywhere: **a validation gate that detects the 30 conflicts before publication and a feasible-alternatives front so the decision maker can choose with evidence**. Until a campus shares enrollment, room capacity, teacher availability, and equipment for the same place, that promise is demonstrated on synthetic data—and stating that plainly, without disguise, is part of the work.
