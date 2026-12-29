# Fuentes públicas mexicanas verificadas de capacidad, matrícula, disponibilidad y equipamiento

**Fecha de consulta:** 2026-12-29 · **Agente:** M2 · **Alcance:** punto 1 de la lista de mejoras (cerrar el puente a datos reales).

## Conclusión ejecutiva

No existe **una única fuente pública mexicana** que publique simultáneamente aforo/cupo de aulas, matrícula por grupo, disponibilidad docente y equipamiento, y mucho menos para un mismo plantel. Lo que sí se verificó con `web_fetch` (contenido leído, no solo snippets de búsqueda) fue:

1. **Cupo numérico por grupo** (40 alumnos por grupo) en un PDF público de la Facultad de Medicina de la UNAM (`HTTP 200`). Es el único documento con un valor numérico de cupo por grupo encontrado y verificable; de ahí se extrajo el fragmento real de 60 filas `unam_fm_cupo_grupos_2017.csv` / `.json`.
2. **Cupo booleano por grupo** (`¿Cupo? Si hay cupo`), junto con `Salón`, `Horario` y nombre de `Profesor`, en horarios de posgrado de la Facultad de Ingeniería de la UNAM (`HTTP 200`, 9/1/26). No publica el número de lugares.
3. **Aforo numérico y equipamiento** por espacio en fuentes institucionales de la UNAM (DGDC, Facultad de Ciencias) e IPN (Dirección de Difusión Cultural), `HTTP 200` — pero son **auditorios/salas de eventos o renta**, no aulas de docencia regular.
4. **Horarios por grupo con salón y docente** en IPN CECyT 6 (`HTTP 200`, 2025_2) y UNAM CCH Naucalpan (`HTTP 200`, 2027-1), sin cupo ni matrícula.
5. **Matrícula por grupo** y **disponibilidad docente**: no se encontró ninguna tabla pública verificable; las fichas de disponibilidad de CONALEP devolvieron `403`/`404`, SIGED SEP `521`, SIIAU UDG `504` y BUAP `504`.

**Honestidad:** `CUPO` no se ha confundido con matrícula ni con aforo de salón; no se infieren días de la semana, aforos, matrículas ni disponibilidades ausentes en la fuente. Tampoco se mezclan fragmentos de dependencias distintas como si fueran un mismo plantel: el CSV/JSON extraído pertenece **solo** a UNAM Facultad de Medicina.

---

## 1. Fuentes verificadas con `web_fetch` (2026-12-29)

| # | URL exacta | HTTP | Institución / documento | Campos realmente presentes | Campos ausentes / limitación |
|---|---|---|---|---|---|
| F1 | `https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf` | 200 | UNAM, Facultad de Medicina, Secretaría de Servicios Escolares — «RELACIÓN DE GRUPOS», fechas impresas 26/09/2017 y 27/09/2017 | `BLOQUE HORARIO` (1..11), `GRUPO`, `CLAVE`, `ASIGNATURA`, **`CUPO` (numérico, 40 en todo el documento)**, `Fecha` | Sin día de la semana, salón/aula, profesor, matrícula, equipo, turno ni disponibilidad. Documento de 2017, no vigencia 2026. |
| F2 | `https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf` | 200 | UNAM, Facultad de Ingeniería — «Horarios del programa de Posgrado» (Plan 4108), sello `9/1/26, 2:20 p.m.`, 16 páginas | `Entidad`, `Plan`, `Clave asig.`, `Grupo`, `Créditos`, **`¿Cupo? Si hay cupo`** (indicador booleano; «Los renglones en azul tienen cupo / en rojo no tienen cupo»), nombre de asignatura, `Horario` (día y rango), `Salón`, `Profesor` (nombres completos = PII) | No da el valor numérico de cupo ni matrícula; muchos `Salón: COMÚN ACUERDO` o vacío; sin disponibilidad docente ni equipamiento. Los nombres de profesor no se transcriben al repositorio. |
| F3 | `https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf` | 200 | IPN, CECyT 6 «Miguel Othón de Mendizábal» — «RELACIÓN DE HORARIOS POR GRUPO», ciclo 2025_2, sello `miércoles, 5 de febrero de 2025` (93 páginas) | `Profesor (es)` (nombres completos = PII), `Materia`, columnas `Lunes`–`Viernes` con rangos horarios, `Salón` (`01`..`40`, `SA`, `SB`, `L-1 BIO`, `L-4 ING`, `D-1`, `AH`), número de `GRUPO` (p. ej. `2201` / `2IV01`), `GRUPO: VESPERTINO` | Sin cupo, matrícula, disponibilidad docente ni lista de equipamiento (los códigos `L-*` sugieren laboratorio, pero **no** se infiere equipo a partir del nombre). |
| F4 | `https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf` | 200 | UNAM, CCH Naucalpan — «Horarios y salones para Estudios Técnicos Especializados», ciclo 2027-1 | `ESTUDIO TÉCNICO`, `GRUPO` (p. ej. `ARH-27-1-N`), `LUNES`–`VIERNES` con horas, `SALÓN` (`ACC "Z"`, `S24b "H"`, `Edif "I" Lab. de Opc. Técnicas`, `Bcc"Z" Centro de Computo`) | Sin cupo, matrícula, docente, disponibilidad ni equipamiento declarado. |
| F5 | `https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf` | 200 | UNAM, Dirección General de Difusión Cultural — «renta de espacios» | **Aforo numérico** (`CAPACIDAD 63 PERSONAS`, `25`, `232`, `110`, `60`, `50`, `40`, `25`, `25`, `12`, `250 de pie`), `METROS CUADRADOS`, **equipamiento** (`AUDIO 5.1 CANALES`, `PANTALLA DE RETROPROYECCIÓN`, `PANTALLA 80"`, `WI-FI`, `ILUMINACIÓN`, `PROYECCIÓN PANORÁMICA`, `AUDIO Y VIDEO`, `AIRE ACONDICIONADO`, `VIDEOPROYECCIÓN`) | Son 11 espacios de evento/renta (auditorios, foros, salas de maestría), **no aulas de docencia**; sin grupo, matrícula ni horarios de clase. |
| F6 | `https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas` | 200 | UNAM, Facultad de Ciencias — «Auditorios y salas» (Ciudad Universitaria) | **Aforo numérico por sala**: Auditorio Alberto Barajas Celis 420, Carlos Graef 190, Yelizcalli 169, Anfiteatro Alfredo Barrera 87, Aula Magna Leonila Vázquez 50, Salas Sotero Prieto 1/2/3 34 cada una; «aforo total de mil 33 personas»; `Ubicación` | Sin equipamiento, horarios, grupos, matrícula ni disponibilidad. Son auditorios/salas de actividades académicas y culturales, no aulas de grupos. |
| F7 | `https://www.ipn.mx/cultura/espacios/` | 200 | IPN, Dirección de Difusión Cultural — «Nuestros Espacios» | `Capacidad` (Auditorio «Ing. Alejo Peralta» 864 personas; Auditorio «Ing. Manuel Moreno Torres» 304; Salón Indien 48; Libropuerto «cupo de 20 a 30 personas»), `Dimensión` en m², equipamiento (`equipo profesional de audio e iluminación`, `red inalámbrica`, `tomas de corriente`), `horario de 9:00 a 15:00 y de 16:00 a 19:00, lunes a viernes` (atención de solicitudes) | Espacios culturales, no aulas; el horario indicado es de ventanilla, **no disponibilidad docente**. |
| F8 | `https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc` | 200 | SEP, Dirección General del Bachillerato — Anexo «Instalaciones, Equipamiento y Material Didáctico» para RVOE (DGB/DO/SSCE/DIRE/2025) | **Encabezados de formulario vacío**: `Número de aula | Capacidad | Dimensiones (m2 totales) | Tipo de ventilación | Tipo de iluminación`; tablas de `Laboratorio(s) o Taller(s)`, `Laboratorio de Informática` (software/hardware), `Material didáctico`, `Población estudiantil máxima`; reglas `m2/1.35` (aula), `m2/2.16` (laboratorio de ciencias), `m2/2.6` (laboratorio de informática) | **Plantilla sin datos reales de ningún plantel**: todas las celdas están vacías. Documenta el esquema oficial, no un dataset. |
| F9 | `https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf` | 200 | UNAM, Facultad de Ingeniería, SSA — «Ubicación Salones y Laboratorios» | Convención de códigos de salón (`NB103`, `B103`), listado de `Sala de Cómputo 1..4`, edificios, auditorios y laboratorios por división | Sin capacidad, aforo, equipamiento por aula ni horarios. |
| F10 | `https://escolar.ingenieria.unam.mx/ctp/` | 200 | UNAM, Facultad de Ingeniería, Coordinación de Administración Escolar — CTP intersemestral 2027-1 | Regla: «cupo máximo autorizado por las divisiones académicas»; «De manera general, el cupo mínimo es de 10 alumnos(as) registrados(as)»; vínculo a `programacion_ctp.html` | Normativa general, **sin cupos numéricos por grupo**; aplica a CTP, no a grupos ordinarios ni a FM. |

### Fuentes intentadas que NO pudieron verificarse (no se transcribe contenido)

| URL exacta | HTTP | Motivo / nota |
|---|---|---|
| `https://www.siged.sep.gob.mx/SIGED/escuelas.html` | 521 | No disponible desde `web_fetch`; el snippet de búsqueda menciona «Distribución por número de aulas», pero **no se verificó el contenido**. |
| `https://www.siged.sep.gob.mx/SIGED/estadistica_educativa.html` | 521 | No disponible; el snippet menciona serie histórica de «matrícula, docentes, grupos y número de escuelas», **sin verificar**. |
| `https://sigedqa.sep.gob.mx/SIGED/escuelas.html?cct=%7B%7BcapacidadEscuela.clave%7D%7D` | 521 | Plantilla JS no accesible; sin datos verificados. |
| `http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta` (y `https://…`) | 504 | Tiempo de espera agotado; no se pudo confirmar si la oferta académica publica cupo/salón. |
| `http://webserver1.siiaa.siu.buap.mx/autoservicios/bwckschd.p_disp_dyn_sched` | 504 | Tiempo de espera agotado; solo se vio el selector de periodos en el snippet de búsqueda. |
| `http://conaleptlahuac230.eninfinitum.mx/c7fd9d553a/activos/10580/DISPONIBILIDAD%20DE%20HORARIO%20MAESTROS.pdf` | 403 | Acceso denegado; el snippet solo muestra el membrete «2017, Año del Centenario…». |
| `http://187.216.229.244/modulos/estructuras/docentes/fichas_disponibilidad/E301650074/E301650074.pdf` | 404 | No encontrado (`web_fetch` elevó a HTTPS; tampoco accesible). |
| `http://187.216.229.244/modulos/desempeno/motor.php?CASO=ficha_horarios` | 404 | No encontrado. |
| `https://www.planeacion.sep.gob.mx/Doc/estadistica_e_indicadores/principales_cifras/principales_cifras_2024_2025.pdf` | 504 | Tiempo de espera agotado. |

Además, se consultaron búsquedas focalizadas sobre ESIQIE/UPIIG, UABC, CECyTE, CONALEP, preparatorias estatales, «capacidad de aulas», «aforo de salones», «cupo por grupo» y «lista de aulas equipamiento» en sitios `.mx`; varias devolvieron resultados irrelevantes o errores `502` del buscador, por lo que **esta investigación no pretende ser exhaustiva**, sino documentar hallazgos verificables y verificados.

### Contexto propio del repositorio (no re-verificado hoy)

`data/real/unam_fi_2027_1.csv` / `.json` (57 filas, `fecha_consulta: 2026-12-28`, procedencia en `horarios_pareto/ingesta_real.py`) contiene `codigo,asignatura,grupo,dia,bloque,aula,docente` anonimizado a `DOC-###` de la UNAM Facultad de Ingeniería. **No contiene cupo, matrícula, disponibilidad ni equipamiento**, según `horarios_pareto/auditoria_real.py` y `tests/test_auditoria_real.py`.

---

## 2. Tabla campo × fuente verificada

| Campo objetivo | ¿Encontrado? | Fuente verificada (ID) | Valor exacto observado | Alcance y advertencia |
|---|---|---|---|---|
| **Aforo / cupo (por grupo)** | Sí, numérico | F1 | `CUPO = 40` en las 60 filas extraídas (y en todo el PDF de 2017 de FM) | Cupo **autorizado por grupo**, no matrícula ni capacidad física del salón. Sin día ni aula. |
| **Aforo / cupo (indicador)** | Sí, booleano | F2 | `¿Cupo? Si hay cupo` («Los renglones en azul tienen cupo…») | No publica cuántos lugares; posgrado FI, 2026; incluye PII de profesores en la fuente. |
| **Aforo de espacios** | Sí, numérico | F5, F6, F7 | 63, 25, 232, 110, 60, 50, 40, 25, 25, 12, 250 (F5); 420, 190, 169, 87, 50, 34×3 (F6); 864, 304, 48, cupo 20–30 (F7) | Auditorios/salas de eventos, **no aulas de los horarios**; no se puede asignar a un `Room` de docencia sin inventar correspondencias. |
| **Matrícula por grupo** | **No** | — | Ninguna fuente verificada publica «inscritos/matrícula» por grupo | F1 publica cupo, no inscritos; SIGED/SIIAU/BUAP no verificables (521/504). No se infiere matrícula = cupo. |
| **Disponibilidad docente** | **No** | — | F2/F3 publican horarios **ya asignados**, no bloques de disponibilidad/indisponibilidad declarados | Las fichas de disponibilidad de CONALEP dieron 403/404. No se deriva `unavailable` de horarios asignados. |
| **Equipamiento de aulas** | Parcial (solo espacios no docentes) | F5, F7 | `AUDIO 5.1`, `PANTALLA 80"`, `WI-FI`, `VIDEOPROYECCIÓN`, `AIRE ACONDICIONADO`, `audio e iluminación`, `red inalámbrica` | Solo salas/auditorios de difusión cultural y renta; F8 es una plantilla vacía con categorías, no datos. |
| **Horario / salón / grupo (apoyo)** | Sí | F1, F2, F3, F4 | F1: bloque+rango+grupo+clave+asignatura; F2: día+rango+salón+grupo+docente(PII); F3/F4: día+rango+salón+grupo+docente(PII en F3) | Fuentes de **dependencias distintas** (FM, FI, CECyT 6, CCH Naucalpan); no deben combinarse en una sola `SchoolInstance`. |

---

## 3. Fragmento real extraído

- `data/real/unam_fm_cupo_grupos_2017.csv` — **60 filas** (≤60), columnas: `bloque, rango_horario, grupo, clave_asignatura, asignatura, cupo, fecha_documento, fuente_url, institucion, documento, fecha_consulta, licencia_o_nota`.
- `data/real/unam_fm_cupo_grupos_2017.json` — mismo fragmento con `Procedencia`, `campos_fuente`, `conteos`, `registros` y `limitaciones`.

**Procedencia completa:** URL `https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf`, institución «Universidad Nacional Autónoma de México — Facultad de Medicina (Secretaría de Servicios Escolares)», documento «RELACIÓN DE GRUPOS» con fechas impresas `26/09/2017` y `27/09/2017`, fecha de consulta `2026-12-29`, HTTP `200`, nota de licencia y uso académico en el propio archivo.

**Transcripción:** literal, sin normalizar `rango_horario` (`7-9`, `9-11`, …, `19-21`) ni inferir día de la semana. `cupo` es entero `40` en las 60 filas; no se han rellenado campos que el PDF no contiene.

**Privacidad:** el PDF no incluye nombres de personas, matrículas, correos ni CURP en las columnas extraídas; el CSV/JSON solo conserva códigos de bloque, grupo, clave de asignatura, nombre de asignatura, cupo y fecha del documento.

**Limitaciones clave:** (a) `BLOQUE HORARIO` es un índice de bloque con rango horario, **no un día de la semana**; (b) no hay `Salón`/`Aula` ni docente; (c) el documento data de 2017 y no representa la oferta de 2026; (d) «cupo» es un límite administrativo por grupo, no ocupación real.

---

## 4. Plan concreto de mapeo a `SchoolInstance`

Referencia: `horarios_pareto/domain.py`. No se puede construir hoy una `SchoolInstance` **100 % real** sin inventar valores: los campos obligatorios `Group.enrollment` (matrícula), `Room.capacity` y `Professor.unavailable` no tienen fuente verificada para un mismo plantel. El mapeo viable y honesto es:

| Entidad / campo | Se llenaría con | Fuente | Qué queda vacío o sin llenar |
|---|---|---|---|
| `Room.id`, `Room.name` | Código y nombre de aula/salón (`J205`, `S24b "H"`, `L-4 ING`) | F2, F3, F4, F9 | Solo para un **único** plantel; no mezclar FM/FI/CECyT/CCH. |
| `Room.capacity` | `CAPACIDAD` / `Aforo` numérico | F5, F6, F7 | **No trasladable** a las aulas de F2/F3/F4: F5–F7 son auditorios/salas de eventos. Sin fuente de aforo por aula de docencia → `capacity` real no disponible (no se puede poner 0 ni copiar el `CUPO=40` de F1). |
| `Room.equipment`, `Room.accessible` | Equipamiento listado en F5/F7; accesibilidad declarada en F8 (plantilla) | F5, F7 | `equipment=()` y `accessible=False` para aulas de docencia; F8 no aporta valores reales. |
| `Course.id`, `Course.name` | `clave_asignatura` ← `CLAVE`, `name` ← `ASIGNATURA` | F1 (60 filas reales) | `semester`, `area`, `is_elective`, `prerequisites`, `requires_lab`, `equipment` quedan vacíos/False (no se infieren del nombre de la materia). |
| `Group.id` | `<clave>-<grupo>` único del plantel | F1 | `turno` no declarado en F1 (`VESPERTINO` solo en F3, otro plantel). |
| `Group.enrollment` | **Nada hoy** | — | No usar `CUPO` como matrícula: `enrollment` requiere alumnos inscritos reales, ausente en todas las fuentes. Sin este dato no se instancia un `Group` real sin mentir. |
| `Group.min_enrollment` | **Nada hoy** | — | La regla «cupo mínimo 10» de F10 aplica a CTP de FI, no a los grupos de F1. |
| `Group.student_ids` | `()` | — | Prohibido almacenar nombres/matrículas de alumnos (sin PII). |
| `Group.sessions` | `SessionSpec` requiere `(day, block)` | F2/F3/F4 tienen día+rango; F1 solo bloque+rango | F1 **no permite** construir `sessions` sin inferir día; las fuentes con día pertenecen a otros planteles. |
| `Professor.id`, `Professor.name` | `DOC-###` anonimizado determinista, `name=""` o `DOC-###` | F2, F3 (anonimizar antes de escribir) | No conservar nombres reales; F1 no tiene docente. |
| `Professor.unavailable`, `preferred`, `avoided`, `max_blocks_day`, `max_blocks_week`, `home_building`, `seniority` | **Nada hoy** | — | No derivar de horarios asignados; las fichas de disponibilidad (CONALEP) no fueron accesibles (403/404). |
| `Student`, `SchoolEvent`, `HistoricalRecord`, `baseline` | **Nada hoy** | — | Sin datos públicos verificables sin PII. |

### Qué falta para cerrar el puente a una `SchoolInstance` real

1. **Un solo plantel** que publique, con identificadores coherentes: `grupo/clave → día, bloque, salón, docente anonimizado, cupo y matrícula real`.
2. **Aforo por aula de docencia** (catálogo `salón → capacidad`, diferencia de `cupo` de grupo) y **equipamiento/accessibilidad por aula** (F8 muestra el esquema oficial que un plantel podría llenar).
3. **Declaración de disponibilidad docente** (o, en su defecto, autorización explícita para derivar `unavailable` de horarios asignados, lo cual hoy no se hace).
4. **Día de la semana** asociado al `CUPO` numérico: el PDF F1 solo da `BLOQUE HORARIO` (número + rango), por lo que sus 60 filas no bastan para generar `Meeting` ni `SessionSpec`.

Hasta que esos cuatro puntos existan para **una misma dependencia**, el fragmento `unam_fm_cupo_grupos_2017` debe usarse como evidencia de procedencia y de semántica de `cupo`, no como instancia directa de optimización.
