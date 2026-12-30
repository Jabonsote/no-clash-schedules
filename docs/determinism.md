# Determinismo por presupuesto (M3)

Este documento reporta evidencia **real** de repetibilidad sobre la instancia
sintética `prepa-sintetica-42` (26 grupos, 61 sesiones, 14 docentes, 11 aulas,
220 alumnos, 30 reglas duras), con `seed=42`, 3 repeticiones por modo y el par
fijo de hipervolumen 2D `('eficiencia_salas', 'fragilidad')` con referencia
`(1.1, 1.1)`. Fuente de cifras: `data/benchmark_determinismo.json`, generado por
`python3 -m horarios_pareto.determinista`. Entorno: Python 3.12.2, OR-Tools
9.15.6755, pymoo 0.6.1.6, NumPy 2.4.6, Linux x86_64.

M3 es un **módulo paralelo de evidencia**: no modifica `optimizer.py`,
`pipeline.py`, `domain.py`, `validator.py` ni `objectives.py`.

## 1. Qué es reproducible hoy

| Componente | Estado | Mecanismo |
|---|---|---|
| `domain.py`, `generator.py`, `io.py` | Reproducible | `generate_instance(42)` y `data/instancia_prepa.json` producen la misma instancia. |
| `validator.py` (`validate`, H01–H30) | Reproducible | Recorrido determinista de listas/diccionarios en orden de catálogo; sin azar ni reloj. |
| `objectives.py` (`evaluate`, `objective_vector`, `normalize`) | Reproducible | Cotas de normalización fijas derivadas de la instancia, sin estado de corrida. |
| `optimizer.dominates`, `pareto_front`, `hypervolume_2d` | Reproducibles | Funciones puras sobre vectores. |
| `optimizer.optimize(...)` con `time_limit` | **NO reproducible** | Cortes por `time.monotonic()` y por `max_time_in_seconds` (ver §3). |
| `determinista.correr_determinismo("evaluaciones")` | **Reproducible bit a bit** | Semilla CP-SAT canónica cacheada + LNS con presupuesto exacto de evaluaciones. |

### Diseño del modo `evaluaciones` (`horarios_pareto/determinista.py`)

1. **Semilla factible determinista y cacheada.** `_semilla_factible()` construye
   en `_construir_modelo_semilla()` un modelo CP-SAT sobre los dominios y costos
   de `optimizer._Context`, pero con **toda iteración ordenada** (`sorted` sobre
   sesiones, aulas, edificios, claves de ocupación y cortes), de modo que el
   modelo no depende de `PYTHONHASHSEED`. El solver usa `num_workers=1`,
   `random_seed=seed` y **`max_deterministic_time=1.0`** (unidad determinista de
   OR-Tools, *no* segundos de reloj); no fija límite de tiempo de pared. Si el
   modelo relaja una regla, se añaden cortes derivados de `validate()` en un
   bucle acotado a 12 rondas, también sin reloj. La asignación obtenida se
   guarda en `_SEMILLA_CACHE` (clave: `(instance.id, seed, forecast, dtime)`) y
   se **reutiliza en las 3 repeticiones**; por eso no hay un horario pegado a
   mano ni una semilla distinta por repetición. Para `seed=42` la semilla se
   obtiene en la ronda 1 (~2 s de reloj) y pasa `validate()` con 0 violaciones.
2. **Presupuesto exacto.** `_EvaluadorExacto` incrementa `evaluations` en cada
   `validate()` de una asignación nueva (los repetidos se sirven de caché sin
   contar). El presupuesto fijo es `PRESUPUESTO_EVALUACIONES = 160`, y
   `_PresupuestoAgotado` detiene `_busqueda_lns` exactamente al agotarlo.
3. **LNS determinista sin reloj.** `_busqueda_lns` usa `random.Random(seed)`,
   vecindarios de profesor/día/edificio/aleatorio y
   `_Context.quick_conflicts()` + `position_cost()` para ordenar candidatos;
   ninguna condición de corte consulta `time.monotonic()`. El frente no dominado
   se calcula sobre todos los horarios válidos archivados y cada solución se
   revalida con `validate()` (0 violaciones).

La igualdad `identical_to_first` compara **bit a bit** `(evaluaciones,
front_size, hv_2d, vectores del frente)`; los vectores de la primera repetición
de cada modo quedan registrados en `frentes_auditoria` del JSON.

Se verificó además repetibilidad **entre procesos** con `PYTHONHASHSEED=1`,
`42` y `777`: los tres producen la misma firma de semilla y el mismo frente
de 18 vectores idénticos.

## 2. Medición real de 3 repeticiones

### Modo `evaluaciones` (presupuesto fijo = 160 evaluaciones)

| Rep | Evaluaciones | `front_size` | `hv_2d` | `runtime_s` | `identical_to_first` |
|---:|---:|---:|---:|---:|:---:|
| 1 | 160 | 18 | 0.5155098321033789 | 3.274 | Sí |
| 2 | 160 | 18 | 0.5155098321033789 | 1.226 | Sí |
| 3 | 160 | 18 | 0.5155098321033789 | 1.232 | Sí |

**3/3 idénticos**, 0 violaciones en todo el frente. El tiempo de pared varía
(3.274 s → 1.226 s) porque la primera repetición calcula y cachea la semilla
CP-SAT; esa variación **no afecta** al resultado. De las 160 evaluaciones, 52
son factibles y 18 sobreviven al frente no dominado.

### Modo `reloj` (`optimizer.optimize(seed=42, time_limit=25.0)` sin cambios)

| Rep | Evaluaciones | `front_size` | `hv_2d` | `runtime_s` | `identical_to_first` |
|---:|---:|---:|---:|---:|:---:|
| 1 | 13 | 3 | 0.5133802278121329 | 24.730 | Sí (base) |
| 2 | 72 | 14 | 0.5248781111735071 | 24.663 | **No** |
| 3 | 48 | 7 | 0.5305841792454344 | 24.589 | **No** |

**1/3 idénticos** (solo la referencia por definición; **2/2 repeticiones
posteriores difieren**). Con el mismo presupuesto nominal de 25 s y la misma
semilla, el frente oscila entre 3 y 14 soluciones y el hipervolumen entre
0.5134 y 0.5306. En una ejecución independiente anterior del mismo comparador
se obtuvieron otros frentes (por ejemplo 39/41/42 soluciones, `hv_2d`
0.5287/0.5193/0.5243), coherente con la variación esperada. Un frente de
solo 3 soluciones incumple además la expectativa del contrato de `optimize`
(`front >= 4`) cuando el reloj corta antes de poblar el archivo. En ambos
modos, **todas** las soluciones devueltas tienen 0 violaciones de H01–H30.

**Conclusión honesta:** la variabilidad no viene del validador ni de los
objetivos, sino del criterio de corte por reloj en el optimizador.

## 3. Qué queda dependiente de reloj en `optimizer.optimize()`

> **Mejora posterior (cierre del producto):** `_solve_model` ahora fija además
> `solver.parameters.max_deterministic_time = max(1.0, min(6.0, time_limit * 0.4))`
> cuando `time_limit >= 5.0` (con `max_time_in_seconds = 1.6 * time_limit` solo
> como tope de seguridad). La semilla CP-SAT dejó de depender de la carga del CPU:
> mediciones reales con `build_cpsat_feasible(..., time_limit=15.0)` y forecast:
> semilla 1 → 1.87 s, 2 → 3.58 s, 42 → 5.68 s, 2026 → 6.07 s, todas con 0
> violaciones H01–H30. El punto 1 de abajo queda así mitigado para llamadas de
> ≥ 5 s; el resto del bucle de `optimize()` sigue gobernado por reloj.

Referencias a `horarios_pareto/optimizer.py`:

1. **`_solve_model` (línea 855–871):** fija
   `solver.parameters.max_time_in_seconds = max(0.05, time_limit)` (línea 859)
   con `num_workers=1` y `random_seed`. El número de mejoras encontradas antes
   del corte depende de la velocidad de la máquina y de la carga del sistema.
2. **`build_cpsat_feasible` (líneas 1100–1147):** `started = time.monotonic()`,
   `deadline = started + time_limit`, y cada intento calcula
   `remaining = deadline - time.monotonic()` con rebanadas de tiempo. La semilla
   factible puede cambiar entre repeticiones.
3. **Reparación y LNS (`_repair_assignment` 1003/1017, `_cpsat_repair` 1063,
   `_run_lns` 1338/1351/1366):** bucles `while time.monotonic() < deadline` y
   subproblemas CP-SAT con rebanadas de 0.03–0.45 s. El número de vecindarios
   explorados varía.
4. **NSGA-II (`_ScheduleProblem._evaluate` 1256–1286, `_run_nsga2` 1388–1422):**
   lanza `_BudgetExceeded` cuando `time.monotonic() >= self.deadline`, además de
   reparationes con ventanas de 0.03 s y un solve CP-SAT de 0.03 s con semilla
   `int(self.rng.random() * 100000)`.
5. **Planificación de fases y baselines (`optimize` 1569–1673,
   `_greedy_baseline` 1481, `_random_baseline` 1527–1533,
   `_fallback_assignment` 1445):** `cpsat_budget`, `diverse_genes`,
   `lns_deadline`, `moea_deadline`, `greedy_deadline` y los bucles de baselines
   se derivan todos del reloj de pared.

A esto se suma un **segundo riesgo de reproducibilidad entre procesos**, no
solo de reloj: `_Context` construye conjuntos de `str` (`semester3_groups`,
`first_semester_students`) y `_build_model` itera `set(h12_morning) |
set(h12_afternoon)`. El orden de inserción de restricciones varía con
`PYTHONHASHSEED`, lo que cambia la trayectoria de CP-SAT aunque se fije el
tiempo determinista. El modelo canónico de M3 evita precisamente esas
iteraciones sobre sets.

## 4. Propuesta concreta de migración (sin romper los 159 tests)

Principio: **migración aditiva y por fases**, conservando la firma actual
`optimize(instance, forecast=None, weights=None, seed=42, time_limit=25.0,
pop_size=40, generations=35)` y el significado de `time_limit` como valor por
defecto. Ningún test existente (`tests/test_optimizer.py`, `test_pipeline.py`,
`test_validator.py`, etc.) cambia de interfaz ni de expectativas.

1. **Fase 1 — CP-SAT por límites deterministas.**
   - En `_Context`, exponer `sorted(self.semester3_groups)` y
     `sorted(self.first_semester_students)`; en `_build_model`, sustituir las
     iteraciones sobre uniones de sets por `sorted(...)` (idéntico a
     `_construir_modelo_semilla` de M3). Esto estabiliza el modelo entre
     procesos con distinto `PYTHONHASHSEED`.
   - Añadir a `_solve_model` un parámetro opcional
     `deterministic_time: float | None = None`; cuando se proporcione, fijar
     `num_workers=1`, `random_seed=seed` y `max_deterministic_time`, **sin**
     tocar `max_time_in_seconds`.
   - En `build_cpsat_feasible`, aceptar opcionalmente
     `deterministic_time` (y `max_cut_rounds`) y sustituir el bucle por
     `deadline` (`time.monotonic()`) por un número fijo de rondas con cortes
     deterministas, cacheando la semilla por `(instance.id, seed, forecast)`.
   - Los tests actuales que llaman `build_cpsat_feasible(..., time_limit=...)`
     siguen usando la rama temporal hasta que se activen los nuevos parámetros.

2. **Fase 2 — Presupuesto por evaluaciones en LNS, MOEA y baselines.**
   - Generalizar `_BudgetExceeded` a un presupuesto numérico: `_Evaluator`
     ya tiene `evaluations`, `budget` y `get_meta()` como único punto de
     evaluación; permitir `budget` también en las fases principales.
   - `_run_lns`: sustituir `while time.monotonic() < deadline` por
     `while evaluator.evaluations < budget_lns` y fijar `n_iter` máximo;
     cada subproblema CP-SAT usa `deterministic_time` fijo en lugar de
     `min(0.45, deadline - time.monotonic())`.
   - `_run_nsga2` / `_ScheduleProblem._evaluate`: sustituir la comprobación de
     `deadline` por `if evaluator.evaluations >= budget_moea: raise
     _BudgetExceeded()`, eliminar la semilla aleatoria del `_cpsat_repair`
     interno (derivarla del `random.Random(seed)`) y fijar `n_gen` y `pop_size`.
   - `_greedy_baseline`, `_random_baseline` y `_fallback_assignment`: acotar por
     contador de evaluaciones/iteraciones en vez de `time.monotonic()`.
   - `optimize(..., evaluation_budget: int | None = None,
     cpsat_deterministic_time: float | None = None)`: cuando
     `evaluation_budget` sea `None`, se mantiene el flujo actual por reloj
     (compatibilidad total con `pipeline.run_pipeline`, `app.py` y los 159
     tests); cuando se pase, se activa el modo determinista y se divide el
     presupuesto entre fases (p. ej. 45 % LNS, 40 % NSGA-II, 15 % baselines)
     respetando el contador global exacto.

3. **Fase 3 — Verificación y adopción.**
   - Añadir un test de regresión (sin tocar los 159 existentes) que ejecute
     `optimize(..., evaluation_budget=160)` dos veces y exija frentes bit a bit
     idénticos, `metrics['evaluations'] <= 160`, `validated=True` y
     `violations_best=0`; verificar también estabilidad entre procesos con
     `PYTHONHASHSEED` distinto.
   - `runtime_s` se conserva en `metrics` **solo como información**, nunca como
     criterio de corte. La migración completa permite que `pipeline.run_pipeline`
     ofrezca un modo reproducible opcional sin cambiar `data/resultados.json`
     ni el sitio estático.

**Compromisos y límites:** `max_deterministic_time` es reproducible para la
misma versión de OR-Tools, pero no equivale a segundos de pared ni garantiza
bit a bit identidad entre versiones distintas del solver; un presupuesto fijo
de evaluaciones hace comparables dos corridas, pero no maximiza el frente por
segundo de CPU en máquinas heterogéneas. Los resultados aquí se refieren a una
sola instancia sintética y no validan comportamiento en datos institucionales
reales.

## 5. Reproducción

```bash
python3 -m horarios_pareto.determinista
python3 -m pytest tests/test_determinismo.py -q
ruff check horarios_pareto/determinista.py tests/test_determinismo.py
```
