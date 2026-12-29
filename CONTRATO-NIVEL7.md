# Contrato Nivel 7 (congelado) — Adaptaciones P0 de proyectos similares

Basado en `docs/REFERENCIAS-Y-ADAPTACION.md` (FET, UniTime, Timefold ConstraintStreams,
SyncroEdu/Time, aSc/Untis) y `docs/COMO-SE-HACEN-HORARIOS-MEXICO.md`.
Extiende los contratos anteriores; no modificar `domain.py`, contratos previos ni archivos de otros agentes.

## Agentes y archivos propios

| Agente | Archivos |
|---|---|
| P1 · Perfiles de reglas | `horarios_pareto/perfiles.py`, `horarios_pareto/validator.py` (solo parámetro opcional), `tests/test_perfiles.py`, `docs/PERFILES.md` |
| P2 · Importación asistida | `horarios_pareto/importador.py`, `tests/test_importador.py`, `docs/IMPORTADOR.md` |
| P3 · Modo sombra + bitácora | `horarios_pareto/modo_sombra.py`, `tests/test_modo_sombra.py`, `docs/MODO-SOMBRA.md` |

## P1 · Perfiles de reglas por institución
```python
@dataclass(frozen=True)
class PerfilReglas:
    nombre: str
    descripcion: str
    parametros: dict[str, int | float | bool]
    reglas_despachadas: tuple[str, ...] = ()
    def to_dict() -> dict

def cargar_perfil(path_or_dict) -> PerfilReglas
def validar_perfil(perfil: PerfilReglas) -> list[str]     # claves/límites permitidos
def perfil_por_defecto(dominio: str = "prepa") -> PerfilReglas

# En validator.py (P1 es el único dueño):
def validate(instance, schedule, forecast=None, perfil: dict | None = None) -> ValidationReport
```
- **Contrato backwards-compatible:** `perfil=None` debe producir **exactamente** los mismos
  resultados que hoy (los 199 tests no deben cambiar). Cuando se pasa un perfil, los parámetros
  ajustan límites declarados (p. ej. `max_blocks_day`, `max_blocks_week`,
  `max_daily_student_blocks`, `min_free_rooms`, `buffer_turnos`, `max_daily_group_sessions`)
  y `reglas_despachadas` permite desactivar reglas **solo si el perfil lo declara explícitamente**
  y nunca H01–H04 (choques duros) ni H05 (aforo).
- Perfiles incluidos: `prepa_mx` (valores actuales), `hospital` (descanso/carga distinta),
  `examenes` (ventanas de examen). Documentar en `docs/PERFILES.md` con storytelling:
  «una escuela, un hospital y un centro de exámenes no tienen las mismas reglas, pero sí el
  mismo motor». `reglas_despachadas` se registra en la bitácora/evidencia para auditoría.

## P2 · Importación masiva CSV con mapeo asistido y vista previa
```python
@dataclass
class ColumnaMapeada:
    destino: str
    origen: str | None
    estado: str            # "disponible" | "falta"
    nota: str = ""

@dataclass
class VistaPreviaImportacion:
    filas_leidas: int
    mapeo: list[ColumnaMapeada]
    cobertura: dict[str, float]
    bloqueante: bool
    faltantes_criticos: list[str]
    muestra: list[dict]
    recomendacion: str
    def to_dict() -> dict

def detectar_delimitador(texto: str) -> str
def mapear_columnas(cabeceras: list[str], alias: dict[str, list[str]] | None = None) -> list[ColumnaMapeada]
def vista_previa_csv(path: str | Path, alias: dict[str, list[str]] | None = None) -> VistaPreviaImportacion
def main() -> None   # cli: python3 -m horarios_pareto.importador <archivo.csv>
```
- Mapea cabeceras en español/inglés (`clave/codigo`, `materia/asignatura`, `grupo`,
  `dia`, `hora/bloque`, `salon/aula`, `profesor/docente`, `cupo/matricula`, `aforo/capacidad`)
  a campos del esquema real. **Antes de optimizar**, muestra campo → origen → disponible/falta
  con cobertura porcentual, y declara `bloqueante=True` si faltan campos críticos
  (`materia`, `grupo`, `dia`, `bloque`), sin inventar valores.
- Probar con `data/real/unam_fi_2027_1.csv` y `data/real/unam_fm_cupo_grupos_2017.csv`
  (cobertura real, sin mezclarlos).
- `docs/IMPORTADOR.md`: storytelling «trae tu Excel/CSV, mira el semáforo antes de correr
  nada», límites y privacidad (anonimización de nombres).

## P3 · Modo sombra + bitácora de cambios
```python
@dataclass
class BitacoraEntry:
    fecha: str
    accion: str
    perfil: str
    semilla: int
    procedencia: str
    violaciones_antes: int
    violaciones_despues: int
    movimientos: int
    resumen: dict
    def to_dict() -> dict

@dataclass
class ModoSombraResult:
    validacion_actual: ValidationReport
    propuesta: Schedule | None
    validacion_propuesta: ValidationReport | None
    diff: list[dict]
    afectados: dict
    comparacion_objetivos: dict
    bitacora: BitacoraEntry
    def to_dict() -> dict

def modo_sombra(instance: SchoolInstance, schedule_actual: Schedule, *,
                forecast=None, seed=42, time_limit=30.0, perfil=None,
                procedencia="horario vigente anonimizado") -> ModoSombraResult
def registrar_bitacora(entry: BitacoraEntry, path: str | Path = "data/bitacora.jsonl") -> None
def main() -> None
```
- **No publica nada**: audita el horario vigente (`validate`), corre `optimize` en paralelo,
  compara objetivos, calcula `diff` de sesiones movidas (`antes`/`despues`) y afectados
  (alumnos/docentes/aulas derivados de `group.student_ids`), y registra entrada firmada en
  bitácora append-only JSONL con fecha, perfil, semilla, procedencia y conteos.
- Si el horario vigente no es compatible con la instancia (p. ej. falta un `session_id`),
  devuelve `validacion_actual` con violaciones H01 y `propuesta=None`, `diff=[]`, sin inventar.
- `docs/MODO-SOMBRA.md`: storytelling de la prueba de valor de 1 semana para un plantel
  («correr en paralelo sin tocar el horario oficial»), cómo leer el diff y la bitácora,
  y límites honestos (instancia sintética en el demo; con datos reales requiere los 10 ítems
  de la brecha de `docs/PUENTE-REAL-MEXICO.md`).

## Reglas comunes
**Storytelling siempre** (gancho → conflicto → evidencia → conclusión honesta), español en
docs/UI, identificadores en inglés, `ruff check .` limpio, 199+ tests en verde, sin `git init`,
sin PII, sin cifras inventadas.
