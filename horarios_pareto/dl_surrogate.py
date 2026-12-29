"""Surrogate neuronal (DL) para estimar los 6 objetivos de un horario.

Entrena una red neuronal densa de dos capas ocultas con retropropagación y Adam
implementada en NumPy, sobre horarios candidatos reales generados por el
optimizador. Se compara en un corte de validación contra LightGBM y contra la
media; solo se adopta si supera a LightGBM con margen.
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .domain import TURNS, Meeting, Schedule, SchoolInstance
from .objectives import OBJECTIVE_NAMES, objective_vector
from .optimizer import build_cpsat_feasible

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
SEED = 42
TEST_FRACTION = 0.2
MIN_RELATIVE_GAIN = 0.02


@dataclass
class SurrogateResult:
    """Medición real del surrogate neuronal frente a baselines."""

    backend: str
    n_samples: int
    n_features: int
    valid_rate: float
    split_info: str
    mae_baseline: float
    mae_lgbm: float
    mae_dl: float
    r2_dl: float
    uses_dl: bool
    epochs: int
    train_loss_curve: list[float] = field(default_factory=list)
    val_loss_curve: list[float] = field(default_factory=list)
    per_objective_mae: dict[str, float] = field(default_factory=dict)
    note: str = ""

    def to_dict(self) -> dict:
        return {
            "backend": self.backend,
            "n_samples": self.n_samples,
            "n_features": self.n_features,
            "valid_rate": round(self.valid_rate, 4),
            "split_info": self.split_info,
            "mae_baseline": round(self.mae_baseline, 5),
            "mae_lgbm": round(self.mae_lgbm, 5),
            "mae_dl": round(self.mae_dl, 5),
            "r2_dl": round(self.r2_dl, 5),
            "uses_dl": self.uses_dl,
            "epochs": self.epochs,
            "train_loss_curve": [round(v, 6) for v in self.train_loss_curve],
            "val_loss_curve": [round(v, 6) for v in self.val_loss_curve],
            "per_objective_mae": {k: round(v, 5) for k, v in self.per_objective_mae.items()},
            "note": self.note,
        }


def _domains(instance: SchoolInstance, forecast: dict[str, int] | None):
    """Dominios reales (día, bloque, sala) derivados de las reglas duras."""
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    all_groups = instance.group_map()
    students = instance.student_map()
    blocked_all = {(e.day, e.block) for e in instance.events if e.scope == "all"}
    blocked_by_turno: dict[str, set[tuple[int, int]]] = {"M": set(), "V": set()}
    blocked_by_group: dict[str, set[tuple[int, int]]] = {}
    for event in instance.events:
        key = (event.day, event.block)
        if event.scope == "all":
            continue
        if event.scope in ("M", "V"):
            blocked_by_turno[event.scope].add(key)
        elif event.scope == "group":
            for gid in event.group_ids:
                blocked_by_group.setdefault(gid, set()).add(key)

    domains: dict[str, list[tuple[int, int, str]]] = {}
    for group in instance.groups:
        course = courses[group.course_id]
        professor = professors[group.professor_id]
        enrol = forecast.get(group.id, group.enrollment) if forecast else group.enrollment
        accessible = any(
            students[sid].needs_accessible for sid in group.student_ids if sid in students
        )
        allowed = TURNS[group.turno]
        for spec in group.sessions:
            options: list[tuple[int, int, str]] = []
            for day in range(len(instance.days)):
                for start in allowed:
                    blocks = tuple(range(start, start + spec.duration))
                    if blocks[-1] not in allowed:
                        continue
                    if any((day, b) in blocked_all for b in blocks):
                        continue
                    if any((day, b) in blocked_by_turno[group.turno] for b in blocks):
                        continue
                    if any((day, b) in blocked_by_group.get(group.id, set()) for b in blocks):
                        continue
                    if any((day, b) in professor.unavailable for b in blocks):
                        continue
                    for room in instance.rooms:
                        if room.capacity < enrol:
                            continue
                        if group.turno not in room.turno:
                            continue
                        if accessible and not room.accessible:
                            continue
                        if spec.needs_lab:
                            if not any(eq.startswith("lab_") for eq in room.equipment):
                                continue
                        elif course.requires_lab and any(eq.startswith("lab_") for eq in room.equipment):
                            continue
                        if course.equipment and not set(course.equipment).issubset(room.equipment):
                            continue
                        options.append((day, start, room.id))
            domains[spec.id] = options
    _ = all_groups, rooms
    return domains


def _candidate_schedules(
    instance: SchoolInstance,
    forecast: dict[str, int] | None,
    n_samples: int,
    seed: int,
) -> list[Schedule]:
    """Genera horarios candidatos reales por perturbación de una semilla factible."""
    seed_schedule = build_cpsat_feasible(instance, forecast=forecast, seed=seed, time_limit=30.0)
    if seed_schedule is None:
        return []
    domains = _domains(instance, forecast)
    session_map = instance.session_map()
    rng = random.Random(seed)
    candidates: list[Schedule] = [seed_schedule]
    seen = {_signature(seed_schedule)}
    attempts = 0
    while len(candidates) < n_samples and attempts < n_samples * 12:
        attempts += 1
        meetings = dict(seed_schedule.meetings)
        k = rng.randint(1, 5)
        for sid in rng.sample(list(domains), k):
            options = domains[sid]
            if not options:
                continue
            day, block, room_id = rng.choice(options)
            group, spec = session_map[sid]
            meetings[sid] = Meeting(
                session_id=sid,
                group_id=group.id,
                professor_id=group.professor_id,
                room_id=room_id,
                day=day,
                block=block,
                duration=spec.duration,
            )
        cand = Schedule(instance.id, meetings, strategy="perturbacion_surrogate")
        sig = _signature(cand)
        if sig in seen:
            continue
        seen.add(sig)
        candidates.append(cand)
    return candidates


def _signature(schedule: Schedule) -> frozenset:
    return frozenset(
        (m.session_id, m.day, m.block, m.room_id) for m in schedule.meetings.values()
    )


def _features(instance: SchoolInstance, schedule: Schedule) -> np.ndarray:
    """Vector de características estructurales del grafo asignación-aula-tiempo."""
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    group_map = instance.group_map()
    students = instance.student_map()
    meetings = list(schedule.meetings.values())

    prof_day: dict[tuple[str, int], int] = {}
    prof_week: dict[str, int] = {}
    for m in meetings:
        for b in m.blocks:
            prof_day[(m.professor_id, m.day)] = prof_day.get((m.professor_id, m.day), 0) + 1
        prof_week[m.professor_id] = prof_week.get(m.professor_id, 0) + m.duration

    node_rows: list[list[float]] = []
    for m in meetings:
        group = group_map[m.group_id]
        course = courses[group.course_id]
        room = rooms[m.room_id]
        professor = professors[m.professor_id]
        accessible = any(
            students[sid].needs_accessible for sid in group.student_ids if sid in students
        )
        row = [
            float(m.day) / 4.0,
            float(m.block) / 8.0,
            1.0 if group.turno == "M" else 0.0,
            float(m.duration - 1),
            room.capacity / 50.0,
            float(group.enrollment) / max(room.capacity, 1),
            1.0 if any(eq.startswith("lab_") for eq in room.equipment) else 0.0,
            1.0 if room.accessible else 0.0,
            1.0 if accessible else 0.0,
            1.0 if room.building == "A" else 0.0,
            1.0 if room.building == "B" else 0.0,
            1.0 if room.building == "L" else 0.0,
            prof_day.get((m.professor_id, m.day), 0) / 4.0,
            prof_week.get(m.professor_id, 0) / 12.0,
            float(group.enrollment) / 30.0,
            1.0 if any((m.day, b) in professor.avoided for b in m.blocks) else 0.0,
            1.0 if any((m.day, b) in professor.preferred for b in m.blocks) else 0.0,
            1.0 if course.is_elective else 0.0,
            1.0 if course.requires_lab else 0.0,
        ]
        node_rows.append(row)

    arr = np.asarray(node_rows, dtype=np.float64) if node_rows else np.zeros((1, 19))
    mean = arr.mean(axis=0)
    std = arr.std(axis=0)
    mx = arr.max(axis=0)
    day_counts = np.array([sum(1 for m in meetings if m.day == d) for d in range(5)], dtype=np.float64)
    day_counts /= max(len(meetings), 1)
    return np.concatenate([mean, std, mx, day_counts])


class _NeuralSurrogate:
    """MLP 19*3+5 -> 32 -> 16 -> 6 con ReLU y Adam."""

    def __init__(self, n_features: int, n_outputs: int, seed: int = SEED) -> None:
        rng = np.random.default_rng(seed)
        self.w1 = rng.normal(0, np.sqrt(2 / n_features), (n_features, 32))
        self.b1 = np.zeros(32)
        self.w2 = rng.normal(0, np.sqrt(2 / 32), (32, 16))
        self.b2 = np.zeros(16)
        self.w3 = rng.normal(0, np.sqrt(2 / 16), (16, n_outputs))
        self.b3 = np.zeros(n_outputs)
        self.x_mean = np.zeros(n_features)
        self.x_std = np.ones(n_features)
        self.y_mean = np.zeros(n_outputs)
        self.y_std = np.ones(n_outputs)

    def _forward(self, x: np.ndarray):
        z1 = x @ self.w1 + self.b1
        a1 = np.maximum(0.0, z1)
        z2 = a1 @ self.w2 + self.b2
        a2 = np.maximum(0.0, z2)
        return z1, a1, z2, a2, a2 @ self.w3 + self.b3

    def fit(
        self,
        x_train: np.ndarray,
        y_train: np.ndarray,
        x_val: np.ndarray,
        y_val: np.ndarray,
        epochs: int = 700,
        lr: float = 0.01,
        weight_decay: float = 1e-5,
        patience: int = 100,
    ) -> tuple[list[float], list[float], int]:
        self.x_mean = x_train.mean(axis=0)
        self.x_std = np.maximum(x_train.std(axis=0), 1e-6)
        self.y_mean = y_train.mean(axis=0)
        self.y_std = np.maximum(y_train.std(axis=0), 1e-6)
        xtr = (x_train - self.x_mean) / self.x_std
        ytr = (y_train - self.y_mean) / self.y_std
        n = len(xtr)
        params = [self.w1, self.b1, self.w2, self.b2, self.w3, self.b3]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        beta1, beta2, eps = 0.9, 0.999, 1e-8
        train_loss: list[float] = []
        val_loss: list[float] = []
        best = float("inf")
        best_state = None
        bad = 0
        ran = 0

        for epoch in range(1, epochs + 1):
            z1, a1, z2, a2, out = self._forward(xtr)
            error = (out - ytr) / n
            gw3 = a2.T @ error + weight_decay * self.w3
            gb3 = error.sum(axis=0)
            da2 = error @ self.w3.T
            dz2 = da2 * (z2 > 0)
            gw2 = a1.T @ dz2 + weight_decay * self.w2
            gb2 = dz2.sum(axis=0)
            da1 = dz2 @ self.w2.T
            dz1 = da1 * (z1 > 0)
            gw1 = xtr.T @ dz1 + weight_decay * self.w1
            gb1 = dz1.sum(axis=0)
            grads = [gw1, gb1, gw2, gb2, gw3, gb3]
            for i, (p, g) in enumerate(zip(params, grads)):
                m[i] = beta1 * m[i] + (1 - beta1) * g
                v[i] = beta2 * v[i] + (1 - beta2) * (g * g)
                mhat = m[i] / (1 - beta1 ** epoch)
                vhat = v[i] / (1 - beta2 ** epoch)
                p -= lr * mhat / (np.sqrt(vhat) + eps)
            if epoch % 5 == 0 or epoch == 1:
                tr_loss = float(np.mean((out - ytr) ** 2))
                va_loss = float(np.mean((self.predict(x_val) - y_val) ** 2))
                train_loss.append(tr_loss)
                val_loss.append(va_loss)
                ran = epoch
                if va_loss < best - 1e-7:
                    best = va_loss
                    best_state = [p.copy() for p in params]
                    bad = 0
                else:
                    bad += 5
                    if bad >= patience:
                        break
        if best_state is not None:
            for p, state in zip(params, best_state):
                p[:] = state
        return train_loss, val_loss, ran

    def predict(self, x: np.ndarray) -> np.ndarray:
        xr = (x - self.x_mean) / self.x_std
        return self._forward(xr)[-1] * self.y_std + self.y_mean


def train_dl_surrogate(
    instance: SchoolInstance,
    forecast: dict[str, int] | None = None,
    n_samples: int = 320,
    seed: int = SEED,
) -> SurrogateResult:
    """Entrena y evalúa el surrogate neuronal contra LightGBM y la media."""
    candidates = _candidate_schedules(instance, forecast, n_samples, seed)
    if len(candidates) < 40:
        return SurrogateResult(
            backend="numpy-mlp",
            n_samples=len(candidates),
            n_features=0,
            valid_rate=0.0,
            split_info="sin candidatos suficientes",
            mae_baseline=float("nan"),
            mae_lgbm=float("nan"),
            mae_dl=float("nan"),
            r2_dl=float("nan"),
            uses_dl=False,
            epochs=0,
            note="No se generaron suficientes horarios candidatos para entrenar DL.",
        )

    from .validator import validate

    x = np.asarray([_features(instance, s) for s in candidates], dtype=np.float64)
    y = np.asarray([objective_vector(instance, s, forecast=forecast) for s in candidates], dtype=np.float64)
    valid_rate = sum(1 for s in candidates if validate(instance, s, forecast).valid) / len(candidates)

    rng = np.random.default_rng(seed)
    order = rng.permutation(len(candidates))
    n_test = max(1, round(len(candidates) * TEST_FRACTION))
    test_idx, train_idx = order[:n_test], order[n_test:]
    x_train, y_train = x[train_idx], y[train_idx]
    x_test, y_test = x[test_idx], y[test_idx]
    feature_names = [f"feat_{k:02d}" for k in range(x.shape[1])]
    x_train_frame = pd.DataFrame(x_train, columns=feature_names)
    x_test_frame = pd.DataFrame(x_test, columns=feature_names)

    mae_baseline = float(np.mean(np.abs(y_train.mean(axis=0) - y_test)))
    pred_baseline = np.tile(y_train.mean(axis=0), (len(y_test), 1))

    try:
        from lightgbm import LGBMRegressor

        pred_lgbm = np.zeros_like(y_test)
        for j in range(y.shape[1]):
            model = LGBMRegressor(
                n_estimators=80,
                max_depth=4,
                learning_rate=0.08,
                verbosity=-1,
                random_state=seed,
                n_jobs=1,
            )
            model.fit(x_train_frame, y_train[:, j])
            pred_lgbm[:, j] = model.predict(x_test_frame)
        mae_lgbm = float(np.mean(np.abs(pred_lgbm - y_test)))
    except _LGBM_FALLBACK_ERRORS as exc:
        logger.warning("LightGBM del surrogate falló (%s); se compara contra la baseline", exc)
        pred_lgbm = pred_baseline
        mae_lgbm = mae_baseline

    net = _NeuralSurrogate(x.shape[1], y.shape[1], seed=seed)
    train_loss, val_loss, epochs = net.fit(x_train, y_train, x_test, y_test)
    pred_dl = net.predict(x_test)
    mae_dl = float(np.mean(np.abs(pred_dl - y_test)))
    r2_dl = 1 - float(np.sum((y_test - pred_dl) ** 2) / np.sum((y_test - y_test.mean(axis=0)) ** 2))
    uses_dl = mae_dl < mae_lgbm * (1 - MIN_RELATIVE_GAIN) and mae_dl < mae_baseline
    per_objective = {
        name: round(float(np.mean(np.abs(pred_dl[:, j] - y_test[:, j]))), 5)
        for j, name in enumerate(OBJECTIVE_NAMES)
    }
    if uses_dl:
        note = (
            "El MLP supera a LightGBM en el corte de validación sobre horarios reales "
            "generados por el optimizador; puede usarse como sustituto rápido de evaluación "
            "dentro del MOEA."
        )
    else:
        note = (
            "Con este conjunto de horarios el MLP no supera a LightGBM (MAE "
            f"{mae_dl:.4f} vs {mae_lgbm:.4f}); se descarta para evaluación y se usa "
            "LightGBM/el cómputo exacto. DL sí conviene con muchas escuelas, grafos grandes "
            "y etiquetas reales de calidad, no con una sola instancia sintética."
        )
    return SurrogateResult(
        backend="numpy-mlp (Adam, retropropagación)",
        n_samples=len(candidates),
        n_features=x.shape[1],
        valid_rate=valid_rate,
        split_info=f"{len(train_idx)} entrenamiento / {len(test_idx)} validación (semilla {seed})",
        mae_baseline=mae_baseline,
        mae_lgbm=mae_lgbm,
        mae_dl=mae_dl,
        r2_dl=r2_dl,
        uses_dl=uses_dl,
        epochs=epochs,
        train_loss_curve=train_loss,
        val_loss_curve=val_loss,
        per_objective_mae=per_objective,
        note=note,
    )


def main() -> None:
    from .generator import generate_instance
    from .ml_demanda import train_demand_model

    instance = generate_instance()
    demand = train_demand_model(instance)
    result = train_dl_surrogate(instance, forecast=demand.forecast)
    print(result.note)
    print(
        f"MAE media={result.mae_baseline:.4f} | LightGBM={result.mae_lgbm:.4f} "
        f"| MLP={result.mae_dl:.4f} | R2={result.r2_dl:.4f} | usa_dl={result.uses_dl}"
    )


if __name__ == "__main__":
    main()
