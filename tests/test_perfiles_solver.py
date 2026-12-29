"""Perfiles conectados al solver CP-SAT (Nivel 8, Q1).

**El perfil no es un adorno del auditor: cambia las reglas con las que el
solver construye el horario.** Un hospital no necesita que le avisen después
que su guardia excede el descanso clínico; necesita que el modelo CP-SAT nunca
genere esa guardia. Estas pruebas demuestran lo anterior con las plantillas
reales del kit (`hospital_guardias.json`, `examenes_aulas.json`) y con casos
mínimos donde cada uno de los diez parámetros y `reglas_despachadas` altera el
espacio factible del solver, no solo el reporte final.
"""

from __future__ import annotations

import inspect
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

import pytest

from horarios_pareto import domain as D
from horarios_pareto import optimizer, validator
from horarios_pareto.kit import adaptar, load_config
from horarios_pareto.perfiles import (
    PARAMETROS_PERMITIDOS,
    PerfilReglas,
    cargar_perfil,
    perfil_por_defecto,
)

EJEMPLOS = Path(__file__).resolve().parent.parent / "horarios_pareto" / "kit" / "ejemplos"


def _perfil(nombre: str, **parametros: int) -> PerfilReglas:
    return cargar_perfil({
        "nombre": nombre,
        "descripcion": f"Perfil de prueba: {nombre}",
        "parametros": dict(parametros),
    })


def _inst(
    rooms: list[D.Room],
    professors: list[D.Professor],
    groups: list[D.Group],
    students: list[D.Student],
    courses: list[D.Course] | None = None,
    events: list[D.SchoolEvent] | None = None,
) -> D.SchoolInstance:
    return D.SchoolInstance(
        id="caso-perfil-solver",
        name="Caso mínimo de perfil en el solver",
        rooms=rooms,
        professors=professors,
        courses=courses or [D.Course("C1", "Curso general", 2, "General")],
        groups=groups,
        students=students,
        events=events or [],
    )


def _rooms_a(cantidad: int = 5) -> list[D.Room]:
    return [
        D.Room(f"A{i}", f"Aula {i}", 30, "A", (), True, "MV")
        for i in range(1, cantidad + 1)
    ]


def _prof(pid: str = "P1", **kwargs) -> D.Professor:
    return D.Professor(
        pid, f"Docente {pid}", "General",
        max_blocks_day=4, max_blocks_week=12, **kwargs,
    )


def _group(gid: str, sid: str, stid: str, dur: int = 1, turno: str = "M",
           pid: str = "P1", course: str = "C1") -> D.Group:
    return D.Group(
        gid, course, turno, pid, 10, 5, (stid,),
        (D.SessionSpec(sid, dur, False),),
    )


def _solo_slots(*slots: tuple[int, int]) -> tuple[tuple[int, int], ...]:
    """Indisponibilidad que deja disponibles únicamente ``slots``."""
    permitidos = set(slots)
    return tuple(
        (day, block)
        for day in range(len(D.DAYS))
        for block in D.ALL_BLOCKS
        if (day, block) not in permitidos
    )


def test_firma_perfil_al_final_y_none_preserva_comportamiento():
    """``perfil`` es el último argumento y ``None`` no altera el motor base."""
    for func in (optimizer.build_cpsat_feasible, optimizer.optimize):
        params = list(inspect.signature(func).parameters.values())
        assert params[-1].name == "perfil"
        assert params[-1].default is None

    rooms = _rooms_a(3)
    students = [D.Student("S1", "M")]
    groups = [_group("G1", "s1", "S1")]
    inst = _inst(rooms, [_prof()], groups, students)
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=4.0)
    prepa = optimizer.build_cpsat_feasible(
        inst, seed=42, time_limit=4.0, perfil=perfil_por_defecto("prepa")
    )
    assert base is not None and prepa is not None
    assert base.meetings == prepa.meetings
    assert validator.validate(inst, prepa).to_dict() == validator.validate(inst, base).to_dict()


@pytest.mark.parametrize("perfil_invalido,fragmento", [
    ({"nombre": "x", "descripcion": "clave desconocida", "parametros": {"inventado": 2}}, "no permitido"),
    ({"nombre": "x", "descripcion": "fuera de rango", "parametros": {"max_blocks_day": 99}}, "fuera del rango"),
    ({"nombre": "x", "descripcion": "muro", "reglas_despachadas": ["H05"]}, "no puede desactivarse"),
    ({"nombre": "x", "descripcion": "booleano", "parametros": {"buffer_turnos": True}}, "entero"),
])
def test_perfiles_invalidos_se_rechazan_con_lista_de_errores(perfil_invalido, fragmento):
    """Ningún perfil inválido se aplica a medias: ValueError explícito en ambos entrada."""
    inst = _inst(_rooms_a(), [_prof()], [_group("G1", "s1", "S1")], [D.Student("S1", "M")])
    with pytest.raises(ValueError, match="Perfil de reglas inválido") as exc_info:
        optimizer.build_cpsat_feasible(inst, seed=42, time_limit=2.0, perfil=perfil_invalido)
    assert fragmento in str(exc_info.value)
    with pytest.raises(ValueError, match="Perfil de reglas inválido") as exc_info:
        optimizer.optimize(inst, seed=42, time_limit=2.0, perfil=perfil_invalido)
    assert fragmento in str(exc_info.value)


@pytest.mark.parametrize("dominio,archivo", [
    ("hospital", "hospital_guardias.json"),
    ("examenes", "examenes_aulas.json"),
])
def test_perfiles_oficiales_sobre_plantillas_del_kit(dominio, archivo):
    """El solver con `perfil_por_defecto` entrega horarios auditados bajo ese perfil."""
    inst = adaptar(load_config(EJEMPLOS / archivo))
    perfil = perfil_por_defecto(dominio)
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=12.0)
    prof = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=12.0, perfil=perfil)
    assert base is not None and prof is not None
    assert set(prof.meetings) == set(inst.session_map())

    report = validator.validate(inst, prof, perfil=perfil)
    assert report.valid is True
    assert report.violations == []
    assert report.hard_checked == len(validator.HARD_RULES) - len(perfil.reglas_despachadas)
    data = report.to_dict()
    assert data["perfil"] == dominio
    assert data["reglas_despachadas"] == list(perfil.reglas_despachadas)
    # La auditoría base sigue intacta y el perfil acepta tanto dict como PerfilReglas.
    assert validator.validate(inst, prof).valid is True
    assert validator.validate(inst, prof, perfil=perfil.to_dict()).to_dict() == data
    assert validator.validate(inst, base).valid is True
    assert validator.validate(inst, base, perfil=perfil).hard_checked == report.hard_checked


def _hospital_con_carga_clinica() -> D.SchoolInstance:
    """Guardias del kit con 13 bloques para MED-05 (base permitía 4/día y 12/semana)."""
    inst = adaptar(load_config(EJEMPLOS / "hospital_guardias.json"))
    nuevos = []
    for group in inst.groups:
        if group.id == "T-URG-1":
            extra = tuple(D.SessionSpec(f"X1-{i}", 1, False) for i in range(5))
            group = replace(group, sessions=group.sessions + extra)
        elif group.id == "T-URG-2":
            extra = tuple(D.SessionSpec(f"X2-{i}", 1, False) for i in range(4))
            group = replace(group, sessions=group.sessions + extra)
        nuevos.append(group)
    return replace(inst, groups=tuple(nuevos))


def test_perfil_hospital_relaja_lo_que_la_prepa_no_permite():
    """13 bloques de guardia: sin perfil no existe horario; con `hospital` sí."""
    inst = _hospital_con_carga_clinica()
    perfil = perfil_por_defecto("hospital")
    assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=8.0) is None

    sched = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=18.0, perfil=perfil)
    assert sched is not None
    report = validator.validate(inst, sched, perfil=perfil)
    assert report.valid is True
    assert report.hard_checked == 28
    assert report.to_dict()["perfil"] == "hospital"

    por_dia = {}
    for meeting in sched.meetings.values():
        if meeting.professor_id == "MED-05":
            por_dia[meeting.day] = por_dia.get(meeting.day, 0) + meeting.duration
    assert sum(por_dia.values()) == 13
    assert max(por_dia.values()) <= perfil.parametros["max_blocks_day"] == 5
    assert len(por_dia) <= len(inst.days) - perfil.parametros["min_free_days_professor"] == 3


def _examenes_con_dos_pruebas_el_mismo_dia() -> D.SchoolInstance:
    """Plantilla de exámenes con una prueba extra forzada el mismo día (H24)."""
    inst = adaptar(load_config(EJEMPLOS / "examenes_aulas.json"))
    groups = tuple(
        replace(g, sessions=g.sessions + (D.SessionSpec("EX-01-X1", 1, False),))
        if g.id == "EX-01" else g
        for g in inst.groups
    )
    slots = _solo_slots((0, 0), (0, 1), (0, 2), (1, 5), (1, 6))
    professors = tuple(
        replace(p, unavailable=slots) if p.id == "SUP-01" else p
        for p in inst.professors
    )
    events = tuple(e for e in inst.events if e.id != "EV-CRED")
    return replace(inst, groups=groups, professors=professors, events=events)


def test_perfil_examenes_endurece_y_el_solver_respeta_el_limite():
    """El horario base viola H24 bajo `examenes`; el solver perfilado no lo genera."""
    inst = _examenes_con_dos_pruebas_el_mismo_dia()
    perfil = perfil_por_defecto("examenes")
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=8.0)
    assert base is not None
    assert validator.validate(inst, base).valid is True
    audit = validator.validate(inst, base, perfil=perfil)
    assert audit.valid is False
    assert audit.counts["H24"] > 0

    # Con el perfil activo, max_daily_group_sessions=1 se modela: no existe solución.
    assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=8.0, perfil=perfil) is None


def test_endurecimiento_con_solucion_que_respeta_el_nuevo_limite():
    """Un aula con un solo bloque diario: el base la sobrecarga, el perfil la reparte."""
    rooms = [
        D.Room("A1", "Aula grande", 30, "A", (), True, "MV"),
        D.Room("A2", "Aula pequeña", 5, "A", (), True, "MV"),
        D.Room("A3", "Aula pequeña", 5, "A", (), True, "MV"),
    ]
    inst = _inst(
        rooms,
        [_prof(preferred=((0, 0), (0, 1)))],
        [_group("G1", "s1", "S1"), _group("G2", "s2", "S2")],
        [D.Student("S1", "M"), D.Student("S2", "M")],
    )
    perfil = _perfil("aula_un_bloque", max_daily_room_blocks=1)
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0)
    assert base is not None
    assert validator.validate(inst, base, perfil=perfil).counts["H27"] > 0

    sched = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=perfil)
    assert sched is not None
    assert validator.validate(inst, sched, perfil=perfil).valid is True
    usos: dict[tuple[str, int], int] = {}
    for meeting in sched.meetings.values():
        key = (meeting.room_id, meeting.day)
        usos[key] = usos.get(key, 0) + meeting.duration
    assert max(usos.values()) <= 1


def _caso_max_blocks_day():
    students = [D.Student(f"S{i}", t) for i, t in enumerate(["M", "M", "M", "V", "V"], 1)]
    groups = [
        _group("G1", "s1", "S1", 1, "M"), _group("G2", "s2", "S2", 1, "M"),
        _group("G3", "s3", "S3", 1, "M"), _group("G4", "s4", "S4", 1, "V"),
        _group("G5", "s5", "S5", 1, "V"),
    ]
    pref = tuple((0, b) for b in (0, 1, 2, 5, 6))
    return _inst(_rooms_a(), [_prof(preferred=pref)], groups, students), _perfil("dia2", max_blocks_day=2), "H09"


def _caso_max_blocks_week():
    students = [D.Student(f"S{i}", "M") for i in range(1, 6)]
    groups = [_group(f"G{i}", f"s{i}", f"S{i}") for i in range(1, 6)]
    return _inst(_rooms_a(), [_prof()], groups, students), _perfil("sem2", max_blocks_week=2), None


def _caso_min_free_rooms():
    unavail = _solo_slots((0, 0), (0, 1))
    rooms = _rooms_a(4)
    professors = [
        D.Professor(f"P{i}", f"Docente {i}", "General", unavailable=unavail, preferred=((0, 0),))
        for i in range(1, 4)
    ]
    students = [D.Student(f"S{i}", "M") for i in range(1, 4)]
    groups = [_group(f"G{i}", f"s{i}", f"S{i}", pid=f"P{i}") for i in range(1, 4)]
    return _inst(rooms, professors, groups, students), _perfil("colchon2", min_free_rooms=2), "H17"


def _caso_buffer_turnos():
    rooms = [
        D.Room("A1", "Aula grande", 30, "A", (), True, "MV"),
        D.Room("A2", "Aula pequeña", 5, "A", (), True, "MV"),
        D.Room("A3", "Aula pequeña", 5, "A", (), True, "MV"),
    ]
    students = [D.Student("S1", "M"), D.Student("S2", "V")]
    groups = [
        D.Group("G1", "C1", "M", "P1", 10, 5, ("S1",), (D.SessionSpec("m1", 3, False),)),
        _group("G2", "v1", "S2", 1, "V"),
    ]
    return _inst(rooms, [_prof(preferred=((0, 0), (0, 5)))], groups, students), _perfil("esteril", buffer_turnos=3), "H12"


def _caso_max_daily_student_blocks():
    students = [D.Student("S1", "M")]
    groups = [D.Group("G1", "C1", "M", "P1", 10, 5, ("S1",), (
        D.SessionSpec("s1", 2, False), D.SessionSpec("s2", 2, False),
    ))]
    return _inst(_rooms_a(), [_prof(preferred=((0, 0), (0, 2)))], groups, students), _perfil("jornada3", max_daily_student_blocks=3), "H15"


def _caso_max_daily_group_sessions():
    students = [D.Student("S1", "M")]
    groups = [D.Group("G1", "C1", "M", "P1", 10, 5, ("S1",), (
        D.SessionSpec("s1", 1, False), D.SessionSpec("s2", 1, False),
    ))]
    return _inst(_rooms_a(), [_prof(preferred=((0, 0), (0, 1)))], groups, students), _perfil("uno", max_daily_group_sessions=1), "H24"


def _caso_max_daily_room_blocks():
    rooms = [
        D.Room("A1", "Aula grande", 30, "A", (), True, "MV"),
        D.Room("A2", "Aula pequeña", 5, "A", (), True, "MV"),
        D.Room("A3", "Aula pequeña", 5, "A", (), True, "MV"),
    ]
    return _inst(
        rooms, [_prof(preferred=((0, 0), (0, 1)))],
        [_group("G1", "s1", "S1"), _group("G2", "s2", "S2")],
        [D.Student("S1", "M"), D.Student("S2", "M")],
    ), _perfil("aula1", max_daily_room_blocks=1), "H27"


def _caso_max_daily_lab_sessions():
    rooms = [
        D.Room("L1", "Laboratorio", 30, "A", ("lab",), True, "MV"),
        D.Room("A2", "Aula pequeña", 5, "A", (), True, "MV"),
        D.Room("A3", "Aula pequeña", 5, "A", (), True, "MV"),
    ]
    students = [D.Student("S1", "M")]
    groups = [D.Group("G1", "CL", "M", "P1", 10, 5, ("S1",), (
        D.SessionSpec("l1", 2, True), D.SessionSpec("l2", 2, True),
    ))]
    courses = [D.Course("CL", "Laboratorio", 2, "General", requires_lab=True, equipment=("lab",))]
    return _inst(
        rooms, [_prof(preferred=((0, 0), (0, 2)))], groups, students, courses=courses
    ), _perfil("lab1", max_daily_lab_sessions=1), "H30"


def _caso_min_free_days_professor():
    students = [D.Student(f"S{i}", "M") for i in range(1, 5)]
    groups = [_group(f"G{i}", f"s{i}", f"S{i}") for i in range(1, 5)]
    pref = tuple((d, 0) for d in range(4))
    return _inst(_rooms_a(), [_prof(preferred=pref)], groups, students), _perfil("descanso2", min_free_days_professor=2), "H28"


CASOS_PARAMETROS = [
    ("max_blocks_day", _caso_max_blocks_day),
    ("max_blocks_week", _caso_max_blocks_week),
    ("min_free_rooms", _caso_min_free_rooms),
    ("buffer_turnos", _caso_buffer_turnos),
    ("max_daily_student_blocks", _caso_max_daily_student_blocks),
    ("max_daily_group_sessions", _caso_max_daily_group_sessions),
    ("max_daily_room_blocks", _caso_max_daily_room_blocks),
    ("max_daily_lab_sessions", _caso_max_daily_lab_sessions),
    ("min_free_days_professor", _caso_min_free_days_professor),
]


@pytest.mark.parametrize("clave,constructor", CASOS_PARAMETROS, ids=[c[0] for c in CASOS_PARAMETROS])
def test_cada_parametro_esta_conectado_al_modelo_cp_sat(clave, constructor):
    """Endurecer un parámetro cambia lo que CP-SAT puede resolver y auditan 0 violaciones."""
    assert clave in PARAMETROS_PERMITIDOS
    inst, perfil, regla_base = constructor()
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0)
    assert base is not None
    if regla_base is not None:
        # El horario base existe para las reglas de prepa, pero no para el perfil.
        assert validator.validate(inst, base, perfil=perfil).counts.get(regla_base, 0) > 0
        sol = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=perfil)
        assert sol is not None
        report = validator.validate(inst, sol, perfil=perfil)
        assert report.valid is True
        assert report.violations == []
    else:
        # max_blocks_week=2 con 5 sesiones del mismo docente: imposible en el modelo.
        assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=perfil) is None


def _caso_cambios_de_edificio() -> D.SchoolInstance:
    """Fuerza A(0) -> B(3) -> A(5): 2 cambios, sin saltos en bloques consecutivos (H13)."""
    rooms = [
        D.Room("A1", "Aula A1", 30, "A", ("proyector",), True, "MV"),
        D.Room("B1", "Aula B1", 30, "B", ("pizarra",), True, "MV"),
        D.Room("A2", "Aula A2", 5, "A", (), True, "MV"),
        D.Room("B2", "Aula B2", 5, "B", (), True, "MV"),
    ]
    courses = [
        D.Course("CA", "Curso A", 2, "General", equipment=("proyector",)),
        D.Course("CB", "Curso B", 2, "General", equipment=("pizarra",)),
    ]
    students = [D.Student("S1", "M"), D.Student("S2", "M"), D.Student("S3", "V")]
    groups = [
        D.Group("GA1", "CA", "M", "P1", 10, 5, ("S1",), (D.SessionSpec("a1", 1, False),)),
        D.Group("GB", "CB", "M", "P1", 10, 5, ("S2",), (D.SessionSpec("b1", 1, False),)),
        D.Group("GA2", "CA", "V", "P1", 10, 5, ("S3",), (D.SessionSpec("a2", 1, False),)),
    ]
    events = [D.SchoolEvent("E1", "Bloqueo B en 0", 0, 0, "group", ("GB",))]
    return _inst(
        rooms, [_prof(unavailable=_solo_slots((0, 0), (0, 3), (0, 5)))],
        groups, students, courses=courses, events=events,
    )


def test_max_daily_professor_building_changes_relaja_y_endurece():
    """El parámetro H22 se modela en ambos sentidos: 2 cambios permitidos y 0 prohibidos."""
    inst = _caso_cambios_de_edificio()
    assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0) is None

    relajado = _perfil("dos_cambios", max_daily_professor_building_changes=2)
    sol = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=relajado)
    assert sol is not None
    assert validator.validate(inst, sol, perfil=relajado).valid is True
    seq = sorted(
        ((m.block, inst.room_map()[m.room_id].building) for m in sol.meetings.values()),
    )
    assert sum(a[1] != b[1] for a, b in pairwise(seq)) == 2

    estricto = _perfil("cero_cambios", max_daily_professor_building_changes=0)
    assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=estricto) is None
    base = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0)
    assert base is None  # el caso base tampoco puede con 2 cambios (límite 1)


@pytest.mark.parametrize("reglas,regla_esperada", [
    (("H22",), "H22"),
    (("H25", "H28"), "H25"),
])
def test_reglas_despachadas_se_omiten_en_el_modelo(reglas, regla_esperada):
    """Despachar una regla permitida abre el espacio factible del CP-SAT."""
    if regla_esperada == "H22":
        inst = _caso_cambios_de_edificio()
    else:
        students = [D.Student("S1", "M")]
        groups = [D.Group("G3", "C3", "M", "P1", 10, 5, ("S1",), tuple(
            D.SessionSpec(f"t{d}", 1, False) for d in range(5)
        ))]
        inst = _inst(
            _rooms_a(), [_prof(unavailable=_solo_slots(*((d, 0) for d in range(5))))],
            groups, students, courses=[D.Course("C3", "Tercer semestre", 3, "General")],
        )
    assert optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0) is None

    perfil = cargar_perfil({
        "nombre": "despacho_" + "_".join(reglas),
        "descripcion": "Reglas escolares o de traslado no aplicables",
        "reglas_despachadas": list(reglas),
    })
    sol = optimizer.build_cpsat_feasible(inst, seed=42, time_limit=6.0, perfil=perfil)
    assert sol is not None
    report = validator.validate(inst, sol, perfil=perfil)
    assert report.valid is True
    assert report.hard_checked == len(validator.HARD_RULES) - len(reglas)
    assert regla_esperada not in report.counts


def test_optimize_con_perfil_devuelve_frente_auditorizado():
    """El flujo híbrido completo respeta el perfil en frente y líneas base."""
    inst = _hospital_con_carga_clinica()
    perfil = perfil_por_defecto("hospital")
    result = optimizer.optimize(
        inst, seed=42, time_limit=6.0, pop_size=12, generations=8, perfil=perfil
    )
    assert result.validated is True
    assert result.metrics["violations_best"] == 0
    assert result.metrics["cpsat_status"] == "FEASIBLE"
    assert result.metrics["hard_rules_checked"] == 28
    soluciones = result.front + [s for lista in result.baselines.values() for s in lista]
    assert soluciones
    for schedule in soluciones:
        report = validator.validate(inst, schedule, perfil=perfil)
        assert report.valid is True
        assert report.violations == []
        assert report.to_dict()["perfil"] == "hospital"
