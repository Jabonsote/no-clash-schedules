# Casos reales documentados y mapeo al modelo

> **Inspiración documentada, cero datos personales en el repo.**
> Las fuentes de abajo sirven para entender dolores públicos y verificables de
> prepas y universidades mexicanas. **Ningún nombre, matrícula ni dato personal
> de esas instituciones fue copiado a este repositorio**: la instancia
> ejecutable es 100 % sintética y reproducible (`generate_instance(seed=42)`).
> Los dos únicos fragmentos públicos reales guardados en `data/real/`
> (**57 filas anonimizadas de UNAM FI** y **60 filas de cupo de UNAM FM**) llevan
> procedencia verificable, no contienen PII y **no alimentan al optimizador**.
> Toda cifra de desempeño citada aquí proviene de `data/resultados.json`.

Este documento responde a una pregunta concreta: **¿por qué existe este problema y
a qué reglas `H01`–`H30` y objetivos `O1`–`O6` se conecta cada dolor?** Los
enlaces se verificaron en 2026 con `web_search` / `web_fetch`; al final se
aclaran los casos en que el documento completo no pudo abrirse y solo se confirmó
el fragmento indexado.

Y hay una segunda pregunta, más incómoda y más interesante: **si los horarios y
los aforos ya están en la web pública de las universidades mexicanas, ¿por qué
no basta con descargarlos y correr el optimizador?** La respondemos con datos
verificados en la [sección 9](#9-los-datos-existen-pero-fragmentados): diez
fuentes mexicanas abiertas con HTTP 200, 57 + 60 filas reales extraídas y una
brecha que ninguna de esas fuentes cierra por sí sola.

---


## English summary (short)

**Why this exists (real Mexico cases).** Public Mexican documents show scheduling is hard in practice: schedules are published in waves and change late (UNAM), enrollment windows are tight and require conflict-free proposals (IPN), groups can be published with unassigned teachers (`VACANTE`, CONALEP), and two shifts share rooms/labs (CECyT/secondary). 

**How it maps to this project.** These cases motivate the hard rules (H01–H30: no clashes, capacity, availability, shift/buffer, accessibility, lab/equipment) and the 6 conflicting objectives (student gaps, teacher preferences, room changes, load balance, room efficiency, fragility/backup). The optimizer returns a valid Pareto front so a human decision maker chooses.

**Real data (honest).** Public data exists but is fragmented. We use real public/anonymized rows: UNAM FI schedules (57 rows) and UNAM FM group-capacity (60 rows) in `data/real/`; they are evidence/bridge only. No single source gives enrollment + room capacity + teacher availability + equipment for the same campus, so optimization runs on a synthetic instance that simulates Mexican 2-shift structure. No personal data.

**Sources (links):**
- UNAM ENP Prepa 8 reinscription: http://prepa8.unam.mx/p8a/insc2026/Inscripcion_de_alumnos_2025.pdf
- UNAM ENP Prepa 9 reinscription: https://www.prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf
- UNAM Engineering schedules (SSA): https://www.ssa.ingenieria.unam.mx/horarios.html
- IPN ESIQIE 2026-1 reinscription: https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf
- IPN CECyT 7 schedules 2026-1: https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf
- EdoMex EPO 34: https://epo34.edomex.gob.mx/acerca_institucion
- EdoMex EPOANCI: https://epoanci.edomex.gob.mx/organigrama
- UDG SIIAU: https://siiau.udg.mx/ | https://siiauescolar.siiau.udg.mx/wse/siphora.pcodigo | http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta

(Spanish detail remains below for traceability.)

## 1. Fuentes verificadas

| ID | Institución | Documento | Enlace | Verificación |
|---|---|---|---|---|
| **F1** | UNAM · ENP (Prepa 8) | *Proceso de Reinscripción Ciclo Escolar 2025–2026 / 2026–2027* | [prepa8.unam.mx/p8a/insc2026/Inscripcion_de_alumnos_2025.pdf](http://prepa8.unam.mx/p8a/insc2026/Inscripcion_de_alumnos_2025.pdf) · [prepa8.unam.mx/p8a/insc2027/Inscripcion_de_alumnos_2027.pdf](http://prepa8.unam.mx/p8a/insc2027/Inscripcion_de_alumnos_2027.pdf) | Fragmento verificado en índice de búsqueda; descarga directa con timeout 504 |
| **F2** | UNAM · ENP (Prepa 9 «Pedro de Alba») | *Reinscripciones 2025–2026* | [prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf](https://www.prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf) | **PDF completo leído (HTTP 200)** |
| **F3** | UNAM · Facultad de Ingeniería | *Horarios de Asignaturas* (Secretaría de Servicios Académicos) | [ssa.ingenieria.unam.mx/horarios.html](https://www.ssa.ingenieria.unam.mx/horarios.html) | **Página completa leída (HTTP 200)** |
| **F4** | IPN · ESIQIE | *Convocatoria de reinscripciones al periodo escolar 2026-1* | [esiqie.ipn.mx/.../convocatoria-26-1.pdf](https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf) | **PDF completo leído (HTTP 200)** |
| **F5** | IPN · CECyT 7 «Cuauhtémoc» | *Horarios grupales para el periodo escolar 2026-1* | [cecyt7.ipn.mx/.../horarios-2026-1.pdf](https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf) | **PDF completo leído (HTTP 200)** |
| **F6** | Gobierno del Estado de México · Escuela Preparatoria Oficial No. 34 | *Acerca de la Institución* (claves de turno matutino y vespertino) | [epo34.edomex.gob.mx/acerca_institucion](https://epo34.edomex.gob.mx/acerca_institucion) | Fragmento verificado en índice de búsqueda; sitio respondió 521 al abrirlo |
| **F7** | Gobierno del Estado de México · EPO anexa a la Normal de Cuautitlán Izcalli | *Organigrama* (docentes y directivos por turno) | [epoanci.edomex.gob.mx/organigrama](https://epoanci.edomex.gob.mx/organigrama) | Fragmento verificado en índice de búsqueda; sitio respondió 521 al abrirlo |
| **F8** | UDG · SIIAU | Portal SIIAU (catálogo de materias, oferta académica, sistema escolar) | [siiau.udg.mx](https://siiau.udg.mx/) | **Página completa leída (HTTP 200)** |
| **F9** | UDG · SIIAU Escolar | *Horario del profesor* por código y ciclo escolar | [siiauescolar.siiau.udg.mx/wse/siphora.pcodigo](https://siiauescolar.siiau.udg.mx/wse/siphora.pcodigo) | **Página completa leída (HTTP 200)** |
| **F10** | UDG · Consulta SIIAU | *Consulta de Oferta Académica* | [consulta.siiau.udg.mx/wco/sspseca.forma_consulta](http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta) | Fragmento verificado en índice de búsqueda; descarga directa con timeout 504 |

---

## 2. UNAM ENP: reinscripción por bloques y cupo por grupo

**Fuentes:** F1, F2.

**Qué documentan (en palabras propias, sin copiar datos personales):**

- En el proceso de la ENP, el acceso a la reinscripción se escalona: «un bloque
  de alumnos ingresará cada hora y podrá seleccionar el grupo de su preferencia»
  (F1). En Prepa 9, el sistema de pre-inscripción permite registrar «únicamente
  en el horario y día indicado en tu diagnóstico» y pide «planear tus opciones de
  grupo» porque la selección está sujeta al cupo disponible (art. 34 del RGI) (F2).
- La asignación de grupos se hace de manera computarizada y «todos los grupos
  deben ser equilibrados respecto al número de estudiantes y aprovechamiento
  académico», con medidas de protección civil (F2).
- Hay **seriación** de asignaturas: si no se acredita la materia antecedente, el
  sistema no asigna la consecuente (F2).
- Cambiar de idioma u optativa solo es posible «siempre y cuando los horarios
  sean compatibles» (F2).

**Dolor para quien arma el horario:** la oferta de grupos debe tener cupo
suficiente y parejo, y las franjas de distintos grupos deben ser compatibles
para que un alumno pueda combinarlos sin traslapes. Si el pronóstico de matrícula
falla o si un grupo se llena, la coordinación tiene que reacomodar salones y
profesores en ventanas muy cortas.

**Mapeo al modelo:**

| Dolor | Reglas duras | Objetivos / módulos |
|---|---|---|
| Cupo y aforo por grupo, equilibrio | **H05** (aforo ≥ matrícula esperada), **H21** (matrícula mínima), **H17** (colchón de aulas) | **O5** eficiencia de salas, **O6** fragilidad; `ml_demanda.py` pronostica $\hat n_g$ con corte temporal |
| Compatibilidad de horarios entre grupos (idioma, optativas, seriación) | **H01** (cada sesión una vez), **H14** (sin traslape de alumnos), **H19** (prerrequisitos), **H15** (tope diario) | **O1** huecos del alumno, **O3** traslados |
| Ingreso por bloques horarios de atención | **H10** (eventos y franjas bloqueadas), **H11** / **H20** (turno correcto) | Arquitectura: `SchoolEvent` y `TURNS` como datos de entrada |

---

## 3. UNAM Ingeniería: cambios de último momento sin validar traslapes

**Fuente:** F3 (verificada completa, HTTP 200).

**Qué documenta:** la Secretaría de Servicios Académicos indica que las Divisiones
Académicas son responsables de la programación de grupos «pudiendo realizar
cambios en cualquier momento», y añade de forma explícita:

> *«Para los cambios de último momento, no se validan los posibles traslapes de
> horario derivados de dichos cambios, por lo que queda bajo responsabilidad del
> alumno verificar su horario. El traslape no es motivo de baja automática ni
> justificación de cambio a un grupo sin vacantes.»*

**Dolor:** cuando un cambio de grupo, salón o profesor ocurre cerca del inicio de
clases, la validación de traslapes recae en el alumno y no hay una forma
automática de comprobar que el nuevo horario sigue siendo válido ni de reubicar
la clase afectada con la mínima perturbación. Tampoco hay garantía de que quede
un salón de respaldo.

**Mapeo al modelo:**

| Dolor | Reglas duras | Objetivos / extensión |
|---|---|---|
| Traslapes producidos por un cambio tardío | **H02** sala, **H03** docente, **H04** grupo, **H14** alumnos | `validate()` detecta y reporta `rule`, `message`, `session_ids` y `evidence`; **O1** y **O3** |
| Sin cupo ni salón alterno | **H05** aforo, **H17** colchón de aulas | **O6** fragilidad (mide falta de respaldo) |
| Reubicar con mínimos cambios | **H08**, **H09**, **H10**, **H12** | Extensión de **contingencias** sobre una solución ya validada (`contingencia.py`) |

---

## 4. IPN: convocatoria con propuestas de horario, cupo y teoría–laboratorio

**Fuentes:** F4 (ESIQIE, verificada completa, HTTP 200), F5 (CECyT 7, verificada
completa, HTTP 200).

**Qué documenta F4 (convocatoria de reinscripciones 2026-1):**

- «Prepara y ten a la mano varias **propuestas de horario**, una vez iniciada la
  hora de tu cita cuentas con 60 minutos para realizar tu reinscripción.»
- «Recuerda que las reinscripciones están sujetas a cupo» y se recomienda
  «inscribirte a grupo completo y un mismo turno».
- Para carga mayor a la máxima autorizada: «no se permite **traslape ni
  sobrecupo**».
- «Los GRUPOS DE LABORATORIO Y TEORÍA deben de ser el MISMO siempre, no está
  permitida la inscripción en grupos distintos, sin ninguna excepción»; el
  laboratorio se inscribe en LABSYS en el mismo grupo que la teoría en SAES, y
  la sección de laboratorio puede ajustarse por necesidades de Gestión Escolar.

**Qué documenta F5 (horarios grupales CECyT 7):** la publicación por periodo
muestra, en una misma tabla, grupos de **turno matutino** (`1IM…`, 07:00–14:00)
y **turno vespertino** (`1IV…`, 14:00–22:00), con salón, unidad de aprendizaje,
docente y bloques, incluyendo prácticas de laboratorio con profesores titulares
(TIT) y auxiliares (AUX).

**Dolor:** el alumno debe construir *varias propuestas completas* de horario en
una ventana de 60 minutos, evitando traslapes, sobrecupo y desajustes entre
teoría y laboratorio, dentro de un solo turno. Para la escuela, publicar y
mantener esa rejilla implica coordinar docentes, salones y laboratorios de dos
turnos a la vez.

**Mapeo al modelo:**

| Dolor | Reglas duras | Objetivos |
|---|---|---|
| «Varias propuestas de horario» como alternativa | Frente de Pareto $\mathcal{P}$ sobre $\mathcal{F}$ (H01–H30) | Los 6 objetivos en conflicto (`OBJECTIVE_NAMES`) |
| Sin traslape ni sobrecupo | **H02**, **H03**, **H04**, **H14**, **H05**, **H21** | **O1**, **O5** |
| Teoría y laboratorio coherentes, en el mismo turno | **H06** equipo, **H07** laboratorio con 2 bloques contiguos, **H11** turno, **H18** sin cruzar comida, **H23** turno del aula, **H30** tope de lab | **O3**, **O5**, **O6** |
| Grupo completo y un mismo turno | **H01**, **H15** tope diario por alumno, **H20** turno coherente con alumnos, **H24** sesiones diarias por grupo | **O1**, **O4** |

---

## 5. Prepas oficiales de dos turnos: compartir aulas y transición

**Fuentes:** F6, F7, F5.

**Qué documentan:**

- La Escuela Preparatoria Oficial No. 34 (Estado de México) reporta dos claves
  de centro de trabajo distintas, «para el turno matutino» y «para el turno
  vespertino» (F6). La EPO anexa a la Normal de Cuautitlán Izcalli describe
  directivos, pedagogos, orientadores y docentes «en ambos turnos», con equipos
  separados por turno (F7).
- En la rejilla del CECyT 7 (F5) conviven simultáneamente grupos matutinos y
  vespertinos que usan los mismos tipos de salón y laboratorio en la misma
  semana.

**Dolor:** dos turnos en un mismo plantel comparten infraestructura. Si el
matutino termina en el último bloque y el vespertino entra de inmediato, no hay
tiempo de limpieza; si los docentes cruzan de edificio entre clases seguidas, no
alcanzan a caminar; si el bloque de comida se usa para clase, se rompe la
separación; y si se llenan todos los salones de un edificio, no queda espacio
para una reposición.

**Mapeo al modelo:**

| Dolor | Reglas duras | Objetivos |
|---|---|---|
| Separación y limpieza entre turnos | **H11** (bloques de `TURNS`), **H12** (buffer entre turnos en la misma sala), **H26** (bloque 4 libre), **H27** (tope diario por sala) | **O5**, **O6** |
| Turno de aulas y de alumnos | **H20**, **H23**, **H10** (eventos por turno) | **O2**, **O4** |
| Distancias entre edificios | **H13** (docente), **H22** (tope de cambios), **H29** (alumnos de 1.er semestre) | **O3** traslados, **O2** preferencias |
| Laboratorios compartidos | **H06**, **H07**, **H30**, **H17** | **O5**, **O6** |

---

## 6. SIIAU / UDG: horarios publicados y consulta por docente y ciclo

**Fuentes:** F8, F9, F10.

**Qué documentan:** el portal SIIAU de la Universidad de Guadalajara ofrece
acceso al sistema escolar, al «CATÁLOGO de materias», al «CATÁLOGO de carreras»
y a la «OFERTA académica» (F8). La pantalla *Horario del profesor* permite
consultar el horario de clases de un docente en un ciclo escolar concreto (F9),
y la consulta de oferta académica permite revisar horarios y materias disponibles
(F10).

**Dolor:** cuando la oferta académica y los horarios se publican por programa,
materia y docente, cualquier ajuste debe reflejarse de forma consistente en
todas las vistas. Una rejilla que no validó traslapes de docente, disponibilidad
o carga obliga a corregir a posteriori el horario publicado del profesor y la
oferta del ciclo.

**Mapeo al modelo:**

| Dolor | Reglas duras | Objetivos / extensión |
|---|---|---|
| Un docente no puede aparecer en dos horarios ni en franjas no disponibles | **H01**, **H03**, **H08**, **H09**, **H22**, **H28** | **O2** preferencias docentes, **O4** equidad de carga |
| Coherencia entre oferta, grupos, aulas y eventos del ciclo | **H02**, **H04**, **H05**, **H10**, **H11**, **H23** | **O3**, **O5**, **O6** |
| Histórico de matrícula para dimensionar la oferta | **H05**, **H21** | `ml_demanda.py` con corte temporal sobre `HistoricalRecord`; `io.load_instance()` como punto de extensión |

---

## 7. Mapa rápido: del dolor público al código

| Dolor documentado | Fuentes | Reglas duras más activas | Objetivos más activos |
|---|---|---|---|
| Reinscripción por bloques con cupo y grupos equilibrados | F1, F2 | H05, H14, H17, H19, H21 | O1, O5, O6 + ML de demanda |
| Cambios de último momento sin validar traslapes | F3 | H02, H03, H04, H05, H14, H17 | O1, O3, O6 + contingencias |
| Varias propuestas de horario en 60 minutos, sin traslape/sobrecupo | F4 | H01–H05, H07, H11, H14, H21 | O1, O2, O3, O5 + frente de Pareto |
| Teoría y laboratorio en el mismo grupo y turno | F4, F5 | H06, H07, H11, H18, H23, H30 | O3, O5, O6 |
| Dos turnos compartiendo aulas y limpieza | F5, F6, F7 | H11, H12, H20, H23, H26, H27 | O2, O4, O5, O6 |
| Publicación coherente de horarios por docente y ciclo | F8, F9, F10 | H01, H03, H08, H09, H10, H28 | O2, O3, O4 |

**Cómo se usa esta inspiración:** cada dolor se modela como una regla dura
verificable o como un objetivo medible; nunca como un dato copiado. Si quieres
cargar catálogos propios (anonimizados) con estas mismas entidades, consulta
[`docs/ARQUITECTURA.md`](ARQUITECTURA.md), sección «Puntos de extensión para
datos reales».

---

## 8. Nota de verificación y fuentes no abiertas por completo

- **Leídas completas (HTTP 200):** F2 (ENP 9), F3 (UNAM Ingeniería), F4 (IPN
  ESIQIE), F5 (IPN CECyT 7), F8 (SIIAU), F9 (SIIAU Escolar).
- **Confirmadas solo por fragmento indexado (el servidor no permitió descargar
  el documento completo durante la verificación):** F1 (ENP 8, timeout 504),
  F6 y F7 (EPO Edomex, HTTP 521), F10 (consulta SIIAU, timeout 504). Sus
  fragmentos se citan de forma literal y acotada; no se infiere de ellos ninguna
  cifra ni dato adicional.
- Otra referencia de índice, no usada para afirmaciones del modelo: aviso de
  reinscripción de ESIAETIC/IPN
  ([REINSCRIPCION20171.pdf](https://www.saes.esiatic.ipn.mx/publicaciones/REINSCRIPCION20171.pdf)),
  que también pide «propuestas de horario» y validación de reinscripción.

**Recordatorio final:** inspiración documentada, **cero datos personales en el
repo**. Las cifras de violaciones, MAE, frente de Pareto y tiempos se consultan
en `data/resultados.json`.

---

## 9. Los datos existen, pero fragmentados

**El gancho.** Después de modelar 30 reglas y 6 objetivos contra una preparatoria
sintética, la pregunta honesta era: *¿y si probamos con datos mexicanos reales?*
No nos topamos con un desierto. Nos topamos con **diez documentos públicos
mexicanos que abrieron con HTTP 200** (verificados con `web_fetch` el
2026-12-29), de UNAM, IPN y SEP, y con **dos fragmentos reales extraídos**:
**57 filas** de horarios de la UNAM Facultad de Ingeniería y **60 filas** de cupo
por grupo de la UNAM Facultad de Medicina. Todo eso está en
[`data/real/`](../data/real/README.md) y el inventario campo por campo en
[`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md).

**El conflicto.** Ninguno de esos diez documentos, tomado solo, alcanza para
alimentar `optimizer.optimize()`. Cada dependencia publica una pieza distinta del
rompecabezas y **ninguna publica las cuatro piezas juntas para un mismo plantel**:

- *Cupo o matrícula:* la Facultad de Medicina publica `CUPO = 40` por grupo, pero
  no día de la semana ni salón; es un límite administrativo, **no** alumnos
  inscritos. Posgrado de Ingeniería publica solo si «hay cupo» (sí/no), sin
  número.
- *Horario con salón y docente:* CECyT 6 y CCH Naucalpan publican día, rango,
  grupo y salón, pero sin cupo ni matrícula. Los nombres de profesor son PII en
  la fuente y **no se transcriben**.
- *Aforo y equipamiento:* DGDC, FCiencias e IPN Cultura publican capacidades
  numéricas y equipo, pero de **auditorios y salas de eventos o renta**, no de
  las aulas donde se imparten esos horarios. Copiar su aforo a un salón de
  docencia sería inventar una correspondencia.
- *El esquema oficial:* la SEP DGB publica el formato de «Instalaciones,
  Equipamiento y Material Didáctico» para RVOE con encabezados de aula,
  capacidad, ventilación e iluminación… **con todas las celdas vacías**. Es una
  plantilla, no un dataset.

Es la moraleja de esta sección: **los datos existen, pero fragmentados**. Y peor
aún: están repartidos entre dependencias distintas, así que mezclarlos para
rellenar un horario sería fabricar un plantel que no existe. La regla de oro de
este proyecto es analizar cada fuente **por separado** y no construir una
`SchoolInstance` falsa.

### Las 10 fuentes verificadas (HTTP 200)

Para no confundirlas con las fuentes de inspiración de reglas `F1`–`F10` de las
secciones anteriores, aquí se identifican como `C1`–`C10` (*capacidad*). Los
campos son los realmente observados en el documento; lo que no aparece, se
reporta como ausente y no se infiere.

| ID | Institución y documento | URL exacta | HTTP | Campos observados | Lo que falta / advertencia |
|---|---|---|---|---|---|
| **C1** | UNAM · Facultad de Medicina, Secretaría de Servicios Escolares — «RELACIÓN DE GRUPOS» (fechas impresas 26/09/2017 y 27/09/2017) | [facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf](https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf) | 200 | `BLOQUE HORARIO` (1..11), `GRUPO`, `CLAVE`, `ASIGNATURA`, **`CUPO = 40`** en todo el documento, `Fecha` | Sin día de la semana, salón, docente, matrícula, equipo ni turno; documento de 2017, no oferta vigente. De aquí salen las **60 filas** de `unam_fm_cupo_grupos_2017.csv`. |
| **C2** | UNAM · Facultad de Ingeniería — «Horarios del programa de Posgrado» (Plan 4108, sello `9/1/26`, 16 páginas) | [ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf](https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf) | 200 | `Entidad`, `Plan`, `Clave asig.`, `Grupo`, `Créditos`, **`¿Cupo? Si hay cupo`** (indicador por color), `Horario` (día y rango), `Salón`, `Profesor` (PII, no transcrito) | Sin cupo numérico ni matrícula; muchos `Salón: COMÚN ACUERDO` o vacíos; sin disponibilidad docente ni equipo. |
| **C3** | IPN · CECyT 6 «Miguel Othón de Mendizábal» — «RELACIÓN DE HORARIOS POR GRUPO», ciclo 2025_2 (sello 5 feb 2025, 93 páginas) | [cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf](https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf) | 200 | `Profesor (es)` (PII, no transcrito), `Materia`, columnas `Lunes`–`Viernes` con rangos, `Salón` (`01`..`40`, `SA`, `SB`, `L-1 BIO`, `L-4 ING`, `D-1`, `AH`), `GRUPO` (`2201` / `2IV01`), `GRUPO: VESPERTINO` | Sin cupo, matrícula, disponibilidad docente ni lista de equipamiento; de `L-*` **no** se infiere equipo. |
| **C4** | UNAM · CCH Naucalpan — «Horarios y salones para Estudios Técnicos Especializados», ciclo 2027-1 | [cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf](https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf) | 200 | `ESTUDIO TÉCNICO`, `GRUPO` (p. ej. `ARH-27-1-N`), `LUNES`–`VIERNES` con horas, `SALÓN` (`ACC "Z"`, `S24b "H"`, `Edif "I" Lab. de Opc. Técnicas`, `Bcc"Z" Centro de Computo`) | Sin cupo, matrícula, docente, disponibilidad ni equipamiento declarado. |
| **C5** | UNAM · Dirección General de Difusión Cultural — «renta de espacios» | [dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf](https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf) | 200 | **Aforo numérico** en 11 espacios (`63`, `25`, `232`, `110`, `60`, `50`, `40`, `25`, `25`, `12`, `250 de pie`), `METROS CUADRADOS`, equipamiento (`AUDIO 5.1 CANALES`, `PANTALLA DE RETROPROYECCIÓN`, `PANTALLA 80"`, `WI-FI`, `ILUMINACIÓN`, `PROYECCIÓN PANORÁMICA`, `AUDIO Y VIDEO`, `AIRE ACONDICIONADO`, `VIDEOPROYECCIÓN`) | Son auditorios/foros/salas de renta, **no aulas de docencia**; sin grupo, matrícula ni horarios de clase. |
| **C6** | UNAM · Facultad de Ciencias — «Auditorios y salas» (Ciudad Universitaria) | [fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas](https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas) | 200 | **Aforo por sala**: Auditorio Alberto Barajas Celis 420, Carlos Graef 190, Yelizcalli 169, Anfiteatro Alfredo Barrera 87, Aula Magna Leonila Vázquez 50, Salas Sotero Prieto 1/2/3 (34 cada una); «aforo total de mil 33 personas»; `Ubicación` | Sin equipamiento, horarios, grupos, matrícula ni disponibilidad; son auditorios/salas de actividades académicas y culturales. |
| **C7** | IPN · Dirección de Difusión Cultural — «Nuestros Espacios» | [ipn.mx/cultura/espacios/](https://www.ipn.mx/cultura/espacios/) | 200 | `Capacidad` (Auditorio «Ing. Alejo Peralta» 864, Auditorio «Ing. Manuel Moreno Torres» 304, Salón Indien 48, Libropuerto «cupo de 20 a 30 personas»), `Dimensión` en m², equipamiento (`audio e iluminación`, `red inalámbrica`, `tomas de corriente`), atención `9:00–15:00` y `16:00–19:00`, lunes a viernes | Espacios culturales, no aulas; ese horario es de **ventanilla de solicitudes**, no disponibilidad docente. |
| **C8** | SEP · Dirección General del Bachillerato — Anexo «Instalaciones, Equipamiento y Material Didáctico» para RVOE (DGB/DO/SSCE/DIRE/2025) | [dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc](https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc) | 200 | **Encabezados de plantilla**: `Número de aula | Capacidad | Dimensiones (m2 totales) | Tipo de ventilación | Tipo de iluminación`; tablas de laboratorios/talleres, laboratorio de informática, material didáctico, `Población estudiantil máxima`; reglas `m2/1.35` (aula), `m2/2.16` (lab. ciencias), `m2/2.6` (lab. informática) | **Formulario vacío**: documenta el esquema oficial, no datos de ningún plantel. |
| **C9** | UNAM · Facultad de Ingeniería, SSA — «Ubicación Salones y Laboratorios» | [ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf](https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf) | 200 | Convención de códigos de salón (`NB103`, `B103`), `Sala de Cómputo 1..4`, edificios, auditorios y laboratorios por división | Sin capacidad, aforo, equipamiento por aula ni horarios. |
| **C10** | UNAM · Facultad de Ingeniería, Coordinación de Administración Escolar — CTP intersemestral 2027-1 | [escolar.ingenieria.unam.mx/ctp/](https://escolar.ingenieria.unam.mx/ctp/) | 200 | Normativa: «cupo máximo autorizado por las divisiones académicas»; «De manera general, el cupo mínimo es de 10 alumnos(as) registrados(as)»; vínculo a `programacion_ctp.html` | Regla general de CTP, **sin cupos numéricos por grupo**; no aplica a grupos ordinarios ni a FM. |

### Lo que intentamos abrir y no se pudo verificar

La honestidad también consiste en decir dónde *casi* estaba la pieza que falta.
Estas fuentes devolvieron error o no permitieron leer el contenido, así que
**no se transcribe nada de ellas**: SIGED SEP (`521`), consulta de oferta SIIAU
UDG y principales cifras SEP (`504`), autoservicios BUAP (`504`), y fichas de
disponibilidad docente de CONALEP (`403` y `404`). El detalle completo, con URLs
y códigos, está en [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md).

### Los dos fragmentos reales y la brecha que no cierran

| Fragmento en `data/real/` | Procedencia | Qué sí aporta | Qué NO aporta |
|---|---|---|---|
| [`unam_fi_2027_1.csv`](../data/real/unam_fi_2027_1.csv) (**57 filas**) | UNAM Facultad de Ingeniería, semestre 2027-1, `ssa.ingenieria.unam.mx/horarios.html` (HTTP 200); docentes seudonimizados `DOC-###` | `codigo, asignatura, grupo, dia, bloque, aula, docente`; base para demostrar **ingesta** e **auditoría informativa** de traslapes (`ingesta_real.py`, `auditoria_real.py`) | Sin cupo, matrícula, disponibilidad docente ni equipamiento; **no alimenta al optimizador** y no es validación institucional |
| [`unam_fm_cupo_grupos_2017.csv`](../data/real/unam_fm_cupo_grupos_2017.csv) (**60 filas**) | UNAM Facultad de Medicina, «RELACIÓN DE GRUPOS» 2017 (C1, HTTP 200); sin PII | `bloque, rango_horario, grupo, clave_asignatura, asignatura, cupo=40, fecha_documento` | Sin día de la semana, salón, docente ni matrícula; `cupo` es límite administrativo, **no** ocupación real |

Para que una fuente real alimente de verdad al optimizador hacen falta **cuatro
cosas de una misma dependencia**: (1) `grupo/clave → día, bloque, salón, docente
anonimizado, cupo y matrícula real`; (2) **aforo por aula de docencia** y
equipamiento/accesibilidad de ese mismo plantel (distinto del `cupo` de grupo y
de los auditorios de C5–C7); (3) **declaración de disponibilidad docente**; y
(4) día de la semana asociado al cupo numérico (C1 solo da índice de bloque).

**Conclusión honesta.** Hoy podemos demostrar procedencia, normalización,
anonimización y auditoría sobre datos públicos mexicanos reales; **no** podemos
afirmar que el optimizador resuelve el horario de una escuela real, porque nadie
ha publicado todavía los cuatro campos juntos para un mismo plantel. El inventario
máquina de esta brecha está en
[`data/real/puente_mexico.json`](../data/real/puente_mexico.json), generado por
`horarios_pareto/puente_mexico.py`: consolida **11 fuentes** (las 10 de esta
sección más las 57 filas de UNAM FI), **117 filas tabulares** y **10 ítems de
brecha**, siempre por separado y con `matricula`, `disponibilidad_docente` y
`prerrequisitos` sin verificación. La lectura narrativa vive en
[`docs/PUENTE-REAL-MEXICO.md`](PUENTE-REAL-MEXICO.md).
Para entender *cómo* se arman y publican estos
horarios en México, ver
[`docs/COMO-SE-HACEN-HORARIOS-MEXICO.md`](COMO-SE-HACEN-HORARIOS-MEXICO.md)
(Nivel 6, en preparación); para comparar con otros proyectos y ver dónde otros
resuelven mejor, [`docs/REFERENCIAS-Y-ADAPTACION.md`](REFERENCIAS-Y-ADAPTACION.md)
(también en preparación).
