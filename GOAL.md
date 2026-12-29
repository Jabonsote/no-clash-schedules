# Goal

## Objetivo
Llevar `Horarios-Pareto` a nivel de repositorio de portafolio publicable y robusto: ejecución reproducible, ingesta de datos reales públicos, calidad de código verificada, documentación coherente con resultados medidos y demo visual impecable.

## Criterios de éxito
- [x] `python3 -m pytest -q` en verde: **150 passed × 3 corridas seguidas** (189.36 s / 185.95 s / 183.81 s), incluidas 30/30 reglas duras con test de mutación.
- [x] `ruff check .` → **All checks passed** (0 errores en todo el repo).
- [x] Causa raíz de infactibilidad corregida: `ml_demanda._capacity_bound` acota el forecast por la mayor sala realmente compatible (turno, equipo, lab, accesibilidad). Semilla 2026 pasó de `RuntimeError` a `valid=True`, 0 violaciones. `hv_2d` usa par fijo `('eficiencia_salas', 'fragilidad')` en `metrics["hv_objectives"]`. `np.random.seed` global eliminado; dominios vacíos y errores del validador ya no se enmascaran.
- [x] Ingesta real verificada: `horarios_pareto/ingesta_real.py`, `data/real/unam_fi_2027_1.csv`/`.json` (57 filas reales de UNAM FI, 2027-1, docentes anonimizados, procedencia en `data/real/README.md`), 22 tests.
- [x] Benchmark multi-semilla regenerado: `data/benchmark_semillas.json`, `docs/VALIDACION.md` reescrita con cifras reales. **10/10 semillas válidas con 0 violaciones** (incluida 2026); ML adoptado en 10/10, DL descartado en 10/10; HV 0.522256–0.546025 sobre par fijo.
- [x] Repo publicable: `.github/workflows/ci.yml`, `LICENSE`, `pyproject.toml` (0.2.0), `.gitignore`, `MANIFEST.in`, `requirements.txt`; sin `git init`/commit/push.
- [x] Auditorías A1–A3 y correcciones F1/F2/F4/F3(parcial): honestidad de UI/docs (DL medido y descartado, contingencia simulada, datos de optimización sintéticos), CSV injection escapada, `valida_grounding` condicionado, README con cifras deterministas + punteros a JSON, GitHub Pages sirviendo la raíz, `explicador.py` con grounding sobre párrafos y trade_offs, `contingencia.py` con manejo de JSON corrupto.
- [x] Artefactos regenerados: `resultados.json` (485→0, frente 42, ML 0.8043 vs 1.0), `explicacion_demo.json` (grounding True, 6 trade-offs), `contingencia_demo.json` (1 movimiento, 27 alumnos, válida), `benchmark_semillas.json`, `site/data.js`; AppTest 8 pestañas sin excepciones; `site/index.html` sin fetch/innerHTML/eval/URLs externas.

## Plan / Progreso
- 2026-12-28 · Niveles 1–3 completos + checkpoint en `../Horarios-Pareto_CHECKPOINT_2026-12-28/`.
- 2026-12-28 · Auditorías A1–A3 y correcciones F1/F2/F4/F3(parcial) aplicadas.
- 2026-12-28 · Reanudación: regenerados todos los artefactos, benchmark 5/5 válido, `docs/VALIDACION.md`, `docs/DECISIONES.md`, `docs/DEFINICION-DEL-PROBLEMA.md` y `README.md` sincronizados; artefacto estático republicado.
- 2026-12-28 · Cierre Nivel 3: F3b se detuvo sin escribir; se completaron directamente los 15 tests de mutación (`tests/test_reglas_duras_restantes.py`, 16 tests → 30/30 H cubiertas), 3 arreglos de ruff y endurecimiento de tests flaky: 150 passed ×3, ruff 0, AppTest 7 pestañas.
- 2026-12-28 · **Nivel 4 (continuación autónoma):** `CONTRATO-NIVEL4.md`, `auditoria_real.py` + `data/real/auditoria_unam_fi.json` (57 filas públicas reales UNAM FI auditadas: 0 traslapes de sala/docente/grupo, 6 campos verificados, 5 no disponibles en la fuente, sin PII), 9 tests; pestaña **Datos reales (UNAM FI)** (8 en total) y sección estática con procedencia/cobertura/avisos de honestidad; README actualizado. Verificado: **159 passed**, `ruff check .` 0, AppTest 8 pestañas, sitio seguro, artefacto v3 publicado y checkpoint actualizado.
- 2026-12-29 · **Nivel 5 (cierre total):** benchmark ampliado a **10 semillas** `(1,2,3,4,5,6,7,42,99,2026)` → **10/10 válidas con 0 violaciones**, ML adoptado 10/10, DL descartado 10/10; 4 MOEAs de pymoo comparados a presupuesto igual (`data/benchmark_moea.json`, `docs/MOEAS.md`); modo determinista 3/3 bit a bit vs reloj 1/3 (`data/benchmark_determinismo.json`, `docs/DETERMINISMO.md`); búsqueda de datos reales mexicanos (`data/real/fuentes_capacidad.md`, 60 filas UNAM FM con `cupo=40`).
- 2026-12-29 · **Nivel 6 + Pitch (producto para vender, storytelling, replicable):** kit genérico `horarios_pareto/kit/` con esquema + adaptador + CLI + 2 plantillas verificadas (guardias hospitalarias 46 frentes / exámenes 43 frentes, 0 violaciones); `puente_mexico.py` (11 fuentes, 117 filas, 10 brechas declaradas); `docs/REFERENCIAS-Y-ADAPTACION.md` (14 proyectos, 8 artículos, comparativa honesta y 3 adaptaciones P0); `docs/COMO-SE-HACEN-HORARIOS-MEXICO.md` (35 fuentes, 3 actos universidad/prepa/secundaria); `docs/PITCH.md` (guion de venta honesto); demo curada en 8 pestañas. **Mejora raíz:** `_solve_model` usa `max_deterministic_time` para `time_limit >= 5.0` → semilla CP-SAT inmune a carga del CPU (2–6 s); **199 passed ×3 corridas seguidas**, `ruff check .` 0, 0 enlaces rotos, AppTest 8 pestañas sin excepciones, artefacto v5 publicado.

## Estado final
Todos los criterios cumplidos. Queda fuera de alcance por guardrail explícito: `git init`, commits y push a GitHub (sin orden del dueño).

## Bloqueos / Decisiones
- **No ejecutar `git init`, commit ni push**: guardrail del portafolio del dueño.
- PyTorch local con CUDA roto: DL en NumPy reproducible; GNN en PyTorch queda como hipótesis futura documentada.
- En documentación no se congelan métricas dependientes del reloj (frente, HV, tiempos, MAE de DL): se leen de `data/resultados.json` / `data/benchmark_semillas.json`.
