"""Pruebas de perfiles de reglas por institución (Nivel 7, P1).

Verifica la API declarativa, el muro H01–H05, la auditoría del reporte y que
cada parámetro del catálogo está conectado de forma real a un límite de
``validator.validate`` mediante mutaciones mínimas sobre casos sintéticos.
"""

from __future__ import annotations

import json
from dataclasses import replace

import pytest

from horarios_pareto import domain as D
from horarios_pareto import generator, io, optimizer, validator
from horarios_pareto.kit import adaptar, load_config
from horarios_pareto.perfiles import (
    PARAMETROS_PERMITIDOS,
    PERFILES_INCLUIDOS,
    REGLAS_BLOQUEADAS,
    VALORES_BASE,
    PerfilReglas,
    cargar_perfil,
    perfil_por_defecto,
    validar_perfil,
)

_SALAS = [
    D.Room("A1", "Aula A1", 30, "A", ("proyector",), True, "MV"),
    D.Room("A2", "Aula A2", 30, "A", (), False, "MV"),
    D.Room("A3", "Aula A3", 30, "A", (), False, "MV"),
    D.Room("A4", "Aula A4", 30, "A", (), False, "MV"),
    D.Room("A5", "Aula A5", 30, "A", (), False, "MV"),
    D.Room("B1", "Aula B1", 30, "B", (), False, "MV"),
    D.Room("B2", "Aula B2", 30, "B", (), False, "MV"),
    D.Room("L1", "Lab L1", 30, "A", ("lab",), True, "MV"),
]
_PROFESORES = [
    D.Professor(f"P{i}", f"Docente {i}", "General", max_blocks_day=4, max_blocks_week=12)
    for i in range(1, 9)
]
_ALUMNOS = [D.Student(f"S{i}", "M") for i in range(1, 7)] + [
    D.Student(f"S{i}", "V") for i in range(7, 11)
]
_CURSOS = [
    D.Course("C1", "Curso general", 2, "General"),
    D.Course("CL", "Curso de laboratorio", 2, "General", requires_lab=True, equipment=("lab",)),
    D.Course("C3", "Curso de tercer semestre", 3, "General"),
]


def _meet(sid: str, gid: str, pid: str, rid: str, day: int, block: int, duration: int = 1) -> D.Meeting:
    return D.Meeting(
        session_id=sid,
        group_id=gid,
        professor_id=pid,
        room_id=rid,
        day=day,
        block=block,
        duration=duration,
    )


def _grupo(gid: str, pid: str, student: str, sessions: tuple[D.SessionSpec, ...], *,
           turno: str = "M", course_id: str = "C1") -> D.Group:
    return D.Group(
        id=gid,
        course_id=course_id,
        turno=turno,
        professor_id=pid,
        enrollment=10,
        min_enrollment=5,
        student_ids=(student,),
        sessions=sessions,
    )


def _caso(
    groups: list[D.Group],
    meetings: list[D.Meeting],
    *,
    courses: list[D.Course] | None = None,
) -> tuple[D.SchoolInstance, D.Schedule]:
    instance = D.SchoolInstance(
        id="mini",
        name="Caso mínimo de prueba de perfiles",
        rooms=list(_SALAS),
        professors=list(_PROFESORES),
        courses=list(courses) if courses is not None else list(_CURSOS),
        groups=groups,
        students=list(_ALUMNOS),
        events=[],
    )
    schedule = D.Schedule(instance_id="mini", meetings={m.session_id: m for m in meetings})
    return instance, schedule


def _casos_parametros() -> list[tuple]:
    """Casos con 0 violaciones en base y una sola violación al ajustar un parámetro."""
    casos: list[tuple] = []

    # H15 · max_daily_student_blocks: 4 bloques de un alumno en un día.
    g = _grupo("G1", "P1", "S1", (D.SessionSpec("a", 2), D.SessionSpec("b", 2)))
    inst, sched = _caso(
        [g],
        [_meet("a", "G1", "P1", "A1", 0, 0, 2), _meet("b", "G1", "P1", "A1", 0, 2, 2)],
    )
    casos.append(("max_daily_student_blocks", 3, "H15", "limit", 3, inst, sched))

    # H24 · max_daily_group_sessions: 3 sesiones de un grupo en un día.
    g = _grupo("G1", "P1", "S1", tuple(D.SessionSpec(f"s{i}") for i in range(3)))
    inst, sched = _caso(
        [g],
        [_meet(f"s{i}", "G1", "P1", "A1", 0, i) for i in range(3)],
    )
    casos.append(("max_daily_group_sessions", 2, "H24", "limit", 2, inst, sched))

    # H27 · max_daily_room_blocks: 6 bloques ocupados en la misma sala.
    groups = [
        _grupo("G1", "P1", "S1", (D.SessionSpec("g1a"), D.SessionSpec("g1b"))),
        _grupo("G2", "P2", "S2", (D.SessionSpec("g2a"), D.SessionSpec("g2b"))),
        _grupo("G3", "P3", "S7", (D.SessionSpec("g3a"), D.SessionSpec("g3b")), turno="V"),
    ]
    meetings = [
        _meet("g1a", "G1", "P1", "A1", 0, 0),
        _meet("g1b", "G1", "P1", "A1", 0, 1),
        _meet("g2a", "G2", "P2", "A1", 0, 2),
        _meet("g2b", "G2", "P2", "A1", 0, 3),
        _meet("g3a", "G3", "P3", "A1", 0, 6),
        _meet("g3b", "G3", "P3", "A1", 0, 7),
    ]
    inst, sched = _caso(groups, meetings)
    casos.append(("max_daily_room_blocks", 5, "H27", "limit", 5, inst, sched))

    # H30 · max_daily_lab_sessions: 2 sesiones de laboratorio en L1.
    g = _grupo("G1", "P1", "S1", (D.SessionSpec("l1", 2, True), D.SessionSpec("l2", 2, True)),
               course_id="CL")
    inst, sched = _caso(
        [g],
        [_meet("l1", "G1", "P1", "L1", 0, 0, 2), _meet("l2", "G1", "P1", "L1", 0, 2, 2)],
    )
    casos.append(("max_daily_lab_sessions", 1, "H30", "limit", 1, inst, sched))

    # H22 · max_daily_professor_building_changes: 1 cambio A -> B.
    groups = [
        _grupo("G1", "P1", "S1", (D.SessionSpec("c1"),)),
        _grupo("G2", "P1", "S2", (D.SessionSpec("c2"),)),
    ]
    inst, sched = _caso(
        groups,
        [_meet("c1", "G1", "P1", "A1", 0, 0), _meet("c2", "G2", "P1", "B1", 0, 2)],
    )
    casos.append(("max_daily_professor_building_changes", 0, "H22", "changes", 1, inst, sched))

    # H17 · min_free_rooms: 4 aulas ocupadas en A dejan 2 libres.
    groups = [
        _grupo(f"G{i}", f"P{i}", f"S{i}", (D.SessionSpec(f"f{i}"),))
        for i in range(1, 5)
    ]
    meetings = [_meet(f"f{i}", f"G{i}", f"P{i}", f"A{i}", 0, 0) for i in range(1, 5)]
    inst, sched = _caso(groups, meetings)
    casos.append(("min_free_rooms", 3, "H17", "free_rooms", ["A5", "L1"], inst, sched))

    # H09 diario · max_blocks_day: 4 bloques de P1 en un día.
    groups = [
        _grupo("G1", "P1", "S1", (D.SessionSpec("d1"), D.SessionSpec("d2"))),
        _grupo("G2", "P1", "S7", (D.SessionSpec("d3"), D.SessionSpec("d4")), turno="V"),
    ]
    meetings = [
        _meet("d1", "G1", "P1", "A1", 0, 0),
        _meet("d2", "G1", "P1", "A1", 0, 1),
        _meet("d3", "G2", "P1", "A1", 0, 5),
        _meet("d4", "G2", "P1", "A1", 0, 6),
    ]
    inst, sched = _caso(groups, meetings)
    casos.append(("max_blocks_day", 3, "H09", "max_blocks_day", 3, inst, sched))

    # H09 semanal · max_blocks_week: 12 bloques de P1 en la semana.
    groups = [
        _grupo("G1", "P1", "S1", tuple(D.SessionSpec(f"wm{d}{b}") for d in range(4) for b in range(2))),
        _grupo("G2", "P1", "S7", tuple(D.SessionSpec(f"wv{d}") for d in range(4)), turno="V"),
    ]
    meetings = [
        _meet(f"wm{d}{b}", "G1", "P1", "A1", d, b)
        for d in range(4) for b in range(2)
    ] + [_meet(f"wv{d}", "G2", "P1", "A1", d, 5) for d in range(4)]
    inst, sched = _caso(groups, meetings)
    casos.append(("max_blocks_week", 10, "H09", "max_blocks_week", 10, inst, sched))

    # H12 · buffer_turnos: M termina en 2 y V inicia en 5 (2 bloques libres).
    groups = [
        _grupo("G1", "P1", "S1", (D.SessionSpec("bm", 3),)),
        _grupo("G2", "P2", "S7", (D.SessionSpec("bv"),), turno="V"),
    ]
    inst, sched = _caso(
        groups,
        [_meet("bm", "G1", "P1", "A1", 0, 0, 3), _meet("bv", "G2", "P2", "A1", 0, 5)],
    )
    casos.append(("buffer_turnos", 3, "H12", "morning_sessions", ["bm"], inst, sched))

    # H28 · min_free_days_professor: P1 imparte 4 días, deja 1 libre.
    g = _grupo("G1", "P1", "S1", tuple(D.SessionSpec(f"fd{d}") for d in range(4)))
    inst, sched = _caso([g], [_meet(f"fd{d}", "G1", "P1", "A1", d, 0) for d in range(4)])
    casos.append(("min_free_days_professor", 2, "H28", "days_with_class", [0, 1, 2, 3], inst, sched))

    return casos


_CASOS = _casos_parametros()


def test_api_y_catalogo_de_parametros():
    """Los 10 parámetros declarados son los que realmente gobiernan el validador."""
    assert set(PARAMETROS_PERMITIDOS) == set(VALORES_BASE) | {
        "max_blocks_day", "max_blocks_week"
    }
    assert len(PARAMETROS_PERMITIDOS) == 10
    assert set(REGLAS_BLOQUEADAS) == {"H01", "H02", "H03", "H04", "H05"}
    assert set(PERFILES_INCLUIDOS) == {"prepa_mx", "hospital", "examenes"}
    for nombre, perfil in PERFILES_INCLUIDOS.items():
        assert perfil.nombre == nombre
        assert validar_perfil(perfil) == []
        recovered = cargar_perfil(perfil.to_dict())
        assert recovered == perfil


@pytest.mark.parametrize("dominio,esperado", [
    ("prepa", "prepa_mx"),
    ("prepa_mx", "prepa_mx"),
    ("hospital", "hospital"),
    ("examenes", "examenes"),
    ("exámenes", "examenes"),
])
def test_perfil_por_defecto(dominio, esperado):
    """El selector por dominio devuelve el perfil incluido correspondiente."""
    perfil = perfil_por_defecto(dominio)
    assert isinstance(perfil, PerfilReglas)
    assert perfil.nombre == esperado
    assert validar_perfil(perfil) == []


def test_perfil_por_defecto_dominio_desconocido():
    """Un dominio fuera del catálogo se rechaza con la lista de opciones."""
    with pytest.raises(ValueError, match="Dominio de perfil desconocido"):
        perfil_por_defecto("otro")


def test_cargar_perfil_desde_json(tmp_path):
    """Un perfil externo se carga desde JSON y round-trip con to_dict()."""
    payload = {
        "nombre": "plantel_x",
        "descripcion": "Turno extendido con colchón reforzado",
        "parametros": {"max_blocks_day": 5, "min_free_rooms": 2},
        "reglas_despachadas": ["H30"],
    }
    ruta = tmp_path / "plantel_x.json"
    ruta.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    perfil = cargar_perfil(ruta)
    assert perfil.nombre == "plantel_x"
    assert perfil.reglas_despachadas == ("H30",)
    assert perfil.to_dict() == payload
    assert validar_perfil(perfil) == []


def test_cargar_perfil_estructura_invalida():
    """Faltan claves obligatorias o tipos de contenedor incorrectos."""
    with pytest.raises(ValueError, match="nombre"):
        cargar_perfil({"descripcion": "sin nombre"})
    with pytest.raises(TypeError):
        cargar_perfil({"nombre": "x", "descripcion": "y", "parametros": [1]})


def test_validar_perfil_rechaza_claves_y_rangos():
    """Solo se admiten claves del catálogo, enteros y rangos declarados."""
    base = {"nombre": "prueba", "descripcion": "caso"}
    errores = validar_perfil(cargar_perfil({**base, "parametros": {"limite_inventado": 7}}))
    assert any("Parámetro no permitido" in e for e in errores)
    errores = validar_perfil(cargar_perfil({**base, "parametros": {"max_blocks_day": 99}}))
    assert any("fuera del rango" in e for e in errores)
    errores = validar_perfil(cargar_perfil({**base, "parametros": {"buffer_turnos": True}}))
    assert any("entero" in e for e in errores)
    errores = validar_perfil(cargar_perfil({**base, "parametros": {"min_free_rooms": 1.5}}))
    assert any("entero" in e for e in errores)
    errores = validar_perfil(cargar_perfil({**base, "reglas_despachadas": ["H99", "H30", "H30"]}))
    assert any("Regla desconocida" in e for e in errores)
    assert any("duplicada" in e for e in errores)


@pytest.mark.parametrize("codigo", sorted(REGLAS_BLOQUEADAS))
def test_validar_perfil_rechaza_desactivar_duras(codigo):
    """H01–H05 jamás pueden aparecer en reglas_despachadas."""
    perfil = cargar_perfil({
        "nombre": "intento",
        "descripcion": "intento de relajar el muro",
        "parametros": {},
        "reglas_despachadas": [codigo],
    })
    errores = validar_perfil(perfil)
    assert any(codigo in e and "no puede desactivarse" in e for e in errores)

    inst, sched = _caso([], [])
    with pytest.raises(ValueError, match=codigo):
        validator.validate(inst, sched, perfil=perfil.to_dict())


def test_prepa_mx_reproduce_exactamente_el_comportamiento_base():
    """El perfil prepa_mx es idéntico a validate() sin perfil."""
    instance = generator.generate_instance(42)
    schedule = D.Schedule(instance_id=instance.id, meetings=dict(instance.baseline))
    base = validator.validate(instance, schedule)
    con_perfil = validator.validate(instance, schedule, perfil=perfil_por_defecto("prepa").to_dict())
    assert type(base) is D.ValidationReport
    assert type(con_perfil) is validator.ValidationReportConPerfil
    assert isinstance(con_perfil, D.ValidationReport)
    assert con_perfil.valid == base.valid
    assert con_perfil.violations == base.violations
    assert con_perfil.counts == base.counts
    assert con_perfil.hard_checked == base.hard_checked == 30
    assert "perfil" not in base.to_dict()
    assert con_perfil.to_dict()["perfil"] == "prepa_mx"
    assert con_perfil.to_dict()["reglas_despachadas"] == []


@pytest.mark.parametrize(
    "clave,valor,regla,ev_clave,ev_valor,inst,sched",
    _CASOS,
    ids=[caso[0] for caso in _CASOS],
)
def test_parametros_conectados_a_limites_reales(clave, valor, regla, ev_clave, ev_valor, inst, sched):
    """Cada parámetro modifica el conteo y la evidencia de su regla real."""
    base = validator.validate(inst, sched)
    assert base.valid is True, f"El caso base no es válido: {base.violations}"
    assert base.counts.get(regla, 0) == 0

    perfil = cargar_perfil({
        "nombre": "prueba_param",
        "descripcion": "Ajuste aislado de un límite",
        "parametros": {clave: valor},
    })
    report = validator.validate(inst, sched, perfil=perfil.to_dict())
    assert report.counts.get(regla, 0) > 0
    assert report.valid is False
    assert report.hard_checked == 30
    assert report.to_dict()["perfil"] == "prueba_param"
    violacion = next(v for v in report.violations if v.rule == regla)
    assert violacion.evidence[ev_clave] == ev_valor


def test_reglas_despachadas_se_registran_en_el_reporte():
    """Despachar reglas permitidas reduce hard_checked y firma el reporte."""
    groups = [_grupo("G3", "P1", "S1", tuple(D.SessionSpec(f"t{d}") for d in range(5)),
                     course_id="C3")]
    meetings = [_meet(f"t{d}", "G3", "P1", "A1", d, 0) for d in range(5)]
    inst, sched = _caso(groups, meetings)
    base = validator.validate(inst, sched)
    assert base.counts["H25"] > 0  # 3er semestre sin día libre
    assert base.counts["H28"] > 0  # docente sin día libre

    perfil = cargar_perfil({
        "nombre": "centro_sin_semestres",
        "descripcion": "Despacho explícito de reglas escolares de semestre",
        "parametros": {},
        "reglas_despachadas": ["H25", "H28"],
    })
    report = validator.validate(inst, sched, perfil=perfil.to_dict())
    assert report.valid is True
    assert report.hard_checked == 28
    assert "H25" not in report.counts and "H28" not in report.counts
    assert set(report.counts) == set(validator.HARD_RULES) - {"H25", "H28"}
    data = report.to_dict()
    assert data["perfil"] == "centro_sin_semestres"
    assert data["reglas_despachadas"] == ["H25", "H28"]
    assert data["total_violations"] == 0


def test_validate_rechaza_perfil_malformado():
    """validate() no aplica perfiles inválidos en silencio."""
    inst, sched = _caso([], [])
    bad = {"nombre": "muro", "descripcion": "intento", "reglas_despachadas": ["H05"]}
    with pytest.raises(ValueError, match="H05"):
        validator.validate(inst, sched, perfil=bad)


def test_perfil_recibe_instancia_de_perfilreglas():
    """validate() acepta tanto dict como PerfilReglas sin cambiar el reporte."""
    inst, sched = _caso([], [])
    perfil = perfil_por_defecto("hospital")
    desde_objeto = validator.validate(inst, sched, perfil=perfil)
    desde_dict = validator.validate(inst, sched, perfil=perfil.to_dict())
    assert desde_objeto.to_dict() == desde_dict.to_dict()
    assert desde_objeto.perfil == "hospital"
    assert desde_objeto.hard_checked == 28


@pytest.mark.parametrize("dominio,ruta", [
    ("hospital", "horarios_pareto/kit/ejemplos/hospital_guardias.json"),
    ("examenes", "horarios_pareto/kit/ejemplos/examenes_aulas.json"),
])
def test_perfiles_incluidos_sobre_plantillas_del_kit(dominio, ruta):
    """Los perfiles hospital y examenes validan 0 violaciones en su plantilla."""
    inst = adaptar(load_config(ruta))
    sched = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=20.0)
    assert sched is not None
    perfil = perfil_por_defecto(dominio)
    report = validator.validate(inst, sched, perfil=perfil.to_dict())
    assert report.valid is True, f"Perfil {dominio} marcó {report.violations}"
    assert report.to_dict()["perfil"] == dominio
    assert report.hard_checked == 30 - len(perfil.reglas_despachadas)


def test_prepa_mx_sobre_instancia_serializada():
    """El perfil de prepa no altera la auditoría de la instancia de disco."""
    inst = io.load_instance("data/instancia_prepa.json")
    sched = D.Schedule(instance_id=inst.id, meetings=dict(inst.baseline))
    base = validator.validate(inst, sched)
    con_perfil = validator.validate(inst, sched, perfil=perfil_por_defecto("prepa_mx").to_dict())
    assert con_perfil.violations == base.violations
    assert con_perfil.counts == base.counts
    assert replace(con_perfil, perfil=None, reglas_despachadas=()).to_dict() == base.to_dict()
