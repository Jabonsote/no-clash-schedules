# Contrato Nivel 6 (congelado) — Puente real México, documentación y demo

Extiende los contratos anteriores. No modificar `domain.py`, contratos previos ni archivos de otros agentes.

## Agentes y archivos propios

| Agente | Archivos |
|---|---|
| N1 · Puente real México | `horarios_pareto/puente_mexico.py`, `data/real/puente_mexico.json`, `docs/PUENTE-REAL-MEXICO.md`, `tests/test_puente_mexico.py` |
| N2 · Documentación | `docs/CASOS-REALES.md`, `docs/DECISIONES.md`, `README.md` (NO tocar `GOAL.md`) |
| N3 · Demo y sitio | `horarios_pareto/app.py`, `horarios_pareto/build_site.py`, `site/index.html`, `site/styles.css`, `site/data.js` |
| K1 · Kit reutilizable | `horarios_pareto/kit/*`, `docs/KIT-REUTILIZABLE.md`, `tests/test_kit.py` |
| K2 · Proyectos similares | `docs/REFERENCIAS-Y-ADAPTACION.md` (investigación web verificada, no toca código; incluir comparativa honesta «por qué nuestro proyecto es mejor en X / dónde otros ganan» y qué adaptar) |
| K3 · Procesos reales MX | `docs/COMO-SE-HACEN-HORARIOS-MEXICO.md` (investigación web verificada, no toca código) |

## N1 · `puente_mexico.py`
```python
@dataclass
class FuenteReal:
    institucion: str
    pais: str = "México"
    url: str
    documento: str
    fecha_consulta: str
    campos: dict[str, str]        # campo -> "verificado" | "no_disponible_en_fuente"
    filas: int
    archivo_local: str
    hallazgos: list[dict]
    nota: str
    def to_dict() -> dict

@dataclass
class PuenteMexicoResult:
    fuentes: list[FuenteReal]
    cobertura_agregada: dict[str, list[str]]   # campo -> instituciones que lo verifican
    brecha_para_school_instance: list[str]
    esquema_importacion: dict
    resumen: dict
    nota: str
    def to_dict() -> dict

def construir_puente() -> PuenteMexicoResult
def main() -> None  # escribe data/real/puente_mexico.json
```
- **Regla de oro:** cada fuente se analiza **por separado**; nunca mezclar filas de
  instituciones distintas como si fueran un mismo plantel. Sin PII (nombre de persona → `DOC-###`).
- Fuentes reales ya verificadas en `data/real/`: `unam_fi_2027_1.csv` (57 filas, UNAM FI),
  `unam_fm_cupo_grupos_2017.csv` (60 filas, UNAM FM, `cupo=40`), `fuentes_capacidad.md`
  (UNAM FCiencias aforo, UNAM DGDC capacidad+equipamiento, IPN CECyT 6, etc.).
  Leer `data/real/fuentes_capacidad.md` y los CSV/JSON disponibles **sin inventar campos**.
- Para cada fuente con horario (día, hora/bloque, salón, grupo), ejecutar auditoría de
  traslapes informativa reutilizando `ingesta_real.validar_registros` o `auditoria_real.auditar_registros`
  cuando el esquema encaje; si no encaja, documentar por qué sin forzar el parser.
- `brecha_para_school_instance`: lista explícita de lo que falta para que una fuente real
  alimente `optimizer.optimize()` (matrícula real por grupo, aforo por aula de docencia del
  mismo plantel, disponibilidad docente, equipamiento por aula, días completos, etc.).
- `esquema_importacion`: diccionario campo de `SchoolInstance` → origen requerido → estado
  (`disponible_en_algunos_documentos` / `falta`), con un ejemplo **real** de una fila
  (sin PII) para ilustrar el mapeo.
- `docs/PUENTE-REAL-MEXICO.md`: tabla de fuentes mexicanas verificadas, cobertura por campo,
  brecha concreta, y qué se necesita firmar/recabar de un plantel para correr el optimizador
  con datos reales. Honestidad absoluta: **no se construye una `SchoolInstance` falsa**.

## N2 · Documentación
- `docs/CASOS-REALES.md`: añadir las fuentes mexicanas verificadas por M2 (UNAM FM,
  UNAM FI Posgrado 2026II, IPN CECyT 6, UNAM CCH Naucalpan, UNAM DGDC, UNAM FCiencias,
  IPN Difusión Cultural, SEP DGB) con URLs reales, códigos HTTP y campos observados;
  mantener aviso de inspiración documentada / sin datos personales.
- `docs/DECISIONES.md`: añadir **ADR-8 (comparación NSGA-II/NSGA-III/RVEA/MOEA/D en pymoo)**
  y **ADR-9 (presupuesto determinista por evaluaciones)** con cifras reales de
  `data/benchmark_moea.json` y `data/benchmark_determinismo.json`; cuándo revertir cada una.
- `README.md`: resumen Nivel 5/6 (4 MOEAs, determinismo 3/3 bit a bit, 10/10 semillas,
  fuentes reales mexicanas y su brecha), comandos nuevos (`moea_benchmark`, `determinista`,
  `puente_mexico`), estructura actualizada y limitaciones honestas. Sin cifras inventadas.

## N3 · Demo y sitio (criterio de PORTAFOLIO REAL: claridad antes que acumular pestañas)
- **No inflar la app con 10–11 pestañas.** Mantener Streamlit en **8 pestañas** y enriquecer
  las existentes: en **Método y datos**, añadir un bloque compacto «Comparación de MOEAs y
  determinismo» (tabla corta de los 4 algoritmos + cifra 3/3 idéntico vs reloj, con enlace a
  `docs/MOEAS.md` y `docs/DETERMINISMO.md`); en **Datos reales (UNAM FI)**, añadir el bloque
  «Cobertura de fuentes mexicanas y brecha» desde `puente_mexico.json` si existe.
- `horarios_pareto/build_site.py`: añadir claves opcionales `moea`, `determinismo`,
  `puente_mexico` desde `data/benchmark_moea.json`, `data/benchmark_determinismo.json`,
  `data/real/puente_mexico.json`.
- `site/index.html` + `styles.css`: **curar la narrativa de reclutador**, no apilar tablas:
  hero con propuesta de valor + 4 KPIs → problema → cómo se resuelve (diagrama) → resultados
  (rejilla + Pareto) → **Datos públicos reales de México: qué se verificó y qué falta**
  (tarjeta visual de cobertura, sin mezclar instituciones) → **Evidencia técnica** (un bloque
  compacto: 4 MOEAs comparados + determinismo 3/3 + 10/10 semillas) → reglas/auditoría →
  mapa de técnicas → limitaciones y comandos. Secciones nuevas opcionales si falta su JSON;
  sin CDN/fetch/innerHTML/eval/URLs externas, responsive y `textContent`.
- Regenerar `site/data.js` al terminar. Verificar AppTest = 8 pestañas, 0 excepciones.

## Reglas comunes
**Storytelling siempre:** cada documento y cada sección de la demo cuenta una historia
(gancho → conflicto real → qué se hizo → evidencia verificable → conclusión honesta),
en español llano y con analogías cuando ayuden; nada de informes técnicos secos ni tablas
sin narrativa. El diferenciador de portafolio es la honestidad: mostrar también lo que NO
se pudo hacer y lo que otros proyectos resuelven mejor.
Español en docs/UI, identificadores en inglés, sin `git init`/commit/push, sin datos personales,
sin cifras inventadas, `ruff check` limpio y tests en verde.
