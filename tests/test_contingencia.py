"""Pruebas de contingencias, mínima perturbación y verificación con validate."""

from __future__ import annotations

import copy
import json
from dataclasses import asdict
from pathlib import Path

import pytest

from horarios_pareto import contingencia, optimizer, validator

ROOT = Path(__file__).resolve().parent.parent
RESULTADOS = ROOT / "data" / "resultados.json"


@pytest.fixture(scope="module")
def base():
    """Instancia, mejor horario exportado y pronóstico de demanda."""
    instance, schedule = contingencia.schedule_from_resultados(RESULTADOS)
    payload = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    return instance, schedule, payload["demand"]["forecast"], payload


def test_schedule_from_resultados_coincide_con_mejor_solucion(base):
    """El horario reconstruido replica best_meetings y pasa las 30 reglas duras."""
    instance, schedule, forecast, payload = base
    assert schedule.instance_id == instance.id
    assert len(schedule.meetings) == len(instance.session_map()) == len(payload["best_meetings"])
    rows = {row["session_id"]: row for row in payload["best_meetings"]}
    for sid, meeting in schedule.meetings.items():
        row = rows[sid]
        assert meeting.group_id == row["group_id"]
        assert meeting.professor_id == row["professor_id"]
        assert meeting.room_id == row["room_id"]
        assert meeting.day == row["day"]
        assert meeting.block == row["block"]
        assert meeting.duration == row["duration"]
    report = validator.validate(instance, schedule, forecast=forecast)
    assert report.valid is True
    assert report.violations == []


def test_schedule_from_resultados_rechaza_inconsistencias(tmp_path):
    """Une fila corrupta o sesión inexistente provoca ValueError."""
    payload = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    payload["best_meetings"][0]["duration"] = 99
    bad = tmp_path / "resultados_bad.json"
    bad.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError):
        contingencia.schedule_from_resultados(bad)

    payload = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    payload["best_meetings"][0]["session_id"] = "NO-EXISTE"
    bad.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError):
        contingencia.schedule_from_resultados(bad)


def test_docente_ausente_valido_y_minimo(base):
    """Ausencia de 2 bloques: 0 violaciones y el mínimo probado de movimientos."""
    instance, schedule, forecast, _ = base
    incidente = contingencia.Incidente(
        "docente_ausente", 2, 1, "P09", 2, "Incapacidad temporal de P09"
    )
    result = contingencia.resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    assert result.valida is True
    assert result.solucion_reparada is not None
    assert isinstance(result.tiempo_s, float) and result.tiempo_s >= 0
    assert len(result.cambios) == result.movimientos == result.afectados["sesiones"]
    assert result.movimientos > 0
    assert set(result.solucion_reparada.meetings) == set(instance.session_map())

    modificada = contingencia._apply_incidente(instance, incidente)
    assert (2, 1) in modificada.professor_map()["P09"].unavailable
    assert (2, 2) in modificada.professor_map()["P09"].unavailable
    report = validator.validate(modificada, result.solucion_reparada, forecast=forecast)
    assert report.valid is True
    assert report.violations == []

    for change in result.cambios:
        assert set(change) >= {"session_id", "group_id", "antes", "despues"}
        for key in ("dia", "bloque", "aula", "docente", "hora"):
            assert key in change["antes"] and key in change["despues"]
        assert change["antes"] != change["despues"]

    grupos = modificada.group_map()
    expected_students = sorted({
        stid
        for change in result.cambios
        for stid in grupos[change["group_id"]].student_ids
    })
    assert result.afectados["alumnos"] == expected_students
    assert result.afectados["docentes"] == sorted({
        m.professor_id
        for change in result.cambios
        for m in (schedule.meetings[change["session_id"]],
                  result.solucion_reparada.meetings[change["session_id"]])
    })

    ctx = optimizer._Context(modificada, forecast)
    contingencia._narrow_domains(ctx)
    base_assign = {sid: (m.day, m.block, m.room_id) for sid, m in schedule.meetings.items()}
    model, x = optimizer._build_model(ctx, hints=base_assign)
    contingencia._movement_objective(model, x, base_assign, ctx, cap=result.movimientos - 1)
    _assign, status = contingencia._solve(model, x, 5.0, 42)
    assert status in ("INFEASIBLE", "UNKNOWN")


def test_aula_fuera_servicio_elimina_sala(base):
    """Un aula retirada no aparece en la solución reparada ni en la instancia."""
    instance, schedule, forecast, _ = base
    sala = "A-103"
    incidente = contingencia.Incidente(
        "aula_fuera_servicio", 0, 0, sala, 1, "Mantenimiento de A-103"
    )
    result = contingencia.resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    assert result.valida is True
    assert result.solucion_reparada is not None
    assert sala not in contingencia._apply_incidente(instance, incidente).room_map()
    assert all(m.room_id != sala for m in result.solucion_reparada.meetings.values())
    assert sala in result.afectados["aulas"]
    assert result.movimientos > 0
    report = validator.validate(
        contingencia._apply_incidente(instance, incidente),
        result.solucion_reparada,
        forecast=forecast,
    )
    assert report.valid is True
    assert len(result.cambios) == result.movimientos


def test_evento_extra_respeta_evento(base):
    """Evento global y evento de turno: sin sesiones en los bloques bloqueados."""
    instance, schedule, forecast, _ = base
    for objetivo, bloque, duracion in (("", 1, 1), ("M", 6, 2)):
        incidente = contingencia.Incidente(
            "evento_extra", 2, bloque, objetivo, duracion, "Evento institucional"
        )
        result = contingencia.resolver_contingencia(
            instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
        )
        assert result.valida is True
        assert result.solucion_reparada is not None
        modificada = contingencia._apply_incidente(instance, incidente)
        report = validator.validate(modificada, result.solucion_reparada, forecast=forecast)
        assert report.valid is True
        assert report.violations == []
        for meeting in result.solucion_reparada.meetings.values():
            group = modificada.group_map()[meeting.group_id]
            if meeting.day == incidente.dia and (not objetivo or group.turno == objetivo):
                assert not (set(meeting.blocks) & set(range(bloque, bloque + duracion)))
        assert set(result.solucion_reparada.meetings) == set(instance.session_map())


def test_instancia_y_horario_original_no_se_mutan(base):
    """Las copias modificadas nunca alteran la instancia ni el horario de entrada."""
    instance, schedule, forecast, _ = base
    before = copy.deepcopy(asdict(instance))
    before_schedule = copy.deepcopy(asdict(schedule))
    incidents = [
        contingencia.Incidente("docente_ausente", 2, 1, "P09", 2, ""),
        contingencia.Incidente("aula_fuera_servicio", 0, 0, "A-103", 1, ""),
        contingencia.Incidente("evento_extra", 1, 3, "", 1, ""),
        contingencia.Incidente("aula_fuera_servicio", 0, 0, "L-101", 1, ""),
    ]
    for incidente in incidents:
        contingencia.resolver_contingencia(
            instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
        )
        assert asdict(instance) == before
        assert asdict(schedule) == before_schedule


def test_caso_imposible_devuelve_sin_solucion(base):
    """Sin dominio factible devuelve valida=False, None y una nota explicativa."""
    instance, schedule, forecast, _ = base
    incidente = contingencia.Incidente(
        "aula_fuera_servicio", 0, 0, "L-101", 1, "Retiro del único laboratorio de química"
    )
    result = contingencia.resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    assert result.valida is False
    assert result.solucion_reparada is None
    assert result.cambios == []
    assert result.movimientos == 0
    assert result.afectados["sesiones"] == 0
    assert "dominios factibles" in result.nota
    assert result.tiempo_s <= 27.0


def test_determinismo_y_serializacion(base):
    """Mismo incidente produce el mismo diff y to_dict con el contrato acordado."""
    instance, schedule, forecast, _ = base
    incidente = contingencia.Incidente("docente_ausente", 2, 1, "P09", 2, "Demo")
    first = contingencia.resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    second = contingencia.resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    assert first.to_dict()["cambios"] == second.to_dict()["cambios"]
    payload = first.to_dict()
    assert set(payload) >= {"incidente", "resumen", "cambios", "nota"}
    assert set(payload["resumen"]) >= {"movimientos", "afectados", "valida", "tiempo_s"}
    assert payload["resumen"]["movimientos"] == first.movimientos
    assert payload["resumen"]["valida"] is True
    assert payload["incidente"]["tipo"] == "docente_ausente"


def test_main_escribe_demo_real():
    """El demo JSON se genera desde resultados.json con un incidente verificado."""
    contingencia.main()
    demo = json.loads((ROOT / "data" / "contingencia_demo.json").read_text(encoding="utf-8"))
    assert demo["incidente"]["tipo"] == "docente_ausente"
    assert set(demo["resumen"]) >= {"movimientos", "afectados", "valida", "tiempo_s"}
    assert demo["resumen"]["valida"] is True
    assert demo["resumen"]["movimientos"] == len(demo["cambios"]) > 0
    assert demo["nota"]
