"""Demo interactiva en Streamlit del proyecto Horarios-Pareto."""

from __future__ import annotations

import html
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from horarios_pareto import domain, optimizer, pipeline
from horarios_pareto.build_site import (
    OBJECTIVE_NAMES,
    RESULTS_PATH,
    as_dict,
    as_list,
    find_key,
    load_results,
    normalize_results,
)

try:
    from horarios_pareto.validator import HARD_RULES
except ImportError:
    HARD_RULES = {}

try:
    from horarios_pareto import objectives as objectives_module
except ImportError:
    objectives_module = None

try:
    from horarios_pareto import contingencia as contingencia_module
except ImportError:
    contingencia_module = None

try:
    from horarios_pareto import explicador as explicador_module
except ImportError:
    explicador_module = None

SEED = 42
TIME_LIMIT = 25.0
CONTINGENCIA_TIME_LIMIT = 10.0
OBJ_LABELS = {
    "huecos_alumno": "Huecos alumno",
    "preferencias_docente": "Preferencias docente",
    "traslados": "Traslados",
    "equidad_carga": "Equidad de carga",
    "eficiencia_salas": "Eficiencia salas",
    "fragilidad": "Fragilidad",
}
PALETTE = ["#2dd4bf", "#f59e0b", "#60a5fa", "#a78bfa", "#fb7185", "#4ade80", "#fbbf24", "#38bdf8"]

# Alineado con pipeline._technique_map(): mismas etapas, técnicas y criterios de decisión.
TECHNIQUE_MAP_DEFAULT = [
    {
        "etapa": "Pronóstico de matrícula",
        "tecnica": "ML tabular (LightGBM con corte temporal)",
        "por_que": "Aprende patrones de demanda por semestre, área, turno y matrícula previa, y se compara contra una baseline honesta en el último periodo.",
        "cuando_no_usarla": "Si hay pocos periodos, la señal es ruida o el modelo no baja el error al menos un 2 % frente al último valor conocido; entonces se usa la baseline sin disfrazarla.",
    },
    {
        "etapa": "Construcción de un horario factible",
        "tecnica": "CP-SAT (programación por restricciones con OR-Tools)",
        "por_que": "Resuelve de una vez las decenas de reglas duras (aulas, docentes, laboratorios, turnos y eventos) y garantiza una semilla válida.",
        "cuando_no_usarla": "Si la instancia crece tanto que el solver agota el tiempo sin solución o las reglas cambian en cada corrida; ahí conviene descomponer o relajar restricciones.",
    },
    {
        "etapa": "Reparación y mejora local",
        "tecnica": "LNS (búsqueda de vecindarios grandes)",
        "por_que": "Desarma y reasigna grupos de sesiones manteniendo la factibilidad para mejorar objetivos sin romper ninguna regla dura.",
        "cuando_no_usarla": "Si no hay todavía un horario factible que reparar o revalidar cada movimiento cuesta más que la mejora obtenida.",
    },
    {
        "etapa": "Exploración de compromisos",
        "tecnica": "MOEA (NSGA-IIII / SMS-EMOA / MOEA/D)",
        "por_que": "Busca un frente de soluciones no dominadas para que el decisor elija entre menos huecos, menos traslados y más preferencias docentes.",
        "cuando_no_usarla": "Si solo importa un único objetivo o se necesita una respuesta inmediata; un método voraz o un solo CP-SAT resuelve más barato.",
    },
    {
        "etapa": "Surrogate de evaluación multiobjetivo (DL medido)",
        "tecnica": "DL: MLP medido y descartado frente a LightGBM (MAE reales en resultados.json)",
        "por_que": "Entrena sobre horarios candidatos sintéticos generados por el optimizador para estimar los 6 objetivos y compite contra LightGBM y la media en un corte de validación; si gana con margen, acelera el filtrado del MOEA.",
        "cuando_no_usarla": "Cuando no supera a LightGBM en el corte de validación (MAE reales en data/resultados.json) o no hay suficientes instancias etiquetadas; entonces se usa cómputo exacto y se documenta el resultado negativo.",
    },
    {
        "etapa": "Política secuencial de asignación",
        "tecnica": "RL (aprendizaje por refuerzo)",
        "por_que": "Aprendería a decidir asignación tras asignación con retroalimentación de restricciones y objetivos en entornos dinámicos.",
        "cuando_no_usarla": "Cuando las reglas son conocidas y estáticas y el espacio es discreto: requiere miles de episodios y no da garantías de factibilidad, a diferencia de CP-SAT.",
    },
    {
        "etapa": "Explicación y apoyo al decisor",
        "tecnica": "LLM (lenguaje natural, solo narración)",
        "por_que": "Traduce el frente de Pareto, las violaciones y los compromisos a español llano para que el usuario entienda los resultados.",
        "cuando_no_usarla": "Nunca para calcular horarios ni certificar factibilidad: puede inventar reglas o números. El código calcula y valida; el LLM solo narra.",
    },
]

STAGES = [
    "Instancia sintética · semilla 42",
    "Pronóstico de demanda (ML / baseline)",
    "CP-SAT · semilla factible",
    "LNS + NSGA-IIII/SMS-EMOA · Pareto front",
    "Validador · 0 violaciones",
    "Demo + auditoría",
]


@st.cache_data(show_spinner="Ejecutando el pipeline completo (semilla 42)...")
def cached_pipeline(seed: int, time_limit: float) -> Any:
    """Envuelve pipeline.run_pipeline con caché de Streamlit."""
    return pipeline.run_pipeline(seed=seed, time_limit=time_limit)


@st.cache_data(show_spinner="Reoptimizando con los nuevos pesos...")
def cached_optimize(weights_key: tuple[float, ...], seed: int, time_limit: float) -> Any:
    """Reoptimiza usando los pesos indicados, reutilizando el pipeline cacheado."""
    result = cached_pipeline(seed, time_limit)
    weights = dict(zip(OBJECTIVE_NAMES, weights_key))
    return optimizer.optimize(
        result.instance,
        forecast=result.demand.forecast,
        weights=weights,
        seed=seed,
        time_limit=time_limit,
    )


@st.cache_data(show_spinner="Resolviendo contingencia en vivo (CP-SAT)...")
def cached_contingencia(
    tipo: str,
    dia: int,
    bloque: int,
    objetivo_id: str,
    duracion: int,
    seed: int,
    time_limit: float,
) -> dict[str, Any]:
    """Repara la mejor solución ante un incidente y devuelve el resultado serializado."""
    if contingencia_module is None:
        return {"error": "módulo horarios_pareto.contingencia no disponible"}
    result = cached_pipeline(seed, time_limit)
    schedule = _best_schedule(result)
    if schedule is None:
        return {"error": "no hay solución factible sobre la que aplicar el incidente"}
    incidente = contingencia_module.Incidente(
        tipo=tipo,
        dia=int(dia),
        bloque=int(bloque),
        objetivo_id=str(objetivo_id),
        duracion=int(duracion),
        descripcion=f"{tipo} · día {dia}, bloque {bloque} · {objetivo_id or 'evento institucional'}",
    )
    repaired = contingencia_module.resolver_contingencia(
        result.instance,
        schedule,
        incidente,
        forecast=getattr(result.demand, "forecast", None),
        seed=seed,
        time_limit=CONTINGENCIA_TIME_LIMIT,
    )
    return _plain(repaired)


@st.cache_data(show_spinner="Generando explicación verificada...")
def cached_explicacion(results_json: str) -> dict[str, Any]:
    """Explica los resultados y propaga cualquier fallo de grounding sin mostrar un sello falso."""
    if explicador_module is None:
        return {
            "error": "módulo horarios_pareto.explicador no disponible",
            "grounding_verificado": False,
            "grounding_error": "módulo no disponible",
        }
    resultados = json.loads(results_json)
    grounding = False
    grounding_error = ""
    try:
        explicacion = explicador_module.explicar_resultados(resultados)
        payload = _plain(explicacion)
        valida_grounding = getattr(explicador_module, "valida_grounding", None)
        if not callable(valida_grounding):
            grounding_error = "valida_grounding no disponible en explicador.py"
        else:
            grounding = bool(valida_grounding(explicacion, resultados))
            if not grounding:
                grounding_error = "valida_grounding devolvió False"
    except Exception as exc:  # noqa: BLE001 - el fallo se propaga a la UI con fallback a plantilla
        grounding = False
        grounding_error = f"{type(exc).__name__}: {exc}"
        demo = _load_optional_json("explicacion_demo.json") or {}
        payload = dict(demo) if "parrafos" in demo else {"error": "no se pudo generar la explicación"}
        payload["provider"] = payload.get("provider") or "plantilla"
    if isinstance(payload, dict):
        payload["grounding_verificado"] = grounding
        payload["grounding_error"] = grounding_error
    return payload


def _plain(value: Any) -> Any:
    """Serializa dataclasses y contenedores a tipos nativos de JSON."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_plain(v) for v in value]
    if hasattr(value, "to_dict"):
        return _plain(value.to_dict())
    if hasattr(value, "__dict__"):
        return {str(k): _plain(v) for k, v in vars(value).items() if not k.startswith("_")}
    return str(value)


def _load_optional_json(filename: str) -> dict[str, Any] | None:
    """Carga un JSON opcional de data/ si existe y es legible."""
    path = ROOT / "data" / filename
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _best_schedule(result: Any) -> Any | None:
    """Devuelve la mejor solución del frente según weighted_score."""
    front = getattr(getattr(result, "optimization", None), "front", None) or []
    if not front:
        return None
    scored = [s for s in front if "weighted_score" in (getattr(s, "meta", None) or {})]
    if scored:
        return min(scored, key=lambda s: _to_float((s.meta or {}).get("weighted_score")))
    return front[0]


def _serialize_meeting(meeting: Any, instance: Any) -> dict[str, Any]:
    """Convierte un Meeting en diccionario enriquecido con nombres legibles."""
    room = instance.room_map().get(meeting.room_id)
    professor = instance.professor_map().get(meeting.professor_id)
    group = instance.group_map().get(meeting.group_id)
    course = instance.course_map().get(group.course_id) if group else None
    times = instance.block_times.get(meeting.block, domain.BLOCK_TIMES.get(meeting.block, ("", "")))
    end_times = instance.block_times.get(
        meeting.end_block, domain.BLOCK_TIMES.get(meeting.end_block, ("", ""))
    )
    return {
        "session_id": meeting.session_id,
        "group_id": meeting.group_id,
        "professor_id": meeting.professor_id,
        "room_id": meeting.room_id,
        "day": meeting.day,
        "day_name": instance.days[meeting.day] if meeting.day < len(instance.days) else str(meeting.day),
        "block": meeting.block,
        "duration": meeting.duration,
        "start": times[0],
        "end": end_times[1],
        "turno": group.turno if group else "",
        "course_id": course.id if course else "",
        "course_name": course.name if course else "",
        "subject": course.name if course else (course.id if course else meeting.group_id),
        "group_name": group.id if group else meeting.group_id,
        "professor_name": professor.name if professor else meeting.professor_id,
        "room_name": room.name if room else meeting.room_id,
        "building": room.building if room else "",
    }


def _objective_vector(entry: dict[str, Any]) -> list[float]:
    """Devuelve vector normalizado de 6 objetivos, rellenando con 0 si falta."""
    vector = entry.get("objective_vector")
    if isinstance(vector, dict):
        return [_to_float(vector.get(name, 0.0)) for name in OBJECTIVE_NAMES]
    if isinstance(vector, (list, tuple)) and len(vector) >= len(OBJECTIVE_NAMES):
        return [_to_float(v) for v in vector[: len(OBJECTIVE_NAMES)]]
    raw = entry.get("raw_objectives") or entry.get("objectives") or {}
    if isinstance(raw, dict):
        return [_to_float(raw.get(name, 0.0)) for name in OBJECTIVE_NAMES]
    return [0.0] * len(OBJECTIVE_NAMES)


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _view_from_pipeline(result: Any) -> dict[str, Any]:
    """Construye la vista canónica a partir de un PipelineResult en vivo."""
    instance = result.instance
    optimization = result.optimization
    demand = result.demand
    summary = getattr(result, "summary", None)
    summary_dict = (
        summary.to_dict()
        if hasattr(summary, "to_dict")
        else (dict(summary) if isinstance(summary, dict) else {})
    )
    front: list[dict[str, Any]] = []
    for idx, schedule in enumerate(optimization.front, start=1):
        meta = getattr(schedule, "meta", {}) or {}
        raw_objectives = meta.get("raw_objectives") or {}
        front.append(
            {
                "idx": idx,
                "strategy": meta.get("strategy") or getattr(schedule, "strategy", "") or f"Frente #{idx}",
                "weighted_score": _to_float(meta.get("weighted_score")),
                "objective_vector": meta.get("objective_vector") or [],
                "raw_objectives": raw_objectives,
                "evaluations": meta.get("evaluations", 0),
                "meetings": [_serialize_meeting(m, instance) for m in schedule.meetings.values()],
            }
        )
    best_schedule = None
    if front and optimization.front:
        scored = [s for s in optimization.front if "weighted_score" in (s.meta or {})]
        best_schedule = min(scored, key=lambda s: _to_float(s.meta["weighted_score"])) if scored else optimization.front[0]

    baseline_validation = result.baseline_report.to_dict()
    best_validation = result.best_report.to_dict()

    baseline_raw: dict[str, Any] = {}
    baseline_section = as_dict(find_key(summary_dict, ("baseline", "linea_base", "before")))
    for candidate in (baseline_section.get("raw_objectives"), baseline_section.get("objectives")):
        if isinstance(candidate, dict) and candidate:
            baseline_raw = candidate
            break
    if not baseline_raw and objectives_module is not None:
        try:
            from horarios_pareto.domain import Schedule

            baseline_sched = Schedule(instance.id, dict(instance.baseline))
            baseline_raw = objectives_module.evaluate(instance, baseline_sched, demand.forecast)
        except (AttributeError, KeyError, TypeError, ValueError):
            baseline_raw = {}

    best_raw = {}
    if best_schedule is not None:
        best_raw = (best_schedule.meta or {}).get("raw_objectives") or {}
    if not best_raw:
        best_section = as_dict(find_key(summary_dict, ("best", "mejor", "after")))
        best_raw = as_dict(find_key(best_section, ("raw_objectives", "objectives", "objetivos")))

    metrics = dict(as_dict(optimization.metrics))
    metrics.setdefault("runtime_s", _to_float(getattr(optimization, "runtime_s", 0.0)))
    metrics.setdefault("validated", bool(getattr(optimization, "validated", False)))

    ml = {
        "mae_model": getattr(demand, "mae_model", None),
        "mae_baseline": getattr(demand, "mae_baseline", None),
        "uses_model": getattr(demand, "uses_model", None),
        "note": getattr(demand, "note", ""),
        "split_info": getattr(demand, "split_info", ""),
        "feature_importance": getattr(demand, "feature_importance", []),
    }
    data_summary = {
        "groups": len(instance.groups),
        "professors": len(instance.professors),
        "rooms": len(instance.rooms),
        "students": len(instance.students),
        "sessions": sum(len(g.sessions) for g in instance.groups),
        "historical_records": len(instance.historical),
        "events": len(instance.events),
        "seed": instance.seed,
    }
    dl_obj = getattr(result, "dl", None)
    export_dict = result.to_dict() if hasattr(result, "to_dict") else {}
    dl = dl_obj.to_dict() if hasattr(dl_obj, "to_dict") else (
        as_dict(find_key(summary_dict, ("dl", "surrogate"))) or as_dict(find_key(export_dict, ("dl",)))
    )
    technique_map = find_key(summary_dict, ("technique_map", "mapa_tecnicas", "decision_map"))
    return {
        "meta": {"instance_id": instance.id, "seed": instance.seed, "source": "pipeline en vivo"},
        "data_summary": data_summary,
        "ml": ml,
        "dl": dl,
        "metrics": metrics,
        "objective_names": list(OBJECTIVE_NAMES),
        "front": front,
        "baseline": {"validation": baseline_validation, "raw_objectives": baseline_raw, "objectives": baseline_raw},
        "best": {"validation": best_validation, "raw_objectives": best_raw, "objectives": best_raw},
        "hard_rules": dict(HARD_RULES),
        "technique_map": technique_map if technique_map is not None else TECHNIQUE_MAP_DEFAULT,
        "best_meetings": [_serialize_meeting(m, instance) for m in (best_schedule.meetings.values() if best_schedule else instance.baseline.values())],
        "raw": summary_dict,
        "export": result.to_dict() if hasattr(result, "to_dict") else summary_dict,
    }


def _validation_of(view: dict[str, Any], key: str) -> dict[str, Any]:
    section = as_dict(view.get(key))
    validation = dict(as_dict(section.get("validation")) or section)
    if "violations" not in validation:
        raw_view = as_dict(view.get("raw"))
        report = as_dict(view.get(f"{key}_report")) or as_dict(raw_view.get(f"{key}_report"))
        if isinstance(report.get("violations"), list):
            validation["violations"] = report["violations"]
        else:
            alias = "baseline_violations" if key == "baseline" else "best_violations"
            for source in (view, raw_view):
                if isinstance(source.get(alias), list):
                    validation["violations"] = source[alias]
                    break
    return validation


def _violation_count(validation: dict[str, Any]) -> int:
    if "total_violations" in validation:
        return int(_to_float(validation["total_violations"]))
    violations = validation.get("violations")
    return len(violations) if isinstance(violations, list) else 0


def _counts_of(validation: dict[str, Any]) -> dict[str, int]:
    counts = validation.get("counts")
    if isinstance(counts, dict):
        return {str(k): int(_to_float(v)) for k, v in counts.items()}
    result: dict[str, int] = {}
    for violation in validation.get("violations", []) or []:
        if isinstance(violation, dict) and violation.get("rule"):
            code = str(violation["rule"])
            result[code] = result.get(code, 0) + 1
    return result


def _objectives_of(view: dict[str, Any], key: str) -> dict[str, float]:
    section = as_dict(view.get(key))
    raw = section.get("raw_objectives") or section.get("objectives")
    if not isinstance(raw, dict):
        raw = {}
    return {name: _to_float(raw.get(name, 0.0)) for name in OBJECTIVE_NAMES}


def _effective_meetings(meeting: dict[str, Any]) -> list[int]:
    duration = max(1, int(_to_float(meeting.get("duration", 1))))
    return list(range(int(_to_float(meeting.get("block", 0))), int(_to_float(meeting.get("block", 0))) + duration))


def _normalize_meeting(raw: dict[str, Any], days: tuple[str, ...] = domain.DAYS) -> dict[str, Any]:
    """Completa campos derivados de una reunión proveniente del JSON o del pipeline."""
    entry = dict(raw)
    day = int(_to_float(entry.get("day", 0)))
    block = int(_to_float(entry.get("block", 0)))
    duration = max(1, int(_to_float(entry.get("duration", 1))))
    entry["day"] = day
    entry["block"] = block
    entry["duration"] = duration
    entry["day_name"] = entry.get("day_name") or (days[day] if 0 <= day < len(days) else str(day))
    times = domain.BLOCK_TIMES.get(block, ("", ""))
    end_times = domain.BLOCK_TIMES.get(block + duration - 1, ("", ""))
    entry["start"] = entry.get("start") or times[0]
    entry["end"] = entry.get("end") or end_times[1]
    course_name = entry.get("course_name") or entry.get("subject")
    if not course_name:
        course_name = entry.get("course_id") or entry.get("group_id") or "Sesión"
    entry["subject"] = course_name
    entry["turno"] = entry.get("turno") or ("M" if block <= 3 else "V")
    entry["room_name"] = entry.get("room_name") or entry.get("room_id") or ""
    entry["building"] = entry.get("building") or ""
    entry["professor_name"] = entry.get("professor_name") or entry.get("professor_id") or ""
    entry["group_name"] = entry.get("group_name") or entry.get("group_id") or ""
    return entry


def _csv_safe_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Escapa celdas de texto que podrían interpretarse como fórmula al abrir el CSV."""
    safe = frame.copy()
    for column in safe.columns:
        if pd.api.types.is_object_dtype(safe[column]) or pd.api.types.is_string_dtype(safe[column]):
            safe[column] = safe[column].map(
                lambda value: "'" + value
                if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@"))
                else value
            )
    return safe


def _subject_color(subject: str) -> str:
    index = sum(ord(ch) for ch in str(subject)) % len(PALETTE)
    return PALETTE[index]


def _badge(text: str, background: str = "#1e293b", color: str = "#e2e8f0") -> str:
    return (
        f'<span style="display:inline-block;padding:0.3rem 0.75rem;border-radius:999px;'
        f'background:{background};color:{color};font-size:0.85rem;font-weight:600;'
        f'border:1px solid rgba(148,163,184,0.25);margin:0.15rem 0.25rem 0.15rem 0;">'
        f"{html.escape(text)}</span>"
    )


def _inject_css() -> None:
    st.markdown(
        """
<style>
.stApp {background: #0b1220; color: #e2e8f0;}
h1, h2, h3 {color: #f1f5f9; letter-spacing: -0.02em;}
.stMetric {background: #131f33; border: 1px solid #24344d; border-radius: 14px; padding: 0.8rem 1rem;}
div[data-testid="stTabs"] button {font-weight: 600;}
.hp-badge {display:inline-block;padding:0.3rem 0.8rem;border-radius:999px;background:#132a2e;
  color:#5eead4;border:1px solid #1e4b4f;font-size:0.85rem;font-weight:600;}
.hp-card {background:#111c2e;border:1px solid #24344d;border-radius:14px;padding:1rem 1.2rem;margin:0.5rem 0;}
.hp-stage {display:inline-block;background:#162438;border:1px solid #2b3f5c;border-radius:10px;
  padding:0.45rem 0.75rem;margin:0.2rem 0.15rem;font-size:0.85rem;color:#cbd5e1;}
.hp-arrow {color:#f59e0b;font-weight:700;margin:0 0.2rem;}
.block-container {padding-top: 1.8rem; max-width: 1500px;}
</style>
""",
        unsafe_allow_html=True,
    )


def _render_weekly_grid(meetings: list[dict[str, Any]], view: dict[str, Any]) -> tuple[Any, Any]:
    """Dibuja la rejilla Lun–Vie × bloques 0..8 con Plotly y devuelve selección y mapa de celdas."""
    days = list(domain.DAYS)
    blocks = list(domain.ALL_BLOCKS)
    cell_map: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for meeting in meetings:
        for block in _effective_meetings(meeting):
            cell_map.setdefault((meeting["day_name"], block), []).append(meeting)

    z: list[list[int]] = []
    text: list[list[str]] = []
    custom: list[list[str]] = []
    hover: list[list[str]] = []
    for block in blocks:
        z_row, t_row, c_row, h_row = [], [], [], []
        for day in days:
            items = cell_map.get((day, block), [])
            if block == domain.LUNCH_BLOCK:
                z_row.append(2)
                t_row.append("COMIDA / LIMPIEZA")
                c_row.append("")
                h_row.append("Bloque 4 · comida y limpieza (sin clases)")
            elif items:
                first = items[0]
                label = f"{first['subject'][:22]} · {first['room_name'][:10]}"
                if len(items) > 1:
                    label = f"{len(items)} sesiones"
                z_row.append(0 if block in domain.MORNING_BLOCKS else 1)
                t_row.append(label)
                c_row.append(" || ".join(
                    f"{m['group_name']} | {m['subject']} | {m['professor_name']} | {m['room_name']} | {m['building']} | {m['start']}-{m['end']}"
                    for m in items
                ))
                h_row.append("<br>".join(
                    f"<b>{html.escape(str(m['subject']))}</b> · {html.escape(str(m['group_name']))}<br>"
                    f"Docente: {html.escape(str(m['professor_name']))} · Aula: {html.escape(str(m['room_name']))}<br>"
                    f"Edificio: {html.escape(str(m['building']))} · {m['start']}–{m['end']}"
                    for m in items
                ))
            else:
                z_row.append(0 if block in domain.MORNING_BLOCKS else 3)
                t_row.append("")
                c_row.append("")
                h_row.append("Sin sesión")
        z.append(z_row)
        text.append(t_row)
        custom.append(c_row)
        hover.append(h_row)

    y_labels = [f"B{b} · {domain.BLOCK_TIMES[b][0]}–{domain.BLOCK_TIMES[b][1]}" for b in blocks]
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=days,
            y=y_labels,
            text=text,
            texttemplate="%{text}",
            textfont={"size": 9, "color": "#f8fafc"},
            customdata=custom,
            hovertext=hover,
            hoverinfo="text",
            showscale=False,
            xgap=3,
            ygap=3,
            colorscale=[
                [0.0, "#123a4a"],
                [0.25, "#123a4a"],
                [0.25, "#2a2447"],
                [0.5, "#2a2447"],
                [0.5, "#4a3415"],
                [0.75, "#4a3415"],
                [0.75, "#111d2e"],
                [1.0, "#111d2e"],
            ],
            zmin=0,
            zmax=3,
        )
    )
    fig.update_layout(
        plot_bgcolor="#0b1220",
        paper_bgcolor="#0b1220",
        font={"color": "#e2e8f0", "family": "system-ui, sans-serif"},
        margin={"l": 10, "r": 10, "t": 10, "b": 10},
        height=520,
        yaxis={"autorange": "reversed", "title": "Bloque · horario"},
        xaxis={"title": "Día"},
    )
    try:
        selection = st.plotly_chart(
            fig, on_select="rerun", selection_mode="points", width="stretch"
        )
    except TypeError:
        selection = st.plotly_chart(fig, width="stretch")
    return selection, cell_map


def _show_tab_resumen(view: dict[str, Any]) -> None:
    summary = as_dict(view.get("data_summary"))
    st.markdown(
        "### El problema, en lenguaje llano\n"
        "Una preparatoria de **dos turnos** (matutino y vespertino) debe asignar cada sesión de cada grupo "
        "a un día (Lunes a Viernes), un bloque horario y un aula, sin violar reglas innegociables: "
        "que no se traslapen docentes, grupos ni salas, que el aula tenga aforo y equipo suficiente, "
        "que los laboratorios se respeten en bloques contiguos, que nadie salte de edificio entre bloques "
        "seguidos y que los eventos institucionales se respeten. El bloque 4 se reserva para comida y limpieza.\n\n"
        "El punto difícil es que **no existe un único horario óptimo**: bajar los huecos de los alumnos "
        "puede empeorar la preferencia de los docentes o la eficiencia de las aulas. Por eso se construye "
        "un **frente de Pareto** de alternativas válidas y se audita cada una contra las reglas duras."
    )
    badges = "".join(
        _badge(f"{key}: {value}")
        for key, value in list(summary.items())[:8]
        if isinstance(value, (int, float, str))
    )
    if badges:
        st.markdown(badges, unsafe_allow_html=True)

    st.markdown("#### Antes vs después: objetivos crudos y violaciones")
    before_obj = _objectives_of(view, "baseline")
    after_obj = _objectives_of(view, "best")
    before_val = _validation_of(view, "baseline")
    after_val = _validation_of(view, "best")
    before_viol = _violation_count(before_val)
    after_viol = _violation_count(after_val)

    rows = []
    for name in OBJECTIVE_NAMES:
        b, a = before_obj[name], after_obj[name]
        delta = a - b
        pct = (delta / b * 100) if b else 0.0
        rows.append(
            {
                "Objetivo (minimizar)": OBJ_LABELS[name],
                "Línea base artesanal": round(b, 3),
                "Mejor solución": round(a, 3),
                "Cambio": round(delta, 3),
                "Cambio %": round(pct, 1),
            }
        )
    rows.append(
        {
            "Objetivo (minimizar)": "Violaciones de reglas duras",
            "Línea base artesanal": before_viol,
            "Mejor solución": after_viol,
            "Cambio": after_viol - before_viol,
            "Cambio %": round((after_viol - before_viol) / before_viol * 100, 1) if before_viol else 0.0,
        }
    )
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(
            f"**Línea base simulada:** horario artesanal *greedy first-fit* sin validar · "
            f"**{before_viol}** violaciones · válido: `{before_val.get('valid', False)}`"
        )
    with col_b:
        st.markdown(
            f"**Solución entregada:** verificada por el validador · "
            f"**{after_viol}** violaciones · válido: `{after_val.get('valid', False)}`"
        )

    st.markdown("#### Tarjeta de ML de demanda")
    ml = as_dict(view.get("ml"))
    uses_model = ml.get("uses_model")
    mae_model = ml.get("mae_model")
    mae_baseline = ml.get("mae_baseline")
    if uses_model is True:
        state = "✅ Se usa el modelo"
        reason = (
            "El modelo supera al baseline en el corte temporal y su pronóstico alimenta el chequeo de aforo."
        )
    elif uses_model is False:
        state = "⚠️ Fallback al baseline"
        reason = (
            "El modelo **no bajó el MAE** frente al baseline; se descarta y se usa el pronóstico baseline "
            "para no introducir ruido en la validación."
        )
    else:
        state = "ℹ️ Sin señal de ML"
        reason = "No hay resultados de ML disponibles en esta ejecución."
    st.markdown(
        f'<div class="hp-card"><b>{html.escape(state)}</b><br>'
        f"MAE modelo: <b>{html.escape(str(mae_model if mae_model is not None else 'n/d'))}</b> · "
        f"MAE baseline: <b>{html.escape(str(mae_baseline if mae_baseline is not None else 'n/d'))}</b><br>"
        f"{html.escape(reason)}<br>"
        f'<span style="color:#94a3b8;font-size:0.85rem;">{html.escape(str(ml.get("split_info") or ""))}</span><br>'
        f'<span style="color:#94a3b8;font-size:0.85rem;">{html.escape(str(ml.get("note") or ""))}</span></div>',
        unsafe_allow_html=True,
    )
    importance = ml.get("feature_importance")
    if isinstance(importance, (list, tuple)) and importance:
        pairs = [
            (str(item[0]), _to_float(item[1]))
            for item in importance
            if isinstance(item, (list, tuple)) and len(item) >= 2
        ]
        if pairs:
            st.bar_chart(pd.DataFrame(pairs, columns=["Variable", "Importancia"]).set_index("Variable"))

    st.markdown("#### Tarjeta de DL: surrogate evaluado sobre horarios candidatos sintéticos generados por el optimizador")
    dl = as_dict(view.get("dl"))
    if dl:
        state = "Se adopta el MLP" if dl.get("uses_dl") else "MLP descartado frente a LightGBM"
        st.markdown(
            f'<div class="hp-card"><b>{html.escape(state)}</b><br>'
            f"MAE media: <b>{html.escape(str(dl.get('mae_baseline', 'n/d')))}</b> · "
            f"LightGBM: <b>{html.escape(str(dl.get('mae_lgbm', 'n/d')))}</b> · "
            f"MLP: <b>{html.escape(str(dl.get('mae_dl', 'n/d')))}</b> · "
            f"R²: <b>{html.escape(str(dl.get('r2_dl', 'n/d')))}</b><br>"
            f"{html.escape(str(dl.get('note') or ''))}<br>"
            f'<span style="color:#94a3b8;font-size:0.85rem;">'
            f"{html.escape(str(dl.get('backend', '')))} · {html.escape(str(dl.get('split_info', '')))} · "
            f"{html.escape(str(dl.get('n_samples', 0)))} horarios candidatos · "
            f"{html.escape(str(dl.get('epochs', 0)))} épocas</span></div>",
            unsafe_allow_html=True,
        )
        curve = dl.get("val_loss_curve")
        if isinstance(curve, list) and len(curve) > 1:
            st.line_chart(pd.DataFrame({"Pérdida validación (MSE)": curve}), height=180)
    else:
        st.info("Sin medición de DL en esta ejecución.")


def _solution_meetings(view: dict[str, Any], sol: dict[str, Any]) -> list[dict[str, Any]]:
    meetings = sol.get("meetings") or (view.get("best_meetings") if sol is view.get("best") else []) or view.get("best_meetings") or []
    return [_normalize_meeting(m) for m in meetings if isinstance(m, dict)]


def _render_schedule_compare(view: dict[str, Any], a: dict[str, Any], b: dict[str, Any], label_a: str, label_b: str) -> None:
    ma = _solution_meetings(view, a)
    mb = _solution_meetings(view, b)
    if not ma or not mb:
        st.info("Selecciona soluciones con horario disponible para comparar (la demo usa la mejor solución exportada).")
        return
    def key(m):
        return (m.get("group_name"), m.get("subject"), m.get("day"), m.get("block"), m.get("room_name"), m.get("professor_name"))
    sa, sb = {key(m) for m in ma}, {key(m) for m in mb}
    same = len(sa & sb)
    moved = len(sa - sb)
    c1,c2,c3 = st.columns(3)
    c1.metric("Sesiones iguales", str(same))
    c2.metric("Sesiones diferentes (A)", str(moved))
    c3.metric("Total sesiones", str(max(len(ma),len(mb))))
    ca, cb = st.columns(2)
    with ca:
        st.markdown(f"**{label_a}**")
        _render_weekly_grid(ma, view)
    with cb:
        st.markdown(f"**{label_b}**")
        _render_weekly_grid(mb, view)


def _show_tab_cargar_ejecutar(view: dict[str, Any]) -> None:
    st.markdown("### Cargar datos y ejecutar")
    st.caption("Load a dataset (JSON), set parameters, run the pipeline, and inspect the resulting schedule. Runs locally; no data leaves your machine.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 1) Dataset template")
        st.write("Use the school template (full instance) or the kit examples (hospital/exams). Fill groups, teachers, rooms, availability/preferences, then upload.")
        # template download
        tmpl_path = ROOT / "horarios_pareto" / "kit" / "ejemplos" / "plantilla_horario_escolar.json"
        if not tmpl_path.exists():
            try:
                from horarios_pareto import generator as _gen
                from horarios_pareto import io as _io
                _io.save_instance(_gen.generate_instance(42), tmpl_path)
            except (OSError, ValueError, TypeError):
                pass  # template is optional convenience
        if tmpl_path.exists():
            st.download_button("Download school template (JSON)", data=tmpl_path.read_bytes(), file_name="plantilla_horario_escolar.json", mime="application/json")
        ex_dir = ROOT / "horarios_pareto" / "kit" / "ejemplos"
        examples = sorted(ex_dir.glob("*.json")) if ex_dir.exists() else []
        ex_name = st.selectbox("Example dataset", options=["(none)"] + [p.name for p in examples])
        if ex_name != "(none)":
            ex_path = ex_dir / ex_name
            st.download_button("Download selected example", data=ex_path.read_bytes(), file_name=ex_name, mime="application/json")
            with st.expander("Preview example"):
                st.code(ex_path.read_text(encoding="utf-8")[:6000], language="json")

    with c2:
        st.markdown("#### 2) Run")
        up = st.file_uploader("Upload dataset JSON (school instance or kit config)", type=["json"])
        seed = int(st.number_input("Seed", min_value=0, max_value=999999, value=42, step=1))
        time_limit = float(st.slider("Time limit (seconds)", 5, 120, 30))
        run_btn = st.button("Run pipeline", type="primary")
        st.caption("Tip: start with the template, change groups/rooms/teachers/preferences, then run. The result is validated (0 hard-rule violations required).")

    if run_btn:
        if up is None:
            st.error("Upload a JSON dataset first (or download the template).")
            return
        try:
            payload = json.loads(up.getvalue().decode("utf-8"))
        except Exception as e:  # noqa: BLE001 - show parse error
            st.error(f"Invalid JSON: {e}")
            return
        prog = st.progress(0, text="Starting...")
        status = st.status("Running pipeline...", expanded=True)
        try:
            prog.progress(10, text="Loading dataset...")
            # detect kit config vs instance
            is_kit = isinstance(payload, dict) and "resources" in payload and "tasks" in payload
            if is_kit:
                status.write("Detected kit config (generic domain). Running kit solver...")
                prog.progress(25, text="Solving kit config...")
                from horarios_pareto.kit.cli import _resolver as _kit_resolver
                res_payload, inst, best = _kit_resolver(payload, out_path=None, time_limit=time_limit, seed=seed)
                prog.progress(85, text="Building view...")
                # Build a minimal view from kit result
                view2 = dict(view)
                view2["meta"] = {"instance_id": inst.id, "seed": seed, "source": "uploaded kit run"}
                view2["export"] = res_payload
                view2["best_meetings"] = [
                    {"group_name": m.get("group_name", m.get("group_id")), "professor_name": m.get("professor_name", m.get("professor_id")),
                     "room_name": m.get("room_name", m.get("room_id")), "day": m.get("day"), "block": m.get("block"), "duration": m.get("duration",1),
                     "subject": m.get("subject", m.get("course_id")), "course_id": m.get("course_id")}
                    for m in res_payload.get("assignments", [])
                ]
                st.session_state["live_view"] = view2
                prog.progress(100, text="Done")
                status.update(label="Run complete (kit)", state="complete", expanded=False)
                st.success(f"Done. Valid={res_payload.get('validation',{}).get('valid')} violations={res_payload.get('validation',{}).get('total_violations')}.")
                st.json({k: res_payload.get(k) for k in ["domain","validation","objective_vector","resumen"] if k in res_payload})
            else:
                status.write("Detected school instance. Loading instance...")
                import os

                # write temp then load to reuse validation
                import tempfile

                from horarios_pareto.io import load_instance as _load_instance
                fd, tmp = tempfile.mkstemp(suffix=".json")
                os.close(fd)
                Path(tmp).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                try:
                    inst = _load_instance(tmp)
                finally:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                prog.progress(25, text="Running CP-SAT + LNS + NSGA-IIII/SMS-EMOA...")
                status.write("Running optimizer (this may take the selected time limit)...")
                from horarios_pareto import pipeline as _pipeline
                result = _pipeline.run_pipeline(seed=seed, time_limit=time_limit, instance=inst)
                prog.progress(85, text="Preparing results...")
                view2 = _view_from_pipeline(result)
                st.session_state["live_view"] = view2
                prog.progress(100, text="Done")
                status.update(label="Run complete", state="complete", expanded=False)
                best = view2.get("best",{}).get("validation",{})
                st.success(f"Done. {best.get('hard_checked',0)} hard rules checked, {best.get('total_violations',0)} violations. Front size: {len(view2.get('front') or [])}.")
                _show_improvement(view2)
        except Exception as e:  # noqa: BLE001 - UI boundary: show run failure
            prog.progress(100, text="Failed")
            status.update(label="Run failed", state="error", expanded=True)
            st.error(f"Run failed: {type(e).__name__}: {e}")

    if st.session_state.get("live_view"):
        st.info("A live run result is loaded in this session. The tabs below will show it.")
        if st.button("Clear live result"):
            st.session_state.pop("live_view", None)
            st.rerun()


def _show_improvement(view: dict[str, Any]) -> None:
    baseline = _validation_of(view, "baseline")
    best = _validation_of(view, "best")
    before = _violation_count(baseline)
    after = _violation_count(best)
    base_obj = _objectives_of(view, "baseline")
    best_obj = _objectives_of(view, "best")
    rows = []
    for name in OBJECTIVE_NAMES:
        b = float(base_obj.get(name, 0.0))
        a = float(best_obj.get(name, 0.0))
        delta = a - b
        pct = ((b - a) / b * 100.0) if b else 0.0
        rows.append({"Objective": OBJ_LABELS[name], "Baseline": round(b,4), "Best": round(a,4), "Delta (lower=better)": round(delta,4), "Improvement %": round(pct,2)})
    st.markdown("#### How much it improved")
    c1,c2,c3 = st.columns(3)
    c1.metric("Hard-rule violations", f"{after}", delta=f"{after-before}")
    c2.metric("Sessions placed", str(sum(1 for m in (view.get('best_meetings') or []) if isinstance(m,dict))))
    c3.metric("Pareto options", str(len(view.get('front') or [])))
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def _show_tab_horario(view: dict[str, Any]) -> None:
    front = view.get("front") or []
    if not front:
        st.info("No hay soluciones en el frente de Pareto para mostrar.")
        return

    def _front_label(entry: dict[str, Any]) -> str:
        return f"#{entry.get('idx', '?')} · {entry.get('strategy', 'frente')} · score {_to_float(entry.get('weighted_score')):.4f}"

    idx_default = int(view.get("selected_front_idx", 0))
    idx_default = max(0, min(idx_default, len(front)-1))
    chosen = st.selectbox(
        "Solución del frente de Pareto",
        options=list(range(len(front))),
        index=idx_default,
        format_func=lambda i: _front_label(front[i]),
        key="horario_solution",
    )
    view["selected_front_idx"] = chosen
    compare = st.toggle("Comparar con otra solución", value=False)
    other = chosen
    if compare:
        other = st.selectbox("Comparar contra", options=list(range(len(front))), index=0 if chosen!=0 else min(1,len(front)-1), format_func=lambda i: _front_label(front[i]), key="horario_compare")
        st.caption("Comparación lado a lado (misma rejilla/semana). Útil para ver el trade-off como solución concreta.")
        _render_schedule_compare(view, front[chosen], front[other], _front_label(front[chosen]), _front_label(front[other]))
        st.divider()
    all_meetings = _solution_meetings(view, front[chosen])
    if not all_meetings:
        st.info("Esta solución no incluye detalle de reuniones. Selecciona otra o ejecuta el pipeline en vivo.")
        return

    turns = sorted({m["turno"] for m in all_meetings if m["turno"]})
    professors = sorted({m["professor_name"] for m in all_meetings if m["professor_name"]})
    buildings = sorted({m["building"] for m in all_meetings if m["building"]})
    rooms = sorted({m["room_name"] for m in all_meetings if m["room_name"]})

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        turn_filter = st.selectbox("Turno", ["Todos"] + turns)
    with col2:
        prof_filter = st.selectbox("Docente", ["Todos"] + professors)
    with col3:
        build_filter = st.selectbox("Edificio", ["Todos"] + buildings)
    with col4:
        room_filter = st.selectbox("Aula", ["Todas"] + rooms)

    filtered = [
        m
        for m in all_meetings
        if (turn_filter == "Todos" or m["turno"] == turn_filter)
        and (prof_filter == "Todos" or m["professor_name"] == prof_filter)
        and (build_filter == "Todos" or m["building"] == build_filter)
        and (room_filter == "Todas" or m["room_name"] == room_filter)
    ]
    st.caption(
        f"Lun–Vie × bloques 0..8 · matutino 0–3 · bloque 4 comida/limpieza · vespertino 5–8 · "
        f"{len(filtered)} de {len(all_meetings)} sesiones visibles"
    )
    selection, cell_map = _render_weekly_grid(filtered, view)
    try:
        points = selection.selection.points
    except (AttributeError, TypeError):
        points = (selection.get("selection", {}).get("points", []) if isinstance(selection, dict) else [])
    if points:
        point = points[0]
        day = point.get("x")
        y = str(point.get("y", ""))
        block = int(y.split("·")[0].replace("B", "").strip()) if y.startswith("B") and "·" in y else None
        items = cell_map.get((day, block), []) if block is not None else []
        if items:
            st.markdown("#### Detalle de la celda seleccionada")
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Día": m["day_name"],
                            "Bloque": m["block"],
                            "Horario": f"{m['start']}–{m['end']}",
                            "Grupo": m["group_name"],
                            "Materia": m["subject"],
                            "Docente": m["professor_name"],
                            "Aula": m["room_name"],
                            "Edificio": m["building"],
                        }
                        for m in items
                    ]
                ),
                width="stretch",
                hide_index=True,
            )

    st.markdown("#### Tabla de reuniones y descarga")
    table = pd.DataFrame(
        [
            {
                "Día": m["day_name"],
                "Bloque": m["block"],
                "Horario": f"{m['start']}–{m['end']}",
                "Turno": m["turno"],
                "Grupo": m["group_name"],
                "Materia": m["subject"],
                "Docente": m["professor_name"],
                "Aula": m["room_name"],
                "Edificio": m["building"],
            }
            for m in filtered
        ]
    )
    st.dataframe(table, width="stretch", hide_index=True)
    st.download_button(
        "Descargar reuniones (CSV)",
        data=_csv_safe_frame(table).to_csv(index=False).encode("utf-8-sig"),
        file_name="horario_semanal.csv",
        mime="text/csv",
    )


def _pareto_scatter(front: list[dict[str, Any]], x_axis: str, y_axis: str, color_by: str) -> go.Figure:
    vectors = [_objective_vector(entry) for entry in front]
    index_of = {name: i for i, name in enumerate(OBJECTIVE_NAMES)}
    xs = [v[index_of[x_axis]] for v in vectors]
    ys = [v[index_of[y_axis]] for v in vectors]
    if color_by == "weighted_score":
        color = [_to_float(e.get("weighted_score")) for e in front]
        marker: dict[str, Any] = {
            "color": color,
            "colorscale": "Viridis",
            "showscale": True,
            "colorbar": {"title": "weighted_score"},
            "size": 12,
            "line": {"width": 1, "color": "#0b1220"},
        }
        mode = "markers"
        name = "Frente"
    else:
        marker = {"size": 12, "line": {"width": 1, "color": "#0b1220"}}
        mode = "markers"
        name = ""
    traces = []
    if color_by != "weighted_score":
        strategies = sorted({str(e.get("strategy", "frente")) for e in front})
        palette = ["#2dd4bf", "#f59e0b", "#60a5fa", "#a78bfa", "#fb7185", "#4ade80", "#fbbf24", "#38bdf8"]
        for idx, strategy in enumerate(strategies):
            subset = [(e, x, y) for e, x, y in zip(front, xs, ys) if str(e.get("strategy", "frente")) == strategy]
            traces.append(
                go.Scatter(
                    x=[x for _, x, _ in subset],
                    y=[y for _, _, y in subset],
                    mode=mode,
                    name=strategy,
                    marker={**marker, "color": palette[idx % len(palette)]},
                    text=[f"#{e.get('idx', '?')}" for e, _, _ in subset],
                    customdata=[
                        [round(_to_float(e.get("weighted_score")), 4)]
                        + [round(v, 4) for v in _objective_vector(e)]
                        for e, _, _ in subset
                    ],
                    hovertemplate=(
                        "<b>%{text}</b> · %{fullData.name}<br>"
                        + f"{OBJ_LABELS[x_axis]}: %{{x:.4f}}<br>"
                        + f"{OBJ_LABELS[y_axis]}: %{{y:.4f}}<br>"
                        + "weighted_score: %{customdata[0]:.4f}<extra></extra>"
                    ),
                )
            )
    else:
        traces.append(
            go.Scatter(
                x=xs,
                y=ys,
                mode=mode,
                name=name,
                marker=marker,
                text=[f"#{e.get('idx', '?')} · {e.get('strategy', '')}" for e in front],
                customdata=[
                    [round(_to_float(e.get("weighted_score")), 4)] + [round(v, 4) for v in _objective_vector(e)]
                    for e in front
                ],
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    + f"{OBJ_LABELS[x_axis]}: %{{x:.4f}}<br>"
                    + f"{OBJ_LABELS[y_axis]}: %{{y:.4f}}<br>"
                    + "weighted_score: %{customdata[0]:.4f}<extra></extra>"
                ),
            )
        )
    fig = go.Figure(traces)
    fig.update_layout(
        plot_bgcolor="#0b1220",
        paper_bgcolor="#0b1220",
        font={"color": "#e2e8f0", "family": "system-ui, sans-serif"},
        xaxis={"title": OBJ_LABELS[x_axis], "gridcolor": "#24344d"},
        yaxis={"title": OBJ_LABELS[y_axis], "gridcolor": "#24344d"},
        height=480,
        legend={"orientation": "h", "y": -0.18},
        margin={"l": 50, "r": 30, "t": 20, "b": 80},
    )
    return fig


def _parcoords(front: list[dict[str, Any]]) -> go.Figure:
    vectors = [_objective_vector(entry) for entry in front]
    dimensions = [
        {
            "label": OBJ_LABELS[name],
            "values": [v[i] for v in vectors],
            "range": [min([v[i] for v in vectors] + [0.0]), max([v[i] for v in vectors] + [0.0]) or 1.0],
        }
        for i, name in enumerate(OBJECTIVE_NAMES)
    ]
    fig = go.Figure(
        go.Parcoords(
            line={"color": [_to_float(e.get("weighted_score")) for e in front], "colorscale": "Viridis", "showscale": True},
            dimensions=dimensions,
            labelfont={"size": 11, "color": "#e2e8f0"},
            tickfont={"size": 10, "color": "#cbd5e1"},
        )
    )
    fig.update_layout(paper_bgcolor="#0b1220", height=380)
    return fig


def _front_table(front: list[dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "#": entry.get("idx", i + 1),
                "Estrategia": str(entry.get("strategy", "")),
                **{OBJ_LABELS[name]: round(v, 4) for name, v in zip(OBJECTIVE_NAMES, _objective_vector(entry))},
                "weighted_score": round(_to_float(entry.get("weighted_score")), 4),
                "Evaluaciones": entry.get("evaluations", 0),
            }
            for i, entry in enumerate(front)
        ]
    )


def _show_tab_pareto(view: dict[str, Any]) -> None:
    front = view.get("front") or []
    if not front:
        st.info("Aún no hay frente de Pareto disponible.")
        return
    col1, col2, col3 = st.columns(3)
    with col1:
        x_axis = st.selectbox("Eje X", OBJECTIVE_NAMES, format_func=lambda k: OBJ_LABELS[k], index=0)
    with col2:
        y_axis = st.selectbox("Eje Y", OBJECTIVE_NAMES, format_func=lambda k: OBJ_LABELS[k], index=1)
    with col3:
        color_by = st.selectbox("Colorear por", ["strategy", "weighted_score"])

    fig = _pareto_scatter(front, x_axis, y_axis, color_by)
    selected = st.plotly_chart(fig, width="stretch", on_select="rerun", key="pareto_scatter")
    try:
        pts = selected.selection.points or []
    except (AttributeError, TypeError):
        pts = []
    if pts:
        # map point to closest front item by coords
        px, py = pts[0].get('x'), pts[0].get('y')
        best_i = 0; best_d = 1e18
        index_of = {name:i for i,name in enumerate(OBJECTIVE_NAMES)}
        for i, e in enumerate(front):
            v=_objective_vector(e); dx=(v[index_of[x_axis]]-float(px)); dy=(v[index_of[y_axis]]-float(py)); d=dx*dx+dy*dy
            if d < best_d: best_d, best_i = d, i
        view['selected_front_idx'] = best_i
        st.session_state['selected_front_idx'] = best_i
        st.success(f"Selected solution #{front[best_i].get('idx', best_i+1)} ({front[best_i].get('strategy','')}). Showing its schedule below; you can also open “Horario semanal” / “Decision Maker”.")
        # quick preview
        sol = front[best_i]
        vec = _objective_vector(sol)
        cols = st.columns(6)
        for i,name in enumerate(OBJECTIVE_NAMES):
            cols[i].metric(OBJ_LABELS[name], f"{vec[i]:.3f}")
        meetings = _solution_meetings(view, sol)
        if meetings:
            st.markdown("##### Selected solution schedule (preview)")
            _render_weekly_grid(meetings, view)
        else:
            st.info("This exported front entry has no meeting-level schedule; open Horario semanal to view the best exported schedule.")
    st.markdown("#### Coordenadas paralelas (6 objetivos normalizados)")
    st.plotly_chart(_parcoords(front), width="stretch")
    st.markdown("#### Tabla del frente")
    st.dataframe(_front_table(front), width="stretch", hide_index=True)

    st.markdown("#### Ajustar pesos y reoptimizar")
    st.caption("Pesos mayores priorizan ese objetivo en el score ponderado (todos se minimizan).")
    weights: dict[str, float] = {}
    cols = st.columns(3)
    for i, name in enumerate(OBJECTIVE_NAMES):
        with cols[i % 3]:
            weights[name] = st.slider(
                OBJ_LABELS[name], 0.0, 1.0, 1.0 / len(OBJECTIVE_NAMES), 0.05, key=f"w_{name}"
            )
    if st.button("Reoptimizar con estos pesos", type="primary"):
        key = tuple(round(weights[name], 4) for name in OBJECTIVE_NAMES)
        try:
            new_opt = cached_optimize(key, SEED, TIME_LIMIT)
            new_front = []
            for idx, sched in enumerate(new_opt.front, start=1):
                meta = getattr(sched, "meta", {}) or {}
                new_front.append(
                    {
                        "idx": idx,
                        "strategy": meta.get("strategy") or getattr(sched, "strategy", "") or f"Frente #{idx}",
                        "weighted_score": _to_float(meta.get("weighted_score")),
                        "objective_vector": meta.get("objective_vector") or [],
                        "raw_objectives": meta.get("raw_objectives") or {},
                        "evaluations": meta.get("evaluations", 0),
                    }
                )
            if new_front:
                st.success(f"Reoptimización lista: {len(new_front)} alternativas válidas en el nuevo frente.")
                st.plotly_chart(_pareto_scatter(new_front, x_axis, y_axis, color_by), width="stretch")
                st.dataframe(_front_table(new_front), width="stretch", hide_index=True)
                best = min(new_front, key=lambda e: _to_float(e.get("weighted_score")))
                st.markdown(
                    f"**Mejor según estos pesos:** #{html.escape(str(best.get('idx')))} · "
                    f"{html.escape(str(best.get('strategy', '')))} · "
                    f"weighted_score = {_to_float(best.get('weighted_score')):.4f}"
                )
            else:
                st.warning("La reoptimización no devolvió soluciones factibles con estos pesos.")
        except Exception as exc:  # noqa: BLE001 - frontera de UI: se informa el fallo sin romper la app
            st.error(f"No se pudo reoptimizar: {type(exc).__name__}: {exc}")


def _show_tab_reglas(view: dict[str, Any]) -> None:
    rules = as_dict(view.get("hard_rules"))
    best_counts = _counts_of(_validation_of(view, "best"))
    baseline_counts = _counts_of(_validation_of(view, "baseline"))
    before_val = _validation_of(view, "baseline")
    after_val = _validation_of(view, "best")
    before_viol = _violation_count(before_val)
    after_viol = _violation_count(after_val)
    hard_checked = after_val.get("hard_checked") or len(rules)

    if after_viol == 0:
        st.success(f"✅ Semáforo en verde: {hard_checked} reglas duras verificadas · 0 violaciones en la mejor solución.")
    else:
        st.warning(f"La mejor solución registrada tiene {after_viol} violaciones; revisa la auditoría.")

    rows = []
    all_codes = sorted(set(rules.keys()) | set(best_counts.keys()) | set(baseline_counts.keys()))
    for code in all_codes:
        b = baseline_counts.get(code, 0)
        a = best_counts.get(code, 0)
        status = "🟢 0" if a == 0 else f"🔴 {a}"
        before_status = "🟢 0" if b == 0 else f"🟡 {b}"
        rows.append(
            {
                "Código": code,
                "Regla dura": rules.get(code, "(regla no documentada en resultados)"),
                "Línea base": before_status,
                "Mejor solución": status,
            }
        )
    st.markdown("#### Catálogo de reglas duras y semáforo")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.markdown("#### Violaciones de la línea base simulada, agrupadas por código")
    violations = before_val.get("violations") or []
    grouped: dict[str, list[dict[str, Any]]] = {}
    for violation in violations:
        if isinstance(violation, dict):
            grouped.setdefault(str(violation.get("rule", "?")), []).append(violation)
    group_rows = [
        {
            "Código": code,
            "Regla dura": rules.get(code, ""),
            "Violaciones": len(items),
            "Ejemplo": str(items[0].get("message", ""))[:180],
        }
        for code, items in sorted(grouped.items())
    ]
    if group_rows:
        st.dataframe(pd.DataFrame(group_rows), width="stretch", hide_index=True)
        with st.expander("Detalle completo de violaciones de la línea base"):
            detail = pd.DataFrame(
                [
                    {
                        "Código": str(v.get("rule", "")),
                        "Mensaje": str(v.get("message", "")),
                        "Sesiones": ", ".join(map(str, v.get("session_ids", []))),
                    }
                    for v in violations
                    if isinstance(v, dict)
                ]
            )
            st.dataframe(detail, width="stretch", hide_index=True)
    else:
        st.info(f"No se registraron violaciones detalladas (total declarado: {before_viol}).")

    st.markdown(
        '<div class="hp-card"><b>Trazabilidad:</b> el código calcula y valida; el LLM solo narra. '
        "Cada solución del frente pasa por el validador determinista antes de mostrarse; "
        "ninguna explicación en esta interfaz sustituye a una comprobación de reglas.</div>",
        unsafe_allow_html=True,
    )


def _display_technique_text(value: str) -> str:
    """Corrige textos heredados de resultados.json para que no contradigan la medición real."""
    return value.replace(
        "horarios candidatos reales del optimizador",
        "horarios candidatos sintéticos generados por el optimizador",
    )


MOEA_IDEAS = {
    "NSGA-IIII": "reference directions (Das-Dennis)",
    "SMS-EMOA": "hypervolume-indicator based (fast)",
    "RVEA": "direcciones adaptativas",
    "MOEA/D": "descomposición PBI",
}


def _show_bloque_moea_determinismo() -> None:
    """Bloque compacto «Por qué cuatro MOEAs y por qué repetible» con cifras medidas."""
    moea = _load_optional_json("benchmark_moea.json")
    det = _load_optional_json("benchmark_determinismo.json")
    if not moea and not det:
        return

    moea_runs = [
        r
        for r in (as_list(moea.get("corridas")) or as_list(moea.get("runs")))
        if isinstance(r, dict)
    ] if moea else []
    det_runs = [
        r
        for r in (as_list(det.get("corridas")) or as_list(det.get("runs")))
        if isinstance(r, dict)
    ] if det else []
    moea_meta = as_dict(moea.get("meta")) if moea else {}
    det_meta = as_dict(det.get("meta")) if det else {}
    det_resumen = as_dict(det.get("resumen")) if det else {}
    evals_budget = int(_to_float(moea_meta.get("budget")))
    det_budget = int(_to_float(det_meta.get("presupuesto_evaluaciones")))
    ident_eval = int(_to_float(det_resumen.get("evaluaciones_identicas_primera")))
    total_eval = int(_to_float(det_resumen.get("evaluaciones_total")))
    ident_reloj = int(_to_float(det_resumen.get("reloj_identicas_primera")))
    total_reloj = int(_to_float(det_resumen.get("reloj_total")))

    st.markdown("#### Por qué cuatro MOEAs y por qué repetible")
    first = (
        f"Corrimos los cuatro MOEAs de `pymoo` sobre la misma semilla factible y el mismo presupuesto "
        f"de {evals_budget} evaluaciones para no elegir a ciegas; a ese presupuesto **no hay un ganador "
        "claro**, así que we keep NSGA-IIII/SMS-EMOA/MOEA/D/RVEA as comparable options (no clear winner)."
        if moea_runs and evals_budget
        else "Corrimos los cuatro MOEAs de `pymoo` sobre la misma semilla factible para no elegir a ciegas; "
        "a presupuesto corto no hay un ganador claro, así que we keep NSGA-IIII/SMS-EMOA/MOEA/D/RVEA as comparable options (no clear winner)."
    )
    second = (
        f"Para repetir la corrida, **contar evaluaciones** da {ident_eval}/{total_eval} frentes idénticos "
        f"bit a bit, mientras que **cortar por reloj** da solo {ident_reloj}/{total_reloj}: si quieres "
        "reproducibilidad, cuenta trabajo y no segundos."
        if total_eval and total_reloj
        else "La repetibilidad se estudia con el presupuesto por evaluaciones descrito en la documentación."
    )
    st.markdown(first + " " + second)
    st.markdown("[Detalle de los 4 MOEAs](../docs/MOEAS.md) · [Análisis de determinismo](../docs/DETERMINISMO.md)")

    if moea_runs:
        st.markdown("##### Comparación a presupuesto igual")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Algoritmo": str(r.get("algoritmo", "")),
                        "Idea": MOEA_IDEAS.get(str(r.get("algoritmo", "")), ""),
                        "Frente": r.get("front_size", "—"),
                        "HV 2D": round(_to_float(r["hv_2d"]), 6) if r.get("hv_2d") is not None else "—",
                        "Spacing": round(_to_float(r["spacing"]), 6) if r.get("spacing") is not None else "—",
                        "Evaluaciones": r.get("evaluaciones", "—"),
                        "Violaciones máx.": r.get("violaciones_max", "—"),
                    }
                    for r in moea_runs
                ]
            ),
            width="stretch",
            hide_index=True,
        )

    if det_runs:
        mode_rows: list[dict[str, Any]] = []
        for mode, label in (("evaluaciones", "Evaluaciones"), ("reloj", "Reloj")):
            subset = [r for r in det_runs if r.get("modo") == mode]
            if not subset:
                continue
            mode_rows.append(
                {
                    "Modo": label,
                    "Corte": f"{det_budget} evaluaciones" if mode == "evaluaciones" and det_budget else "tiempo de pared",
                    "Idénticos a la 1ª": f"{ident_eval}/{total_eval}" if mode == "evaluaciones" and total_eval else (
                        f"{ident_reloj}/{total_reloj}" if total_reloj else "—"
                    ),
                    "Evaluaciones por rep.": ", ".join(str(r.get("evaluaciones", "—")) for r in subset),
                    "Frente por rep.": ", ".join(str(r.get("front_size", "—")) for r in subset),
                    "Tiempo (s)": ", ".join(f"{_to_float(r.get('runtime_s')):.2f}" for r in subset),
                }
            )
        if mode_rows:
            st.caption(
                "Contraste medido con 3 repeticiones por modo "
                "(seed=42, mismas 30 reglas duras y 0 violaciones en el frente)."
            )
            st.dataframe(pd.DataFrame(mode_rows), width="stretch", hide_index=True)


def _show_tab_metodo(view: dict[str, Any]) -> None:
    _show_bloque_moea_determinismo()
    st.markdown("#### Mapa de decisión de técnicas")
    technique_map = view.get("technique_map")
    rows: list[dict[str, str]] = []
    if isinstance(technique_map, list):
        for item in technique_map:
            if isinstance(item, dict):
                rows.append(
                    {
                        "Técnica": _display_technique_text(str(item.get("name") or item.get("tecnica") or item.get("technique") or "")),
                        "Rol / etapa": _display_technique_text(str(item.get("role") or item.get("etapa") or "")),
                        "Cuándo usar / por qué": _display_technique_text(str(item.get("when_use") or item.get("por_que") or item.get("cuando_usar") or "")),
                        "Cuándo NO": _display_technique_text(str(item.get("when_not") or item.get("cuando_no_usarla") or item.get("cuando_no") or "")),
                    }
                )
    elif isinstance(technique_map, dict):
        for key, item in technique_map.items():
            item = as_dict(item)
            rows.append(
                {
                    "Técnica": _display_technique_text(str(key)),
                    "Rol / etapa": _display_technique_text(str(item.get("role") or item.get("etapa") or "")),
                    "Cuándo usar / por qué": _display_technique_text(str(item.get("when_use") or item.get("por_que") or item.get("cuando_usar") or "")),
                    "Cuándo NO": _display_technique_text(str(item.get("when_not") or item.get("cuando_no_usarla") or item.get("cuando_no") or "")),
                }
            )
    if not rows:
        rows = [
            {
                "Técnica": _display_technique_text(item["tecnica"]),
                "Rol / etapa": _display_technique_text(item["etapa"]),
                "Cuándo usar / por qué": _display_technique_text(item["por_que"]),
                "Cuándo NO": _display_technique_text(item["cuando_no_usarla"]),
            }
            for item in TECHNIQUE_MAP_DEFAULT
        ]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.markdown("#### Etapas del pipeline")
    stages_html = '<span class="hp-arrow">→</span>'.join(
        f'<span class="hp-stage">{html.escape(stage)}</span>' for stage in STAGES
    )
    st.markdown(stages_html, unsafe_allow_html=True)

    metrics = as_dict(view.get("metrics"))
    if metrics:
        st.markdown("#### Métricas de optimización")
        metric_rows = [
            {"Métrica": str(k), "Valor": str(v)}
            for k, v in metrics.items()
            if isinstance(v, (int, float, str, bool))
        ]
        st.dataframe(pd.DataFrame(metric_rows), width="stretch", hide_index=True)

    st.markdown(
        '<div class="hp-card"><b>Limitaciones honestas:</b> datos 100 % sintéticos y reproducibles '
        "(semilla 42); sin validación con instituciones reales todavía. Los nombres de docentes, "
        "grupos y aulas son ficticios y el pronóstico de demanda se evalúa con corte temporal sobre "
        "el historial sintético.</div>",
        unsafe_allow_html=True,
    )
    raw_export = view.get("export") or view.get("raw") or view
    try:
        payload = json.dumps(raw_export, ensure_ascii=False, indent=2, default=str).encode("utf-8")
    except (TypeError, ValueError):
        payload = json.dumps({"error": "no serializable"}, ensure_ascii=False).encode("utf-8")
    st.download_button(
        "Descargar resultados.json",
        data=payload,
        file_name="resultados.json",
        mime="application/json",
    )


def _format_slot(value: Any, session_id: str = "", meetings_by_id: dict[str, dict[str, Any]] | None = None) -> str:
    """Formatea un espacio horario (antes/después) en texto legible."""
    if value is None or value == "":
        return "—"
    if isinstance(value, str):
        return value.strip() or "—"
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, (list, tuple)):
        return ", ".join(_format_slot(v, session_id, meetings_by_id) for v in value)
    if isinstance(value, dict):
        meeting = (meetings_by_id or {}).get(session_id, {})
        day = value.get("day_name") or value.get("dia") or value.get("day")
        if day is None or day == "":
            day = meeting.get("day_name", "")
        elif isinstance(day, int) and 0 <= day < len(domain.DAYS):
            day = domain.DAYS[day]
        block = value.get("block", value.get("bloque"))
        if block is None:
            block = meeting.get("block")
        room = (
            value.get("room_name")
            or value.get("room_id")
            or value.get("aula")
            or meeting.get("room_name")
        )
        block_ok = block is not None and not (isinstance(block, (int, float)) and block < 0)
        parts = [
            str(day) if day != "" else "",
            f"B{block}" if block_ok else "",
            str(room) if room else "",
            str(value["hora"]) if value.get("hora") else "",
        ]
        parts = [part for part in parts if part]
        if parts:
            return " · ".join(parts)
        return ", ".join(f"{k}: {v}" for k, v in value.items())
    return str(value)


def _contingencia_payload(raw: Any) -> dict[str, Any]:
    """Normaliza un resultado de contingencia (demo o en vivo)."""
    section = as_dict(raw)
    resumen = as_dict(find_key(section, ("resumen", "summary")))
    source = {**resumen, **section}

    def _pick(*keys: str) -> Any:
        for key in keys:
            if key in source and source[key] is not None:
                return source[key]
        return None

    incidente = as_dict(find_key(section, ("incidente", "incident")))
    if not incidente:
        incidente = {
            key: section.get(key)
            for key in ("tipo", "dia", "bloque", "objetivo_id", "duracion", "descripcion")
            if key in section
        }
    cambios = as_list(find_key(section, ("cambios", "changes", "diff")))
    return {
        "incidente": incidente,
        "cambios": [c for c in cambios if isinstance(c, dict)],
        "afectados": as_dict(_pick("afectados", "affected")),
        "movimientos": _pick("movimientos", "movements"),
        "valida": _pick("valida", "valid"),
        "tiempo_s": _pick("tiempo_s", "tiempo", "runtime_s"),
        "nota": str(_pick("nota", "note") or ""),
    }


def _affected_count(value: Any) -> int:
    """Cuenta afectados cuando vienen como lista o como entero."""
    if isinstance(value, (list, tuple, set, dict)):
        return len(value)
    try:
        return int(_to_float(value, 0))
    except (TypeError, ValueError):
        return 0


def _show_contingencia_block(
    payload: dict[str, Any],
    title: str,
    meetings_by_id: dict[str, dict[str, Any]],
) -> None:
    """Muestra incidente, diff antes→después, afectados y sello de validez."""
    st.markdown(f"#### {title}")
    incidente = as_dict(payload.get("incidente"))
    dia = incidente.get("dia", incidente.get("day"))
    day_label = domain.DAYS[dia] if isinstance(dia, int) and 0 <= dia < len(domain.DAYS) else str(dia if dia is not None else "—")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Incidente", str(incidente.get("tipo") or "—"))
    c2.metric("Día", day_label)
    c3.metric("Bloque", str(incidente.get("bloque", incidente.get("block", "—"))))
    c4.metric("Objetivo", str(incidente.get("objetivo_id") or "evento extra"))
    if incidente.get("descripcion"):
        st.caption(str(incidente["descripcion"]))
    if incidente.get("duracion") is not None:
        st.caption(f"Duración: {incidente['duracion']} bloque(s)")

    valida = payload.get("valida")
    if valida is True:
        st.success(
            f"✅ Sello de validez: solución reparada verificada contra las {len(HARD_RULES) or 30} "
            "reglas duras · cubre todas las SessionSpec"
        )
    elif valida is False:
        st.warning("⚠️ Sello de validez: no se obtuvo una reparación válida; se reporta el diagnóstico sin inventar horario.")
    else:
        st.info("Sello de validez: no declarado en el archivo cargado.")

    afectados = as_dict(payload.get("afectados"))
    cambios = payload.get("cambios") or []
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Movimientos", str(payload.get("movimientos") if payload.get("movimientos") is not None else len(cambios)))
    m2.metric("Alumnos afectados", str(_affected_count(afectados.get("alumnos"))))
    m3.metric("Docentes afectados", str(_affected_count(afectados.get("docentes"))))
    m4.metric("Aulas afectadas", str(_affected_count(afectados.get("aulas"))))
    if payload.get("tiempo_s") is not None:
        st.caption(f"Tiempo de reparación: {_to_float(payload['tiempo_s']):.3f} s · sesiones afectadas: {afectados.get('sesiones', '—')}")

    if cambios:
        st.markdown("##### Diff de sesiones movidas (antes → después)")
        rows = [
            {
                "Sesión": str(c.get("session_id", "")),
                "Grupo": str(c.get("group_id", "")),
                "Antes": _format_slot(c.get("antes"), str(c.get("session_id", "")), meetings_by_id),
                "Después": _format_slot(c.get("despues", c.get("después")), str(c.get("session_id", "")), meetings_by_id),
            }
            for c in cambios
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    else:
        st.info("Sin sesiones movidas (el incidente no requirió reasignación o no hay diff registrado).")

    with st.expander("Detalle de alumnos, docentes y aulas afectados"):
        for label, key in (("Alumnos", "alumnos"), ("Docentes", "docentes"), ("Aulas", "aulas")):
            value = afectados.get(key)
            if isinstance(value, (list, tuple)):
                st.markdown(f"**{label} ({len(value)}):** {html.escape(', '.join(map(str, value[:60])))}")
            else:
                st.markdown(f"**{label}:** {html.escape(str(value if value is not None else '—'))}")

    if payload.get("nota"):
        st.caption(str(payload["nota"]))


def _show_tab_decisor(view: dict[str, Any]) -> None:
    """Tomador de decisiones (DM): elige prioridad y recomienda una solución del frente."""
    st.markdown("#### Tomador de decisiones (Decision Maker)")
    st.markdown(
        '<div class="hp-hero"><h3>¿Qué importa más para tu plantel?</h3>'
        '<p>En optimización multiobjetivo no hay un horario “perfecto”: hay compromisos. '
        'Aquí el <b>tomador de decisiones</b> define prioridades (a priori / interactivo), '
        'el sistema recomienda una opción del frente de Pareto (a posteriori) y tú decides.</p></div>',
        unsafe_allow_html=True,
    )
    front = view.get("front") or []
    if not front:
        st.info("No hay frente de Pareto disponible. Ejecuta el pipeline en vivo.")
        return

    perfiles = {
        "Balanced (recommended)": {k: 1.0 for k in OBJECTIVE_NAMES},
        "Students first (fewer gaps/moves)": {"huecos_alumno": 3.0, "traslados": 2.5, "preferencias_docente": 0.8, "equidad_carga": 0.8, "eficiencia_salas": 0.8, "fragilidad": 0.8},
        "Teachers first (preferences/load)": {"huecos_alumno": 0.8, "traslados": 0.8, "preferencias_docente": 3.0, "equidad_carga": 2.5, "eficiencia_salas": 0.8, "fragilidad": 1.0},
        "Operations first (rooms/backup)": {"huecos_alumno": 0.8, "traslados": 1.0, "preferencias_docente": 0.8, "equidad_carga": 1.0, "eficiencia_salas": 3.0, "fragilidad": 2.5},
        "Custom": None,
    }
    c1, c2 = st.columns([1.2, 1])
    with c1:
        perfil = st.selectbox("Preference profile (DM)", list(perfiles.keys()), index=0)
        animar = st.toggle("Animate comparison", value=True)
    with c2:
        metodo = st.radio("Method", ["Weights (a priori / interactive)", "Knee point (automatic balance)"], horizontal=False)

    weights = dict(perfiles[perfil] or {k: 1.0 for k in OBJECTIVE_NAMES})
    if perfil == "Personalizado" or metodo.startswith("Pesos"):
        st.caption("Set importance (higher = more important). All objectives are minimized.")
        cols = st.columns(3)
        for i, name in enumerate(OBJECTIVE_NAMES):
            with cols[i % 3]:
                weights[name] = st.slider(OBJ_LABELS[name], 0.0, 5.0, float(weights.get(name, 1.0)), 0.1, key=f"dm_w_{name}")

    # normalize weights
    total_w = sum(max(0.0, float(v)) for v in weights.values()) or 1.0
    wnorm = {k: max(0.0, float(weights.get(k, 0.0))) / total_w for k in OBJECTIVE_NAMES}

    # weighted score (lower is better)
    scored = []
    for e in front:
        vec = _objective_vector(e)
        score = sum(wnorm[n] * vec[i] for i, n in enumerate(OBJECTIVE_NAMES))
        scored.append((score, e, vec))
    scored.sort(key=lambda x: x[0])
    _best_score, best, best_vec = scored[0]
    view["selected_front_idx"] = next((i for i,x in enumerate(front) if x is best), 0)

    # knee point (max distancia a la recta ideal-nadir en espacio normalizado)
    vecs = [s[2] for s in scored]
    mins = [min(v[i] for v in vecs) for i in range(len(OBJECTIVE_NAMES))]
    maxs = [max(v[i] for v in vecs) for i in range(len(OBJECTIVE_NAMES))]
    def _norm(v):
        return [(v[i]-mins[i])/(maxs[i]-mins[i] + 1e-9) for i in range(len(OBJECTIVE_NAMES))]
    p1 = [0.0]*len(OBJECTIVE_NAMES)  # ideal en normalizado
    p2 = [1.0]*len(OBJECTIVE_NAMES)  # nadir
    # vector linea p1->p2
    import math as _math
    line = [p2[i]-p1[i] for i in range(len(OBJECTIVE_NAMES))]
    line_len = _math.sqrt(sum(x*x for x in line)) or 1.0
    knee = best
    knee_d = -1.0
    knee_vec = best_vec
    for score, e, vec in scored:
        pn = _norm(vec)
        # distancia punto a recta p1->p2
        wv = [pn[i]-p1[i] for i in range(len(OBJECTIVE_NAMES))]
        proj = sum(wv[i]*line[i] for i in range(len(OBJECTIVE_NAMES))) / (line_len*line_len)
        proj_point = [p1[i] + proj*line[i] for i in range(len(OBJECTIVE_NAMES))]
        dist = _math.sqrt(sum((pn[i]-proj_point[i])**2 for i in range(len(OBJECTIVE_NAMES))))
        if dist > knee_d:
            knee_d, knee, knee_vec = dist, e, vec

    chosen = knee if metodo.startswith("Knee") else best
    chosen_vec = knee_vec if metodo.startswith("Knee") else best_vec
    chosen_label = "knee point (equilibrio)" if metodo.startswith("Knee") else "mejor por tus pesos"

    st.markdown(
        f'<div class="hp-card"><b>Recomendación ({html.escape(chosen_label)}):</b> '
        f'solución #{html.escape(str(chosen.get("idx","?")))} · estrategia {html.escape(str(chosen.get("strategy","")))} '
        f'· score ponderado = {sum(wnorm[n]*chosen_vec[i] for i,n in enumerate(OBJECTIVE_NAMES)):.4f}'
        f'<br><span style="color:#94a3b8">El DM (coordinación) puede aceptar esta recomendación o elegir otra del frente.</span></div>',
        unsafe_allow_html=True,
    )

    # animación: mostrar top opciones
    top = scored[:min(8, len(scored))]
    placeholder = st.empty()
    chart_ph = st.empty()
    rows = []
    frames = top if animar else [top[-1]]
    for i, (score, e, vec) in enumerate(frames, start=1):
        rows.append({
            "rank": i,
            "#": e.get("idx"),
            "Estrategia": e.get("strategy"),
            "Score (↓)": round(score, 4),
            **{OBJ_LABELS[n]: round(vec[j], 4) for j, n in enumerate(OBJECTIVE_NAMES)},
        })
        df = pd.DataFrame(rows)
        placeholder.dataframe(df, width="stretch", hide_index=True)
        # barra de progreso visual
        prog = pd.DataFrame({"Objetivo":[OBJ_LABELS[n] for n in OBJECTIVE_NAMES], "Valor (↓)":[chosen_vec[j] for j,n in enumerate(OBJECTIVE_NAMES)], "Peso":[wnorm[n] for n in OBJECTIVE_NAMES]})
        fig = go.Figure()
        fig.add_trace(go.Bar(x=prog["Objetivo"], y=prog["Valor (↓)"], name="Valor solución elegida", marker_color="#2dd4bf"))
        fig.add_trace(go.Bar(x=prog["Objetivo"], y=prog["Peso"], name="Peso DM (normalizado)", marker_color="#f59e0b", opacity=0.55))
        fig.update_layout(barmode="group", plot_bgcolor="#0b1220", paper_bgcolor="#0b1220", font={"color":"#e2e8f0"}, height=360, margin={"l":30,"r":20,"t":20,"b":40}, legend={"orientation":"h"})
        chart_ph.plotly_chart(fig, width="stretch")
        if animar:
            time.sleep(0.25)

    # comparar elegido vs baseline/best original
    st.markdown("#### Por qué esta opción (comparada con la línea base)")
    base = as_dict(view.get("baseline", {}).get("raw_objectives")) or {}
    chosen_raw = as_dict(chosen.get("raw_objectives")) or {}
    cmp_rows = []
    for n in OBJECTIVE_NAMES:
        b = base.get(n)
        a = chosen_raw.get(n)
        cmp_rows.append({"Objetivo": OBJ_LABELS[n], "Línea base": b, "Elegida": a, "Delta (elegida-base)": (a-b) if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None, "Peso DM": round(wnorm[n],3)})
    st.dataframe(pd.DataFrame(cmp_rows), width="stretch", hide_index=True)

    st.markdown(
        '<div class="hp-card"><b>Nota honesta:</b> la recomendación depende de los pesos/método elegidos por el DM. '
        'El sistema no “decide solo”: genera opciones factibles (0 violaciones) y explica el trade-off; la decisión final es humana.</div>',
        unsafe_allow_html=True,
    )


def _show_tab_contingencias(view: dict[str, Any]) -> None:
    """Pestaña de contingencias: caso de demostración simulado y simulación en vivo sobre la solución sintética."""
    st.markdown("#### Contingencias: reparación mínima con sello de validez")
    st.caption(
        "Un incidente (docente ausente, aula fuera de servicio o evento extra) rompe el horario vigente. "
        "El resolutor fija las sesiones no afectadas y reasigna el mínimo con CP-SAT; "
        "solo devuelve una reparación si supera el validador completo."
    )
    meetings = [_normalize_meeting(m) for m in (view.get("best_meetings") or []) if isinstance(m, dict)]
    meetings_by_id = {m["session_id"]: m for m in meetings if m.get("session_id")}
    demo = _load_optional_json("contingencia_demo.json")
    if demo is not None:
        _show_contingencia_block(
            _contingencia_payload(demo),
            "Contingencia simulada · caso de demostración sobre la solución sintética · data/contingencia_demo.json",
            meetings_by_id,
        )
    else:
        st.info("Aún no existe `data/contingencia_demo.json`; puedes simular un incidente en vivo abajo.")

    st.markdown("#### Simular un incidente en vivo sobre la mejor solución")
    if contingencia_module is None:
        st.warning(
            "El módulo `horarios_pareto.contingencia` aún no está disponible en esta corrida. "
            "La simulación en vivo se activará automáticamente cuando se publique; "
            "mientras tanto la pestaña degrada sin lanzar excepciones."
        )
        return

    col_tipo, col_dia, col_bloque, col_dur = st.columns(4)
    with col_tipo:
        tipo = st.selectbox(
            "Tipo de incidente",
            ["docente_ausente", "aula_fuera_servicio", "evento_extra"],
            key="cont_tipo",
        )
    with col_dia:
        dia = st.selectbox("Día", list(range(len(domain.DAYS))), format_func=lambda d: domain.DAYS[d], key="cont_dia")
    with col_bloque:
        bloque = st.selectbox("Bloque", list(domain.ALL_BLOCKS), format_func=lambda b: f"B{b} · {domain.BLOCK_TIMES[b][0]}–{domain.BLOCK_TIMES[b][1]}", key="cont_bloque")
    with col_dur:
        duracion = st.selectbox("Duración (bloques)", [1, 2], key="cont_dur")

    professors = sorted({m["professor_name"] for m in meetings if m["professor_name"]})
    rooms = sorted({m["room_name"] for m in meetings if m["room_name"]})
    professor_ids = {m["professor_name"]: m["professor_id"] for m in meetings if m["professor_name"] and m["professor_id"]}
    room_ids = {m["room_name"]: m["room_id"] for m in meetings if m["room_name"] and m["room_id"]}
    def _busiest(field: str, options: list[str]) -> int:
        counts: dict[str, int] = {}
        for meeting in meetings:
            if meeting["day"] == dia and meeting["block"] == bloque and meeting.get(field) in options:
                counts[meeting[field]] = counts.get(meeting[field], 0) + 1
        if not counts:
            for meeting in meetings:
                if meeting["day"] == dia and meeting.get(field) in options:
                    counts[meeting[field]] = counts.get(meeting[field], 0) + 1
        top = max(counts, key=lambda k: counts[k]) if counts else None
        return options.index(top) if top in options else 0

    objetivo_id = ""
    with st.container():
        if tipo == "docente_ausente" and professors:
            chosen = st.selectbox(
                "Docente ausente", professors, index=_busiest("professor_name", professors), key="cont_prof"
            )
            objetivo_id = professor_ids.get(chosen, chosen)
        elif tipo == "aula_fuera_servicio" and rooms:
            chosen = st.selectbox(
                "Aula fuera de servicio", rooms, index=_busiest("room_name", rooms), key="cont_room"
            )
            objetivo_id = room_ids.get(chosen, chosen)
        elif tipo == "evento_extra":
            st.caption('El evento extra se añade a la instancia sin objetivo individual (`objetivo_id = ""`).')

    if st.button("Resolver contingencia en vivo", type="primary", key="cont_run"):
        try:
            live = cached_contingencia(tipo, dia, bloque, objetivo_id, duracion, SEED, TIME_LIMIT)
            if not isinstance(live, dict) or live.get("error"):
                st.warning(str((live or {}).get("error", "No se obtuvo resultado de contingencia.")))
            else:
                _show_contingencia_block(_contingencia_payload(live), "Resultado en vivo · resolver_contingencia", meetings_by_id)
        except Exception as exc:  # noqa: BLE001 - frontera de UI: se informa el fallo sin romper la app
            st.warning(f"No se pudo resolver la contingencia en vivo: {type(exc).__name__}: {exc}")


def _explicacion_payload(raw: Any) -> dict[str, Any]:
    """Normaliza una explicación exportada o generada en vivo."""
    section = as_dict(raw)
    inner = as_dict(find_key(section, ("explicacion", "explanation")))
    source = inner or section
    return {
        "titulo": str(find_key(source, ("titulo", "title")) or "Explicación verificada"),
        "parrafos": [str(p) for p in as_list(find_key(source, ("parrafos", "paragraphs")))],
        "trade_offs": [t for t in as_list(find_key(source, ("trade_offs", "tradeoffs", "trade_offs"))) if isinstance(t, dict)],
        "advertencias": [str(a) for a in as_list(find_key(source, ("advertencias", "warnings")))],
        "facts_used": [str(f) for f in as_list(find_key(source, ("facts_used", "facts")))],
        "provider": str(source.get("provider", "")),
    }


def _render_explicacion(payload: dict[str, Any], source_label: str, grounding: bool | None = None) -> None:
    """Dibuja párrafos, tabla de trade-offs, advertencias y sello solo si el grounding pasó."""
    if grounding is True:
        st.success(f"✅ Verificado contra {source_label} · grounding comprobado")
    else:
        st.warning(
            f"⚠️ Sin sello de verificación contra {source_label}: el grounding no está comprobado; "
            "esta narración se muestra como plantilla de respaldo, no como resultado auditado."
        )
    st.markdown(f"##### {html.escape(payload.get('titulo') or 'Explicación verificada')}")
    for paragraph in payload.get("parrafos") or []:
        st.write(paragraph)
    trade_offs = payload.get("trade_offs") or []
    if trade_offs:
        st.markdown("##### Los 6 trade-offs entre objetivos")
        rows = [
            {
                "Objetivo": str(t.get("objetivo", "")),
                "Etiqueta": str(t.get("etiqueta", "")),
                "Antes": str(t.get("antes", "")),
                "Después": str(t.get("despues", t.get("después", ""))),
                "Delta": str(t.get("delta", "")),
            }
            for t in trade_offs
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    warnings = payload.get("advertencias") or []
    if warnings:
        st.markdown("##### Advertencias")
        for warning in warnings:
            st.warning(warning)
    meta_bits = [f"Proveedor: {payload['provider']}" if payload.get("provider") else ""]
    if payload.get("facts_used"):
        meta_bits.append(f"{len(payload['facts_used'])} cifras/identificadores autorizados")
    meta_text = " · ".join(bit for bit in meta_bits if bit)
    if meta_text:
        st.caption(meta_text)


def _show_tab_explicacion(view: dict[str, Any]) -> None:
    """Pestaña de explicación verificada contra resultados.json."""
    st.markdown("#### Explicación verificada contra resultados.json")
    st.caption(
        "Narración generada únicamente con cifras del archivo validado, sin API keys ni red. "
        "El código calcula y valida; la explicación solo comunica."
    )
    if explicador_module is None:
        demo = _load_optional_json("explicacion_demo.json")
        st.warning(
            "El módulo `horarios_pareto.explicador` aún no está disponible en esta corrida; "
            "la generación en vivo se activará automáticamente cuando se publique."
        )
        if demo is not None:
            _render_explicacion(_explicacion_payload(demo), "data/explicacion_demo.json", grounding=None)
        else:
            st.info("Tampoco existe `data/explicacion_demo.json` todavía; sin explicación que mostrar por ahora.")
        return

    try:
        raw = load_results()
    except (OSError, ValueError, TypeError):
        raw = as_dict(view.get("export")) or as_dict(view.get("raw"))
    try:
        cached = cached_explicacion(json.dumps(raw, ensure_ascii=False, sort_keys=True, default=str))
        payload = dict(cached)
        grounding = bool(payload.pop("grounding_verificado", False))
        grounding_error = str(payload.pop("grounding_error", "") or "")
    except Exception as exc:  # noqa: BLE001 - error de generación propagado a la UI con fallback
        st.error(f"No se pudo generar la explicación verificada: {type(exc).__name__}: {exc}")
        demo = _load_optional_json("explicacion_demo.json")
        if demo is not None:
            _render_explicacion(_explicacion_payload(demo), "data/explicacion_demo.json (plantilla)", grounding=None)
        return

    if payload.get("error"):
        st.warning(f"{payload['error']} · {grounding_error}".rstrip(" ·"))
        demo = _load_optional_json("explicacion_demo.json")
        if demo is not None:
            _render_explicacion(_explicacion_payload(demo), "data/explicacion_demo.json (plantilla)", grounding=None)
        return

    if grounding is not True:
        detail = f" ({grounding_error})" if grounding_error else ""
        st.error(
            f"⚠️ Fallo de grounding contra resultados.json{detail}: no se muestra sello de verificación "
            "y se recurre a la plantilla de respaldo (`data/explicacion_demo.json`)."
        )
        demo = _load_optional_json("explicacion_demo.json")
        if demo is not None:
            _render_explicacion(_explicacion_payload(demo), "data/explicacion_demo.json (plantilla)", grounding=None)
        return

    _render_explicacion(_explicacion_payload(payload), "resultados.json", grounding=True)


def _show_escala_card() -> None:
    """Muestra la tabla opcional de escalabilidad medida si existe el benchmark."""
    raw = _load_optional_json("benchmark_escala.json")
    if raw is None:
        return
    runs = as_list(find_key(raw, ("runs", "resultados", "benchmark", "escala"))) or as_list(raw)
    rows = [r for r in runs if isinstance(r, dict)]
    if not rows:
        return
    st.markdown("#### Escalabilidad medida (réplica multi-plantel)")
    st.caption("Crecimiento del modelo CP-SAT y del híbrido al replicar planteles completos; no simula un solo plantel gigante.")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Factor": r.get("factor", ""),
                    "Planteles": r.get("planteles", ""),
                    "Grupos": r.get("groups", ""),
                    "Sesiones": r.get("sessions", ""),
                    "Factible": r.get("feasible", ""),
                    "Frente": r.get("front_size", ""),
                    "Tiempo (s)": round(_to_float(r.get("runtime_s")), 2),
                    "Violaciones mejor": r.get("violations_best", ""),
                    "Estado": str(r.get("status", "")),
                }
                for r in rows
            ]
        ),
        width="stretch",
        hide_index=True,
    )


AUDITORIA_REAL_JSON = "real/auditoria_unam_fi.json"
AVISO_DATOS_REALES = (
    "hallazgos informativos sobre datos públicos; no validación institucional; sin datos personales"
)
COBERTURA_LABELS = {
    "verificado": "verificado",
    "no_disponible_en_fuente": "no disponible en fuente",
}


def _esc(value: Any) -> str:
    """Escapa cualquier texto antes de mostrarlo en HTML, Markdown o tablas."""
    return html.escape(str(value if value is not None else ""), quote=False)


def _cobertura_label(value: Any) -> str:
    key = str(value if value is not None else "").strip().lower()
    return COBERTURA_LABELS.get(key, str(value if value is not None else "—"))


def _auditoria_payload(view: dict[str, Any]) -> dict[str, Any]:
    """Carga el JSON opcional de auditoría real; devuelve {} si aún no existe."""
    for candidate in (view.get("auditoria_real"), _load_optional_json(AUDITORIA_REAL_JSON)):
        if isinstance(candidate, dict) and candidate:
            return candidate
    return {}


def _procedencia_of(auditoria: dict[str, Any]) -> dict[str, Any]:
    """Extrae la procedencia, aceptando 'Procedencia' o 'procedencia'."""
    found = find_key(auditoria, ("procedencia", "fuente"))
    if isinstance(found, dict):
        return found
    return {
        k: auditoria[k]
        for k in ("fuente_url", "institucion", "documento", "fecha_consulta", "licencia_o_nota")
        if k in auditoria
    }


def _show_bloque_puente_mexico() -> None:
    """Muestra «México: lo que sí se publica y lo que falta» desde puente_mexico.json si existe."""
    puente = _load_optional_json("real/puente_mexico.json")
    if not puente:
        return
    st.markdown("#### México: lo que sí se publica y lo que falta")
    st.markdown(
        "Revisamos documentos públicos mexicanos **uno por uno**, sin mezclar dependencias como si "
        "fueran un mismo plantel: hay horarios con salón y grupo, cupo numérico por grupo y aforos "
        "de auditorios, pero no una sola fuente con matrícula real por grupo, aforo de aulas de "
        "docencia y disponibilidad docente a la vez. Por eso **no construimos una `SchoolInstance` "
        "falsa**: abajo está lo verificable por institución y la brecha concreta."
    )

    fuentes = [f for f in as_list(puente.get("fuentes")) if isinstance(f, dict)]
    if fuentes:
        rows = []
        for fuente in fuentes:
            campos = as_dict(fuente.get("campos"))
            verificados = sorted(k for k, v in campos.items() if str(v).lower() == "verificado")
            ausentes = [k for k, v in campos.items() if str(v).lower() != "verificado"]
            rows.append(
                {
                    "Institución": _esc(fuente.get("institucion", "")),
                    "Documento": _esc(fuente.get("documento", "")),
                    "Filas": _esc(fuente.get("filas", "—")),
                    "Campos verificados": ", ".join(_esc(c) for c in verificados) or "—",
                    "No disponibles": len(ausentes),
                }
            )
        st.markdown("##### Lo que sí se publica (por fuente, sin mezclar instituciones)")
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    cobertura = as_dict(puente.get("cobertura_agregada"))
    if cobertura:
        cov_rows = [
            {
                "Campo": _esc(campo),
                "Instituciones": ", ".join(_esc(i) for i in instituciones)
                if isinstance(instituciones, list)
                else _esc(instituciones),
            }
            for campo, instituciones in sorted(cobertura.items())
        ]
        st.markdown("##### Cobertura por campo: quién lo publica")
        st.dataframe(pd.DataFrame(cov_rows), width="stretch", hide_index=True)

    brecha = [str(b) for b in as_list(puente.get("brecha_para_school_instance"))]
    if brecha:
        st.markdown("##### Lo que falta para correr el optimizador con datos reales")
        for item in brecha:
            st.markdown(f"- {_esc(item)}")

    resumen = as_dict(puente.get("resumen"))
    scalar = {k: v for k, v in resumen.items() if isinstance(v, (int, float, str, bool))}
    if scalar:
        st.caption(" · ".join(f"{_esc(k)}: {_esc(v)}" for k, v in list(scalar.items())[:6]))
    if puente.get("nota"):
        st.caption(_esc(puente["nota"]))


def _show_tab_datos_reales(view: dict[str, Any]) -> None:
    """Muestra procedencia, cobertura y hallazgos de la auditoría pública real (opcional)."""
    st.markdown("#### Datos reales (UNAM FI) · auditoría de un fragmento público")
    st.warning(f"**Aviso de honestidad:** {_esc(AVISO_DATOS_REALES)}.")
    _show_bloque_puente_mexico()

    auditoria = _auditoria_payload(view)
    if not auditoria:
        st.info(
            "Aún no existe `data/real/auditoria_unam_fi.json`; esta pestaña degrada sin excepciones. "
            "Para generarlo ejecuta `python3 -m horarios_pareto.ingesta_real` y "
            "`python3 -m horarios_pareto.auditoria_real`."
        )
        st.caption(
            "La optimización del proyecto corre sobre la instancia 100 % sintética (semilla 42); "
            "esta sección documenta únicamente la ingesta y auditoría demostrada sobre datos públicos reales."
        )
        return

    resumen = as_dict(auditoria.get("resumen"))
    cobertura = as_dict(auditoria.get("cobertura"))
    hallazgos = [h for h in as_list(auditoria.get("hallazgos")) if isinstance(h, dict)]
    filas = auditoria.get("filas", find_key(resumen, ("filas", "filas_validas", "filas_leidas")))
    filas_validas = auditoria.get(
        "filas_validas", find_key(resumen, ("filas_validas", "filas_leidas"))
    )
    verificados = sum(1 for v in cobertura.values() if str(v).lower() == "verificado")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Filas", str(filas if filas is not None else "—"))
    c2.metric("Filas válidas", str(filas_validas if filas_validas is not None else "—"))
    c3.metric("Hallazgos informativos", str(len(hallazgos)))
    c4.metric("Campos verificados", f"{verificados} de {len(cobertura)}" if cobertura else "—")

    proc = _procedencia_of(auditoria)
    if proc:
        st.markdown("#### Procedencia verificable")
        proc_rows = [
            ("URL", proc.get("fuente_url") or proc.get("url")),
            ("Institución", proc.get("institucion")),
            ("Documento", proc.get("documento")),
            ("Fecha de consulta", proc.get("fecha_consulta") or proc.get("fecha")),
            ("Nota", proc.get("licencia_o_nota") or proc.get("nota")),
        ]
        proc_html = "".join(
            f'<div class="hp-card"><b>{_esc(label)}:</b> {_esc(value)}</div>'
            for label, value in proc_rows
            if value is not None and str(value).strip()
        )
        if proc_html:
            st.markdown(proc_html, unsafe_allow_html=True)

    if resumen:
        st.markdown("#### Resumen de la auditoría")
        summary_rows = [
            {"Campo": _esc(k), "Valor": _esc(v)}
            for k, v in resumen.items()
            if isinstance(v, (int, float, str, bool))
        ]
        if summary_rows:
            st.dataframe(pd.DataFrame(summary_rows), width="stretch", hide_index=True)

    if cobertura:
        st.markdown("#### Cobertura: verificada vs no disponible en fuente")
        coverage_rows = [
            {
                "Campo": _esc(campo),
                "Estado en la fuente": _cobertura_label(estado),
            }
            for campo, estado in cobertura.items()
        ]
        st.dataframe(pd.DataFrame(coverage_rows), width="stretch", hide_index=True)

    st.markdown(f"#### Hallazgos informativos ({len(hallazgos)})")
    if hallazgos:
        finding_rows = [
            {
                "Tipo": _esc(h.get("tipo")),
                "Severidad": _esc(h.get("severidad")),
                "Día": _esc(h.get("dia")),
                "Bloque": _esc(h.get("bloque")),
                "Filas": _esc(", ".join(map(str, h.get("filas") or [])) if isinstance(h.get("filas"), (list, tuple)) else h.get("filas")),
                "Detalle": _esc(h.get("detalle")),
            }
            for h in hallazgos
        ]
        st.dataframe(pd.DataFrame(finding_rows), width="stretch", hide_index=True)
    else:
        st.info("Sin hallazgos registrados en la fuente pública analizada.")

    nota = auditoria.get("nota") or proc.get("licencia_o_nota")
    if nota:
        st.caption(_esc(nota))
    st.caption(
        "Estos hallazgos describen únicamente el fragmento público consultado: no son fallos del "
        "optimizador, no constituyen validación institucional y el optimizador no usa estas filas "
        "como instancia de entrada."
    )


def main() -> None:
    st.set_page_config(
        page_title="Horarios-Pareto · Demo",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _inject_css()

    with st.sidebar:
        st.markdown("### Horarios-Pareto")
        options = ["Pipeline en vivo"]
        if RESULTS_PATH.exists():
            options.insert(0, "Resultados guardados (rápido)")
        source = st.radio("Fuente de datos", options)
        st.caption("Datos 100 % sintéticos · semilla 42 · sin API keys ni login")
        if st.button("Recalcular pipeline", width="stretch"):
            cached_pipeline.clear()
            st.rerun()

    if source.startswith("Resultados guardados"):
        try:
            raw = load_results()
            view = normalize_results(raw)
            view["raw"] = raw
        except Exception as exc:  # noqa: BLE001 - frontera de UI: se informa el fallo y se usa el pipeline en vivo
            st.error(f"No se pudo cargar resultados.json: {exc}")
            view = _view_from_pipeline(cached_pipeline(SEED, TIME_LIMIT))
    else:
        try:
            view = _view_from_pipeline(cached_pipeline(SEED, TIME_LIMIT))
        except Exception as exc:  # noqa: BLE001 - frontera de UI: se informa el fallo sin romper la app
            st.error(f"No se pudo ejecutar el pipeline: {type(exc).__name__}: {exc}")
            return
    if isinstance(st.session_state.get("live_view"), dict):
        view = st.session_state["live_view"]

    best_val = _validation_of(view, "best")
    before_viol = _violation_count(_validation_of(view, "baseline"))
    after_viol = _violation_count(best_val)
    hard_checked = best_val.get("hard_checked") or len(as_dict(view.get("hard_rules")))
    metrics = as_dict(view.get("metrics"))
    runtime = _to_float(metrics.get("runtime_s") or metrics.get("tiempo_s") or 0.0)
    n_front = len(view.get("front") or [])

    st.title("No-Clash Schedules")
    st.markdown(
        '<div class="hp-badge">datos sintéticos reproducibles · semilla 42</div> '
        '<div class="hp-badge">CP-SAT + LNS + NSGA-III</div> '
        '<div class="hp-badge">auditoría de reglas duras</div> '
        '<div class="hp-badge">DM: tomador de decisiones</div>',
        unsafe_allow_html=True,
    )
    st.caption("Horarios válidos (0 violaciones) + menú Pareto para que un humano elija el compromiso. Portafolio técnico, no producción.")

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Reglas duras verificadas", str(hard_checked), delta="0 violaciones" if after_viol == 0 else None)
    k2.metric("Violaciones antes → después", f"{before_viol} → {after_viol}")
    k3.metric("Frente de Pareto", f"{n_front} alternativas")
    k4.metric("Tiempo de cómputo", f"{runtime:.1f} s")
    k5.metric("MOEAs comparados", "4 (+31 corridas/alg.)")

    tabs = st.tabs(
        [
            "Resumen",
            "Cargar y ejecutar",
            "Horario semanal",
            "Frente de Pareto",
            "Tomador de decisiones",
            "Reglas y auditoría",
            "Método y datos",
            "Contingencias",
            "Explicación verificada",
            "Datos reales (México)",
        ]
    )
    with tabs[0]:
        _show_tab_resumen(view)
    with tabs[1]:
        _show_tab_cargar_ejecutar(view)
    with tabs[2]:
        _show_tab_horario(view)
    with tabs[3]:
        _show_tab_pareto(view)
    with tabs[4]:
        _show_tab_decisor(view)
    with tabs[5]:
        _show_tab_reglas(view)
    with tabs[6]:
        _show_tab_metodo(view)
        _show_escala_card()
    with tabs[7]:
        _show_tab_contingencias(view)
    with tabs[8]:
        _show_tab_explicacion(view)
    with tabs[9]:
        _show_tab_datos_reales(view)


if __name__ == "__main__":
    main()
