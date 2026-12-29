"""Pruebas de modo sombra: auditoría sin publicación, diff y bitácora append-only."""

from __future__ import annotations

import copy
import json
from datetime import date
from pathlib import Path

import pytest

from horarios_pareto import io, modo_sombra, objectives, perfiles
from horarios_pareto.domain import Meeting, Schedule

ROOT = Path(__file__).resolve().parent.parent
RESULTADOS = ROOT / "data" / "resultados.json"
INSTANCIA = ROOT / "data" / "instancia_prepa.json"
TIME_LIMIT = 20.0  # margen estable para CP-SAT bajo carga de la suite completa
CAMPOS_DETALLE = {"dia", "dia_indice", "bloque", "aula", "docente", "hora"}
CAMPOS_DIFF = {"session_id", "group_id", "antes", "despues"}


@pytest.fixture(scope="module")
def datos():
    """Instancia sintética, pronóstico y línea base artesanal sin validar."""
    instance = io.load_instance(INSTANCIA)
    forecast = json.loads(RESULTADOS.read_text(encoding="utf-8"))["demand"]["forecast"]
    actual = Schedule(
        instance_id=instance.id,
        meetings=dict(instance.baseline),
        strategy="artesanal_simulado_sintetico",
    )
    return instance, forecast, actual


@pytest.fixture(scope="module")
def sombra(datos):
    """Una corrida real de modo sombra reutilizada por las pruebas de lectura."""
    instance, forecast, actual = datos
    snapshot = copy.deepcopy(actual.meetings)
    kwargs = {
        "forecast": forecast,
        "seed": 42,
        "time_limit": TIME_LIMIT,
        "procedencia": "línea base artesanal sintética (prueba)",
    }
    result = modo_sombra.modo_sombra(instance, actual, **kwargs)
    if result.propuesta is None:
        # El optimizador corta por reloj de pared; bajo carga de la suite completa
        # un segundo intento con más presupuesto evita falsos negativos.
        result = modo_sombra.modo_sombra(instance, actual, **{**kwargs, "time_limit": 30.0})
    assert actual.meetings == snapshot, "modo_sombra no debe mutar el horario vigente"
    return result


def test_vigente_invalido_y_propuesta_valida_cero_violaciones(sombra):
    """La línea base artesanal falla reglas duras; la propuesta pasa las 30 con 0 violaciones."""
    assert sombra.validacion_actual.valid is False
    assert sombra.validacion_actual.violations
    assert sombra.bitacora.violaciones_antes == len(sombra.validacion_actual.violations) > 0
    assert sombra.propuesta is not None
    assert sombra.validacion_propuesta is not None
    assert sombra.validacion_propuesta.valid is True
    assert sombra.validacion_propuesta.violations == []
    assert sombra.bitacora.violaciones_despues == 0
    assert sombra.bitacora.accion == "modo_sombra"
    assert sombra.bitacora.semilla == 42
    assert sombra.bitacora.perfil == "por_defecto"
    assert date.fromisoformat(sombra.bitacora.fecha)
    assert sombra.bitacora.resumen["horario_publicado"] is False
    assert sombra.bitacora.resumen["propuesta_valida"] is True


def test_diff_y_afectados_coherentes(sombra, datos):
    """El diff solo lista sesiones movidas y los afectados se derivan del catálogo."""
    instance, _forecast, actual = datos
    propuesta = sombra.propuesta
    assert propuesta is not None
    assert set(propuesta.meetings) == set(instance.session_map())
    assert sombra.diff
    assert len(sombra.diff) == sombra.bitacora.movimientos == sombra.afectados["sesiones"]

    movidas = set()
    alumnos: set[str] = set()
    docentes: set[str] = set()
    aulas: set[str] = set()
    for cambio in sombra.diff:
        assert set(cambio) == CAMPOS_DIFF
        assert set(cambio["antes"]) == CAMPOS_DETALLE
        assert set(cambio["despues"]) == CAMPOS_DETALLE
        sid = cambio["session_id"]
        movidas.add(sid)
        assert sid in instance.session_map()
        group, _spec = instance.session_map()[sid]
        assert cambio["group_id"] == group.id
        assert (
            cambio["antes"]["dia_indice"],
            cambio["antes"]["bloque"],
            cambio["antes"]["aula"],
        ) != (
            cambio["despues"]["dia_indice"],
            cambio["despues"]["bloque"],
            cambio["despues"]["aula"],
        )
        alumnos.update(group.student_ids)
        docentes.update((cambio["antes"]["docente"], cambio["despues"]["docente"]))
        aulas.update((cambio["antes"]["aula"], cambio["despues"]["aula"]))

    for sid, before in actual.meetings.items():
        after = propuesta.meetings[sid]
        igual = (before.day, before.block, before.room_id) == (
            after.day,
            after.block,
            after.room_id,
        )
        assert (sid not in movidas) == igual

    assert sombra.afectados["alumnos"] == sorted(alumnos)
    assert sombra.afectados["docentes"] == sorted(docentes)
    assert sombra.afectados["aulas"] == sorted(aulas)
    assert sombra.bitacora.resumen["afectados"]["sesiones"] == len(sombra.diff)


def test_comparacion_objetivos_sobre_los_seis_crudos(sombra, datos):
    """La comparación usa evaluate() y delta = despues - antes para cada objetivo."""
    instance, forecast, actual = datos
    propuesta = sombra.propuesta
    assert propuesta is not None
    assert set(sombra.comparacion_objetivos) == set(objectives.OBJECTIVE_NAMES)
    antes = objectives.evaluate(instance, actual, forecast=forecast)
    despues = objectives.evaluate(instance, propuesta, forecast=forecast)
    for name in objectives.OBJECTIVE_NAMES:
        fila = sombra.comparacion_objetivos[name]
        assert set(fila) == {"antes", "despues", "delta"}
        assert fila["antes"] == pytest.approx(antes[name])
        assert fila["despues"] == pytest.approx(despues[name])
        assert fila["delta"] == pytest.approx(despues[name] - antes[name])


def test_no_publica_ni_modifica_entradas_de_datos(sombra, datos):
    """Ni el horario vigente ni los JSON de datos se alteran."""
    _instance, _forecast, actual = datos
    snapshot = copy.deepcopy(actual.meetings)
    resultados_antes = RESULTADOS.read_text(encoding="utf-8")
    instancia_antes = INSTANCIA.read_text(encoding="utf-8")
    payload = sombra.to_dict()
    assert sombra.propuesta is not None
    assert payload["propuesta"]["meetings"]
    assert actual.meetings == snapshot
    assert RESULTADOS.read_text(encoding="utf-8") == resultados_antes
    assert INSTANCIA.read_text(encoding="utf-8") == instancia_antes


def test_registrar_bitacora_acumula_dos_entradas_sin_sobrescribir(sombra, tmp_path):
    """JSONL UTF-8 append-only: crea directorios y conserva la primera entrada."""
    target = tmp_path / "anexos" / "bitacora.jsonl"
    modo_sombra.registrar_bitacora(sombra.bitacora, target)
    primera = target.read_text(encoding="utf-8")
    assert "línea base artesanal sintética" in primera  # ensure_ascii=False
    entry_dos = modo_sombra.BitacoraEntry(
        fecha=sombra.bitacora.fecha,
        accion="modo_sombra",
        perfil="prepa_mx",
        semilla=7,
        procedencia="segunda corrida de auditoría",
        violaciones_antes=12,
        violaciones_despues=0,
        movimientos=3,
        resumen={"causa": "", "nota": "prueba de anexo"},
    )
    modo_sombra.registrar_bitacora(entry_dos, target)
    lineas = target.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    assert lineas[0] == primera.strip()
    assert json.loads(lineas[0]) == sombra.bitacora.to_dict()
    assert json.loads(lineas[1]) == entry_dos.to_dict()


@pytest.mark.parametrize("caso", ["falta_session_id", "session_id_desconocido", "clave_desalineada"])
def test_horario_incompatible_devuelve_sin_propuesta_y_sin_excepcion(datos, caso):
    """Sin compatibilidad con el catálogo: H01, propuesta=None, diff=[] y causa explícita."""
    instance, _forecast, actual = datos
    meetings = dict(actual.meetings)
    if caso == "falta_session_id":
        del meetings[next(iter(meetings))]
    elif caso == "session_id_desconocido":
        meetings["NO-EXISTE-S1"] = Meeting("NO-EXISTE-S1", "G01", "P01", "A-101", 0, 0)
    else:
        sid = next(iter(meetings))
        meetings["CLAVE-ERRONEA"] = meetings.pop(sid)
    incompatible = Schedule(instance.id, meetings)
    result = modo_sombra.modo_sombra(
        instance,
        incompatible,
        seed=42,
        time_limit=0.1,
        perfil=perfiles.PERFIL_PREPA_MX,
    )
    assert result.validacion_actual.valid is False
    assert result.validacion_actual.counts["H01"] > 0
    assert result.propuesta is None
    assert result.validacion_propuesta is None
    assert result.diff == []
    assert result.afectados == {
        "alumnos": [],
        "docentes": [],
        "aulas": [],
        "sesiones": 0,
    }
    assert all(
        fila["despues"] is None and fila["delta"] is None
        for fila in result.comparacion_objetivos.values()
    )
    assert result.bitacora.violaciones_despues == -1
    assert result.bitacora.movimientos == 0
    assert result.bitacora.perfil == "prepa_mx"
    assert result.bitacora.resumen["validacion_actual"]["reglas_despachadas"] == []
    assert result.bitacora.resumen["causa"]


def test_perfil_con_reglas_despachadas_queda_registrado(datos):
    """El perfil y sus reglas desactivadas quedan en la bitácora para auditoría."""
    instance, _forecast, actual = datos
    meetings = dict(actual.meetings)
    del meetings[next(iter(meetings))]
    result = modo_sombra.modo_sombra(
        instance,
        Schedule(instance.id, meetings),
        perfil=perfiles.PERFIL_HOSPITAL,
        time_limit=0.1,
    )
    assert result.bitacora.perfil == "hospital"
    assert set(result.bitacora.resumen["validacion_actual"]["reglas_despachadas"]) == {
        "H25",
        "H29",
    }


def test_to_dict_es_json_serializable(sombra):
    """Ambos to_dict() entregan estructuras planas serializables."""
    entry = json.loads(json.dumps(sombra.bitacora.to_dict(), ensure_ascii=False))
    assert set(entry) == {
        "fecha",
        "accion",
        "perfil",
        "semilla",
        "procedencia",
        "violaciones_antes",
        "violaciones_despues",
        "movimientos",
        "resumen",
    }
    assert "firma_sha256" in entry["resumen"]
    payload = json.loads(json.dumps(sombra.to_dict(), ensure_ascii=False))
    assert set(payload) == {
        "validacion_actual",
        "propuesta",
        "validacion_propuesta",
        "diff",
        "afectados",
        "comparacion_objetivos",
        "bitacora",
    }
    assert payload["bitacora"] == entry


def test_main_demo_escribe_solo_bitacora_demo(tmp_path, monkeypatch, capsys):
    """La demo usa resultados.json + instancia_prepa.json y solo anexa bitacora_demo.jsonl."""
    resultados_antes = RESULTADOS.read_text(encoding="utf-8")
    instancia_antes = INSTANCIA.read_text(encoding="utf-8")
    demo = tmp_path / "bitacora_demo.jsonl"
    monkeypatch.setattr(modo_sombra, "DEFAULT_BITACORA_DEMO", demo)
    monkeypatch.setattr(modo_sombra, "DEFAULT_TIME_LIMIT", 30.0)
    modo_sombra.main()
    salida = capsys.readouterr().out
    lineas = demo.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    entry = json.loads(lineas[0])
    assert entry["accion"] == "modo_sombra"
    assert "sintética" in entry["procedencia"]
    assert entry["violaciones_antes"] > 0
    assert entry["violaciones_despues"] == 0
    assert entry["movimientos"] == entry["resumen"]["afectados"]["sesiones"]
    assert "Violaciones:" in salida
    assert RESULTADOS.read_text(encoding="utf-8") == resultados_antes
    assert INSTANCIA.read_text(encoding="utf-8") == instancia_antes
