"""Pruebas deterministas del generador, la instancia y el módulo de E/S."""

from __future__ import annotations

from dataclasses import asdict

from horarios_pareto import domain as D
from horarios_pareto import generator, io, validator


def _instance():
    return generator.generate_instance(42)


def test_reproducibilidad_con_semilla():
    """La misma semilla produce exactamente la misma instancia y el mismo baseline."""
    first = _instance()
    second = _instance()
    assert asdict(first) == asdict(second)
    assert first.seed == 42
    assert generator.generate_instance(7).id != first.id


def test_integridad_de_referencias():
    """Todos los identificadores y relaciones de la instancia existen en su catálogo."""
    instance = _instance()
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    groups = instance.group_map()
    students = instance.student_map()
    session_map = instance.session_map()

    assert len(rooms) == len(instance.rooms)
    assert len(professors) == len(instance.professors)
    assert len(courses) == len(instance.courses)
    assert len(groups) == len(instance.groups)
    assert len(students) == len(instance.students)
    assert len(session_map) == sum(len(g.sessions) for g in instance.groups)
    assert any("lab" in r.id.lower() or "lab" in r.name.lower() for r in instance.rooms)

    for group in instance.groups:
        assert group.course_id in courses
        assert group.professor_id in professors
        assert group.turno in D.TURNS
        assert group.enrollment >= group.min_enrollment > 0
        assert set(group.student_ids) <= set(students)
        assert all(students[sid].turno == group.turno for sid in group.student_ids)
        for spec in group.sessions:
            assert spec.id in session_map
            assert session_map[spec.id] == (group, spec)

    for course in instance.courses:
        assert set(course.prerequisites) <= set(courses)

    for event in instance.events:
        assert event.day in range(len(instance.days))
        assert event.block in D.ALL_BLOCKS
        assert set(event.group_ids) <= set(groups)

    for record in instance.historical:
        assert record.group_id in groups
        assert record.course_id in courses
        assert record.turno in D.TURNS
        assert record.enrolled >= 0
        assert record.prior_enrolled >= 0
        assert record.capacity > 0

    for session_id, meeting in instance.baseline.items():
        assert session_id == meeting.session_id
        assert meeting.session_id in session_map
        group, spec = session_map[meeting.session_id]
        assert meeting.group_id == group.id
        assert meeting.professor_id == group.professor_id
        assert meeting.duration == spec.duration
        assert meeting.room_id in rooms


def test_turnos_y_bloques_validos():
    """El baseline respeta turno, duración y bloque de comida; no es válido en lo demás."""
    instance = _instance()
    session_map = instance.session_map()
    assert set(instance.baseline) == set(session_map)
    assert len(instance.rooms) >= 11
    assert len(instance.days) == 5
    assert D.LUNCH_BLOCK == 4

    for meeting in instance.baseline.values():
        group, spec = session_map[meeting.session_id]
        allowed = instance.turno_blocks(group.turno)
        assert meeting.blocks == tuple(range(meeting.block, meeting.block + spec.duration))
        assert all(b in allowed for b in meeting.blocks)
        assert D.LUNCH_BLOCK not in meeting.blocks
        room = instance.room_map()[meeting.room_id]
        assert room.turno == "MV" or group.turno in room.turno


def test_historial_cuatro_periodos():
    """El historial sintético cubre 4 periodos y conserva señal de demanda."""
    instance = _instance()
    periods = sorted({record.period for record in instance.historical})
    assert len(periods) == 4
    assert len(instance.historical) >= 100
    assert any(record.is_elective for record in instance.historical)
    assert any(record.enrolled != record.prior_enrolled for record in instance.historical)


def test_baseline_con_violaciones():
    """La línea base artesanal es inválida y el reporte contiene violaciones reales."""
    instance = _instance()
    baseline_schedule = D.Schedule(instance_id=instance.id, meetings=dict(instance.baseline))
    report = validator.validate(instance, baseline_schedule)
    assert report.valid is False
    assert len(report.violations) > 0
    assert report.hard_checked == len(validator.HARD_RULES) >= 25
    assert sum(report.counts.values()) == len(report.violations)
    assert any(count > 0 for count in report.counts.values())


def test_roundtrip_io(tmp_path):
    """Guardar y cargar instancia y horario conserva los datos y genera filas legibles."""
    instance = _instance()
    instance_path = tmp_path / "instancia.json"
    schedule_path = tmp_path / "horario.json"
    io.save_instance(instance, instance_path)
    loaded = io.load_instance(instance_path)
    assert asdict(loaded) == asdict(instance)

    schedule = D.Schedule(instance_id=instance.id, meetings=dict(instance.baseline))
    io.save_schedule(schedule, schedule_path)
    loaded_schedule = io.load_schedule(schedule_path)
    assert asdict(loaded_schedule) == asdict(schedule)

    rows = io.schedule_to_rows(instance, loaded_schedule)
    assert len(rows) == len(instance.baseline)
    assert set(rows[0]) >= {"Materia", "Grupo", "Docente", "Aula", "Día", "Hora"}
