# Contrato Nivel 3 (congelado) — Horarios-Pareto

Extiende `CONTRATO.md` y `CONTRATO-NIVEL2.md`. No modificar contratos ni `domain.py`.
Los agentes de auditoría son **solo lectura**; los de implementación tienen archivos propios exclusivos.

## Dueños

| Agente | Modo | Archivos propios |
|---|---|---|
| A1 | auditoría | ninguno (reporte al orquestador) |
| A2 | auditoría | ninguno (reporte al orquestador) |
| A3 | auditoría | ninguno (solo scripts en scratchpad) |
| A4 | implementación | `horarios_pareto/ingesta_real.py`, `data/real/*`, `tests/test_ingesta_real.py` |
| A5 | implementación | `.github/workflows/ci.yml`, `LICENSE`, `pyproject.toml`, `.gitignore`, `requirements.txt`, `MANIFEST.in` |
| A6 | implementación | `horarios_pareto/benchmark_semillas.py`, `data/benchmark_semillas.json`, `docs/VALIDACION.md`, `tests/test_benchmark_semillas.py` |

## API de `ingesta_real.py`
```python
@dataclass(frozen=True)
class Procedencia:
    fuente_url: str
    institucion: str
    documento: str
    fecha_consulta: str
    licencia_o_nota: str

@dataclass
class RegistroHorarioReal:
    codigo: str
    asignatura: str
    grupo: str
    dia: str
    bloque: str
    aula: str
    docente: str = ""
    procedencia: Procedencia | None = None

@dataclass
class IngestaRealResult:
    registros: list[RegistroHorarioReal]
    procedencia: Procedencia
    filas_leidas: int
    filas_validas: int
    descartadas: list[str]
    def to_dict() -> dict

def cargar_csv_real(path: str | Path, procedencia: Procedencia) -> IngestaRealResult
def validar_registros(registros: list[RegistroHorarioReal]) -> tuple[list[RegistroHorarioReal], list[str]]
def exportar_json(result: IngestaRealResult, path: str | Path) -> None
def main() -> None
```
- El dataset real debe venir de una fuente pública **verificada con web_fetch** en esta sesión, sin datos personales de alumnos (solo códigos/asignaturas/grupos/aulas/días/horarios públicos; si el docente aparece, se anonimiza a `DOC-###` para no publicar nombres personales).
- Guardar CSV original normalizado en `data/real/<nombre>.csv` y JSON con procedencia en `data/real/<nombre>.json`.
- Si la fuente pública no entrega tabla estructurada verificable, **no fabricar datos**: documentar el intento y dejar `data/real/README.md` con el hallazgo y el formato de importación, con tests sobre un fixture explícitamente etiquetado como muestra de formato (nunca presentado como dato real).

## API de `benchmark_semillas.py`
```python
@dataclass
class SemillaRun:
    seed: int
    valido: bool
    violations_base: int
    violations_mejor: int
    front_size: int
    mae_ml: float
    mae_ml_baseline: float
    uses_model: bool
    mae_dl: float
    mae_lgbm: float
    uses_dl: bool
    runtime_s: float
    hv_2d: float
    nota: str
    def to_dict() -> dict

def correr_benchmark(semillas: tuple[int, ...] = (1, 7, 42, 99, 2026),
                     time_limit: float = 30.0) -> list[SemillaRun]
def main() -> None  # escribe data/benchmark_semillas.json
```
- Usa `pipeline.run_pipeline(seed=s, time_limit=time_limit)` real; sin cifras inventadas; si una semilla falla, registrarla con `valido=False` y `nota` explicativa sin ocultarla.
- `docs/VALIDACION.md`: tabla real, dispersión observada, causas (presupuesto de reloj), criterios de aceptación y qué NO se puede afirmar.

## Repo publicable (A5)
- `.github/workflows/ci.yml`: checklist de Python 3.11/3.12, `pip install -r requirements.txt`, `python3 -m pytest -q`, `python3 -m py_compile ...`, `python3 -m horarios_pareto.pipeline --smoke` solo si existe soporte;_no instalar nada por red en el intervalo; el workflow es para GitHub.
- `LICENSE`: MIT con año 2026 y autor `Javier Ramírez` (nombre del portafolio local).
- `pyproject.toml`: metadatos del paquete `horarios-pareto`, `setuptools`, `requires-python >=3.10`, dependencias alineadas con `requirements.txt`, `[tool.pytest.ini_options]`, `[tool.ruff]`.
- `.gitignore`: `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.venv/`, `.streamlit/`, `*.egg-info/`, `build/`, `dist/`.
- `requirements.txt`: dependencias reales usadas, sin pins rotos ni paquetes sin uso.
- **No ejecutar git init, commit ni push.**
