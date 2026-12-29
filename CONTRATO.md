# Contrato técnico (congelado) — Horarios-Pareto

Todos los módulos importan `horarios_pareto.domain`. **No modificar `domain.py` ni `CONTRATO.md`.**
Si algo del contrato no alcanza, reportarlo al final en lugar de cambiar la interfaz.

## Estructura de archivos y dueños (no tocar archivos de otros agentes)

| Agente | Archivos propios |
|---|---|
| A · Datos | `horarios_pareto/generator.py`, `horarios_pareto/io.py`, `data/instancia_prepa.json`, `data/instancia_prepa.csv` |
| B · Reglas y objetivos | `horarios_pareto/validator.py`, `horarios_pareto/objectives.py` |
| C · Optimización | `horarios_pareto/optimizer.py` |
| D · ML + pipeline | `horarios_pareto/ml_demanda.py`, `horarios_pareto/pipeline.py`, `data/resultados.json` |
| E · Demo y portafolio | `horarios_pareto/app.py`, `site/index.html`, `site/styles.css`, `site/data.js`, `horarios_pareto/build_site.py` |
| F · Docs y tests | `docs/FORMULACION.md`, `README.md`, `tests/test_*.py`, `requirements.txt` |

Idioma: docstrings, documentación y UI en **español**; identificadores de código en inglés.
Sin `git init`, commits ni push. Datos 100 % sintéticos y reproducibles (`seed=42`).

## API exacta que cada módulo expone

### A · `generator.py` / `io.py`
- `generate_instance(seed: int = 42) -> SchoolInstance`
- `io.save_instance(instance: SchoolInstance, path: str | Path) -> None`
- `io.load_instance(path: str | Path) -> SchoolInstance`
- `io.save_schedule(schedule: Schedule, path: str | Path) -> None`
- `io.load_schedule(path: str | Path) -> Schedule`
- `io.schedule_to_rows(instance: SchoolInstance, schedule: Schedule) -> list[dict]`
- `io.main()` → genera `data/instancia_prepa.json` y `data/instancia_prepa.csv`.

**Requisitos de la instancia:** preparatoria de 2 turnos, 5 días × 8 bloques lectivos
(M = 0..3, V = 5..8, bloque 4 = comida/limpieza), ~24–30 grupos, ~14 docentes,
~11 aulas (incluir 2 laboratorios con aforo 24 y equipo especial), ~220 alumnos,
~60 sesiones (`SessionSpec`), eventos institucionales (Consejo Técnico miércoles,
parciales, tutorías), historial de 4 periodos (~100–200 filas `HistoricalRecord`)
con señal de demanda para optativas, y `instance.baseline` = horario artesanal
simulado ( greedy first-fit sin validar ) con violaciones reales, etiquetado así.
Todo determinista para la misma semilla; sin nombres reales de personas.

### B · `validator.py` / `objectives.py`
- `HARD_RULES: dict[str, str]` — códigos `H01`..`H30` → descripción (≥ 25 reglas).
- `validate(instance: SchoolInstance, schedule: Schedule, forecast: dict[str, int] | None = None) -> ValidationReport`
  - `forecast` sustituye `group.enrollment` para el chequeo de aforo.
  - Reglas mínimas: sesiones completas y válidas (H01), sin traslape de sala (H02),
    docente (H03), grupo (H04), aforo (H05), equipo (H06), sesión de laboratorio en
    aula de lab con 2 bloques contiguos (H07), disponibilidad docente (H08),
    carga diaria/semanal docente (H09), eventos (H10), turno correcto (H11),
    buffer entre turnos en la misma sala (H12), sin salto de edificio para docente
    en bloques consecutivos (H13), sin traslape de alumnos (H14), tope de bloques
    diarios por alumno (H15), aula accesible si alumno lo requiere (H16),
    colchón ≥ 1 aula libre por edificio y bloque (H17), y ≥ 8 reglas adicionales
    realistas (limpieza, lab no para teoría, Same-building para primer año, etc.).
  - Cada violación lleva `rule`, `message`, `session_ids`, `evidence`.
- `OBJECTIVE_NAMES: tuple[str, ...] = ("huecos_alumno", "preferencias_docente", "traslados", "equidad_carga", "eficiencia_salas", "fragilidad")` (todas **minimizar**).
- `evaluate(instance, schedule, forecast=None) -> dict[str, float]` (valores crudos).
- `normalize(raw: dict[str, float], instance: SchoolInstance) -> dict[str, float]` (0..1 determinista, sin dependencias de corrida).
- `objective_vector(instance, schedule, forecast=None) -> list[float]` en orden `OBJECTIVE_NAMES`.
- `weighted_score(instance, schedule, weights: dict[str, float], forecast=None) -> float` (menor es mejor).

### C · `optimizer.py`
- `build_cpsat_feasible(instance, forecast=None, seed=42, time_limit=15.0) -> Schedule | None`
  - Modelo CP-SAT con OR-Tools (`ortools.sat.python.cp_model`): variables `x[s, day, block, room]`,
    restricciones duras del validador; debe devolver `None` si no hay factible.
- `optimize(instance, forecast=None, weights=None, seed=42, time_limit=25.0, pop_size=40, generations=35) -> OptimizationResult`
  - `OptimizationResult` con: `front: list[Schedule]` (frente de Pareto no dominado,
    ≥ 4 soluciones), `baselines: dict[str, list[Schedule]]` (`"greedy"`, `"aleatorio_reparado"`),
    `metrics: dict` (nº de evaluaciones, hipervolumen 2D normalizado, espaciamiento,
    tasa de factibilidad, tiempo), `runtime_s: float`, `validated: bool`.
  - Flujo: CP-SAT (semilla factible) → LNS / vecindarios sobre soluciones factibles →
    pymoo (`NSGA-II` o `NSGA-III`) sobre individuos ya factibles con reparación;
    **toda solución devuelta pasa por `validate()` con 0 violaciones**.
  - Cada `Schedule.meta` incluye `objective_vector` (normalizado), `raw_objectives`,
    `weighted_score`, `strategy`, `evaluations`.
- `dominates(a: list[float], b: list[float]) -> bool`, `pareto_front(vectors, values)`,
  `hypervolume_2d(vectors, ref=(1.1, 1.1))`.

### D · `ml_demanda.py` / `pipeline.py`
- `train_demand_model(instance: SchoolInstance) -> DemandResult`
  - `DemandResult(mae_model: float, mae_baseline: float, uses_model: bool,
    forecast: dict[str, int], feature_importance: list[tuple[str, float]],
    note: str, split_info: str)`
  - Usa `HistoricalRecord` con corte temporal (periodos anteriores → último periodo).
  - LightGBM (o `HistGradientBoostingRegressor` si LightGBM falla) contra baseline
    "último valor conocido / promedio móvil". **Si el modelo no baja el MAE,
    `uses_model=False` y `forecast` usa el baseline**: honestidad y fallback real.
  - `forecast` = `group_id -> matrícula esperada entera`, acotada a `[min_enrollment, capacity]`.
- `run_pipeline(seed: int = 42, time_limit: float = 25.0) -> PipelineResult`
  - `PipelineResult(instance, demand: DemandResult, optimization: OptimizationResult,
    baseline_report: ValidationReport, best_report: ValidationReport,
    summary: dict)`; `summary.to_dict` vía `to_dict()` o método `to_dict()` en PipelineResult.
  - `export_results(result: PipelineResult, path: str | Path) -> None` escribe
    `data/resultados.json` con:Metadatos, resumen de datos, ML, métricas, frente
    (vectores + scores), línea base vs mejor solución (validación + objetivos),
    tabla de reglas `HARD_RULES`, mapa de técnicas, y **las reuniones de la mejor
    solución** (para que el sitio estático dibuje el horario sin recalcular).
- `main()` ejecuta pipeline y exporta `data/resultados.json`.

### E · `app.py` / `site/`
- Streamlit `horarios_pareto/app.py`: 5 pestañas (Resumen, Horario semanal, Frente de Pareto,
  Reglas y auditoría, Método y datos). Usa `pipeline.run_pipeline` cacheado, permite
  elegir solución del frente, ajustar pesos y reoptimizar, filtrar por turno/docente/aula,
  ver tabla de violaciones de la línea base vs 0 de la solución, descargar CSV/JSON,
  y explicar cuándo usar ML / optimización / DL / LLM (leyenda "el código calcula, el LLM solo narra").
- `site/index.html` + `site/styles.css` + `site/data.js`: página estática autocontenida
  lista para GitHub Pages (sin servidor ni librerías externas obligatorias) que lee
  `window.HORARIOS_DATA` desde `site/data.js`, generado por
  `horarios_pareto/build_site.py` a partir de `data/resultados.json`.
  Debe mostrar: pitch, KPIs antes/después, rejilla semanal de la mejor solución,
  frente de Pareto en SVG, tabla de reglas duras y mapa de técnicas. visible y atractiva.

### F · Docs y tests
- `docs/FORMULACION.md`: definición formal (conjuntos, parámetros, variables de decisión),
  ≥ 25 restricciones duras con notación matemática, 6 objetivos con ecuaciones,
  matriz de conflictos, mapa de decisión de técnicas (CP-SAT / LNS / MOEA / ML tabular / DL / RL / LLM)
  y criterios explícitos de cuándo NO usar cada una.
- `README.md`: problema real, datos, formulación resumida, propuesta híbrida,
  resultados reproducibles (`python -m horarios_pareto.pipeline`), cómo ver la demo
  Streamlit y la página de portafolio, limitaciones honestas (datos sintéticos).
- `requirements.txt`: dependencias reales usadas.
- `tests/`: pytest para generador (determinismo, integridad), cada familia de reglas
  duras, objetivos, CP-SAT factibilidad, frente no dominado, fallback de ML y pipeline extremo a extremo.

## Notas para todos
- `Schedule.instance_id` = `instance.id`.
- `Meeting.session_id` coincide con `SessionSpec.id`; `Meeting.group_id` con `Group.id`;
  `Meeting.professor_id` con `Group.professor_id`; `Meeting.room_id` con `Room.id`.
- `Meeting.duration` coincide con `SessionSpec.duration`; `Meeting.block` es el bloque de inicio.
- Bloques de `Meeting.blocks` deben estar dentro de `TURNS[group.turno]` (0..3 o 5..8);
  el bloque 4 nunca lleva clase.
- Evitar `plt`/matplotlib en el núcleo; usar Plotly o SVG/HTML en presentación.
