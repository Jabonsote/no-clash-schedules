"""Pruebas de cada familia de reglas duras mediante mutaciones deterministas.

Cada mutación afecta una sola asignación del horario o una sola entidad de una
copia de la instancia, partiendo siempre de un horario factible verificado.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from horarios_pareto import domain as D
from horarios_pareto import generator, optimizer, validator

_LAB_TOKENS = ("lab", "laboratorio", "laboratorios")


def _blocks(meeting: D.Meeting) -> tuple[int, ...]:
    return meeting.blocks


def _is_lab_room(room: D.Room) -> bool:
    if "lab" in room.id.lower() or "lab" in room.name.lower():
        return True
    return any(token in eq.lower() for eq in room.equipment for token in _LAB_TOKENS)


def _schedule(base: D.Schedule, **replacements: D.Meeting) -> D.Schedule:
    meetings = dict(base.meetings)
    meetings.update(replacements)
    return D.Schedule(instance_id=base.instance_id, meetings=meetings)


def _moved(base: D.Schedule, meeting: D.Meeting, day: int, block: int, room_id: str | None = None) -> D.Schedule:
    updated = D.Meeting(
        session_id=meeting.session_id,
        group_id=meeting.group_id,
        professor_id=meeting.professor_id,
        room_id=room_id if room_id is not None else meeting.room_id,
        day=day,
        block=block,
        duration=meeting.duration,
    )
    return _schedule(base, **{meeting.session_id: updated})


def _replaced_room(base: D.Schedule, meeting: D.Meeting, room_id: str) -> D.Schedule:
    updated = D.Meeting(
        session_id=meeting.session_id,
        group_id=meeting.group_id,
        professor_id=meeting.professor_id,
        room_id=room_id,
        day=meeting.day,
        block=meeting.block,
        duration=meeting.duration,
    )
    return _schedule(base, **{meeting.session_id: updated})


def _occupied(instance: D.SchoolInstance, meetings: dict[str, D.Meeting], day: int, blocks: tuple[int, ...]) -> set[str]:
    return {
        m.room_id
        for m in meetings.values()
        if m.day == day and set(_blocks(m)) & set(blocks)
    }


def _compatible_rooms(
    instance: D.SchoolInstance,
    meeting: D.Meeting,
    *,
    capacity: bool = True,
    equipment: bool = True,
    lab: bool = True,
    accessible: bool = True,
    turno: bool = True,
) -> list[D.Room]:
    group = instance.group_map()[meeting.group_id]
    spec = instance.session_map()[meeting.session_id][1]
    course = instance.course_map().get(group.course_id)
    students = instance.student_map()
    required = set()
    if course is not None:
        required = {
            eq.strip().lower()
            for eq in course.equipment
            if not any(token in eq.lower() for token in _LAB_TOKENS)
        }
    needs_accessible = any(
        sid in students and students[sid].needs_accessible for sid in group.student_ids
    )
    result = []
    for room in instance.rooms:
        if turno and room.turno != "MV" and group.turno not in room.turno:
            continue
        if capacity and room.capacity < group.enrollment:
            continue
        if equipment and required - {eq.strip().lower() for eq in room.equipment}:
            continue
        if lab:
            if spec.needs_lab and not _is_lab_room(room):
                continue
            if not spec.needs_lab and _is_lab_room(room):
                continue
        if accessible and needs_accessible and not room.accessible:
            continue
        result.append(room)
    return result


def _safe_room(
    instance: D.SchoolInstance,
    base: D.Schedule,
    meeting: D.Meeting,
    room: D.Room,
    day: int,
    blocks: tuple[int, ...],
    *,
    check_colchon: bool = True,
    check_buffer: bool = True,
) -> bool:
    old_room = instance.room_map()[meeting.room_id]
    occupied = _occupied(instance, base.meetings, day, blocks)
    if (room.id in occupied and room.id != meeting.room_id):
        return False
    if check_colchon:
        for block in blocks:
            turno = "M" if block in D.MORNING_BLOCKS else "V"
            compatible = [r for r in instance.rooms if r.turno == "MV" or turno in r.turno]
            buildings: dict[str, list[D.Room]] = {}
            for r in compatible:
                buildings.setdefault(r.building, []).append(r)
            busy = _occupied(instance, base.meetings, day, (block,))
            for building, rooms_in_building in buildings.items():
                busy_here = {rid for rid in busy if instance.room_map()[rid].building == building}
                if meeting.room_id in busy_here:
                    busy_here.discard(meeting.room_id)
                    if old_room.building == building:
                        busy_here.add(meeting.room_id)
                if room.building == building:
                    busy_here.add(room.id)
                if len(busy_here) >= len(rooms_in_building):
                    return False
    if check_buffer:
        day_meetings = [m for m in base.meetings.values() if m.day == day and m.session_id != meeting.session_id]
        for block in blocks:
            if block == D.MORNING_BLOCKS[-1] and any(
                m.room_id == room.id and m.block == D.AFTERNOON_BLOCKS[0]
                for m in day_meetings
            ):
                return False
            if block == D.AFTERNOON_BLOCKS[0] and any(
                m.room_id == room.id
                and instance.group_map()[m.group_id].turno == "M"
                and m.end_block == D.MORNING_BLOCKS[-1]
                for m in day_meetings
            ):
                return False
    return True


def _score(report: D.ValidationReport, expected: tuple[str, ...]) -> tuple[int, int]:
    other = sum(count for code, count in report.counts.items() if code not in expected)
    return other, len(report.violations)


def _find(instance: D.SchoolInstance, base: D.Schedule, candidates, expected: tuple[str, ...]):
    """Selecciona la primera mutación de una sola cosa que activa la familia esperada."""
    best = None
    for candidate in candidates:
        report = validator.validate(instance, candidate)
        if not any(report.counts.get(code, 0) > 0 for code in expected):
            continue
        rank = _score(report, expected)
        assert report.valid is False
        if best is None or rank < best[0]:
            best = (rank, candidate, report)
        if rank[0] == 0:
            break
    assert best is not None, f"No se provocó ninguna violación de {expected} con una sola mutación"
    return best[1], best[2]


def _replace_entity(instance: D.SchoolInstance, attributo: str, entity_id: str, **changes):
    """Devuelve una copia de la instancia con una sola entidad reemplazada."""
    updated = [
        replace(entity, **changes) if getattr(entity, "id", None) == entity_id else entity
        for entity in getattr(instance, attributo)
    ]
    return replace(instance, **{attributo: updated})


def _find_instance(instance: D.SchoolInstance, base: D.Schedule, candidates, expected: tuple[str, ...]):
    """Selecciona la primera mutación de una sola entidad de instancia que activa la familia esperada."""
    best = None
    for candidate in candidates:
        report = validator.validate(candidate, base)
        if not any(report.counts.get(code, 0) > 0 for code in expected):
            continue
        rank = _score(report, expected)
        assert report.valid is False
        if best is None or rank < best[0]:
            best = (rank, candidate, report)
        if rank[0] == 0:
            break
    assert best is not None, f"No se provocó ninguna violación de {expected} mutando la instancia"
    return best[1], best[2]


@pytest.fixture(scope="module")
def feasible():
    """Horario válido de partida para todas las mutaciones."""
    instance = generator.generate_instance(42)
    schedule = optimizer.build_cpsat_feasible(instance, seed=42, time_limit=30.0)
    assert schedule is not None, "CP-SAT no devolvió semilla factible"
    report = validator.validate(instance, schedule)
    assert report.valid is True
    assert report.violations == []
    return instance, schedule


@pytest.mark.parametrize(
    "code",
    [f"H{i:02d}" for i in range(1, 31)],
)
def test_hard_rules_catalogadas(code):
    """El catálogo de reglas duras cubre H01..H30 con descripciones no vacías."""
    assert code in validator.HARD_RULES
    assert isinstance(validator.HARD_RULES[code], str) and validator.HARD_RULES[code].strip()


def test_sala_H02(feasible):
    """Dos sesiones en el mismo aula y bloque activan H02."""
    instance, base = feasible
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        target_rooms = [
            other.room_id
            for other in base.meetings.values()
            if other.session_id != meeting.session_id
            and other.day == meeting.day
            and set(_blocks(other)) & set(_blocks(meeting))
        ]
        for room_id in sorted(set(target_rooms)):
            room = instance.room_map()[room_id]
            if room in _compatible_rooms(instance, meeting):
                candidates.append(_replaced_room(base, meeting, room_id))
    _, report = _find(instance, base, candidates, ("H02",))
    assert report.counts["H02"] > 0


def test_docente_H03(feasible):
    """Mover una sesión a un bloque ocupado por otro docente activa H03."""
    instance, base = feasible
    groups = instance.group_map()
    professors = instance.professor_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group = groups[meeting.group_id]
        prof = professors[meeting.professor_id]
        allowed = set(instance.turno_blocks(group.turno))
        for other in sorted(base.meetings.values(), key=lambda m: m.session_id):
            if other.professor_id == meeting.professor_id or other.group_id == meeting.group_id:
                continue
            for block in _blocks(other):
                if block not in allowed or any(b not in allowed for b in _blocks(meeting)):
                    continue
                day = other.day
                target_blocks = tuple(range(block, block + meeting.duration))
                if any((day, b) in prof.unavailable for b in target_blocks):
                    continue
                if any(e.day == day and e.block in target_blocks for e in instance.events):
                    continue
                room = instance.room_map()[meeting.room_id]
                if not _safe_room(instance, base, meeting, room, day, target_blocks):
                    continue
                candidates.append(_moved(base, meeting, day, block))
    _, report = _find(instance, base, candidates, ("H03",))
    assert report.counts["H03"] > 0


def test_grupo_H04(feasible):
    """Trasladar una sesión a un bloque donde el mismo grupo ya tiene clase activa H04."""
    instance, base = feasible
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group_sessions = [
            other for other in base.meetings.values()
            if other.group_id == meeting.group_id and other.session_id != meeting.session_id
        ]
        for other in sorted(group_sessions, key=lambda m: m.session_id):
            candidates.append(_moved(base, meeting, other.day, other.block))
    _, report = _find(instance, base, candidates, ("H04",))
    assert report.counts["H04"] > 0


def test_aforo_H05(feasible):
    """Asignar un aula con capacidad menor que la matrícula activa H05."""
    instance, base = feasible
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group = instance.group_map()[meeting.group_id]
        blocks = _blocks(meeting)
        for room in _compatible_rooms(instance, meeting, capacity=False, lab=False):
            if room.capacity >= group.enrollment:
                continue
            if _safe_room(instance, base, meeting, room, meeting.day, blocks):
                candidates.append(_replaced_room(base, meeting, room.id))
    _, report = _find(instance, base, candidates, ("H05",))
    assert report.counts["H05"] > 0


def test_equipo_H06(feasible):
    """Asignar un aula sin el equipo requerido por el curso activa H06."""
    instance, base = feasible
    courses = instance.course_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group = instance.group_map()[meeting.group_id]
        course = courses.get(group.course_id)
        if course is None:
            continue
        required = {
            eq.strip().lower()
            for eq in course.equipment
            if not any(token in eq.lower() for token in _LAB_TOKENS)
        }
        if not required:
            continue
        blocks = _blocks(meeting)
        for room in _compatible_rooms(instance, meeting, equipment=False):
            if required <= {eq.strip().lower() for eq in room.equipment}:
                continue
            if _safe_room(instance, base, meeting, room, meeting.day, blocks):
                candidates.append(_replaced_room(base, meeting, room.id))
    _, report = _find(instance, base, candidates, ("H06",))
    assert report.counts["H06"] > 0


def test_lab_H07(feasible):
    """Usar un laboratorio para teoría o una sala común para práctica activa H07."""
    instance, base = feasible
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        blocks = _blocks(meeting)
        for room in _compatible_rooms(instance, meeting, lab=False):
            if _safe_room(instance, base, meeting, room, meeting.day, blocks):
                candidates.append(_replaced_room(base, meeting, room.id))
    _, report = _find(instance, base, candidates, ("H07",))
    assert report.counts["H07"] > 0


def test_disponibilidad_H08(feasible):
    """Programar una sesión en un bloque unavailable del docente activa H08."""
    instance, base = feasible
    professors = instance.professor_map()
    groups = instance.group_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        prof = professors[meeting.professor_id]
        group = groups[meeting.group_id]
        allowed = set(instance.turno_blocks(group.turno))
        room = instance.room_map()[meeting.room_id]
        for day, block in sorted(prof.unavailable):
            if block not in allowed or any(b not in allowed for b in _blocks(meeting)):
                continue
            target_blocks = tuple(range(block, block + meeting.duration))
            if not _safe_room(instance, base, meeting, room, day, target_blocks):
                continue
            candidates.append(_moved(base, meeting, day, block))
    _, report = _find(instance, base, candidates, ("H08",))
    assert report.counts["H08"] > 0


def test_carga_H09(feasible):
    """Añadir un bloque a un día en que el docente ya alcanzó su tope activa H09."""
    instance, base = feasible
    professors = instance.professor_map()
    groups = instance.group_map()
    busy_prof: dict[tuple[str, int], set[int]] = {}
    for meeting in base.meetings.values():
        busy_prof.setdefault((meeting.professor_id, meeting.day), set()).update(_blocks(meeting))
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        prof = professors[meeting.professor_id]
        group = groups[meeting.group_id]
        allowed = set(instance.turno_blocks(group.turno))
        room = instance.room_map()[meeting.room_id]
        for day in range(len(instance.days)):
            if day == meeting.day:
                continue
            occupied_blocks = busy_prof.get((prof.id, day), set())
            if len(occupied_blocks) < prof.max_blocks_day:
                continue
            for block in sorted(allowed):
                target_blocks = tuple(range(block, block + meeting.duration))
                if any(b in occupied_blocks for b in target_blocks):
                    continue
                if any((day, b) in prof.unavailable for b in target_blocks):
                    continue
                if any(e.day == day and e.block in target_blocks for e in instance.events):
                    continue
                if not _safe_room(instance, base, meeting, room, day, target_blocks):
                    continue
                candidates.append(_moved(base, meeting, day, block))
    _, report = _find(instance, base, candidates, ("H09",))
    assert report.counts["H09"] > 0


def test_eventos_H10(feasible):
    """Mover una sesión a la franja de un evento aplicable activa H10."""
    instance, base = feasible
    groups = instance.group_map()
    professors = instance.professor_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group = groups[meeting.group_id]
        allowed = set(instance.turno_blocks(group.turno))
        room = instance.room_map()[meeting.room_id]
        prof = professors[meeting.professor_id]
        for event in instance.events:
            if event.block not in allowed:
                continue
            if event.scope not in ("all", "todos", group.turno) and meeting.group_id not in event.group_ids:
                continue
            if (event.day, event.block) in prof.unavailable:
                continue
            if not _safe_room(instance, base, meeting, room, event.day, (event.block,)):
                continue
            candidates.append(_moved(base, meeting, event.day, event.block))
    _, report = _find(instance, base, candidates, ("H10",))
    assert report.counts["H10"] > 0


def test_turno_H11(feasible):
    """Cambiar el bloque a un turno opuesto al del grupo activa H11."""
    instance, base = feasible
    groups = instance.group_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group_turno = groups[meeting.group_id].turno
        current = set(instance.turno_blocks(group_turno))
        other_turno = D.AFTERNOON_BLOCKS if group_turno == "M" else D.MORNING_BLOCKS
        other_key = "V" if group_turno == "M" else "M"
        room = instance.room_map()[meeting.room_id]
        options = [room] + _compatible_rooms(instance, meeting, turno=False)
        for room_option in options:
            if room_option.turno != "MV" and other_key not in room_option.turno:
                continue
            for block in other_turno:
                target_blocks = tuple(range(block, block + meeting.duration))
                if not set(target_blocks) <= set(other_turno) or current & set(target_blocks):
                    continue
                if not _safe_room(instance, base, meeting, room_option, meeting.day, target_blocks):
                    continue
                candidates.append(_moved(base, meeting, meeting.day, block, room_option.id))
    _, report = _find(instance, base, candidates, ("H11",))
    assert report.counts["H11"] > 0


def test_buffer_H12(feasible):
    """Encadenar M que termina en 3 con V que inicia en 5 en la misma sala activa H12."""
    instance, base = feasible
    groups = instance.group_map()
    morning = [
        m for m in base.meetings.values()
        if groups[m.group_id].turno == "M" and m.end_block == D.MORNING_BLOCKS[-1]
    ]
    afternoon = [
        m for m in base.meetings.values()
        if groups[m.group_id].turno == "V" and m.block == D.AFTERNOON_BLOCKS[0]
    ]
    candidates = []
    for m_day in sorted(morning, key=lambda m: m.session_id):
        for a_day in sorted(afternoon, key=lambda m: m.session_id):
            if m_day.day != a_day.day:
                continue
            room = instance.room_map()[m_day.room_id]
            a_blocks = _blocks(a_day)
            if room in _compatible_rooms(instance, a_day) and _safe_room(
                instance, base, a_day, room, a_day.day, a_blocks, check_buffer=False
            ):
                candidates.append(_replaced_room(base, a_day, room.id))
            room_v = instance.room_map()[a_day.room_id]
            m_blocks = _blocks(m_day)
            if room_v in _compatible_rooms(instance, m_day) and _safe_room(
                instance, base, m_day, room_v, m_day.day, m_blocks, check_buffer=False
            ):
                candidates.append(_replaced_room(base, m_day, room_v.id))
    _, report = _find(instance, base, candidates, ("H12",))
    assert report.counts["H12"] > 0


def test_traslado_edificio_H13(feasible):
    """Cambiar un aula a otro edificio entre bloques consecutivos de un docente activa H13."""
    instance, base = feasible
    rooms = instance.room_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        neighbors = [
            other for other in base.meetings.values()
            if other.professor_id == meeting.professor_id
            and other.day == meeting.day
            and (other.end_block + 1 == meeting.block or meeting.end_block + 1 == other.block)
            and rooms[other.room_id].building == rooms[meeting.room_id].building
        ]
        if not neighbors:
            continue
        for room in _compatible_rooms(instance, meeting):
            if room.building == rooms[meeting.room_id].building:
                continue
            if _safe_room(instance, base, meeting, room, meeting.day, _blocks(meeting)):
                candidates.append(_replaced_room(base, meeting, room.id))
    _, report = _find(instance, base, candidates, ("H13",))
    assert report.counts["H13"] > 0


def test_alumnos_H14(feasible):
    """Trasladar una sesión a un bloque ocupado por otra con alumnos compartidos activa H14."""
    instance, base = feasible
    groups = instance.group_map()
    group_students = {g.id: set(g.student_ids) for g in instance.groups}
    ordered = sorted(base.meetings.values(), key=lambda m: m.session_id)
    candidates = []
    for meeting in ordered:
        group = groups[meeting.group_id]
        allowed = set(instance.turno_blocks(group.turno))
        room = instance.room_map()[meeting.room_id]
        for other in ordered:
            if other.group_id == meeting.group_id:
                continue
            if not (group_students[meeting.group_id] & group_students[other.group_id]):
                continue
            for block in _blocks(other):
                if block not in allowed or any(b not in allowed for b in _blocks(meeting)):
                    continue
                if not _safe_room(instance, base, meeting, room, other.day, tuple(range(block, block + meeting.duration))):
                    continue
                candidates.append(_moved(base, meeting, other.day, block))
    _, report = _find(instance, base, candidates, ("H14",))
    assert report.counts["H14"] > 0


def test_accesibilidad_H16(feasible):
    """Asignar un aula no accesible a un grupo con alumnos que lo requieren activa H16."""
    instance, base = feasible
    students = instance.student_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        group = instance.group_map()[meeting.group_id]
        if not any(sid in students and students[sid].needs_accessible for sid in group.student_ids):
            continue
        for room in _compatible_rooms(instance, meeting, accessible=False):
            if room.accessible:
                continue
            if _safe_room(instance, base, meeting, room, meeting.day, _blocks(meeting)):
                candidates.append(_replaced_room(base, meeting, room.id))
    _, report = _find(instance, base, candidates, ("H16",))
    assert report.counts["H16"] > 0


def test_colchon_H17(feasible):
    """Ocupar la última aula libre de un edificio y bloque activa H17."""
    instance, base = feasible
    rooms = instance.room_map()
    candidates = []
    for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
        day = meeting.day
        blocks = _blocks(meeting)
        for room in _compatible_rooms(instance, meeting):
            if room.building == rooms[meeting.room_id].building:
                continue
            if room.id in _occupied(instance, base.meetings, day, blocks):
                continue
            if not _safe_room(instance, base, meeting, room, day, blocks, check_colchon=False):
                continue
            exhausts = False
            for block in blocks:
                turno = "M" if block in D.MORNING_BLOCKS else "V"
                compatible = [r for r in instance.rooms if r.turno == "MV" or turno in r.turno]
                buildings: dict[str, int] = {}
                for r in compatible:
                    buildings[r.building] = buildings.get(r.building, 0) + 1
                busy = _occupied(instance, base.meetings, day, (block,))
                busy_by_building: dict[str, set[str]] = {b: set() for b in buildings}
                for rid in busy:
                    building = rooms[rid].building
                    if building in busy_by_building:
                        busy_by_building[building].add(rid)
                busy_by_building[rooms[meeting.room_id].building].discard(meeting.room_id)
                busy_by_building[room.building].add(room.id)
                if any(len(busy_by_building[b]) >= total for b, total in buildings.items()):
                    exhausts = True
            if exhausts:
                candidates.append(_replaced_room(base, meeting, room.id))

    scarce: list[tuple[int, int, D.Room, str]] = []
    for day in range(len(instance.days)):
        for block in D.MORNING_BLOCKS + D.AFTERNOON_BLOCKS:
            turno = "M" if block in D.MORNING_BLOCKS else "V"
            compatible = [r for r in instance.rooms if r.turno == "MV" or turno in r.turno]
            busy = _occupied(instance, base.meetings, day, (block,))
            by_building: dict[str, list[D.Room]] = {}
            for r in compatible:
                by_building.setdefault(r.building, []).append(r)
            for building_rooms in by_building.values():
                free = [r for r in building_rooms if r.id not in busy]
                if len(free) == 1:
                    scarce.append((day, block, free[0], turno))

    groups = instance.group_map()
    professors = instance.professor_map()
    for day, block, room, turno in scarce:
        for meeting in sorted(base.meetings.values(), key=lambda m: m.session_id):
            if meeting.day == day and block in _blocks(meeting):
                continue
            group = groups[meeting.group_id]
            if group.turno != turno or room not in _compatible_rooms(instance, meeting):
                continue
            blocks = tuple(range(block, block + meeting.duration))
            if not set(blocks) <= set(instance.turno_blocks(turno)):
                continue
            prof = professors[meeting.professor_id]
            if any((day, b) in prof.unavailable for b in blocks):
                continue
            if any(e.day == day and e.block in blocks for e in instance.events):
                continue
            if not _safe_room(instance, base, meeting, room, day, blocks, check_colchon=False):
                continue
            candidates.append(_moved(base, meeting, day, block, room.id))

    _, report = _find(instance, base, candidates, ("H17",))
    assert report.counts["H17"] > 0


def test_optimizador_devuelve_solucion_sin_violaciones():
    """Toda solución del frente del optimizador pasa validate() con 0 violaciones."""
    instance = generator.generate_instance(42)
    result = optimizer.optimize(instance, seed=42, time_limit=30.0)
    assert result.front
    assert result.validated is True
    for schedule in result.front:
        report = validator.validate(instance, schedule)
        assert report.valid is True
        assert report.violations == []
        assert sum(report.counts.values()) == 0
