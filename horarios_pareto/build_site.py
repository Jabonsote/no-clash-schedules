"""Genera site/data.js a partir de data/resultados.json para GitHub Pages."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_PATH = DATA_DIR / "resultados.json"
SITE_DIR = ROOT / "site"
DATA_JS_PATH = SITE_DIR / "data.js"
OPTIONAL_SOURCES = (
    ("contingencia", DATA_DIR / "contingencia_demo.json"),
    ("explicacion", DATA_DIR / "explicacion_demo.json"),
    ("escala", DATA_DIR / "benchmark_escala.json"),
    ("auditoria_real", DATA_DIR / "real" / "auditoria_unam_fi.json"),
    ("moea", DATA_DIR / "benchmark_moea.json"),
    ("moea_estadistico", DATA_DIR / "benchmark_moea_31.json"),
    ("determinismo", DATA_DIR / "benchmark_determinismo.json"),
    ("puente_mexico", DATA_DIR / "real" / "puente_mexico.json"),
    ("semillas", DATA_DIR / "benchmark_semillas.json"),
)

OBJECTIVE_NAMES = (
    "huecos_alumno",
    "preferencias_docente",
    "traslados",
    "equidad_carga",
    "eficiencia_salas",
    "fragilidad",
)


def load_results(path: str | Path = RESULTS_PATH) -> dict[str, Any]:
    """Lee el archivo de resultados exportado por el pipeline."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_optional_json(path: str | Path) -> Any | None:
    """Lee un JSON opcional de data/; devuelve None si no existe o no es válido."""
    target = Path(path)
    if not target.exists():
        return None
    try:
        with target.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _match(key: str, candidates: tuple[str, ...]) -> bool:
    normalized = key.strip().lower().replace(" ", "_").replace("-", "_")
    return any(normalized == c.lower() for c in candidates)


def find_key(data: Any, candidates: tuple[str, ...], max_depth: int = 2) -> Any:
    """Busca una clave por alias hasta cierta profundidad, priorizando niveles cercanos."""
    if not isinstance(data, dict):
        return None
    for key, value in data.items():
        if _match(key, candidates) and value is not None:
            return value
    if max_depth <= 0:
        return None
    for value in data.values():
        if isinstance(value, dict):
            found = find_key(value, candidates, max_depth - 1)
            if found is not None:
                return found
    return None


def as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def as_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        for key in ("items", "values", "solutions", "meetings", "front", "rows", "reglas"):
            if key in value and isinstance(value[key], list):
                return value[key]
    return []


def normalize_results(raw: dict[str, Any]) -> dict[str, Any]:
    """Convierte un resultados.json (o resumen del pipeline) en una vista canónica."""
    raw = as_dict(raw)
    meta = as_dict(find_key(raw, ("meta", "metadata", "metadatos", "info")))
    data_summary = as_dict(
        find_key(raw, ("data_summary", "dataset", "datos", "resumen_datos", "instance", "instancia"))
    )
    ml_raw = find_key(raw, ("ml", "demand", "demanda", "ml_demand", "modelo_demanda"))
    ml = as_dict(ml_raw)
    metrics = as_dict(find_key(raw, ("metrics", "metricas", "optimization_metrics", "optimizer")))

    front_raw = find_key(raw, ("front", "frente", "pareto_front", "frente_pareto", "solutions"))
    front_items = as_list(front_raw)
    if not front_items and isinstance(front_raw, dict):
        front_items = as_list(
            find_key(front_raw, ("solutions", "schedules", "items", "pareto"))
        )
    front: list[dict[str, Any]] = []
    for idx, item in enumerate(front_items, start=1):
        if isinstance(item, (list, tuple)):
            entry = {"objective_vector": list(item)}
        elif isinstance(item, dict):
            entry = dict(item)
            inner = find_key(entry, ("objectives", "objetivos", "metrics", "values"))
            if isinstance(inner, dict) and "objective_vector" not in entry:
                entry["objective_vector"] = inner
        else:
            continue
        entry.setdefault("idx", entry.get("index", entry.get("id", idx)))
        front.append(entry)

    baseline_section = as_dict(
        find_key(raw, ("baseline_vs_best", "comparison", "comparativa", "antes_despues"))
    )
    baseline_raw = find_key(raw, ("baseline", "linea_base", "línea_base", "before", "antes"))
    best_raw = find_key(raw, ("best", "mejor", "best_solution", "mejor_solucion", "after", "despues"))
    baseline = _extract_solution_section(baseline_raw) or _extract_solution_section(
        baseline_section.get("baseline") or baseline_section.get("before")
    )
    best = _extract_solution_section(best_raw) or _extract_solution_section(
        baseline_section.get("best") or baseline_section.get("after")
    )

    rules_raw = find_key(raw, ("hard_rules", "reglas_duras", "reglas", "rules", "HARD_RULES"))
    hard_rules: dict[str, str] = {}
    if isinstance(rules_raw, dict):
        hard_rules = {str(k): str(v) for k, v in rules_raw.items()}
    elif isinstance(rules_raw, list):
        for item in rules_raw:
            if isinstance(item, dict):
                code = item.get("code") or item.get("rule") or item.get("id")
                desc = item.get("description") or item.get("desc") or item.get("text") or ""
                if code:
                    hard_rules[str(code)] = str(desc)

    meetings_raw = find_key(
        raw,
        (
            "best_meetings",
            "reuniones_mejor",
            "meetings",
            "reuniones",
            "best_schedule",
            "horario_mejor",
        ),
    )
    best_meetings = as_list(
        meetings_raw if not (isinstance(meetings_raw, dict) and "meetings" in meetings_raw)
        else meetings_raw["meetings"]
    )

    technique_map = find_key(
        raw,
        ("technique_map", "mapa_tecnicas", "decision_map", "mapa_decision", "techniques", "tecnicas"),
    )

    view = {
        "meta": meta,
        "data_summary": data_summary,
        "ml": ml,
        "metrics": metrics,
        "objective_names": list(OBJECTIVE_NAMES),
        "front": front,
        "baseline": baseline,
        "best": best,
        "hard_rules": hard_rules,
        "technique_map": technique_map,
        "best_meetings": [m for m in best_meetings if isinstance(m, dict)],
        "raw": raw,
    }
    for key, _ in OPTIONAL_SOURCES:
        value = raw.get(key) if key in raw else find_key(raw, (key,))
        if value is not None:
            view[key] = value
    return view


def _extract_solution_section(value: Any) -> dict[str, Any]:
    """Extrae validación y objetivos de una sección 'baseline' o 'best'."""
    if not isinstance(value, dict):
        return {}
    result: dict[str, Any] = {}
    validation = find_key(value, ("validation", "validacion", "report", "reporte", "validate"), 1)
    if isinstance(validation, dict):
        result["validation"] = validation
    elif "valid" in value or "violations" in value or "counts" in value:
        result["validation"] = value

    objectives = find_key(
        value, ("raw_objectives", "objetivos_crudos", "objectives", "objetivos", "scores"), 1
    )
    if isinstance(objectives, dict):
        result["raw_objectives"] = objectives
        result["objectives"] = objectives
    vector = find_key(value, ("objective_vector", "vector_objetivos", "vector"), 1)
    if isinstance(vector, (list, tuple)):
        result["objective_vector"] = list(vector)
    if "weighted_score" in value:
        result["weighted_score"] = value["weighted_score"]
    if "meetings" in value:
        result["meetings"] = value["meetings"]
    return result


def build_data_js(
    results_path: str | Path = RESULTS_PATH,
    output_path: str | Path = DATA_JS_PATH,
) -> Path:
    """Escribe window.HORARIOS_DATA = <json>; en UTF-8, con claves opcionales si existen."""
    data = load_results(results_path)
    for key, source in OPTIONAL_SOURCES:
        value = load_optional_json(source)
        if value is not None:
            data[key] = value
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f"window.HORARIOS_DATA = {payload};\n", encoding="utf-8")
    return target


def main() -> None:
    if not RESULTS_PATH.exists():
        raise SystemExit(f"No existe {RESULTS_PATH}; ejecuta python -m horarios_pareto.pipeline")
    written = build_data_js()
    included = [key for key, source in OPTIONAL_SOURCES if load_optional_json(source) is not None]
    print(f"Escrito {written} ({written.stat().st_size} bytes)")
    print("Claves opcionales incluidas: " + (", ".join(included) if included else "ninguna"))


if __name__ == "__main__":
    main()
