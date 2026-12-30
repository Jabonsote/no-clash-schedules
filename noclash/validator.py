"""Reglas duras del problema de horarios de una preparatoria de dos turnos.

Toda regla es un muro infranqueable: nunca se traduce a penalización en los
objetivos. ``validate`` recorre cada una y devuelve evidencia concreta.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import pairwise

from .domain import (
    AFTERNOON_BLOCKS,
    ALL_BLOCKS,
    LUNCH_BLOCK,
    MORNING_BLOCKS,
    TURNS,
    Group,
    Meeting,
    Room,
    Schedule,
    SchoolEvent,
    SchoolInstance,
    ValidationReport,
    Violation,
)

HARD_RULES: dict[str, str] = {
    "H01": "Cada sesión del catálogo se asigna exactamente una vez con día, bloque, duración y referencias válidos.",
    "H02": "Ninguna sala tiene dos sesiones simultáneas en un mismo día (incluye sesiones de 2 bloques).",
    "H03": "Ningún docente imparte dos sesiones simultáneas en un mismo día (incluye sesiones de 2 bloques).",
    "H04": "Ningún grupo tiene dos sesiones simultáneas en un mismo día (incluye sesiones de 2 bloques).",
    "H05": "El aforo de la sala es mayor o igual que la matrícula esperada del grupo (forecast o group.enrollment).",
    "H06": "El equipo académico requerido por el curso está presente en la sala asignada.",
    "H07": "Una sesión needs_lab usa aula de laboratorio con su equipo y 2 bloques contiguos; ninguna sesión de curso sin laboratorio usa aula de laboratorio.",
    "H08": "Ninguna sesión de un docente cae en sus bloques unavailable.",
    "H09": "La carga de un docente no supera max_blocks_day ni max_blocks_week.",
    "H10": "Ninguna sesión se programa durante un SchoolEvent aplicable (all, turno del grupo o group_ids).",
    "H11": "Cada sesión usa únicamente bloques de TURNS[group.turno] y nunca el bloque 4.",
    "H12": "Buffer entre turnos: una sala no encadena sesión M que termina en bloque 3 con sesión V que inicia en bloque 5.",
    "H13": "Un docente no cambia de edificio entre sesiones en bloques consecutivos del mismo día.",
    "H14": "Ningún alumno aparece en dos sesiones simultáneas derivadas de group.student_ids.",
    "H15": "Ningún alumno supera 6 bloques lectivos en un mismo día.",
    "H16": "Si un alumno needs_accessible, todas sus sesiones ocurren en aulas accessible.",
    "H17": "Colchón de al menos 1 aula libre por edificio y bloque lectivo compatible.",
    "H18": "Una sesión de 2 bloques no cruza el bloque 4 ni cambia de turno.",
    "H19": "Todo grupo de semestre > 1 tiene en el catálogo los cursos de su tronco (Course.prerequisites).",
    "H20": "Ningún grupo se imparte en un turno distinto al de sus alumnos.",
    "H21": "La matrícula esperada alcanza min_enrollment para mantener abierto el grupo.",
    "H22": "El docente pertenece al catálogo y no acumula 2 o más cambios de edificio en un día.",
    "H23": "La sala tiene turno compatible con el turno del grupo.",
    "H24": "Ningún grupo tiene más de 3 sesiones en un mismo día.",
    "H25": "Los grupos de 3er semestre tienen al menos un día sin clase.",
    "H26": "El bloque 4 (receso de comida y limpieza) permanece libre de clases.",
    "H27": "Ninguna sala supera 6 bloques lectivos ocupados en un mismo día.",
    "H28": "Todo docente tiene al menos un día sin clase en la semana.",
    "H29": "Los alumnos de 1er semestre no cambian de edificio en bloques consecutivos del mismo día.",
    "H30": "Ningún aula de laboratorio imparte más de 2 sesiones de laboratorio en un mismo día.",
}

_LECTURE_BLOCKS: tuple[int, ...] = MORNING_BLOCKS + AFTERNOON_BLOCKS
_LAB_TOKENS = ("lab", "laboratorio", "laboratorios")
_MAX_DAILY_STUDENT_BLOCKS = 6
_MAX_DAILY_GROUP_SESSIONS = 3
_MAX_DAILY_ROOM_BLOCKS = 6
_MAX_DAILY_LAB_SESSIONS = 2
_MAX_DAILY_PROFESSOR_BUILDING_CHANGES = 1
_MIN_FREE_ROOMS = 1
_BUFFER_TURNOS = 2
_MIN_FREE_DAYS_PROFESSOR = 1


@dataclass
class ValidationReportConPerfil(ValidationReport):
    """Reporte con la firma del perfil activo para auditoría y bitácora.

    Hereda de ``ValidationReport`` y conserva intactas todas sus claves en
    ``to_dict()``; añade ``perfil`` y ``reglas_despachadas`` solo cuando se
    validó bajo un perfil explícito.
    """

    perfil: str | None = None
    reglas_despachadas: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        data = super().to_dict()
        if self.perfil is not None:
            data["perfil"] = self.perfil
            data["reglas_despachadas"] = list(self.reglas_despachadas)
        return data


def _blocks(meeting: Meeting) -> tuple[int, ...]:
    if meeting.duration < 1:
        return ()
    return tuple(range(meeting.block, meeting.block + meeting.duration))


def _active_meetings(meetings: Iterable[Meeting], days_count: int) -> list[Meeting]:
    result = []
    for meeting in meetings:
        blocks = _blocks(meeting)
        if (
            isinstance(meeting.day, int)
            and 0 <= meeting.day < days_count
            and blocks
            and all(block in ALL_BLOCKS for block in blocks)
        ):
            result.append(meeting)
    return result


def _expected_enrollment(group: Group, forecast: dict[str, int] | None) -> float:
    if forecast is not None and group.id in forecast:
        try:
            return float(forecast[group.id])
        except (TypeError, ValueError):
            pass
    return float(group.enrollment)


def _is_lab_room(room: Room) -> bool:
    if "lab" in room.id.lower() or "lab" in room.name.lower():
        return True
    return any(token in equipment.lower() for equipment in room.equipment for token in _LAB_TOKENS)


def _is_lab_equipment(equipment: str) -> bool:
    return any(token in equipment.lower() for token in _LAB_TOKENS)


def _event_applies(event: SchoolEvent, group: Group) -> bool:
    scope = (event.scope or "all").strip().lower()
    if group.id in event.group_ids:
        return True
    if scope in ("all", "*", "todos", "general"):
        return True
    if scope in TURNS or scope in ("turno_m", "turno_v", "m", "v"):
        return group.turno == scope[-1].upper()
    if scope in ("group", "group_ids", "groups", "grupo", "grupos"):
        return group.id in event.group_ids
    return scope == group.turno


def _occupied_rooms(meetings: Iterable[Meeting], block: int) -> dict[str, Meeting]:
    return {m.room_id: m for m in meetings if block in _blocks(m)}


def _session_ids(meetings: Iterable[Meeting]) -> tuple[str, ...]:
    return tuple(sorted({m.session_id for m in meetings}))


def validate(
    instance: SchoolInstance,
    schedule: Schedule,
    forecast: dict[str, int] | None = None,
    perfil: dict | None = None,
) -> ValidationReport:
    """Valida un horario contra las 30 reglas duras y devuelve un reporte detallado.

    Con ``perfil=None`` el comportamiento es idéntico al contrato base. Cuando se
    entrega un perfil (dict o ``PerfilReglas``), sus parámetros sustituyen los
    límites declarados y ``reglas_despachadas`` omite únicamente las reglas
    permitidas; H01–H05 nunca se desactivan.
    """
    params: dict[str, int] = {}
    disabled: frozenset[str] = frozenset()
    nombre_perfil: str | None = None
    if perfil is not None:
        from .profiles import PerfilReglas, cargar_perfil, validar_perfil

        perfil_obj = cargar_perfil(perfil) if not isinstance(perfil, PerfilReglas) else perfil
        errores = validar_perfil(perfil_obj)
        if errores:
            raise ValueError("Perfil de reglas inválido: " + "; ".join(errores))
        params = {k: int(v) for k, v in perfil_obj.parametros.items()}
        disabled = frozenset(perfil_obj.reglas_despachadas)
        nombre_perfil = perfil_obj.nombre

    active_rules = tuple(code for code in HARD_RULES if code not in disabled)
    max_daily_student_blocks = params.get("max_daily_student_blocks", _MAX_DAILY_STUDENT_BLOCKS)
    max_daily_group_sessions = params.get("max_daily_group_sessions", _MAX_DAILY_GROUP_SESSIONS)
    max_daily_room_blocks = params.get("max_daily_room_blocks", _MAX_DAILY_ROOM_BLOCKS)
    max_daily_lab_sessions = params.get("max_daily_lab_sessions", _MAX_DAILY_LAB_SESSIONS)
    max_daily_professor_building_changes = params.get(
        "max_daily_professor_building_changes", _MAX_DAILY_PROFESSOR_BUILDING_CHANGES
    )
    min_free_rooms = params.get("min_free_rooms", _MIN_FREE_ROOMS)
    buffer_turnos = params.get("buffer_turnos", _BUFFER_TURNOS)
    min_free_days_professor = params.get("min_free_days_professor", _MIN_FREE_DAYS_PROFESSOR)
    max_blocks_day_param = params.get("max_blocks_day")
    max_blocks_week_param = params.get("max_blocks_week")

    findings: dict[str, list[Violation]] = {code: [] for code in HARD_RULES}

    def add(rule: str, message: str, session_ids: Iterable[str] = (), evidence: dict | None = None) -> None:
        if rule in disabled:
            return
        findings[rule].append(
            Violation(
                rule=rule,
                message=message,
                session_ids=tuple(sorted(set(session_ids))),
                evidence=evidence or {},
            )
        )

    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    groups = instance.group_map()
    session_map = instance.session_map()
    students = instance.student_map()
    days_count = len(instance.days)

    entries = list(schedule.meetings.items())
    meetings = [m for _, m in entries]
    active = _active_meetings(meetings, days_count)

    by_session_id: dict[str, list[Meeting]] = defaultdict(list)
    for key, meeting in entries:
        by_session_id[meeting.session_id].append(meeting)
        if key != meeting.session_id:
            add(
                "H01",
                f"La clave '{key}' no coincide con Meeting.session_id '{meeting.session_id}'.",
                [meeting.session_id],
                {"dict_key": key, "session_id": meeting.session_id},
            )

    if schedule.instance_id != instance.id:
        add(
            "H01",
            f"Schedule.instance_id '{schedule.instance_id}' no coincide con instance.id '{instance.id}'.",
            evidence={"schedule_instance_id": schedule.instance_id, "instance_id": instance.id},
        )

    for session_id, (group, spec) in session_map.items():
        assigned = by_session_id.get(session_id, [])
        if not assigned:
            add(
                "H01",
                f"La sesión '{session_id}' no está asignada.",
                [session_id],
                {"group_id": group.id, "duration": spec.duration, "needs_lab": spec.needs_lab},
            )
        elif len(assigned) > 1:
            add(
                "H01",
                f"La sesión '{session_id}' está asignada {len(assigned)} veces.",
                [session_id],
                {"assignments": [m.__dict__ for m in assigned]},
            )

    for meeting in meetings:
        spec_pair = session_map.get(meeting.session_id)
        if spec_pair is None:
            add(
                "H01",
                f"La sesión '{meeting.session_id}' no existe en el catálogo de la instancia.",
                [meeting.session_id],
                {"meeting": meeting.__dict__},
            )
            continue
        group, spec = spec_pair
        problems = []
        if meeting.duration != spec.duration:
            problems.append(f"duración {meeting.duration} != {spec.duration}")
        if meeting.group_id != group.id:
            problems.append(f"grupo '{meeting.group_id}' != '{group.id}'")
        if meeting.professor_id != group.professor_id:
            problems.append(f"docente '{meeting.professor_id}' != '{group.professor_id}'")
        if not isinstance(meeting.day, int) or not 0 <= meeting.day < days_count:
            problems.append(f"día {meeting.day} fuera de 0..{days_count - 1}")
        if not isinstance(meeting.block, int) or meeting.block not in ALL_BLOCKS:
            problems.append(f"bloque {meeting.block} fuera de {list(ALL_BLOCKS)}")
        if meeting.duration < 1 or any(b not in ALL_BLOCKS for b in _blocks(meeting)):
            problems.append(f"bloques {_blocks(meeting)} fuera de {list(ALL_BLOCKS)}")
        if problems:
            add(
                "H01",
                f"La sesión '{meeting.session_id}' tiene datos inválidos: {'; '.join(problems)}.",
                [meeting.session_id],
                {"problems": problems, "meeting": meeting.__dict__},
            )

    occupancy: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    professor_day: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    group_day: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    for meeting in active:
        occupancy[(meeting.room_id, meeting.day)].append(meeting)
        professor_day[(meeting.professor_id, meeting.day)].append(meeting)
        group_day[(meeting.group_id, meeting.day)].append(meeting)

    for (room_id, day), bucket in occupancy.items():
        for i, first in enumerate(bucket):
            for second in bucket[i + 1 :]:
                overlap = sorted(set(_blocks(first)) & set(_blocks(second)))
                if overlap:
                    add(
                        "H02",
                        f"Traslape de sala '{room_id}' el día {day} en bloques {overlap}.",
                        [first.session_id, second.session_id],
                        {"room_id": room_id, "day": day, "overlap": overlap, "blocks": [_blocks(first), _blocks(second)]},
                    )

    for (professor_id, day), bucket in professor_day.items():
        for i, first in enumerate(bucket):
            for second in bucket[i + 1 :]:
                overlap = sorted(set(_blocks(first)) & set(_blocks(second)))
                if overlap:
                    add(
                        "H03",
                        f"Traslape del docente '{professor_id}' el día {day} en bloques {overlap}.",
                        [first.session_id, second.session_id],
                        {"professor_id": professor_id, "day": day, "overlap": overlap, "blocks": [_blocks(first), _blocks(second)]},
                    )

    for (group_id, day), bucket in group_day.items():
        for i, first in enumerate(bucket):
            for second in bucket[i + 1 :]:
                overlap = sorted(set(_blocks(first)) & set(_blocks(second)))
                if overlap:
                    add(
                        "H04",
                        f"Traslape de sesiones del grupo '{group_id}' el día {day} en bloques {overlap}.",
                        [first.session_id, second.session_id],
                        {"group_id": group_id, "day": day, "overlap": overlap, "blocks": [_blocks(first), _blocks(second)]},
                    )

    for meeting in active:
        group = groups.get(meeting.group_id)
        room = rooms.get(meeting.room_id)
        session_id = meeting.session_id
        if group is not None and room is not None:
            expected = _expected_enrollment(group, forecast)
            if room.capacity < expected:
                add(
                    "H05",
                    f"Aforo insuficiente en '{room.id}' ({room.capacity}) para matrícula esperada {expected:g} del grupo '{group.id}'.",
                    [session_id],
                    {
                        "group_id": group.id,
                        "room_id": room.id,
                        "capacity": room.capacity,
                        "expected_enrollment": expected,
                        "source": "forecast" if forecast is not None and group.id in forecast else "group.enrollment",
                    },
                )

            spec_pair = session_map.get(session_id)
            course = courses.get(group.course_id)
            if course is not None:
                available_equipment = {e.strip().lower() for e in room.equipment}
                required = {
                    e.strip().lower()
                    for e in course.equipment
                    if not _is_lab_equipment(e)
                }
                missing = sorted(required - available_equipment)
                if missing:
                    add(
                        "H06",
                        f"Falta equipo {missing} en '{room.id}' para el curso '{course.id}'.",
                        [session_id],
                        {
                            "group_id": group.id,
                            "course_id": course.id,
                            "room_id": room.id,
                            "missing_equipment": missing,
                            "room_equipment": sorted(available_equipment),
                        },
                    )

            spec = spec_pair[1] if spec_pair is not None else None
            needs_lab = bool(spec.needs_lab) if spec is not None else False
            blocks = _blocks(meeting)
            contiguous = len(blocks) == meeting.duration and all(
                b + 1 == blocks[i + 1] for i, b in enumerate(blocks[:-1])
            )
            if needs_lab:
                lab_problems = []
                if not _is_lab_room(room):
                    lab_problems.append("sala sin equipo de laboratorio")
                required_lab = {
                    e.strip().lower()
                    for e in (course.equipment if course is not None else ())
                    if _is_lab_equipment(e)
                }
                available_equipment = {e.strip().lower() for e in room.equipment}
                missing_lab = sorted(required_lab - available_equipment)
                if missing_lab:
                    lab_problems.append(f"falta equipo de laboratorio {missing_lab}")
                if meeting.duration != 2:
                    lab_problems.append(f"duración {meeting.duration} != 2")
                if not contiguous:
                    lab_problems.append("bloques no contiguos")
                if LUNCH_BLOCK in blocks:
                    lab_problems.append("cruza el bloque 4")
                if lab_problems:
                    add(
                        "H07",
                        f"La sesión de laboratorio '{session_id}' incumple: {'; '.join(lab_problems)}.",
                        [session_id],
                        {
                            "group_id": group.id,
                            "room_id": room.id,
                            "blocks": list(blocks),
                            "duration": meeting.duration,
                            "missing_lab_equipment": missing_lab,
                            "problems": lab_problems,
                        },
                    )
            elif _is_lab_room(room) and not (course is not None and course.requires_lab):
                add(
                    "H07",
                    f"La sesión sin laboratorio '{session_id}' usa el aula de laboratorio '{room.id}'.",
                    [session_id],
                    {"group_id": group.id, "room_id": room.id, "blocks": list(blocks)},
                )

            allowed = set(TURNS.get(group.turno, ()))
            wrong = [b for b in blocks if b not in allowed or b == LUNCH_BLOCK]
            if wrong or not allowed:
                add(
                    "H11",
                    f"La sesión '{session_id}' del turno '{group.turno}' usa bloques fuera de {sorted(allowed)}: {wrong}.",
                    [session_id],
                    {"group_id": group.id, "turno": group.turno, "allowed": sorted(allowed), "wrong_blocks": wrong},
                )

            if room.turno != "MV" and group.turno not in room.turno:
                add(
                    "H23",
                    f"La sala '{room.id}' (turno '{room.turno}') no es compatible con el turno '{group.turno}' del grupo '{group.id}'.",
                    [session_id],
                    {"room_id": room.id, "room_turno": room.turno, "group_id": group.id, "group_turno": group.turno},
                )

        professor = professors.get(meeting.professor_id)
        if professor is not None:
            blocked = sorted(
                {(d, b) for d, b in professor.unavailable if d == meeting.day and b in _blocks(meeting)}
            )
            if blocked:
                add(
                    "H08",
                    f"El docente '{professor.id}' tiene indisponibilidad en {blocked} durante '{session_id}'.",
                    [session_id],
                    {"professor_id": professor.id, "day": meeting.day, "blocks": list(_blocks(meeting)), "unavailable": [list(x) for x in blocked]},
                )

        for event in instance.events:
            if group is not None and event.day == meeting.day and event.block in _blocks(meeting) and _event_applies(event, group):
                add(
                    "H10",
                    f"La sesión '{session_id}' cae en el evento '{event.name}' ({event.id}).",
                    [session_id],
                    {
                        "event_id": event.id,
                        "event_name": event.name,
                        "scope": event.scope,
                        "day": event.day,
                        "block": event.block,
                        "group_id": meeting.group_id,
                    },
                )

        if meeting.duration >= 2:
            blocks = _blocks(meeting)
            crosses_lunch = LUNCH_BLOCK in blocks
            crosses_turno = any(b in MORNING_BLOCKS for b in blocks) and any(
                b in AFTERNOON_BLOCKS for b in blocks
            )
            outside = [b for b in blocks if b not in MORNING_BLOCKS and b not in AFTERNOON_BLOCKS]
            if crosses_lunch or crosses_turno or outside:
                add(
                    "H18",
                    f"La sesión de 2 bloques '{session_id}' cruza el bloque 4, el cambio de turno o sale de los bloques lectivos.",
                    [session_id],
                    {
                        "blocks": list(blocks),
                        "duration": meeting.duration,
                        "crosses_lunch": crosses_lunch,
                        "crosses_turno": crosses_turno,
                        "outside_blocks": outside,
                    },
                )

        if LUNCH_BLOCK in _blocks(meeting):
            add(
                "H26",
                f"La sesión '{session_id}' ocupa el bloque 4 (receso de comida y limpieza).",
                [session_id],
                {"day": meeting.day, "block": meeting.block, "blocks": list(_blocks(meeting)), "lunch_block": LUNCH_BLOCK},
            )

    daily_prof_blocks: dict[tuple[str, int], set[int]] = defaultdict(set)
    for (professor_id, day), bucket in professor_day.items():
        for meeting in bucket:
            daily_prof_blocks[(professor_id, day)].update(_blocks(meeting))

    for (professor_id, day), blocks in daily_prof_blocks.items():
        professor = professors.get(professor_id)
        if professor is None:
            continue
        day_meetings = professor_day[(professor_id, day)]
        limit_day = max_blocks_day_param if max_blocks_day_param is not None else professor.max_blocks_day
        if len(blocks) > limit_day:
            add(
                "H09",
                f"El docente '{professor_id}' imparte {len(blocks)} bloques el día {day} (límite {limit_day}).",
                _session_ids(day_meetings),
                {"professor_id": professor_id, "day": day, "load": len(blocks), "max_blocks_day": limit_day},
            )

    weekly_prof_blocks: dict[str, int] = defaultdict(int)
    for (professor_id, _), blocks in daily_prof_blocks.items():
        weekly_prof_blocks[professor_id] += len(blocks)
    for professor_id, load in weekly_prof_blocks.items():
        professor = professors.get(professor_id)
        if professor is not None:
            limit_week = max_blocks_week_param if max_blocks_week_param is not None else professor.max_blocks_week
            if load > limit_week:
                add(
                    "H09",
                    f"El docente '{professor_id}' imparte {load} bloques en la semana (límite {limit_week}).",
                    _session_ids(m for (pid, _), bucket in professor_day.items() if pid == professor_id for m in bucket),
                    {"professor_id": professor_id, "weekly_load": load, "max_blocks_week": limit_week},
                )

    morning_end = MORNING_BLOCKS[-1]
    afternoon_start = AFTERNOON_BLOCKS[0]
    for (room_id, day), bucket in occupancy.items():
        morning = [
            m for m in bucket
            if groups.get(m.group_id) is not None and groups[m.group_id].turno == "M" and m.end_block <= morning_end
        ]
        afternoon = [
            m for m in bucket
            if groups.get(m.group_id) is not None and groups[m.group_id].turno == "V"
        ]
        tight = [
            (m, a) for m in morning for a in afternoon
            if a.block - m.end_block - 1 < buffer_turnos
        ]
        if tight:
            morning_tight = [m for m in morning if any(pair[0] is m for pair in tight)]
            afternoon_tight = [a for a in afternoon if any(pair[1] is a for pair in tight)]
            if buffer_turnos == _BUFFER_TURNOS:
                mensaje = (
                    f"Sin buffer entre turnos en '{room_id}' el día {day}: "
                    f"M termina en {morning_end} y V inicia en {afternoon_start}."
                )
            else:
                mensaje = (
                    f"Buffer de {buffer_turnos} bloques entre turnos incumplido en '{room_id}' "
                    f"el día {day}: M termina en {max(m.end_block for m, _ in tight)} "
                    f"y V inicia en {min(a.block for _, a in tight)}."
                )
            add(
                "H12",
                mensaje,
                _session_ids(morning_tight + afternoon_tight),
                {
                    "room_id": room_id,
                    "day": day,
                    "morning_sessions": [m.session_id for m in morning_tight],
                    "afternoon_sessions": [a.session_id for a in afternoon_tight],
                    "lunch_block": LUNCH_BLOCK,
                },
            )

    for (professor_id, day), bucket in professor_day.items():
        ordered = sorted(bucket, key=lambda m: (m.block, m.session_id))
        for first, second in pairwise(ordered):
            adjacent = first.end_block + 1 == second.block or second.end_block + 1 == first.block
            room_a = rooms.get(first.room_id)
            room_b = rooms.get(second.room_id)
            if adjacent and room_a is not None and room_b is not None and room_a.building != room_b.building:
                add(
                    "H13",
                    f"El docente '{professor_id}' salta de edificio ({room_a.building} -> {room_b.building}) el día {day}.",
                    [first.session_id, second.session_id],
                    {
                        "professor_id": professor_id,
                        "day": day,
                        "room_a": first.room_id,
                        "room_b": second.room_id,
                        "building_a": room_a.building,
                        "building_b": room_b.building,
                        "blocks": [list(_blocks(first)), list(_blocks(second))],
                    },
                )

        sequence = [(m.block, rooms[m.room_id].building, m.session_id) for m in ordered if m.room_id in rooms]
        changes = sum(1 for a, b in pairwise(sequence) if a[1] != b[1])
        if changes > max_daily_professor_building_changes:
            professor = professors.get(professor_id)
            add(
                "H22",
                f"El docente '{professor_id}' acumula {changes} cambios de edificio el día {day} (límite {max_daily_professor_building_changes}).",
                _session_ids(bucket),
                {
                    "professor_id": professor_id,
                    "day": day,
                    "home_building": professor.home_building if professor else "",
                    "changes": changes,
                    "building_sequence": [entry[1] for entry in sequence],
                },
            )

    professor_day_blocks: dict[tuple[str, int], set[int]] = defaultdict(set)
    for meeting in active:
        professor_day_blocks[(meeting.professor_id, meeting.day)].update(_blocks(meeting))
    for professor in professors.values():
        days_with_class = sorted({day for (pid, day) in professor_day_blocks if pid == professor.id})
        if days_count - len(days_with_class) < min_free_days_professor and days_count > 0:
            if min_free_days_professor == _MIN_FREE_DAYS_PROFESSOR:
                mensaje = f"El docente '{professor.id}' tiene clases los {days_count} días de la semana."
            else:
                mensaje = (
                    f"El docente '{professor.id}' solo tiene {days_count - len(days_with_class)} días "
                    f"sin clase (mínimo {min_free_days_professor})."
                )
            add(
                "H28",
                mensaje,
                _session_ids(m for m in active if m.professor_id == professor.id),
                {"professor_id": professor.id, "days_with_class": days_with_class, "total_days": days_count},
            )

    student_meetings: dict[str, list[Meeting]] = defaultdict(list)
    for meeting in active:
        group = groups.get(meeting.group_id)
        if group is None:
            continue
        for student_id in group.student_ids:
            student_meetings[student_id].append(meeting)

    student_day_blocks: dict[tuple[str, int], dict[int, list[Meeting]]] = defaultdict(lambda: defaultdict(list))
    for student_id, bucket in student_meetings.items():
        for meeting in bucket:
            for block in _blocks(meeting):
                student_day_blocks[(student_id, meeting.day)][block].append(meeting)

    for (student_id, day), blocks_map in student_day_blocks.items():
        for block, bucket in sorted(blocks_map.items()):
            if len(bucket) > 1:
                add(
                    "H14",
                    f"El alumno '{student_id}' tiene {len(bucket)} sesiones simultáneas el día {day} en el bloque {block}.",
                    _session_ids(bucket),
                    {"student_id": student_id, "day": day, "block": block, "room_ids": sorted({m.room_id for m in bucket})},
                )
        lecture_blocks = {b for b in blocks_map if b != LUNCH_BLOCK}
        if len(lecture_blocks) > max_daily_student_blocks:
            add(
                "H15",
                f"El alumno '{student_id}' tiene {len(lecture_blocks)} bloques lectivos el día {day} (límite {max_daily_student_blocks}).",
                _session_ids(m for ms in blocks_map.values() for m in ms),
                {"student_id": student_id, "day": day, "blocks": sorted(lecture_blocks), "limit": max_daily_student_blocks},
            )

    for student_id, bucket in student_meetings.items():
        student = students.get(student_id)
        if student is not None and student.needs_accessible:
            bad = [m for m in bucket if m.room_id not in rooms or not rooms[m.room_id].accessible]
            for meeting in bad:
                add(
                    "H16",
                    f"El alumno '{student_id}' requiere aula accesible pero '{meeting.session_id}' usa '{meeting.room_id}'.",
                    [meeting.session_id],
                    {"student_id": student_id, "room_id": meeting.room_id, "accessible": False},
                )

    for block in _LECTURE_BLOCKS:
        turno = "M" if block in MORNING_BLOCKS else "V"
        occupied = _occupied_rooms(active, block)
        buildings: dict[str, list[Room]] = defaultdict(list)
        for room in instance.rooms:
            buildings[room.building].append(room)
        for building, building_rooms in buildings.items():
            free = [r.id for r in building_rooms if r.id not in occupied]
            if len(free) < min_free_rooms:
                occupying = [occupied[r.id] for r in building_rooms if r.id in occupied]
                if min_free_rooms == _MIN_FREE_ROOMS:
                    mensaje = f"Sin colchón en el edificio '{building}' durante el bloque {block} (turno {turno})."
                else:
                    mensaje = (
                        f"Colchón de {min_free_rooms} aulas libres insuficiente en el edificio "
                        f"'{building}' durante el bloque {block} (turno {turno}): {len(free)} libres."
                    )
                add(
                    "H17",
                    mensaje,
                    _session_ids(occupying),
                    {
                        "building": building,
                        "block": block,
                        "turno": turno,
                        "free_rooms": free,
                        "building_rooms": [r.id for r in building_rooms],
                        "occupied_rooms": sorted(occupied[r.id].room_id for r in building_rooms if r.id in occupied),
                    },
                )

    for group in groups.values():
        course = courses.get(group.course_id)
        session_ids = tuple(s.id for s in group.sessions)
        if course is not None and course.semester > 1:
            missing = sorted({p for p in course.prerequisites if p not in courses})
            if missing:
                add(
                    "H19",
                    f"El grupo '{group.id}' (semestre {course.semester}, turno {group.turno}) carece de prerrequisitos en el catálogo: {missing}.",
                    session_ids,
                    {
                        "group_id": group.id,
                        "course_id": course.id,
                        "semester": course.semester,
                        "turno": group.turno,
                        "missing_prerequisites": missing,
                    },
                )

        mismatched = sorted(
            {
                student_id
                for student_id in group.student_ids
                if student_id in students and students[student_id].turno != group.turno
            }
        )
        if mismatched:
            add(
                "H20",
                f"El grupo '{group.id}' (turno {group.turno}) contiene alumnos de otro turno: {mismatched[:10]}.",
                session_ids,
                {
                    "group_id": group.id,
                    "group_turno": group.turno,
                    "mismatched_students": mismatched,
                    "count": len(mismatched),
                },
            )

        expected = _expected_enrollment(group, forecast)
        if expected < group.min_enrollment:
            add(
                "H21",
                f"El grupo '{group.id}' queda por debajo de min_enrollment ({expected:g} < {group.min_enrollment}).",
                session_ids,
                {
                    "group_id": group.id,
                    "expected_enrollment": expected,
                    "min_enrollment": group.min_enrollment,
                    "source": "forecast" if forecast is not None and group.id in forecast else "group.enrollment",
                },
            )

        if course is not None and course.semester == 3:
            days_with_class = sorted({m.day for m in active if m.group_id == group.id})
            if days_with_class and len(days_with_class) >= days_count and days_count > 0:
                add(
                    "H25",
                    f"El grupo de 3er semestre '{group.id}' tiene clases los {days_count} días sin día libre.",
                    session_ids,
                    {"group_id": group.id, "course_id": course.id, "days_with_class": days_with_class, "free_days": []},
                )

    for meeting in active:
        if meeting.professor_id not in professors:
            add(
                "H22",
                f"El docente '{meeting.professor_id}' asignado a '{meeting.session_id}' no pertenece al catálogo.",
                [meeting.session_id],
                {"professor_id": meeting.professor_id, "group_id": meeting.group_id},
            )

    for (group_id, day), bucket in group_day.items():
        if len(bucket) > max_daily_group_sessions:
            add(
                "H24",
                f"El grupo '{group_id}' tiene {len(bucket)} sesiones el día {day} (límite {max_daily_group_sessions}).",
                _session_ids(bucket),
                {
                    "group_id": group_id,
                    "day": day,
                    "count": len(bucket),
                    "limit": max_daily_group_sessions,
                    "blocks": sorted(b for m in bucket for b in _blocks(m)),
                },
            )

    for (room_id, day), bucket in occupancy.items():
        used_blocks = {b for m in bucket for b in _blocks(m)}
        if len(used_blocks) > max_daily_room_blocks:
            add(
                "H27",
                f"La sala '{room_id}' ocupa {len(used_blocks)} bloques el día {day} (límite {max_daily_room_blocks}).",
                _session_ids(bucket),
                {"room_id": room_id, "day": day, "blocks": sorted(used_blocks), "limit": max_daily_room_blocks},
            )
        room = rooms.get(room_id)
        if room is not None and _is_lab_room(room):
            lab_sessions = [
                m for m in bucket
                if (session_map.get(m.session_id) is not None and session_map[m.session_id][1].needs_lab)
            ]
            if len(lab_sessions) > max_daily_lab_sessions:
                add(
                    "H30",
                    f"El laboratorio '{room_id}' imparte {len(lab_sessions)} sesiones de lab el día {day} (límite {max_daily_lab_sessions}).",
                    _session_ids(lab_sessions),
                    {"room_id": room_id, "day": day, "count": len(lab_sessions), "limit": max_daily_lab_sessions},
                )

    first_semester_students: set[str] = set()
    for group in groups.values():
        course = courses.get(group.course_id)
        if course is not None and course.semester == 1:
            first_semester_students.update(group.student_ids)

    for (student_id, day), blocks_map in student_day_blocks.items():
        if student_id not in first_semester_students:
            continue
        ordered = sorted(
            ((m.block, m.end_block, m.room_id, m.session_id) for ms in blocks_map.values() for m in ms),
            key=lambda item: (item[0], item[3]),
        )
        jumps = []
        for first, second in pairwise(ordered):
            adjacent = first[1] + 1 == second[0] or second[1] + 1 == first[0]
            room_a = rooms.get(first[2])
            room_b = rooms.get(second[2])
            if adjacent and room_a is not None and room_b is not None and room_a.building != room_b.building:
                jumps.append(
                    {
                        "session_ids": [first[3], second[3]],
                        "building_a": room_a.building,
                        "building_b": room_b.building,
                    }
                )
        if jumps:
            add(
                "H29",
                f"El alumno de 1er semestre '{student_id}' cambia de edificio en bloques consecutivos el día {day}.",
                [sid for jump in jumps for sid in jump["session_ids"]],
                {"student_id": student_id, "day": day, "jumps": jumps},
            )

    violations: list[Violation] = []
    counts: dict[str, int] = {}
    for code in active_rules:
        counts[code] = len(findings[code])
        violations.extend(findings[code])

    report = ValidationReport(
        valid=not violations,
        violations=violations,
        counts=counts,
        hard_checked=len(active_rules),
    )
    if nombre_perfil is None:
        return report
    return ValidationReportConPerfil(
        valid=report.valid,
        violations=report.violations,
        counts=report.counts,
        hard_checked=report.hard_checked,
        perfil=nombre_perfil,
        reglas_despachadas=tuple(sorted(disabled)),
    )
