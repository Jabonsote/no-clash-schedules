# Escalabilidad y límites clears

## Note

Esta medición **replica planteles independientes sin acoplamiento entre ellos**. Sirve
para observar cómo crecen el tamaño del modelo y el tiempo de cómputo al sumar
unidades completas, pero **NO simula un plantel único gigante**, ni traslados entre
sedes, ni docentes o aulas compartidas, ni contención de recursos entre planteles.
Cualquier conclusión sobre "scale_benchmarkbilidad" queda acotada a ese experimento.

## Método

- Instancia base: `generator.generate_instance(42)` (26 grupos, 61 sesiones, 11 aulas,
  14 docentes, 220 alumnos, 15 cursos, 5 eventos, 140 registros históricos).
- `scale_benchmark.instancia_scale_benchmarkda(factor, seed=42)`:
  - Para `factor == 1.0` devuelve la instancia base sin modificaciones.
  - Para `factor > 1` construye `planteles = ceil(factor)` copias disjuntas con IDs
    prefijados `P1-`, `P2-`, ... en `rooms`, `professors`, `courses`, `groups`,
    `students`, `events`, `historical` y `baseline`; `SessionSpec.id` y
    `Course.prerequisites` se remapean al mismo plantel.
  - Fracción de grupos por plantel `j`: `min(1.0, factor - (j - 1))`; el recorte es
    determinism (primeros `round(26 * fracción)` grupos ordenados por ID). Así,
    `factor = 1.5` da P1=26 y P2=13 grupos (39 en total) y `factor = 2.0` da
    P1=26 y P2=26 (52 en total).
  - Los recursos (aulas, docentes, alumnos, cursos, eventos) de cada plantel se
    replican completos y **nunca se comparten**; los eventos por grupo y el histórico
    se acotan a los grupos conservados en ese plantel.
  - Todo es serializable con `io.save_instance` / `io.load_instance` (round-trip exacto).
- `scale_benchmark.benchmark_scale_benchmark(factores=(1.0, 1.5, 2.0), seed=42, time_limit=30.0)`:
  ejecuta `optimizer.optimize` con la misma semilla y el mismo presupuesto por factor,
  **sin pronóstico de demanda** (para comparar el mismo problema subyacente), y valida
  la mejor solución del frente con `validator.validate()`.
- La nota de cada `EscalaRun` incluye esta limitación y los contadores reales de
  CP-SAT, LNS y NSGA-III/SMS-EMOA. No se interpolan ni inventan cifras.

## Resultados reales

Leídos de `data/benchmark_scale_benchmark.json` (fecha UTC `2026-12-28T07:21:01+00:00`,
Python 3.12.2, OR-Tools 9.15.6755, NumPy 2.4.6, pymoo 0.6.1.6, Linux x86_64,
semilla 42, `time_limit=30.0` por factor):

| Factor | Planteles | Grupos | Sesiones | Factible | Frente | Tiempo (s) | Violaciones mejor | Estado | LNS | NSGA-III/SMS-EMOA | Evaluaciones |
|---:|---:|---:|---:|:---:|---:|---:|---:|:---|---:|---:|---:|
| 1.0 | 1 | 26 | 61 | sí | 56 | 30.266 | 0 | `FEASIBLE` | 124 | 6 | 221 |
| 1.5 | 2 | 39 | 93 | **no** | 0 | 27.593 | -1 (*) | `SIN_FACTIBLE/BASELINE_REPAIR` (`CP-SAT=BASELINE_REPAIR`) | 0 | 0 | 0 |
| 2.0 | 2 | 52 | 122 | sí | 5 | 31.466 | 0 | `FEASIBLE` | 3 | 1 | 20 |

(*) `-1` es el centinela de "sin solución que validar"; no significa una solución
con 1 violación. Tiempo total de las tres corridas: 89.325 s. Las dos soluciones
encontradas pasaron `validate()` con **0 violaciones** de las 30 reglas duras.

## Qué cuello aparece

1. **CP-SAT para la semilla factible (cuello crítico y no monotónico).**
   `optimize()` reserva hasta `min(0.7 * time_limit, 20.0)` s para
   `build_cpsat_feasible`. El modelo incluye una función objetivo suave de costos de
   posición, por lo que el solver puede dedicar el presupuesto a mejorar esa solución
   en lugar de certificar saturación; `_solve_model` descarta estados `UNKNOWN`.
   En esta corrida el factor 1.5 no alcanzó semilla factible dentro del presupuesto
   pese a que `build_cpsat_feasible(instancia_scale_benchmarkda(1.5), seed=42, time_limit=30.0)`
   sí devolvió una solución válida en 14.7 s en una prueba de diagnóstico: la
   instancia no es infactible, **el límite de reloj de la fase de semilla sí lo es**.
   En otra ejecución con idéntica semilla, factores y presupuesto, los tres factores
   fueron factibles con frentes de 70, 8 y 1 soluciones (tiempos 29.806, 30.994 y
   31.089 s). Esa variabilidad se reporta para no presentar una sola corrida como
   garantía de scale_benchmarkbilidad.
2. **LNS / NSGA-III/SMS-EMOA quedan sin presupuesto.** Cuando CP-SAT consume el presupuesto,
   el número de evaluaciones cae (221 en factor 1.0 frente a 20 en factor 2.0), las
   mejoras LNS de 124 a 3 y el frente de Pareto de 56 a 5 soluciones. El cuello
   observable al crecer no es la factibilidad de la instancia, sino la **profundidad
   de la exploración multiobjetivo** bajo un presupuesto fijo: queda menos tiempo para
   proponer y validar vecindarios tras la fase CP-SAT.
3. **Validador.** `validate()` se invoca en cada evaluación candidata y recorre las
   30 reglas duras (varias con comparación por pares de reuniones). No se aisló su
   tiempo con un cronómetro separado, por lo que **no se afirma** que sea el cuello
   dominante; sí se mide que las 30 reglas se verifican por completo en la mejor
   solución de cada corrida.

## Cuándo conviene descomponer

- **Por plantel:** conviene cuando las sedes no comparten docentes, aulas ni alumnos
  (exactamente el supuesto de este experimento). La descomposición es *exacta*:
  resolver cada plantel por separado (incluso en paralelo) produce la misma calidad
  que resolver la unión, con subsistemas pequeños y frente propio por sede. No es
  válida si hay docentes que viajan entre sedes o aulas compartidas; ahí harían falta
  restricciones de acoplamiento que este modelo **no implementa**.
- **Por turno (M/V):** puede ayudar a acortar el modelo cuando el cuello es CP-SAT,
  pero es **aproximada**: la regla H12 (buffer entre turnos en la misma sala) y la
  carga semanal docente (H09) acoplan matutino y vespertino, así que requiere un
  paso de reconciliación o relajación explícita. No se midió en este benchmark.

## Límites de la medición

- Datos 100 % sintéticos y reproducibles; ningún dato institucional real.
- Sólo se midieron factores 1.0, 1.5 y 2.0 (hasta 2 planteles y 122 sesiones),
  una sola semilla y un solo juego de hardware. No se infiere complejidad asintótica
  ni comportamiento a 10 o 100 planteles.
- Los tiempos dependen del reloj de pared y de la carga de la máquina; CP-SAT con
  `num_workers=1` y límites temporales puede dar resultados distintos entre ejecuciones
  aunque la semilla sea la misma. Para reproducir la tabla, usa
  `python3 -m noclash.scale_benchmark` y lee el JSON generado.
- No se incluye el pronóstico de demanda (`demand_ml`) en el benchmark, ni
  contingencys, ni interacción entre sedes. Por tanto, estos números **no**
  respaldan afirmaciones sobre un plantel único de gran tamaño ni sobre traslados
  entre sedes.
