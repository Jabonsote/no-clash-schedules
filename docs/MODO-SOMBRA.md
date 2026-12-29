# Modo sombra y bitácora de cambios

> **La historia en una frase:** la mejor forma de venderle un horario nuevo a una
> escuela es no cambiarle el suyo: correr en paralelo una semana y mostrar el diff.
>
> Nadie firma un horario nuevo sobre la mesa si primero le dicen «el que tienes hoy
> está mal». El modo sombra invierte la conversación: el horario oficial sigue
> colgado en la puerta de la coordinación, y al lado se ejecuta una propuesta
> validada. Al final no se entrega una promesa, se entrega una lista concreta de
> qué sesiones se moverían, a quiénes afectaría y qué reglas dejarían de romperse.

## 1. Gancho y conflicto

Un plantel no cambia de horario por un PDF bonito: lo cambia cuando puede
responder tres preguntas sin perderse — *¿qué se mueve?, ¿a quién le toca? y
¿qué se gana?*. El conflicto es que la mayoría de las herramientas exigen
«publicar» para poder comparar: sobrescriben el horario vigente o mezclan la
línea base con la propuesta. Entonces la discusión se vuelve ideológica («el
algoritmo quiere meter a todos en otro salón») en vez de auditable.

Aquí **no se publica nada**. `modo_sombra` toma el horario vigente como entrada
de solo lectura, lo audita con `validator.validate()` y, en paralelo, corre
`optimizer.optimize()` sobre la misma instancia y el mismo pronóstico. El único
efecto durable es una entrada anexada a una bitácora JSONL.

## 2. Cómo se ejecuta (demo reproducible)

```bash
cd Horarios-Pareto
python3 -m horarios_pareto.modo_sombra
pytest tests/test_modo_sombra.py -q
```

`main()` carga **solo para lectura** `data/instancia_prepa.json` (la instancia
sintética con `seed=42` y su línea base artesanal) y `data/resultados.json` (el
pronóstico `demand.forecast` ya exportado por el pipeline). Etiqueta la corrida
como **línea base artesanal sintética** en `procedencia`. No escribe ni modifica
ninguno de esos JSON: su único destino es **`data/bitacora_demo.jsonl`**, en
modo anexo (`append`). Si el archivo ya existe, cada corrida suma una línea;
nunca borra las anteriores.

## 3. Evidencia real de la demo (cifras de `seed=42`, `time_limit=30.0`)

Estas cifras corresponden a la entrada registrada en `data/bitacora_demo.jsonl`.
Como `optimizer.optimize` corta por presupuesto de reloj de pared (ver
[DETERMINISMO.md](DETERMINISMO.md)), al repetir la demo la propuesta puede ser
otro punto del frente de Pareto: las violaciones siguen siendo **485 → 0**, pero
el número exacto de movimientos y los deltas pueden variar entre máquinas o
cargas de CPU. Sobre la línea base artesanal simulada (defectuosa a propósito):

| Magnitud | Antes | Después (propuesta en sombra) |
|---|---:|---:|
| Violaciones de `H01`–`H30` | **485** | **0** |
| Sesiones movidas | — | **60 de 61** |
| Alumnos afectados (`group.student_ids`) | — | **217** |
| Docentes afectados | — | **14** |
| Aulas afectadas | — | **11** |

Comparación de los **6 objetivos crudos** (`evaluate`, todos a minimizar;
`delta = después - antes`, negativo = mejora):

| Objetivo | Antes | Después | Delta |
|---|---:|---:|---:|
| `huecos_alumno` | 0.04945 | 0.22303 | **+0.17358** (empeora) |
| `preferencias_docente` | 33.5 | -3.5 | -37.0 |
| `traslados` | 462.0 | 212.0 | -250.0 |
| `equidad_carga` | 4.67791 | 1.97952 | -2.69839 |
| `eficiencia_salas` | 2.00155 | 1.96551 | -0.03603 |
| `fragilidad` | 0.46279 | 0.24859 | -0.21420 |

**La conclusión honesta está en la tabla:** la propuesta elimina las 485
violaciones y mejora 5 de 6 objetivos, pero **aumenta los huecos del alumno**.
No se oculta ni se maquilla: la bitácora guarda los seis pares con su delta para
que la coordinación decida si ese compromiso le conviene. El frente de Pareto
tiene más alternativas; `modo_sombra` muestra `front[0]` (menor ponderación
igual para los seis objetivos), no la de mínima perturbación — para eso está
`horarios_pareto/contingencia.py`.

## 4. Cómo leer el diff

`ModoSombraResult.diff` usa **exactamente el formato de `contingencia.cambios`**
y solo incluye sesiones cuyo `(day, block, room_id)` cambió:

```json
{
  "session_id": "G01-S1",
  "group_id": "G01",
  "antes": {"dia": "Lun", "dia_indice": 0, "bloque": 0, "aula": "A-101", "docente": "P01", "hora": "07:00-07:50"},
  "despues": {"dia": "Mar", "dia_indice": 1, "bloque": 3, "aula": "L-103", "docente": "P01", "hora": "10:00-10:50"}
}
```

- `antes` y `despues` siempre tienen las mismas 6 claves (`dia`, `dia_indice`,
  `bloque`, `aula`, `docente`, `hora`), lo que hace comparable el diff con el de
  contingencias y con la rejilla del sitio estático.
- `afectados` agrupa `alumnos` (unión ordenada de `group.student_ids` de los
  grupos de las sesiones movidas), `docentes`, `aulas` y `sesiones`
  (`== len(diff)`). No se inventan alumnos: si el catálogo no trae
  `student_ids`, la lista sale vacía.
- `comparacion_objetivos` tiene una entrada por cada nombre de
  `OBJECTIVE_NAMES` con `antes`, `despues` y `delta`. Cuando no hay propuesta,
  `despues` y `delta` son `null`.

## 5. Cómo leer la bitácora

Cada línea de `data/bitacora_demo.jsonl` es un objeto UTF-8 independiente
(`ensure_ascii=False`, acentos legibles); se procesa con `jq` o Python sin
cargar el archivo completo:

```bash
tail -n 1 data/bitacora_demo.jsonl | python3 -m json.tool
wc -l data/bitacora_demo.jsonl
```

Campos de `BitacoraEntry`:

| Campo | Significado |
|---|---|
| `fecha` | Fecha ISO `YYYY-MM-DD` de la corrida. |
| `accion` | Siempre `"modo_sombra"`. |
| `perfil` | Nombre del perfil declarado (`"por_defecto"` si no se pasó uno). |
| `semilla` | Semilla entera usada para reproducir la optimización. |
| `procedencia` | Origen declarado del horario vigente; en la demo dice explícitamente «sintética». |
| `violaciones_antes` / `violaciones_despues` | Conteos de `validate`. **`-1` en `violaciones_despues` significa «no hubo propuesta»**, no «cero violaciones». |
| `movimientos` | `len(diff)`: sesiones que cambiaron de posición. |
| `resumen` | `horario_publicado: false`, conteo `counts` por regla, `reglas_despachadas` del perfil, `propuesta_valida`, totales de `afectados`, la `comparacion_objetivos`, `causa`, `nota` y `firma_sha256`. |

`firma_sha256` es el hash SHA-256 del contenido canónico de la entrada (sin la
firma): sirve para detectar ediciones accidentales o manipulación manual de una
línea, **no** es un sello criptográfico ni una cadena de hashes entre entradas.
`registrar_bitacora` abre siempre en modo `"a"`: nunca trunca ni reescribe.

### Cuándo no hay propuesta

Si el horario vigente no encaja con la instancia —falta un `session_id` del
catálogo, aparece uno desconocido o una clave del diccionario no coincide con
`Meeting.session_id`— `validate` devuelve violaciones `H01` y `modo_sombra`
devuelve `propuesta=None`, `validacion_propuesta=None`, `diff=[]`,
`afectados` vacío y `violaciones_despues=-1`. `resumen.causa` explica el motivo
y nunca se fabrica un horario ni un diff para rellenar el hueco. Lo mismo ocurre
si el optimizador no logra un frente factible en el tiempo dado: la causa queda
escrita en la bitácora con el `reason` del optimizador.

### Perfiles de reglas

`modo_sombra(..., perfil=...)` reenvía el perfil a `validator.validate()`
(respetando el contrato backwards-compatible de Nivel 7) y registra en
`resumen.validacion_actual` tanto el `perfil` como `reglas_despachadas`, para que
una corrida con `hospital` o `examenes` sea auditable. La optimización en paralelo
sigue usando las reglas base del motor; si un perfil más estricto rechaza la
propuesta, `validacion_propuesta` lo dice abiertamente.

## 6. API

```python
from horarios_pareto.modo_sombra import (
    BitacoraEntry, ModoSombraResult, modo_sombra, registrar_bitacora, main,
)

resultado = modo_sombra(
    instance, schedule_actual, forecast=forecast, seed=42,
    time_limit=30.0, perfil=None, procedencia="horario vigente anonimizado",
)
registrar_bitacora(resultado.bitacora, "data/bitacora.jsonl")
```

`modo_sombra` no muta `schedule_actual` ni `instance`, y `to_dict()` de ambos
dataclasses produce estructuras planas serializables a JSON. La auditoría y la
optimización se lanzan en un `ThreadPoolExecutor(max_workers=2)`; si la
optimización lanza una excepción inesperada, se captura y se reporta como causa
en la bitácora en vez de derribar la auditoría.

## 7. Límites honestos

- **La demo es 100 % sintética.** La línea base es un horario artesanal
  simulado con *greedy first-fit sin validar*, defectuoso a propósito (485
  violaciones); las 61 sesiones, 26 grupos, 14 docentes, 11 aulas y 220 alumnos
  no existen. No hay datos personales ni nombres reales. Una semana real de
  sombra en un plantel requiere su propio horario vigente y su catálogo, no
  esta instantánea.
- **Para datos reales hace falta el puente.** Ninguna fuente pública mexicana
  verificada reúne para un mismo plantel matrícula por grupo, aforo y
  equipamiento de aulas de docencia, disponibilidad docente y línea base sin
  PII. Los **10 ítems** concretos están en
  [PUENTE-REAL-MEXICO.md](PUENTE-REAL-MEXICO.md); hasta cubrirlos, `modo_sombra`
  solo puede demostrar el método sobre la instancia sintética.
- **Modo sombra ≠ piloto en vivo.** No publica, no envía correos ni altera
  sistemas de inscripción: es una comparación reproducible para preparar la
  conversación con la coordinación, no una sustitución de su proceso de
  autorización académica.
