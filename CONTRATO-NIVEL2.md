# Contrato Nivel 2 (congelado) — Horarios-Pareto

Extiende `CONTRATO.md`. NO modificar `domain.py`, `CONTRATO.md`, este archivo ni archivos de otros agentes.
Los módulos existentes (`generator.py`, `io.py`, `validator.py`, `objectives.py`, `optimizer.py`,
`ml_demanda.py`, `dl_surrogate.py`, `pipeline.py`) se consideran estables; **solo leerlos**.

Estado real de la corrida base (`data/resultados.json`, seed 42): 30 reglas duras H01–H30,
6 objetivos, 485 violaciones en la línea base → 0 en la mejor solución, 33 soluciones en el frente,
ML MAE 0.8043 vs 1.0000 (adoptado), DL MLP MAE 0.00512 vs LightGBM 0.00487 (descartado con honestidad).

## Dueños y archivos (sin solapamiento)

| Agente | Archivos propios |
|---|---|
| G · Definición y documentación | `docs/DEFINICION-DEL-PROBLEMA.md`, `docs/CASOS-REALES.md`, `docs/ARQUITECTURA.md`, `docs/DECISIONES.md`, `README.md` |
| H · Contingencias | `horarios_pareto/contingencia.py`, `tests/test_contingencia.py`, `data/contingencia_demo.json` |
| I · Explicador verificado | `horarios_pareto/explicador.py`, `tests/test_explicador.py`, `data/explicacion_demo.json` |
| J · Escalabilidad | `horarios_pareto/escala.py`, `tests/test_escala.py`, `data/benchmark_escala.json`, `docs/ESCALABILIDAD.md` |
| K · Diseño web y app | `horarios_pareto/app.py`, `horarios_pareto/build_site.py`, `site/index.html`, `site/styles.css`, `site/data.js` |

Idioma: documentación, docstrings y UI en **español**; identificadores en inglés. Sin comentarios
innecesarios en código. Sin `git init`, commits ni push. Datos 100 % sintéticos y reproducibles.

## API exacta de los módulos nuevos

### H · `contingencia.py`
```python
@dataclass(frozen=True)
class Incidente:
    tipo: str            # "docente_ausente" | "aula_fuera_servicio" | "evento_extra"
    dia: int
    bloque: int
    objetivo_id: str     # professor_id | room_id | "" para evento_extra
    duracion: int = 1
    descripcion: str = ""

@dataclass
class ContingenciaResult:
    incidente: Incidente
    solucion_original: Schedule
    solucion_reparada: Schedule | None
    cambios: list[dict]  # [{session_id, group_id, antes, despues}] solo sesiones movidas
    afectados: dict      # {"alumnos": [...], "docentes": [...], "aulas": [...], "sesiones": int}
    movimientos: int
    valida: bool
    tiempo_s: float
    nota: str
    def to_dict() -> dict

def schedule_from_resultados(path: str | Path) -> tuple[SchoolInstance, Schedule]
def resolver_contingencia(instance: SchoolInstance, schedule: Schedule, incidente: Incidente,
                          forecast: dict[str, int] | None = None, seed: int = 42,
                          time_limit: float = 25.0) -> ContingenciaResult
def main() -> None  # lee data/resultados.json, resuelve un caso real de docente ausente,
                    # escribe data/contingencia_demo.json
```
Reglas de `resolver_contingencia`:
- Construye una copia modificada de `instance` (usar `dataclasses.replace`) según `incidente.tipo`:
  docente ausente → añadir `(dia, b)` a `professor.unavailable` para `b` en el rango de duración;
  aula fuera de servicio → quitar esa sala de `rooms`; evento extra → añadir `SchoolEvent`.
- Fija todas las sesiones no afectadas y reasigna el mínimo con CP-SAT (reutilizar la lógica de
  `optimizer.build_cpsat_feasible` o un submodelo con variables fijas); si no es factible fijando
  todo, libera progresivamente vecindarios (mismo día/turno, luego más) con penalización por movimiento,
  dentro de `time_limit`.
- **Invariante:** `solucion_reparada` solo se devuelve si `validate(instance_modificada, reparada, forecast).valid`
  es True y cubre todas las `SessionSpec`; si no, `solucion_reparada=None`, `valida=False`, `nota` explica por qué.
- `cambios` y `afectados` se calculan comparando meeting por meeting contra `schedule` original,
  derivando alumnos desde `group.student_ids`. Mínima perturbación = menor `movimientos`.
- `data/contingencia_demo.json` debe contener resultado real de un incidente sobre la mejor solución
  exportada (p. ej. docente con más sesiones el miércoles), con diff y affecting counts.

### I · `explicador.py`
```python
@dataclass(frozen=True)
class Explicacion:
    titulo: str
    parrafos: list[str]
    trade_offs: list[dict]   # [{"objetivo":..., "etiqueta":..., "antes":..., "despues":..., "delta":...}]
    advertencias: list[str]
    facts_used: list[str]    # cifras e identificadores autorizados que aparecen en el texto
    provider: str            # "plantilla" | "llm"

class LLMProvider(Protocol):
    def narrate(self, facts: dict) -> str: ...

class TemplateProvider: ...
class MockProvider: ...     # para tests, sin red

def explicar_resultados(resultados: dict | Any, provider: LLMProvider | None = None) -> Explicacion
```
- **Contrato de verdad:** todo número y nombre en `parrafos`/`trade_offs` sale únicamente de
  `resultados` ya validados (`data/resultados.json` o `PipelineResult.to_dict()`).
- Implementar `valida_grounding(explicacion: Explicacion, resultados: dict) -> bool`: verifica que
  todo número que aparezca en los párrafos esté en `facts_used` (y que `facts_used` derive de cifras
  presentes en `resultados`). Si falla o el provider lanza, cae a `TemplateProvider` determinista.
- Sin API keys ni red por defecto. `main()` escribe `data/explicacion_demo.json` desde `data/resultados.json`.

### J · `escala.py`
```python
@dataclass
class EscalaRun:
    factor: float
    planteles: int
    groups: int
    sessions: int
    feasible: bool
    front_size: int
    runtime_s: float
    violations_best: int
    status: str
    nota: str
    def to_dict() -> dict

def instancia_escalada(factor: float, seed: int = 42) -> SchoolInstance
def benchmark_escala(factores: tuple[float, ...] = (1.0, 1.5, 2.0), seed: int = 42,
                     time_limit: float = 30.0) -> list[EscalaRun]
def main() -> None  # escribe data/benchmark_escala.json
```
- `instancia_escalada`: replica la instancia base con ID prefijados por plantel (`P1-`, `P2-`, ...)
  y alumnos/docentes/aulas/eventos/históricos disjuntos, sin acoplamiento entre planteles.
  Es **honesto**: mide crecimiento del modelo CP-SAT y del híbrido, NO simula un solo plantel gigante
  ni complejidad de interacción entre sedes. Documentar esa limitación en `docs/ESCALABILIDAD.md`.
- Cada corrida valida la mejor solución con `validate()` (debe tener 0 violaciones) y reporta
  tiempos reales, tamaño del frente y estado del solver sin inventar cifras.

### G · Documentación
- `docs/DEFINICION-DEL-PROBLEMA.md`: definición formal y legible (contexto real, actores, alcance
  incluido/excluido, conjuntos, parámetros, variables $x_{s,d,b,r}$, las 30 reglas duras resumidas
  en familias, los 6 objetivos en conflicto, qué significa "resolver" y criterios de aceptación,
  y caso límite de infactibilidad). Debe poder leerse solo como caso de estudio de portafolio.
- `docs/CASOS-REALES.md`: dolores documentados en prepas/universidades mexicanas con **fuentes
  verificadas** (ENP/UNAM reinscripción por bloques y nota de UNAM Ingeniería sobre cambios sin
  validar traslapes, IPN convocatoria de horarios, prepas oficiales de dos turnos, SIIAU/UDG),
  mapeando cada dolor a reglas H01–H30 y objetivos del modelo. Aclarar explícitamente: inspiración
  documentada, **ningún dato real de alumnos ni horarios institucionales en el repo**.
- `docs/ARQUITECTURA.md`: diagramas Mermaid (flujo de datos y entidades), capas, contratos,
  puntos de extensión para datos reales y explicación del porqué de la separación duras/blandas.
- `docs/DECISIONES.md`: ADRs (1) semilla CP-SAT antes que MOEA, (2) ML tabular con fallback,
  (3) DL medido y descartado con cifras reales del último run, (4) sin RL, (5) LLM solo narra,
  (6) datos sintéticos reproducibles, (7) Cochrane/límites de escala. Cada ADR: contexto, decisión,
  consecuencias y cuándo se revertiría.
- `README.md`: reescritura pulida de portafolio: pitch, **definición del problema en 5 líneas**,
  tabla de resultados reales leídos de `data/resultados.json`, arquitectura en flechas + Mermaid,
  comandos, demo/enlaces, estructura, pruebas y limitaciones honestas. Sin cifras inventadas.

### K · Diseño web y app
- Leer `CONTRATO.md` y los archivos actuales antes de editar.
- `app.py`: añadir pestaña **Contingencias** (cargar `data/contingencia_demo.json` si existe, o
  ejecutar `contingencia.resolver_contingencia` con selector de incidente sobre la mejor solución,
  mostrando diff de movimientos y afectados) y pestaña **Explicación verificada** (mostrar
  `explicador.explicar_resultados` con sello "verificado contra resultados.json" y advertencias).
  Mantener las 5 pestañas anteriores + 2 nuevas = 7; sin romper AppTest.
- `build_site.py`: además de `resultados.json`, incluir en `window.HORARIOS_DATA` las claves
  opcionales `contingencia`, `explicacion`, `escala` si los JSON correspondientes existen
  (`data/contingencia_demo.json`, `data/explicacion_demo.json`, `data/benchmark_escala.json`).
- `site/index.html` + `site/styles.css`: elevar el diseño de portafolio (jerarquía visual, sección
  "Definición del problema" con alcance y actores, "Cómo se resuelve" con diagrama de etapas SVG,
  tarjeta de contingencia con diff antes/después, tarjeta de explicación verificada, tabla de
  escalabilidad si hay datos, y pulido responsive). Seguir sin CDN, sin fetch, sin `innerHTML`,
  con `textContent` / `createElementNS` y escape seguro. Regenerar `site/data.js` al terminar si
  ya existen los JSON.

Nota de integración: el orquestador añadirá al final las claves opcionales a `pipeline.to_dict()`
y volverá a ejecutar pipeline + build_site + pytest + smoke tests.
