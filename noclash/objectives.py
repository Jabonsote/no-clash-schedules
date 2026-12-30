"""Seis objetivos a minimizar para la optimización multiobjetivo de horarios.

Todos los cálculos se hacen sobre la solución concreta; las cotas de
normalización dependen únicamente del tamaño de la instancia, nunca de la
corrida del optimizador.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable
from itertools import pairwise

import numpy as np

from .domain import (
    AFTERNOON_BLOCKS,
    LUNCH_BLOCK,
    MORNING_BLOCKS,
    Meeting,
    Schedule,
    SchoolInstance,
)
from .validator import _active_meetings, _blocks, _expected_enrollment, _is_lab_room

OBJECTIVE_NAMES: tuple[str, ...] = (
    "huecos_alumno",
    "preferencias_docente",
    "traslados",
    "equidad_carga",
    "eficiencia_salas",
    "fragilidad",
)

_LECTURE_BLOCKS: tuple[int, ...] = MORNING_BLOCKS + AFTERNOON_BLOCKS
_AVOIDED_PENALTY = 2.0
_PREFERRED_BONUS = -1.0
_SENIOR_PENALTY = 1.5
_SENIOR_THRESHOLD = 3
_SENIOR_EXTREME_BLOCKS = (MORNING_BLOCKS[0], AFTERNOON_BLOCKS[-1])


def _mean(values: Iterable[float]) -> float:
    data = list(values)
    return float(np.mean(data)) if data else 0.0


def _std(values: Iterable[float]) -> float:
    data = list(values)
    return float(np.std(data)) if data else 0.0


def _student_meetings(instance: SchoolInstance, meetings: list[Meeting]) -> dict[str, list[Meeting]]:
    groups = instance.group_map()
    result: dict[str, list[Meeting]] = defaultdict(list)
    for meeting in meetings:
        group = groups.get(meeting.group_id)
        if group is None:
            continue
        for student_id in group.student_ids:
            result[student_id].append(meeting)
    return result


def _by_key_day(meetings: list[Meeting], key_attr: str) -> dict[tuple[str, int], list[Meeting]]:
    result: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    for meeting in meetings:
        result[(getattr(meeting, key_attr), meeting.day)].append(meeting)
    return result


def _ordered(bucket: list[Meeting]) -> list[Meeting]:
    return sorted(bucket, key=lambda m: (m.block, m.session_id))


def _huecos_alumno(instance: SchoolInstance, meetings: list[Meeting]) -> float:
    has_students = bool(instance.students) and any(g.student_ids for g in instance.groups)
    if has_students:
        entities = _student_meetings(instance, meetings)
    else:
        entities = {g.id: [m for m in meetings if m.group_id == g.id] for g in instance.groups}

    gaps: list[float] = []
    for bucket in entities.values():
        by_day: dict[int, set[int]] = defaultdict(set)
        for meeting in bucket:
            by_day[meeting.day].update(b for b in _blocks(meeting) if b != LUNCH_BLOCK)
        for blocks in by_day.values():
            if len(blocks) >= 2:
                span = [b for b in range(min(blocks), max(blocks) + 1) if b != LUNCH_BLOCK]
                gaps.append(float(len(span) - len(blocks)))
    return _mean(gaps)


def _preferencias_docente(instance: SchoolInstance, meetings: list[Meeting]) -> float:
    professors = instance.professor_map()
    score = 0.0
    for meeting in meetings:
        professor = professors.get(meeting.professor_id)
        if professor is None:
            continue
        for block in _blocks(meeting):
            slot = (meeting.day, block)
            if slot in professor.avoided:
                score += _AVOIDED_PENALTY
            if slot in professor.preferred:
                score += _PREFERRED_BONUS
            if professor.seniority >= _SENIOR_THRESHOLD and block in _SENIOR_EXTREME_BLOCKS:
                score += _SENIOR_PENALTY
    return float(score)


def _traslados(instance: SchoolInstance, meetings: list[Meeting]) -> float:
    rooms = instance.room_map()
    changes = 0.0

    def count_building_changes(bucket: list[Meeting]) -> None:
        nonlocal changes
        ordered = _ordered(bucket)
        for first, second in pairwise(ordered):
            room_a = rooms.get(first.room_id)
            room_b = rooms.get(second.room_id)
            if room_a is not None and room_b is not None and room_a.building != room_b.building:
                changes += 1.0

    for bucket in _by_key_day(meetings, "professor_id").values():
        count_building_changes(bucket)

    student_meetings = _student_meetings(instance, meetings)
    student_day: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    for student_id, bucket in student_meetings.items():
        for meeting in bucket:
            student_day[(student_id, meeting.day)].append(meeting)
    for bucket in student_day.values():
        count_building_changes(bucket)

    for bucket in _by_key_day(meetings, "group_id").values():
        ordered = _ordered(bucket)
        changes += float(
            sum(1 for first, second in pairwise(ordered) if first.room_id != second.room_id)
        )
    return float(changes)


def _equidad_carga(instance: SchoolInstance, meetings: list[Meeting]) -> float:
    days_count = max(1, len(instance.days))
    daily_blocks = [
        len({b for m in meetings if m.day == day for b in _blocks(m)})
        for day in range(days_count)
    ]
    professor_blocks = [
        sum(m.duration for m in meetings if m.professor_id == professor.id)
        for professor in instance.professors
    ]
    return float(_std(daily_blocks) + _std(professor_blocks))


def _eficiencia_salas(
    instance: SchoolInstance,
    meetings: list[Meeting],
    forecast: dict[str, int] | None,
) -> float:
    rooms = instance.room_map()
    groups = instance.group_map()
    waste_terms: list[float] = []
    for meeting in meetings:
        room = rooms.get(meeting.room_id)
        group = groups.get(meeting.group_id)
        if room is None or group is None or room.capacity <= 0:
            continue
        expected = _expected_enrollment(group, forecast)
        waste = max(0.0, (room.capacity - expected) / room.capacity)
        weight = 2.0 if _is_lab_room(room) else 1.0
        waste_terms.append(weight * waste)

    total_lecture = max(1, len(_LECTURE_BLOCKS) * max(1, len(instance.days)))
    lab_idle = []
    for room in instance.rooms:
        if not _is_lab_room(room):
            continue
        used = len({b for m in meetings if m.room_id == room.id for b in _blocks(m)})
        lab_idle.append(1.0 - used / total_lecture)
    return float(_mean(waste_terms) + sum(lab_idle))


def _fragilidad(instance: SchoolInstance, meetings: list[Meeting]) -> float:
    room_terms: list[float] = []
    buildings: dict[str, list] = defaultdict(list)
    for room in instance.rooms:
        buildings[room.building].append(room)
    for block in _LECTURE_BLOCKS:
        occupied = {m.room_id for m in meetings if block in _blocks(m)}
        for building_rooms in buildings.values():
            free = sum(1 for room in building_rooms if room.id not in occupied)
            room_terms.append(1.0 / (1.0 + free))

    professor_blocks: dict[str, set[int]] = defaultdict(set)
    for meeting in meetings:
        professor_blocks[meeting.professor_id].update(_blocks(meeting))
    substitute_terms: list[float] = []
    for block in _LECTURE_BLOCKS:
        free_professors = sum(
            1 for professor in instance.professors if block not in professor_blocks.get(professor.id, set())
        )
        substitute_terms.append(1.0 / (1.0 + free_professors))

    return float(0.6 * _mean(room_terms) + 0.4 * _mean(substitute_terms))


def _fixed_bounds(instance: SchoolInstance) -> dict[str, tuple[float, float]]:
    n_days = max(1, len(instance.days))
    n_professors = max(1, len(instance.professors))
    total_blocks = sum(spec.duration for group in instance.groups for spec in group.sessions)
    n_labs = sum(1 for room in instance.rooms if _is_lab_room(room))

    professor_sessions: dict[str, int] = defaultdict(int)
    student_sessions: dict[str, int] = defaultdict(int)
    for group in instance.groups:
        professor_sessions[group.professor_id] += len(group.sessions)
        for student_id in group.student_ids:
            student_sessions[student_id] += len(group.sessions)

    max_changes = (
        sum(max(0, count - 1) for count in professor_sessions.values())
        + sum(max(0, count - 1) for count in student_sessions.values())
        + sum(max(0, len(group.sessions) - 1) for group in instance.groups)
    )
    max_daily_std = total_blocks * math.sqrt(n_days - 1) / n_days
    max_professor_std = total_blocks * math.sqrt(n_professors - 1) / n_professors

    return {
        "huecos_alumno": (0.0, float(max(1, len(_LECTURE_BLOCKS) - 2))),
        "preferencias_docente": (
            _PREFERRED_BONUS * total_blocks,
            (_AVOIDED_PENALTY + _SENIOR_PENALTY) * total_blocks,
        ),
        "traslados": (0.0, max(1.0, float(max_changes))),
        "equidad_carga": (0.0, max(1.0, max_daily_std + max_professor_std)),
        "eficiencia_salas": (0.0, 2.0 + n_labs),
        "fragilidad": (0.0, 1.0),
    }


def evaluate(
    instance: SchoolInstance,
    schedule: Schedule,
    forecast: dict[str, int] | None = None,
) -> dict[str, float]:
    """Calcula los seis objetivos crudos sobre el horario dado."""
    meetings = _active_meetings(schedule.meetings.values(), len(instance.days))
    return {
        "huecos_alumno": _huecos_alumno(instance, meetings),
        "preferencias_docente": _preferencias_docente(instance, meetings),
        "traslados": _traslados(instance, meetings),
        "equidad_carga": _equidad_carga(instance, meetings),
        "eficiencia_salas": _eficiencia_salas(instance, meetings, forecast),
        "fragilidad": _fragilidad(instance, meetings),
    }


def normalize(raw: dict[str, float], instance: SchoolInstance) -> dict[str, float]:
    """Normaliza cada objetivo a 0..1 con cotas fijas derivadas de la instancia."""
    bounds = _fixed_bounds(instance)
    result: dict[str, float] = {}
    for name in OBJECTIVE_NAMES:
        lower, upper = bounds[name]
        value = float(raw.get(name, 0.0))
        if not math.isfinite(value):
            value = lower
        span = upper - lower
        result[name] = 0.0 if span <= 1e-12 else float(min(1.0, max(0.0, (value - lower) / span)))
    return result


def objective_vector(
    instance: SchoolInstance,
    schedule: Schedule,
    forecast: dict[str, int] | None = None,
) -> list[float]:
    """Devuelve los objetivos normalizados en el orden de OBJECTIVE_NAMES."""
    normalized = normalize(evaluate(instance, schedule, forecast), instance)
    return [normalized[name] for name in OBJECTIVE_NAMES]


def weighted_score(
    instance: SchoolInstance,
    schedule: Schedule,
    weights: dict[str, float],
    forecast: dict[str, int] | None = None,
) -> float:
    """Suma ponderada de objetivos normalizados; menor es mejor."""
    normalized = normalize(evaluate(instance, schedule, forecast), instance)
    return float(sum(float(weights.get(name, 0.0)) * normalized[name] for name in OBJECTIVE_NAMES))
