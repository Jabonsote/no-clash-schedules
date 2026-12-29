"""Entidades y contrato de datos del problema de horarios escolares.

Instancia sintética y reproducible de una preparatoria de dos turnos.
No contiene datos personales reales.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DAYS = ("Lun", "Mar", "Mié", "Jue", "Vie")
MORNING_BLOCKS = (0, 1, 2, 3)
LUNCH_BLOCK = 4
AFTERNOON_BLOCKS = (5, 6, 7, 8)
ALL_BLOCKS = tuple(range(9))

BLOCK_TIMES = {
    0: ("07:00", "07:50"),
    1: ("08:00", "08:50"),
    2: ("09:00", "09:50"),
    3: ("10:00", "10:50"),
    4: ("11:00", "11:50"),
    5: ("13:00", "13:50"),
    6: ("14:00", "14:50"),
    7: ("15:00", "15:50"),
    8: ("16:00", "16:50"),
}

TURNS = {"M": MORNING_BLOCKS, "V": AFTERNOON_BLOCKS}


@dataclass(frozen=True)
class Room:
    id: str
    name: str
    capacity: int
    building: str
    equipment: tuple[str, ...] = ()
    accessible: bool = False
    turno: str = "MV"


@dataclass(frozen=True)
class Professor:
    id: str
    name: str
    department: str
    unavailable: tuple[tuple[int, int], ...] = ()
    preferred: tuple[tuple[int, int], ...] = ()
    avoided: tuple[tuple[int, int], ...] = ()
    max_blocks_day: int = 4
    max_blocks_week: int = 12
    home_building: str = ""
    seniority: int = 1


@dataclass(frozen=True)
class Course:
    id: str
    name: str
    semester: int
    area: str
    is_elective: bool = False
    prerequisites: tuple[str, ...] = ()
    requires_lab: bool = False
    equipment: tuple[str, ...] = ()


@dataclass(frozen=True)
class SessionSpec:
    id: str
    duration: int = 1
    needs_lab: bool = False


@dataclass(frozen=True)
class Group:
    id: str
    course_id: str
    turno: str
    professor_id: str
    enrollment: int
    min_enrollment: int
    student_ids: tuple[str, ...]
    sessions: tuple[SessionSpec, ...]


@dataclass(frozen=True)
class Student:
    id: str
    turno: str
    needs_accessible: bool = False
    works: bool = False


@dataclass(frozen=True)
class SchoolEvent:
    id: str
    name: str
    day: int
    block: int
    scope: str = "all"
    group_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class HistoricalRecord:
    period: str
    group_id: str
    course_id: str
    turno: str
    semester: int
    area: str
    capacity: int
    enrolled: int
    prior_enrolled: int
    is_elective: bool


@dataclass(frozen=True)
class Meeting:
    session_id: str
    group_id: str
    professor_id: str
    room_id: str
    day: int
    block: int
    duration: int = 1

    @property
    def blocks(self) -> tuple[int, ...]:
        return tuple(range(self.block, self.block + self.duration))

    @property
    def end_block(self) -> int:
        return self.block + self.duration - 1


@dataclass
class Schedule:
    instance_id: str
    meetings: dict[str, Meeting] = field(default_factory=dict)
    strategy: str = ""
    meta: dict = field(default_factory=dict)


@dataclass
class SchoolInstance:
    id: str
    name: str
    rooms: list[Room]
    professors: list[Professor]
    courses: list[Course]
    groups: list[Group]
    students: list[Student]
    events: list[SchoolEvent]
    historical: list[HistoricalRecord] = field(default_factory=list)
    baseline: dict[str, Meeting] = field(default_factory=dict)
    block_times: dict[int, tuple[str, str]] = field(default_factory=lambda: dict(BLOCK_TIMES))
    days: tuple[str, ...] = DAYS
    seed: int = 42

    def room_map(self) -> dict[str, Room]:
        return {r.id: r for r in self.rooms}

    def professor_map(self) -> dict[str, Professor]:
        return {p.id: p for p in self.professors}

    def course_map(self) -> dict[str, Course]:
        return {c.id: c for c in self.courses}

    def group_map(self) -> dict[str, Group]:
        return {g.id: g for g in self.groups}

    def session_map(self) -> dict[str, tuple[Group, SessionSpec]]:
        return {
            spec.id: (group, spec)
            for group in self.groups
            for spec in group.sessions
        }

    def student_map(self) -> dict[str, Student]:
        return {s.id: s for s in self.students}

    def turno_blocks(self, turno: str) -> tuple[int, ...]:
        return TURNS[turno]


@dataclass
class Violation:
    rule: str
    message: str
    session_ids: tuple[str, ...] = ()
    evidence: dict = field(default_factory=dict)


@dataclass
class ValidationReport:
    valid: bool
    violations: list[Violation]
    counts: dict[str, int]
    hard_checked: int

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "total_violations": len(self.violations),
            "counts": self.counts,
            "hard_checked": self.hard_checked,
            "violations": [
                {
                    "rule": v.rule,
                    "message": v.message,
                    "session_ids": list(v.session_ids),
                    "evidence": v.evidence,
                }
                for v in self.violations
            ],
        }
