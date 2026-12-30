# No-Clash Schedules: hard-constraint timetabling with Pareto trade-offs

**No-Clash Schedules** (*Horarios-Pareto*) is a technical portfolio prototype (demo, not a production school system).

## What it is
A scheduling engine that builds timetables for a real-world-style case (Mexican high school, 2 shifts) and can be reused for other domains (hospital shifts, exams) through a JSON kit.

## What it does
- **Generates a valid schedule**: assigns day/block/room to every session while enforcing **30 hard rules** (no room/teacher/group clashes, capacity, availability, accessibility, lab/equipment, shift rules, etc.). A solution is only accepted if the validator reports **0 violations**.
- **Optimizes 6 conflicting objectives** (student gaps, teacher preferences, room changes, workload balance, room efficiency, fragility/backup). Instead of one “perfect” schedule, it returns a **Pareto front** of valid trade-off options.
- **Supports a human decision maker (DM)**: the Streamlit demo lets you set priorities (students/teachers/operations/custom) or pick a *knee point* and recommends a schedule, with an animated comparison.
- **Shows evidence**: baseline (485 violations) → valid solution (0), 10-seed robustness, 4 MOEAs compared, and a **31-run-per-algorithm statistical study** with a consolidated non-dominated front.

## Why it’s useful
It helps a school/clinic/exam coordinator compare feasible schedules with evidence and test changes in **shadow mode** (no changes to the official schedule) before deciding.

## Quick start
```bash
pip install -r requirements.txt
python3 -m horarios_pareto.pipeline          # generates data/resultados.json
streamlit run horarios_pareto/app.py         # interactive demo (includes Decision Maker)
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out /tmp/result.json
```

## Visual result (31 runs per MOEA + consolidated front)

![MOEA comparison: 31 runs per algorithm](docs/moea_31_resultados.svg)

- **Static demo (GitHub Pages):** `site/index.html` (interactive schedule, Pareto front, rules, Mexico data). Once Pages is enabled, it will be served from the repo.
- **Local demo:** `streamlit run horarios_pareto/app.py` (includes Decision Maker tab).

## Real-world context (Mexico)

**1 de julio**, la [Facultad de Ingeniería de la UNAM](https://www.ssa.ingenieria.unam.mx/horarios.html)
publica grupos y horarios programados por división, «pudiendo realizar cambios
en cualquier momento»; los salones definitivos llegan hasta el **15 de agosto**,
ya inscritos los alumnos, y los cambios tardíos **no validan traslapes**. Ese
mismo mes, el [IPN ESIQIE](https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf)
pide llevar **varias propuestas completas de horario** porque la cita de
reinscripción dura **60 minutos**, sin traslape ni sobrecupo. Ya en clases,
CONALEP Coyoacán publica **`VACANTE 17`** frente a una materia del grupo 101:
horas lectivas en el PDF, docente sin asignar. En secundaria, el Acuerdo 98
encarga el horario al **subdirector de cada turno**, con Excel como hoja de
trabajo que describe el propio mercado escolar (no un documento oficial de la
SEP). En [CECyT 7](https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf)
conviven dos turnos compartiendo salones y laboratorios. Todos los dolores, con
URLs y mapeo a `H01`–`H30`, están en [`docs/CASOS-REALES.md`](docs/CASOS-REALES.md).

> **No prometo el horario perfecto; prometo un horario auditable con 0
> violaciones y un menú de compromisos explicables, repetible y portable a otros
> dominios.**

> *El código calcula y audita; el modelo solo pronostica matrículas; el LLM solo narra lo ya validado.*

Porque esto no es «asignar materias»: son **30 reglas innegociables** y **6
objetivos que se pelean**. Abrir una optativa para no dejar a nadie sin oferta
choca con no sobrecargar docentes; llenar aulas choca con dejar un salón de
respaldo para el cambio de último momento. Es como organizar el comedor de 220
personas en dos turnos: mesas y cocineros no se duplican, el grupo de limpieza
entra apenas sale el primero y todavía conviene dejar una mesa libre. El mismo
patrón —recursos compartidos, ventanas cortas, reglas que no se pueden romper—
se repite al programar turnos y quirófanos de un hospital.

Y luego aparece el segundo conflicto, el que más duele cuando uno intenta salir
del papel: **los datos mexicanos existen, pero están fragmentados**. Diez
documentos públicos de UNAM, IPN y SEP abrieron con HTTP 200; se extrajeron
**57 filas reales** de horarios de la UNAM Facultad de Ingeniería y **60 filas
reales** de cupo por grupo de la UNAM Facultad de Medicina. Ningún documento
publica, para **un mismo plantel**, horario por grupo + matrícula real + aforo
por aula de docencia + disponibilidad docente + equipamiento. Esa brecha, con
nombres y apellidos, es parte del portafolio y no un detalle que escondemos.


---

## Qué construí

Un caso de estudio **reproducible y auditable** que demuestra el camino
completo: del dolor documentado al frente de alternativas válidas y a la
ingesta honesta de datos públicos reales.

1. **Una semilla que sí cumple las reglas.** `optimizer.py` resuelve primero con
   **CP-SAT** (`FEASIBLE`) sobre **30 reglas duras** (`H01`–`H30`), mejora con
   **LNS** y solo después explora con **NSGA-II** individuos ya factibles; cada
   solución se revalida con `validate()` (0 violaciones). No se relaja ninguna
   regla en silencio.
2. **Seis objetivos que compiten, no una respuesta impuesta.** Huecos del
   alumno, preferencias docentes, traslados, equidad de carga, eficiencia de
   salas y fragilidad (colchón de respaldo) forman un **frente de Pareto**: la
   coordinación elige el punto según sus prioridades, en lugar de recibir un
   horario autoritario.
3. **Pronóstico con freno.** `ml_demanda.py` entrena LightGBM con corte temporal
   y solo se activa si baja el MAE al menos 2 % frente al «último valor
   conocido»; si no, cae al baseline sin inventar precisión.
4. **Extensiones que responden a la vida real.** `contingencia.py` repara un
   incidente con el mínimo diff de movimientos, `explicador.py` narra solo
   cifras validadas (grounding) y `escala.py` mide el crecimiento del modelo
   sobre planteles disjuntos.
5. **Evidencia que se puede repetir y discutir.** Módulos paralelos comparan
   cuatro MOEAs con presupuesto igual (`moea_benchmark.py`) y miden
   repetibilidad bit a bit por presupuesto de evaluaciones (`determinista.py`).
6. **Un puente real, sin puentes falsos.** `ingesta_real.py`, `auditoria_real.py`
   y `puente_mexico.py` documentan procedencia, cobertura y brecha de fuentes
   mexicanas **por separado**, sin mezclar instituciones ni fabricar una
   `SchoolInstance` con campos inventados.
7. **La maquinaria separada del dominio.** `horarios_pareto/kit/` reúne el
   patrón reutilizable para otros problemas de asignación con restricciones
   duras (Nivel 6, en preparación).

Todo corre en **CPU local**, sin GPU, sin red en las pruebas y sin datos
personales. La instancia de optimización es **100 % sintética** (`seed=42`).

---

## Evidencia real (y sus límites)

Cada cifra viene de un JSON del repositorio; las que dependen del presupuesto de
reloj **se leen del archivo**, nunca se congelan aquí para evitar desincronización.

| Qué se probó | Evidencia verificable | Conclusión honesta |
|---|---|---|
| **Línea base vs solución validada** | **485 → 0 violaciones** en 30 reglas duras (`data/resultados.json`, semilla 42, `cpsat_status=FEASIBLE`). Frente, evaluaciones, HV 2D, espaciamiento y tiempos: **ver JSON**. | La auditoría funciona; el `baseline` es un greedy no validado creado a propósito para exponer 485 fallos, no un horario escolar real. |
| **Robustez multi-semilla** | **10/10 semillas válidas con 0 violaciones** `(1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)`; MAE del ML 0.7583–1.0604 frente a 1.0000–1.3143 del baseline; **DL descartado en 10/10** (`data/benchmark_semillas.json`). | La factibilidad no depende de una semilla afortunada; el MLP **no** superó a LightGBM y se reporta el resultado negativo. |
| **Cuatro MOEAs, presupuesto igual** | NSGA-II, NSGA-III, RVEA y MOEA/D, **120 evaluaciones** cada uno sobre los mismos 9 factibles: `hv_2d` **0.530572–0.530573**, frentes **5–8**, `spacing` **0.001031–0.004168**, **0 violaciones** (`data/benchmark_moea.json`). | **No hay ganador claro** a 120 evaluaciones: la calidad depende más de la semilla CP-SAT/LNS que del MOEA. RVEA dio el frente más parejo. Ver [`docs/MOEAS.md`](docs/MOEAS.md) y ADR-8. |
| **Prueba estadística (31 corridas)** | **31 ejecuciones independientes por algoritmo** (misma instancia, mismo pool factible, presupuesto 120; cambia semilla MOEA). Se reporta mediana/IQR/min/max y un **frente consolidado no dominado** (unión filtrada). | Evita concluir por “una corrida con suerte”. Resultados: `data/benchmark_moea_31.json` y CSVs. Limitación: una sola instancia sintética. |
| **Determinismo** | **`evaluaciones`: 3/3 idénticos bit a bit** (160 evaluaciones, frente 18, `hv_2d=0.5155098321033789`) frente a **`reloj`: 1/3 idénticos** (frentes 3, 14 y 7; `hv_2d` 0.513380…, 0.524878…, 0.530584…), todo con 0 violaciones (`data/benchmark_determinismo.json`). | El culpable de la variabilidad es el corte por `time.monotonic()` en `optimizer.optimize()`, no el validador. Ya existe la migración aditiva en [`docs/DETERMINISMO.md`](docs/DETERMINISMO.md) y ADR-9. |
| **Datos públicos mexicanos** | **10 fuentes verificadas con HTTP 200** y **57 + 60 filas reales** en `data/real/` (`unam_fi_2027_1.csv`, `unam_fm_cupo_grupos_2017.csv`), inventariadas en `data/real/fuentes_capacidad.md`; `data/real/puente_mexico.json` consolida **11 fuentes**, **117 filas tabulares** y **10 ítems de brecha**. | **Los datos existen, pero fragmentados**: cupo ≠ matrícula ≠ aforo de aula; los aforos numéricos publicados son de auditorios, no de las aulas de esos horarios. No hay `SchoolInstance` real: ver [`docs/PUENTE-REAL-MEXICO.md`](docs/PUENTE-REAL-MEXICO.md). |
| **Replicabilidad a otros dominios** | Maquinaria separada en `horarios_pareto/kit/`, con contrato en [`docs/KIT-REUTILIZABLE.md`](docs/KIT-REUTILIZABLE.md) y comparativa honesta en [`docs/REFERENCIAS-Y-ADAPTACION.md`](docs/REFERENCIAS-Y-ADAPTACION.md) (Nivel 6, en preparación). | El **patrón** se puede adaptar a turnos hospitalarios u otras asignaciones; **ninguna cifra** de esta prepa sintética se transfiere sin medir de nuevo. |

---

## Cómo presentar los datos (portafolio)

- **Dolor → conflicto → solución → evidencia → límite** (storytelling): el README y `site/index.html` cuentan el caso México; el detalle técnico está en `docs/`.
- **Visual principal:** 485 violaciones → 0 (barras), rejilla semanal, frente de Pareto (dispersión 2D), tabla de reglas H01–H30 y comparación de 4 MOEAs.
- **Prueba estadística MOEA:** 31 ejecuciones independientes por algoritmo + frente consolidado no dominado (`data/benchmark_moea_31.json`, `data/benchmark_moea_31_corridas.csv`, `data/benchmark_moea_31_frente_consolidado.csv`). Ver [`docs/MOEAS.md`](docs/MOEAS.md).
- **Uso en escuela (tutorial simple):** [`docs/TUTORIAL-USO-ESCUELA.md`](docs/TUTORIAL-USO-ESCUELA.md) (formato de entrada, modo sombra, exportación CSV/ICS/HTML).
- **Fuentes de verdad (no hardcodear):** `data/resultados.json` (corrida base), `data/benchmark_semillas.json` (10 semillas), `data/benchmark_moea.json` (4 MOEAs), `data/benchmark_moea_31.json`/CSVs (31 corridas), `data/real/puente_mexico.json` (datos MX).

## Comandos exactos

```bash
pip install -r requirements.txt

# Instancia sintética y corrida base (regenera data/resultados.json, seed=42)
python3 -m horarios_pareto.io
python3 -m horarios_pareto.pipeline

# Experimento de DL (reporta el resultado negativo frente a LightGBM)
python3 -m horarios_pareto.dl_surrogate

# Extensiones sobre resultados validados
python3 -m horarios_pareto.contingencia
python3 -m horarios_pareto.explicador
python3 -m horarios_pareto.escala

# Ingesta y auditoría informativa de las 57 filas públicas de UNAM FI
python3 -m horarios_pareto.ingesta_real
python3 -m horarios_pareto.auditoria_real

# Nivel 5: evidencia de MOEAs y determinismo
python3 -m horarios_pareto.moea_benchmark
python3 -m horarios_pareto.moea_estadistico   # 31 corridas por algoritmo + frente consolidado (tarda)
python3 -m horarios_pareto.determinista

# Nivel 6: puente de fuentes mexicanas (cobertura y brecha, sin PII)
python3 -m horarios_pareto.puente_mexico

# Nivel 6: kit reutilizable (ejemplo de dominio: guardias hospitalarias)
python3 -m horarios_pareto.kit.cli horarios_pareto/kit/ejemplos/hospital_guardias.json

# Demo y sitio estático
streamlit run horarios_pareto/app.py
python3 -m horarios_pareto.build_site

# Batería determinista sin red
python3 -m pytest tests/ -q
```

`data/real/auditoria_unam_fi.json` y `data/real/puente_mexico.json` son
opcionales: `app.py` y `build_site.py` degradan sin excepción si aún no existen.
Procedencia, normalización y privacidad de los fragmentos reales:
[`data/real/README.md`](data/real/README.md).

---

## Demo: dónde se ve la historia

- **Streamlit (`horarios_pareto/app.py`), 8 pestañas:** Resumen (línea base vs
  mejor solución), Horario semanal (rejilla filtrable), Frente de Pareto
  (selección de solución y reoptimización con pesos), Reglas y auditoría
  (`H01`–`H30` y 485 → 0), Método y datos (incluye el bloque compacto
  «Comparación de MOEAs y determinismo», previsto en Nivel 6), Contingencias
  (reparación con diff de movimientos), Explicación verificada (narración con
  sello de grounding) y **Datos reales (UNAM FI)** (procedencia, cobertura y
  bloque de cobertura de fuentes mexicanas y brecha, previsto en Nivel 6).
- **Página estática (`site/index.html`, alimentada por `site/data.js`):**
  autocontenida, sin CDN, fetch ni librerías externas obligatorias; narra el
  problema, el frente, los datos públicos reales y su brecha, la evidencia
  técnica y las limitaciones. **GitHub Pages debe servir la raíz del
  repositorio** (Settings → Pages → *Deploy from a branch*, raíz `/`), no la
  carpeta `site/` aislada: la entrada es
  `https://<usuario>.github.io/<repositorio>/site/index.html` y así los enlaces
  relativos `../README.md`, `../docs/...` y `../data/resultados.json` apuntan
  bien. En local, abrir `site/index.html` con la raíz del repo como padre.

---

## Reproducir / calidad (buenas prácticas)

```bash
python -m pytest -q          # 288 tests, sin red
python -m ruff check .       # estilo/lint
python -m horarios_pareto.build_site  # regenera site/data.js desde JSON reales
```

CI en GitHub Actions (`.github/workflows/ci.yml`): tests en Python 3.11/3.12 + smoke de `site/data.js`.

## Estructura del repositorio

```
GOAL.md                             Estado, criterios y punto de reanudación
CONTRATO*.md                        Contratos congelados (API y dueños de archivos)
README.md, LICENSE, pyproject.toml, requirements.txt, .github/workflows/ci.yml
docs/
  DEFINICION-DEL-PROBLEMA.md       Caso de estudio independiente
  CASOS-REALES.md                  Dolores mexicanos + 10 fuentes verificadas y su brecha
  FORMULACION.md                   Notación, 30 reglas, 6 objetivos, mapa de técnicas
  ARQUITECTURA.md                  Diagramas Mermaid, capas, contratos, extensión
  DECISIONES.md                    ADR-1..ADR-10 con cifras reales
  ESCALABILIDAD.md                 Benchmark por planteles disjuntos y límites
  VALIDACION.md                    Benchmark multi-semilla y límites de validez
  MOEAS.md                         Comparación NSGA-II / NSGA-III / RVEA / MOEA/D
  DETERMINISMO.md                  Evaluaciones vs reloj y plan de migración
  KIT-REUTILIZABLE.md              Contrato del kit (Nivel 6, en preparación)
  PUENTE-REAL-MEXICO.md            Cobertura y brecha mexicana (Nivel 6)
  REFERENCIAS-Y-ADAPTACION.md      Proyectos similares y comparativa honesta (en preparación)
  COMO-SE-HACEN-HORARIOS-MEXICO.md Procesos reales MX (Nivel 6, en preparación)
horarios_pareto/
  domain.py                        Entidades y constantes (CONGELADO)
  generator.py, io.py              Datos sintéticos y serialización
  validator.py, objectives.py      H01-H30 y 6 objetivos
  optimizer.py                     CP-SAT + LNS + NSGA-II
  ml_demanda.py, dl_surrogate.py   Pronóstico de matrícula y experimento de DL
  pipeline.py                      Orquestación y exportación de resultados
  contingencia.py, explicador.py, escala.py   Extensiones Nivel 2
  ingesta_real.py, benchmark_semillas.py      Nivel 3 (datos públicos y validación)
  auditoria_real.py                Nivel 4 (auditoría informativa de UNAM FI)
  moea_benchmark.py                Nivel 5 (4 MOEAs, presupuesto igual de 120)
  determinista.py                  Nivel 5 (presupuesto determinista de evaluaciones)
  puente_mexico.py                 Nivel 6 (fuentes mexicanas, cobertura y brecha)
  kit/                             Nivel 6 (maquinaria reutilizable, en preparación)
  app.py, build_site.py            Demo Streamlit y generador del sitio estático
data/
  instancia_prepa.json, .csv       Instancia sintética y horario baseline
  resultados.json                  Corrida base semilla 42 (fuente de verdad de cifras)
  contingencia_demo.json, explicacion_demo.json, benchmark_escala.json
  benchmark_semillas.json          10 semillas (10/10 válidas)
  benchmark_moea.json              4 MOEAs con presupuesto igual
  benchmark_determinismo.json      3/3 evaluaciones vs 1/3 reloj
  real/
    README.md                      Fuente, URLs, normalización y privacidad
    fuentes_capacidad.md           10 fuentes mexicanas verificadas, campo por campo
    unam_fi_2027_1.csv, .json      57 filas públicas reales anonimizadas (UNAM FI)
    auditoria_unam_fi.json         Auditoría informativa opcional (Nivel 4)
    unam_fm_cupo_grupos_2017.csv, .json  60 filas reales de cupo (UNAM FM)
    puente_mexico.json             Cobertura agregada y brecha (11 fuentes, Nivel 6)
site/
  index.html, styles.css, data.js  Página estática para GitHub Pages
tests/
  test_*.py                        Pruebas deterministas sin red
```

---

## Pruebas

```bash
python3 -m pytest tests/ -q
```

Cubren determinismo e integridad del generador, las 30 reglas duras (con test de
mutación), objetivos, factibilidad de CP-SAT, frente no dominado, fallback de
ML, experimento de DL y el pipeline extremo a extremo; añaden contingencias,
explicación verificada, escala, ingesta/auditoría de datos públicos reales, los
benchmarks de MOEAs y determinismo, y el puente mexicano. No requieren red ni
claves de API.

---

## Qué NO resuelve todavía

La honestidad es la parte más importante del portafolio. Esto **no** está resuelto:

- **No es el horario de una escuela real.** La optimización corre sobre una
  instancia **100 % sintética** (`seed=42`, 26 grupos, 61 sesiones, 220 alumnos,
  14 docentes, 11 aulas). La inspiración en fuentes públicas está documentada en
  [`docs/CASOS-REALES.md`](docs/CASOS-REALES.md), pero no hay convenio ni
  validación institucional. El `baseline` de 485 violaciones es un greedy
  deliberadamente inválido, no el horario vigente de un plantel.
- **Los datos reales no bastan para correr el optimizador.** Tenemos **57 filas
  de UNAM FI** (ingesta y auditoría informativa) y **60 filas de cupo de UNAM
  FM** (`cupo=40`, sin día ni salón), más **10 fuentes verificadas**; ninguna
  da matrícula real, aforo por aula de docencia, disponibilidad docente y
  equipamiento para **un mismo plantel**. El cupo no se confunde con matrícula
  ni con capacidad física, y los aforos de auditorios no se trasladan a aulas.
  No existe hoy una `SchoolInstance` real: sería inventar campos.
- **La factibilidad depende de la instancia.** Si CP-SAT no encuentra semilla,
  `optimize()` devuelve frente vacío y `run_pipeline()` lanza `RuntimeError`;
  nunca se relajan reglas duras ni se publica un horario inválido.
- **El pipeline principal todavía corta por reloj.** `determinista.py` demuestra
  3/3 idénticos con presupuesto de evaluaciones, pero `optimizer.optimize()`
  sigue usando `time.monotonic()` (1/3 idénticos); la migración aditiva está
  documentada en [`docs/DETERMINISMO.md`](docs/DETERMINISMO.md), no aplicada.
- **Los MOEAs no tienen un ganador demostrado.** Un solo benchmark de 120
  evaluaciones (~5 generaciones) sobre una sola instancia sintética no permite
  afirmar convergencia ni ventaja de un algoritmo; `hv_6d=None` y el HV solo
  mide el par `('eficiencia_salas', 'fragilidad')`.
- **ML modesto y DL descartado.** Con 4 periodos sintéticos el modelo gana
  (0.8043 vs 1.0000), pero con datos reales se desactiva si no baja el MAE ≥ 2 %.
  El MLP no superó a LightGBM (10/10 semillas, `uses_dl=False`); no hay GNN ni
  RL: faltan datos etiquetados y un simulador calibrado. El LLM, si se integra,
  solo narra cifras ya validadas.
- **Escala y dominio son acotados.** CPU local con `time_limit=25.0 s`;
  `escala.py` mide planteles **disjuntos**, no un plantel gigante ni recursos
  compartidos entre sedes. El kit reutilizable propone el patrón, pero **no**
  ha sido evaluado en hospitales ni en ningún dominio externo.
- **No resuelve la política ni el trámite.** No gestiona inscripciones, cupos
  por bloque, reinscripciones ni normativas de una institución: solo optimiza y
  audita una rejilla una vez que el plantel define reglas y datos.

Decisiones técnicas, evidencia y condiciones para revertir cada una:
[`docs/DECISIONES.md`](docs/DECISIONES.md) (ADR-1..ADR-10).

## Licencia y cita

- Licencia: [MIT](LICENSE).
- Cita: [`CITATION.cff`](CITATION.cff).
- Contribuir: [`CONTRIBUTING.md`](CONTRIBUTING.md). Seguridad: [`SECURITY.md`](SECURITY.md).
