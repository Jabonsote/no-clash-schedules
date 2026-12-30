# Validación multi-semilla del pipeline

## Método

- Comando reproducible: `python3 -m horarios_pareto.benchmark_semillas` (escribe
  `data/benchmark_semillas.json` en UTF-8 con `ensure_ascii=False`). Sin red.
- Para cada semilla de `(1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)` se invoca una vez
  `pipeline.run_pipeline(seed=s, time_limit=30.0)`: genera la instancia sintética
  con `generate_instance(s)`, pronostica matrícula con `ml_demanda.train_demand_model`
  (corte temporal, LightGBM frente a «último valor conocido», acotado por la mayor
  sala realmente compatible con cada grupo), construye el frente con
  `optimizer.optimize` (CP-SAT → LNS → NSGA-II, `num_workers=1`, presupuesto de
  **reloj de pared**), entrena y compite el surrogate DL contra LightGBM, y audita
  la línea base y la mejor solución con `validator.validate` sobre las **30 reglas
  duras H01–H30**.
- `runtime_s` es `optimization.runtime_s` (tiempo de la fase de optimización,
  acotado por `time_limit`); la `nota` de cada fila incluye además el tiempo total
  de `run_pipeline` (que suma ML, optimización y DL).
- `hv_2d` es el hipervolumen 2D sobre el **par fijo de objetivos**
  `('eficiencia_salas', 'fragilidad')`, registrado en `metrics["hv_objectives"]`,
  con punto de referencia `(1.1, 1.1)`. Al ser fijo e independiente del frente
  realizado, las diez corridas son comparables entre sí en ese par.
- `valido=True` exige simultáneamente frente no vacío, `best_report.valid == True`,
  `violations_mejor == 0` y `optimization.validated == True`. Si `run_pipeline`
  lanza una excepción o no hay frente, la semilla **no se omite**: se registra con
  `valido=False`, la razón exacta en `nota` y `-1` / `-1.0` como centinela de
  «no medido» (nunca se inventan cifras).
- Entorno real (leído de `meta` en `data/benchmark_semillas.json`): fecha UTC
  `2026-12-29T05:31:08+00:00`, Python 3.12.2, OR-Tools 9.15.6755, pymoo 0.6.1.6,
  LightGBM 4.6.0, Linux x86_64, semillas `(1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)`,
  `time_limit=30.0 s` por semilla.

## Tabla real de las 10 semillas

Todas las cifras provienen de `corridas` en `data/benchmark_semillas.json` (sin
redondeo adicional respecto al JSON).

| Semilla | `valido` | `violations_base` | `violations_mejor` | `front_size` | `mae_ml` | `mae_ml_baseline` | `uses_model` | `mae_dl` | `mae_lgbm` | `uses_dl` | `runtime_s` | `hv_2d` |
|---:|:---:|---:|---:|---:|---:|---:|:---:|---:|---:|:---:|---:|---:|
| 1 | sí | 483 | 0 | 46 | 0.7583 | 1.0857 | sí | 0.00535 | 0.00458 | no | 29.966 | 0.540708 |
| 2 | sí | 500 | 0 | 92 | 0.8681 | 1.0571 | sí | 0.00547 | 0.00516 | no | 30.069 | 0.546025 |
| 3 | sí | 490 | 0 | 31 | 1.0604 | 1.3143 | sí | 0.00462 | 0.00432 | no | 29.831 | 0.537865 |
| 4 | sí | 491 | 0 | 46 | 0.9987 | 1.2857 | sí | 0.00559 | 0.00546 | no | 29.976 | 0.524916 |
| 5 | sí | 492 | 0 | 52 | 0.8682 | 1.1429 | sí | 0.00485 | 0.00457 | no | 30.025 | 0.528855 |
| 6 | sí | 496 | 0 | 22 | 0.8906 | 1.2571 | sí | 0.00510 | 0.00505 | no | 29.860 | 0.522256 |
| 7 | sí | 498 | 0 | 70 | 0.9300 | 1.2571 | sí | 0.00463 | 0.00447 | no | 30.178 | 0.533709 |
| 42 | sí | 485 | 0 | 67 | 0.8043 | 1.0000 | sí | 0.00483 | 0.00461 | no | 29.869 | 0.527701 |
| 99 | sí | 485 | 0 | 61 | 0.8881 | 1.1143 | sí | 0.00529 | 0.00493 | no | 29.983 | 0.544535 |
| 2026 | sí | 484 | 0 | 25 | 0.9349 | 1.2000 | sí | 0.00484 | 0.00447 | no | 29.602 | 0.542864 |

Detalle verificable de cada `nota` (estado real del solver y contadores):

| Semilla | `CP-SAT` | LNS | NSGA-II | Evaluaciones | Tiempo `run_pipeline` (s) | Decisión DL |
|---:|:---|---:|---:|---:|---:|:---|
| 1 | `FEASIBLE` | 153 | 11 | 305 | 34.030 | descartado |
| 2 | `FEASIBLE` | 166 | 11 | 365 | 33.795 | descartado |
| 3 | `FEASIBLE` | 19 | 9 | 106 | 50.650 | descartado |
| 4 | `FEASIBLE` | 182 | 10 | 232 | 34.310 | descartado |
| 5 | `FEASIBLE` | 127 | 9 | 296 | 34.499 | descartado |
| 6 | `FEASIBLE` | 14 | 10 | 78 | 56.375 | descartado |
| 7 | `FEASIBLE` | 170 | 9 | 264 | 34.348 | descartado |
| 42 | `FEASIBLE` | 138 | 6 | 222 | 34.592 | descartado |
| 99 | `FEASIBLE` | 174 | 13 | 315 | 34.915 | descartado |
| 2026 | `FEASIBLE` | 44 | 13 | 113 | 42.459 | descartado |

La semilla 42 de este benchmark (frente 67, `hv_2d` 0.527701, 222 evaluaciones)
difiere de la corrida base congelada en `data/resultados.json` (frente 42,
`time_limit=25.0`): mismo generador y semilla, pero distinto presupuesto y distinta
carga de reloj de pared. Esa variación se documenta, no se disfraza.

## Hallazgo corregido: causa raíz de la semilla 2026

En una validación anterior, `run_pipeline(seed=2026, time_limit=30.0)` fallaba tras
~1 s con `RuntimeError: El optimizador no devolvió ninguna solución en el frente de
Pareto`. El diagnóstico mostró que **no era agotamiento del reloj**: el modelo CP-SAT
con el forecast era `INFEASIBLE` en ~0.2 s, mientras que sin forecast era `OPTIMAL`.
La causa raíz estaba en `ml_demanda._capacity_bound`: acotaba la matrícula
pronosticada al aforo máximo *global* del turno (45), ignorando que los grupos con
sesión de laboratorio y alumnos `needs_accessible` solo tienen laboratorios
accesibles de aforo **24**. El modelo pronosticó 25 alumnos en `G02` y `G24`,
dejando dominios vacíos en CP-SAT.

**Corrección:** acotar el forecast a la mayor capacidad de una sala *realmente
compatible* con cada grupo (turno H23, equipo H06, laboratorio H07 y accesibilidad
H16), documentando cada recorte en `DemandResult.note` (p. ej. `G02 25→24`,
`G24 25→24`). Con esta corrección, **las 10 semillas validan** con 0 violaciones, y
el par de `hv_2d` se fija a `('eficiencia_salas', 'fragilidad')` para hacerlo
comparable entre corridas.

## Análisis de dispersión: qué varía y por qué

1. **La instancia sintética cambia con la semilla.** `generate_instance(s)` produce
   matrículas, disponibilidades, eventos, histórico y línea base distintos: por eso
   `violations_base` va de **483 a 500** y el MAE de la baseline de **1.0000 a 1.3143**.
   El forecast elegido por el modelo (`uses_model=True` en las 10 corridas) también
   cambia la matrícula esperada por grupo y, con ella, las restricciones de aforo
   H05/H21.
2. **El presupuesto de reloj de pared gobierna la profundidad de exploración.**
   `optimize()` fija una ventana de tiempo (`min(0.7 * time_limit, 20.0)` para la
   semilla CP-SAT) y reparte el resto entre LNS y NSGA-II hasta agotar el límite.
   Con 30 s, las corridas de optimización terminan entre **29.602 y 30.178 s** pero
   realizan entre **78 y 365 evaluaciones**, **14 a 182 mejorías LNS** y **6 a 13
   mejorías NSGA-II**. De ahí la dispersión del frente (**22 a 92 soluciones**) y de
   `hv_2d` (**0.522256 a 0.546025**). Esa variabilidad es de exploración, no de
   corrección; el tiempo total de `run_pipeline` (33.795–56.375 s) incluye además ML y DL.
3. **Lo que NO cambia: 0 violaciones en las 10 corridas.** Todas pasan `validate()`
   con **0 violaciones de H01–H30** frente a 483–500 de la línea base artesanal
   simulada (reducción del 100 %), porque ninguna solución se publica sin pasar por
   el validador determinista.
4. **Adopción de ML y DL por regla, no por moda.** El ML tabular supera a su
   baseline en las 10 corridas (`uses_model=True`; p. ej. 0.7583 vs 1.0857 en
   semilla 1). El surrogate MLP **no supera a LightGBM en ninguna de las 10** y se
   descarta en todas con su MAE registrado, en línea con `docs/DECISIONES.md`
   (ADR-3): no hay ventaja estable del DL sobre datos de esta escala.

## Criterios de aceptación verificados

| Criterio | Verificación sobre `data/benchmark_semillas.json` | Resultado |
|---|---|---|
| Las 10 semillas quedan registradas, sin ocultar fallos | `resumen.total_corridas == 10`, `resumen.semillas_no_validas == []` | ✅ |
| Cero violaciones en la mejor solución de cada semilla | `violations_mejor == 0` y `valido == True` en las 10 | ✅ (10/10) |
| Auditoría de las 30 reglas duras y mejora frente a la línea base | `violations_base` 483–500 → `violations_mejor` 0 | ✅ |
| Frente no dominado, hipervolumen comparable y tiempo acotado | `front_size` 22–92, `hv_2d` 0.522256–0.546025 (par fijo), `runtime_s` 29.602–30.178 | ✅ |
| ML con corte temporal frente a baseline explícita | `uses_model == True` y `mae_ml < mae_ml_baseline` en las 10 | ✅ |
| DL medido y descartado con honestidad | `uses_dl == False` en las 10, con `mae_dl` y `mae_lgbm` registrados | ✅ |
| Sin red, sin datos personales, metadatos reales | `meta` con python/ortools/pymoo/lightgbm/semillas/presupuesto/fecha; tests bloquean `socket.create_connection` | ✅ |
| Coherencia con `docs/ESCALABILIDAD.md` | Misma sensibilidad a CP-SAT y presupuesto de reloj; se reportan límites y negativos sin interpolarlos | ✅ |

## Qué NO se puede afirmar

- **Datos sintéticos en la optimización.** Ninguna cifra de esta tabla describe un
  horario institucional real: la instancia la genera `generate_instance`, la «línea
  base» es un horario artesanal simulado con greedy first-fit sin validar, y no hay
  datos personales de alumnos. `data/real/` contiene 57 filas públicas reales de la
  UNAM FI solo como demostración de ingesta y auditoría informativa, no como entrada
  de este benchmark.
- **Una sola familia de instancias.** Siempre es una preparatoria sintética de dos
  turnos (26 grupos, 61 sesiones, 11 aulas, 14 docentes, 220 alumnos, 30 reglas).
  No se puede extrapolar a otras escuelas, reglas distintas, planteles únicos
  grandes ni traslados entre sedes; véanse los límites de
  [`docs/ESCALABILIDAD.md`](ESCALABILIDAD.md).
- **Sin validación institucional.** No hay convenio, autorización ni comparación
  contra el horario vigente de una escuela real; por tanto no se afirma que el
  modelo «resuelva» un caso institucional ni que sea aplicable en producción.
- **Sin garantía universal de factibilidad.** Diez semillas de una familia no
  demuestran que toda instancia ni todo presupuesto sea suficiente; el techo de
  forecast por sala compatible corrige la causa encontrada, pero otras reglas o
  datos reales podrían hacer infactible una instancia. El pipeline nunca relaja
  una regla dura en silencio.
- **Sin inferencia estadística ni asintótica.** Diez corridas puntuales en una sola
  máquina y un solo `time_limit` no estiman media, varianza ni complejidad
  asintótica; los tiempos y tamaños de frente variarán al repetir el comando por
  la dependencia del reloj de pared y la carga del equipo. Para reproducir la
  tabla, ejecuta `python3 -m horarios_pareto.benchmark_semillas` y lee el JSON
  generado, sin comparar cifras de ejecuciones distintas como si fueran idénticas.
- **Sin ventaja probada del DL ni del frente frente a un único objetivo.** El DL
  se descartó en las 10 semillas; no se afirma que el MLP acelere ni mejore el
  optimizador de forma estable, y el frente solo es útil si el decisor valora los
  6 objetivos en conflicto.
