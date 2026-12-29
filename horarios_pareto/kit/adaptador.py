"""Puente entre el JSON de un dominio cualquiera y ``SchoolInstance``.

El motor maduro (CP-SAT → LNS → NSGA-II, validador H01–H30 y ML de demanda)
no necesita saber si está ordenando clases, guardias o exámenes: solo habla
de ``Group``, ``Professor``, ``Student``, ``Room`` y ``SessionSpec``. Este
adaptador traditionaliza la configuración en ese lenguaje y, al terminar,
traduce el horario de vuelta a filas del dominio original.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from horarios_pareto import domain as D
from horarios_pareto.kit.schema import (
    DomainConfig,
    TaskSessionSpec,
    TaskSpec,
    _compatible_resources,
)
from horarios_pareto.validator import validate


def _slug(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
    return slug or "dominio"


def session_id(task_id: str, spec: TaskSessionSpec) -> str:
    """Identificador único y legible de una sesión dentro de la instancia."""
    return f"{task_id}-{spec.id}"


def _historical_records(config: DomainConfig, task_map: dict[str, TaskSpec]) -> list[D.HistoricalRecord]:
    """Convierte el historial opcional a ``HistoricalRecord`` para el ML de demanda."""
    records: list[D.HistoricalRecord] = []
    for entry in config.historical:
        payload: dict[str, Any] = (
            vars(entry) if isinstance(entry, D.HistoricalRecord) else dict(entry)
        )
        task = task_map.get(str(payload.get("group_id", "")))
        if task is None:
            continue
        enrolled = int(payload.get("enrolled", task.enrollment))
        prior = int(payload.get("prior_enrolled", enrolled))
        first_spec = task.sessions[0] if task.sessions else TaskSessionSpec("S1")
        compatible = _compatible_resources(config, task, first_spec)
        capacity = int(
            payload.get(
                "capacity",
                max((r.capacity for r in compatible), default=task.enrollment),
            )
        )
        records.append(
            D.HistoricalRecord(
                period=str(payload.get("period", "P1")),
                group_id=task.id,
                course_id=str(payload.get("course_id", task.id)),
                turno=str(payload.get("turno", task.turno)),
                semester=int(payload.get("semester", task.semester)),
                area=str(payload.get("area", task.category or config.domain)),
                capacity=capacity,
                enrolled=enrolled,
                prior_enrolled=prior,
                is_elective=bool(payload.get("is_elective", task.is_elective)),
            )
        )
    return records


def adaptar(config: DomainConfig) -> D.SchoolInstance:
    """Traduce un ``DomainConfig`` a la ``SchoolInstance`` que espera el motor."""
    rooms = [
        D.Room(
            id=r.id,
            name=r.name,
            capacity=int(r.capacity),
            building=r.site,
            equipment=tuple(str(e) for e in r.equipment),
            accessible=bool(r.accessible),
            turno=r.turno,
        )
        for r in config.resources
    ]
    professors = [
        D.Professor(
            id=a.id,
            name=a.name,
            department=a.group,
            unavailable=tuple((int(d), int(b)) for d, b in a.unavailable),
            preferred=tuple((int(d), int(b)) for d, b in a.preferred),
            avoided=tuple((int(d), int(b)) for d, b in a.avoided),
            max_blocks_day=int(a.max_blocks_day),
            max_blocks_week=int(a.max_blocks_week),
            home_building=a.home_site,
            seniority=int(a.seniority),
        )
        for a in config.actors
    ]
    students = [
        D.Student(
            id=p.id,
            turno=p.turno,
            needs_accessible=bool(p.needs_accessible),
            works=bool(p.works),
        )
        for p in config.participants
    ]
    courses = [
        D.Course(
            id=t.id,
            name=t.label,
            semester=int(t.semester),
            area=t.category or config.domain,
            is_elective=bool(t.is_elective),
            prerequisites=tuple(t.prerequisites),
            requires_lab=any(s.needs_lab for s in t.sessions) or bool(t.needs_lab),
            equipment=tuple(str(e) for e in t.equipment),
        )
        for t in config.tasks
    ]
    groups = [
        D.Group(
            id=t.id,
            course_id=t.id,
            turno=t.turno,
            professor_id=t.actor_id,
            enrollment=int(t.enrollment),
            min_enrollment=int(t.min_enrollment),
            student_ids=tuple(t.participant_ids),
            sessions=tuple(
                D.SessionSpec(
                    id=session_id(t.id, s),
                    duration=int(s.duration),
                    needs_lab=bool(s.needs_lab),
                )
                for s in t.sessions
            ),
        )
        for t in config.tasks
    ]
    events = [
        D.SchoolEvent(
            id=e.id,
            name=e.name,
            day=int(e.day),
            block=int(e.block),
            scope=e.scope,
            group_ids=tuple(e.group_ids),
        )
        for e in config.events
    ]
    task_map = {t.id: t for t in config.tasks}
    return D.SchoolInstance(
        id=f"kit-{_slug(config.domain)}-{_slug(config.name)}",
        name=config.name,
        rooms=rooms,
        professors=professors,
        courses=courses,
        groups=groups,
        students=students,
        events=events,
        historical=_historical_records(config, task_map),
        baseline={},  # sin línea base falsa: el kit no inventa un "antes" defectuoso
        block_times={int(k): tuple(v) for k, v in config.block_times.items()},
        days=tuple(config.days),
        seed=42,
    )


def desadaptar(
    instance: D.SchoolInstance,
    schedule: D.Schedule,
    config: DomainConfig,
) -> dict:
    """Convierte un ``Schedule`` en filas genéricas del dominio + auditoría H01–H30."""
    task_map = {t.id: t for t in config.tasks}
    groups = instance.group_map()
    courses = instance.course_map()
    times = instance.block_times
    rows: list[dict] = []
    for meeting in sorted(schedule.meetings.values(), key=lambda m: (m.day, m.block, m.room_id, m.session_id)):
        group = groups.get(meeting.group_id)
        task = task_map.get(meeting.group_id)
        course = courses.get(group.course_id) if group else None
        start = times.get(meeting.block, ("", ""))[0]
        # El bloque final aporta su hora de término, no su hora de inicio.
        end = times.get(meeting.end_block, ("", ""))[1]
        rows.append(
            {
                "task_id": meeting.group_id,
                "label": course.name if course else (task.label if task else meeting.group_id),
                "actor_id": meeting.professor_id,
                "resource_id": meeting.room_id,
                "day": meeting.day,
                "day_name": (
                    instance.days[meeting.day]
                    if 0 <= meeting.day < len(instance.days)
                    else str(meeting.day)
                ),
                "block": meeting.block,
                "block_label": f"B{meeting.block}",
                "time": f"{start}-{end}" if start and end else "",
                "duration": meeting.duration,
                "turno": group.turno if group else "",
                "participants": list(task.participant_ids) if task else [],
            }
        )
    report = validate(instance, schedule)
    return {
        "dominio": config.domain,
        "configuracion": config.name,
        "instancia_id": instance.id,
        "estrategia": schedule.strategy,
        "filas": rows,
        "validacion": report.to_dict(),
        "resumen": {
            "filas": len(rows),
            "tareas": len(config.tasks),
            "recursos_usados": len({row["resource_id"] for row in rows}),
            "violaciones": len(report.violations),
            "reglas_verificadas": report.hard_checked,
        },
    }
