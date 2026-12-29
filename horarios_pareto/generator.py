"""Generador determinista de una preparatoria mexicana sintética de dos turnos.

Produce una instancia completa con grupos, alumnos, docentes, aulas, eventos,
historial de demanda y una línea base artesanal simulada.

La línea base (`SchoolInstance.baseline`) es sintética y defectuosa a propósito:
se construye con un greedy first-fit que NO valida las reglas duras, para
mostrar el contraste "antes vs después" frente a la optimización.
"""

from __future__ import annotations

import random
from collections import defaultdict

from horarios_pareto import domain as D

DEPARTMENTS = (
    "Matemáticas",
    "Física y Química",
    "Biología",
    "Humanidades",
    "Tecnología e Informática",
)

COURSE_DEPARTMENT = {
    "Matemáticas": "Matemáticas",
    "Física y Química": "Física y Química",
    "Biología": "Biología",
    "Humanidades": "Humanidades",
    "Tecnología e Informática": "Tecnología e Informática",
}

BUILDINGS = ("A", "B", "L")

COURSE_DEFS = (
    ("C01", "Álgebra y Trigonometría", 1, "Matemáticas", False, (), False, ()),
    ("C02", "Química I", 1, "Física y Química", False, (), True, ("lab_quimica",)),
    ("C03", "Taller de Lectura y Redacción", 1, "Humanidades", False, (), False, ()),
    ("C04", "Introducción a la Computación", 1, "Tecnología e Informática", False, (), True, ("lab_computo",)),
    ("C05", "Geometría Analítica", 2, "Matemáticas", False, ("C01",), False, ()),
    ("C06", "Física I", 2, "Física y Química", False, ("C02",), False, ()),
    ("C07", "Biología General", 2, "Biología", False, (), True, ("lab_quimica",)),
    ("C08", "Historia de México", 2, "Humanidades", False, (), False, ()),
    ("C09", "Cálculo Diferencial", 3, "Matemáticas", False, ("C05",), False, ()),
    ("C10", "Física II", 3, "Física y Química", False, ("C06",), False, ()),
    ("C11", "Ética y Ciudadanía", 3, "Humanidades", False, (), False, ()),
    ("C12", "Programación en Python", 3, "Tecnología e Informática", True, ("C04",), True, ("lab_computo",)),
    ("C13", "Estadística Aplicada", 3, "Matemáticas", True, ("C01",), False, ()),
    ("C14", "Biología Celular", 3, "Biología", True, ("C07",), False, ()),
    ("C15", "Inglés para Ciencias", 2, "Humanidades", True, ("C03",), False, ()),
)

TRONCO_IDS = tuple(f"C{i:02d}" for i in range(1, 12))
ELECTIVE_PLAN = (("C12", "M"), ("C12", "V"), ("C13", "M"), ("C15", "V"))

COHORT_SIZES = {
    ("M", 1): 38,
    ("M", 2): 37,
    ("M", 3): 37,
    ("V", 1): 36,
    ("V", 2): 36,
    ("V", 3): 36,
}

PERIODS = ("2025-1", "2025-2", "2026-1", "2026-2")
HISTORICAL_SECONDARY_COUNT = 9


def _build_rooms() -> list[D.Room]:
    """Construye 11 aulas en los edificios A, B y L, con 2 laboratorios."""
    return [
        D.Room("A-101", "Aula A-101", 45, "A", ("proyector",), False, "MV"),
        D.Room("A-102", "Aula A-102", 40, "A", ("proyector",), False, "MV"),
        D.Room("A-103", "Aula A-103", 36, "A", ("proyector",), True, "MV"),
        D.Room("A-104", "Aula A-104", 34, "A", (), False, "M"),
        D.Room("B-201", "Aula B-201", 45, "B", ("proyector",), False, "MV"),
        D.Room("B-202", "Aula B-202", 36, "B", ("proyector",), True, "MV"),
        D.Room("B-203", "Aula B-203", 34, "B", (), False, "MV"),
        D.Room("B-204", "Aula B-204", 30, "B", (), False, "V"),
        D.Room("L-101", "Laboratorio de Química", 24, "L", ("lab_quimica", "proyector"), True, "MV"),
        D.Room("L-102", "Laboratorio de Cómputo", 24, "L", ("lab_computo", "proyector"), True, "MV"),
        D.Room("L-103", "Aula L-103", 40, "L", ("proyector",), False, "MV"),
    ]


def _build_professors(rng: random.Random) -> list[D.Professor]:
    """Genera 14 docentes sin nombres personales reales."""
    per_department = {
        "Matemáticas": 3,
        "Física y Química": 3,
        "Biología": 2,
        "Humanidades": 3,
        "Tecnología e Informática": 3,
    }
    professors: list[D.Professor] = []
    number = 1
    for department in DEPARTMENTS:
        for _ in range(per_department[department]):
            pid = f"P{number:02d}"
            slots = [
                (day, block)
                for day in range(5)
                for block in (*D.MORNING_BLOCKS, *D.AFTERNOON_BLOCKS)
            ]
            rng.shuffle(slots)
            unavailable = tuple(sorted(slots[: rng.randint(3, 6)]))
            rest = slots[len(unavailable) :]
            preferred = tuple(sorted(rest[: rng.randint(2, 4)]))
            avoided = tuple(sorted(rest[4 : 4 + rng.randint(2, 4)]))
            professors.append(
                D.Professor(
                    id=pid,
                    name=f"Docente {number:02d}",
                    department=department,
                    unavailable=unavailable,
                    preferred=preferred,
                    avoided=avoided,
                    max_blocks_day=rng.choice((3, 4)),
                    max_blocks_week=rng.choice((10, 11, 12)),
                    home_building=rng.choice(BUILDINGS),
                    seniority=rng.randint(1, 5),
                )
            )
            number += 1
    return professors


PROJECTOR_COURSES = frozenset({"C01", "C03", "C05", "C08", "C09", "C11", "C13", "C15"})


def _build_courses() -> list[D.Course]:
    return [
        D.Course(
            id=cid,
            name=name,
            semester=semester,
            area=area,
            is_elective=is_elective,
            prerequisites=prerequisites,
            requires_lab=requires_lab,
            equipment=("proyector",) if cid in PROJECTOR_COURSES else equipment,
        )
        for cid, name, semester, area, is_elective, prerequisites, requires_lab, equipment in COURSE_DEFS
    ]


def _build_students(rng: random.Random) -> tuple[list[D.Student], dict[tuple[str, int], list[str]]]:
    """Reparte 220 alumnos entre 6 cohortes (turno × semestre)."""
    students: list[D.Student] = []
    cohorts: dict[tuple[str, int], list[str]] = defaultdict(list)
    number = 1
    for turno, semesters in (("M", (1, 2, 3)), ("V", (1, 2, 3))):
        for semester in semesters:
            for _ in range(COHORT_SIZES[(turno, semester)]):
                sid = f"S{number:03d}"
                students.append(D.Student(id=sid, turno=turno))
                cohorts[(turno, semester)].append(sid)
                number += 1

    indexes = list(range(len(students)))
    rng.shuffle(indexes)
    accessible = set(indexes[:9])
    works = set(indexes[9 : 9 + 55])
    students = [
        D.Student(
            id=s.id,
            turno=s.turno,
            needs_accessible=i in accessible,
            works=i in works,
        )
        for i, s in enumerate(students)
    ]
    return students, dict(cohorts)


def _sessions_for(group_id: str, requires_lab: bool, three_sessions: bool) -> tuple[D.SessionSpec, ...]:
    if requires_lab:
        return (
            D.SessionSpec(f"{group_id}-S1", duration=2, needs_lab=True),
            D.SessionSpec(f"{group_id}-S2", duration=1, needs_lab=False),
        )
    count = 3 if three_sessions else 2
    return tuple(
        D.SessionSpec(f"{group_id}-S{k}", duration=1, needs_lab=False)
        for k in range(1, count + 1)
    )


def _build_groups(
    rng: random.Random,
    courses: list[D.Course],
    professors: list[D.Professor],
    cohorts: dict[tuple[str, int], list[str]],
) -> list[D.Group]:
    course_map = {c.id: c for c in courses}
    professors_by_dept: dict[str, list[str]] = defaultdict(list)
    for professor in professors:
        professors_by_dept[professor.department].append(professor.id)
    usage: dict[str, int] = defaultdict(int)

    def assign_professor(course: D.Course) -> str:
        pool = professors_by_dept[COURSE_DEPARTMENT[course.area]]
        index = usage[course.area] % len(pool)
        usage[course.area] += 1
        return pool[index]

    groups: list[D.Group] = []
    election_count = 0
    plan = [(cid, turno) for turno in ("M", "V") for cid in TRONCO_IDS]
    plan += [(cid, turno) for cid, turno in ELECTIVE_PLAN]

    for position, (cid, turno) in enumerate(plan, start=1):
        course = course_map[cid]
        gid = f"G{position:02d}"
        if course.is_elective:
            prereq_semester = max(
                (course_map[pid].semester for pid in course.prerequisites),
                default=course.semester - 1,
            )
            pool = [
                sid
                for semester in range(1, 4)
                if semester > prereq_semester
                for sid in cohorts[(turno, semester)]
            ]
            target = min(len(pool), 22 + (election_count % 3))
            election_count += 1
        else:
            pool = cohorts[(turno, course.semester)]
            if course.requires_lab:
                target = min(len(pool), 21 + (position % 3))
            else:
                target = min(len(pool), 25 + (position % 4))

        shuffled = list(pool)
        rng.shuffle(shuffled)
        student_ids = tuple(sorted(shuffled[:target]))
        three_sessions = (position % 9) < 4
        sessions = _sessions_for(gid, course.requires_lab, three_sessions)
        group = D.Group(
            id=gid,
            course_id=cid,
            turno=turno,
            professor_id=assign_professor(course),
            enrollment=len(student_ids),
            min_enrollment=12,
            student_ids=student_ids,
            sessions=sessions,
        )
        groups.append(group)
    return groups


def _build_events(groups: list[D.Group], courses: dict[str, D.Course]) -> list[D.SchoolEvent]:
    math_groups = tuple(g.id for g in groups if courses[g.course_id].area == "Matemáticas")
    return [
        D.SchoolEvent("EV-01", "Consejo Técnico", 2, 3, "all"),
        D.SchoolEvent("EV-02", "Tutorías", 3, 4, "all"),
        D.SchoolEvent("EV-03", "Parciales turno matutino", 4, 2, "M"),
        D.SchoolEvent("EV-04", "Parciales turno vespertino", 4, 6, "V"),
        D.SchoolEvent("EV-05", "Academia de matemáticas", 0, 0, "group", math_groups),
    ]


def _demand_drift(course: D.Course) -> float:
    """Tendencia de demanda por periodo, aprendible desde las variables tabulares."""
    if course.is_elective:
        if course.id == "C12":
            return 2.5
        if course.id == "C13":
            return 2.0
        if course.id == "C15":
            return 1.5
        return 1.0
    if course.area == "Humanidades":
        return -0.6
    if course.area == "Tecnología e Informática":
        return 1.0
    return 0.7


def _build_historical(
    rng: random.Random,
    groups: list[D.Group],
    courses: dict[str, D.Course],
) -> list[D.HistoricalRecord]:
    """Genera 4 periodos × 35 filas con tendencia, efecto de turno y ruido acotado.

    El efecto de la "franja previa" se modela mediante `prior_enrolled`: la
    matrícula de cada periodo depende de la matrícula previa más una tendencia
    observable por área/optativa, con ruido determinista pequeño.
    """
    series: list[tuple[D.Group, int, list[int]]] = []
    secondary_group_ids = [g.id for g in groups[:HISTORICAL_SECONDARY_COUNT]]

    for group in groups:
        course = courses[group.course_id]
        capacity = 24 if course.requires_lab else 30
        drift = _demand_drift(course)
        trajectory: list[int] = []
        for offset in range(3, -1, -1):
            noise = 0 if offset == 0 else rng.choice((-1, 0, 0, 1))
            value = round(group.enrollment - drift * offset + noise)
            value = max(group.min_enrollment, min(capacity, value))
            trajectory.append(value)
        series.append((group, 0, trajectory))

    by_id = {g.id: g for g in groups}
    for index, gid in enumerate(secondary_group_ids):
        group = by_id[gid]
        course = courses[group.course_id]
        capacity = 24 if course.requires_lab else 30
        drift = _demand_drift(course)
        base = max(group.min_enrollment, min(capacity, group.enrollment - 1 + (index % 2)))
        trajectory = []
        for offset in range(3, -1, -1):
            noise = 0 if offset == 0 else rng.choice((-1, 0, 0, 1))
            value = round(base - drift * offset + noise)
            value = max(group.min_enrollment, min(capacity, value))
            trajectory.append(value)
        series.append((group, 1, trajectory))

    rows: list[D.HistoricalRecord] = []
    for period_index, period in enumerate(PERIODS):
        ordered = sorted(series, key=lambda item: (item[1], item[0].id))
        for group, _section, trajectory in ordered:
            course = courses[group.course_id]
            enrolled = trajectory[period_index]
            prior = trajectory[period_index - 1] if period_index else max(
                group.min_enrollment, enrolled - round(_demand_drift(course))
            )
            rows.append(
                D.HistoricalRecord(
                    period=period,
                    group_id=group.id,
                    course_id=course.id,
                    turno=group.turno,
                    semester=course.semester,
                    area=course.area,
                    capacity=24 if course.requires_lab else 30,
                    enrolled=enrolled,
                    prior_enrolled=prior,
                    is_elective=course.is_elective,
                )
            )
    return rows


def _build_baseline(groups: list[D.Group], rooms: list[D.Room]) -> dict[str, D.Meeting]:
    """Horario artesanal simulado: greedy first-fit sin validar reglas duras.

    Solo respeta el turno del grupo y evita duplicar un mismo aula en el mismo
    bloque; ignora aforo, equipo, disponibilidad, traslapes de docentes y
    alumnos, eventos institucionales y colchón de aulas. Es defectuoso a
    propósito para ilustrar el estado "antes" de la optimización.
    """
    ordered_rooms = sorted(rooms, key=lambda r: r.id)
    occupied: set[tuple[int, int, str]] = set()
    meetings: dict[str, D.Meeting] = {}

    for index, group in enumerate(groups):
        turno_blocks = D.TURNS[group.turno]
        for spec in group.sessions:
            chosen: tuple[int, int, D.Room] | None = None
            for day in range(5):
                for block in turno_blocks:
                    blocks = tuple(range(block, block + spec.duration))
                    if not all(b in turno_blocks for b in blocks):
                        continue
                    for offset in range(len(ordered_rooms)):
                        room = ordered_rooms[(index + offset) % len(ordered_rooms)]
                        if room.turno not in ("MV", group.turno):
                            continue
                        if all((day, b, room.id) not in occupied for b in blocks):
                            chosen = (day, block, room)
                            break
                    if chosen is not None:
                        break
                if chosen is not None:
                    break
            if chosen is None:
                raise RuntimeError("No fue posible ubicar una sesión en la línea base")
            day, block, room = chosen
            for b in range(block, block + spec.duration):
                occupied.add((day, b, room.id))
            meetings[spec.id] = D.Meeting(
                session_id=spec.id,
                group_id=group.id,
                professor_id=group.professor_id,
                room_id=room.id,
                day=day,
                block=block,
                duration=spec.duration,
            )
    return meetings


def generate_instance(seed: int = 42) -> D.SchoolInstance:
    """Construye de forma determinista la instancia sintética de la preparatoria."""
    rng = random.Random(seed)
    rooms = _build_rooms()
    professors = _build_professors(rng)
    courses = _build_courses()
    course_map = {c.id: c for c in courses}
    students, cohorts = _build_students(rng)
    groups = _build_groups(rng, courses, professors, cohorts)
    events = _build_events(groups, course_map)
    historical = _build_historical(rng, groups, course_map)
    baseline = _build_baseline(groups, rooms)
    return D.SchoolInstance(
        id=f"prepa-sintetica-{seed}",
        name="Preparatoria Sintética de Dos Turnos · Horarios-Pareto",
        rooms=rooms,
        professors=professors,
        courses=courses,
        groups=groups,
        students=students,
        events=events,
        historical=historical,
        baseline=baseline,
        seed=seed,
    )


if __name__ == "__main__":
    from horarios_pareto import io

    io.main()
