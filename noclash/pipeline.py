"""Pipeline extremo a extremo: datos → ML de demanda → optimización → auditoría → JSON."""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .dl_surrogate import SurrogateResult, train_dl_surrogate
from .domain import Schedule, SchoolInstance, ValidationReport
from .generator import generate_instance
from .demand_ml import DemandResult, train_demand_model
from .objectives import (
    OBJECTIVE_NAMES,
    evaluate,
    objective_vector,
    weighted_score,
)
from .optimizer import OptimizationResult, optimize
from .validator import HARD_RULES, validate

logger = logging.getLogger(__name__)
DEFAULT_WEIGHTS = {name: 1.0 / len(OBJECTIVE_NAMES) for name in OBJECTIVE_NAMES}


@dataclass
class PipelineResult:
    """Contenedor de todas las etapas del pipeline."""

    instance: SchoolInstance
    demand: DemandResult
    optimization: OptimizationResult
    baseline_report: ValidationReport
    best_report: ValidationReport
    dl: SurrogateResult | None = None
    summary: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Serializa el resultado completo a tipos nativos de JSON."""
        instance = self.instance
        if not self.optimization.front:
            raise ValueError(
                "El frente de Pareto está vacío: no existe mejor solución ('best') para serializar; "
                f"motivo del optimizador: {self.optimization.metrics.get('reason', 'desconocido')}."
            )
        best = self.optimization.front[0]
        baseline_schedule = Schedule(instance.id, dict(instance.baseline), strategy="artesanal_simulado")
        baseline_raw = _safe_dict(
            lambda: evaluate(instance, baseline_schedule, forecast=self.demand.forecast),
            "objetivos crudos de la línea base",
        )
        best_raw = _safe_dict(
            lambda: evaluate(instance, best, forecast=self.demand.forecast),
            "objetivos crudos de la mejor solución",
        )
        baseline_vec = _safe_list(
            lambda: objective_vector(instance, baseline_schedule, forecast=self.demand.forecast),
            "vector objetivo de la línea base",
        )
        best_vec = _safe_list(
            lambda: objective_vector(instance, best, forecast=self.demand.forecast),
            "vector objetivo de la mejor solución",
        )
        baseline_score = _safe_float(
            lambda: weighted_score(instance, baseline_schedule, DEFAULT_WEIGHTS, forecast=self.demand.forecast),
            "puntuación de la línea base",
        )
        best_score = _safe_float(
            lambda: weighted_score(instance, best, DEFAULT_WEIGHTS, forecast=self.demand.forecast),
            "puntuación de la mejor solución",
        )

        def report_payload(report: ValidationReport, raw: dict, vec: list, score: float | None) -> dict:
            return {
                "valid": bool(report.valid),
                "total_violations": len(report.violations),
                "counts": dict(report.counts),
                "hard_checked": report.hard_checked,
                "raw_objectives": raw,
                "objective_vector": vec,
                "weighted_score": score,
            }

        metadata = {
            "instance_id": instance.id,
            "instance_name": instance.name,
            "seed": instance.seed,
        }
        data_summary = {
            "groups": len(instance.groups),
            "sessions": sum(len(g.sessions) for g in instance.groups),
            "professors": len(instance.professors),
            "rooms": len(instance.rooms),
            "students": len(instance.students),
            "courses": len(instance.courses),
            "events": len(instance.events),
            "hard_rules": len(HARD_RULES),
            "historical_records": len(instance.historical),
        }
        metrics = _plain(self.optimization.metrics)
        comparison = self.summary.get("comparison", {})
        return {
            "summary": self.summary,
            "metadata": metadata,
            "data_summary": data_summary,
            "demand": self.demand.to_dict(),
            "ml": self.demand.to_dict(),
            "dl": self.dl.to_dict() if self.dl else None,
            "optimization": metrics,
            "metrics": metrics,
            "technique_map": self.summary.get("technique_map", []),
            "hard_rules": dict(HARD_RULES),
            "objective_names": list(OBJECTIVE_NAMES),
            "front": _front_payload(instance, self.optimization),
            "best_meetings": _meeting_rows(instance, best, self.demand.forecast),
            "baseline": report_payload(self.baseline_report, baseline_raw, baseline_vec, baseline_score),
            "best": report_payload(self.best_report, best_raw, best_vec, best_score),
            "baseline_report": {**report_payload(self.baseline_report, baseline_raw, baseline_vec, baseline_score),
                                "violations": _violation_rows(self.baseline_report)},
            "best_report": {**report_payload(self.best_report, best_raw, best_vec, best_score),
                            "violations": _violation_rows(self.best_report)},
            "comparison": comparison,
            "baseline_vs_best": comparison,
            "baseline_violations": _violation_rows(self.baseline_report)[:40],
            "best_violations": _violation_rows(self.best_report),
        }


_SAFE_NUMERIC_ERRORS = (TypeError, ValueError, KeyError, AttributeError, ZeroDivisionError)


def _safe_float(fn, default: float | None = None, context: str = "métrica") -> float | None:
    try:
        value = float(fn())
    except _SAFE_NUMERIC_ERRORS as exc:
        logger.debug("No se pudo calcular %s: %s", context, exc)
        return default
    return value if math.isfinite(value) else default


def _safe_list(fn, context: str = "vector") -> list[float]:
    try:
        return [float(v) for v in fn()]
    except _SAFE_NUMERIC_ERRORS as exc:
        logger.debug("No se pudo calcular %s: %s", context, exc)
        return []


def _safe_dict(fn, context: str = "objetivos") -> dict[str, float]:
    try:
        return {str(k): float(v) for k, v in fn().items()}
    except _SAFE_NUMERIC_ERRORS as exc:
        logger.debug("No se pudo calcular %s: %s", context, exc)
        return {}


def _plain(value: Any) -> Any:
    """Convierte Structures y dataclasses en diccionarios/listas serializables."""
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


def _violation_rows(report: ValidationReport) -> list[dict]:
    return [
        {
            "rule": v.rule,
            "message": v.message,
            "session_ids": list(v.session_ids),
            "evidence": _plain(v.evidence),
        }
        for v in report.violations
    ]


def _front_payload(instance: SchoolInstance, optimization: OptimizationResult) -> list[dict]:
    rows = []
    for index, schedule in enumerate(optimization.front):
        meta = schedule.meta or {}
        vec = meta.get("objective_vector")
        if vec is None:
            vec = _safe_list(
                lambda schedule=schedule: objective_vector(instance, schedule, forecast=None),
                f"vector objetivo del frente #{index}",
            )
        raw = meta.get("raw_objectives")
        if raw is None:
            raw = _safe_dict(
                lambda schedule=schedule: evaluate(instance, schedule, forecast=None),
                f"objetivos crudos del frente #{index}",
            )
        rows.append(
            {
                "index": index,
                "strategy": schedule.strategy or str(meta.get("strategy", "")),
                "objective_vector": _plain(vec),
                "raw_objectives": _plain(raw),
                "weighted_score": _safe_float(
                    lambda meta=meta: meta.get("weighted_score", 0.0),
                    0.0,
                    f"puntuación del frente #{index}",
                ),
                "evaluations": meta.get("evaluations", 0),
            }
        )
    return rows


def _meeting_rows(instance: SchoolInstance, schedule: Schedule, forecast: dict[str, int]) -> list[dict]:
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    groups = instance.group_map()
    times = instance.block_times
    rows = []
    for meeting in sorted(schedule.meetings.values(), key=lambda m: (m.day, m.block, m.room_id)):
        group = groups.get(meeting.group_id)
        course = courses.get(group.course_id) if group else None
        professor = professors.get(meeting.professor_id)
        room = rooms.get(meeting.room_id)
        start = times.get(meeting.block, ("", ""))[0]
        end = times.get(meeting.end_block, ("", ""))[1]
        label = group.id if group else meeting.group_id
        subject = course.name if course else label
        rows.append(
            {
                "session_id": meeting.session_id,
                "group_id": meeting.group_id,
                "course_id": course.id if course else "",
                "course_name": course.name if course else "",
                "subject": subject,
                "group_label": label,
                "group_name": label,
                "turno": group.turno if group else "",
                "professor_id": meeting.professor_id,
                "professor_name": professor.name if professor else "",
                "room_id": meeting.room_id,
                "room_name": room.name if room else "",
                "building": room.building if room else "",
                "day": meeting.day,
                "day_name": instance.days[meeting.day] if 0 <= meeting.day < len(instance.days) else str(meeting.day),
                "block": meeting.block,
                "block_label": f"B{meeting.block}",
                "time": f"{start}-{end}" if start and end else "",
                "start": start,
                "end": end,
                "duration": meeting.duration,
                "enrollment": int(forecast.get(meeting.group_id, group.enrollment if group else 0)),
                "strategy": schedule.strategy,
            }
        )
    return rows


def _technique_map() -> list[dict[str, str]]:
    """Mapa de decisiones de técnicas en lenguaje llano."""
    return [
        {
            "etapa": "Pronóstico de matrícula",
            "tecnica": "ML tabular (LightGBM con corte temporal)",
            "por_que": "Aprende patrones de demanda por semestre, área, turno y matrícula previa, y se compara contra una baseline clara en el último periodo.",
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
            "tecnica": "MOEA (NSGA-III/SMS-EMOA / NSGA-III/SMS-EMOAI)",
            "por_que": "Busca un frente de soluciones no dominadas para que el decisor elija entre menos huecos, menos traslados y más preferencias docentes.",
            "cuando_no_usarla": "Si solo importa un único objetivo o se necesita una respuesta inmediata; un método voraz o un solo CP-SAT resuelve más barato.",
        },
        {
            "etapa": "Surrogate de evaluación multiobjetivo (DL medido)",
            "tecnica": "DL: MLP 2 capas con retropropagación y Adam (NumPy)",
            "por_que": "Entrena sobre horarios candidatos reales del optimizador para estimar los 6 objetivos y se compite contra LightGBM y la media en un corte de validación; si gana con margen, acelera el filtrado del MOEA.",
            "cuando_no_usarla": "Cuando no supera a LightGBM en el corte de validación (medición real en data/results.json) o no hay suficientes instancias etiquetadas; entonces se usa cómputo exacto y se documenta el resultado negativo.",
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
            "cuando_no_usarla": "Nunca para calcular horarios ni certificar factibilidad: puede inventar reglas o números. El código calcula, el LLM solo narra.",
        },
    ]


def run_pipeline(
    seed: int = 42,
    time_limit: float = 25.0,
    dl_samples: int = 320,
) -> PipelineResult:
    """Ejecuta todas las etapas y devuelve el resultado completo y auditable."""
    instance = generate_instance(seed)
    demand = train_demand_model(instance)
    forecast = demand.forecast
    optimization = optimize(instance, forecast=forecast, seed=seed, time_limit=time_limit)
    dl_result = train_dl_surrogate(instance, forecast=forecast, n_samples=dl_samples, seed=seed)

    baseline_schedule = Schedule(instance.id, dict(instance.baseline), strategy="artesanal_simulado")
    baseline_report = validate(instance, baseline_schedule, forecast=forecast)

    if not optimization.front:
        raise RuntimeError("El optimizador no devolvió ninguna solución en el frente de Pareto.")
    best = optimization.front[0]
    best_report = validate(instance, best, forecast=forecast)

    counts = {
        "groups": len(instance.groups),
        "sessions": sum(len(g.sessions) for g in instance.groups),
        "professors": len(instance.professors),
        "rooms": len(instance.rooms),
        "students": len(instance.students),
        "courses": len(instance.courses),
        "events": len(instance.events),
        "hard_rules": len(HARD_RULES),
        "historical_records": len(instance.historical),
    }
    metrics = _plain(optimization.metrics)
    runtime = _safe_float(
        lambda: optimization.runtime_s,
        float(metrics.get("runtime_s", 0.0)),
        "tiempo de optimización",
    )

    payload = PipelineResult(
        instance=instance,
        demand=demand,
        optimization=optimization,
        baseline_report=baseline_report,
        best_report=best_report,
        dl=dl_result,
        summary={},
    )
    data = payload.to_dict()
    n_base = len(baseline_report.violations)
    n_best = len(best_report.violations)
    payload.summary = {
        "instance_id": instance.id,
        "instance_name": instance.name,
        "seed": seed,
        "counts": counts,
        "ml": {
            "mae_model": demand.mae_model,
            "mae_baseline": demand.mae_baseline,
            "uses_model": demand.uses_model,
            "note": demand.note,
            "split_info": demand.split_info,
            "feature_importance": [
                [name, round(float(value), 6)] for name, value in demand.feature_importance
            ],
        },
        "dl": dl_result.to_dict(),
        "optimization": {
            **metrics,
            "runtime_s": runtime,
            "front_size": len(optimization.front),
            "validated": bool(optimization.validated),
            "baseline_strategies": {k: len(v) for k, v in optimization.baselines.items()},
        },
        "comparison": {
            "time_limit_s": float(time_limit),
            "optimization_runtime_s": runtime,
            "baseline": data["baseline"],
            "best": data["best"],
            "violations_before": n_base,
            "violations_after": n_best,
            "violations_reduced": n_base - n_best,
            "reduction_pct": round(100.0 * (n_base - n_best) / n_base, 2) if n_base else 0.0,
        },
        "technique_map": _technique_map(),
    }
    return payload


def export_results(result: PipelineResult, path: str | Path = "data/results.json") -> None:
    """Escribe un JSON UTF-8 autocontenido para la app y el sitio estático."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        json.dump(result.to_dict(), handle, ensure_ascii=False, indent=2)


def main() -> None:
    """Ejecuta el pipeline con la semilla por defecto y exporta los resultados."""
    result = run_pipeline()
    export_results(result)
    demand = result.demand
    summary = result.summary
    print(f"Instancia: {summary['instance_name']} ({summary['instance_id']}), semilla {summary['seed']}")
    print(
        f"Demanda: MAE modelo {demand.mae_model:.2f} vs baseline {demand.mae_baseline:.2f} "
        f"→ {'modelo' if demand.uses_model else 'baseline'}"
    )
    print(
        f"Violaciones: línea base {len(result.baseline_report.violations)} → "
        f"mejor {len(result.best_report.violations)}; frente de Pareto {len(result.optimization.front)} soluciones"
    )
    print(f"Tiempo de optimización: {result.optimization.runtime_s:.2f} s")
    if result.dl:
        print(
            f"DL surrogate: MAE media {result.dl.mae_baseline:.4f} | LightGBM "
            f"{result.dl.mae_lgbm:.4f} | MLP {result.dl.mae_dl:.4f} "
            f"→ {'adoptado' if result.dl.uses_dl else 'descartado'}"
        )
    print("Resultados exportados a data/results.json")


if __name__ == "__main__":
    main()
