# Decisiones de arquitectura (ADR)

Registro de decisiones técnicas con **contexto → decisión → consecuencias →
cuándo revertir**. Todas las cifras provienen de `data/results.json` (corrida
base, semilla 42), de los benchmarks de Nivel 5
(`data/seed_benchmark.json`, `data/benchmark_moea.json`,
`data/determinism_benchmark.json`) o del código existente; no hay estimaciones
ni números inventados. Para el detalle formal de cada técnica, ver
[`docs/formulation.md`](formulation.md) §4; para la visión de capas,
[`docs/architecture.md`](architecture.md); para los experimentos completos de
MOEAs y determinismo, [`docs/moeas.md`](moeas.md) y
[`docs/determinism.md`](determinism.md).

---

## ADR-1 · Semilla CP-SAT antes que MOEA

**Contexto.** El espacio de búsqueda asigna 61 sesiones a días, bloques y 11
aulas bajo 30 reglas duras no negociables (H01–H30). Un algoritmo evolutivo que
arranca de individuos aleatorios genera horarios que rompen traslapes, aforo,
laboratorios o accesibilidad; sus operadores de cruce y mutación no respetan el
dominio factible. Además, la línea base artesanal (greedy first-fit sin validar)
acumula **485 violaciones** en 15 reglas distintas (la más frecuente, H14 con
310, seguida de H03 y H04 con 42 cada una).

**Decisión.** Construir primero una semilla factible con CP-SAT
(`build_cpsat_feasible`, variables $x_{s,d,b,r}$), mejorar con LNS sobre
vecindarios factibles y solo después explorar el frente con NSGA-III/SMS-EMOA (`pymoo`)
sobre individuos ya válidos, revalidando cada solución con `validate()`.

**Consecuencias (mediciones reales).**

- `cpsat_status = "FEASIBLE"`; `violations_best = 0` sobre `hard_rules_checked =
  30` → **485 → 0 violaciones (100 %)** en la mejor solución.
- Frente de soluciones no dominadas, evaluaciones, tasa de factibilidad,
  mejorías LNS/NSGA-III/SMS-EMOA, hipervolumen 2D sobre el par fijo `eficiencia_salas` y
  `fragilidad`, espaciamiento y tiempo: **léanse en `data/results.json`**
  (`metrics.*`, `comparison.optimization_runtime_s`), pues dependen del
  presupuesto de reloj de pared. CPU, sin GPU.
- LNS aporta casi toda la mejora de calidad en esta instancia; NSGA-III/SMS-EMOA aporta
  diversidad de frente, no la factibilidad. Eso es esperable y se reporta sin
  exagerar el papel del MOEA.

**Cuándo revertiría.** Si las reglas duras se volvieran dinámicas y no
linealizables en tiempo real, o si la instancia creciera hasta que CP-SAT no
encuentre semilla en el presupuesto; entonces habría que descomponer el modelo
(por turno, edificio o plantel) o usar un enfoque de reparación con garantía de
validación, **sin dejar de exigir `validate().valid == True`**.

---

## ADR-2 · ML tabular con fallback para la demanda

**Contexto.** El aforo (H05) depende de la matrícula esperada $\hat n_g$ por
grupo, en particular de optativas con señal de demanda en el historial de 140
`HistoricalRecord` (4 periodos). Cualquier modelo que empeore la referencia
simple degradaría la calidad del horario y daría una falsa sensación de precisión.

**Decisión.** Entrenar LightGBM (con fallback a `HistGradientBoostingRegressor`)
con corte temporal: entrenar con los 3 periodos anteriores y evaluar en el último.
Comparar su MAE contra la línea base «último valor conocido» y **activar el modelo
solo si baja el MAE al menos 2 %** (`MIN_RELATIVE_GAIN = 0.02` en
`demand_ml.py`). Si no, `uses_model = False` y el forecast usa el baseline. El
pronóstico siempre se acota a `[min_enrollment, techo]` y se redondea a entero,
donde `techo` es la mayor capacidad de una sala **realmente compatible** con el
grupo (turno H23, equipo H06, laboratorio H07 y accesibilidad H16), no el aforo
máximo global del plantel. El recorte se documenta en `DemandResult.note`.

**Consecuencias (mediciones reales).**

- **MAE modelo 0.8043 vs MAE baseline 1.0000** → `uses_model = True` (mejora
  relativa de ≈19.6 %).
- Corte: entrena con `2025-1, 2025-2, 2026-1` (**105 filas**) y evalúa en
  `2026-2` (**35 filas**), **16 features**; variable más influyente
  `prior_enrolled` (0.439189), seguida de `enrolled_lag` (0.152027) y
  `period_index` (0.148649).
- El modelo solo entrega $\hat n_g$: no toca $(d,b,r)$, no modifica aulas,
  disponibilidades ni reglas. El validador audita H05 y H21 con el mismo
  `forecast`.
- **Corrección de causa raíz (validación multi-semilla):** acotar contra el aforo
  global (45) permitía pronósticos de 25 alumnos en grupos de laboratorio con
  alumnos `needs_accessible` (techo real 24), lo que inducía dominios vacíos en
  CP-SAT y fallo en la semilla 2026. Con el techo por sala compatible, la semilla
  2026 resuelve con 0 violaciones (recorte documentado `G02 25→24`, `G24 25→24`).

**Cuándo revertiría.** Si al cargar datos reales el historial tiene menos de 2
periodos o menos de 8 registros (el propio código ya desactiva el modelo), si la
señal de demanda cambia de régimen, o si en el corte temporal más reciente el MAE
no supera al baseline por el margen exigido: en ese caso `uses_model=False` deja
de ser una hipótesis y pasa a ser la decisión activa.

---

## ADR-3 · DL medido y descartado con cifras reales

**Contexto.** Existe la tentación de «usar deep learning» para estimar los 6
objetivos normalizados de un horario candidato y acelerar el filtrado del MOEA.
Para no decidir por moda, `dl_surrogate.py` entrena un MLP de 2 capas en NumPy
(retropropagación + Adam) sobre **horarios candidatos reales** del optimizador y
lo compite, en el mismo corte de validación, contra la media y contra LightGBM.
Regla de adopción: solo se usa si supera a LightGBM en al menos 2 % y a la media.

**Decisión.** **Descartar el MLP** para la corrida base y documentar el resultado
negativo (`uses_dl = False`); conservar el experimento reproducible y el cómputo
exacto de `objectives.evaluate()` como fuente de verdad.

**Consecuencias (mediciones reales del último run).**

| Modelo | MAE en validación |
|---|---:|
| Media (baseline) | ver `dl.mae_baseline` |
| **LightGBM** | ver `dl.mae_lgbm` |
| **MLP NumPy (DL)** | ver `dl.mae_dl` |

- **El MLP no supera a LightGBM → descartado** (`uses_dl = False` en las 10
  semillas de `data/seed_benchmark.json`): no baja el error y queda lejos
  del margen exigido del 2 %. MAE y `r2_dl` exactos en `data/results.json`.
- Configuración real: **320 muestras**, **62 features**, **256 entrenamiento /
  64 validación** (semilla 42), **130 epochs**, `valid_rate = 0.0375`.
- La curva de pérdida de validación **empeora al final** (de `8.5e-05` a
  `0.000115`) mientras la de entrenamiento baja (de `2.048784` a `0.228613`):
  señal clara de sobreajuste con muy pocos examples.
- Efecto positivo: el pipeline no depende de CUDA/PyTorch y reporta con
  clarity un experimento que **no** funcionó, en lugar de ocultarlo.

**Cuándo revertiría.** Cuando existan muchas instancias etiquetadas (varias
escuelas y periodos), features estructurados de grafo que justifiquen una GNN, y
una medición en corte de validación donde el modelo neuronal supere a LightGBM
por ≥ 2 % de forma estable; aun así, **nunca** para predecir reglas duras ni
decidir asignaciones: `validate()` sigue siendo la única autoridad.

---

## ADR-4 · No usar RL para decidir horarios

**Contexto.** El aprendizaje por refuerzo (RL) se propone a menudo para problemas
secuenciales de asignación: decidir clase tras clase con retroalimentación de
restricciones y objetivos.

**Decisión.** **No usar RL** en el núcleo de decisión. Las reglas H01–H30 son
conocidas, estáticas y discretas; CP-SAT ofrece factibilidad verificable y
`validate()` ofrece auditoría determinism, mientras que RL requeriría miles de
episodios, un simulador fiel del plantel y no garantiza 0 violaciones.

**Consecuencias.** Menor costo de entrenamiento, sin simulador calibrado que
mantener, y una garantía de factibilidad comprobable en cada corrida. El mapa de
técnicas (`technique_map` en `results.json`) registra explícitamente cuándo NO
usar RL.

**Cuándo revertiría.** Si el problema se vuelve verdaderamente en línea y
dinámico (cambios frecuentes durante el ciclo), con un simulador calibrado con
datos reales, recompensas verificadas y una **capa de protección de restricciones**
que impida publicar cualquier solución con violaciones; aun así, RL sería una
política de reparación, no un sustituto de CP-SAT ni del validador.

---

## ADR-5 · LLM solo narra, nunca decide

**Contexto.** Un modelo de lenguaje puede redactar explicaciones en español
llano, pero también puede inventar reglas, cifras o justificaciones que no
aparecen en los datos. En un horario, una cifra falsa o una violación inventada destruye la
auditoría.

**Decisión.** El LLM (si se integra) **solo narra hechos ya validados** por
`validator.py` y presentes en `data/results.json`. Sin API keys ni red por
defecto; el proveedor por defecto es determinism (`TemplateProvider`), y
`explainer.valida_grounding()` exige que todo número del texto aparezca en
`facts_used` y derive del JSON validado, con caída al template si falla.
Regla visible en la interfaz: *«el código calcula, el LLM solo narra»*.

**Consecuencias.** Las explicaciones son rastreables a `counts`, `violations`,
`objective_vector` y a las decisiones `uses_model` / `uses_dl`; ningún texto
puede certificar factibilidad ni asignar clases.

**Cuándo revertiría.** Solo ampliar el rol del LLM (por ejemplo, a borradores de
política o resúmenes para clustering de preferencias) si existe una capa formal
de verificación de grounding, sin acceso a red por defecto y con revisión humana
obligatoria. **Nunca** para calcular $(d,b,r)$ ni para reemplazar `validate()`.

---

## ADR-6 · Datos 100 % sintéticos y reproducibles

**Contexto.** El repositorio no tiene convenio con ninguna institución y no debe
contener datos personales de estudiantes ni horarios institucionales reales. Sin
embargo, se necesita una instancia concreta para probar las 30 reglas, el
pronóstico y el frente de Pareto de punta a punta.

**Decisión.** Generar la instancia con `generate_instance(seed=42)`: nombres,
grupos, matrículas, disponibilidades, eventos e historial son ficticios y
determinisms. La «línea base» es un horario artesanal simulado con greedy
first-fit **sin validar**, etiquetado como tal; sus **485 violaciones** son
reales respecto a H01–H30 y sirven para demostrar la auditoría, no para medir
éxito sobre una escuela real. Inspiración documentada en fuentes mexicanas
públicas, sin copiar datos: ver [`docs/real-cases.md`](real-cases.md).

**Consecuencias.** Todo es reproducible con la misma semilla y no hay riesgo de
privacidad; a la vez, **no se puede afirmar generalize** a un plantel real sin
repetir la medición con datos anonimizados (puntos de extensión en
`docs/architecture.md`, §6).

**Cuándo revertiría.** Cuando se cuente con catálogos reales anonimizados,
autorización institucional y corte temporal válido: se cargan con
`io.load_instance()`, se comparan los resultados contra el horario vigente y se
publican con la instancia y la semilla exactas, sin mezclar datos personales en
el repositorio.

---

## ADR-7 · Evidencia verificable (estilo Cochrane) y límites de scale_benchmark

**Contexto.** En optimización y ML es fácil presentar una sola corrida favorable
como «la solución» o extrapolar de una instancia pequeña a un plantel gigante.
Aquí interpretamos «Cochrane» como **disciplina de evidencia**: comparar cada
intervención contra una baseline, declarar el alcance de la medición
(una sola instancia sintética) y publicar también los resultados negativos.

**Decisión.**

1. Toda técnica se evalúa contra un comparador explícito y reproducible:
   - optimización → línea base artesanal de **485 → 0 violaciones**; frente,
     evaluaciones e hipervolumen 2D en `data/results.json`;
   - ML de demanda → **0.8043 vs 1.0000** MAE con corte temporal (determinism);
   - DL surrogate → MAE en `data/results.json`, **descartado** y reportado;
   - RL y LLM → documentados como **no aplicables / solo narración**.
2. Los límites de scale_benchmark se declaran antes de hacer afirmaciones: `scale_benchmark.py`
   replica planteles **disjuntos** con prefijos `P1-`, `P2-`, … Mide el
   crecimiento del modelo CP-SAT y del híbrido, **no** un solo plantel gigante
   ni interacción entre sedes (ver [`docs/scalability.md`](scalability.md)).
3. El presupuesto es CPU local con `time_limit = 25.0 s` y `seed = 42`; no se
   invoca GPU ni se promete tiempo constante fuera de ese entorno.

**Consecuencias.** El portafolio muestra tanto lo que funciona (CP-SAT + LNS +
NSGA-III/SMS-EMOA, ML tabular) como lo que se descartó con datos (DL, RL, LLM decisor), y
evita generalizaciones no medidas.

**Cuándo revertiría.** Cuando exista un conjunto de instancias reales
anonimizadas de varios planteles, con recursos acoplados entre sedes y
benchmarks por instancia (media, dispersión y peor caso), además de un análisis
de sensibilidad a semilla y `time_limit`. Solo entonces podrían hacerse
afirmaciones de scale_benchmark o generalización más allá de la instancia base.

---

## ADR-8 · Cuatro MOEAs en `pymoo` con el mismo presupuesto de 120 evaluaciones

**Contexto.** El ADR-1 eligió NSGA-III/SMS-EMOA para el pipeline, pero elegir un
metaheurístico por costumbre en **6 objetivos discretos** es una apuesta ciega:
en `pymoo` 0.6.1 los operadores por defecto asumen variables continuas,
NSGA-III/SMS-EMOAI y RVEA necesitan direcciones de referencia, y MOEA/D ni siquiera ofrece
`default_ref_dirs` por encima de 3 objetivos ni admite restricciones nativas.
Antes de afirmar que un algoritmo es «mejor», había que poner a los cuatro a
correr **exactamente el mismo problema, la misma semilla y el mismo presupuesto**
y publicar también el empate si aparecía.

**Decisión.** Comparar **NSGA-III/SMS-EMOA, NSGA-III/SMS-EMOAI, RVEA y MOEA/D** con
`noclash/moea_benchmark.py` sobre `generate_instance(seed=42)`: los
cuatro reciben los **mismos 9 individuos ya factibles** (semilla CP-SAT + LNS
breve, 10 mejoras LNS, cacheada para `seed=42` y revalidada con `validate()` en
cada corrida), representación entera por sesión, `pop_size=21`, las mismas
21 direcciones Das-Dennis 6D para los tres que las usan, operadores comunes y
**120 evaluaciones por algoritmo** (9 de semilla + 111 del MOEA). Toda solución
del frente pasa `validate()` con 0 violaciones; las penalizaciones de individuos
inválidos solo guían la búsqueda y nunca se reportan. Hipervolumen 2D sobre el
par fijo `('eficiencia_salas', 'fragilidad')` con `ref=(1.1, 1.1)`; `hv_6d=None`
porque no hay punto de referencia 6D acordado y el cálculo exacto es costoso.
**El pipeline principal conserva NSGA-III/SMS-EMOA** (ADR-1): este benchmark es evidencia
comparativa, no un cambio de `optimizer.py`.

**Consecuencias (cifras reales de `data/benchmark_moea.json`, `seed=42`,
`budget=120`, `time_limit_s=30.0`, pymoo `0.6.1.6`, tiempo total `11.580 s`).**

| Algoritmo | Evaluaciones | `front_size` | `hv_2d` | `spacing` | `violaciones_max` | `runtime_s` |
|---|---:|---:|---:|---:|---:|---:|
| NSGA-III/SMS-EMOA | 120 | 8 | **0.530573** | 0.004168 | 0 | 2.925 |
| NSGA-III/SMS-EMOAI | 120 | 6 | 0.530573 | 0.003352 | 0 | 2.912 |
| RVEA | 120 | 8 | 0.530572 | **0.001031** | 0 | 2.854 |
| MOEA/D | 120 | 5 | 0.530573 | 0.003582 | 0 | 2.674 |

La historia que cuentan estas cifras es un **tie**, no un podio: los
cuatro agotaron las 120 evaluaciones, los cuatro devolvieron frentes válidos con
0 violaciones y empatan en `hv_2d` hasta la sexta cifra decimal (el `resumen`
marca NSGA-III/SMS-EMOA como «mejor» solo por desempate de `max`, no por ventaja real).
Con 111 evaluaciones del MOEA (~5 generaciones de `pop_size=21`) y reparación por
reversión a la semilla, los cuatro exploran la misma vecindad: **la calidad
depende más de la semilla CP-SAT/LNS inicial que del MOEA elegido**. Aun así, los
matizes son medibles y sirven para decidir: NSGA-III/SMS-EMOA y RVEA lograron el frente
más amplio (8), **RVEA** la distribución más uniforme (`spacing=0.001031`,
gracias a su preservación angular adaptada), NSGA-III/SMS-EMOAI 6 puntos intermedia, y
**MOEA/D** el frente más pequeño (5) pero el más rápido (2.674 s).

**Cuándo elegir cada uno.** NSGA-III/SMS-EMOA como baseline sin hipótesis sobre el frente y
cuando no quieres elegir `ref_dirs`; NSGA-III/SMS-EMOAI cuando hay 4–10 objetivos, un
presupuesto moderado y buscas cobertura dirigida por direcciones (`n_partitions`
acorde a `pop_size`); RVEA cuando la geometría angular es desconocida y hay
presupuesto para calibrar `alpha`/`adapt_freq`; MOEA/D cuando la coordinación ya
tiene preferencias ponderadas y las evaluaciones son caras (siempre con
`ref_dirs` explícitas en pymoo >3 objetivos). En los cuatro casos, **CP-SAT +
LNS primero y `validate()` después**: ningún MOEA sustituye a las restricciones
duras. Detalle y límites en [`docs/moeas.md`](moeas.md).

**Cuándo revertiría.** Si el presupuesto sube de cientos a miles de evaluaciones
y aparece una separación estable en `hv_2d`/`spacing`; si se acuerda un punto de
referencia 6D y se mide `hv_6d` (hoy `None`); si la coordinación define pesos
explícitos que justifiquen la descomposición de MOEA/D; o si se repite el
benchmark sobre varias instancias anonimizadas de planteles distintos y un
algoritmo gana de forma consistente. También revisar la parametrización si
`pymoo` cambia su API de `ref_dirs` o de restricciones. Hoy **no** hay base para
declarar un ganador ni para reemplazar NSGA-III/SMS-EMOA en el pipeline.

---

## ADR-9 · Presupuesto determinism por evaluaciones, no por reloj

**Contexto.** `optimizer.optimize()` corta por `time.monotonic()` en CP-SAT,
reparación, LNS, NSGA-III/SMS-EMOA y baselines, y además `_Context` itera conjuntos de
`str` cuyo orden depende de `PYTHONHASHSEED`. La consecuencia se midió en
`data/determinism_benchmark.json`: tres repeticiones con la misma semilla 42 y
el mismo `time_limit=25.0 s` produjeron **13, 72 y 48 evaluaciones**, frentes de
**3, 14 y 7 soluciones** y `hv_2d` de **0.5133802278121329,
0.5248781111735071 y 0.5305841792454344** → **1/3 idénticos** (solo la primera,
por definición). Peor aún: el frente de 3 soluciones incumple la expectativa
`front >= 4` del contrato de `optimize`. En un portafolio que se precie de
auditable, «misma semilla, resultado distinto» es un defecto, no una anécdota.

**Decisión.** Crear `noclash/determinism.py` como **módulo paralelo de
evidencia** (sin tocar `optimizer.py`, `pipeline.py`, `domain.py`,
`validator.py` ni `objectives.py`) que demuestra una alternativa reproducible:
semilla CP-SAT **canónica** con iteraciones ordenadas (`sorted`), `num_workers=1`,
`random_seed=seed` y **`max_deterministic_time=1.0`** (unidad determinism de
OR-Tools, *no* segundos de reloj), hasta **12 rondas** de cortes derivados de
`validate()`, cacheada y reutilizada; a partir de ahí, LNS con
`random.Random(seed)` y un **presupuesto exacto de 160 evaluaciones** (cada
evaluación = una llamada nueva a `validate()` sobre H01–H30), sin
`time.monotonic()` en el bucle. `identical_to_first` compara bit a bit
`(evaluaciones, front_size, hv_2d, vectores del frente)`; los vectores quedan en
`frentes_auditoria` del JSON.

**Consecuencias (cifras reales de `data/determinism_benchmark.json`).**

- **Modo `evaluaciones`: 3/3 idénticos bit a bit.** Las tres repeticiones dan
  `evaluaciones=160`, `front_size=18`, `hv_2d=0.5155098321033789` y el mismo
  frente; **0 violaciones** en H01–H30, 52 evaluaciones factibles de 160. Los
  tiempos de pared (`3.274`, `1.226`, `1.232 s`) sí cambian porque la primera
  corrida calcula la semilla cacheada, pero **no afectan al resultado**. La
  firma también se mantuvo estable entre procesos con
  `PYTHONHASHSEED=1`, `42` y `777`.
- **Modo `reloj` (comparador intacto): 1/3 idénticos**, con frentes 3/14/7 y
  `hv_2d` 0.513380…/0.524878…/0.530584… en ~24.6–24.7 s cada uno. En ambos
  modos todas las soluciones devueltas tienen 0 violaciones: el problema no es
  la validez, sino la **repetibilidad del frente**.
- **Plan de migración en 3 fases** (detallado en
  [`docs/determinism.md`](determinism.md) §4, aditivo y sin romper los 159
  tests): (1) ordenar los sets de `_Context`/`_build_model` y añadir
  `deterministic_time` opcional a `_solve_model` y `build_cpsat_feasible`;
  (2) añadir `evaluation_budget` opcional a `optimize()` y sustituir los cortes
  de reloj de LNS/MOEA/baselines por el contador global de evaluaciones;
  (3) test de regresión bit a bit y estabilidad entre `PYTHONHASHSEED`. Mientras
  `evaluation_budget=None`, `pipeline.run_pipeline()`, `app.py` y los tests
  existentes siguen funcionando igual.
- **Trade-off:** `max_deterministic_time` es reproducible para la
  **misma versión de OR-Tools**, no entre versiones del solver; un presupuesto
  fijo de evaluaciones hace comparables dos corridas, pero **no maximiza** el
  frente por segundo de CPU en máquinas heterogéneas. El resultado cubre una
  sola instancia sintética.

**Cuándo revertiría.** No volvería al reloj como criterio principal, pero sí
recalibraría el presupuesto determinism si (a) al cargar datos reales CP-SAT no
alcanza semilla con `max_deterministic_time=1.0` y 12 rondas (subir esos límites,
no relajar `validate()`), (b) una nueva versión de OR-Tools rompe la identidad
bit a bit (congelar versión en `requirements.txt` y re-verificar), o (c) en un
despliegue con ventanas de tiempo estrictas el presupuesto fijo resulta
inusable; en ese caso el reloj podría conservarse **solo como modo opcional
explícitamente etiquetado como no reproducible**.

---

## ADR-10 · Kit reutilizable: separar la maquinaria del dominio de horarios

**Contexto.** El valor transferible de este proyecto no es la lista de 30 reglas
de una prepa sintética, sino el patrón: restricciones duras verificables, semilla
factible con solver, búsqueda multiobjetivo sobre individuos ya válidos,
auditoría independiente y evidencia contra una línea base. Ese patrón también
aparece en programación de turnos hospitalarios, asignación de quirófanos o
rutas con ventanas de tiempo; copiar y pegar `optimizer.py` para cada dominio
mezclaría reglas locales con maquinaria y terminaría rompiendo la auditoría.

**Decisión.** Extraer la maquinaria reutilizable a `noclash/kit/` y
documentar su contrato en [`docs/kit.md`](kit.md)
(Nivel 6, en preparación por K1), de modo que cada dominio nuevo aporte sus
propias entidades, reglas duras, objetivos y datos anonimizados, mientras el kit
aporta la estructura de corrida, validación obligatoria y generación de
evidencia. Las comparisons de otros proyectos y qué adaptar de cada
uno viven en [`docs/references.md`](references.md)
y el contexto de procesos mexicanos en
[`docs/scheduling-mexico.md`](scheduling-mexico.md)
(Nivel 6, en preparación por K2 y K3).

**Consecuencias.** El enfoque deja de depender de los nombres `H01`–`H30` y
puede reutilizarse sin heredar cifras de esta instancia; a la vez, **ninguna
cifra de este repositorio se transfiere automáticamente a otro dominio**: cada
dominio debe definir su validador, medir contra su propia línea base y volver a
verificar 0 violaciones. Este ADR registra una decisión de arquitectura y un
alcance previsto; **no** añade un benchmark nuevo ni afirma rendimiento del kit
en hospitales hasta que exista una instancia anonimizada evaluada.

**Cuándo revertiría.** Si el dominio objetivo tiene restricciones dinámicas en
tiempo real, recursos continuos u objetivos que no admiten la normalización y
el frente de Pareto del kit, o si la capa de abstracción añadida oscurece la
trazabilidad de `validate()` y hace más difícil auditar una violación: en ese
caso conviene una implementación específica del dominio antes que forzarlo al
kit genérico.

---

## Resumen de evidencia

| Decisión | Evidencia | Resultado |
|---|---|---|
| ADR-1 CP-SAT → LNS → NSGA-III/SMS-EMOA | 485 → 0 violaciones; `cpsat_status=FEASIBLE`; frente/tiempo en `data/results.json` | Adoptada |
| ADR-2 ML tabular + fallback | MAE 0.8043 vs 1.0000; 105/35 filas; `uses_model=True` | Adoptada |
| ADR-3 DL medido | MAE en `data/results.json`; `uses_dl=False` en 10/10 semillas | **Descartada** |
| ADR-4 RL | Sin simulador calibrado; reglas estáticas | No usada |
| ADR-5 LLM solo narra | Contrato de grounding sobre resultados validados | Narración únicamente |
| ADR-6 Datos sintéticos | `seed=42`, 26 grupos, 61 sesiones, 220 alumnos, 140 históricos | Adoptada |
| ADR-7 Evidencia y scale_benchmark | Comparadores explícitos; scale_benchmark por planteles disjuntos | Límite declarado |
| ADR-8 · 4 MOEAs, presupuesto igual | `data/benchmark_moea.json`: 120 evaluaciones cada uno, `hv_2d` 0.530572–0.530573, frentes 5–8, 0 violaciones | Tie; NSGA-III/SMS-EMOA sigue en el pipeline |
| ADR-9 · Presupuesto determinism | `data/determinism_benchmark.json`: evaluaciones 3/3 idéntico (`front=18`, `hv_2d=0.5155098321033789`) vs reloj 1/3 (frentes 3/14/7) | Adoptada en módulo paralelo; migración aditiva planeada |
| ADR-10 · Kit reutilizable | Separación dominio/maquinaria en `noclash/kit/` (Nivel 6, en preparación) | Arquitectura prevista, sin cifras transferidas |
