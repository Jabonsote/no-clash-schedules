# Contrato Nivel 5 (congelado) — MOEAs, datos reales y determinismo

Extiende los contratos anteriores. No modificar `domain.py`, contratos previos ni archivos de otros agentes.

## Agentes y archivos propios

| Agente | Archivos |
|---|---|
| M1 · MOEAs pymoo | `horarios_pareto/moea_benchmark.py`, `data/benchmark_moea.json`, `docs/MOEAS.md`, `tests/test_moea_benchmark.py` |
| M2 · Búsqueda de datos reales | `data/real/fuentes_capacidad.md`, `data/real/<dataset_real>.csv`, `data/real/<dataset_real>.json`, `tests/test_datos_reales_capacidad.py` |
| M3 · Determinismo | `horarios_pareto/determinista.py`, `data/benchmark_determinismo.json`, `docs/DETERMINISMO.md`, `tests/test_determinismo.py` |

## M1 · Comparación de MOEAs
```python
@dataclass
class MoeaRun:
    algoritmo: str        # "NSGA-II" | "NSGA-III" | "RVEA" | "MOEA/D"
    seed: int
    evaluaciones: int     # presupuesto IGUAL para todos
    front_size: int
    hv_2d: float          # par fijo ('eficiencia_salas','fragilidad'), ref (1.1,1.1)
    hv_6d: float | None   # solo si se calcula de forma reproducible; si no, None con nota
    spacing: float
   改进_lns: int
    runtime_s: float
    todas_validas: bool
    violaciones_max: int
    nota: str
    def to_dict() -> dict

def comparar_moeas(seed: int = 42, budget: int = 120, time_limit: float = 30.0) -> list[MoeaRun]
def main() -> None  # escribe data/benchmark_moea.json
```
- Usar `pymoo` 0.6.1 para **NSGA-II, NSGA-III, RVEA y MOEA/D** sobre el mismo conjunto de
  individuos **ya factibles** (semilla CP-SAT + LNS), con representación entera y
  reparación/validación obligatoria (`validate()` con 0 violaciones).
- Presupuesto **igual de evaluaciones** para los cuatro algoritmos y semilla fija; métricas
  comparables, sin sobreprometer ventaja de uno. Reportar honestly si algún algoritmo no
  converge o produce frente pequeño en ese presupuesto.
- `docs/MOEAS.md`: por qué cada MOEA encaja o no con 6 objetivos discretos y restricciones
  duras (referencias parametrización de NSGA-III/RVEA/MOEA/D), tabla de resultados reales,
  cuándo elegir cada uno y límites (una sola instancia sintética, presupuesto corto).

## M2 · Datos reales con aforos/matrícula/disponibilidad/equipo
- Usar `web_search`/`web_fetch` para **VERIFICAR** fuentes públicas mexicanas (UNAM, IPN,
  UDG, CECyTE, CONALEP, SEP, datos.gob.mx, preparatorias estatales) que publiquen
  aforo/cupo de aulas, matrícula por grupo, disponibilidad docente o equipamiento.
- **No inventar ni transcribir lo que no se vea en la fuente.** Si una fuente solo tiene
  Some campos, documentar exactamente cuáles y cuáles no; si no hay ninguna con los 4,
  decirlo con URLs y códigos de estado verificados.
- Extraer un fragmento real pequeño y verificable (≤60 filas) a `data/real/` con
  `Procedencia` (URL exacta, institución, documento, fecha 2026-12-29, licencia/nota),
  anonimizando cualquier nombre de persona (`DOC-###`) y sin datos de menores.
- `data/real/fuentes_capacidad.md`: tabla de fuentes verificadas (campo por campo),
  qué se pudo extraer y qué falta para alimentar `SchoolInstance`, con enlaces reales.

## M3 · Determinismo por presupuesto
```python
@dataclass
class DeterminismoRun:
    modo: str             # "evaluaciones" | "reloj"
    repeticion: int
    seed: int
    evaluaciones: int
    front_size: int
    hv_2d: float
    runtime_s: float
    identical_to_first: bool
    nota: str
    def to_dict() -> dict

def correr_determinismo(modo: str = "evaluaciones", repeticiones: int = 3, seed: int = 42) -> list[DeterminismoRun]
def main() -> None  # escribe data/benchmark_determinismo.json
```
- Implementar evaluación de soluciones con **presupuesto fijo de evaluaciones** (sin
  depender de `time.monotonic()` para cortar el MOEA/LNS) reutilizando el dominio,
  validador y objetivos existentes; el resultado debe ser **bit a bit reproducible**
  si el solver CP-SAT de semilla también se fija por límites deterministas o se reutiliza
  una semilla factible cacheada/include en el propio módulo.
- `docs/DETERMINISMO.md`: qué es reproducible hoy, qué aún depende de reloj en
  `optimizer.optimize()`, medición real de 3 repeticiones y propuesta concreta de migración
  del pipeline principal a presupuesto por evaluaciones/nodos sin romper los 159 tests.
- No modificar `optimizer.py` ni `pipeline.py`: M3 es un módulo paralelo de evidencia.

## Reglas comunes
- Idioma: documentación/docstrings/UI en español; identificadores en inglés.
- Sin `git init`, commits ni push. Sin datos personales. Sin cifras inventadas.
- `ruff check` limpio en los archivos propios y tests en verde.
