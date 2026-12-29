# Formulación matemática y método híbrido

Este documento describe el problema de horarios de la preparatoria sintética de
`Horarios-Pareto`, sus 30 restricciones duras, sus seis objetivos en conflicto y
el mapa de decisión de técnicas. La fuente de verdad ejecutable es `HARD_RULES` y
`validate()` en `horarios_pareto/validator.py`, y `OBJECTIVE_NAMES` y `evaluate()`
en `horarios_pareto/objectives.py`; la notación de abajo formaliza esas reglas
para que cualquier horario pueda auditarse a mano y con código.

---

## 1. Definición formal del problema

### 1.1 Conjuntos

| Símbolo | Conjunto | Significado en el dominio |
|---|---|---|
| $D=\{0,1,2,3,4\}$ | días | Lunes a viernes (`DAYS`), índice $d$ |
| $B=\{0,\dots,8\}$ | bloques lectivos | 9 franjas horarias (`BLOCK_TIMES`), índice $b$ |
| $B^{M}=\{0,1,2,3\}$ | turno matutino | 07:00–10:50 |
| $B^{V}=\{5,6,7,8\}$ | turno vespertino | 13:00–16:50 |
| $\{4\}$ | comida y limpieza | franja no lectiva que separa los turnos |
| $S$ | sesiones | unidades indivisibles de clase (`SessionSpec`), índice $s$ |
| $G$ | grupos | cursos-asignatura con turno y docente (`Group`), índice $g$ |
| $P$ | docentes | personal académico (`Professor`), índice $p$ |
| $R$ | aulas | salas y laboratorios (`Room`), índice $r$; $R^{\mathrm{lab}}\subset R$ |
| $E$ | eventos | Consejo Técnico, parciales, tutorías (`SchoolEvent`), índice $e$ |
| $A$ | alumnos | estudiantes matriculados (`Student`), índice $a$ |

Cada sesión $s\in S$ pertenece a un único grupo $g(s)\in G$ y tiene duración
$\delta_s\in\{1,2\}$ bloques contiguos y un indicador $\ell_s\in\{0,1\}$ de si
requiere laboratorio. El grupo $g$ tiene turno $\tau_g\in\{M,V\}$, docente
$p(g)\in P$, matrícula observada $n_g$, matrícula mínima $n_g^{\min}$, semestre
$\sigma_g$ y conjunto de alumnos $A_g\subseteq A$. Una reunión $m$ es una
asignación concreta $(s,d,b,r)$ con bloques $b,\dots,b+\delta_s-1$.

### 1.2 Parámetros

| Parámetro | Definición |
|---|---|
| $\hat n_g$ | matrícula **esperada/pronosticada** del grupo $g$ (salida de `ml_demanda` o del baseline, acotada a $[n_g^{\min},\,\max_r c_r]$); sustituye a $n_g$ para el chequeo de aforo |
| $c_r$ | aforo del aula $r$ (`Room.capacity`) |
| $\beta_r$ | edificio del aula $r$ (`Room.building`) |
| $\mathcal{E}_r$ | equipo instalado en el aula $r$ (`Room.equipment`) |
| $\alpha_r\in\{0,1\}$ | $1$ si el aula $r$ es accesible (`Room.accessible`) |
| $\theta_r\subseteq\{M,V\}$ | turnos habilitados para el aula $r$ (`Room.turno`, `"MV"` = ambos) |
| $\mathcal{E}_c$ | equipo exigido por el curso $c$ (`Course.equipment`) |
| $\Pi_c$ | prerrequisitos del curso $c$ (`Course.prerequisites`) |
| $U_p\subseteq D\times B$ | franjas en que el docente $p$ no está disponible |
| $P_p^{+}, P_p^{-}\subseteq D\times B$ | franjas preferidas y evitadas por el docente $p$ |
| $\bar b_p^{d}, \bar b_p^{w}$ | carga máxima de bloques por día y por semana del docente $p$ |
| $\omega_a\in\{0,1\}$ | $1$ si el alumno $a$ requiere aula accesible |
| $\tau_a$ | turno del alumno $a$ (`Student.turno`) |
| $T^e\subseteq D\times B$, $\mathcal{G}_e\subseteq G$ | franja y grupos afectados por el evento $e$ (`SchoolEvent.scope`) |
| $b_{\text{limpieza}}=4$ | bloque de comida y limpieza entre turnos |

### 1.3 Variables de decisión y dominio de $(d,b)$

$$
x_{s,d,b,r}\in\{0,1\},
\qquad
x_{s,d,b,r}=1 \iff \text{la sesión } s \text{ inicia el día } d,\ \text{bloque } b,\ \text{en el aula } r.
$$

El **dominio factible de inicio** de cada sesión está restringido por turno y
duración:

$$
\mathcal{T}_s=\Big\{(d,b): d\in D,\ \{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}}\Big\},
\qquad
T_M=\{0,1,2,3\},\quad T_V=\{5,6,7,8\}.
$$

Esto impide por construcción que una sesión cruce el bloque 4 de comida/limpieza
o invada el turno opuesto. El dominio completo de la variable es

$$
\mathcal{X}=\Big\{(s,d,b,r): s\in S,\ (d,b)\in\mathcal{T}_s,\
\tau_{g(s)}\in\theta_r,\
\ell_s=1\Rightarrow r\in R^{\mathrm{lab}}\Big\}.
$$

A partir de $x$ se define la **ocupación** de un aula en un bloque (sumando las
sesiones que lo cubren, inicien ahí o vengan de bloques anteriores):

$$
y_{d,b,r}=\sum_{s\in S}\ \sum_{k=\max(0,\,b-\delta_s+1)}^{b} x_{s,d,k,r}\in\{0,1\},
$$

y la ocupación agregada de docentes, grupos y alumnos:

$$
q_{p,d,b}=\sum_{s:\,p(g(s))=p}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r},
\qquad
z_{a,d,b}=\sum_{s:\,a\in A_{g(s)}}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r}.
$$

---

## 2. Restricciones duras (H01–H30)

Toda solución aceptada debe cumplir **0 violaciones** en `validate()`. Cualquier
violación se reporta con `rule`, `message`, `session_ids` y `evidence`, y se
contabiliza en `ValidationReport.counts`. El conjunto factible es
$\mathcal{F}=\{x:\ \text{H01–H30}\}$; una violación nunca se compensa con un
buen valor de un objetivo.

**H01 — Sesiones completas y válidas.** Cada sesión del catálogo se programa
exactamente una vez, con clave de dict igual a `session_id`, duración, grupo,
docente, día y bloques válidos:

$$
\sum_{(d,b,r):\,(s,d,b,r)\in\mathcal{X}} x_{s,d,b,r}=1
\quad \forall s\in S,
\qquad
\delta_m=\delta_s,\ g(m)=g(s),\ p(m)=p(g(s)),\ \text{Schedule.instance\_id}=\text{instance.id}.
$$

*En palabras:* no puede faltar ni repetirse ninguna clase, y cada reunión debe
apuntar a una sesión, grupo, docente e instancia que existan.

**H02 — Sin traslape de sala.** Un aula alberga a lo sumo una sesión por bloque:

$$
y_{d,b,r}\le 1 \quad \forall d\in D,\ b\in B,\ r\in R.
$$

*En palabras:* dos clases nunca comparten el mismo aula a la misma hora,
incluidas las sesiones de 2 bloques.

**H03 — Sin traslape de docente.** Un docente imparte a lo sumo una sesión por
bloque:

$$
q_{p,d,b}\le 1 \quad \forall p\in P,\ d\in D,\ b\in B.
$$

*En palabras:* ningún profesor puede estar en dos aulas al mismo tiempo.

**H04 — Sin traslape de grupo.** Un grupo tiene a lo sumo una sesión por bloque:

$$
\sum_{s\in S_g}\sum_{k=\max(0,\,b-\delta_s+1)}^{b}\sum_r x_{s,d,k,r}\le 1
\quad \forall g\in G,\ d\in D,\ b\in B.
$$

*En palabras:* un grupo no puede recibir dos materias a la vez.

**H05 — Aforo suficiente.** La matrícula esperada no supera la capacidad del
aula asignada:

$$
\hat n_{g(s)}\,x_{s,d,b,r}\le c_r
\quad \forall (s,d,b,r)\in\mathcal{X}.
$$

*En palabras:* el salón debe tener lugares para todos los alumnos esperados; se
usa el pronóstico $\hat n_g$ cuando el pipeline lo activa.

**H06 — Equipo académico requerido.** El equipo no de laboratorio exigido por
el curso debe estar en el aula:

$$
\{e\in\mathcal{E}_{c(g(s))}:\ e\ \text{no es de laboratorio}\}\subseteq\mathcal{E}_r
\quad \text{si } x_{s,d,b,r}=1.
$$

*En palabras:* proyector, pizarrón o equipo especial del curso deben existir
realmente en el salón asignado.

**H07 — Laboratorio con dos bloques contiguos; laboratorio no para teoría.**

$$
\ell_s=1 \implies r\in R^{\mathrm{lab}},\ \delta_s=2,\ \text{bloques contiguos},\ 4\notin\{b,b+1\};
\qquad
\ell_s=0 \implies r\notin R^{\mathrm{lab}}.
$$

*En palabras:* la práctica va en laboratorio y ocupa 2 bloques seguidos dentro del
mismo turno; una sesión teórica no «secuestra» un laboratorio.

**H08 — Disponibilidad docente.** El docente no puede ser asignado en franjas
de indisponibilidad:

$$
x_{s,d,b,r}=0
\quad \text{si } (d,b+k)\in U_{p(g(s))}\ \text{para algún } k\in\{0,\dots,\delta_s-1\}.
$$

*En palabras:* si el profesor reportó `unavailable` (reunión, otro plantel,
licencia), no se le agenda clase ahí.

**H09 — Carga máxima docente.** Los bloques asignados por día y por semana no
rebasan los topes del contrato:

$$
|\{b:\ q_{p,d,b}=1\}|\le \bar b_p^{d}\ \forall p,d,
\qquad
\sum_{d\in D}|\{b:\ q_{p,d,b}=1\}|\le \bar b_p^{w}\ \forall p.
$$

*En palabras:* nadie tiene jornadas infinitas ni más bloques semanales de los
permitidos.

**H10 — Eventos institucionales.** En la franja $T^e$ de un evento aplicable no
se programa ninguna sesión de los grupos afectados:

$$
x_{s,d,b,r}=0
\quad \forall e\in E,\ (d,b)\in T^e,\ s\in S_g,\ g\in\mathcal{G}_e,
$$

donde $\mathcal{G}_e=G$ si `scope="all"`, los grupos del turno si `scope` es un
turno, y `event.group_ids` si el evento es por grupo.

*En palabras:* Consejo Técnico, parciales y tutorías despejan exactamente las
franjas y los grupos que les corresponden.

**H11 — Turno correcto.** Todas las sesiones de un grupo caen dentro de
$T_{\tau_g}$ y nunca en el bloque 4:

$$
\{b,\dots,b+\delta_s-1\}\subseteq T_{\tau_{g(s)}},\qquad 4\notin\{b,\dots,b+\delta_s-1\}
\quad \text{si } x_{s,d,b,r}=1.
$$

*En palabras:* un grupo matutino no recibe clases por la tarde y viceversa; a
las 11:00 no hay clase.

**H12 — Buffer entre turnos en la misma sala.** Un aula que termina una sesión
matutina en el bloque 3 no puede iniciar una vespertina en el bloque 5 del mismo
día:

$$
\neg\Big(\exists m_M:\ \tau_{g(m_M)}=M,\ m_M.\text{end\_block}=3
\ \land\ \exists m_V:\ \tau_{g(m_V)}=V,\ m_V.\text{block}=5\Big)
\quad \text{en el mismo }(d,r).
$$

*En palabras:* el bloque 4 de comida/limpieza se reserva para despejar y asear
el salón antes de que entre el otro turno.

**H13 — Sin salto de edificio docente en bloques consecutivos.** Si un docente
imparte clases en los bloques $b$ y $b+1$ del mismo día, ambas son en el mismo
edificio:

$$
\beta_{r(p,d,b)}=\beta_{r(p,d,b+1)}
\quad \text{si } q_{p,d,b}=q_{p,d,b+1}=1 .
$$

*En palabras:* un profesor no cruza de un edificio a otro entre dos clases
seguidas, porque no alcanzaría a caminar.

**H14 — Sin traslape de alumnos.** Un alumno no aparece en dos sesiones
simultáneas, aunque pertenezcan a grupos distintos:

$$
z_{a,d,b}\le 1 \quad \forall a\in A,\ d\in D,\ b\in B.
$$

*En palabras:* si un alumno está inscrito en dos grupos (optativa y taller),
sus horarios no se pisan.

**H15 — Tope de bloques diarios por alumno.** La jornada lectiva de cualquier
alumno no rebasa 6 bloques por día:

$$
\sum_{b\in B\setminus\{4\}} z_{a,d,b}\le 6 \quad \forall a\in A,\ d\in D.
$$

*En palabras:* se evitan jornadas excesivas para los estudiantes.

**H16 — Accesibilidad.** Si un alumno del grupo requiere aula accesible, todas
las sesiones de ese grupo se imparten en aulas accesibles:

$$
\omega_a=1,\ a\in A_{g(s)},\ x_{s,d,b,r}=1 \implies \alpha_r=1 .
$$

*En palabras:* un alumno que requiere rampa o elevador nunca es enviado a un
salón inaccesible.

**H17 — Colchón de aulas libres.** En cada edificio y cada bloque lectivo
compatible con el turno queda al menos un aula libre:

$$
\sum_{r\in\mathcal{R}_{\beta,\tau}}\bigl(1-y_{d,b,r}\bigr)\ge 1
\quad \forall d\in D,\ b\in B\setminus\{4\},\ \beta,\ \tau=\text{turno}(b),
$$

donde $\mathcal{R}_{\beta,\tau}=\{r\in R:\ \beta_r=\beta,\ \tau\in\theta_r\}$.

*En palabras:* no se llenan todos los salones de un edificio a la vez; siempre
queda uno libre para una reposición o emergencia.

**H18 — Sesiones de 2 bloques sin cruzar comida ni turno.** Para $\delta_s=2$:

$$
\{b,b+1\}\cap\{4\}=\varnothing,\qquad
\{b,b+1\}\subseteq B^M\ \text{o}\ \{b,b+1\}\subseteq B^V.
$$

*En palabras:* una clase de dos bloques es un bloque contiguo dentro de un solo
turno; nunca se parte con la comida en medio.

**H19 — Prerrequisitos en el catálogo.** Todo curso de semestre $>1$ tiene sus
prerrequisitos declarados en el catálogo de cursos:

$$
\sigma_{c(g)}>1 \implies \Pi_{c(g)}\subseteq C .
$$

*En palabras:* la malla curricular de los grupos de semestres avanzados está
completa y referencia cursos que existen.

**H20 — Turno coherente con los alumnos.** Todos los alumnos de un grupo
pertenecen al turno del grupo:

$$
a\in A_g \implies \tau_a=\tau_g .
$$

*En palabras:* no se mezcla a alumnos del turno matutino en un grupo vespertino
ni al revés.

**H21 — Matrícula mínima para abrir el grupo.** La matrícula esperada alcanza
el mínimo institucional:

$$
\hat n_g \ge n_g^{\min}\quad \forall g\in G.
$$

*En palabras:* si el pronóstico de demanda deja un grupo por debajo del mínimo,
la instancia se reporta como inviable para abrirlo; el forecast se acota a este
límite inferior al exportarse.

**H22 — Docente catalogado y tope de cambios de edificio.** Todo docente
asignado existe y acumula a lo sumo 1 cambio de edificio por día:

$$
p(m)\in P,\qquad
\Big|\big\{i:\ \beta_{r_i}\ne\beta_{r_{i+1}}\big\}\Big|\le 1
\quad \text{en la secuencia ordenada de reuniones de }(p,d).
$$

*En palabras:* no hay docentes fantasma y un profesor no andar «de un edificio
a otro» más de una vez al día.

**H23 — Compatibilidad de turno del aula.** El aula habilita el turno del grupo:

$$
x_{s,d,b,r}=0 \quad \text{si } \theta_r\ne\text{"MV"}\ \text{y}\ \tau_{g(s)}\notin\theta_r .
$$

*En palabras:* un salón asignado exclusivamente a la mañana no se usa en la
tarde, y viceversa.

**H24 — Tope diario de sesiones por grupo.** Un grupo imparte a lo sumo 3
sesiones en un mismo día:

$$
\sum_{s\in S_g}\sum_{b\in B}\sum_r x_{s,d,b,r}\le 3 \quad \forall g\in G,\ d\in D.
$$

*En palabras:* las materias se reparten en la semana, no se amontonan el lunes.

**H25 — Día libre para grupos de tercer semestre.** Un grupo de 3.er semestre
no tiene clases los 5 días:

$$
\sigma_{c(g)}=3 \implies \big|\{d:\ \exists s\in S_g,\ x_{s,d,\cdot,\cdot}=1\}\big|\le |D|-1 .
$$

*En palabras:* los grupos de tercer semestre conservan al menos un día libre
para estudio y tutorías.

**H26 — Bloque 4 libre de clases.** La franja de comida y limpieza permanece
vacía:

$$
y_{d,4,r}=0 \quad \forall d\in D,\ r\in R.
$$

*En palabras:* a las 11:00 no hay clases; se come y se limpian las aulas.

**H27 — Tope diario de bloques por sala.** Ningún aula supera 6 bloques
lectivos ocupados en un día:

$$
\big|\{b:\ y_{d,b,r}=1\}\big|\le 6 \quad \forall d\in D,\ r\in R.
$$

*En palabras:* se reserva margen diario en cada salón para mantenimiento y
eventos imprevistos.

**H28 — Al menos un día sin clase por docente.** Ningún docente imparte clases
los 5 días de la semana:

$$
\big|\{d:\ \exists b,r:\ q_{p,d,b}=1\}\big|\le |D|-1 \quad \forall p\in P.
$$

*En palabras:* todo profesor tiene al menos un día libre a la semana.

**H29 — Coherencia de edificio para alumnos de primer semestre.** Si un alumno
de 1.er semestre tiene clases en bloques consecutivos del mismo día, ambas son
en el mismo edificio:

$$
\omega^{(1)}_a=1,\ b_2=b_1+1 \implies \beta_{r(a,d,b_1)}=\beta_{r(a,d,b_2)} .
$$

*En palabras:* a los estudiantes de ingreso se les evita correr entre edificios
entre dos clases seguidas.

**H30 — Tope de sesiones de laboratorio por día.** Un laboratorio imparte a lo
sumo 2 sesiones de laboratorio en el mismo día:

$$
\sum_{s:\,\ell_s=1}\sum_{b} x_{s,d,b,r}\le 2 \quad \forall d\in D,\ r\in R^{\mathrm{lab}}.
$$

*En palabras:* se evita saturar un laboratorio durante toda la jornada.

> Nota de auditoría: la lista normativa exacta (código → descripción) está en
> `validator.HARD_RULES`; `validate()` la ejecuta y devuelve `hard_checked=30`.

---

## 3. Objetivos (todos se **minimizan**)

`objectives.OBJECTIVE_NAMES` fija el orden del vector normalizado
$v(x)=(v_1,\dots,v_6)\in[0,1]^6$ usado por el MOEA. `evaluate()` devuelve los
valores crudos $f_1,\dots,f_6$ y `normalize()` los lleva a $[0,1]$ con cotas
fijas deterministas de la instancia (sin depender de la corrida).

### O1 · `huecos_alumno` — huecos en la jornada

Para cada alumno $a$ (o grupo si no hay alumnos) y día $d$, con
$B_{a,d}=\{b\in B\setminus\{4\}: z_{a,d,b}=1\}$, si $|B_{a,d}|\ge 2$ se mide
el número de bloques lectivos vacíos entre la primera y la última clase:

$$
f_1=\underset{a,d:\,|B_{a,d}|\ge 2}{\operatorname{media}}
\Bigl|\bigl[\min B_{a,d},\,\max B_{a,d}\bigr]\setminus B_{a,d}\Bigr|.
$$

*Dirección:* **minimizar**. Menos huecos = jornadas más compactas para los
alumnos.

### O2 · `preferencias_docente` — penalización de preferencias

Suma sobre todos los bloques ocupados de cada reunión $m$, con docente $p$:

$$
f_2=\sum_{m}\sum_{b\in \text{bloques}(m)}
\Bigl[
2\,\mathbb{1}[(m.d,b)\in P_p^{-}]
-\mathbb{1}[(m.d,b)\in P_p^{+}]
+1.5\,\mathbb{1}[\text{seniority}_p\ge 3\ \land\ b\in\{0,8\}]
\Bigr].
$$

*Dirección:* **minimizar** (un bloque preferido aporta $-1$, uno evitado $+2$, y
se penaliza colocar a docentes antiguos en el primer o último bloque).

### O3 · `traslados` — cambios de edificio y de aula

Cuenta cambios de edificio entre reuniones consecutivas del mismo docente y del
mismo alumno en un día, más cambios de aula entre sesiones consecutivas del
mismo grupo:

$$
f_3=\sum_{(p,d)}\sum_{i}\mathbb{1}[\beta_{r_i}\ne\beta_{r_{i+1}}]
+\sum_{(a,d)}\sum_{i}\mathbb{1}[\beta_{r_i}\ne\beta_{r_{i+1}}]
+\sum_{(g,d)}\sum_{i}\mathbb{1}[r_i\ne r_{i+1}] .
$$

*Dirección:* **minimizar**. Menos caminatas, menos pérdida de tiempo entre
clases.

### O4 · `equidad_carga` — desigualdad de carga

Desviación estándar de los bloques lectivos ocupados por día más desviación
estándar de los bloques asignados por docente:

$$
f_4=\sigma\Bigl(\big\{\,|\{b:\ \exists r:\ y_{d,b,r}=1\}| : d\in D\,\bigr\}\Bigr)
+\sigma\Bigl(\big\{\,\sum_{m:\,p(m)=p}\delta_{s(m)} : p\in P\,\bigr\}\Bigr).
$$

*Dirección:* **minimizar**. Reparte la carga de forma más pareja entre días y
entre docentes.

### O5 · `eficiencia_salas` — desperdicio de capacidad y laboratorios ociosos

$$
f_5=\underset{m}{\operatorname{media}}
\Bigl[w_{r(m)}\max\Bigl(0,\frac{c_{r(m)}-\hat n_{g(m)}}{c_{r(m)}}\Bigr)\Bigr]
+\sum_{r\in R^{\mathrm{lab}}}\left(1-\frac{|\{b:\ \exists d,\ y_{d,b,r}=1\}|}{8\,|D|}\right),
\qquad
w_r=\begin{cases}2 & r\in R^{\mathrm{lab}}\\ 1 & \text{en otro caso}\end{cases}.
$$

*Dirección:* **minimizar**. Asignar cada grupo al aula más ajustada y dar uso a
los laboratorios libera capacidad para el resto.

### O6 · `fragilidad` — ausencia de colchón para imprevistos

Penaliza la escasez de aulas libres por edificio/bloque y de docentes libres
por bloque (capacidad de sustituir o reubicar una clase si falla algo):

$$
f_6=0.6\,\underset{\beta,\tau,b}{\operatorname{media}}\frac{1}{1+\text{libres}_{\beta,\tau,b}}
\;+\;0.4\,\underset{b}{\operatorname{media}}\frac{1}{1+\text{docentes libres}_b}.
$$

*Dirección:* **minimizar**. Más aulas y docentes de respaldo = horario más
resistente a cambios de matrícula, ausencias o fallas de equipo.

### 3.1 Matriz explícita de conflictos

`✓` indica que los dos objetivos **pelean**: mejorar uno tiende a empeorar el
otro. `—` indica relación débil o compatible.

| | O1 huecos | O2 pref. doc. | O3 traslados | O4 equidad | O5 eficiencia | O6 fragilidad |
|---|---|---|---|---|---|---|
| **O1 huecos** | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| **O2 pref. doc.** | ✓ | — | ✓ | ✓ | ✓ | — |
| **O3 traslados** | ✓ | ✓ | — | ✓ | ✓ | ✓ |
| **O4 equidad** | ✓ | ✓ | ✓ | — | ✓ | ✓ |
| **O5 eficiencia** | ✓ | ✓ | ✓ | ✓ | — | ✓ |
| **O6 fragilidad** | ✓ | — | ✓ | ✓ | ✓ | — |

Por qué pelean, par por par:

| Par | Mecanismo del conflicto |
|---|---|
| O1 ↔ O2 | Compactar la jornada del alumno obliga a usar bloques contiguos que pueden coincidir con franjas evitadas o extremas para el docente. |
| O1 ↔ O3 | Para cerrar huecos sin traslape de sala/docente puede convenir mover una sesión a otro edificio, aumentando los cambios de edificio. |
| O1 ↔ O4 | Concentrar bloques en días «cómodos» para los alumnos desequilibra la carga diaria entre docentes y días. |
| O1 ↔ O5 | Juntar muchas clases en pocos bloques exige más aulas a la vez y fuerza emparejamientos grupo–aula menos ajustados; dispersar reduce huecos pero consume más salones. |
| O1 ↔ O6 | Comprimir jornadas usa las aulas libres de ese bloque, agotando el colchón (H17) y elevando la fragilidad. |
| O2 ↔ O3 | Los bloques preferidos por un docente pueden estar en un edificio distinto al de su clase anterior o siguiente. |
| O2 ↔ O4 | Atender preferencias de docentes con antigüedad concentra carga en sus franjas favoritas y deja más bloques a otros. |
| O2 ↔ O5 | El aula preferida o más cómoda no siempre coincide con el aforo del grupo, desperdiciando capacidad. |
| O3 ↔ O4 | Minimizar traslados fija a un docente en un edificio; para equilibrar carga hay que repartir sesiones entre docentes de otros edificios. |
| O3 ↔ O5 | Mantener a todos en el mismo edificio evita caminatas pero satura ese edificio y deja ocioso el otro; usar el aula mejor ajustada en el edificio opuesto incrementa traslados. |
| O3 ↔ O6 | Reservar aulas con holgura de aforo puede obligar a cambiar de edificio; quedarse en el edificio base reduce la holgura. |
| O4 ↔ O5 | Balancear entre docentes y días puede obligar a usar aulas grandes para grupos chicos, bajando la eficiencia. |
| O4 ↔ O6 | Distribuir carga de parejo puede llenar más bloques y reducir el número de aulas y docentes libres. |
| O5 ↔ O6 | **El conflicto más fuerte:** asignar siempre el aula más ajustada posible maximiza eficiencia pero elimina margen ante errores del pronóstico $\hat n_g$, disparando la fragilidad. |

Como los seis objetivos se minimizan y hay pares en tensión directa (en
particular O5 ↔ O6 y O3 ↔ O5), **no existe un único óptimo**: no hay un horario
que sea simultáneamente el mejor en todos. Lo que existe es un **frente de
Pareto**: las soluciones factibles tales que ninguna otra es mejor o igual en
los seis objetivos y estrictamente mejor en al menos uno:

$$
\mathcal{P}=\Bigl\{x\in\mathcal{F}:\ \nexists\,x'\in\mathcal{F}\ :\
v_i(x')\le v_i(x)\ \forall i,\ \exists j:\ v_j(x')<v_j(x)\Bigr\}.
$$

El frente permite a la autoridad académica elegir un punto según sus
prioridades (vía `weights` en `weighted_score` o seleccionando una solución en
la demo), en lugar de imponer una ponderación arbitraria disfrazada de «solución
óptima».

---

## 4. Mapa de decisión de técnicas

La arquitectura no usa «una IA para todo»: cada técnica se aplica al
subproblema donde es competente y se descarta explícitamente donde no lo es.

| Subproblema | Técnica que se usa | Qué aporta | **Cuándo NO usarla** |
|---|---|---|---|
| Auditoría de cualquier horario | **Validación determinista** (`validator.validate`) | Verifica H01–H30 y produce `counts` por regla; es la puerta de entrada y de salida de todo el pipeline | Nunca se omite; no se sustituye por un modelo que «parezca válido» ni por el juicio de un LLM |
| Pronóstico de matrícula $\hat n_g$ | **ML tabular** (LightGBM; fallback `HistGradientBoostingRegressor`) sobre `HistoricalRecord` con corte temporal | Ajusta el parámetro de aforo para optativas; se acepta solo si baja el MAE frente al baseline en el corte temporal | Con poco historial (menos de 2–3 periodos), si no supera al baseline (`uses_model=False`, se usa baseline), o si no hay señal de demanda en los datos |
| Factibilidad de restricciones duras | **CP-SAT** (`ortools.sat.python.cp_model`) con $x_{s,d,b,r}$ | Encuentra una semilla factible garantizada (o devuelve `None` si no la hay) | Con preferencias blandas masivas u objetivos no lineales difíciles de linealizar; tampoco para enumerar todo el frente de Pareto |
| Reparación y mejora local | **LNS** (Large Neighborhood Search / vecindarios sobre horarios factibles) | Destructura y recompone vecindarios para mejorar objetivos sin romper lo que ya era válido | Para probar **infactibilidad global**: LNS es heurística y no es completa, solo explora desde una semilla factible |
| Frente de Pareto multiobjetivo | **MOEA / NSGA-II** (`pymoo`) sobre individuos **ya factibles**, con reparación y revalidación | Genera ≥ 4 soluciones no dominadas y explora el frente en 6 dimensiones | **Nunca arrancar desde cero** con restricciones duras: una población inicial aleatoria viola H01–H30 y los operadores de cruce/mutación no respetan el dominio factible |
| Surrogate de evaluación multiobjetivo | **DL: MLP 2 capas con retropropagación y Adam** (`dl_surrogate.py`, NumPy) | Entrena sobre horarios candidatos sintéticos generados por el optimizador para estimar los 6 objetivos normalizados y compite contra LightGBM y la media en el mismo corte de validación; si gana con margen ≥ 2 %, se adopta para prefiltrar evaluaciones del MOEA | Se descarta si no supera a LightGBM en validación (MAE reales en `data/resultados.json`, `uses_dl`); **nunca** para predecir reglas duras ni decidir asignaciones: el validador determinista es la única fuente de verdad |
| Ajuste interactivo en bucle | **RL** | Solo con un simulador fiel del plantel, recompensas verificadas y un bucle continuo de ejecución real | Hoy **NO aplica**: no hay simulador calibrado ni entorno en línea; las reglas duras se resuelven mejor con CP-SAT |
| Narración, explicación y ayuda a la interfaz | **LLM** | Explicar en lenguaje llano un `resultados.json` ya validado, redactar textos y responder preguntas sobre el método | **NUNCA calcular horarios, decidir asignaciones ni «inventar» violaciones**: solo narra a partir de datos validados por el código («el código calcula, el LLM solo narra») |

### 4.1 Tres reglas de oro de hibridación

1. **Duras al solver, blandas al metaheurístico.** H01–H30 se modelan como
   restricciones duras en CP-SAT y se verifican con `validate()`; las
   preferencias docentes, huecos, traslados, equidad, eficiencia y fragilidad
   entran como objetivos del frente de Pareto. Nunca se «relaja» un aforo o un
   traslape para ganar un punto de objetivo.
2. **Semilla factible antes del MOEA.** El flujo es
   `CP-SAT → LNS → NSGA-II (con reparación) → validate() == 0`. Todo individuo
   que entra o sale del MOEA pasa por validación; si una mutación rompe una
   dura, se repara o se descarta. El MOEA nunca tiene que aprender a cumplir la
   ley.
3. **ML solo da parámetros.** `ml_demanda` produce $\hat n_g$ y, si no mejora al
   baseline, devuelve el baseline. El modelo jamás decide $(d,b,r)$ ni modifica
   aforos, disponibilidades ni reglas; el optimizador consume $\hat n_g$ como
   dato y el validador audita el resultado.

### 4.2 Viabilidad en hardware local (CPU, sin GPU)

Conforme a ADR-3 (`docs/DECISIONES.md`) y al `README.md`, el pipeline completo
se ejecuta en **CPU local, sin GPU, sin CUDA/PyTorch y sin servicios externos**:

- **Todo el cómputo es CPU.** CP-SAT (búsqueda combinatoria), LNS, NSGA-II,
  `validate()`, LightGBM y el experimento de DL corren en CPU de uno o pocos
  hilos; ninguna etapa usa aceleración por GPU.
- **ML tabular y DL medido en CPU:** con 140 filas sintéticas de historial,
  LightGBM entrena en CPU; el surrogate neuronal se implementa con NumPy
  (backprop + Adam) y se entrena sobre **horarios candidatos sintéticos generados
  por el optimizador** (320 muestras). Se midió y **descartó** frente a LightGBM
  con los MAE reales de `data/resultados.json` (ADR-3). Una **GNN en PyTorch es
  solo una hipótesis futura, no está implementada**: exigiría muchas más
  instancias etiquetadas y features estructurados de grafo que justifiquen
  añadir PyTorch/CUDA.
- **Presupuestos de tiempo acotados:** `run_pipeline(seed=42, time_limit=25.0,
  dl_samples=320)`, `build_cpsat_feasible(instance, forecast=None, seed=42,
  time_limit=30.0)` y `optimize(..., time_limit=25.0)` acotan la búsqueda;
  `seed=42` hace los resultados reproducibles en la misma máquina.
- **Sin red ni inferencia pesada:** todas las librerías de `requirements.txt`
  son locales; la demo Streamlit y la página estática leen `data/resultados.json`.

---

## 5. Métricas de evaluación y línea base honesta

### 5.1 Qué se mide

| Métrica | Dónde se reporta | Interpretación |
|---|---|---|
| Violaciones por regla (`counts`) y `valid` | `ValidationReport`, `data/resultados.json` | Auditoría dura: la solución aceptada debe tener **0** violaciones |
| Línea base artesanal vs mejor solución | `data/resultados.json` (sección de línea base y mejor solución) | Horario greedy first-fit **sin validar**, comparado con la mejor solución validada |
| MAE del modelo vs MAE del baseline y `uses_model` | `DemandResult`, `data/resultados.json` | Honestidad del pronóstico: si el modelo no baja el MAE en el corte temporal, no se usa |
| MAE de la media, LightGBM y MLP, R² y `uses_dl` | `SurrogateResult`, `data/resultados.json` | Honestidad del DL: se adopta como surrogate solo si supera a LightGBM en el corte de validación; si no, se reporta el resultado negativo |
| Hipervolumen 2D normalizado y espaciamiento | `OptimizationResult.metrics` | Cobertura y distribución del frente de Pareto |
| Número de evaluaciones, tasa de factibilidad y tiempo | `OptimizationResult.metrics`, `runtime_s` | Costo computacional y estabilidad del híbrido |
| Seis valores crudos y normalizados por solución del frente | `Schedule.meta`, `data/resultados.json` | Permite comparar soluciones y elegir pesos |

### 5.2 Línea base honesta y datos sintéticos

**Este repositorio no contiene datos reales de ninguna escuela.** La instancia
se genera con `generate_instance(seed=42)`: nombres, matrículas, eventos,
disponibilidades e historial son sintéticos y reproducibles. La «línea base» es
un horario artesanal simulado con greedy first-fit **sin validar**, etiquetado
explícitamente como tal; sus violaciones son reales con respecto a H01–H30 y no
deben presentarse como un logro sobre datos de una preparatoria real.

Por lo tanto **no se reportan cifras de desempeño inventadas** en esta
documentación: las cifras concretas (violaciones de la línea base por regla,
MAE de ML, hipervolumen, tamaño del frente, tiempos) se consultan en
`data/resultados.json` o en la salida de
`python3 -m horarios_pareto.pipeline` y se regeneran con esa semilla.

### 5.3 Cómo se mediría con datos reales

1. **Ingesta y anonimización:** cargar catálogos reales a `SchoolInstance` con
   `horarios_pareto.io.load_instance`, sustituyendo nombres por identificadores
   y aplicando políticas de privacidad; nunca mezclar datos personales en el
   repositorio.
2. **Corte temporal:** entrenar el modelo de demanda con periodos pasados y
   validar siempre sobre el periodo más reciente; comparar contra el baseline
   «último valor conocido / promedio móvil» antes de activar `uses_model`.
3. **Aceptación dura obligatoria:** `validate()` con 0 violaciones es un
   requisito de publicación, no un promedio; cualquier violación se reporta por
   código y con evidencia para corregirla con la autoridad académica.
4. **Evaluación multiobjetivo y de robustez:** comparar el frente contra el
   horario vigente en los seis objetivos, perturbando $\hat n_g$ con ruido
   realista para medir cuántas soluciones siguen cumpliendo H05, y verificando
   traslados y huecos con los horarios reales de alumnos y docentes.
5. **Validación humana:** revisión de las soluciones del frente por
   coordinación académica antes de implantar; los resultados se documentan con
   la instancia y la semilla exactas, sin generalizar de una sola corrida ni de
   datos sintéticos.
