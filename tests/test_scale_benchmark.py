"""Scalability tests (plantel replication) and measurement limits."""

from __future__ import annotations

import json

import pytest

from noclash import scale_benchmark, generator, io


def test_instancia_scale_benchmarkda_factor_uno_igual_base():
    """Factor 1.0 devuelve exactamente la instancia base sin prefijos."""
    base = generator.generate_instance(42)
    instancia = scale_benchmark.instancia_scale_benchmarkda(1.0, seed=42)
    assert instancia == base
    assert instancia.id == base.id
    assert instancia.name == base.name


@pytest.mark.parametrize("factor,planteles", [(1.5, 2), (2.0, 2)])
def test_referencias_internas_validas(factor, planteles):
    """Prerrequisitos, alumnos, sesiones, eventos, histórico y baseline son coherentes."""
    instancia = scale_benchmark.instancia_scale_benchmarkda(factor, seed=42)
    rooms = instancia.room_map()
    professors = instancia.professor_map()
    courses = instancia.course_map()
    groups = instancia.group_map()
    students = instancia.student_map()
    sessions = instancia.session_map()

    todos_los_ids = [
        obj.id
        for obj in (
            instancia.rooms
            + instancia.professors
            + instancia.courses
            + instancia.groups
            + instancia.students
            + instancia.events
        )
    ]
    assert len(todos_los_ids) == len(set(todos_los_ids))
    assert len({gid.split("-")[0] for gid in groups}) == planteles

    for course in instancia.courses:
        assert all(prereq in courses for prereq in course.prerequisites)
        assert all(prereq.startswith(course.id[:3]) for prereq in course.prerequisites)

    for group in instancia.groups:
        assert group.course_id in courses
        assert group.professor_id in professors
        assert all(sid in students for sid in group.student_ids)
        assert len(group.student_ids) == group.enrollment
        for spec in group.sessions:
            assert spec.id in sessions
            assert sessions[spec.id][0].id == group.id

    for event in instancia.events:
        assert all(gid in groups for gid in event.group_ids)

    for record in instancia.historical:
        assert record.group_id in groups
        assert record.course_id in courses

    assert set(instancia.baseline) == set(sessions)
    for sid, meeting in instancia.baseline.items():
        group, spec = sessions[sid]
        assert meeting.session_id == sid
        assert meeting.group_id == group.id
        assert meeting.professor_id == group.professor_id
        assert meeting.professor_id in professors
        assert meeting.room_id in rooms
        assert meeting.duration == spec.duration


def test_instancia_scale_benchmarkda_dos_duplica_y_round_trip_io(tmp_path):
    """Factor 2.0 duplica entidades con IDs únicos y sobrevive a save/load exacto."""
    base = generator.generate_instance(42)
    instancia = scale_benchmark.instancia_scale_benchmarkda(2.0, seed=42)

    assert instancia.id != base.id
    assert "2×" in instancia.name
    for campo in ("rooms", "professors", "courses", "groups", "students", "events", "historical"):
        assert len(getattr(instancia, campo)) == 2 * len(getattr(base, campo))
    assert len(instancia.baseline) == 2 * len(base.baseline)
    assert len(instancia.session_map()) == 2 * len(base.session_map())
    assert instancia_round_trip(instancia, tmp_path) == instancia


def instancia_round_trip(instancia, tmp_path):
    """Guarda y recarga la instancia mediante el contrato de IO."""
    destino = tmp_path / "instancia_scale_benchmarkda.json"
    io.save_instance(instancia, destino)
    return io.load_instance(destino)


def test_instancia_scale_benchmarkda_determinism():
    """La misma semilla y factor producen instancias idénticas."""
    assert scale_benchmark.instancia_scale_benchmarkda(1.5, seed=42) == scale_benchmark.instancia_scale_benchmarkda(1.5, seed=42)


def test_factor_invalido():
    """Factores no positivos o no finitos se rechazan explícitamente."""
    with pytest.raises(ValueError):
        scale_benchmark.instancia_scale_benchmarkda(0.0)
    with pytest.raises(ValueError):
        scale_benchmark.instancia_scale_benchmarkda(float("nan"))


def test_benchmark_scale_benchmark_factor_uno_valido():
    """Una corrida a factor 1.0 devuelve la mejor solución validada con 0 violaciones."""
    corridas = scale_benchmark.benchmark_scale_benchmark(factores=(1.0,), seed=42, time_limit=30.0)
    assert len(corridas) == 1
    run = corridas[0]
    assert isinstance(run, scale_benchmark.EscalaRun)
    assert run.factor == 1.0
    assert run.planteles == 1
    assert run.groups == len(generator.generate_instance(42).groups)
    assert run.sessions == len(generator.generate_instance(42).session_map())
    assert run.feasible is True
    assert run.front_size >= 1
    assert run.runtime_s > 0
    assert run.violations_best == 0
    assert run.status == "FEASIBLE"
    assert "sin acoplamiento" in run.nota
    assert "NO simula un plantel único gigante" in run.nota
    assert json.loads(json.dumps(run.to_dict())) == run.to_dict()
    assert set(run.to_dict()) == {
        "factor", "planteles", "groups", "sessions", "feasible",
        "front_size", "runtime_s", "violations_best", "status", "nota",
    }
