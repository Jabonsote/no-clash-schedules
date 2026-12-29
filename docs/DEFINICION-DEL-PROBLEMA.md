# Definición del problema: horarios de una preparatoria de dos turnos

> **Caso de estudio independiente.** Este documento puede leerse sin abrir el código:
> explica el contexto, quién decide, qué se decide, qué queda fuera, cómo se modela el
> problema, qué significa «resolverlo» y qué ocurre cuando no hay solución.
> La notación matemática se traduce a palabras justo debajo de cada fórmula.
>
> **Aviso de datos:** la instancia ejecutada en este repositorio es **100 % sintética y
> reproducible** (`seed=42`). Las cifras citadas provienen de `data/resultados.json`;
> no representan a ninguna escuela real. Los dolores documentados en instituciones
> mexicanas están en [`docs/CASOS-REALES.md`](CASOS-REALES.md).

---

## 1. Contexto

Armar el horario de una preparatoria de dos turnos no es «rellenar una tabla». Es
asignar cada clase a un día, una hora y un salón, cumpliendo decenas de reglas que
no se pueden negociar (no dos clases en el mismo salón, no un profesor en dos
aulas a la vez, salón con lugares suficientes, laboratorio con el equipo correcto,
accesibilidad para quien la necesita, un aula libre para imprevistos), y al mismo
tiempo balanceando preferencias que compiten entre sí (menos huecos para alumnos,
menos caminatas, más gustos docentes, uso eficiente de salas y margen ante cambios).

En la práctica, el horario se construye a mano o con hojas de cálculo, se publica,
y después se parcha con cambios de último momento. Cuando un grupo cambia de
profesor o de salón, hay que revisar a mano si se pisó otra clase, si el salón
sigue teniendo cupo o si ahora un alumno tiene dos materias a la misma hora.
Los problemas aparecen en la reinscripción, en los laboratorios compartidos y en
la transición entre turnos.

Este proyecto propone un **proceso auditable**: primero garantizar que el horario
cumpla todas las reglas duras, y después ofrecer un **frente de alternativas
válidas** para que la coordinación académica elija con base en sus prioridades,
en lugar de recibir una sola respuesta impuesta.

### Instancia concreta usada en la corrida base

Los datos de `data/resultados.json` (`data_summary`, semilla 42) describen una
preparatoria ficticia con:

| Entidad | Cantidad |
|---|---:|
| Grupos | 26 |
| Sesiones de clase (`SessionSpec`) | 61 |
| Alumnos | 220 |
| Docentes | 14 |
| Aulas (incluidos laboratorios) | 11 |
| Cursos del catálogo | 15 |
| Eventos institucionales | 5 |
| Registros históricos de matrícula | 140 |
| Reglas duras verificadas | 30 |

La semana tiene **5 días** (lunes a viernes) y **9 bloques horarios** de 50
minutos. El turno matutino usa los bloques 0–3 (07:00–10:50); el bloque 4
(11:00–11:50) es de comida y limpieza, sin clases; el turno vespertino usa los
bloques 5–8 (13:00–16:50).

---

## 2. Actores y qué se decide

| Actor | Qué necesita | Qué hace en este sistema |
|---|---|---|
| **Alumnado** | Jornadas sin traslapes, sin huecos excesivos, con aforo y accesibilidad garantizados | Aporta inscripción por grupo (`student_ids`) y necesidades de accesibilidad; no interactúa directamente con el optimizador |
| **Docentes** | Carga razonable, disponibilidad respetada, pocos cambios de edificio, preferencias horarias atendidas | Declaran `unavailable`, `preferred`, `avoided`, topes de bloques y antigüedad |
| **Coordinación académica / servicios escolares** | Un horario publicable, sin violaciones, con alternativas para elegir y explicar | Define la oferta de grupos, aulas, eventos y reglas; elige un punto del frente y aprueba la publicación |
| **Dirección / protección civil** | Aforo respetado, salones de respaldo, evacuación y accesibilidad | Fija capacidades, edificios, aulas accesibles y el colchón mínimo de salas libres |
| **Sistema (`Horarios-Pareto`)** | Producir y auditar soluciones | Pronostica matrícula, construye horarios factibles, explora compromisos y entrega evidencia |

**Qué se decide:** para cada una de las 61 sesiones de clase, elegir **un día, un
bloque de inicio y un aula**. Esa tripleta es la única decisión del modelo; todo
lo demás (docente, grupo, duración, equipo requerido y alumnos inscritos) ya
viene dado por el catálogo de la instancia.

---

## 3. Alcance

### Incluido

- Programación semanal de sesiones de 1 o 2 bloques contiguos en dos turnos.
- Verificación de las 30 reglas duras `H01`–`H30` sobre cualquier horario, con
  detalle de regla, mensaje, sesiones implicadas y evidencia.
- Pronóstico de matrícula esperada por grupo a partir del historial, con comparación
  honesta contra una línea base y fallback si no mejora.
- Construcción de un primer horario factible y exploración de un frente de
  soluciones no dominadas en 6 objetivos.
- Exportación de resultados auditables (`data/resultados.json`) para la demo
  interactiva y la página estática.
- Extensiones de Nivel 2: reparación ante contingencias, explicación verificada y
  medición de escala por planteles independientes.

### Excluido

- **Datos reales de alumnos, docentes o instituciones**: no hay nombres ni
  matrículas reales en el repositorio; la inspiración documentada está en
  [`docs/CASOS-REALES.md`](CASOS-REALES.md).
- **Asignación automática de alumnos a grupos ni diseño de malla curricular**: los
  grupos, sus alumnos y sus prerrequisitos son datos de entrada.
- **Calendario anual, exámenes, pagos, transporte ni nómina**: solo se modelan
  eventos institucionales que bloquean franjas (`SchoolEvent`).
- **Optimización en un solo plantel gigante ni acoplamiento entre sedes**: la
  escala se mide replicando planteles disjuntos (ver `docs/DECISIONES.md`, ADR-7).
- **Decisiones tomadas por un modelo de lenguaje**: el LLM, si se usa, solo narra
  cifras ya validadas; nunca asigna clases ni certifica factibilidad.

---

## 4. Modelo: conjuntos, parámetros y variables

La notación sigue [`docs/FORMULACION.md`](FORMULACION.md), que contiene las
ecuaciones completas. Aquí se da la versión legible.

### 4.1 Conjuntos

| Notación | Significado en palabras |
|---|---|
| $D=\{0,1,2,3,4\}$ | Los 5 días de la semana (lunes a viernes). |
| $B=\{0,\dots,8\}$ | Los 9 bloques horarios del día; el bloque 4 es comida/limpieza. |
| $T_M=\{0,1,2,3\}$, $T_V=\{5,6,7,8\}$ | Bloques permitidos en el turno matutino y vespertino. |
| $S$ | Las 61 sesiones que hay que programar, índice $s$. |
| $G$ | Los 26 grupos (curso + turno + docente), índice $g$. |
| $P$ | Los 14 docentes, índice $p$. |
| $R$ | Las 11 aulas, índice $r$; $R^{\mathrm{lab}}\subset R$ son los laboratorios. |
| $A$ | Los 220 alumnos, índice $a$; $A_g$ son los alumnos del grupo $g$. |
| $E$ | Los 5 eventos institucionales, índice $e$. |

Cada sesión $s$ pertenece a un grupo $g(s)$, dura $\delta_s\in\{1,2\}$ bloques
contiguos y puede exigir laboratorio ($\ell_s=1$).

*En palabras:* una «sesión» es una unidad de clase que hay que colocar; un
«grupo» es el curso con su lista de alumnos y su docente; un «evento» es una
franja reservada (por ejemplo Consejo Técnico o parciales).

### 4.2 Parámetros principales

| Notación | Significado en palabras |
|---|---|
| $\hat n_g$ | Matrícula **esperada** del grupo $g$: sale del modelo de demanda o de la línea base; sustituye a la matrícula declarada para revisar aforo |
| $c_r$, $\beta_r$, $\mathcal{E}_r$, $\alpha_r$, $\theta_r$ | Aforo, edificio, equipo, accesibilidad y turnos habilitados del aula $r$ |
| $U_p$ | Franjas en que el docente $p$ no está disponible |
| $P_p^{+}$, $P_p^{-}$ | Franjas que el docente prefiere y que evita |
| $\bar b_p^{d}$, $\bar b_p^{w}$ | Máximo de bloques por día y por semana del docente $p$ |
| $\omega_a$ | Vale 1 si el alumno $a$ requiere aula accesible |
| $T^e$, $\mathcal{G}_e$ | Día/bloque y grupos afectados por el evento $e$ |

*En palabras:* los parámetros son los datos fijos del problema: cuántos alumnos se
esperan, qué tiene cada salón, cuándo puede trabajar cada profesor y qué franjas
ya están ocupadas por eventos. $\hat n_g$ se acota a matrículas enteras entre el
mínimo del grupo y la capacidad de algún aula; por eso el pronóstico nunca puede
inventar un grupo que no cabe en ningún salón.

### 4.3 Variable de decisión

$$
x_{s,d,b,r}\in\{0,1\},
\qquad
x_{s,d,b,r}=1 \iff \text{la sesión } s \text{ inicia el día } d,\ \text{bloque } b,\ \text{en el aula } r.
$$

*En palabras:* $x_{s,d,b,r}$ es una respuesta sí/no: «¿pongo la clase $s$ el día
$d$, a partir del bloque $b$, en el salón $r$?». Hay que valer 1 exactamente una
vez por sesión. El inicio solo se permite si todos los bloques de la sesión caen
dentro del turno del grupo:

$$
\mathcal{T}_s=\Big\{(d,b):\ d\in D,\ \{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}}\Big\}.
$$

*En palabras:* una clase de 2 bloques no puede empezar en el bloque 3 de la
mañana (cruzaría la comida) ni en el bloque 8 de la tarde (se saldría del día).
A partir de $x$ se derivan tres ocupaciones auxiliares: $y_{d,b,r}$ (¿está
ocupada el aula $r$?), $q_{p,d,b}$ (¿está impartiendo clase el docente $p$?) y
$z_{a,d,b}$ (¿tiene clase el alumno $a$?). Todas suman las sesiones que cubren
ese bloque, incluidas las que empezaron un bloque antes.

---

## 5. Las 30 reglas duras, por familias

Una **regla dura** es una condición que no se puede romper ni compensar: un
horario con una sola violación no es válido, aunque sea muy bueno en los
objetivos. `validator.HARD_RULES` es la lista normativa exacta y `validate()`
devuelve `hard_checked=30` junto con `counts` por regla y la evidencia de cada
violación (`rule`, `message`, `session_ids`, `evidence`).

| Familia | Códigos | Qué protege en palabras |
|---|---|---|
| **A. Integridad del catálogo** | H01, H19, H20, H21, H22 | Ninguna clase falta ni se repite; los cursos, prerrequisitos, turnos y matrículas mínimas son coherentes; no hay docentes fuera del catálogo |
| **B. Sin traslapes** | H02, H03, H04, H14 | Ningún salón, docente, grupo ni alumno tiene dos clases al mismo tiempo |
| **C. Salón, aforo y equipo** | H05, H06, H07, H16, H23, H27, H30 | El aula tiene lugares, equipo, turno y accesibilidad adecuados; los laboratorios no se saturan ni se usan para teoría |
| **D. Tiempo y jornadas** | H11, H15, H18, H24, H25, H26, H28 | Cada grupo está en su turno, la comida queda libre, las sesiones de 2 bloques no se parten y nadie acumula jornadas excesivas |
| **E. Docentes** | H08, H09, H13, H22 | Se respetan indisponibilidad y carga máxima, y un profesor no cruza edificios entre clases seguidas ni más de una vez al día |
| **F. Calendario, transición y colchón** | H10, H12, H17, H29 | Eventos institucionales despejan franjas, hay limpieza entre turnos, queda un aula libre por edificio y bloque, y los alumnos de primer semestre no corren entre edificios |

### Catálogo completo H01–H30 en lenguaje llano

| Código | Regla (resumen legible, alineado con `validator.HARD_RULES`) |
|---|---|
| **H01** | Cada sesión del catálogo se asigna exactamente una vez, con día, bloque, duración, grupo, docente e instancia válidos. |
| **H02** | Ninguna sala tiene dos sesiones simultáneas, incluidas las de 2 bloques. |
| **H03** | Ningún docente imparte dos sesiones simultáneas. |
| **H04** | Ningún grupo recibe dos sesiones simultáneas. |
| **H05** | El aforo del salón es ≥ la matrícula esperada del grupo (`forecast` o matrícula declarada). |
| **H06** | El equipo académico exigido por el curso existe en el salón asignado. |
| **H07** | Una sesión que requiere laboratorio usa aula de laboratorio con su equipo y 2 bloques contiguos; una sesión sin laboratorio no ocupa un laboratorio. |
| **H08** | Ninguna sesión de un docente cae en sus bloques `unavailable`. |
| **H09** | La carga de un docente no supera `max_blocks_day` ni `max_blocks_week`. |
| **H10** | Ninguna sesión se programa durante un `SchoolEvent` aplicable (todos, turno o grupos listados). |
| **H11** | Cada sesión usa solo bloques de `TURNS[group.turno]` y nunca el bloque 4. |
| **H12** | Una sala no encadena una sesión matutina que termina en el bloque 3 con una vespertina que inicia en el bloque 5 del mismo día. |
| **H13** | Un docente no cambia de edificio entre sesiones en bloques consecutivos del mismo día. |
| **H14** | Ningún alumno aparece en dos sesiones simultáneas derivadas de `group.student_ids`. |
| **H15** | Ningún alumno supera 6 bloques lectivos en un mismo día. |
| **H16** | Si un alumno requiere aula accesible, todas las sesiones de su grupo ocurren en aulas accesibles. |
| **H17** | Queda al menos 1 aula libre por edificio y bloque lectivo compatible con el turno. |
| **H18** | Una sesión de 2 bloques no cruza el bloque 4 ni cambia de turno. |
| **H19** | Todo grupo de semestre > 1 tiene declarados en el catálogo los cursos de su tronco (`Course.prerequisites`). |
| **H20** | Ningún grupo se imparte en un turno distinto al de sus alumnos. |
| **H21** | La matrícula esperada alcanza `min_enrollment` para mantener abierto el grupo. |
| **H22** | El docente existe en el catálogo y no acumula 2 o más cambios de edificio en un día. |
| **H23** | El turno del aula es compatible con el turno del grupo. |
| **H24** | Ningún grupo tiene más de 3 sesiones en un mismo día. |
| **H25** | Los grupos de 3.er semestre tienen al menos un día sin clase. |
| **H26** | El bloque 4 (comida y limpieza) permanece libre de clases. |
| **H27** | Ninguna sala supera 6 bloques lectivos ocupados en un mismo día. |
| **H28** | Todo docente tiene al menos un día sin clase en la semana. |
| **H29** | Los alumnos de 1.er semestre no cambian de edificio en bloques consecutivos del mismo día. |
| **H30** | Ningún aula de laboratorio imparte más de 2 sesiones de laboratorio en un mismo día. |

El conjunto factible $\mathcal{F}$ es el de todos los horarios que cumplen
H01–H30. *En palabras:* $\mathcal{F}$ es la lista de horarios «publicables»;
cualquier otro se descarta y se documenta con su violación concreta.

---

## 6. Los 6 objetivos y por qué pelean

Todos los objetivos se **minimizan**. `objectives.evaluate()` devuelve valores
crudos y `objectives.normalize()` los lleva a un vector $v(x)\in[0,1]^6$ con
cotas fijas de la instancia, para poder compararlos sin depender de la corrida.

| # | Nombre en código | Qué mide, en palabras | Dirección |
|---|---|---|---|
| O1 | `huecos_alumno` | Promedio de bloques vacíos entre la primera y la última clase de cada alumno y día | Minimizar |
| O2 | `preferencias_docente` | Penalización por bloques evitados, bloques preferidos no usados y bloques extremos para docentes antiguos | Minimizar |
| O3 | `traslados` | Cambios de edificio de docentes y alumnos, y cambios de salón del grupo entre clases seguidas | Minimizar |
| O4 | `equidad_carga` | Desigualdad de carga entre días y entre docentes | Minimizar |
| O5 | `eficiencia_salas` | Desperdicio de aforo (salón demasiado grande para el grupo) y laboratorios ociosos | Minimizar |
| O6 | `fragilidad` | Falta de aulas y docentes libres de respaldo si cambia la matrícula o falla algo | Minimizar |

### Conflicto y frente de Pareto

No existe un horario óptimo en los seis a la vez. Algunos pares en tensión:

- **O1 ↔ O2:** compactar la jornada del alumno obliga a usar bloques contiguos que
  pueden ser justo los que un docente evita.
- **O3 ↔ O5:** mantener a todos en un mismo edificio evita caminatas, pero deja
  ocioso el otro edificio y obliga a usar salones con aforo menos ajustado.
- **O5 ↔ O6 (el conflicto más fuerte):** asignar siempre el salón más justo
  maximiza eficiencia, pero elimina el margen de aforo si sube la matrícula o si
  se necesita reubicar una clase.

Por eso se busca un **frente de Pareto**: el conjunto de horarios factibles
$\mathcal{P}$ tales que ningún otro horario es mejor o igual en los seis
objetivos y estrictamente mejor en al menos uno.

$$
\mathcal{P}=\Bigl\{x\in\mathcal{F}:\ \nexists\,x'\in\mathcal{F}\ :\
v_i(x')\le v_i(x)\ \forall i,\ \exists j:\ v_j(x')<v_j(x)\Bigr\}.
$$

*En palabras:* un horario está en el frente si para mejorarlo en cualquier
objetivo habría que empeorar al menos otro. No hay un ganador único; la
coordinación elige el punto del frente que prefiera (con pesos o selección
directa en la demo). En la corrida base (semilla 42) el frente tiene **33
soluciones** no dominadas.

---

## 7. Qué significa «resolver» y criterios de aceptación

Decimos que el sistema **resolvió** una instancia solo cuando se cumplen las
tres condiciones siguientes, en este orden:

1. **Cero violaciones duras (`validate().valid == True`).** Las 30 reglas se
   verifican con el mismo `forecast` usado para optimizar, sobre las 61 sesiones,
   y `ValidationReport.total_violations == 0`. Ningún objetivo puede compensar
   una regla rota. En la corrida base: **485 violaciones** en la línea base
   artesanal (greedy first-fit sin validar) → **0** en la mejor solución.
2. **Frente no dominado con evidencia de calidad.** El optimizador devuelve un
   frente de soluciones factibles (`front_size ≥ 4`; tamaño exacto en `data/resultados.json`),
   todas revalidadas, con métricas reportadas: evaluaciones (121), tasa de
   factibilidad (0.7438), hipervolumen 2D normalizado (0.5270 sobre
   `eficiencia_salas` y `fragilidad`) y espaciamiento (0.005865).
3. **Explicación auditable.** Todo número y toda afirmación debe rastrearse a
   `data/resultados.json`: `counts` por regla, `violations` con `session_ids` y
   `evidence`, `raw_objectives` y `objective_vector` de cada solución del frente,
   `strategy`, `evaluations`, y las decisiones de ML y DL (`uses_model`,
   `uses_dl`) con sus MAE y corte temporal. La validación la hace el código; un
   LLM solo puede narrar esos hechos, nunca inventarlos ni certificarlos.

Criterio adicional de honestidad: los resultados negativos también se reportan.
En la corrida base el surrogate de DL se **descartó** porque no superó a
LightGBM (ver `docs/DECISIONES.md`, ADR-3), y la línea base se publica con sus
485 violaciones sin disfrazarla.

---

## 8. Caso límite: ¿qué pasa si la instancia es infactible?

Una instancia es **infactible** cuando no existe ninguna asignación $(d,b,r)$
que cumpla H01–H30; por ejemplo, si no hay suficientes aulas accesibles, si el
pronóstico de matrícula rebasa todos los aforos disponibles o si los eventos y
la indisponibilidad docente dejan sin espacio a una sesión obligatoria.

El comportamiento del sistema es explícito y no inventa soluciones:

1. `build_cpsat_feasible()` devuelve `None` cuando CP-SAT prueba infactibilidad
   (o agota su presupuesto de tiempo sin encontrar semilla, caso que se reporta
   como `NONE`, no como éxito).
2. `optimize()` marca `cpsat_status = "INFEASIBLE"` y hace un último intento de
   reparar la línea base (`BASELINE_REPAIR`). Si tampoco hay semilla válida,
   devuelve `front = []`, `validated = False` y `metrics.reason =
   "sin_semilla_factible"`, sin soluciones ni `violations_best`.
3. `run_pipeline()` lanza `RuntimeError("El optimizador no devolvió ninguna
   solución en el frente de Pareto.")` y **no escribe un `resultados.json` con
   datos falsos**. Tampoco se relajan reglas duras en silencio para «salir del
   paso».

**Qué hacer entonces:** corregir los datos de entrada con la autoridad académica
(añadir aulas o laboratorios, revisar disponibilidades, ajustar eventos o
matrícula mínima), ampliar `time_limit` si el problema era de tiempo, o
descomponer la instancia por turnos/edificios. Nunca bajar el listón de H01–H30:
esa es precisamente la garantía que hace auditable al horario.

---

## 9. Mapa del repositorio para profundizar

| Pregunta | Documento / código |
|---|---|
| ¿De dónde salen estos dolores en instituciones mexicanas? | [`docs/CASOS-REALES.md`](CASOS-REALES.md) |
| ¿Cuáles son las ecuaciones exactas y la matriz de conflictos? | [`docs/FORMULACION.md`](FORMULACION.md) |
| ¿Cómo se conectan las capas y dónde se cargan datos reales? | [`docs/ARQUITECTURA.md`](ARQUITECTURA.md) |
| ¿Por qué se eligió cada técnica y cuándo se revertiría? | [`docs/DECISIONES.md`](DECISIONES.md) |
| Fuente ejecutable de reglas y objetivos | `horarios_pareto/validator.py`, `horarios_pareto/objectives.py` |
| Construcción del frente | `horarios_pareto/optimizer.py` |
| Resultados verificables de la corrida base | `data/resultados.json` (semilla 42) |
