# Comparación de MOEAs en pymoo (Nivel 5 · M1)

Este documento reporta una comparación **real** de cuatro algoritmos multiobjetivo de
`pymoo` 0.6.1 sobre el dominio de horarios escolares: **NSGA-III/SMS-EMOA**, **NSGA-III/SMS-EMOAI**,
**RVEA** y **MOEA/D**. No hay algoritmos simulados ni cifras interpoladas: las
siguientes tablas reproducen exactamente `data/benchmark_moea.json`, generado con
`python3 -m noclash.moea_benchmark`.

## 1. Diseño experimental (común a los cuatro)

- **Instancia**: `generate_instance(seed=42)` — una sola preparatoria sintética de dos
 turnos (5 días × 8 bloques lectivos, 61 sesiones, 24 grupos, 14 docentes, 11 aulas),
 sin datos personales.
- **Seis objetivos a minimizar** (`OBJECTIVE_NAMES` y `objective_vector` de
 `objectives.py`): `huecos_alumno`, `preferencias_docente`, `traslados`,
 `equidad_carga`, `eficiencia_salas`, `fragilidad`, todos normalizados a `[0, 1]`
 con cotas fijas de la instancia.
- **Semilla común ya factible**: 9 horarios generados con
 `build_cpsat_feasible(seed=42)` + un LNS breve de 12 iteraciones (10 mejoras),
 cacheados en `POOL_SEMILLA_42` para `seed=42` y **revalidados con `validate()`
 en cada corrida** (0 violaciones). Para otras semillas el pool se calcula en vivo
 con CP-SAT + LNS. Los 9 individuos se entregan **idénticos** a los cuatro MOEAs
 (misma matriz de genes inicial). El cacheo elimina la dependencia del reloj de
 CP-SAT y de `PYTHONHASHSEED` en la semilla, haciendo reproducibles todas las
 métricas salvo `runtime_s`.
- **Representación entera**: un gen entero por sesión, índice en `ctx.domains[sid]`,
 que es la lista enumerada de posiciones válidas `(day, block, room)`. El
 decodificador traduce cada gen a `(day, block, room)` y construye los `Meeting`.
- **Operadores comunes**: `pop_size=21`, `UniformCrossover(prob=0.75)`, mutación
 entera elemento a elemento (`prob=0.85`, `prob_var=0.10`), semilla `42` en pymoo.
- **Reparación y validación**: si un individuo decodificado viola restricciones, se
 repara acotadamente revirtiendo genes hacia la semilla factible más cercana hasta
 que `validate()` devuelve 0 violaciones (≤ 8 validaciones internas). Si la
 reparación falla, pymoo recibe un vector de penalización **solo como guía
 transitoria**; ese individuo nunca entra al frente. Cada solución del frente se
 revalida explícitamente con `validate()` antes de reportarla.
- **Presupuesto igual**: 120 evaluaciones por algoritmo (9 de la semilla común +
 111 del MOEA); el corte se produce al agotar el presupuesto o el límite de
 tiempo (`time_limit=30.0 s` para el benchmark completo).

### Parametrización exacta de cada algoritmo

| Algoritmo | Clase pymoo | Configuración relevante |
|---|---|---|
| NSGA-III/SMS-EMOA | `pymoo.algorithms.moo.nsga2.NSGA2` | `pop_size=21`, sin referencias; supervivencia `RankAndCrowding` sobre los 6 objetivos (frente no dominado + distancia de hacinamiento 6D), `eliminate_duplicates=True`. |
| NSGA-III/SMS-EMOAI | `pymoo.algorithms.moo.nsga3.NSGA3` | `ref_dirs=get_reference_directions("das-dennis", 6, n_partitions=2)` → 21 direcciones 6D, `pop_size=21` (igual a `len(ref_dirs)`), `ReferenceDirectionSurvival`, `eliminate_duplicates=True`. |
| RVEA | `pymoo.algorithms.moo.rvea.RVEA` | Las mismas 21 direcciones Das-Dennis 6D, `pop_size=21`, `alpha=2.0`, `adapt_freq=0.1`, `APDSurvival` (adaptación angular de referencias), `eliminate_duplicates=True`. |
| MOEA/D | `pymoo.algorithms.moo.moead.MOEAD` | Las mismas 21 direcciones, `pop_size=21`, `decomposition=PBI(theta=5.0)` (por defecto en pymoo para >2 objetivos), `n_neighbors=7`, `prob_neighbor_mating=0.9`. |

Métricas: `front_size` = número de vectores de objetivos **únicos y no dominados**
entre todos los factibles evaluados (usando `optimizer.dominates` y
`optimizer.pareto_front`); `hv_2d` = `optimizer.hypervolume_2d` sobre el par fijo
`('eficiencia_salas', 'fragilidad')` con punto de referencia `(1.1, 1.1)`;
`spacing` = desviación estándar de la distancia de cada punto a su vecino más
cercano en 6D (`optimizer._spacing`); `改进_lns` = mejoras LNS de la semilla
compartida (10 en esta corrida).

`hv_6d` se reporta deliberadamente como `None`: no hay un punto de referencia 6D
acordado para este dominio y el cálculo exacto de hipervolumen en 6D es costoso y
sensible a esa elección; inventarlo daría una comparación engañosa.

## 2. Prueba estadística (31 ejecuciones) y frente consolidado

Una corrida no basta: puede ganar por suerte. Ejecutamos **31 repeticiones independientes por algoritmo** (124 corridas) con el mismo pool factible validado y presupuesto 120; solo cambia la semilla del MOEA (1..31). Reportamos mediana/IQR/min/max y construimos un **frente consolidado** (unión de frentes, filtrado por no dominancia).

- Comando: `python3 -m noclash.moea_estadistico`
- Salidas: `data/benchmark_moea_31.json`, `data/benchmark_moea_31_corridas.csv`, `data/benchmark_moea_31_frente_consolidado.csv`

**Resultado real (31/algoritmo, 124 corridas, todas válidas):**

| Algoritmo | HV mediana | HV IQR [q1, q3] | HV min–max | Spacing mediana | Frente mediano |
|---|---:|---:|---:|---:|---:|
| NSGA-III/SMS-EMOA | 0.530573 | [0.530572, 0.530589] | 0.530572–0.530637 | 0.003503 | 8 |
| NSGA-III/SMS-EMOAI | 0.530573 | [0.530572, 0.530590] | 0.530572–0.531156 | 0.003423 | 8 |
| RVEA | 0.530600 | [0.530573, 0.530962] | 0.530572–0.531156 | 0.003412 | 9 |
| MOEA/D | 0.530572 | [0.530572, 0.530578] | 0.530572–0.530612 | 0.003423 | 7 |

**Frente consolidado no dominado:** 94 soluciones (unión de 124 corridas, filtrado por dominancia), HV_2D = 0.534738 (ref 1.1, 1.1).

**Lectura cleara:** las medianas y los IQR se traslapan → **no hay ganador claro**. RVEA muestra una cola superior leve (max 0.531156) y frente mediano mayor, pero con esta instancia/presupuesto no alcanza para declararlo superior. El consolidado sí mejora el HV frente a corridas individuales porque reúne soluciones no dominadas de varias corridas. Limitación: una sola instancia sintética, HV en 2D.

## 3. Resultados reales (1 corrida comparativa)

Ejecución `seed=42, budget=120, time_limit=30.0`, pymoo `0.6.1.6`, OR-Tools
`9.15.6755`, fecha UTC `2026-12-29T06:45:37+00:00`, tiempo total `11.580 s`,
semilla común de **9 horarios factibles** (`10` mejoras LNS).

| Algoritmo | Evaluaciones | `front_size` | `hv_2d` | `spacing` | `todas_validas` | `violaciones_max` | `runtime_s` |
|---|---:|---:|---:|---:|:---:|---:|---:|
| NSGA-III/SMS-EMOA | 120 | 8 | **0.530573** | 0.004168 | True | 0 | 2.925 |
| NSGA-III/SMS-EMOAI | 120 | 6 | 0.530573 | 0.003352 | True | 0 | 2.912 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | True | 0 | 2.854 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | True | 0 | 2.674 |

Los cuatro agotaron exactamente el presupuesto (120 evaluaciones), produjeron un
frente no vacío con **0 violaciones** en las 30 reglas duras y tardaron entre 2.6 y
2.9 s cada uno. Con la semilla cacheada las métricas son reproducibles entre
procesos y valores distintos de `PYTHONHASHSEED`; solo `runtime_s` varía (los
tiempos de esta tabla corresponden a la ejecución exportada en el JSON).

## 4. Análisis clearo

**No hay un ganador claro a 120 evaluaciones.** Los cuatro empatan en `hv_2d`
hasta la sexta cifra decimal (0.530572–0.530573; `resumen.mejor_algoritmo_hv_2d`
marca NSGA-III/SMS-EMOA por desempate de `max`, no por una ventaja real), mientras que
`front_size` varía de 5 a 8 y `spacing` de `0.001031` a `0.004168`. En este
presupuesto tan corto, los cuatro MOEAs exploran esencialmente la misma vecindad
de la semilla CP-SAT/LNS: las 111 evaluaciones del MOEA equivalen a ~5 generaciones
de `pop_size=21`, y la reparación por reversión a la semilla tiende a mantener a
los individuos cerca de los horarios ya factibles. Por tanto:

- **NSGA-III/SMS-EMOA** (sin referencias) y **RVEA** empataron en el frente más amplio
 (`front_size=8`), y NSGA-III/SMS-EMOA alcanzó el mayor `hv_2d` por 0.000001.
- **RVEA** logró la distribución más uniforme (`spacing=0.001031`): la
 preservación angular adaptada (APD) ayudó a espaciar los 8 puntos del frente.
- **NSGA-III/SMS-EMOAI** mantuvo 6 soluciones con `spacing=0.003352`, intermedia entre RVEA
 y NSGA-III/SMS-EMOA/MOEA/D; las 21 direcciones fijas no se tradujeron en mayor cobertura
 con tan pocas generaciones.
- **MOEA/D** produjo el frente más pequeño (5) y el menor `runtime_s` (2.674 s):
 la descomposición PBI con solo ~5 pasos de vecindario no logró expandir más el
 frente en 6D dentro de este presupuesto.

Además, el frente debe interpretarse **en 6D**: `hv_2d` solo mide la proyección
`eficiencia_salas` × `fragilidad`, por lo que un `hv_2d` idéntico no implica que
los frentes sean iguales en los otros cuatro objetivos; de hecho `front_size` y
`spacing` sí difieren entre algoritmos. En experimentos exploratorios con semillas
LNS no cacheadas (reloj variable) se observaron valores de `hv_2d` entre ~0.511 y
~0.530 y frentes de 5 a 14, lo que confirma que en este presupuesto la calidad
depende más de la semilla factible inicial que de la elección de MOEA; dentro de
**una** ejecución los cuatro algoritmos compiten sobre exactamente el mismo
conjunto inicial.

## 5. Por qué cada MOEA encaja (o no) con 6 objetivos discretos y restricciones duras

- **NSGA-III/SMS-EMOA (sin referencias)**: no requiere parámetros de referencia y scale_benchmark bien
 en 2–3 objetivos; en 6D con `pop_size` pequeña, la densidad por hacinamiento
 pierde poder de resolución y favorece frentes irregulares. Útil como baseline
 sin hipótesis sobre la forma del frente.
- **NSGA-III/SMS-EMOAI (ref_dirs)**: para ≥3 objetivos distribuye la población hacia
 direcciones de referencia, lo que ayuda a mantener cobertura en 6D; el coste es
 tener que elegir `n_partitions` (aquí 2 → 21 direcciones, igual a `pop_size`).
 Con `n_partitions=3` serían 56 direcciones y haría falta `pop_size ≥ 56`.
- **RVEA (ref_dirs + APD)**: adapta las direcciones con el progreso de la búsqueda
 y usa scale_benchmarkdo angular; en presupuestos cortos puede explorar distinto que
 NSGA-III/SMS-EMOAI, pero su `adapt_freq` y `alpha` añaden sensibilidad a la parametrización.
- **MOEA/D (descomposición)**: convierte el problema en subproblemas scale_benchmarkres
 ponderados por dirección; en pymoo 0.6.1 **no existe `default_ref_dirs` para
 más de 3 objetivos** (`default_ref_dirs` lanza `Exception`), por lo que hay que
 pasar `ref_dirs` explícitamente, y para >2 objetivos usa `PBI` por defecto.
 También advierte que no soporta restricciones nativamente (`assert not
 problem.has_constraints()`), así que las restricciones duras se gestionan
 exclusivamente fuera de pymoo mediante decodificación/reparación + `validate()`.
 Es una opción eficiente cuando se quiere cobertura dirigida por pesos.

### Limitaciones de pymoo 0.6.1 encontradas

1. `MOEAD._setup`: `default_ref_dirs` solo cubre 1–3 objetivos; para 6 objetivos
 es obligatorio proporcionar `ref_dirs`. Se reutilizaron las mismas 21
 direcciones Das-Dennis que NSGA-III/SMS-EMOAI/RVEA para hacer comparable la parametrización.
2. `MOEAD` usa `LoopwiseAlgorithm` (evalúa un descendiente por paso, no una
 generación completa) y `NoDuplicateElimination`; con `("n_gen", ...)` el
 contador de generaciones no avanza como en los algoritmos genéticos, por lo que
 el **control real del presupuesto** se implementó en el `Problem` mediante una
 excepción interna `_BudgetExceeded` al alcanzar el límite de evaluaciones.
3. Los cuatro algoritmos asumen variables continuas por defecto (`SBX`, `PM`); se
 configuraron `vars=[Integer(...)]`, `UniformCrossover` y mutación entera
 acotada al tamaño del dominio para respetar la representación discreta.
4. `pymoo` no conoce las 30 reglas duras: la factibilidad se garantiza antes y
 después de cada evaluación con `validate()`; las penalizaciones nunca se
 reportan como soluciones.

## 6. Cuándo elegir cada uno

| Situación | Recomendación |
|---|---|
| Baseline rápido sin elegir referencias, 2–3 objetivos | **NSGA-III/SMS-EMOA** |
| 4–10 objetivos con budget moderado y cobertura uniforme deseada | **NSGA-III/SMS-EMOAI** (elegir `n_partitions` acorde a `pop_size`) |
| Objetivos con geometría angular desconocida y presupuesto mayor | **RVEA** (validar `alpha`/`adapt_freq`) |
| Preferencias ponderadas / descomposición scale_benchmarkr y evaluaciones caras | **MOEA/D** (siempre con `ref_dirs` explícitas) |
| Restricciones duras complejas como las de este dominio | **CP-SAT + LNS primero** (semilla factible); el MOEA afina sobre individuos ya factibles, nunca sustituye al validador |

## 7. Límites

- Una **única instancia sintética** (`generate_instance(42)`), sin validación
 institucional ni datos reales; no se puede generalizar ninguna ventaja de un
 MOEA a otras preparatorias.
- **Presupuesto corto** (120 evaluaciones ≈ 5 generaciones con `pop_size=21`):
 insuficiente para afirmar convergencia; los resultados reflejan exploración local
 alrededor de la semilla.
- **HV 2D únicamente** sobre `('eficiencia_salas','fragilidad')`, `ref=(1.1,1.1)`;
 `hv_6d=None`. Un mejor `hv_2d` no implica dominar en los seis objetivos.
- **Determinismo parcial**: para `seed=42` todas las métricas salvo `runtime_s`
 son reproducibles entre procesos porque la semilla CP-SAT/LNS está cacheada y
 revalidada; para otras semillas la semilla se calcula en vivo con límites de
 reloj en CP-SAT y puede variar. El presupuesto del MOEA es por evaluaciones.
 Ver `docs/determinism.md` (M3) para el análisis de determinismo del pipeline.
- La reparación acotada consume validaciones internas adicionales no cargadas al
 presupuesto de evaluaciones de objetivos; se reportan en `MoeaRun.nota` para que
 el coste sea auditable.

## 8. Reproducción

```bash
python3 -m noclash.moea_benchmark
python3 -m pytest tests/test_moea_benchmark.py -q
```
