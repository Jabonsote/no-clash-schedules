"""Mutaciones deterministas para las reglas duras H01, H15 y H18..H30."""

from __future__ import annotations

from dataclasses import replace

import pytest

from horarios_pareto import generator, optimizer, validator
from horarios_pareto.domain import ALL_BLOCKS, MORNING_BLOCKS, Schedule

TARGETS = ("H01", "H15", "H18", "H19", "H20", "H21", "H22", "H23", "H24", "H25", "H26", "H27", "H28", "H29", "H30")


@pytest.fixture(scope="module")
def feasible():
    instance = generator.generate_instance(42)
    schedule = optimizer.build_cpsat_feasible(instance, seed=42, time_limit=30.0)
    assert schedule is not None
    assert validator.validate(instance, schedule).valid
    return instance, schedule


def _counts(instance: Schedule | object, schedule: Schedule) -> dict[str, int]:
    return validator.validate(instance, schedule).counts


def _first_mutation(instance, schedule, code: str, candidates):
    for candidate_instance, candidate_schedule in candidates:
        if code in _counts(candidate_instance, candidate_schedule):
            return
    pytest.fail(f"No se encontró mutación determinista que dispare {code}")


def _move_meeting(instance, schedule, session_id: str, **changes):
    meetings = {
        key: replace(meeting, **changes) if key == session_id else meeting
        for key, meeting in schedule.meetings.items()
    }
    return instance, Schedule(instance.id, meetings)


def _replace_instances(instance, schedule, replacements: dict[str, object], *, replace_rooms=None, replace_courses=None, replace_professors=None):
    new_instance = replace(
        instance,
        groups=[replacements.get(g.id, g) for g in instance.groups],
        rooms=replace_rooms if replace_rooms is not None else instance.rooms,
        courses=replace_courses if replace_courses is not None else instance.courses,
        professors=replace_professors if replace_professors is not None else instance.professors,
    )
    return new_instance, schedule


def _with_extra_meetings(instance, schedule, extras: dict[str, object]):
    return instance, Schedule(instance.id, {**schedule.meetings, **extras})


def _inject_session(instance, schedule, meetings, group, day: int, block: int, tag: str):
    """Crea una reunión extra válida en un bloque libre para docente y sala."""
    if block not in instance.turno_blocks(group.turno):
        return None
    busy_rooms = {
        m.room_id for m in meetings.values()
        if m.day == day and block in range(m.block, m.end_block + 1)
    }
    busy_prof = any(
        m.professor_id == group.professor_id and m.day == day
        and block in range(m.block, m.end_block + 1)
        for m in meetings.values()
    )
    if busy_prof:
        return None
    students = instance.student_map()
    needs_accessible = any(students[s].needs_accessible for s in group.student_ids if s in students)
    course = instance.course_map()[group.course_id]
    for room in instance.rooms:
        if room.id in busy_rooms or room.capacity < group.enrollment or group.turno not in room.turno:
            continue
        if needs_accessible and not room.accessible:
            continue
        if course.requires_lab and any(eq.startswith("lab_") for eq in room.equipment):
            continue
        sample = next(m for m in schedule.meetings.values() if m.group_id == group.id)
        key = f"INY-{tag}-{day}-{block}-{room.id}"
        return key, replace(
            sample,
            day=day,
            block=block,
            room_id=room.id,
            duration=1,
        )
    return None


def test_todas_las_reglas_tienen_mutacion():
    assert len(TARGETS) == 15


def test_h01_sesion_faltante(feasible):
    instance, schedule = feasible
    sid = next(iter(schedule.meetings))
    meetings = {key: m for key, m in schedule.meetings.items() if key != sid}
    assert "H01" in _counts(instance, Schedule(instance.id, meetings))


def test_h15_alumno_mas_de_seis_bloques(feasible):
    instance, schedule = feasible
    groups = instance.group_map()
    students = instance.student_map()
    for student in students.values():
        if student.needs_accessible:
            continue
        own_groups = [g for g in groups.values() if student.id in g.student_ids and g.turno == student.turno]
        if not own_groups:
            continue
        meetings = dict(schedule.meetings)
        extras = {}
        for block in instance.turno_blocks(student.turno):
            for group in own_groups:
                injected = _inject_session(instance, schedule, meetings, group, 0, block, "H15")
                if injected is not None:
                    key, meeting = injected
                    extras[key] = meeting
                    meetings[key] = meeting
                    break
        if len(extras) + sum(1 for m in schedule.meetings.values() if student.id in groups[m.group_id].student_ids and m.day == 0) > 6:
            _, cand = _with_extra_meetings(instance, schedule, extras)
            assert "H15" in _counts(instance, cand)
            return
    pytest.fail("No se encontró combinación para exceder 6 bloques diarios de un alumno")


def test_h18_sesion_dos_bloques_cruza_receso(feasible):
    instance, schedule = feasible
    two_block = [
        sid for sid, m in schedule.meetings.items()
        if m.duration == 2 and m.block + 1 in MORNING_BLOCKS
    ]
    _first_mutation(
        instance, schedule, "H18",
        (_move_meeting(instance, schedule, sid, block=3) for sid in two_block),
    )


def test_h19_prerrequisito_ausente_en_catalogo(feasible):
    instance, schedule = feasible
    candidates = (
        _replace_instances(
            instance, schedule, {},
            replace_courses=[
                replace(c, prerequisites=c.prerequisites + ("C-INEXISTENTE",))
                if c.semester > 1 and c.id == target else c
                for c in instance.courses
            ],
        )
        for target in [c.id for c in instance.courses if c.semester > 1]
    )
    _first_mutation(instance, schedule, "H19", candidates)


def test_h20_grupo_con_alumnos_de_otro_turno(feasible):
    instance, schedule = feasible
    groups = instance.group_map()
    candidates = (
        _replace_instances(
            instance, schedule,
            {gid: replace(g, turno="V" if g.turno == "M" else "M")},
        )
        for gid, g in groups.items()
    )
    _first_mutation(instance, schedule, "H20", candidates)


def test_h21_matricula_bajo_minimo(feasible):
    instance, schedule = feasible
    group = next(iter(instance.groups))
    forecast = {group.id: max(0, group.min_enrollment - 1)}
    assert "H21" in validator.validate(instance, schedule, forecast=forecast).counts


def test_h22_docente_fuera_del_catalogo(feasible):
    instance, schedule = feasible
    groups = instance.group_map()
    candidates = (
        _replace_instances(instance, schedule, {gid: replace(g, professor_id="P-INEEXISTENTE")})
        for gid, g in groups.items()
    )
    _first_mutation(instance, schedule, "H22", candidates)


def test_h23_sala_con_turno_incompatible(feasible):
    instance, schedule = feasible
    candidates = (
        _replace_instances(
            instance, schedule, {},
            replace_rooms=[
                replace(r, turno="M" if meeting_turno == "V" else "V")
                if r.id == room_id else r
                for r in instance.rooms
            ],
        )
        for room_id, meeting_turno in {
            m.room_id: instance.group_map()[m.group_id].turno for m in schedule.meetings.values()
        }.items()
    )
    _first_mutation(instance, schedule, "H23", candidates)


def test_h24_mas_de_tres_sesiones_de_un_grupo_en_un_dia(feasible):
    instance, schedule = feasible
    for group in instance.groups:
        day_counts = [
            sum(1 for m in schedule.meetings.values() if m.group_id == group.id and m.day == d)
            for d in range(5)
        ]
        target_day = max(range(5), key=lambda d: day_counts[d])
        needed = 4 - day_counts[target_day]
        meetings = dict(schedule.meetings)
        extras = {}
        for block in instance.turno_blocks(group.turno):
            if len(extras) >= needed:
                break
            injected = _inject_session(instance, schedule, meetings, group, target_day, block, "H24")
            if injected is not None:
                key, meeting = injected
                extras[key] = meeting
                meetings[key] = meeting
        if len(extras) >= needed:
            _, cand = _with_extra_meetings(instance, schedule, extras)
            assert "H24" in _counts(instance, cand)
            return
    pytest.fail("No se encontró grupo con espacio para superar 3 sesiones en un día")


def test_h25_grupo_tercer_semestre_sin_dia_libre(feasible):
    instance, schedule = feasible
    courses = instance.course_map()
    for group in instance.groups:
        if courses[group.course_id].semester != 3:
            continue
        used_days = {m.day for m in schedule.meetings.values() if m.group_id == group.id}
        missing_days = [d for d in range(5) if d not in used_days]
        meetings = dict(schedule.meetings)
        extras = {}
        for day in missing_days:
            for block in instance.turno_blocks(group.turno):
                injected = _inject_session(instance, schedule, meetings, group, day, block, "H25")
                if injected is not None:
                    key, meeting = injected
                    extras[key] = meeting
                    meetings[key] = meeting
                    break
        if len(extras) >= len(missing_days):
            _, cand = _with_extra_meetings(instance, schedule, extras)
            assert "H25" in _counts(instance, cand)
            return
    pytest.fail("No se encontró grupo de 3er semestre al que cubrir los 5 días")


def test_h26_bloque_de_comida_ocupado(feasible):
    instance, schedule = feasible
    candidates = (_move_meeting(instance, schedule, sid, block=4) for sid in list(schedule.meetings)[:5])
    _first_mutation(instance, schedule, "H26", candidates)


def test_h27_mas_de_seis_bloques_en_una_sala(feasible):
    instance, schedule = feasible
    sample = next(iter(schedule.meetings.values()))
    room = next(r for r in instance.rooms if r.turno == "MV")
    extras = {}
    for idx, block in enumerate(ALL_BLOCKS[:7]):
        key = f"INYECTADA-H27-{idx}"
        extras[key] = replace(sample, session_id=sample.session_id, day=0, block=block, room_id=room.id, duration=1)
    _, cand = _with_extra_meetings(instance, schedule, extras)
    assert "H27" in _counts(instance, cand)


def test_h28_docente_sin_dia_libre(feasible):
    instance, schedule = feasible
    prof_days: dict[str, set[int]] = {}
    for meeting in schedule.meetings.values():
        prof_days.setdefault(meeting.professor_id, set()).add(meeting.day)
    candidates = []
    for sid, meeting in schedule.meetings.items():
        days = prof_days[meeting.professor_id]
        if len(days) != 4:
            continue
        missing_day = next(d for d in range(5) if d not in days)
        for block in instance.turno_blocks(instance.group_map()[meeting.group_id].turno):
            for room in instance.rooms:
                if room.capacity < instance.group_map()[meeting.group_id].enrollment:
                    continue
                occupied = {
                    m.room_id for m in schedule.meetings.values()
                    if m.day == missing_day and block in range(m.block, m.end_block + 1)
                }
                if room.id in occupied:
                    continue
                candidates.append(_move_meeting(instance, schedule, sid, day=missing_day, block=block, room_id=room.id))
    _first_mutation(instance, schedule, "H28", candidates)


def test_h29_alumno_primero_con_cambio_de_edificio_consecutivo(feasible):
    instance, schedule = feasible
    courses = instance.course_map()
    groups = instance.group_map()
    first_sem_students = {
        sid for g in instance.groups
        if courses[g.course_id].semester == 1
        for sid in g.student_ids
    }
    students = instance.student_map()
    rooms = instance.room_map()
    candidates = []
    for sid, meeting in schedule.meetings.items():
        group = groups[meeting.group_id]
        shared = [s for s in group.student_ids if s in first_sem_students and not students[s].needs_accessible]
        if not shared:
            continue
        for other in schedule.meetings.values():
            if other.day != meeting.day or other.session_id == sid:
                continue
            if not set(shared) & set(groups[other.group_id].student_ids):
                continue
            for target_block in (other.block - meeting.duration, other.end_block + 1):
                if target_block not in instance.turno_blocks(group.turno):
                    continue
                for room in instance.rooms:
                    if room.building == rooms[other.room_id].building:
                        continue
                    if room.capacity < group.enrollment or group.turno not in room.turno:
                        continue
                    occupied = {
                        m.room_id for m in schedule.meetings.values()
                        if m.day == meeting.day and target_block in range(m.block, m.end_block + 1)
                    }
                    if room.id in occupied:
                        continue
                    candidates.append(_move_meeting(instance, schedule, sid, block=target_block, room_id=room.id))
    _first_mutation(instance, schedule, "H29", candidates)


def test_h30_mas_de_dos_sesiones_de_laboratorio_en_una_sala(feasible):
    instance, schedule = feasible
    lab_room = next(r for r in instance.rooms if any(eq.startswith("lab_") for eq in r.equipment))
    lab_sid = next(sid for sid, (_, spec) in instance.session_map().items() if spec.needs_lab)
    sample = schedule.meetings[lab_sid]
    extras = {}
    free_blocks = [b for b in MORNING_BLOCKS if not any(
        m.day == 0 and b in range(m.block, m.end_block + 1) and m.room_id == lab_room.id
        for m in schedule.meetings.values()
    )]
    for idx, block in enumerate(free_blocks[:3]):
        key = f"INYECTADA-H30-{idx}"
        extras[key] = replace(sample, day=0, block=block, room_id=lab_room.id, duration=1)
    _, cand = _with_extra_meetings(instance, schedule, extras)
    assert "H30" in _counts(instance, cand)
