# Arquitectura de Horarios-Pareto

> Documentación de capas, contratos y puntos de extensión. Los contratos
> ejecutables están congelados en [`CONTRATO.md`](../CONTRATO.md) y
> [`CONTRATO-NIVEL2.md`](../CONTRATO-NIVEL2.md): **`horarios_pareto/domain.py` no
> se modifica**. Para el planteamiento formal, ver
> [`docs/FORMULACION.md`](FORMULACION.md); para el caso de estudio legible,
> [`docs/DEFINICION-DEL-PROBLEMA.md`](DEFINICION-DEL-PROBLEMA.md).

---

## 1. Principio rector

**El código calcula y audita; el modelo solo pronostica matrículas; el LLM solo
narra lo ya validado.**

La arquitectura separa dos tipos de requisitos que no se pueden mezclar:

- **Reglas duras (H01–H30):** condiciones binarias, no negociables, verificadas
  por `validator.validate()` y modeladas como restricciones en CP-SAT. Una sola
  violación invalida el horario, sin importar lo bueno que sea en los objetivos.
- **Objetivos blandos (O1–O6):** preferencias y calidad que se minimizan y
  compiten entre sí; se exploran con búsqueda local y un algoritmo genético
  multiobjetivo **solamente sobre horarios ya factibles**.

Esa separación es la que permite decir «resuelto» con evidencia: `valid == True`
es una puerta de entrada y de salida, no un promedio ni una ponderación.

---

## 2. Flujo de datos (pipeline)

```mermaid
flowchart TD
    subgraph DATOS["Capa de datos"]
        GEN["generator.py · generate_instance(seed=42)"]
        IO["io.py · load_instance / save_instance / schedule_to_rows"]
        FILE["data/instancia_prepa.json y .csv"]
        BASE["instance.baseline · greedy first-fit sin validar"]
    end

    subgraph PRONOSTICO["Capa de pronostico"]
        ML["ml_demanda.py · LightGBM con corte temporal"]
        FC["forecast · group_id a matricula esperada"]
        FB["fallback · uses_model=False usa ultimo valor conocido"]
    end

    subgraph OPT["Capa de optimizacion"]
        CP["optimizer.build_cpsat_feasible · semilla factible H01-H30"]
        LNS["LNS · reparacion y mejora local"]
        MOEA["NSGA-II / pymoo · frente no dominado"]
    end

    subgraph AUD["Capa de auditoria y objetivos"]
        VAL["validator.validate · 30 reglas, counts y evidence"]
        OBJ["objectives.evaluate / normalize / objective_vector"]
    end

    subgraph ORQ["Orquestacion y salida"]
        PIPE["pipeline.run_pipeline / export_results"]
        RES["data/resultados.json"]
        APP["app.py · Streamlit, 7 pestañas"]
        SITE["build_site.py · site/data.js y site/index.html"]
    end

    subgraph EXT["Extensiones Nivel 2 · leen resultados validados"]
        DL["dl_surrogate.py · MLP medido y descartado"]
        CONT["contingencia.py · repara incidentes"]
        EXPL["explicador.py · narracion verificada"]
        ESC["escala.py · benchmark por planteles"]
    end

    GEN --> IO --> FILE
    GEN --> BASE
    IO --> ML
    ML -->|"supera baseline en MAE"| FC
    ML -->|"no supera"| FB
    FC --> CP
    FB --> CP
    CP -->|"semilla factible o None"| LNS --> MOEA
    CP --> VAL
    LNS --> VAL
    MOEA --> VAL
    VAL --> OBJ --> PIPE
    BASE --> VAL
    PIPE --> RES
    RES --> APP
    RES --> SITE
    RES -.-> CONT
    RES -.-> EXPL
    RES -.-> DL
    GEN -.-> ESC
```

**Lectura en flechas:**

```
generator.py (seed=42, datos sintéticos)
  → io.py (instancia serializable)
  → ml_demanda.py (matrícula esperada ŉ_g, o fallback honesto)
  → optimizer.py: CP-SAT (semilla H01–H30) → LNS → NSGA-II (solo factibles)
  → validator.py + objectives.py (0 violaciones + vector de 6 objetivos)
  → pipeline.py → data/resultados.json
  → app.py (Streamlit)  |  build_site.py → site/ (GitHub Pages)
```

**Notas sobre el flujo:**

- `validate()` se ejecuta sobre la línea base y sobre la mejor solución, y cada
  solución que entra o sale de `optimizer.optimize()` pasa por validación.
- `dl_surrogate.py` entrena un MLP sobre horarios candidatos y lo compite contra
  LightGBM y la media; solo se adoptaría si gana por al menos 2 % en validación.
  En la corrida base `uses_dl = false` y no intercepta el pipeline.
- Si CP-SAT devuelve `None` y no hay semilla reparable, el pipeline **falla sin
  inventar un horario**: `run_pipeline()` lanza `RuntimeError`. Ver
  `docs/DEFINICION-DEL-PROBLEMA.md`, sección 8.

---

## 3. Modelo de entidades

```mermaid
erDiagram
    SCHOOL_INSTANCE ||--o{ ROOM : contiene
    SCHOOL_INSTANCE ||--o{ PROFESSOR : contrata
    SCHOOL_INSTANCE ||--o{ COURSE : ofrece
    SCHOOL_INSTANCE ||--o{ GROUP : agrupa
    SCHOOL_INSTANCE ||--o{ STUDENT : inscribe
    SCHOOL_INSTANCE ||--o{ SCHOOL_EVENT : reserva
    SCHOOL_INSTANCE ||--o{ HISTORICAL_RECORD : registra
    SCHOOL_INSTANCE ||--o{ MEETING : baseline
    GROUP ||--o{ SESSION_SPEC : define
    GROUP }o--o{ STUDENT : matricula
    GROUP }o--|| COURSE : cursa
    GROUP }o--|| PROFESSOR : imparte
    SCHEDULE ||--o{ MEETING : contiene
    MEETING }o--|| SESSION_SPEC : instancia
    MEETING }o--|| GROUP : pertenece
    MEETING }o--|| PROFESSOR : dicta
    MEETING }o--|| ROOM : ocupa
    VALIDATION_REPORT ||--o{ VIOLATION : reporta
    SCHOOL_INSTANCE {
        string id PK
        string name
        int seed
        tuple days
        dict block_times
    }
    ROOM {
        string id PK
        string name
        int capacity
        string building
        tuple equipment
        bool accessible
        string turno
    }
    PROFESSOR {
        string id PK
        string name
        string department
        tuple unavailable
        tuple preferred
        tuple avoided
        int max_blocks_day
        int max_blocks_week
        string home_building
        int seniority
    }
    COURSE {
        string id PK
        string name
        int semester
        string area
        bool is_elective
        tuple prerequisites
        bool requires_lab
        tuple equipment
    }
    SESSION_SPEC {
        string id PK
        int duration
        bool needs_lab
    }
    GROUP {
        string id PK
        string course_id FK
        string turno
        string professor_id FK
        int enrollment
        int min_enrollment
        tuple student_ids
        tuple sessions
    }
    STUDENT {
        string id PK
        string turno
        bool needs_accessible
        bool works
    }
    SCHOOL_EVENT {
        string id PK
        string name
        int day
        int block
        string scope
        tuple group_ids
    }
    HISTORICAL_RECORD {
        string period PK
        string group_id FK
        string course_id FK
        string turno
        int semester
        string area
        int capacity
        int enrolled
        int prior_enrolled
        bool is_elective
    }
    MEETING {
        string session_id PK
        string group_id FK
        string professor_id FK
        string room_id FK
        int day
        int block
        int duration
    }
    SCHEDULE {
        string instance_id PK
        dict meetings
        string strategy
        dict meta
    }
    VIOLATION {
        string rule
        string message
        tuple session_ids
        dict evidence
    }
    VALIDATION_REPORT {
        bool valid
        list violations
        dict counts
        int hard_checked
    }
```

**Invariantes que todo módulo respeta** (`CONTRATO.md`, «Notas para todos»):

- `Schedule.instance_id == instance.id`.
- `Meeting.session_id` coincide con `SessionSpec.id`; `Meeting.group_id` con
  `Group.id`; `Meeting.professor_id` con `Group.professor_id`; `Meeting.room_id`
  con `Room.id`.
- `Meeting.duration == SessionSpec.duration`; `Meeting.block` es el bloque de
  inicio y `Meeting.blocks = (block, ..., block + duration - 1)`.
- Todos los bloques están dentro de `TURNS[group.turno]` (`M` = 0..3,
  `V` = 5..8); el bloque 4 nunca lleva clase.

---

## 4. Capas y contratos

| Capa | Módulos | Responsabilidad | Contrato principal |
|---|---|---|---|
| **1. Dominio** | `domain.py` (congelado) | Entidades inmutables, constantes de turno y contenedores de resultados | `SchoolInstance`, `Schedule`, `Meeting`, `Violation`, `ValidationReport`, `DAYS`, `TURNS`, `BLOCK_TIMES` |
| **2. Datos** | `generator.py`, `io.py` | Instancia sintética determinista (`seed=42`) y serialización JSON/CSV | `generate_instance(seed=42)`, `save_instance`, `load_instance`, `save_schedule`, `load_schedule`, `schedule_to_rows`, `io.main()` |
| **3. Pronóstico** | `ml_demanda.py` | Matrícula esperada $\hat n_g$ por grupo con corte temporal y fallback | `train_demand_model(instance) -> DemandResult(mae_model, mae_baseline, uses_model, forecast, feature_importance, note, split_info)` |
| **4. Optimización** | `optimizer.py` | Semilla factible CP-SAT, LNS y NSGA-II sobre factibles | `build_cpsat_feasible(instance, forecast=None, seed=42, time_limit=30.0) -> Schedule \| None`, `optimize(...) -> OptimizationResult(front, baselines, metrics, runtime_s, validated)`, `dominates`, `pareto_front`, `hypervolume_2d` |
| **5. Auditoría y evaluación** | `validator.py`, `objectives.py` | Única fuente de verdad de H01–H30 y de los 6 objetivos | `HARD_RULES`, `validate(instance, schedule, forecast=None) -> ValidationReport`, `OBJECTIVE_NAMES`, `evaluate`, `normalize`, `objective_vector`, `weighted_score` |
| **6. Orquestación** | `pipeline.py` | Ejecuta todas las etapas y exporta un JSON autocontenido | `run_pipeline(seed=42, time_limit=25.0, dl_samples=320) -> PipelineResult`, `export_results`, `main()` |
| **7. Presentación** | `app.py`, `build_site.py`, `site/` | Demo interactiva y página estática para GitHub Pages | Streamlit con 7 pestañas; `build_data_js()` escribe `window.HORARIOS_DATA` desde `data/resultados.json` |
| **8. Extensión (Nivel 2)** | `dl_surrogate.py`, `contingencia.py`, `explicador.py`, `escala.py` | Experimento de DL medido, reparación de incidentes, explicación con grounding, escala por planteles | Contratos exactos en `CONTRATO-NIVEL2.md`; consumen `SchoolInstance`/`Schedule` o `data/resultados.json` |

**Reglas de oro de la hibridación** (detalle en `docs/FORMULACION.md`, §4.1):

1. **Duras al solver y al validador; blandas al metaheurístico.** Nunca se
   relaja un aforo, un traslape o una accesibilidad para ganar un objetivo.
2. **Semilla factible antes del MOEA.** CP-SAT → LNS → NSGA-II → `validate() ==
   0`. El MOEA no aprende a cumplir la ley: nace y muere dentro de $\mathcal{F}$.
3. **ML solo da parámetros.** Entrega $\hat n_g$; si no baja el MAE frente al
   baseline en el corte temporal, `uses_model=False` y se usa el baseline. Jamás
   decide $(d,b,r)$ ni modifica reglas.

---

## 5. Por qué separar reglas duras y objetivos

Es una decisión de **correctitud**, no de estilo:

- **No se pueden compensar.** Un horario con dos clases simultáneas para el mismo
  alumno no se vuelve aceptable porque tenga menos huecos. Si H01–H30 entraran
  como penas en una función de peso, el optimizador podría «comprar» una
  violación barata. Con CP-SAT + `validate()`, `total_violations == 0` es una
  condición binaria y auditable de principio a fin.
- **Algunas reglas son compromisos legales o de seguridad.** H05 (aforo,
  protección civil), H16 (accesibilidad), H14 (traslapes de alumnos) y H26
  (bloque de comida/limpieza) no admiten intercambio por preferencias docentes.
- **CP-SAT da garantías que un metaheurístico no da.** Si no existe horario
  factible, el solver puede devolver `None`; un algoritmo evolutivo por sí solo
  solo devolvería «el menos malo», que no es publicable.
- **Los objetivos sí pelean entre sí y necesitan exploración.** O5 (eficiencia)
  vs. O6 (fragilidad), o O1 (huecos) vs. O2 (preferencias), no tienen un único
  ganador: separarlos permite construir un frente de Pareto y dejar la elección
  a la coordinación académica con pesos explícitos.
- **La separación hace auditable el resultado.** `ValidationReport` informa
  `counts` y `violations` por código; `Schedule.meta` guarda
  `objective_vector`, `raw_objectives`, `weighted_score`, `strategy` y
  `evaluations`. Cualquier decisión puede reconstruirse desde `resultados.json`.

---

## 6. Puntos de extensión para importar datos reales

El sistema está preparado para sustituir la instancia sintética sin tocar
`domain.py`, `validator.py` ni `optimizer.py`. El flujo recomendado:

1. **Anonimizar antes de tocar el código.** Sustituir nombres de personas por
   identificadores opacos (`P001`, `A0001`), conservar solo atributos necesarios
   (turno, `needs_accessible`, disponibilidades, capacidades). **No versionar
   datos personales en el repositorio.**
2. **Construir un `SchoolInstance` con el contrato de `domain.py`.** Los campos
   obligatorios son `rooms`, `professors`, `courses`, `groups`, `students`,
   `events` y opcionalmente `historical` y `baseline`; o cargar un JSON con el
   mismo esquema:

   ```python
   from horarios_pareto import io
   from horarios_pareto.validator import validate
   from horarios_pareto.optimizer import optimize
   from horarios_pareto.ml_demanda import train_demand_model

   instance = io.load_instance("ruta/anonimizada.json")
   demand = train_demand_model(instance)   # corte temporal + fallback honesto
   result = optimize(instance, forecast=demand.forecast, seed=42, time_limit=25.0)
   report = validate(instance, result.front[0], forecast=demand.forecast)
   assert report.valid and report.hard_checked == 30
   io.save_schedule(result.front[0], "ruta/horario_validado.json")
   filas = io.schedule_to_rows(instance, result.front[0])  # exportación CSV/tabular
   ```

   Nota: `io.save_schedule` espera un objeto `Schedule` con `instance_id` y
   `meetings`; si trabajas desde `data/resultados.json`, el punto de entrada es
   `contingencia.schedule_from_resultados()` (Nivel 2).
3. **Ajustar la política de demanda al contexto real.** Si hay menos de 2
   periodos o menos de 8 registros, `ml_demanda` usa directamente la matrícula
   declarada (`uses_model=False`). Con histórico suficiente, exige al menos 2 %
   de mejora sobre «último valor conocido» en el último periodo antes de activar
   el modelo; si no, reporta el resultado negativo.
4. **Auditar antes de publicar.** Exigir `validate(...).valid == True` con el
   mismo `forecast` usado en la optimización; revisar `counts` y `violations`
   con la autoridad académica; comparar los seis objetivos contra el horario
   vigente antes de reemplazarlo.
5. **Extender sin romper contratos.** Los módulos de Nivel 2 se apoyan en el
   mismo contrato: `contingencia.py` modifica una copia de `SchoolInstance` con
   `dataclasses.replace` y revalida; `explicador.py` solo narra cifras presentes
   en `resultados.json` (`valida_grounding`); `escala.py` replica instancias con
   prefijos `P1-`, `P2-`, … sin acoplamiento entre planteles.
6. **Regenerar artefactos de presentación.** `python3 -m horarios_pareto.pipeline`
   actualiza `data/resultados.json`; `python3 -m horarios_pareto.build_site`
   regenera `site/data.js` (y añade las claves opcionales de contingencia,
   explicación y escala si esos JSON existen).

**Límite de escala honesto:** el benchmark por planteles disjuntos mide el
crecimiento del modelo CP-SAT y del híbrido, **no** simula una sola preparatoria
gigante ni interacción entre sedes. Ver [`docs/ESCALABILIDAD.md`](ESCALABILIDAD.md) y
[`docs/DECISIONES.md`](DECISIONES.md) (ADR-7).
