"""Pronóstico tabular de matrícula con corte temporal y verificación honesta.

El modelo solo se adopta si supera al baseline ingenua en el último periodo
con un margen relativo mínimo; de lo contrario se usa el baseline y se explica.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from .domain import HistoricalRecord, SchoolInstance

try:
    from lightgbm.basic import LightGBMError

    _LGBM_FALLBACK_ERRORS: tuple[type[BaseException], ...] = (
        ImportError,
        ValueError,
        TypeError,
        RuntimeError,
        LightGBMError,
    )
except ImportError:
    _LGBM_FALLBACK_ERRORS = (ImportError, ValueError, TypeError, RuntimeError)

logger = logging.getLogger(__name__)
MIN_RELATIVE_GAIN = 0.02
SEED = 42
_LAB_TOKENS = ("lab", "laboratorio", "laboratorios")


@dataclass
class DemandResult:
    """Resultado del entrenamiento y del pronóstico de demanda."""

    mae_model: float
    mae_baseline: float
    uses_model: bool
    forecast: dict[str, int]
    feature_importance: list[tuple[str, float]] = field(default_factory=list)
    note: str = ""
    split_info: str = ""

    def to_dict(self) -> dict:
        return {
            "mae_model": round(self.mae_model, 4),
            "mae_baseline": round(self.mae_baseline, 4),
            "uses_model": self.uses_model,
            "forecast": dict(self.forecast),
            "feature_importance": [
                [name, round(float(value), 6)]
                for name, value in self.feature_importance
            ],
            "note": self.note,
            "split_info": self.split_info,
        }


def _period_sort_key(period: str) -> tuple:
    """Ordena periodos de forma natural (P1, P2, ..., P10 o 2023-1)."""
    import re

    parts = re.split(r"(\d+)", str(period))
    return tuple(int(p) if p.isdigit() else p.lower() for p in parts)


def _ordered_periods(records: list[HistoricalRecord]) -> list[str]:
    return sorted({r.period for r in records}, key=_period_sort_key)


def _lag_by_group(records: list[HistoricalRecord], periods: list[str]) -> dict[tuple[str, str], int]:
    """Valor de matrícula del grupo en el periodo inmediatamente anterior."""
    latest: dict[tuple[str, int], int] = {}
    for rec in records:
        p_idx = periods.index(rec.period)
        latest[(rec.group_id, p_idx)] = rec.enrolled
    return {
        (rec.group_id, rec.period): latest.get((rec.group_id, periods.index(rec.period) - 1), rec.prior_enrolled)
        for rec in records
    }


def _feature_names(areas: list[str], turnos: list[str]) -> list[str]:
    base = [
        "semester",
        "capacity",
        "prior_enrolled",
        "is_elective",
        "period_index",
        "enrolled_lag",
        "prior_ratio",
        "lag_ratio",
        "prior_to_lag",
    ]
    return base + [f"area_{a}" for a in areas] + [f"turno_{t}" for t in turnos]


def _feature_row(
    rec: HistoricalRecord,
    period_index: int,
    enrolled_lag: int,
    areas: list[str],
    turnos: list[str],
) -> list[float]:
    cap = max(float(rec.capacity), 1.0)
    prior = max(float(rec.prior_enrolled), 0.0)
    lag = max(float(enrolled_lag), 0.0)
    row = [
        float(rec.semester),
        cap,
        prior,
        float(bool(rec.is_elective)),
        float(period_index),
        lag,
        prior / cap,
        lag / cap,
        prior - lag,
    ]
    row.extend(1.0 if rec.area == a else 0.0 for a in areas)
    row.extend(1.0 if rec.turno == t else 0.0 for t in turnos)
    return row


def _frame(x: list[list[float]] | list[float], names: list[str]) -> pd.DataFrame:
    """Construye la tabla de features con nombres estables."""
    return pd.DataFrame(np.asarray(x, dtype=float), columns=names)


def _fit_model(x: pd.DataFrame, y: list[float]) -> tuple[Any, str]:
    """Entrena LightGBM con semilla fija; si falla, usa sklearn."""
    y_arr = np.asarray(y, dtype=float)
    try:
        from lightgbm import LGBMRegressor

        model = LGBMRegressor(
            n_estimators=50,
            learning_rate=0.06,
            max_depth=3,
            num_leaves=7,
            min_child_samples=5,
            subsample=1.0,
            colsample_bytree=1.0,
            reg_lambda=1.0,
            random_state=SEED,
            n_jobs=1,
            num_threads=1,
            force_col_wise=True,
            deterministic=True,
            feature_fraction_seed=SEED,
            bagging_seed=SEED,
            data_random_seed=SEED,
            verbosity=-1,
        )
        model.fit(x, y_arr)
        return model, "LightGBM"
    except _LGBM_FALLBACK_ERRORS as exc:
        logger.warning("LightGBM no disponible o falló (%s); se usa HistGradientBoostingRegressor", exc)
        from sklearn.ensemble import HistGradientBoostingRegressor

        model = HistGradientBoostingRegressor(
            max_iter=50,
            learning_rate=0.06,
            max_depth=3,
            min_samples_leaf=5,
            l2_regularization=1.0,
            random_state=SEED,
        )
        model.fit(x, y_arr)
        return model, "HistGradientBoostingRegressor"


def _importances(
    model: Any,
    x: pd.DataFrame,
    y: list[float],
    names: list[str],
) -> list[tuple[str, float]]:
    """Importancias de features, con respaldo por permutación si no expone atributo."""
    raw = getattr(model, "feature_importances_", None)
    if raw is None:
        from sklearn.metrics import mean_absolute_error

        base = mean_absolute_error(y, model.predict(x))
        scores = []
        for col in range(len(names)):
            perturbed = x.copy()
            perturbed.iloc[:, col] = np.roll(x.iloc[:, col].to_numpy(), 1)
            scores.append(max(0.0, mean_absolute_error(y, model.predict(perturbed)) - base))
        raw = scores
    total = float(sum(raw))
    weights = [float(v) / total for v in raw] if total > 0 else [0.0] * len(names)
    return sorted(zip(names, weights), key=lambda item: (-item[1], item[0]))


def _is_lab_room(room: Any) -> bool:
    """Criterio de aula de laboratorio coherente con H07 y el validador."""
    text = f"{room.id} {room.name} {' '.join(room.equipment)}".lower()
    return any(token in text for token in _LAB_TOKENS)


def _compatible_rooms(instance: SchoolInstance, group: Any) -> list[Any]:
    """Salas físicamente compatibles con TODAS las sesiones del grupo.

    Considera turno (H23), equipo del curso (H06), laboratorio si alguna sesión
    ``needs_lab`` o el curso ``requires_lab`` (H07) y accesibilidad de los
    alumnos del grupo (H16). El techo de matrícula debe salir de este conjunto
    y no del máximo global de aulas: un grupo con laboratorio no puede usar un
    aula de 45 lugares aunque pertenezca a su turno.
    """
    course = instance.course_map().get(group.course_id)
    students = instance.student_map()
    need_accessible = any(
        students[stid].needs_accessible for stid in group.student_ids if stid in students
    )
    need_lab = bool(course is not None and course.requires_lab) or any(
        spec.needs_lab for spec in group.sessions
    )
    course_equipment = {e.strip().lower() for e in (course.equipment if course is not None else ())}
    plain_equipment = {e for e in course_equipment if not any(t in e for t in _LAB_TOKENS)}
    lab_equipment = {e for e in course_equipment if any(t in e for t in _LAB_TOKENS)}

    compatible: list[Any] = []
    for room in instance.rooms:
        if room.turno != "MV" and group.turno not in room.turno:
            continue
        if need_accessible and not room.accessible:
            continue
        room_equipment = {e.strip().lower() for e in room.equipment}
        if not plain_equipment.issubset(room_equipment):
            continue
        lab_room = _is_lab_room(room)
        if need_lab:
            if not lab_room or not lab_equipment.issubset(room_equipment):
                continue
        elif lab_room:
            continue
        compatible.append(room)
    return compatible


def _capacity_bound(instance: SchoolInstance, group: Any) -> int:
    """Mayor aforo REAL entre las salas compatibles con el grupo (techo H05)."""
    compatible = _compatible_rooms(instance, group)
    return max((room.capacity for room in compatible), default=group.enrollment)


def _clip_forecast(
    instance: SchoolInstance,
    group: Any,
    value: float,
    clipped: list[str] | None = None,
) -> int:
    """Acota al techo real de salas compatibles y registra el recorte si ocurrió."""
    high = _capacity_bound(instance, group)
    low = min(group.min_enrollment, high)
    if clipped is not None and round(value) > high:
        clipped.append(f"{group.id} ({round(value)}→{high})")
    return round(min(max(value, float(low)), float(high)))


def _append_clip_note(note: str, clipped: list[str]) -> str:
    """Documenta en ``DemandResult.note`` cualquier recorte por aforo real."""
    if not clipped:
        return note
    sample = ", ".join(clipped[:6])
    more = f" y {len(clipped) - 6} más" if len(clipped) > 6 else ""
    return (
        f"{note} Recorte de aforo real en {len(clipped)} grupos ({sample}{more}): "
        "se aplicó min(...) contra la mayor sala compatible por turno, "
        "laboratorio y accesibilidad de sus alumnos."
    )


def train_demand_model(instance: SchoolInstance) -> DemandResult:
    """Entrena y audita el pronóstico de matrícula, devolviendo un forecast honesto."""
    records = sorted(
        instance.historical,
        key=lambda r: (_period_sort_key(r.period), r.group_id),
    )
    periods = _ordered_periods(records)
    areas = sorted({r.area for r in records})
    turnos = sorted({r.turno for r in records})
    names = _feature_names(areas, turnos)
    lags = _lag_by_group(records, periods)
    p_index = {p: i for i, p in enumerate(periods)}

    def matrix(rows: list[HistoricalRecord]) -> pd.DataFrame:
        return _frame(
            [
                _feature_row(r, p_index[r.period], lags[(r.group_id, r.period)], areas, turnos)
                for r in rows
            ],
            names,
        )

    def baseline(rows: list[HistoricalRecord]) -> list[float]:
        return [float(max(0, r.prior_enrolled)) for r in rows]

    if len(periods) < 2 or len(records) < 8:
        clipped: list[str] = []
        forecast = {
            g.id: _clip_forecast(instance, g, g.enrollment, clipped) for g in instance.groups
        }
        note = _append_clip_note(
            "No hay suficiente historial para un corte temporal válido; "
            "se usa la matrícula declarada de cada grupo como pronóstico.",
            clipped,
        )
        return DemandResult(
            mae_model=0.0,
            mae_baseline=0.0,
            uses_model=False,
            forecast=forecast,
            feature_importance=[],
            note=note,
            split_info=f"Periodos disponibles: {len(periods)}; filas: {len(records)}; sin división temporal.",
        )

    train_periods = periods[:-1]
    if len(train_periods) > 3:
        train_periods = train_periods[-3:]
    test_period = periods[-1]
    train_rows = [r for r in records if r.period in train_periods]
    test_rows = [r for r in records if r.period == test_period]
    y_train = [float(r.enrolled) for r in train_rows]
    y_test = [float(r.enrolled) for r in test_rows]

    model, model_name = _fit_model(matrix(train_rows), y_train)
    pred_test = [float(v) for v in model.predict(matrix(test_rows))]
    base_test = baseline(test_rows)
    mae_model = sum(abs(a - b) for a, b in zip(y_test, pred_test)) / len(y_test)
    mae_baseline = sum(abs(a - b) for a, b in zip(y_test, base_test)) / len(y_test)

    threshold = mae_baseline * (1.0 - MIN_RELATIVE_GAIN)
    uses_model = mae_baseline > 0 and mae_model < threshold
    split_info = (
        f"Corte temporal: entrena con {', '.join(train_periods)} "
        f"({len(train_rows)} filas) y evalúa en {test_period} ({len(test_rows)} filas); "
        f"{len(names)} features; modelo {model_name}."
    )

    if uses_model:
        all_rows = train_rows + test_rows
        final_model, final_name = _fit_model(matrix(all_rows), [float(r.enrolled) for r in all_rows])
        importance = _importances(final_model, matrix(all_rows), [float(r.enrolled) for r in all_rows], names)
        split_info = split_info.replace(model_name, final_name)
        note = (
            f"El modelo supera a la baseline en el último periodo con corte temporal "
            f"(MAE {mae_model:.2f} frente a {mae_baseline:.2f}, mejora superior al 2 %); "
            "se pronostica con el modelo y se acota a matrículas enteras factibles."
        )
    else:
        importance = []
        note = (
            f"El modelo no supera a la baseline con el margen exigido del 2 % "
            f"(MAE {mae_model:.2f} frente a {mae_baseline:.2f} en el último periodo); "
            "se descarta el modelo y el pronóstico usa únicamente el último valor "
            "conocido de matrícula, sin afirmar ventaja alguna."
        )

    latest: dict[str, HistoricalRecord] = {}
    for rec in records:
        latest[rec.group_id] = rec

    forecast: dict[str, int] = {}
    missing = 0
    clipped: list[str] = []
    for group in instance.groups:
        rec = latest.get(group.id)
        if rec is None:
            value = float(group.enrollment)
            missing += 1
        elif uses_model:
            next_index = len(periods)
            projected = HistoricalRecord(
                period="__pronostico__",
                group_id=rec.group_id,
                course_id=rec.course_id,
                turno=rec.turno,
                semester=rec.semester,
                area=rec.area,
                capacity=rec.capacity,
                enrolled=rec.enrolled,
                prior_enrolled=rec.enrolled,
                is_elective=rec.is_elective,
            )
            row = _feature_row(projected, next_index, rec.enrolled, areas, turnos)
            value = float(final_model.predict(_frame([row], names))[0])
        else:
            value = float(rec.enrolled)
        forecast[group.id] = _clip_forecast(instance, group, value, clipped)

    if missing:
        note += f" {missing} grupos sin historial usan su matrícula declarada."
    note = _append_clip_note(note, clipped)

    return DemandResult(
        mae_model=round(mae_model, 4),
        mae_baseline=round(mae_baseline, 4),
        uses_model=uses_model,
        forecast=forecast,
        feature_importance=importance,
        note=note,
        split_info=split_info,
    )
