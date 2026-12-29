# El problema nunca fue de escuelas · K1, kit reutilizable de horarios

> **Gancho.** Un hospital no tiene alumnos, ni materias, ni semestres. Tiene
> médicos, quirófanos, equipos de pacientes y ventanas de limpieza. Un centro de
> exámenes no da clases: aplica pruebas con supervisores, aulas y grupos que no
> pueden presentarse dos veces al mismo tiempo. Y, sin embargo, el dolor es el
> mismo: **encajar personas, recursos y tiempo sin romper reglas**.
>
> **Conflicto.** Cada dominio que necesita un horario termina reescribiendo el
> mismo rompecabezas en hojas de cálculo, y al primer cambio de último momento
> alguien vuelve a revisar a mano si dos cosas se pisan, si el espacio alcanza o
> si la persona indicada está disponible. Reescribir un optimizador desde cero
> para cada dominio es peor: el motor ya existe, está auditado y tiene 30 reglas
> duras verificadas.
>
> **Qué se hizo.** Este kit separa el *vocabulario del dominio* del *motor de
> resolución*. Usted escribe un JSON con sus recursos, actores, participantes,
> tareas y ventanas prohibidas; el adaptador lo traduce a la `SchoolInstance`
> del proyecto y corre exactamente la misma tubería madura: **CP-SAT → LNS →
> NSGA-II + validador H01–H30 + ML de demanda si hay histórico**. Después
> devuelve filas genéricas con el horario y el reporte de auditoría, sin que
> usted toque una sola línea de código.
>
> **Evidencia.** Dos plantillas sintéticas pero realistas —guardias hospitalarias
> en dos sedes y aplicación de exámenes en aulas— se resuelven con **0
> violaciones en las 30 reglas duras** y un frente de decenas de alternativas
> válidas (cifras reales al final de este documento).
>
> **Conclusión honesta.** El kit reutiliza el motor con sus supuestos, no los
> esconde: bloques discretos, dos turnos, un actor fijo por tarea y cinco días.
> Si su problema necesita minutos continuos o reasignar médicos entre guardias,
> ahí el motor actual no alcanza; se documenta en «Límites honestos».

---

## 1. Tres comandos para tener un horario

No hay instalación ni código nuevo: basta el entorno del repositorio.

```bash
# 1. Copie una plantilla como punto de partida
cp horarios_pareto/kit/ejemplos/hospital_guardias.json mi_dominio.json

# 2. Edite mi_dominio.json con sus datos (sintéticos o sin PII)
# 3. Corra el comando; si omite --out, escribe mi_dominio-horario.json junto al JSON
python3 -m horarios_pareto.kit mi_dominio.json --out mi_horario.json --time-limit 30
```

Para verificar las plantillas incluidas sin editar nada:

```bash
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out hospital-horario.json
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/examenes_aulas.json --out examenes-horario.json
python3 -m pytest tests/test_kit.py -q
```

También puede usar la API desde Python:

```python
from horarios_pareto.kit import load_config, validate_config, adaptar, ejecutar, desadaptar

config = load_config("mi_dominio.json")
errores = validate_config(config)        # [] significa dominio coherente
resultado = ejecutar("mi_dominio.json", "mi_horario.json", time_limit=30.0, seed=42)
assert resultado["validacion"]["valid"]  # 0 violaciones H01–H30
```

---

## 2. Guía paso a paso para adaptarlo a su dominio

**Paso 1 · Traduzca los sustantivos.** Antes de tocar el JSON, haga el diccionario
de su mundo:

| Su mundo | En el kit |
|---|---|
| Quirófano, aula, consultorio, cabina | `resources` |
| Sede, planta, edificio | `site` (dentro de `resources`) |
| Médico, supervisor, docente, técnico | `actors` |
| Equipo de pacientes, grupo de alumnos, persona atendida | `participants` |
| Guardia, examen, turno de atención, sesión | `tasks` |
| Bloque dentro de esa guardia o examen | `sessions` (dentro de `tasks`) |
| Limpieza, mantenimiento, simulacro, junta | `events` |
| Registros de periodos anteriores (opcional) | `historical` |

**Paso 2 · Fije el calendario.** `days` son **5 nombres** (puede llamarlos
`Lun`…`Vie`, `Día 1`…`Día 5` o como convenga a su operación); `turnos` es
`["M", "V"]` o solo uno de los dos. `block_times` mapea el bloque `0`..`8` a
`[inicio, fin]`. El bloque `4` queda reservado como receso y limpieza, y los
bloques `0`–`3` pertenecen a `M`, `5`–`8` a `V`. Si su jornada no encaja en esos
bloques, ajuste las etiquetas de hora, no los índices.

**Paso 3 · Declare los recursos.** Cada `ResourceSpec` lleva `id`, `name`,
`capacity`, `site`, `equipment`, `accessible` y `turno` (`"MV"`, `"M"` o `"V"`).
Dos reglas prácticas: ponga **al menos 2 recursos por sede y turno** (la regla
H17 exige dejar siempre uno libre), y si un recurso es quirófano o laboratorio,
incluya `lab` o `laboratorio` en `id`, `name` o `equipment` para que el motor
reconozca la semántica de H07.

**Paso 4 · Declare los actores.** Cada `ActorSpec` lleva `id`, `name`, `group`,
`unavailable`, `preferred`, `avoided`, `max_blocks_day`, `max_blocks_week`,
`home_site` y `seniority`. Las franjas son pares `[día, bloque]` con día `0`..`4`
y bloque `0`..`8` (sin bloque `4`). `unavailable` es un muro; `preferred` y
`avoided` solo influyen en los objetivos, nunca invalidan un horario.

**Paso 5 · Declare los participantes.** `ParticipantSpec` lleva `id`, `turno`,
`needs_accessible` y `works`. Si un participante requiere acceso, **todas** las
tareas en las que aparece deberán caer en recursos `accessible: true` (H16). Su
`turno` debe coincidir con el de sus tareas (H20).

**Paso 6 · Declare las tareas y sus sesiones.** `TaskSpec` lleva `id`, `label`,
`actor_id`, `participant_ids`, `turno`, `enrollment`, `min_enrollment`,
`sessions`, `equipment`, `needs_lab`, `category`, `semester`, `is_elective` y
`prerequisites`. `enrollment` es el tamaño del equipo o grupo a acomodar y
debe ser ≤ la capacidad de algún recurso compatible. Si una sesión tiene
`needs_lab: true`, use `duration: 2` y declare equipo con `lab` en
`task.equipment` (por ejemplo `"lab_cirugia"`) que coincida con el del recurso.

**Paso 7 · Declare ventanas y, si existen, histórico.** `EventSpec` lleva `id`,
`name`, `day`, `block`, `scope` (`"all"`, `"M"`, `"V"` o `"group"`) y
`group_ids` (ids de tareas cuando `scope == "group"`). `historical` es opcional:
si lo deja vacío, el pipeline **cae honestamente al baseline** y lo dice en el
campo `demanda.note`; si lo llena con al menos 2 periodos, se entrena el modelo
de demanda con corte temporal y **solo se adopta si baja el MAE ≥ 2 %** frente
al último valor conocido.

**Antes de correr**, `validate_config` revisa referencias rotas (actor,
participante, prerrequisito, evento), turnos inconsistentes, equipo imposible y
recursos inexistentes para una tarea. Es mejor recibir esa lista en español que
esperar a que el solver devuelva `None`.

---

## 3. Tabla de mapeo campo a campo

| JSON del dominio (`DomainConfig`) | Entidad del motor (`domain.py`) | Nota |
|---|---|---|
| `name`, `domain` | `SchoolInstance.name`, `SchoolInstance.id` | El `id` se genera como `kit-<dominio>-<nombre>` normalizado |
| `days` | `SchoolInstance.days` | Exactamente 5 nombres |
| `block_times` | `SchoolInstance.block_times` | `dict[int, tuple[str, str]]` |
| `resources[]` → `id, name, capacity, site, equipment, accessible, turno` | `Room(id, name, capacity, building=site, equipment, accessible, turno)` | `site` se convierte en `building` para H13/H17/H22/H29 |
| `actors[]` → `id, name, group, unavailable, preferred, avoided, max_blocks_day, max_blocks_week, home_site, seniority` | `Professor(id, name, department=group, unavailable, preferred, avoided, max_blocks_day, max_blocks_week, home_building=home_site, seniority)` | `group` se convierte en `department` |
| `participants[]` → `id, turno, needs_accessible, works` | `Student(id, turno, needs_accessible, works)` | Sin nombres personales |
| `tasks[]` → `id, label, category, semester, is_elective, prerequisites, equipment, needs_lab` | `Course(id, name=label, area=category, semester, is_elective, prerequisites, requires_lab, equipment)` | `requires_lab` se deriva de las sesiones y `needs_lab` |
| `tasks[]` → `id, turno, actor_id, participant_ids, enrollment, min_enrollment` | `Group(id, course_id=id, turno, professor_id=actor_id, enrollment, min_enrollment, student_ids=participant_ids, sessions)` | Un `TaskSpec` = un `Course` + un `Group` |
| `tasks[].sessions[]` → `id, duration, needs_lab` | `SessionSpec(id="<task_id>-<id>", duration, needs_lab)` | El prefijo garantiza unicidad global |
| `events[]` → `id, name, day, block, scope, group_ids` | `SchoolEvent(id, name, day, block, scope, group_ids)` | `group_ids` son ids de tarea |
| `historical[]` | `HistoricalRecord` | Si falta `turno`, `semester`, `area`, `capacity` o `is_elective`, se infieren de la tarea y sus recursos |
| salida `Schedule.meetings` | `desadaptar()` → `filas[]` | `{task_id, label, actor_id, resource_id, day, day_name, block, block_label, time, duration, turno, participants}` |

---

## 4. Reglas H01–H30: cuáles aplican y cuáles se reconfiguran

El validador **siempre corre las 30**. Lo que cambia de dominio en dominio es
cómo se lee cada regla y qué palancas del JSON la gobiernan.

| Reglas | Lectura en un dominio ajeno a la escuela | Se puede reconfigurar desde el JSON |
|---|---|---|
| **H01** | Cada sesión de cada tarea se asigna una sola vez con día, bloque y duración válidos | No (estructural) |
| **H02, H03, H04** | Sin traslape de recurso, de actor ni de tarea en el mismo bloque | No (estructural) |
| **H05** | `resource.capacity ≥ task.enrollment` (o el pronóstico, si hay histórico adoptado) | Sí: `capacity`, `enrollment` |
| **H06** | `task.equipment` debe estar presente en `resource.equipment` | Sí: `equipment` de ambos |
| **H07** | `needs_lab` exige 2 bloques contiguos y recurso con `lab` y el equipo `lab_*` | Parcial: active `needs_lab` y nombre del equipo; la semántica de 2 bloques es fija |
| **H08** | El actor no se programa en `unavailable` | Sí: `actors[].unavailable` |
| **H09** | Carga diaria y semanal del actor | Sí: `max_blocks_day`, `max_blocks_week` |
| **H10** | Ninguna sesión cae en un `EventSpec` aplicable | Sí: `events[]` (`scope`, `group_ids`) |
| **H11, H12, H18, H26** | Bloques de turno, buffer entre turnos en el mismo recurso, sesiones de 2 bloques sin cruzar receso, bloque 4 libre | No (fijas del motor: M = 0..3, V = 5..8, receso = 4) |
| **H13, H22** | El actor no salta de sede en bloques consecutivos y cambia ≤ 1 vez de sede al día | Indirectamente: `site` y `home_site` (el límite de 1 cambio es fijo) |
| **H14, H15** | Participante sin traslape y ≤ 6 bloques lectivos al día | No (tope fijo) |
| **H16** | Participante `needs_accessible` → recurso `accessible` | Sí: banderas en participantes y recursos |
| **H17** | Colchón de ≥ 1 recurso libre por sede y bloque | Indirectamente: añada recursos; `validate_config` exige ≥ 2 por sede y turno |
| **H19** | Si `semester > 1`, los `prerequisites` deben existir en el catálogo | Sí: `semester`, `prerequisites` |
| **H20** | El `turno` del participante coincide con el de la tarea | Sí: `participants[].turno`, `tasks[].turno` |
| **H21** | Matrícula esperada ≥ `min_enrollment` | Sí: `min_enrollment` |
| **H23** | Turno compatible del recurso (`MV`, `M`, `V`) | Sí: `resources[].turno` |
| **H24** | ≤ 3 sesiones de la misma tarea por día | No (tope fijo) |
| **H25** | Tareas de `semester == 3` tienen al menos un día libre | Sí: use `semester: 2` si no aplica |
| **H27** | ≤ 6 bloques ocupados por recurso al día | No (tope fijo) |
| **H28** | Todo actor tiene al menos un día sin tarea | No (fija del motor) |
| **H29** | Participantes de `semester == 1` no cambian de sede en bloques consecutivos | Sí: use `semester: 2` si no aplica |
| **H30** | ≤ 2 sesiones `needs_lab` por recurso de laboratorio al día | No (tope fijo) |

**Consejo práctico para dominios no escolares:** `semester` no significa «grado
escolar» en el kit; es una palanca para activar o desactivar H19, H25 y H29. Las
dos plantillas usan `semester: 2` porque ni los equipos de pacientes ni los
grupos de examen tienen «primer año» ni «tercer semestre».

---

## 5. Formato de la salida

`ejecutar()` y la CLI escriben un JSON con:

- `filas`: una fila por sesión, con las 12 claves genéricas
  `task_id`, `label`, `actor_id`, `resource_id`, `day`, `day_name`, `block`,
  `block_label`, `time`, `duration`, `turno`, `participants`.
- `validacion`: reporte completo de `validator.validate()` (`valid`,
  `total_violations`, `counts` por código H01–H30 y `violations` con evidencia).
- `resumen`: `filas`, `tareas`, `recursos_usados`, `violaciones`,
  `reglas_verificadas`.
- `demanda`: resultado honesto del ML (`uses_model`, `mae_model`,
  `mae_baseline`, `split_info`, `note`, `forecast`).
- `optimizacion`: métricas del motor (`front_size`, `evaluations`, `hv_2d`,
  `cpsat_status`, `runtime_s`, `violations_best`, …).
- `frente_pareto`: vector objetivo normalizado y ponderación de cada solución no
  dominada, para elegir compromisos sin perder factibilidad.

---

## 6. Límites honestos

1. **Bloques discretos, no minutos continuos.** El motor decide sobre 9 bloques
   de 50 minutos (o las etiquetas de hora que usted ponga, pero sobre esos mismos
   índices). Una guardia de 12 horas o un examen de 90 minutos no se modelan
   hoy con exactitud.
2. **Dos turnos y cinco días.** `TURNS` está congelado en `domain.py`:
   `M = 0..3`, `V = 5..8`, bloque `4` libre. No hay turno nocturno ni fines de
   semana sin tocar el núcleo (contrato congelado).
3. **Un actor fijo por tarea.** `actor_id` se elige en el JSON; el optimizador
   decide *cuándo y dónde*, no *quién* cubre cada guardia. Si necesita rotar
   médicos entre turnos, habría que ampliar el modelo.
4. **Semántica de laboratorio heredada.** `needs_lab` exige exactamente 2
   bloques contiguos y un recurso cuyo `id`, `name` o `equipment` contenga `lab`
   o `laboratorio`; las sesiones sin `needs_lab` no pueden usar ese recurso.
   Para un quirófano encaja; para una sala de procedimientos de 3 horas, no.
5. **Colchón obligatorio.** Cada sede necesita ≥ 2 recursos compatibles por
   turno (H17), y cada actor ≥ 1 día libre (H28). En operaciones con una sola
   sala o cobertura los 7 días, el motor declarará infactibilidad en lugar de
   relajar una regla dura.
6. **Sin línea base inventada.** A diferencia de la instancia de preparatoria,
   el kit no fabrica un «horario artesanal defectuoso» para comparar: `baseline`
   queda vacío y el reporte se centra en la solución validada.
7. **ML solo si gana de verdad.** Con `historical` vacío o con un modelo que no
   supera al último valor conocido en ≥ 2 % de MAE, `uses_model` es `False` y el
   pronóstico usa el baseline. Nunca se reporta una ventaja que no ocurrió.
8. **Datos sintéticos y sin PII.** Las plantillas son ficción realista; antes de
   usar datos operativos reales, sustituya cualquier nombre de persona por un
   identificador.

---

## 7. Evidencia verificable (corridas reales, `seed=42`, `--time-limit 30`)

Comandos ejecutados sobre este repositorio:

```bash
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out <scratchpad>/hospital_salida.json
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/examenes_aulas.json --out <scratchpad>/examenes_salida.json
python3 -m pytest tests/test_kit.py -q
```

| Plantilla | Tareas / sesiones | Recursos / actores / participantes | Frente de Pareto | Auditoría H01–H30 | Demanda |
|---|---:|---:|---:|---:|---|
| `hospital_guardias.json` | 8 / 14 | 8 / 5 / 6 | 46 soluciones (1164 evaluaciones, CP-SAT `FEASIBLE`) | **0 violaciones** (30 reglas) | `baseline` (sin histórico; declaración directa) |
| `examenes_aulas.json` | 10 / 10 | 6 / 5 / 6 | 43 soluciones (1255 evaluaciones, CP-SAT `FEASIBLE`) | **0 violaciones** (30 reglas) | `baseline` con 30 filas históricas: MAE modelo 0.9951 vs baseline 1.0000 → mejora 0.49 %, por debajo del umbral del 2 %, modelo descartado con nota explícita |

En el segundo caso el historial existe, el modelo LightGBM se entrena con corte
temporal (20 filas para entrenar, 10 para probar) y **no se adopta** porque no
baja lo suficiente el error: es el mismo contrato de honestidad del pipeline
principal, aplicado a un dominio que no es una escuela.

`tests/test_kit.py` cubre 13 pruebas: referencias rotas en `validate_config`,
round-trip de `adaptar` con `io`, factibilidad CP-SAT con 0 violaciones de ambas
plantillas, coherencia de `desadaptar` y escritura de JSON válido por `ejecutar`.
