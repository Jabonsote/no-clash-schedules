# Qué hay afuera, qué contamos nosotros y qué deberíamos copiar

> **Gancho.** Si un director de estudios busca «generador de horarios» hoy,
> encuentra decenas de opciones: una aplicación libre con décadas de desarrollo,
> un sistema universitario usado en competencias internacionales,
> paquetes comerciales con millones de posibilidades evaluadas y, desde 2024,
> artículos que meten modelos de lenguaje a armar horarios. Encontrar *un*
> horario ya no es el problema difícil. El problema difícil —y la historia que
> este repositorio sí cuenta— es poder responder: **«¿por qué este horario no
> rompe ninguna regla, qué alternativas válidas existían y cómo sé que mañana
> obtendré exactamente las mismas?»**
>
> **Conflicto.** Casi ninguna herramienta pública pone esas tres respuestas en
> la misma mesa. Unas optimizan un puntaje agregado y entregan una sola tabla;
> otras publican comparaciones de algoritmos sobre datos privados que nadie
> puede descargar; las comerciales operan en producción real pero cierran su
> motor y su bitácora. Y la literatura reciente crece en escala y en modelos
> neuronales justo donde este proyecto declara límites.
>
> **Qué se hizo.** Este documento recorre el paisaje externo con URLs
> verificadas (consulta: **2026-12-29**), compara siete proyectos contra
> Horarios-Pareto en ocho dimensiones, y separa con franqueza dos preguntas:
> *en qué somos mejores* (porque elegimos medir eso) y *dónde otros ganan*
> (porque llevan décadas o datos reales que aquí no existen). Cierra con un
> backlog concreto de adaptaciones priorizadas por esfuerzo y valor.
>
> **Regla de oro:** aquí no se inventa cifra ni característica de terceros.
> Cuando una propiedad no está documentada públicamente se escribe
> «no documentado públicamente» o «no verificable desde fuente abierta», no
> «no existe». Todas las cifras propias vienen de `data/resultados.json`,
> `data/benchmark_moea.json`, `data/benchmark_determinismo.json`,
> `data/benchmark_semillas.json`, `docs/MOEAS.md`, `docs/DETERMINISMO.md`,
> `docs/DECISIONES.md` y `docs/KIT-REUTILIZABLE.md`.

**Alcance de la investigación:** **14 proyectos y herramientas externas
distintas verificadas** y **8 artículos de 2023–2026 verificados**, además de
portales locales y documentación técnica de apoyo. Las fuentes que no pudieron
abrirse por completo se listan al final, sin usarlas como evidencia.

---

## 1. Qué hay afuera y por qué ninguno cuenta nuestra historia

### 1.1 Los gigantes abiertos: FET y UniTime

La historia del horario escolar automático no empieza con un LLM. Empieza con
**FET (Free Timetabling Software)** de Liviu Lalescu, que en su página oficial
se describe como software libre para generar horarios de escuelas,
preparatorias y universidades, bajo **GNU AGPL v3**, con versión `FET-7.14.2`
publicada el 28 de diciembre de 2026. Su lista de características es una lección
de realismo institucional: estructura flexible de años/grupos/subgrupos,
constraints de tiempo (disponibilidades, «max gaps per day/week», «min resting
hours», «max room/building changes», «break periods») y de espacio (salas
preferidas, «home room», «max simultaneous in selected time slots»), cada una
con **peso de 0.0 % a 100.0 %** (algunas solo admiten 100 %), entrada XML/CSV y
exportación HTML/XML/CSV, localización al español y generación automática,
sem automática o manual. El sitio enlaza además un ecosistema de visores,
impresores y gestores de suplencias creados por terceros.

**UniTime** cuenta otra historia: la del campus complejo. Nació como esfuerzo
colaborativo de universidades de Norteamérica y Europa, es un proyecto
patrocinado por la Apereo Foundation y cubre *course timetabling*, exámenes,
gestión de eventos y asignación de estudiantes a secciones, con múltiples
gestores departamentales coordinados. Su biblioteca **CPSolver** (LGPL) se
apoya en búsqueda local iterativa sobre **soluciones factibles aunque
incompletas**: «todas las restricciones duras sobre variables asignadas deben
cumplirse», lo que permite al usuario ver un avance significativo en vez de un
horario completo pero inválido; también soporta el *minimal perturbation
problem* para minimizar cambios. Fue finalista en las tres pistas de ITC 2007
y ganó dos, y la versión 4.x de la aplicación se distribuye bajo **Apache 2.0**
(3.x era GPL-3.0).

Ninguno de los dos publica un **frente de Pareto explícito de soluciones
factibles con métricas de dominancia reproducibles**. FET pondera criterios;
UniTime optimiza y ofrece soluciones parciales factibles y (según su
documentación) coordinación multi-usuario. Son excelentes productos para
*operar* una institución; no son un experimento auditable sobre compensaciones
entre seis objetivos.

### 1.2 Los motores y quickstarts: OR-Tools, Timefold, Pyomo, PySCIPOpt

**OR-Tools CP-SAT** (Apache 2.0) es el mismo solver que usa nuestro pipeline,
pero como biblioteca general no como caso escolar: sus ejemplos Python incluyen
`shift_scheduling_sat.py`, `bus_driver_scheduling_sat.py` y
`gate_scheduling_sat.py`, no un generador de horarios escolares con reglas de
aforo, turnos o accesibilidad. En `sat_parameters.proto` se verifican los
parámetros que hacen posible nuestro modo determinista (`num_workers`,
`random_seed`, `max_deterministic_time`), y el *CP-SAT Primer* documenta LNS
como «destroy and repair» sobre subproblemas. La ventaja de OR-Tools es madurez
y escala; su límite, que el frente multiobjetivo y la auditoría los tiene que
construir quien modela.

**Timefold Solver** (Apache 2.0) es la continuación de Red Hat **OptaPlanner**
(fork de abril de 2023 por el equipo original, según el propio proyecto). Tiene
un quickstart de *School Timetabling* en Java/Quarkus con **3 restricciones
duras** (conflicto de sala, de docente y de grupo de estudiantes) y **3
blandas** (estabilidad de sala docente, eficiencia de tiempo docente, variedad
de asignaturas), además de un quickstart de *Employee Shift Scheduling*, edición
en caliente (*live coding*) y edición Enterprise opcional. Su punto fuerte es
la integración con aplicaciones en producción y un modelo de puntuación
(*score*) declarativo; no expone un frente de Pareto auditable de 6 objetivos.

Como comparación de caja de herramientas, **Pyomo** (modelado algebraico
abierto, con documentación sobre generación de soluciones alternativas
casi óptimas) y **PySCIPOpt** (interfaz Python de SCIP, MIT) son librerías de
formulación y resolución, no aplicaciones de horarios escolares; aparecen en
investigación reciente (ver §1.4).

### 1.3 GitHub escolar y ecosistema hispanohablante

En GitHub el panorama es desigual: `UniTime/unitime` acumula 369 estrellas y
actividad reciente, mientras el topic `school-timetabling` está poblado
principalmente por proyectos pequeños. Dos ejemplos verificados muestran
propósitos distintos al nuestro:

- **`rocristoi/openTimetables`** (2 estrellas, sin licencia declarada, último
  push en dic. 2024): backend Python con OR-Tools para escuelas de Europa
  Central y Oriental donde **los alumnos permanecen en un aula y rotan los
  docentes**, con exportación a PDF. Es un buen recordatorio de que el modelo
  de «docente que se mueve» no es universal.
- **`bonafide-ngo/opentimetable-cloud`** (AGPL-3.0, actividad en dic. 2026):
  no compite en el solver; resuelve *publicación y acceso* —integración con
  bases de datos propias, API, Open Timetable Format (OTF), accesibilidad
  WCAG 2.1 AA, SSO con Microsoft Entra ID y apps móviles.

En el mundo comercial hispanohablante y mexicano la lógica es otra: **aSc
TimeTables** (aplicación eslovaca, versión 2027, «30 años de experiencia»,
«200,000 escuelas» según su sitio global) evalúa «más de 5,000,000 de
posibilidades», ofrece sustituciones, registro de clases, calendario, reserva
de aulas, app móvil y un panel de IA que puede sugerir o aplicar cambios; la
prueba es ilimitada pero deshabilita la exportación. Su cara mexicana,
**aSc Horarios** (`aschorarios.com`, con teléfono y WhatsApp con prefijo +52 477
y cursos de capacitación), traduce el dolor a palabras locales: «deja de hacer
horarios en Excel», «empalmes de maestros», «un cambio arruina todo el trabajo».
**Untis** (austriaca, >30,000 instituciones, ISO 27001, prueba de 3 meses)
ofrece asistente de carga, criterios ponderados, generación de «diferentes
horarios» para elegir, diagnóstico de inconsistencias y edición manual; en
Chile, el distribuidor Alexia comercializa GP-Untis integrado con su Libro de
Clases Digital y reclama hasta 70 puntos de diagnóstico y 10 versiones del
horario (cifras del distribuidor, no verificadas en el motor).

Tres ejemplos más completan el mapa local:

- **SyncroTime** (`syncrotime.com/es`), en línea, carga docentes, cursos, salas
  y restricciones y ofrece «0 cruces», exportación a PDF/Excel y prueba de 7
  días; su socio chileno **BE Academic** lo acompaña de **SyncroEdu**, que
  valida normativa chilena concreta (Leyes 20.903, 21.625 y 19.070, regla
  65/35, horas PIE del Decreto 170). Ese acoplamiento a *normativa de país* es
  algo que nuestro modelo no tiene.
- **SIIAU UDG** (Universidad de Guadalajara): no es un solver, es el sistema
  integral de información y administración universitaria con catálogo de
  materias, oferta académica y consulta de horario docente; es una de las capas
  de datos reales contra las que una herramienta de optimización tendría que
  conectarse.
- **EsculEasy** (`softwarecontrolescolar.com.mx`): módulo de horarios escolares
  ligado a grupos, materias, docentes y asistencia en control escolar mexicano.

### 1.4 Lo que publica la investigación 2023–2026

La literatura confirma que nuestro comparador es actual, no un espantapájaros:

| Año | Trabajo (enlace verificado) | Qué aporta y cómo se relaciona con este repo |
|---|---|---|
| 2023 | **Hafsa, Wattebled, Jacques & Jourdan**, *Solving a multiobjective professional timetabling problem using evolutionary algorithms at Mandarine Academy*, **International Transactions in Operational Research**, DOI `10.1111/itor.13276` | Modelo real de una empresa con **18 restricciones (duras/blandas)** y **5 objetivos (2 en competencia)**; compara **NSGA-II, NSGA-III, MOEA/D, IBEA y SPEA2**, con operadores propios y fase de ajuste, sobre datos reales del catálogo de la compañía publicados para la comunidad. Es el espejo académico de nuestro `moea_benchmark`, pero con datos privados de empresa y sin modo determinista declarado. |
| 2024 | **Moreira & de Freitas**, *A CP-SAT Approach for Academic Resource Timetabling in Higher Education Institutions*, IEEE **ITHET**, DOI `10.1109/ithet61869.2024.10837617` | Modelo interactivo con OR-Tools CP-SAT probado en **11 instancias reales** de una universidad pública. Muestra que CP-SAT es ya la vía estándar en el mundo real; no entrega frente multiobjetivo. |
| 2024 | **Abgaryan, Harutyunyan & Cazenave**, *LLMs can Schedule*, [arXiv:2408.06993](https://arxiv.org/abs/2408.06993) | Entrena LLMs con un dataset supervisado de **120k** instancias de *job shop scheduling* y reporta desempeño comparable a otros enfoques neuronales. Contexto para nuestro ADR-5: con datos y tarea adecuados el LLM puede calcular; aquí no hay ni dataset ni garantía de reglas duras. |
| 2024 | **Opris, Dang, Neumann & Sudholt**, *Runtime Analyses of NSGA-III on Many-Objective Problems*, [arXiv:2404.11433](https://arxiv.org/abs/2404.11433) (GECCO 2024) | Análisis teórico de NSGA-III para un número arbitrario de objetivos; da guías para escalar **número de puntos de referencia y tamaño de población**. Respalda la discusión de `docs/MOEAS.md` sobre `n_partitions=2 → 21 direcciones` en 6D. |
| 2025 | **Gu, Krish, Sohail, Thakur, Sabrina & Fan**, *From Integer Programming to Machine Learning: A Technical Review on Solving University Timetabling Problems*, **Computation** 13(1):10, DOI `10.3390/computation13010010` | Revisión de **95 modelos de programación entera (1990–2023)**: CPLEX es el solver más frecuente y OR-Tools CP-SAT aparece en 1 modelo; identifica los híbridos con ML como trabajo futuro. Sitúa nuestro híbrido CP-SAT + LightGBM con cautela dentro de la tendencia. |
| 2025 | **Atias & Doychev**, *LLM Implementation for Multi-Objective University Timetabling: Technical Description*, IEEE **ICAI**, DOI `10.1109/icai67591.2025.11325059` | Evalúa **11 LLMs (1B–27B)** en CPU con una máquina de estados LangGraph sobre **5 dimensiones** de horario universitario; reporta mejor consistencia de Gemma3:12B frente a Llama. Es un intento real de *optimizar* con LLM, justo el rol que ADR-5 prohíbe aquí por falta de verificación de factibilidad. |
| 2026 | **Oukhouya, Oukhouya & Azami Hassani**, *A three-phase constraint programming approach for school timetabling*, **Scientific African**, DOI `10.1016/j.sciaf.2026.e03806` | Descomposición secuencial en 3 fases con CP-SAT sobre instancias inspiradas en **colegios marroquíes reales** (de <13 aulas/9 grupos a ≥31 aulas/20 grupos). Demuestra el valor de descomponer el modelo cuando la instancia crece: una de las adaptaciones que recomendamos en §3. |
| 2026 | **Antunes-Batista, Atta, Basto-Fernandes, Yevseyeva & Emmerich**, *Multiobjective Optimization Approaches for Room Allocation in University Course Timetabling*, **Procedia Computer Science** DOI `10.1016/j.procs.2026.03.037` / [arXiv:2612.17350](https://arxiv.org/abs/2612.17350) | **4 objetivos + 2 restricciones duras**; compara variantes de **NSGA-II, NSGA-III y MOEA/D** (jMetal + búsqueda local) frente a un ILP en **Pyomo + Gurobi** con datos reales de un semestre: **~10,000 alumnos, >26,000 sesiones, >120 aulas y >20 tipos de sala**. Referencia incómoda y valiosa: en escala institucional real, ellos tienen datos que aquí no existen. |

**Lectura honesta de este mapa:** la academia ya compara MOEAs en horarios, ya
usa CP-SAT + LNS y ya experimenta con LLM. Lo que no es habitual en un caso de
estudio de portafolio es *cerrar el circuito de evidencia*: semilla factible
común, presupuesto igual, validador independiente, modo bit a bit repetible y
resultados negativos publicados. Esa —y no la novedad del algoritmo— es nuestra
historia.

---

### 1.5 Tabla comparativa honesta (7 externos + este proyecto)

Las celdas describen **lo que está documentado y se pudo verificar**; «no
verificable» significa que el software es cerrado o que la documentación pública
no declara esa propiedad, **no** que la característica esté ausente.

| Proyecto | Restricciones duras | Multiobjetivo / Pareto | Reproducibilidad | Datos / procedencia | Explicabilidad | Despliegue | Licencia |
|---|---|---|---|---|---|---|---|
| **FET 7.14.2** (Liviu Lalescu) | Catálogo muy amplio de constraints de tiempo y espacio; cada una con peso 0–100 % (algunas solo 100 %) | Criterios ponderados, generación automática/semiautomática/manual; **no documenta frente de Pareto** | No documentada públicamente | XML/CSV de entrada; HTML/XML/CSV de salida; sin dataset institucional incluido | Constraints nombradas en el archivo `.fet`; ecosistema externo (p. ej. `fetrunner` para aislar constraints difíciles) | Qt en Linux/Windows/macOS, `fet-cl`, GUI de administración y visores de terceros | **AGPL-3.0** |
| **UniTime 4.x** | Cursos, exámenes, eventos y seccionamiento; su biblioteca **CPSolver** modela CSP/COP con restricciones duras sobre variables asignadas y opera sobre **soluciones factibles parciales** | Optimización por criterios institucionales y conflicto de alumnos; **no publica frente Pareto** | Datasets públicos de benchmark en el sitio oficial y resultados de ITC 2007; repetibilidad bit a bit no declarada | Interfaces XML; datasets públicos de course timetabling, student sectioning y exámenes | Soluciones parciales factibles visualizables (CPSolver), orientadas a gestores; documentación extensa | Web distribuida multi-departamental, integración con SIS, demo pública | **Apache 2.0** (4.x); CPSolver **LGPL**; 3.x **GPL-3.0** |
| **aSc TimeTables 2027** | Motor cerrado; «evalúa >5,000,000 de posibilidades»; detección de empalmes de maestros, grupos y aulas | «Horario equilibrado» según criterios del usuario; **no documenta frente Pareto** | No verificable (propietario) | Datos cargados por el colegio; sin dataset público; prueba sin exportación | Interfaz de administración, diagnóstico de conflictos, módulo de sustituciones | Windows y online (EduPage), app móvil, registro de clases, calendario, reserva de aulas; soporte y cursos (en MX, `aschorarios.com`) | **Propietario** (licencia + mantenimiento tras 2 años) |
| **Untis Timetabling** | Criterios y disponibilidades con pesos definidos por el coordinador; diagnóstico de inconsistencias | Genera «diferentes horarios» para elegir entre varios resultados; **no documenta frente Pareto ni métricas** | No verificable (propietario) | Asistente de alta de año escolar, materias, docentes, aulas y disponibilidades | Herramienta integrada de diagnóstico tras correcciones manuales; edición manual | Browser y Desktop, >30,000 instituciones, ISO 27001, apps móviles, módulos multi-semana y MultiUser | **Propietario** (prueba 3 meses, cotización) |
| **Timefold Solver** (fork de OptaPlanner) | Quickstart escolar: **3 duras** (sala, docente, grupo) y **3 blandas**; constraints declarativas con nivel Hard/Soft | Maximización de *score* con jerarquía dura/blanda; **no frente multiobjetivo** | No se declara igualdad bit a bit en la documentación consultada | Quickstarts de código abierto; sin dataset escolar mexicano | constraints explícitas en código con nivel y descripción (`README` del quickstart) | Java/Kotlin + Quarkus, *live coding*, contenedor, edición Community y Enterprise | **Apache 2.0** (Solver) + Enterprise de pago |
| **OR-Tools CP-SAT** (ejemplos) | Modelado general: restricciones duras/blandas del problema que se programe; `shift_scheduling_sat.py` como ejemplo de turnos | Objetivo escalar / satisfacción; **sin frente Pareto nativo** | `sat_parameters.proto` documenta `num_workers`, `random_seed` y `max_deterministic_time` (tiempo determinista, no garantía bit a bit entre versiones) | Ejemplos abiertos en GitHub; sin datos institucionales escolares | Logs del solver e INFO/INFEASIBLE; la explicación depende del modelado | Librería Python/C++/Java/.NET; sin interfaz para coordinación escolar | **Apache 2.0** |
| **openTimetables** (`rocristoi`) | Backend Python + OR-Tools; modelo de aula fija y docentes rotativos (Europa Central/Oriental) | Generación automática de un horario; **no documenta Pareto** | No documentada públicamente | Datos de la escuela; sin dataset público; exportación PDF | Interfaz web simple de tablas | Aplicación web (`open-timetables.tech`), 2 estrellas, sin actividad desde dic. 2024 | **Sin licencia declarada** en GitHub |
| **Horarios-Pareto** (este repositorio) | **30 reglas duras H01–H30** modeladas en CP-SAT y revalidadas por `validate()`; **0 violaciones** (línea base 485 → 0) | **6 objetivos en conflicto O1–O6**; frente no dominado auditable; **4 MOEAs con presupuesto igual** | Modo `evaluaciones`: **3/3 bit a bit idénticos** y estable con `PYTHONHASHSEED`; modo `reloj`: 1/3 (declarado) | Optimización **100 % sintética** (`seed=42`); ingesta/auditoría de **57 filas públicas reales anonimizadas** de UNAM FI, sin mezclar instituciones y sin alimentar al optimizador | `validator.counts` por regla, vectores de objetivos, `contingencia` con diff de movimientos, `explicador` con sello de grounding | Streamlit (8 pestañas) y sitio estático autocontenido; CPU local, sin red ni claves | **MIT** |

**Por qué ninguno cuenta nuestra historia:** FET, UniTime, aSc y Untis resuelven
*la operación*; OR-Tools, Timefold y Pyomo dan *el motor*; los papers comparan
algoritmos pero no entregan un artefacto reproducible con procedencia pública
mexicana. Ninguno reúne en un solo lugar la tríada **factibilidad certificada →
frente Pareto multiobjetivo → repetibilidad bit a bit**, junto con la
documentación explícita de lo que *no* se pudo hacer.

---

## 2. Por qué nuestro proyecto es mejor en X (con precisión)

> No somos «mejores» en generar horarios para una escuela real: no tenemos una
> escuela real. Somos mejores en **la calidad de la evidencia**. Cada ventaja
> de abajo es una decisión de diseño medible, con su alcance y su límite.

### X1 · Frente de Pareto auditable con 30 reglas duras y 0 violaciones garantizadas

En la corrida base (`data/resultados.json`, `seed=42`, `time_limit=25.0 s`), la
línea base artesanal simulada acumula **485 violaciones en 15 reglas** (H14 con
310, H03 y H04 con 42 cada una) y el horario validado cierra en **0 violaciones
sobre las 30 reglas H01–H30**, con `cpsat_status = "FEASIBLE"`. La regla de oro
es arquitectónica: las duras van al solver **y** al validador antes y después
de cada transformación; los objetivos se exploran solo sobre individuos
factibles y una penalización nunca se reporta como solución.

El contraste es concreto, no retórico: el quickstart escolar de Timefold
declara **3 duras + 3 blandas**, el estudio de Antunes-Batista et al. (2026)
trabaja **2 duras + 4 objetivos** sobre el subproblema de asignación de aulas,
y Hafsa et al. (2023) modelan **18 restricciones duras/blandas y 5 objetivos**
sobre datos de una empresa. Nuestro modelo no es «más real»: es **más
explícito en la frontera entre lo no negociable y lo negociable**, y publica el
contador por regla para cualquier horario, incluido uno ajeno. Eso permite
responder *«¿qué se rompió y dónde?»* sin abrir el motor.

### X2 · Comparación de 4 MOEAs con presupuesto igual y semilla común

`docs/MOEAS.md` y `data/benchmark_moea.json` no dicen «NSGA-II gana». Dicen
algo más útil para un reclutador: **se diseñó un experimento justo**. Los cuatro
algoritmos de `pymoo` 0.6.1 (NSGA-II, NSGA-III, RVEA, MOEA/D) reciben
**exactamente los mismos 9 horarios ya factibles** (CP-SAT + 12 iteraciones de
LNS, revalidados), los mismos operadores enteros y **120 evaluaciones cada uno**
(9 de la semilla + 111 del MOEA) sobre los 6 objetivos normalizados:

| Algoritmo | Evaluaciones | `front_size` | `hv_2d` | `spacing` | `violaciones_max` |
|---|---:|---:|---:|---:|---:|
| NSGA-II | 120 | 8 | **0.530573** | 0.004168 | 0 |
| NSGA-III | 120 | 6 | 0.530573 | 0.003352 | 0 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | 0 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | 0 |

**Conclusión real:** no hay ganador claro a 120 evaluaciones; los cuatro
empatan en hipervolumen 2D hasta la sexta cifra decimal y las diferencias están
en amplitud y uniformidad del frente (RVEA logra el mejor `spacing`). El
documento explica además por qué `hv_6d = None`: no hay punto de referencia 6D
acordado y calcularlo daría una comparación engañosa, y documenta tres
limitaciones concretas de `pymoo` 0.6.1 (MOEA/D exige `ref_dirs` explícitas
para >3 objetivos, no soporta restricciones nativamente y usa
`LoopwiseAlgorithm`, por lo que el presupuesto se corta desde el `Problem`).
Frente a Hafsa et al. (2023) —que hacen tuning de cinco MOEAs—, aquí el valor
está en el **diseño controlado y la honestidad del empate**, no en una medalla.

### X3 · Modo determinista 3/3 y presupuesto por evaluaciones

`docs/DETERMINISMO.md` demuestra por qué «fijar la semilla» no basta: el
optimizador principal corta por `time.monotonic()`, así que con la misma semilla
42 y el mismo límite nominal de 25 s produjo **1/3 repeticiones idénticas**
(frentes de 3, 14 y 7 soluciones; `hv_2d` de 0.5134 a 0.5306). El modo aditivo
`determinista` sustituye el reloj por **160 evaluaciones exactas**, ordena toda
iteración del modelo CP-SAT (`sorted`) para eliminar la dependencia de
`PYTHONHASHSEED`, usa `num_workers=1`, `random_seed` y
`max_deterministic_time=1.0` (unidad determinista de OR-Tools, *no* segundos de
pared) y cachea la semilla canónica:

| Modo | Repeticiones idénticas a la primera | `front_size` | `hv_2d` |
|---|---:|---:|---:|
| `evaluaciones` (160 eval.) | **3/3** | 18, 18, 18 | 0.5155098321033789 en las 3 |
| `reloj` (`time_limit=25.0`) | 1/3 | 3, 14, 7 | 0.513380… / 0.524878… / 0.530584… |

Además se verificó estabilidad entre procesos con `PYTHONHASHSEED=1`, `42` y
`777` (misma firma de semilla y mismos 18 vectores). La migración propuesta en
el documento es **aditiva** y no rompe los tests existentes. Límite declarado:
`max_deterministic_time` es reproducible para la misma versión de OR-Tools, no
garantiza identidad bit a bit entre versiones del solver. Ninguno de los
proyectos comparados en §1.5 publica una medición de este tipo.

### X4 · Procedencia pública mexicana sin inventar una institución

Mientras la mayoría de los trabajos académicos usa datos privados o benchmarks
históricos (Hafsa 2023, Moreira 2024, Oukhouya 2026, Antunes-Batista 2026),
aquí se separó con nitidez **optimización** de **ingesta real**:

- El optimizador corre sobre una instancia **100 % sintética** (`seed=42`, 26
  grupos, 61 sesiones, 220 alumnos, 14 docentes, 11 aulas, 30 reglas duras).
- `data/real/` contiene **57 filas públicas reales anonimizadas** de la UNAM
  Facultad de Ingeniería (semestre 2027-1, docentes `DOC-###`, sin PII de
  alumnos), con URL, fecha de consulta, normalización documentada y auditoría
  informativa de traslapes.
- Nivel 6 añade el puente (`puente_mexico.py`, `docs/PUENTE-REAL-MEXICO.md`):
  cada fuente mexicana se analiza **por separado**, se publica `cobertura_agregada`
  y `brecha_para_school_instance` (falta matrícula real por grupo, aforo del
  mismo plantel, disponibilidad docente, equipamiento por aula, días completos)
  y **no se construye una `SchoolInstance` falsa**.

La ventaja no es «tener datos reales de una prepa»: es **poder demostrar
exactamente qué se verificó y qué falta** para que un plantel real alimente el
modelo. Esa disciplina es la que permite a un reclutador confiar en las otras
cifras.

### X5 · Kit reutilizable con la misma auditoría fuera de la escuela

`docs/KIT-REUTILIZABLE.md` y `horarios_pareto/kit/` separan el vocabulario del
dominio del motor: dos plantillas —guardias hospitalarias en dos sedes y
aplicación de exámenes en aulas— se resuelven con **0 violaciones en las 30
reglas duras** y frentes de **46** y **43** soluciones (`seed=42`), con la misma
validación y el mismo contrato de ML. El kit declara sus límites en vez de
venderlos como virtud: bloques discretos de 9 posiciones, dos turnos fijos, un
actor fijo por tarea, colchón de un recurso libre por sede. Ninguno de los
proyectos de §1.5 ofrece un adaptador JSON genérico sobre un motor ya auditado
con esa explicitud de supuestos.

### X6 · Honestidad de resultados negativos: DL descartado, RL y LLM fuera de la decisión

ADR-3 entrena un MLP NumPy de 2 capas sobre **320 muestras / 62 features / 130
epochs** para estimar los objetivos y lo compite contra la media y LightGBM.
Resultado: **no supera a LightGBM**, la pérdida de validación empeora al final
(mientras la de entrenamiento baja, señal de sobreajuste) y
`uses_dl = False` en las **10/10 semillas** de `data/benchmark_semillas.json`.
También se documenta por qué **no se usa RL** (reglas estáticas y discretas,
sin simulador calibrado) y por qué el **LLM solo narra** cifras ya validadas con
sello de `grounding` (ADR-4, ADR-5).

Esto no contradice a Abgaryan et al. (2024), que entrenan LLMs con 120k
instancias de *job shop*, ni a Atias & Doychev (2025), que evalúan 11 LLMs en
un marco multiobjetivo: la conclusión está acotada a **nuestro volumen de
etiquetas y nuestro contrato de 0 violaciones**. La diferencia de portafolio
está en publicar el experimento que falló con sus MAE en
`data/resultados.json` en lugar de ocultarlo.

---

## 3. Dónde otros ganan y qué adaptar

> Aquí conviene bajar el ego a tierra. Un caso de estudio reproducible en CPU
> con 61 sesiones sintéticas **no es un producto escolar**. Si mañana una
> coordinación real pidiera desplegar esto, FET, UniTime, aSc, Untis y
> Timefold ganarían en casi todo lo que no es evidencia del método.

### 3.1 Dónde otros ganan (sin eufemismos)

| Actor | Ventaja real verificada | Por qué nos supera hoy |
|---|---|---|
| **FET** | Décadas de constraints institucionales (disponibilidad, descansos, gaps, cambios de edificio, salas preferidas), pesos 0–100 %, CSV/XML, español, GUI y ecosistema de visores/suplencias; versión 7.14.2 (28 dic 2026) | Nuestro catálogo de 30 reglas es fijo y está escrito para *una* preparatoria sintética; no hay perfil configurable por plantel ni UI de captura para administradores. |
| **UniTime** | Sistema web distribuido para múltiples departamentos, cursos + exámenes + eventos + seccionamiento de alumnos; soluciones parciales factibles y datasets públicos de benchmark | Nosotros no modelamos seccionamiento de estudiantes ni coordinación multi-departamental; una sola instancia, un solo turno par de 5 días × 9 bloques. |
| **Timefold / OptaPlanner** | Integración real en aplicaciones Java/Kotlin, ConstraintStreams, *live coding*, documentación, comunidad y edición Enterprise con soporte; quickstart escolar y de turnos | Nosotros ofrecemos JSON/Streamlit y sitio estático, sin API de producción, sin soporte ni operación multi-usuario. |
| **aSc / Untis** | Despliegue masivo (>200,000 escuelas según aSc; >30,000 instituciones y ISO 27001 según Untis), apps móviles, sustituciones, registro de clases, publicación a familias, diagnóstico y edición manual; en México y Chile hay distribuidores, teléfono, WhatsApp y capacitación | Cero despliegue institucional, cero soporte, cero publicación a familias, cero integración con control escolar; el "usuario" de la demo es quien lee el portafolio. |
| **SyncroTime / SyncroEdu (BE Academic)** | Acoplamiento a **normativa local** (en Chile: Ley 20.903, 21.625, 19.070, regla 65/35, horas PIE) y editor drag & drop con detección de topes | H01–H30 no incluyen normativa de ningún país ni regulación docente; la inspiración mexicana es documental, no un módulo legal. |
| **OR-Tools / Pyomo / Gurobi en investigación** | Escala y madurez de solver: Antunes-Batista et al. (2026) resuelven asignación de aulas con ~10,000 alumnos y >26,000 sesiones; Oukhouya et al. (2026) descomponen colegios reales en 3 fases CP-SAT | Nuestra instancia tiene 61 sesiones y corre con `time_limit=25.0 s` en CPU; el escalado medido (`escala.py`) usa **planteles disjuntos**, no un plantel gigante ni recursos compartidos entre sedes. |

### 3.2 Backlog de adaptaciones (priorizado por valor ÷ esfuerzo)

La lógica no es «copiar funciones hasta parecernos a aSc». Es tomar **ideas
concretas y comprobables** de los proyectos anteriores sin romper el contrato
congelado de `domain.py` ni la honestidad del portafolio.

| Prioridad | Adaptación (de quién) | Valor | Esfuerzo | Cómo encaja sin romper lo nuestro |
|---|---|---|---|---|
| **P0 · 1** | **Perfiles de reglas por institución + constraints personalizadas** (FET, Timefold ConstraintStreams, SyncroEdu) | **Alto**: convierte las 30 reglas fijas en un perfil declarativo (obligatorias / activables / parámetros de umbral) y abre la puerta a normativa local | **Bajo–medio**: capa de configuración sobre `validator` y `optimizer`, sin tocar `domain.py` | Un perfil `prepa-general` reproduce exactamente H01–H30 con 0 violaciones; un perfil `plantel-X` activa/desactiva reglas admitidas y declara en el reporte qué perfil se usó. Nunca se relaja una regla en silencio: el perfil es parte de la evidencia. |
| **P0 · 2** | **Importación masiva CSV/Excel + mapeo asistido** (FET CSV/XML, SyncroTime, `puente_mexico.esquema_importacion`) | **Alto**: es el paso que hoy impide alimentar el optimizador con datos reales mexicanos | **Bajo**: `ingesta_real.py` ya valida CSV, anonimiza a `DOC-###` y registra `Procedencia`; falta el adaptador de columnas y el reporte de brecha por campo | Reutilizar `esquema_importacion` y `brecha_para_school_instance` para generar un *preview* «campo → origen → disponible/falta» antes de correr `optimize()`. Sin mezclar filas de instituciones distintas. |
| **P0 · 3** | **Modo sombra + bitácora de cambios** (diagnóstico e historial de Untis, suplencias de aSc, `contingencia.py`) | **Alto**: permite a una coordinación comparar el frente contra el horario vigente *sin publicar nada*, y dejar registro de cada movimiento | **Bajo–medio**: `validator.validate()` ya audita horarios externos y `contingencia.py` ya produce diff de movimientos | Correr el frente en modo sombra sobre un horario vigente anonimizado, reportar `counts` por regla y delta de los 6 objetivos; añadir fecha, perfil y semilla a la bitácora. La autoridad sigue siendo humana. |
| **P1 · 4** | **Exportación y vistas para coordinación** (FET HTML/CSV, SyncroTime PDF/Excel, OpenTimetable Cloud OTF/SSO/WCAG) | **Medio**: hace que la alternativa elegida sea utilizable fuera de la demo | **Medio**: generadores de tablas por grupo/docente/aula, CSV para Excel y un visor accesible | Reutilizar `site/` y `build_site.py` como base de una exportación autocontenida; sin añadir dependencias externas en la página estática. |
| **P1 · 5** | **Descomposición por turno/edificio cuando CP-SAT no halla semilla** (UniTime multi-departamento, Oukhouya 2026 en 3 fases CP-SAT) | **Medio–alto**: ataca el límite de factibilidad declarado en ADR-1 | **Medio–alto**: requiere coordinar submodelos y revalidar globalmente | Mantener `validate().valid == True` como puerta obligatoria; documentar que la descomposición no equivale a un solo plantel gigante. |
| **P2 · 6** | **Escala con CP-SAT multi-worker / LNS nativa** (OR-Tools, Antunes-Batista 2026) | **Alto en producción, bajo en portafolio** | **Alto**: implicaría abandonar el modo 3/3 bit a bit o hacerlo opt-in | Explicitar el *trade-off* en vez de ocultarlo: modo determinista por evaluaciones para evidencia, modo multi-worker para escala, con la misma auditoría H01–H30 en ambos. |

**Qué NO conviene copiar:** la IA que edita datos de aSc sin una capa de
verificación (ADR-5: el LLM solo narra lo validado), las decenas de constraints
heredadas de FET sin un perfil que las justifique (inflation de reglas sin
evidencia mexicana), ni un marketplace de módulos de UNTIS antes de tener un
solo plantel real con datos anonimizados autorizados.

---

## 4. Fuentes verificadas (consulta: 2026-12-29)

Todas las URLs devolvieron HTTP 200 (o respuesta válida de la API / GitHub
API) al consultarlas. Para los artículos de Wiley, IEEE y Elsevier cuyas
páginas de editorial bloquean el acceso automatizado, la verificación de
título, año, autores, venue, DOI y resumen se hizo en **OpenAlex**; se incluye
tanto el DOI como el registro de OpenAlex para que cualquier lector pueda
contrastarlo.

### Proyectos y documentación técnica

1. FET — página principal (AGPL-3.0, versión 7.14.2, 28 dic 2026): https://lalescu.ro/liviu/fet/
2. FET — características (constraints, pesos, formatos, idiomas): https://lalescu.ro/liviu/fet/features.html
3. FET — herramientas y proyectos relacionados (AURORA, KHE, `fetrunner`, visores): https://lalescu.ro/liviu/fet/toolslinks.html
4. UniTime — sitio oficial (componentes, Apereo, ITC 2019): https://www.unitime.org/
5. UniTime — biblioteca CPSolver (búsqueda local sobre soluciones factibles parciales, LGPL): https://www.unitime.org/index.php?tab=1
6. UniTime — licencias (Apache 2.0 en 4.x, GPL-3.0 en 3.x): https://www.unitime.org/uct_license.php
7. UniTime — repositorio (GitHub API, 369 estrellas, Apache-2.0): https://github.com/UniTime/unitime
8. aSc TimeTables — sitio global (versión 2027, 5,000,000 posibilidades, sustituciones, IA): https://www.asctimetables.com/
9. aSc TimeTables — precios y prueba: https://www.asctimetables.com/a/des-prix
10. aSc Horarios México — sitio en español con contacto local: https://aschorarios.com/
11. Untis Timetabling — producto (criterios ponderados, varios resultados, diagnóstico): https://www.untis.com/en/timetabling-substitutions/timetabling
12. Untis — plataforma (>30,000 instituciones, ISO 27001, prueba de 3 meses): https://www.untis.com/en
13. Untis — ayuda en español: https://webhelp.untis.com/HTML/WebHelp/sp/untis/index.html
14. Timefold Solver (Apache 2.0, continuación de OptaPlanner): https://timefold.ai/solver
15. Timefold — quickstart *School Timetabling* (3 duras + 3 blandas): https://github.com/TimefoldAI/timefold-quickstarts/blob/stable/use-cases/school-timetabling/README.md
16. Timefold — blog *OptaPlanner continues as Timefold*: https://timefold.ai/blog/optaplanner-fork
17. OR-Tools — repositorio (GitHub API, Apache-2.0): https://github.com/google/or-tools
18. OR-Tools — ejemplo `shift_scheduling_sat.py`: https://github.com/google/or-tools/blob/stable/examples/python/shift_scheduling_sat.py
19. OR-Tools — `sat_parameters.proto` (`num_workers`, `random_seed`, `max_deterministic_time`): https://github.com/google/or-tools/blob/stable/ortools/sat/sat_parameters.proto
20. The CP-SAT Primer — capítulo de LNS: https://d-krupke.github.io/cpsat-primer/lns.html
21. Pyomo — documentación oficial: https://pyomo.readthedocs.io/en/stable/
22. PySCIPOpt — tutoriales oficiales: https://pyscipopt.readthedocs.io/en/latest/tutorials/
23. `rocristoi/openTimetables` (Python + OR-Tools, aula fija / docentes rotativos): https://github.com/rocristoi/openTimetables
24. `bonafide-ngo/opentimetable-cloud` (AGPL-3.0, OTF, SSO, WCAG 2.1 AA): https://github.com/bonafide-ngo/opentimetable-cloud
25. `briansimpo/pytimetable` (framework MIT de programación basada en restricciones): https://github.com/briansimpo/pytimetable
26. SyncroTime — generador en español: https://syncrotime.com/es/
27. BE Academic (Chile) — SyncroEdu (normativa) + SyncroTime (horarios): https://beacademics.com/
28. Alexia Educación (Chile) — distribuidor de GP-Untis: https://alexiaeducacion.cl/untis/
29. SIIAU — Universidad de Guadalajara: https://siiau.udg.mx/
30. EsculEasy — módulo de horarios escolares: https://softwarecontrolescolar.com.mx/horarios-escolares/

### Artículos y benchmarks (2023–2026)

31. Hafsa, Wattebled, Jacques & Jourdan (2023), *International Transactions in Operational Research*, DOI: https://doi.org/10.1111/itor.13276 · registro y resumen: https://openalex.org/works/W4324153641
32. Moreira & de Freitas (2024), IEEE ITHET, DOI: https://doi.org/10.1109/ithet61869.2024.10837617 · registro y resumen: https://openalex.org/works/W4406459954
33. Abgaryan, Harutyunyan & Cazenave (2024), *LLMs can Schedule*: https://arxiv.org/abs/2408.06993
34. Opris, Dang, Neumann & Sudholt (2024), *Runtime Analyses of NSGA-III on Many-Objective Problems*: https://arxiv.org/abs/2404.11433
35. Gu et al. (2025), *Computation* 13(1):10, DOI: https://doi.org/10.3390/computation13010010
36. Atias & Doychev (2025), IEEE ICAI, DOI: https://doi.org/10.1109/icai67591.2025.11325059 · registro y resumen: https://openalex.org/works/W7124179462
37. Oukhouya, Oukhouya & Azami Hassani (2026), *Scientific African*, DOI: https://doi.org/10.1016/j.sciaf.2026.e03806 · registro y resumen: https://openalex.org/works/W7249370872
38. Antunes-Batista et al. (2026), *Procedia Computer Science*, DOI: https://doi.org/10.1016/j.procs.2026.03.037 · preprint abierto: https://arxiv.org/abs/2612.17350 · registro: https://openalex.org/works/W7140220268

### Fuentes que no pudieron abrirse por completo

Por transparencia, **no se usó ninguna de ellas como evidencia de características
o cifras**; solo se mencionan como fragmentos indexados o se descartaron:

- `https://onlinelibrary.wiley.com/doi/full/10.1111/itor.13276` → **HTTP 403**
  (verificación de bot); el artículo se verificó por DOI + OpenAlex (fuente 31).
- `https://ieeexplore.ieee.org/document/10837617` y
  `https://ieeexplore.ieee.org/document/11325059` → **HTTP 202** con cuerpo
  vacío (challenge anti-bot); verificados por DOI + OpenAlex (fuentes 32 y 36).
- `https://www.sciencedirect.com/science/article/pii/S2468227626006319` y
  `https://www.sciencedirect.com/science/article/pii/S1877050926006290` →
  **HTTP 403**; metadatos y resúmenes verificados por OpenAlex (fuentes 37 y 38).
- `https://www.untis.at/en/products/untis-timetable-scheduling` → redirige a
  **HTTP 404**; se usó la página vigente `untis.com` (fuente 11).
- `https://www.grupologiclatam.com/productos/unticloud/` (UntiCloud, distribuidor
  LATAM de Untis) → **timeout de conexión**; solo apareció en el índice de
  búsqueda, por lo que **no se afirma ninguna característica suya**.
- `https://api.crossref.org/works/...` y `https://export.arxiv.org/api/query`
  devolvieron **HTTP 429** por límite de tasa; se usaron OpenAlex y las páginas
  `arxiv.org/abs/...` (HTTP 200) en su lugar.

---

## 5. Conclusión para quien lee esto en una entrevista

Un generador de horarios puede ser un producto (aSc, UNTIS, FET, UniTime), un
solver (OR-Tools, Timefold) o una línea de investigación (Hafsa 2023,
Antunes-Batista 2026). Este repositorio eligió ser **un caso de estudio
auditable**: demuestra que se pueden conciliar 30 reglas duras, 6 objetivos en
conflicto, 4 MOEAs comparados con el mismo presupuesto y 3 repeticiones bit a
bit idénticas, *y* que se puede decir en voz alta que el DL no funcionó, que los
datos del optimizador son sintéticos y que un plantel real aún necesita recabar
matrícula, aforo y disponibilidad antes de encender el motor.

La madurez de un portafolio no se mide por cuántas herramientas afirma superar,
sino por si es capaz de señalar, con enlace verificable, **dónde otros ganan y
qué tendría que adaptar para dejar de ser un caso de estudio**. Esa es la
historia que cuenta este documento.
