# Contrato Nivel 4 (congelado) — Auditoría de datos reales

Extiende los contratos anteriores. No modificar `domain.py`, contratos previos ni archivos de otros agentes.

## Agentes y archivos propios

| Agente | Archivos |
|---|---|
| R1 · Auditoría real | `horarios_pareto/auditoria_real.py`, `data/real/auditoria_unam_fi.json`, `tests/test_auditoria_real.py` |
| R2 · Demo y docs | `horarios_pareto/app.py`, `horarios_pareto/build_site.py`, `site/index.html`, `site/styles.css`, `README.md` |

## API de `auditoria_real.py`
```python
@dataclass
class Hallazgo:
    tipo: str          # "sala_simultanea" | "docente_simultaneo" | "grupo_simultaneo" | "hora_fuera_de_rango"
    severidad: str     # "alta" | "media"
    dia: str
    bloque: str
    filas: list[int]
    detalle: str

@dataclass
class AuditoriaRealResult:
    procedencia: dict
    filas: int
    filas_validas: int
    hallazgos: list[Hallazgo]
    cobertura: dict[str, str]   # campo -> "verificado" | "no_disponible_en_fuente"
    resumen: dict[str, int]
    nota: str
    def to_dict() -> dict

def auditar_registros(result_ingesta: IngestaRealResult) -> AuditoriaRealResult
def main() -> None  # carga data/real/unam_fi_2027_1.json vía ingesta_real, audita,
                    # escribe data/real/auditoria_unam_fi.json
```
Reglas de honestidad:
- Solo auditar lo que la fuente pública realmente contiene: traslapes de **sala**, de
  **docente anonimizado** (`DOC-###`) y de **grupo** en el mismo `(día, bloque)`, y
  rango horario válido si aplica. **No** inventar aforos, matrículas, capacidades,
  disponibilidad docente ni prerrequisitos: marcarlos `no_disponible_en_fuente` en
  `cobertura` y explicarlo en `nota`.
- Un traslape detectado se reporta como hallazgo de la fuente pública (informativo),
  **nunca** como fallo del optimizador ni como acusación institucional; incluir nota
  "hallazgo sobre datos públicos, no validación institucional".
- `main()` imprime resumen corto y escribe JSON UTF-8 legible.

## Integración en demo (R2)
- `build_site.py`: añadir clave opcional `auditoria_real` desde
  `data/real/auditoria_unam_fi.json` a `window.HORARIOS_DATA`.
- `app.py`: añadir pestaña **Datos reales (UNAM FI)** (8 pestañas en total): mostrar
  procedencia, 57 filas, tabla de cobertura verificada vs no disponible, hallazgos de
  traslape y nota de honestidad; degradar sin excepción si falta el JSON.
- `site/index.html` + `styles.css`: sección **Datos públicos reales** con procedencia,
  cobertura, conteo de hallazgos y aviso de no validación institucional; sin CDN, sin
  `fetch`, sin `innerHTML`; oculta si falta la clave.
- `README.md`: documentar el comando `python3 -m horarios_pareto.auditoria_real`, los
  resultados reales y la distinción explícita entre optimización sintética e ingesta/auditoría
  de datos públicos reales.
