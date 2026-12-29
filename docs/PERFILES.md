# Tres instituciones, un solo muro · Perfiles de reglas (Nivel 7, P1)

> **Gancho.** Una prepa, un hospital y un centro de exámenes no comparten
> reglas, pero sí comparten el muro: **las duras no se negocian, solo se
> parametrizan**. Como decía el backlog de adaptaciones
> ([`docs/REFERENCIAS-Y-ADAPTACION.md`](REFERENCIAS-Y-ADAPTACION.md), P0·1),
> una escuela, un hospital y un centro de exámenes no tienen las mismas reglas,
> pero sí el mismo motor.
>
> **Conflicto.** Hasta Nivel 6 el validador tenía 30 reglas duras escritas para
> una preparatoria sintética de dos turnos: 4 bloques diarios por docente, 6
> bloques lectivos por alumno, un aula libre por edificio y un día sin clase.
> Un cirujano no trabaja igual que un maestro; un grupo de examen no rinde tres
> pruebas en un día; ninguno de los dos tiene «primer semestre». Copiar el motor
> para cada institución habría roto la auditabilidad: tres motores distintos,
> tres versiones del catálogo H01–H30 y ninguna manera de comparar evidencias.
>
> **Qué se hizo.** `horarios_pareto/perfiles.py` declara un `PerfilReglas`
> serializable (`nombre`, `descripcion`, `parametros`, `reglas_despachadas`) y
> `validator.validate(..., perfil=None)` aplica ese perfil sobre **diez límites
> reales** del validador. Sin perfil, el comportamiento es idéntico al contrato
> congelado: mismas 30 reglas, mismos `counts`, mismo `hard_checked=30` y sin
> clave `"perfil"` en `to_dict()`. Con perfil, el reporte añade `"perfil"` y
> `"reglas_despachadas"`, y `hard_checked` cuenta solo las reglas activas.
>
> **Evidencia.** `prepa_mx` reproduce exactamente la auditoría base de la
> instancia sintética `seed=42` (485 violaciones de la línea base artesanal,
> mismas lista, conteos y evidencia que `perfil=None`). Los perfiles `hospital`
> y `examenes`, aplicados a las plantillas de `horarios_pareto/kit/ejemplos/`,
> validan **0 violaciones** sobre un horario CP-SAT factible (`seed=42`,
> `time_limit=20.0`), con `hard_checked=28` porque despachan explícitamente
> H25 y H29. Las 32 pruebas de `tests/test_perfiles.py` verifican cada uno de
> los 10 parámetros con una mutación mínima que activa exactamente su regla.
>
> **Conclusión honesta.** El perfil gobierna *el validador*, todavía no el
> modelo CP-SAT (`build_cpsat_feasible` y `optimize` no aceptan `perfil`). Si un
> perfil aprieta un límite que el solver no conocía, `validate()` lo detecta y
> lo reporta; no lo esconde. Tampoco se relaja nada en silencio: H01–H05 están
> fuera del alcance de cualquier perfil.

---

## 1. El muro: qué nunca cambia

| Regla | Enunciado corto | Por qué es infranqueable |
|---|---|---|
| **H01** | Cada sesión asignada una sola vez, con referencias válidas | Sin esto no existe un horario comparable ni auditable |
| **H02** | Sin traslape de sala | Dos sesiones no caben en el mismo espacio |
| **H03** | Sin traslape de docente | Una persona no imparte dos sesiones a la vez |
| **H04** | Sin traslape de grupo | Un grupo no asiste a dos sesiones a la vez |
| **H05** | `capacity >= expected_enrollment` | Un aula no puede alojar más alumnos que su aforo |

`validar_perfil` devuelve un error y `validate(..., perfil=...)` lanza
`ValueError` ante cualquier intento de incluir H01–H05 en
`reglas_despachadas`. El muro no es una convención documental: está enforceado
en código antes de que se evalúe una sola sesión.

---

## 2. Palancas reales (perfil × parámetro × por qué)

Los diez parámetros del catálogo `PARAMETROS_PERMITIDOS` se conectan a
constantes o umbrales concretos de `horarios_pareto/validator.py`. Un valor
ausente en `parametros` conserva el límite vigente.

| Parámetro | Regla | Límite real en `validator.py` (base) | Rango | `prepa_mx` | `hospital` | `examenes` | Por qué cambia |
|---|---|---|---|---:|---:|---:|---|
| `max_blocks_day` | H09 | `Professor.max_blocks_day` (4 en el generador) | 1–9 | — | **5** | — | Un cirujano puede encadenar una guardia más larga que un docente de prepa |
| `max_blocks_week` | H09 | `Professor.max_blocks_week` (12 en el generador) | 1–45 | — | **14** | **10** | Carga semanal distinta: más cobertura clínica, supervisión de exámenes acotada |
| `min_free_days_professor` | H28 | `len(days_with_class) >= days_count` (≥ 1 libre) | 1–3 | — | **2** | — | Descanso clínico reforzado: al menos dos días sin guardia |
| `buffer_turnos` | H12 | `_BUFFER_TURNOS = 2` bloques libres entre M y V | 2–4 | — | **3** | — | Esterilización de quirófanos entre turnos exige un bloque más de despeje |
| `min_free_rooms` | H17 | `_MIN_FREE_ROOMS = 1` aula libre por edificio y bloque | 0–5 | — | **1** | — | Un quirófano libre por sede ante una urgencia |
| `max_daily_student_blocks` | H15 | `_MAX_DAILY_STUDENT_BLOCKS = 6` | 1–9 | — | — | **4** | Un participante no debe rendir jornadas largas de examen |
| `max_daily_group_sessions` | H24 | `_MAX_DAILY_GROUP_SESSIONS = 3` | 1–4 | — | — | **1** | Un grupo rinde a lo sumo un examen al día |
| `max_daily_room_blocks` | H27 | `_MAX_DAILY_ROOM_BLOCKS = 6` | 1–8 | — | — | **4** | Menos desgaste y más tiempo de revisión de aulas de examen |
| `max_daily_lab_sessions` | H30 | `_MAX_DAILY_LAB_SESSIONS = 2` | 0–4 | — | — | — | Sin cambio: la plantilla de guardias usa 2 quirófanos por sede |
| `max_daily_professor_building_changes` | H22 | `_MAX_DAILY_PROFESSOR_BUILDING_CHANGES = 1` | 0–4 | — | — | — | Sin cambio: una sola mudanza entre sedes Central/Norte |

«—» significa **no hay override**: se conserva el valor vigente del validador o
el declarado en la entidad de la instancia. `prepa_mx` tiene `parametros={}` a
propósito: así reproduce el comportamiento base incluso sobre instancias con
`Professor.max_blocks_day` distinto de 4. Los valores base completos están
publicados en `VALORES_BASE` (`horarios_pareto/perfiles.py`).

### Reglas despachadas explícitamente

| Perfil | `reglas_despachadas` | Justificación declarada |
|---|---|---|
| `prepa_mx` | `()` | Aplica el catálogo completo H01–H30 |
| `hospital` | `("H25", "H29")` | H25 (3er semestre con día libre) y H29 (alumnos de 1er semestre sin cambio de edificio) presuponen semestres escolares; en un hospital no existen |
| `examenes` | `("H25", "H29")` | Un centro de exámenes no tiene semestres ni alumnos de primer año |

El despacho no es un atajo: `ValidationReport.hard_checked` baja de 30 a 28,
`counts` contiene solo las 28 reglas activas y `to_dict()` expone
`"reglas_despachadas": ["H25", "H29"]` junto con `"perfil"`. Cualquier lector
del reporte sabe exactamente qué se verificó y qué se omitió.

---

## 3. Cómo usar un perfil y cómo registrarlo en la bitácora

```python
from horarios_pareto import validator
from horarios_pareto.perfiles import cargar_perfil, perfil_por_defecto, validar_perfil

perfil = perfil_por_defecto("hospital")          # o cargar_perfil("mi_plantel.json")
assert validar_perfil(perfil) == []               # [] = catálogo, rangos y muro OK
reporte = validator.validate(instancia, horario, perfil=perfil.to_dict())

firma = reporte.to_dict()
# firma["perfil"] == "hospital"
# firma["reglas_despachadas"] == ["H25", "H29"]
# firma["hard_checked"] == 28
```

Un perfil externo es un JSON con la misma forma que `to_dict()`:

```json
{
  "nombre": "plantel_x",
  "descripcion": "Turno extendido con colchón reforzado",
  "parametros": {"max_blocks_day": 5, "min_free_rooms": 2},
  "reglas_despachadas": ["H30"]
}
```

**Bitácora (P3 · `modo_sombra.py`).** `BitacoraEntry` lleva el campo `perfil`;
para que la bitácora sea auditable sin inventar metadatos:

1. Poblar `entry.perfil` con `reporte.to_dict().get("perfil", "base")` tanto
   para `validacion_actual` como para `validacion_propuesta`.
2. Incluir en `entry.resumen` el `hard_checked` y `reglas_despachadas` del
   reporte, además de `counts` y los conteos de violaciones antes/después.
3. Si un perfil distinto se usa en la corrida del optimizador, registrar también
   `perfil.to_dict()` en el resumen: la bitácora append-only JSONL conserva así
   la declaración completa que produjo el cambio, con fecha, semilla y
   procedencia.

Ningún perfil se aplica por defecto dentro de `validate()` (el valor por
defecto sigue siendo `perfil=None`), de modo que una corrida antigua no cambia
de resultado ni de esquema al actualizar el repositorio.

---

## 4. Límites honestos

1. **El perfil no entra al solver.** `build_cpsat_feasible` y `optimize` siguen
   modelando los límites base; `validate(..., perfil=...)` es la puerta de
   auditoría. Si un perfil aprieta un parámetro (por ejemplo
   `min_free_rooms=2` sobre un centro con solo 3 aulas por planta), el horario
   factible para CP-SAT puede activar H17 bajo el perfil. Integrar el perfil en
   el modelo CP-SAT es trabajo posterior y debe pasar por el mismo validador.
2. **H06–H30 solo se despachan con declaración explícita.** El catálogo
   `HARD_RULES` siempre conserva las 30 reglas; los códigos activos se calculan
   en el reporte. Despachar H06 (equipo), H07 (laboratorio), H08
   (indisponibilidad), H10 (eventos), H11 (turno), H13 (edificios), H16
   (accesibilidad) o H26 (receso) es posible declarándolo, pero contradice los
   supuestos del dominio base y rompe la garantía de factibilidad del motor;
   debe justificarse en `descripcion` y quedar en la bitácora.
3. **Lo congelado en `domain.py` no se parametriza.** 5 días, 9 bloques,
   `M = 0..3`, `V = 5..8`, bloque 4 libre (`H11`, `H18`, `H26`), 2 bloques
   contiguos para `needs_lab` (`H07`), un actor fijo por tarea y un solo turno
   por alumno (`H20`). Un perfil no puede crear turnos nocturnos ni minutos
   continuos.
4. **Sin perfiles calibrados con datos institucionales reales.** Los tres
   perfiles incluidos son declaraciones explícitas inspiradas en las plantillas
   sintéticas de `horarios_pareto/kit/ejemplos/`; no representan normativa de
   un hospital ni de un centro de exámenes reales, y los rangos de
   `PARAMETROS_PERMITIDOS` son límites de seguridad del motor, no estándares
   legales.
5. **Un perfil inválido nunca se aplica a medias.** Clave desconocida, valor
   fuera de rango, booleano donde se espera entero, código inexistente,
   duplicado o intento de desactivar H01–H05 producen `ValueError` en
   `validate()`; `validar_perfil()` devuelve la lista completa de errores en
   español para corregir el JSON antes de correr nada.
