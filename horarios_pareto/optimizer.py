"""Optimización híbrida CP-SAT + LNS + NSGA-III/SMS-EMOA para horarios escolares.

**El perfil no es un adorno del auditor: cambia las reglas con las que el
solver construye el horario.** Hasta Nivel 7 el perfil solo ajustaba la
auditoría ``validate(..., perfil=...)``; si apretaba un límite que el modelo
CP-SAT desconocía, el solver seguía proponiendo horarios inválidos y la
reparación los descartaba a ciegas. Un hospital con descanso clínico reforzado
o un centro de exámenes con una sola prueba por grupo al día necesita que esas
reglas entren en los dominios, los cortes y las restricciones del modelo antes
de resolver, no después de fallar la auditoría.

Aquí ``build_cpsat_feasible`` y ``optimize`` aceptan ``perfil`` al final de su
firma: ``None`` preserva idénticamente el motor congelado, y un perfil válido
(con ``cargar_perfil`` + ``validar_perfil``) gobierna los diez parámetros de
factibilidad y omite las restricciones de ``reglas_despachadas`` dentro de
``_Context`` y ``_build_model``. Toda solución entregada se verifica con
``validate(..., perfil=perfil)`` y tiene 0 violaciones activas: el muro H01–H05
y el resto de reglas duras no despachadas siguen siendo infranqueables.
"""

from __future__ import annotations

import logging
import math
import random
import time
from collections import defaultdict
from dataclasses import dataclass, field

import numpy as np
from ortools.sat.python import cp_model
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.algorithms.moo.sms import SMSEMOA
from pymoo.core.mutation import Mutation
from pymoo.core.problem import Problem
from pymoo.core.sampling import Sampling
from pymoo.core.variable import Integer
from pymoo.operators.crossover.ux import UniformCrossover
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions

try:
    from .domain import (
        AFTERNOON_BLOCKS,
        ALL_BLOCKS,
        DAYS,
        LUNCH_BLOCK,
        MORNING_BLOCKS,
        TURNS,
        Group,
        Meeting,
        Schedule,
        SchoolInstance,
        SessionSpec,
        ValidationReport,
    )
    from .objectives import (
        OBJECTIVE_NAMES,
        evaluate,
        objective_vector,
        weighted_score,
    )
    from .perfiles import PerfilReglas, cargar_perfil, validar_perfil
    from .validator import HARD_RULES, validate
except ImportError:
    from horarios_pareto.domain import (
        AFTERNOON_BLOCKS,
        ALL_BLOCKS,
        DAYS,
        LUNCH_BLOCK,
        MORNING_BLOCKS,
        TURNS,
        Group,
        Meeting,
        Schedule,
        SchoolInstance,
        SessionSpec,
        ValidationReport,
    )
    from horarios_pareto.objectives import (
        OBJECTIVE_NAMES,
        evaluate,
        objective_vector,
        weighted_score,
    )
    from horarios_pareto.perfiles import PerfilReglas, cargar_perfil, validar_perfil
    from horarios_pareto.validator import HARD_RULES, validate

logger = logging.getLogger(__name__)

# Par fijo y documentado para el hipervolumen 2D: eficiencia de salas frente a
# fragilidad (colchón de aulas y docentes). Es un compromiso estructural de la
# instancia y NO depende del frente obtenido ni de la semilla, de modo que
# ``hv_2d`` es comparable entre corridas.
HV_OBJECTIVE_NAMES: tuple[str, str] = ("eficiencia_salas", "fragilidad")
HV_OBJECTIVE_INDICES: tuple[int, int] = (
    OBJECTIVE_NAMES.index(HV_OBJECTIVE_NAMES[0]),
    OBJECTIVE_NAMES.index(HV_OBJECTIVE_NAMES[1]),
)


class _EmptyDomainError(ValueError):
    """Señala que una sesión no tiene ninguna posición factible (H05/H07/H16/H23…)."""


@dataclass(frozen=True)
class _PerfilActivo:
    """Perfil normalizado y validado que gobierna dominios y restricciones del solver."""

    nombre: str
    parametros: dict[str, int]
    reglas_despachadas: frozenset[str]
    original: dict | PerfilReglas


def _normalizar_perfil(perfil: dict | PerfilReglas | None) -> _PerfilActivo | None:
    """Carga y valida el perfil; ``None`` deja el motor base intacto."""
    if perfil is None:
        return None
    try:
        objeto = cargar_perfil(perfil)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Perfil de reglas inválido: {exc}") from exc
    errores = validar_perfil(objeto)
    if errores:
        raise ValueError("Perfil de reglas inválido: " + "; ".join(errores))
    return _PerfilActivo(
        nombre=objeto.nombre,
        parametros={clave: int(valor) for clave, valor in objeto.parametros.items()},
        reglas_despachadas=frozenset(objeto.reglas_despachadas),
        original=perfil,
    )


@dataclass
class OptimizationResult:
    """Resultado del proceso de optimización multiobjetivo."""

    front: list[Schedule] = field(default_factory=list)
    baselines: dict[str, list[Schedule]] = field(default_factory=dict)
    metrics: dict = field(default_factory=dict)
    runtime_s: float = 0.0
    validated: bool = False


class _BudgetExceeded(Exception):
    """Señal interna para detener un optimizador al agotar el tiempo."""


def dominates(a: list[float], b: list[float]) -> bool:
    """Indica si el vector ``a`` domina a ``b`` (minimizar, tolerancia 1e-9)."""
    tol = 1e-9
    return all(x <= y + tol for x, y in zip(a, b)) and any(x < y - tol for x, y in zip(a, b))


def pareto_front(vectors, values) -> list:
    """Devuelve los ``values`` no dominados, conservando el orden original."""
    vecs = [list(v) for v in vectors]
    vals = list(values)
    return [
        val
        for i, (vec, val) in enumerate(zip(vecs, vals))
        if not any(j != i and dominates(other, vec) for j, other in enumerate(vecs))
    ]


def hypervolume_2d(vectors, ref=(1.1, 1.1)) -> float:
    """Hipervolumen 2D para minimización con punto de referencia ``ref``."""
    points = sorted(
        (float(v[0]), float(v[1]))
        for v in vectors
        if float(v[0]) < ref[0] and float(v[1]) < ref[1]
    )
    area = 0.0
    best_y = float(ref[1])
    for x, y in points:
        if y < best_y:
            area += (float(ref[0]) - x) * (best_y - y)
            best_y = y
    return area


def _is_lab_room(room) -> bool:
    text = f"{room.id} {room.name} {' '.join(room.equipment)}".lower()
    return "lab" in text or "laboratorio" in text


def _is_lab_session(spec: SessionSpec, course=None) -> bool:
    return bool(spec.needs_lab)


def _signature(assign: dict[str, tuple[int, int, str]]) -> tuple:
    return tuple(sorted(assign.items()))


class _Context:
    """Datos precalculados y dominios de posiciones para una instancia."""

    def __init__(self, instance: SchoolInstance, forecast=None, perfil: dict | PerfilReglas | None = None):
        self.instance = instance
        self.forecast = forecast or {}
        self.perfil_activo = _normalizar_perfil(perfil)
        self.perfil = perfil
        self.params: dict[str, int] = self.perfil_activo.parametros if self.perfil_activo else {}
        self.disabled: frozenset[str] = (
            self.perfil_activo.reglas_despachadas if self.perfil_activo else frozenset()
        )
        self.rooms = {r.id: r for r in instance.rooms}
        self.professors = {p.id: p for p in instance.professors}
        self.courses = {c.id: c for c in instance.courses}
        self.groups = {g.id: g for g in instance.groups}
        self.students = {s.id: s for s in instance.students}
        self.session_map = instance.session_map()
        self.sids = list(self.session_map.keys())
        self.sessions_of_group: dict[str, list[str]] = defaultdict(list)
        self.sessions_of_prof: dict[str, list[str]] = defaultdict(list)
        for sid, (group, _spec) in self.session_map.items():
            self.sessions_of_group[group.id].append(sid)
            self.sessions_of_prof[group.professor_id].append(sid)
        self.groups_of_student: dict[str, set[str]] = defaultdict(set)
        for group in instance.groups:
            for stid in group.student_ids:
                self.groups_of_student[stid].add(group.id)
        self.sessions_of_student: dict[str, list[str]] = {
            stid: [sid for gid in gids for sid in self.sessions_of_group[gid]]
            for stid, gids in self.groups_of_student.items()
        }
        self.rooms_of_building: dict[str, list[str]] = defaultdict(list)
        for room in instance.rooms:
            self.rooms_of_building[room.building].append(room.id)
        self.buildings = sorted(self.rooms_of_building)
        self.room_building = {r.id: r.building for r in instance.rooms}
        self.prof_unavailable = {
            p.id: set(p.unavailable) for p in instance.professors
        }
        self.prof_preferred = {p.id: set(p.preferred) for p in instance.professors}
        self.prof_avoided = {p.id: set(p.avoided) for p in instance.professors}
        self.blocked_all: set[tuple[int, int]] = set()
        self.blocked_groups: dict[str, set[tuple[int, int]]] = defaultdict(set)
        self.blocked_turno: dict[str, set[tuple[int, int]]] = defaultdict(set)
        for ev in instance.events:
            key = (ev.day, ev.block)
            if ev.group_ids:
                for gid in ev.group_ids:
                    self.blocked_groups[gid].add(key)
            elif ev.scope in TURNS:
                self.blocked_turno[ev.scope].add(key)
            else:
                self.blocked_all.add(key)
        self.enrollment = {
            g.id: math.ceil(float(self.forecast.get(g.id, g.enrollment)))
            for g in instance.groups
        }
        self.room_turno = {r.id: r.turno for r in instance.rooms}
        self.compatible_building_rooms: dict[tuple[str, str], list[str]] = defaultdict(list)
        for room in instance.rooms:
            for turno in TURNS:
                if room.turno == "MV" or turno in room.turno:
                    self.compatible_building_rooms[(room.building, turno)].append(room.id)
        self.semester3_groups = {
            g.id for g in instance.groups
            if self.courses.get(g.course_id) is not None
            and self.courses[g.course_id].semester == 3
        }
        self.first_semester_students = {
            stid
            for g in instance.groups
            if self.courses.get(g.course_id) is not None
            and self.courses[g.course_id].semester == 1
            for stid in g.student_ids
        }
        self.domains, self.allowed_sets = self._build_domains()
        empty = [
            (sid, self.session_map[sid][0], self.session_map[sid][1])
            for sid in self.sids
            if not self.domains[sid]
        ]
        if empty:
            details = "; ".join(
                f"{sid} (grupo {group.id}, turno {group.turno}, matrícula {self.enrollment[group.id]}, "
                f"duración {spec.duration}, needs_lab={spec.needs_lab})"
                for sid, group, spec in empty[:6]
            )
            suffix = f" y {len(empty) - 6} más" if len(empty) > 6 else ""
            raise _EmptyDomainError(
                f"Dominios vacíos ({len(empty)} sesiones sin posición factible): {details}{suffix}. "
                "Causa probable: forecast por encima del aforo real de las salas compatibles "
                "(turno, laboratorio/equipo o accesibilidad), o restricciones de evento/docente "
                "sin espacio disponible."
            )
        self.domain_sizes = [len(self.domains[sid]) for sid in self.sids]
        self.h01 = next(
            (code for code, desc in HARD_RULES.items() if "H01" in code or "complet" in desc.lower()),
            "H01",
        )

    def _event_blocked(self, group: Group, day: int, block: int) -> bool:
        key = (day, block)
        return (
            key in self.blocked_all
            or key in self.blocked_groups.get(group.id, ())
            or key in self.blocked_turno.get(group.turno, ())
        )

    def _build_domains(self):
        domains: dict[str, list[tuple[int, int, str]]] = {}
        allowed: dict[str, set[tuple[int, int, str]]] = {}
        for sid, (group, spec) in self.session_map.items():
            course = self.courses.get(group.course_id)
            dur = spec.duration
            enrol = self.enrollment[group.id]
            need_acc = any(
                self.students[stid].needs_accessible
                for stid in group.student_ids
                if stid in self.students
            )
            lab_session = _is_lab_session(spec, course)
            req_equip = {
                e.strip().lower()
                for e in (course.equipment if course is not None else ())
                if not any(tok in e.lower() for tok in ("lab", "laboratorio", "laboratorios"))
            }
            turn_blocks = ALL_BLOCKS if "H11" in self.disabled else TURNS[group.turno]
            unavailable = self.prof_unavailable.get(group.professor_id, set())
            positions = []
            for day in range(len(DAYS)):
                for block in turn_blocks:
                    blocks = tuple(range(block, block + dur))
                    if "H18" not in self.disabled and blocks[-1] > turn_blocks[-1]:
                        continue
                    if "H26" not in self.disabled and any(
                        b == LUNCH_BLOCK for b in blocks
                    ):
                        continue
                    if "H11" not in self.disabled and any(
                        b not in TURNS[group.turno] for b in blocks
                    ):
                        continue
                    if "H10" not in self.disabled and any(
                        self._event_blocked(group, day, b) for b in blocks
                    ):
                        continue
                    if "H08" not in self.disabled and any(
                        (day, b) in unavailable for b in blocks
                    ):
                        continue
                    for rid, room in self.rooms.items():
                        if "H23" not in self.disabled and room.turno != "MV" and group.turno not in room.turno:
                            continue
                        if "H05" not in self.disabled and room.capacity < enrol:
                            continue
                        if "H06" not in self.disabled and not req_equip.issubset(
                            {e.strip().lower() for e in room.equipment}
                        ):
                            continue
                        if "H07" not in self.disabled and _is_lab_room(room) != lab_session:
                            continue
                        if "H16" not in self.disabled and need_acc and not room.accessible:
                            continue
                        positions.append((day, block, rid))
            domains[sid] = positions
            allowed[sid] = set(positions)
        return domains, allowed

    def position_cost(
        self, sid: str, pos: tuple[int, int, str], profile: str = "balanced"
    ) -> int:
        """Costo suave entero de una posición (menor es mejor)."""
        group, spec = self.session_map[sid]
        course = self.courses.get(group.course_id)
        day, block, rid = pos
        prof = self.professors.get(group.professor_id)
        room = self.rooms[rid]
        w_pref, w_eff = 1.0, 1.0
        if profile == "preferences":
            w_pref, w_eff = 3.0, 0.4
        elif profile == "efficiency":
            w_pref, w_eff = 0.3, 3.0
        elif profile == "compact":
            w_pref, w_eff = 0.8, 1.2
        pref_cost = 0.0
        if prof is not None:
            if (day, block) in self.prof_avoided.get(prof.id, ()):
                pref_cost += 40
            if (day, block) in self.prof_preferred.get(prof.id, ()):
                pref_cost -= 18
            if prof.home_building and prof.home_building != room.building:
                pref_cost += 4
        slack = max(0, room.capacity - self.enrollment[group.id])
        eff_cost = float(slack) * 1.5
        if _is_lab_room(room):
            eff_cost += 6.0
        if _is_lab_session(spec, course):
            course_equip = {e.lower() for e in course.equipment} if course else set()
            room_equip = {e.lower() for e in room.equipment}
            if course_equip and not (course_equip & room_equip):
                eff_cost += 25.0
        if profile == "compact":
            eff_cost += 2.0 * abs(block - 2 if group.turno == "M" else block - 6)
        return round(w_pref * pref_cost + w_eff * eff_cost)

    def schedule_from_assignment(
        self, assign: dict[str, tuple[int, int, str]], strategy: str = ""
    ) -> Schedule:
        meetings: dict[str, Meeting] = {}
        for sid in self.sids:
            pos = assign.get(sid)
            if pos is None:
                continue
            day, block, rid = pos
            group, spec = self.session_map[sid]
            meetings[sid] = Meeting(
                session_id=sid,
                group_id=group.id,
                professor_id=group.professor_id,
                room_id=rid,
                day=day,
                block=block,
                duration=spec.duration,
            )
        return Schedule(instance_id=self.instance.id, meetings=meetings, strategy=strategy)

    def assignment_from_schedule(self, schedule: Schedule) -> dict[str, tuple[int, int, str]]:
        assign: dict[str, tuple[int, int, str]] = {}
        for sid, m in schedule.meetings.items():
            if sid in self.session_map:
                assign[sid] = (m.day, m.block, m.room_id)
        for sid in self.sids:
            if sid not in assign:
                assign[sid] = self.domains[sid][0] if self.domains[sid] else (-1, -1, "")
        return assign

    def validate_assignment(self, assign: dict[str, tuple[int, int, str]]) -> ValidationReport:
        return self.validate_schedule(self.schedule_from_assignment(assign))

    def validate_schedule(self, schedule: Schedule) -> ValidationReport:
        """Delega en el validador con el perfil activo, sin enmascarar fallos internos."""
        return validate(self.instance, schedule, forecast=self.forecast, perfil=self.perfil)

    def occupancy_keys(self, sid: str, pos: tuple[int, int, str]):
        group, spec = self.session_map[sid]
        day, block, rid = pos
        for b in range(block, block + spec.duration):
            yield ("room", day, b, rid)
            yield ("prof", day, b, group.professor_id)
            yield ("group", day, b, group.id)
            for stid in group.student_ids:
                yield ("student", day, b, stid)

    def quick_conflicts(
        self,
        assign: dict[str, tuple[int, int, str]],
        sid: str,
        pos: tuple[int, int, str],
        ignore: frozenset[str] = frozenset(),
    ) -> int:
        """Choques aproximados de reglas duras sin llamar al validador (con perfil)."""
        if pos not in self.allowed_sets[sid]:
            return 100
        group, spec = self.session_map[sid]
        day, block, rid = pos
        blocks = tuple(range(block, block + spec.duration))
        building = self.room_building[rid]
        if "H08" not in self.disabled and any(
            (day, b) in self.prof_unavailable.get(group.professor_id, ()) for b in blocks
        ):
            return 50
        if "H10" not in self.disabled and any(self._event_blocked(group, day, b) for b in blocks):
            return 50
        other_keys: set[tuple] = set()
        other_load: dict[tuple[str, int], int] = defaultdict(int)
        room_day_blocks: dict[tuple[str, int], set[int]] = defaultdict(set)
        group_day_sessions: dict[tuple[str, int], int] = defaultdict(int)
        lab_day_sessions: dict[tuple[str, int], int] = defaultdict(int)
        prof_block_building: dict[tuple[str, int, int], str] = {}
        h12_morning: dict[tuple[str, int], list[int]] = defaultdict(list)
        h12_afternoon: dict[tuple[str, int], list[int]] = defaultdict(list)
        for osid, opos in assign.items():
            if osid == sid or osid in ignore or opos[0] < 0:
                continue
            ogroup, ospec = self.session_map[osid]
            oblocks = tuple(range(opos[1], opos[1] + ospec.duration))
            obuilding = self.room_building[opos[2]]
            for key in self.occupancy_keys(osid, opos):
                other_keys.add(key)
            for b in oblocks:
                other_load[(ogroup.professor_id, opos[0])] += 1
                room_day_blocks[(opos[2], opos[0])].add(b)
                prof_block_building[(ogroup.professor_id, opos[0], b)] = obuilding
            group_day_sessions[(ogroup.id, opos[0])] += 1
            if ospec.needs_lab:
                lab_day_sessions[(opos[2], opos[0])] += 1
            if ogroup.turno == "M" and oblocks[-1] <= MORNING_BLOCKS[-1]:
                h12_morning[(opos[2], opos[0])].append(oblocks[-1])
            if ogroup.turno == "V":
                h12_afternoon[(opos[2], opos[0])].append(opos[1])
        clashes = 0
        for key in self.occupancy_keys(sid, pos):
            if key in other_keys:
                clashes += 1
        prof = self.professors.get(group.professor_id)
        if prof is not None and "H09" not in self.disabled:
            day_limit = self.params.get("max_blocks_day", prof.max_blocks_day)
            if other_load.get((prof.id, day), 0) + spec.duration > day_limit:
                clashes += 1
        if "H13" not in self.disabled:
            for b in blocks:
                for adj in (b - 1, b + 1):
                    adj_bd = prof_block_building.get((prof.id, day, adj))
                    if adj_bd is not None and adj_bd != building:
                        clashes += 1
        if "H27" not in self.disabled and len(room_day_blocks[(rid, day)] | set(blocks)) > self.params.get("max_daily_room_blocks", 6):
            clashes += 1
        if "H24" not in self.disabled and group_day_sessions[(group.id, day)] + 1 > self.params.get("max_daily_group_sessions", 3):
            clashes += 1
        if "H30" not in self.disabled and spec.needs_lab and lab_day_sessions[(rid, day)] + 1 > self.params.get("max_daily_lab_sessions", 2):
            clashes += 1
        if "H12" not in self.disabled:
            buffer = self.params.get("buffer_turnos", 2)
            if (
                group.turno == "M"
                and blocks[-1] <= MORNING_BLOCKS[-1]
                and any(a - blocks[-1] - 1 < buffer for a in h12_afternoon[(rid, day)])
            ):
                clashes += 1
            if group.turno == "V" and any(
                block - m - 1 < buffer for m in h12_morning[(rid, day)]
            ):
                clashes += 1
        return clashes


class _Evaluator:
    """Evalúa horarios vía contrato, verificando factibilidad y cacheando meta."""

    def __init__(self, ctx: _Context, weights: dict[str, float] | None = None):
        self.ctx = ctx
        if not weights:
            self.weights = {name: 1.0 for name in OBJECTIVE_NAMES}
        else:
            self.weights = {name: float(weights.get(name, 1.0)) for name in OBJECTIVE_NAMES}
        self.cache: dict[tuple, dict] = {}
        self.evaluations = 0
        self.valid_evaluations = 0
        self.budget: int | None = None
        self.archive: dict[tuple, Schedule] = {}

    def get_meta(
        self,
        assign: dict[str, tuple[int, int, str]],
        strategy: str = "",
        already_valid: bool = False,
    ) -> tuple[Schedule, dict] | None:
        key = _signature(assign)
        if key in self.cache:
            meta = dict(self.cache[key])
            meta["strategy"] = strategy
            sched = self.ctx.schedule_from_assignment(assign, strategy)
            sched.meta = dict(meta)
            self.archive[key] = sched
            return sched, meta
        if self.budget is not None and self.evaluations >= self.budget:
            return None
        schedule = self.ctx.schedule_from_assignment(assign, strategy)
        report = self.ctx.validate_schedule(schedule)
        self.evaluations += 1
        if not report.valid:
            return None
        self.valid_evaluations += 1
        raw = evaluate(self.ctx.instance, schedule, forecast=self.ctx.forecast)
        vec = objective_vector(self.ctx.instance, schedule, forecast=self.ctx.forecast)
        score = weighted_score(
            self.ctx.instance, schedule, weights=self.weights, forecast=self.ctx.forecast
        )
        meta = {
            "objective_vector": [float(v) for v in vec],
            "raw_objectives": {str(k): float(v) for k, v in raw.items()},
            "weighted_score": float(score),
            "strategy": strategy,
            "evaluations": int(self.evaluations),
        }
        schedule.meta = dict(meta)
        self.cache[key] = dict(meta)
        self.archive[key] = schedule
        return schedule, meta

    def best_score(self) -> float:
        return min((m["weighted_score"] for m in self.cache.values()), default=math.inf)


def _build_model(
    ctx: _Context,
    unlocked: set[str] | None = None,
    fixed: dict[str, tuple[int, int, str]] | None = None,
    cuts: list[frozenset[tuple[str, tuple[int, int, str]]]] | None = None,
    profile: str = "balanced",
    hints: dict[str, tuple[int, int, str]] | None = None,
):
    """Construye el modelo CP-SAT sobre ``unlocked`` con ``fixed`` fijas y ``ctx.perfil``.

    Los parámetros del perfil sustituyen los límites base y ``ctx.disabled``
    omite las restricciones de las reglas despachadas; sin perfil el modelo es
    idéntico al contrato congelado.
    """
    model = cp_model.CpModel()
    fixed = fixed or {}
    unlocked = set(unlocked if unlocked is not None else ctx.sids)
    params = ctx.params
    disabled = ctx.disabled
    min_free_rooms = params.get("min_free_rooms", 1)
    buffer_turnos = params.get("buffer_turnos", 2)
    max_daily_student_blocks = params.get("max_daily_student_blocks", 6)
    max_daily_group_sessions = params.get("max_daily_group_sessions", 3)
    max_daily_room_blocks = params.get("max_daily_room_blocks", 6)
    max_daily_lab_sessions = params.get("max_daily_lab_sessions", 2)
    max_daily_prof_building_changes = params.get("max_daily_professor_building_changes", 1)
    min_free_days_professor = params.get("min_free_days_professor", 1)
    enforce_h15 = "H15" in params and "H15" not in disabled
    general_h12 = "H12" not in disabled and buffer_turnos != 2
    exact_h22 = (
        "max_daily_professor_building_changes" in params
        and "H22" not in disabled
        and max_daily_prof_building_changes != 1
    )
    x: dict[tuple[str, int, int, str], cp_model.IntVar] = {}
    for sid in unlocked:
        pos_list = ctx.domains[sid]
        if not pos_list:
            model.add_bool_or([])
            continue
        for pos in pos_list:
            x[(sid, *pos)] = model.new_bool_var(f"x_{sid}_{pos[0]}_{pos[1]}_{pos[2]}")
        model.add_exactly_one(x[(sid, *pos)] for pos in pos_list)
        if hints is not None:
            for pos in pos_list:
                model.add_hint(x[(sid, *pos)], int(hints.get(sid) == pos))

    occupancy: dict[tuple, list[cp_model.IntVar]] = defaultdict(list)
    fixed_occ: dict[tuple, int] = defaultdict(int)
    prof_day_terms: dict[tuple[str, int], list[tuple[int, cp_model.IntVar]]] = defaultdict(list)
    prof_day_fixed: dict[tuple[str, int], int] = defaultdict(int)
    prof_day_present: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    prof_day_present_fixed: dict[tuple[str, int], bool] = defaultdict(bool)
    block_building_terms: dict[tuple, list[cp_model.IntVar]] = defaultdict(list)
    block_building_fixed: dict[tuple, int] = defaultdict(int)
    fs_block_building_terms: dict[tuple, list[cp_model.IntVar]] = defaultdict(list)
    fs_block_building_fixed: dict[tuple, int] = defaultdict(int)
    room_day_terms: dict[tuple[str, int], list[tuple[int, cp_model.IntVar]]] = defaultdict(list)
    room_day_fixed: dict[tuple[str, int], int] = defaultdict(int)
    lab_room_day_terms: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    lab_room_day_fixed: dict[tuple[str, int], int] = defaultdict(int)
    group_day_terms: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    group_day_fixed: dict[tuple[str, int], int] = defaultdict(int)
    group_day_present: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    group_day_present_fixed: dict[tuple[str, int], bool] = defaultdict(bool)
    h12_morning: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    h12_morning_fixed: dict[tuple[str, int], int] = defaultdict(int)
    h12_afternoon: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    h12_afternoon_fixed: dict[tuple[str, int], int] = defaultdict(int)
    student_day_blocks: dict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    student_day_blocks_fixed: dict[tuple[str, int, int], int] = defaultdict(int)
    prof_start_building_terms: dict[tuple[str, int, int, str], list[cp_model.IntVar]] = defaultdict(list)
    prof_start_building_fixed: dict[tuple[str, int, int, str], int] = defaultdict(int)
    h12_m_end: dict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    h12_m_end_fixed: dict[tuple[str, int, int], int] = defaultdict(int)
    h12_a_start: dict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    h12_a_start_fixed: dict[tuple[str, int, int], int] = defaultdict(int)

    def add_meeting(sid: str, pos: tuple[int, int, str], var=None):
        group, spec = ctx.session_map[sid]
        day, block, rid = pos
        dur = spec.duration
        building = ctx.room_building[rid]
        pid = group.professor_id
        gid = group.id
        for b in range(block, block + dur):
            room_key = ("room", day, b, rid)
            prof_key = ("prof", day, b, pid)
            group_key = ("group", day, b, gid)
            bb_key = (pid, day, b, building)
            if var is None:
                fixed_occ[room_key] += 1
                fixed_occ[prof_key] += 1
                fixed_occ[group_key] += 1
                block_building_fixed[bb_key] += 1
                for stid in group.student_ids:
                    fixed_occ[("student", day, b, stid)] += 1
                    if enforce_h15 and b != LUNCH_BLOCK:
                        student_day_blocks_fixed[(stid, day, b)] += 1
                    if stid in ctx.first_semester_students:
                        fs_block_building_fixed[(stid, day, b, building)] += 1
            else:
                occupancy[room_key].append(var)
                occupancy[prof_key].append(var)
                occupancy[group_key].append(var)
                block_building_terms[bb_key].append(var)
                for stid in group.student_ids:
                    occupancy[("student", day, b, stid)].append(var)
                    if enforce_h15 and b != LUNCH_BLOCK:
                        student_day_blocks[(stid, day, b)].append(var)
                    if stid in ctx.first_semester_students:
                        fs_block_building_terms[(stid, day, b, building)].append(var)
        if var is None:
            prof_day_fixed[(pid, day)] += dur
            room_day_fixed[(rid, day)] += dur
            group_day_fixed[(gid, day)] += 1
            prof_day_present_fixed[(pid, day)] = True
            group_day_present_fixed[(gid, day)] = True
            if spec.needs_lab:
                lab_room_day_fixed[(rid, day)] += 1
            if group.turno == "M" and block + dur - 1 == MORNING_BLOCKS[-1]:
                h12_morning_fixed[(rid, day)] += 1
            if group.turno == "V" and block == AFTERNOON_BLOCKS[0]:
                h12_afternoon_fixed[(rid, day)] += 1
            if exact_h22:
                prof_start_building_fixed[(pid, day, block, building)] += 1
            if general_h12:
                if group.turno == "M" and block + dur - 1 <= MORNING_BLOCKS[-1]:
                    h12_m_end_fixed[(rid, day, block + dur - 1)] += 1
                if group.turno == "V" and block >= AFTERNOON_BLOCKS[0]:
                    h12_a_start_fixed[(rid, day, block)] += 1
        else:
            prof_day_terms[(pid, day)].append((dur, var))
            room_day_terms[(rid, day)].append((dur, var))
            group_day_terms[(gid, day)].append(var)
            prof_day_present[(pid, day)].append(var)
            group_day_present[(gid, day)].append(var)
            if spec.needs_lab:
                lab_room_day_terms[(rid, day)].append(var)
            if group.turno == "M" and block + dur - 1 == MORNING_BLOCKS[-1]:
                h12_morning[(rid, day)].append(var)
            if group.turno == "V" and block == AFTERNOON_BLOCKS[0]:
                h12_afternoon[(rid, day)].append(var)
            if exact_h22:
                prof_start_building_terms[(pid, day, block, building)].append(var)
            if general_h12:
                if group.turno == "M" and block + dur - 1 <= MORNING_BLOCKS[-1]:
                    h12_m_end[(rid, day, block + dur - 1)].append(var)
                if group.turno == "V" and block >= AFTERNOON_BLOCKS[0]:
                    h12_a_start[(rid, day, block)].append(var)

    for sid, pos in fixed.items():
        if sid in ctx.allowed_sets and pos in ctx.allowed_sets[sid]:
            add_meeting(sid, pos, None)
    for (sid, day, block, rid), var in x.items():
        add_meeting(sid, (day, block, rid), var)

    for key, vars_list in occupancy.items():
        cf = fixed_occ.get(key, 0)
        if cf > 1:
            model.add_bool_or([])
        elif vars_list:
            model.add(sum(vars_list) <= 1 - cf)

    if "H09" not in disabled:
        day_override = params.get("max_blocks_day")
        week_override = params.get("max_blocks_week")
        for prof in ctx.professors.values():
            pid = prof.id
            limit_day = day_override if day_override is not None else prof.max_blocks_day
            limit_week = week_override if week_override is not None else prof.max_blocks_week
            for day in range(len(DAYS)):
                key = (pid, day)
                loaded = prof_day_fixed[key] + sum(
                    dur * var for dur, var in prof_day_terms[key]
                )
                model.add(loaded <= limit_day)
            weekly_fixed = sum(prof_day_fixed[(pid, d)] for d in range(len(DAYS)))
            weekly_vars = [
                dur * var
                for d in range(len(DAYS))
                for dur, var in prof_day_terms[(pid, d)]
            ]
            model.add(weekly_fixed + sum(weekly_vars) <= limit_week)

    def _add_exact_prof_building_changes(limit: int) -> None:
        """Modela con exactitud los cambios de edificio entre sesiones consecutivas (H22)."""
        start_blocks = [b for b in ALL_BLOCKS if b != LUNCH_BLOCK]
        keys_by_day: dict[tuple[str, int], set[tuple[int, str]]] = defaultdict(set)
        for pid, day, block, bd in set(prof_start_building_terms) | set(prof_start_building_fixed):
            keys_by_day[(pid, day)].add((block, bd))
        for (pid, day), keys in keys_by_day.items():
            at: dict[tuple[int, str], cp_model.IntVar] = {}
            for block, bd in sorted(keys):
                vs = prof_start_building_terms.get((pid, day, block, bd), [])
                cf = prof_start_building_fixed.get((pid, day, block, bd), 0)
                u = model.new_bool_var(f"pb_{pid}_{day}_{block}_{bd}")
                if cf:
                    model.add(u == 1)
                else:
                    for var in vs:
                        model.add(var <= u)
                    model.add(u <= sum(vs))
                at[(block, bd)] = u
            if limit == 0:
                model.add(sum(at.values()) <= 1)
                continue
            changes = []
            for i, b1 in enumerate(start_blocks):
                for b2 in start_blocks[i + 1 :]:
                    first = [(bd, at[(b1, bd)]) for bd in ctx.buildings if (b1, bd) in at]
                    second = [(bd, at[(b2, bd)]) for bd in ctx.buildings if (b2, bd) in at]
                    if not first or not second:
                        continue
                    between = [b for b in start_blocks if b1 < b < b2]
                    if between:
                        gap = model.new_bool_var(f"gap_{pid}_{day}_{b1}_{b2}")
                        present_between = [
                            at[(b, bd)]
                            for b in between
                            for bd in ctx.buildings
                            if (b, bd) in at
                        ]
                        model.add(gap + sum(present_between) == 1)
                        gap_expr = gap
                    else:
                        gap_expr = 1
                    for bd_a, u_a in first:
                        for bd_b, u_b in second:
                            if bd_a == bd_b:
                                continue
                            ch = model.new_bool_var(
                                f"chg_{pid}_{day}_{b1}_{b2}_{bd_a}_{bd_b}"
                            )
                            model.add(ch <= u_a)
                            model.add(ch <= u_b)
                            if between:
                                model.add(ch <= gap_expr)
                            model.add(ch >= u_a + u_b + gap_expr - 2)
                            changes.append(ch)
            if changes:
                model.add(sum(changes) <= limit)

    consecutive = [
        k for k in ALL_BLOCKS
        if k != LUNCH_BLOCK and k + 1 < len(ALL_BLOCKS) and k + 1 != LUNCH_BLOCK
    ]
    if len(ctx.buildings) > 1:
        if "H13" not in disabled:
            for pid in ctx.sessions_of_prof:
                for day in range(len(DAYS)):
                    for k in consecutive:
                        for build_a in ctx.buildings:
                            key_a = (pid, day, k, build_a)
                            va = block_building_terms.get(key_a, [])
                            ca = block_building_fixed.get(key_a, 0)
                            if not va and not ca:
                                continue
                            for build_b in ctx.buildings:
                                if build_a == build_b:
                                    continue
                                key_b = (pid, day, k + 1, build_b)
                                vb = block_building_terms.get(key_b, [])
                                cb = block_building_fixed.get(key_b, 0)
                                if not vb and not cb:
                                    continue
                                if ca + cb > 1:
                                    model.add_bool_or([])
                                elif va or vb:
                                    model.add(sum(va) + sum(vb) <= 1 - ca - cb)
        if exact_h22:
            _add_exact_prof_building_changes(max_daily_prof_building_changes)
        elif "H22" not in disabled:
            for pid in ctx.sessions_of_prof:
                for day in range(len(DAYS)):
                    used_buildings = [
                        bd for bd in ctx.buildings
                        if any(
                            block_building_terms.get((pid, day, kk, bd))
                            or block_building_fixed.get((pid, day, kk, bd), 0)
                            for kk in ALL_BLOCKS
                        )
                    ]
                    if len(used_buildings) > 2:
                        u_vars = {}
                        for bd in used_buildings:
                            present = [
                                var for k in ALL_BLOCKS
                                for var in block_building_terms.get((pid, day, k, bd), [])
                            ]
                            cf = sum(
                                block_building_fixed.get((pid, day, k, bd), 0)
                                for k in ALL_BLOCKS
                            )
                            u = model.new_bool_var(f"bldg_{pid}_{day}_{bd}")
                            for var in present:
                                model.add(var <= u)
                            if cf:
                                model.add(u == 1)
                            u_vars[bd] = u
                        model.add(sum(u_vars.values()) <= 2)
        if "H29" not in disabled:
            for stid in ctx.first_semester_students:
                for day in range(len(DAYS)):
                    for k in consecutive:
                        for build_a in ctx.buildings:
                            key_a = (stid, day, k, build_a)
                            va = fs_block_building_terms.get(key_a, [])
                            ca = fs_block_building_fixed.get(key_a, 0)
                            if not va and not ca:
                                continue
                            for build_b in ctx.buildings:
                                if build_a == build_b:
                                    continue
                                key_b = (stid, day, k + 1, build_b)
                                vb = fs_block_building_terms.get(key_b, [])
                                cb = fs_block_building_fixed.get(key_b, 0)
                                if not vb and not cb:
                                    continue
                                if ca + cb > 1:
                                    model.add_bool_or([])
                                elif va or vb:
                                    model.add(sum(va) + sum(vb) <= 1 - ca - cb)

    if "H17" not in disabled and min_free_rooms > 0:
        for building in ctx.rooms_of_building:
            if len(ctx.rooms_of_building[building]) < min_free_rooms:
                model.add_bool_or([])
            for turno in TURNS:
                compat = ctx.compatible_building_rooms.get((building, turno), [])
                if min_free_rooms == 1 and len(compat) < 2:
                    continue
                for day in range(len(DAYS)):
                    for block in TURNS[turno]:
                        vs = []
                        cf = 0
                        for rid in compat:
                            key = ("room", day, block, rid)
                            if key in occupancy:
                                vs.extend(occupancy[key])
                            cf += fixed_occ.get(key, 0)
                        limit = len(compat) - min_free_rooms - cf
                        if limit < 0:
                            model.add_bool_or([])
                        elif vs:
                            model.add(sum(vs) <= limit)

        used_room_block: dict[tuple[str, int], cp_model.IntVar] = {}
        for rid in ctx.rooms:
            for block in ALL_BLOCKS:
                if block == LUNCH_BLOCK:
                    continue
                vs = []
                cf = 0
                for day in range(len(DAYS)):
                    key = ("room", day, block, rid)
                    if key in occupancy:
                        vs.extend(occupancy[key])
                    cf += fixed_occ.get(key, 0)
                if not vs and not cf:
                    continue
                u = model.new_bool_var(f"used_rb_{rid}_{block}")
                for var in vs:
                    model.add(var <= u)
                if cf:
                    model.add(u == 1)
                used_room_block[(rid, block)] = u
        for building in ctx.buildings:
            for turno in TURNS:
                compat = ctx.compatible_building_rooms.get((building, turno), [])
                if min_free_rooms == 1 and len(compat) < 2:
                    continue
                for block in TURNS[turno]:
                    us = [
                        used_room_block[(rid, block)]
                        for rid in compat
                        if (rid, block) in used_room_block
                    ]
                    if len(us) == len(compat):
                        model.add(sum(us) <= len(compat) - min_free_rooms)

    if "H27" not in disabled:
        for (rid, day), vars_list in room_day_terms.items():
            model.add(
                room_day_fixed[(rid, day)] + sum(dur * var for dur, var in vars_list)
                <= max_daily_room_blocks
            )
        for (rid, day), cf in room_day_fixed.items():
            if cf > max_daily_room_blocks:
                model.add_bool_or([])
    if "H30" not in disabled:
        for (rid, day), vars_list in lab_room_day_terms.items():
            model.add(lab_room_day_fixed[(rid, day)] + sum(vars_list) <= max_daily_lab_sessions)
        for (rid, day), cf in lab_room_day_fixed.items():
            if cf > max_daily_lab_sessions:
                model.add_bool_or([])
    if "H24" not in disabled:
        for (gid, day), vars_list in group_day_terms.items():
            model.add(group_day_fixed[(gid, day)] + sum(vars_list) <= max_daily_group_sessions)
        for (gid, day), cf in group_day_fixed.items():
            if cf > max_daily_group_sessions:
                model.add_bool_or([])
    if "H12" not in disabled:
        if general_h12:
            a_start_keys = set(h12_a_start) | set(h12_a_start_fixed)
            for rid, day, m_end in sorted(set(h12_m_end) | set(h12_m_end_fixed)):
                m_vs = h12_m_end.get((rid, day, m_end), [])
                m_cf = h12_m_end_fixed.get((rid, day, m_end), 0)
                for r2, d2, a_start in a_start_keys:
                    if (r2, d2) != (rid, day) or a_start - m_end - 1 >= buffer_turnos:
                        continue
                    a_vs = h12_a_start.get((r2, d2, a_start), [])
                    a_cf = h12_a_start_fixed.get((r2, d2, a_start), 0)
                    cf = m_cf + a_cf
                    vs = m_vs + a_vs
                    if cf > 1:
                        model.add_bool_or([])
                    elif vs:
                        model.add(sum(vs) <= 1 - cf)
        else:
            for (rid, day) in set(h12_morning) | set(h12_afternoon):
                cf = h12_morning_fixed.get((rid, day), 0) + h12_afternoon_fixed.get((rid, day), 0)
                vs = h12_morning.get((rid, day), []) + h12_afternoon.get((rid, day), [])
                if cf > 1:
                    model.add_bool_or([])
                elif vs:
                    model.add(sum(vs) <= 1 - cf)

    if enforce_h15:
        fixed_by_student_day: dict[tuple[str, int], int] = defaultdict(int)
        for (stid, day, _b), cf in student_day_blocks_fixed.items():
            fixed_by_student_day[(stid, day)] += cf
        student_days = set(fixed_by_student_day) | {
            (stid, day) for stid, day, _b in student_day_blocks
        }
        for stid, day in student_days:
            vs = [
                var
                for b in ALL_BLOCKS
                if b != LUNCH_BLOCK
                for var in student_day_blocks.get((stid, day, b), [])
            ]
            cf = fixed_by_student_day.get((stid, day), 0)
            if cf > max_daily_student_blocks:
                model.add_bool_or([])
            elif vs:
                model.add(sum(vs) <= max_daily_student_blocks - cf)

    if "H28" not in disabled:
        max_days_with_class = len(DAYS) - min_free_days_professor
        for prof in ctx.professors.values():
            pid = prof.id
            y_vars = []
            fixed_days = []
            for day in range(len(DAYS)):
                if prof_day_present_fixed.get((pid, day)):
                    fixed_days.append(day)
                    continue
                vs = prof_day_present.get((pid, day), [])
                if not vs:
                    continue
                y = model.new_bool_var(f"day_p_{pid}_{day}")
                for var in vs:
                    model.add(var <= y)
                y_vars.append(y)
            model.add(len(fixed_days) + sum(y_vars) <= max_days_with_class)

    if "H25" not in disabled:
        for gid in ctx.semester3_groups:
            y_vars = []
            fixed_days = []
            for day in range(len(DAYS)):
                if group_day_present_fixed.get((gid, day)):
                    fixed_days.append(day)
                    continue
                vs = group_day_present.get((gid, day), [])
                if not vs:
                    continue
                y = model.new_bool_var(f"day_g_{gid}_{day}")
                for var in vs:
                    model.add(var <= y)
                y_vars.append(y)
            model.add(len(fixed_days) + sum(y_vars) <= len(DAYS) - 1)

    for cut in cuts or ():
        cf = sum(1 for sid, pos in cut if fixed.get(sid) == pos)
        vs = [
            x[(sid, *pos)]
            for sid, pos in cut
            if sid in unlocked and (sid, *pos) in x
        ]
        if cf >= len(cut):
            model.add_bool_or([])
        elif vs:
            model.add(sum(vs) <= len(cut) - 1 - cf)

    objective_terms = []
    for (sid, day, block, rid), var in x.items():
        cost = ctx.position_cost(sid, (day, block, rid), profile)
        if cost:
            objective_terms.append(cost * var)
    if objective_terms:
        model.minimize(sum(objective_terms))
    return model, x


def _solve_model(model, x, time_limit: float, seed: int):
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = int(seed)
    if float(time_limit) >= 5.0:
        solver.parameters.max_deterministic_time = max(1.0, min(6.0, float(time_limit) * 0.4))
        solver.parameters.max_time_in_seconds = max(0.05, float(time_limit) * 1.6)
    else:
        solver.parameters.max_time_in_seconds = max(0.05, float(time_limit))
    status = solver.Solve(model)
    name = solver.StatusName(status)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN):
        return None, name
    expected = len({sid for sid, _, _, _ in x})
    assign = {}
    for (sid, day, block, rid), var in x.items():
        if solver.Value(var):
            assign[sid] = (day, block, rid)
    if len(assign) != expected:
        return None, name
    return assign, name


def _cuts_from_report(
    ctx: _Context, report: ValidationReport, assign: dict[str, tuple[int, int, str]]
) -> list[frozenset[tuple[str, tuple[int, int, str]]]]:
    """Deriva cortes de exclusión a partir de las violaciones del validador."""
    cuts = []
    for violation in report.violations:
        sids = set(violation.session_ids)
        ev = violation.evidence or {}
        day = ev.get("day")
        block = ev.get("block")
        if not sids:
            for key, value in ev.items():
                lk = str(key).lower()
                if "session_id" in lk and value in ctx.session_map:
                    sids.add(value)
                elif "group_id" in lk and value in ctx.sessions_of_group:
                    for sid in ctx.sessions_of_group[value]:
                        pos = assign.get(sid)
                        if pos and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
                elif "professor_id" in lk:
                    for sid in ctx.sessions_of_prof.get(value, ()):
                        pos = assign.get(sid)
                        if pos and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
                elif "room_id" in lk:
                    for sid, pos in assign.items():
                        if pos[2] == value and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
        valid = [sid for sid in sids if sid in assign and assign[sid] in ctx.allowed_sets[sid]]
        if valid:
            cuts.append(frozenset((sid, assign[sid]) for sid in valid[:6]))
        if len(cuts) >= 12:
            break
    return cuts


def _violation_groups(
    ctx: _Context, report: ValidationReport, assign: dict[str, tuple[int, int, str]]
) -> list[set[str]]:
    """Agrupa los identificadores de sesión implicados en cada violación."""
    groups: list[set[str]] = []
    for v in report.violations:
        sids = {sid for sid in v.session_ids if sid in ctx.session_map}
        if not sids:
            ev = v.evidence or {}
            day, block = ev.get("day"), ev.get("block")
            for key, value in ev.items():
                lk = str(key).lower()
                if "session_id" in lk and value in ctx.session_map:
                    sids.add(value)
                elif "group_id" in lk and value in ctx.sessions_of_group:
                    for sid in ctx.sessions_of_group[value]:
                        pos = assign.get(sid)
                        if pos and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
                elif "professor_id" in lk:
                    for sid in ctx.sessions_of_prof.get(value, ()):
                        pos = assign.get(sid)
                        if pos and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
                elif "room_id" in lk:
                    for sid, pos in assign.items():
                        if pos[2] == value and (day is None or pos[0] == day) and (
                            block is None or pos[1] == block
                        ):
                            sids.add(sid)
        if sids:
            groups.append(sids)
    return groups


def _violating_sessions(
    ctx: _Context, report: ValidationReport, assign: dict[str, tuple[int, int, str]]
) -> list[str]:
    sids = {sid for group in _violation_groups(ctx, report, assign) for sid in group}
    return [sid for sid in ctx.sids if sid in sids]


def _hitting_set(groups: list[set[str]], cap: int) -> set[str]:
    """Selecciona sesiones que cubren todas las violaciones, hasta ``cap``."""
    remaining = [set(g) for g in groups]
    chosen: set[str] = set()
    while remaining and len(chosen) < cap:
        counts: dict[str, int] = defaultdict(int)
        for group in remaining:
            for sid in group:
                counts[sid] += 1
        pick = max(counts, key=lambda sid: (counts[sid], -len(sid), sid))
        chosen.add(pick)
        remaining = [g for g in remaining if pick not in g]
    for group in remaining:
        if len(chosen) >= cap:
            break
        chosen.add(min(group - chosen))
    return chosen


def _repair_assignment(
    ctx: _Context,
    assignment: dict[str, tuple[int, int, str]],
    deadline: float,
    rng: random.Random,
    max_rounds: int = 18,
    max_validations: int = 45,
) -> dict[str, tuple[int, int, str]] | None:
    """Reparación determinista acotada guiada por ``validate()``."""
    assign = {
        sid: assignment.get(sid)
        if assignment.get(sid) in ctx.allowed_sets[sid]
        else (ctx.domains[sid][0] if ctx.domains[sid] else (-1, -1, ""))
        for sid in ctx.sids
    }
    report = ctx.validate_assignment(assign)
    validations = 1
    cur_violations = len(report.violations)
    for _ in range(max_rounds):
        if cur_violations == 0:
            return assign
        if validations >= max_validations or time.monotonic() >= deadline:
            break
        targets = _violating_sessions(ctx, report, assign)
        if not targets:
            break
        best_trial = None
        best_key = (cur_violations, math.inf)
        tried = 0
        for sid in targets[:5]:
            candidates = sorted(
                (pos for pos in ctx.domains[sid] if pos != assign[sid]),
                key=lambda pos: (ctx.quick_conflicts(assign, sid, pos), ctx.position_cost(sid, pos)),
            )[:10]
            for pos in candidates:
                if time.monotonic() >= deadline or validations >= max_validations:
                    break
                trial = dict(assign)
                trial[sid] = pos
                trial_report = ctx.validate_assignment(trial)
                validations += 1
                tried += 1
                key = (
                    len(trial_report.violations),
                    ctx.position_cost(sid, pos) + 0.01 * rng.random(),
                )
                if key[0] < cur_violations and key < best_key:
                    best_key = key
                    best_trial = trial
                if tried >= 24:
                    break
            if tried >= 24:
                break
        if best_trial is None:
            break
        assign = best_trial
        report = ctx.validate_assignment(assign)
        validations += 1
        cur_violations = len(report.violations)
    return assign if cur_violations == 0 else None


def _cpsat_repair(
    ctx: _Context,
    assignment: dict[str, tuple[int, int, str]],
    deadline: float,
    seed: int,
    rng: random.Random,
    cuts: list[frozenset] | None = None,
    max_rounds: int = 10,
    max_unlock: int = 45,
) -> dict[str, tuple[int, int, str]] | None:
    """Repara un horario desasignando un conjunto cubriente y re-solviendo con CP-SAT."""
    assign = {
        sid: assignment.get(sid)
        if assignment.get(sid) in ctx.allowed_sets[sid]
        else (ctx.domains[sid][0] if ctx.domains[sid] else (-1, -1, ""))
        for sid in ctx.sids
    }
    local_cuts = list(cuts or [])
    for round_idx in range(max_rounds):
        remaining = deadline - time.monotonic()
        if remaining <= 0.05:
            break
        report = ctx.validate_assignment(assign)
        if report.valid:
            return assign
        for cut in _cuts_from_report(ctx, report, assign):
            if cut not in local_cuts:
                local_cuts.append(cut)
        groups = _violation_groups(ctx, report, assign)
        if not groups:
            break
        unlocked = _hitting_set(groups, max_unlock)
        if not unlocked:
            break
        fixed = {sid: pos for sid, pos in assign.items() if sid not in unlocked}
        model, x = _build_model(
            ctx, unlocked=unlocked, fixed=fixed, cuts=local_cuts[-40:]
        )
        slice_time = min(remaining * 0.35, 0.45 if round_idx == 0 else 0.30)
        solved, _status = _solve_model(
            model, x, max(0.05, slice_time), seed + round_idx * 17
        )
        if solved is None:
            if len(unlocked) < len(ctx.sids):
                model, x = _build_model(ctx, cuts=local_cuts[-40:], hints=assign)
                solved, _status = _solve_model(
                    model, x, max(0.05, min(remaining * 0.95, 3.0)), seed + 3
                )
            if solved is None:
                break
        assign.update(solved)
    if ctx.validate_assignment(assign).valid:
        return assign
    return _repair_assignment(ctx, assign, deadline, rng, max_rounds=10, max_validations=25)


def build_cpsat_feasible(
    instance: SchoolInstance,
    forecast=None,
    seed: int = 42,
    time_limit: float = 30.0,
    perfil: dict | PerfilReglas | None = None,
) -> Schedule | None:
    """Construye un horario factible con CP-SAT bajo ``perfil`` y lo audita.

    Con ``perfil=None`` conserva idénticamente el comportamiento base. Con un
    perfil válido, sus parámetros y ``reglas_despachadas`` gobiernan el modelo,
    y la solución devuelta pasa ``validate(..., perfil=perfil)`` con 0 violaciones.
    """
    _normalizar_perfil(perfil)
    started = time.monotonic()
    deadline = started + max(0.1, float(time_limit))
    try:
        ctx = _Context(instance, forecast, perfil=perfil)
    except _EmptyDomainError as exc:
        logger.warning("CP-SAT abortado por dominios vacíos: %s", exc)
        return None
    rng = random.Random(seed)
    cuts: list[frozenset] = []
    last_assign = None

    def _verificar(schedule: Schedule) -> bool:
        return validate(instance, schedule, forecast=forecast, perfil=perfil).valid

    for attempt in range(18):
        remaining = deadline - time.monotonic()
        if remaining <= 0.05:
            break
        model, x = _build_model(ctx, cuts=cuts)
        slice_time = max(1.5, time_limit * 0.75) if attempt == 0 else min(remaining, 1.5)
        solved, _status = _solve_model(model, x, min(remaining, slice_time), seed + attempt)
        if solved is None:
            break
        last_assign = solved
        report = ctx.validate_assignment(solved)
        if report.valid:
            schedule = ctx.schedule_from_assignment(solved, "cpsat")
            if not _verificar(schedule):
                continue
            evaluator = _Evaluator(ctx)
            result = evaluator.get_meta(solved, "cpsat", already_valid=True)
            if result is not None:
                return result[0]
            return schedule
        new_cuts = _cuts_from_report(ctx, report, solved)
        if not new_cuts:
            break
        for cut in new_cuts:
            if cut not in cuts:
                cuts.append(cut)
        if len(cuts) > 60:
            cuts = cuts[-60:]
    if last_assign is not None:
        repaired = _cpsat_repair(ctx, last_assign, deadline, seed, rng, cuts)
        if repaired is not None:
            schedule = ctx.schedule_from_assignment(repaired, "cpsat_repair")
            if _verificar(schedule):
                evaluator = _Evaluator(ctx)
                result = evaluator.get_meta(repaired, "cpsat_repair", already_valid=True)
                if result is not None:
                    return result[0]
                return schedule
    return None


class _IntegerElementwiseMutation(Mutation):
    """Mutación entera elemento a elemento sobre índices de dominio."""

    def __init__(self, prob: float = 0.85, prob_var: float = 0.12, **kwargs):
        super().__init__(prob=prob, **kwargs)
        self.prob_var = float(prob_var)

    def _do(self, problem, X, random_state=None, **kwargs):
        rng = random_state if random_state is not None else np.random.default_rng()
        out = np.array(X, copy=True, dtype=int)
        n, n_var = out.shape
        mask = rng.random((n, n_var)) < self.prob_var
        for i, j in zip(*np.where(mask)):
            hi = problem.domain_sizes[j]
            if hasattr(rng, "integers"):
                out[i, j] = int(rng.integers(0, hi))
            else:
                out[i, j] = int(rng.randint(0, hi))
        return out


class _SeededInitialization(Sampling):
    """Población inicial tomada de horarios factibles con leves perturbaciones."""

    def __init__(self, genes: list[np.ndarray], rng: random.Random):
        super().__init__()
        self.genes = genes
        self.rng = rng

    def _do(self, problem, n_samples, **kwargs):
        out = np.zeros((n_samples, problem.n_var), dtype=int)
        for i in range(n_samples):
            if self.genes and i < len(self.genes) * 2:
                base = self.genes[i % len(self.genes)].copy()
                for j in range(problem.n_var):
                    if self.rng.random() < 0.05:
                        base[j] = self.rng.randrange(problem.domain_sizes[j])
                out[i] = base
            elif self.genes:
                base = self.genes[self.rng.randrange(len(self.genes))].copy()
                for j in range(problem.n_var):
                    if self.rng.random() < 0.15:
                        base[j] = self.rng.randrange(problem.domain_sizes[j])
                out[i] = base
            else:
                for j in range(problem.n_var):
                    out[i, j] = self.rng.randrange(problem.domain_sizes[j])
        return out


class _ScheduleProblem(Problem):
    """Problema MOEA sobre genes enteros (día, bloque, sala) por sesión."""

    def __init__(
        self,
        ctx: _Context,
        evaluator: _Evaluator,
        deadline: float,
        rng: random.Random,
        base_assign: dict[str, tuple[int, int, str]],
    ):
        upper = max(ctx.domain_sizes) - 1
        super().__init__(
            n_var=len(ctx.sids),
            n_obj=len(OBJECTIVE_NAMES),
            xl=0,
            xu=upper,
            vars=[Integer(0, upper) for _ in ctx.sids],
        )
        self.ctx = ctx
        self.evaluator = evaluator
        self.deadline = deadline
        self.rng = rng
        self.domain_sizes = ctx.domain_sizes
        self.base_assign = dict(base_assign)
        self.penalty = np.array([1.0 + 0.1 * i for i in range(self.n_obj)], dtype=float)

    def _cpsat_repair(self, assign: dict[str, tuple[int, int, str]]):
        unlocked = {
            sid for sid in self.ctx.sids
            if assign.get(sid) != self.base_assign.get(sid)
        }
        if not unlocked or len(unlocked) > 25:
            return None
        fixed = {
            sid: pos for sid, pos in self.base_assign.items() if sid not in unlocked
        }
        model, x = _build_model(self.ctx, unlocked=unlocked, fixed=fixed)
        solved, _status = _solve_model(
            model, x, 0.03, int(self.rng.random() * 100000)
        )
        if solved is None:
            return None
        trial = dict(fixed)
        trial.update(solved)
        return trial if self.ctx.validate_assignment(trial).valid else None

    def _decode(self, x: np.ndarray) -> dict[str, tuple[int, int, str]]:
        assign = {}
        for idx, sid in enumerate(self.ctx.sids):
            dom = self.ctx.domains[sid]
            pos = dom[int(x[idx]) % len(dom)] if dom else (-1, -1, "")
            assign[sid] = pos
        return assign

    def _evaluate(self, X, out, *args, **kwargs):
        if time.monotonic() >= self.deadline:
            raise _BudgetExceeded()
        rows = np.asarray(X, dtype=int)
        values = []
        for row in rows:
            if time.monotonic() >= self.deadline:
                raise _BudgetExceeded()
            assign = self._decode(row)
            result = self.evaluator.get_meta(assign, "moea")
            if result is not None:
                values.append(result[1]["objective_vector"])
                continue
            report = self.ctx.validate_assignment(assign)
            if not report.valid:
                repaired = _repair_assignment(
                    self.ctx, assign, min(self.deadline, time.monotonic() + 0.03),
                    self.rng, max_rounds=3, max_validations=8,
                )
                if repaired is None:
                    repaired = self._cpsat_repair(assign)
                if repaired is not None:
                    result = self.evaluator.get_meta(repaired, "moea")
                    if result is not None:
                        values.append(result[1]["objective_vector"])
                        continue
                self.evaluator.evaluations += 1
                values.append((self.penalty + 0.02 * len(report.violations)).tolist())
            else:
                self.evaluator.evaluations += 1
                values.append((self.penalty + 0.05).tolist())
        out["F"] = np.asarray(values, dtype=float)


def _assignment_to_genes(ctx: _Context, assign: dict[str, tuple[int, int, str]]) -> np.ndarray:
    genes = []
    for sid in ctx.sids:
        dom = ctx.domains[sid]
        pos = assign.get(sid)
        idx = dom.index(pos) if pos in dom else 0
        genes.append(idx)
    return np.asarray(genes, dtype=int)


def _neighborhood(ctx: _Context, assign: dict[str, tuple[int, int, str]], rng: random.Random):
    mode = rng.choice(("professor", "day", "building", "random"))
    sids = ctx.sids
    if mode == "professor":
        pid = rng.choice(list(ctx.sessions_of_prof))
        pool = ctx.sessions_of_prof[pid]
    elif mode == "day":
        day = rng.randrange(len(DAYS))
        pool = [sid for sid in sids if assign.get(sid, (-1,))[0] == day]
    elif mode == "building":
        bd = rng.choice(ctx.buildings)
        pool = [
            sid for sid in sids
            if assign.get(sid, (-1, -1, ""))[2] in ctx.rooms_of_building[bd]
        ]
    else:
        pool = sids
    if not pool:
        pool = sids
    size = min(len(pool), rng.randint(3, 8))
    return mode, set(rng.sample(pool, size))


def _run_lns(
    ctx: _Context,
    evaluator: _Evaluator,
    seed_assign: dict[str, tuple[int, int, str]],
    deadline: float,
    seed: int,
    rng: random.Random,
    cuts: list[frozenset],
) -> tuple[dict[str, tuple[int, int, str]], int]:
    """LNS: desasigna vecindarios y reasigna con CP-SAT fijando el resto."""
    current = dict(seed_assign)
    current_meta = evaluator.get_meta(current, "cpsat")
    current_score = current_meta[1]["weighted_score"] if current_meta else math.inf
    baseline_front = [m["objective_vector"] for m in evaluator.cache.values()]
    improvements = 0
    iteration = 0
    while time.monotonic() < deadline:
        iteration += 1
        mode, unlocked = _neighborhood(ctx, current, rng)
        fixed = {sid: pos for sid, pos in current.items() if sid not in unlocked}
        profile = rng.choice(("balanced", "preferences", "efficiency", "compact"))
        model, x = _build_model(
            ctx,
            unlocked=unlocked,
            fixed=fixed,
            cuts=cuts[-30:],
            profile=profile,
        )
        solved, _status = _solve_model(
            model, x, min(0.45, max(0.05, deadline - time.monotonic())), seed + iteration
        )
        if solved is None:
            continue
        trial = dict(fixed)
        trial.update(solved)
        report = ctx.validate_assignment(trial)
        if not report.valid:
            new_cuts = _cuts_from_report(ctx, report, trial)
            for cut in new_cuts:
                if cut not in cuts:
                    cuts.append(cut)
            if len(cuts) > 60:
                cuts = cuts[-60:]
            repaired = _repair_assignment(
                ctx, trial, min(deadline, time.monotonic() + 0.05), rng,
                max_rounds=3, max_validations=10,
            )
            if repaired is None:
                continue
            trial = repaired
        result = evaluator.get_meta(trial, f"lns_{mode}")
        if result is None:
            continue
        meta = result[1]
        vec = meta["objective_vector"]
        adds_pareto = not any(dominates(v, vec) for v in baseline_front)
        if meta["weighted_score"] < current_score - 1e-9 or adds_pareto:
            if adds_pareto:
                baseline_front.append(vec)
            if meta["weighted_score"] < current_score - 1e-9:
                current_score = meta["weighted_score"]
            current = trial
            improvements += 1
    return current, improvements


def _run_moea(
    ctx: _Context,
    evaluator: _Evaluator,
    seeds_or_genes,
    seed_or_base_assign,
    deadline: float,
    seed: int | None = None,
    pop_size: int = 21,
    generations: int = 8,
    rng: random.Random | None = None,
):
    """Multi-objective search over feasible candidates (pymoo).

    Uses NSGA-III (reference directions, good for 6 objectives) and SMS-EMOA
    (hypervolume-indicator based, fast for small budgets). NSGA-II is not used.

    Supports both call styles:
    - new: (ctx,evaluator,seeds,seed,deadline)
    - legacy optimize(): (ctx,evaluator,seed_genes,base_assign,deadline,seed,pop_size,generations,rng)
    """
    # legacy signature
    if rng is not None or seed is not None and isinstance(seed_or_base_assign, dict):
        seed_genes = seeds_or_genes
        base_assign = seed_or_base_assign
        rng = rng or random.Random(int(seed or 0))
        problem = _ScheduleProblem(ctx, evaluator, deadline, rng, base_assign)
        initial = np.array(list(seed_genes)[: max(4, int(pop_size))], dtype=int)
        mutation = _IntegerElementwiseMutation(prob=0.85, prob_var=0.08)
        crossover = UniformCrossover(prob=0.75)
        ref_dirs = get_reference_directions("das-dennis", len(OBJECTIVE_NAMES), n_partitions=2)
        before = len(evaluator.cache)
        for name, algorithm in [
            ("NSGA-III", NSGA3(pop_size=max(8, int(pop_size), len(ref_dirs)), ref_dirs=ref_dirs, sampling=initial, crossover=crossover, mutation=mutation, eliminate_duplicates=True)),
            ("SMS-EMOA", SMSEMOA(pop_size=max(8, min(21, int(pop_size))), sampling=initial[:max(8,min(len(initial),21))], crossover=crossover, mutation=mutation, eliminate_duplicates=True)),
        ]:
            if time.monotonic() >= deadline:
                break
            try:
                minimize(problem, algorithm, ("n_gen", max(1, int(generations)//2)), seed=int(seed or 0), verbose=False)
            except _BudgetExceeded:
                logger.debug("Budget exhausted during %s", name)
            except Exception:
                logger.exception("%s failed; keeping feasible front", name)
        return len(evaluator.cache) - before

    # new signature
    seeds = seeds_or_genes
    real_seed = int(seed_or_base_assign)
    rng = random.Random(real_seed)
    base_assign = seeds[0] if seeds else {}
    problem = _ScheduleProblem(ctx, evaluator, deadline, rng, base_assign)
    X0 = []
    for assign in seeds:
        row = [ctx.session_index[sid][assign[sid]] for sid in ctx.session_ids]
        X0.append(row)
    while len(X0) < 21 and X0:
        base = list(X0[len(X0) % max(1,len(seeds))])
        for _ in range(max(1, len(base)//10)):
            j = rng.randrange(len(base))
            base[j] = rng.randrange(ctx.domain_sizes[j])
        X0.append(base)
    X0 = np.array(X0, dtype=int)
    ref_dirs = get_reference_directions("das-dennis", len(OBJECTIVE_NAMES), n_partitions=2)
    pop_n = max(12, len(ref_dirs))
    mutation = _IntegerElementwiseMutation(prob=0.85, prob_var=0.10)
    crossover = UniformCrossover(prob=0.9)
    for name, algorithm in [
        ("NSGA-III", NSGA3(pop_size=pop_n, ref_dirs=ref_dirs, sampling=X0, crossover=crossover, mutation=mutation, eliminate_duplicates=True)),
        ("SMS-EMOA", SMSEMOA(pop_size=12, sampling=X0[:12], crossover=crossover, mutation=mutation, eliminate_duplicates=True)),
    ]:
        if time.monotonic() >= deadline:
            break
        try:
            minimize(problem, algorithm, ("n_gen", 8), seed=real_seed, verbose=False)
        except _BudgetExceeded:
            logger.debug("Budget exhausted during %s", name)
        except Exception:
            logger.exception("%s failed; keeping feasible front", name)
    return list(evaluator.archive.values())
def _run_lns(
    ctx: _Context,
    evaluator: _Evaluator,
    seed_assign: dict[str, tuple[int, int, str]],
    deadline: float,
    seed: int,
    rng: random.Random,
    cuts: list[frozenset],
) -> tuple[dict[str, tuple[int, int, str]], int]:
    """LNS: desasigna vecindarios y reasigna con CP-SAT fijando el resto."""
    current = dict(seed_assign)
    current_meta = evaluator.get_meta(current, "cpsat")
    current_score = current_meta[1]["weighted_score"] if current_meta else math.inf
    baseline_front = [m["objective_vector"] for m in evaluator.cache.values()]
    improvements = 0
    iteration = 0
    while time.monotonic() < deadline:
        iteration += 1
        mode, unlocked = _neighborhood(ctx, current, rng)
        fixed = {sid: pos for sid, pos in current.items() if sid not in unlocked}
        profile = rng.choice(("balanced", "preferences", "efficiency", "compact"))
        model, x = _build_model(
            ctx,
            unlocked=unlocked,
            fixed=fixed,
            cuts=cuts[-30:],
            profile=profile,
        )
        solved, _status = _solve_model(
            model, x, min(0.45, max(0.05, deadline - time.monotonic())), seed + iteration
        )
        if solved is None:
            continue
        trial = dict(fixed)
        trial.update(solved)
        report = ctx.validate_assignment(trial)
        if not report.valid:
            new_cuts = _cuts_from_report(ctx, report, trial)
            for cut in new_cuts:
                if cut not in cuts:
                    cuts.append(cut)
            if len(cuts) > 60:
                cuts = cuts[-60:]
            repaired = _repair_assignment(
                ctx, trial, min(deadline, time.monotonic() + 0.05), rng,
                max_rounds=3, max_validations=10,
            )
            if repaired is None:
                continue
            trial = repaired
        result = evaluator.get_meta(trial, f"lns_{mode}")
        if result is None:
            continue
        meta = result[1]
        vec = meta["objective_vector"]
        adds_pareto = not any(dominates(v, vec) for v in baseline_front)
        if meta["weighted_score"] < current_score - 1e-9 or adds_pareto:
            if adds_pareto:
                baseline_front.append(vec)
            if meta["weighted_score"] < current_score - 1e-9:
                current_score = meta["weighted_score"]
            current = trial
            improvements += 1
    return current, improvements


def _run_moea_legacy(
    ctx: _Context,
    evaluator: _Evaluator,
    seed_genes: list[np.ndarray],
    base_assign: dict[str, tuple[int, int, str]],
    deadline: float,
    seed: int,
    pop_size: int,
    generations: int,
    rng: random.Random,
) -> int:
    """Legacy MOEA loop (NSGA-III) over integer genes."""
    problem = _ScheduleProblem(ctx, evaluator, deadline, rng, base_assign)
    initial = np.array(seed_genes[: max(4, pop_size)], dtype=int)
    mutation = _IntegerElementwiseMutation(prob=0.85, prob_var=0.08)
    crossover = UniformCrossover(prob=0.75)
    ref_dirs = get_reference_directions("das-dennis", len(OBJECTIVE_NAMES), n_partitions=2)
    algorithm = NSGA3(
        pop_size=max(8, int(pop_size), len(ref_dirs)),
        ref_dirs=ref_dirs,
        sampling=initial,
        crossover=crossover,
        mutation=mutation,
        eliminate_duplicates=True,
    )
    before = len(evaluator.cache)
    try:
        minimize(problem, algorithm, ("n_gen", max(1, int(generations))), seed=seed, verbose=False)
    except _BudgetExceeded:
        pass
    return len(evaluator.cache) - before


def _fallback_assignment(
    ctx: _Context,
    evaluator: _Evaluator,
    rng: random.Random,
    mode: str,
) -> dict[str, tuple[int, int, str]] | None:
    """Último recurso: perturba un factible conocido y lo repara acotadamente."""
    if not evaluator.archive:
        return None
    base = rng.choice(list(evaluator.archive.values()))
    assign = ctx.assignment_from_schedule(base)
    for _ in range(rng.randint(3, 8)):
        sid = rng.choice(ctx.sids)
        if mode == "greedy":
            assign[sid] = min(
                ctx.domains[sid], key=lambda p: ctx.position_cost(sid, p)
            )
        else:
            assign[sid] = rng.choice(ctx.domains[sid])
    repaired = _repair_assignment(
        ctx, assign, time.monotonic() + 0.06, rng, max_rounds=3, max_validations=8
    )
    return repaired if repaired is not None else assign


def _greedy_baseline(
    ctx: _Context,
    evaluator: _Evaluator,
    deadline: float,
    seed: int,
    rng: random.Random,
    budget: int,
) -> list[Schedule]:
    """Construcción voraz factible priorizando preferencias y huecos."""
    start_budget = evaluator.evaluations + max(1, budget)
    evaluator.budget = start_budget
    assign: dict[str, tuple[int, int, str]] = {}
    order = sorted(
        ctx.sids,
        key=lambda sid: (len(ctx.domains[sid]), -ctx.session_map[sid][1].duration, sid),
    )
    for sid in order:
        pos = min(
            ctx.domains[sid],
            key=lambda p: (ctx.quick_conflicts(assign, sid, p), ctx.position_cost(sid, p)),
        )
        assign[sid] = pos
    repaired = _cpsat_repair(ctx, assign, deadline, seed, rng)
    if repaired is None:
        repaired = _fallback_assignment(ctx, evaluator, rng, "greedy")
    found: dict[tuple, Schedule] = {}
    if repaired is not None:
        res = evaluator.get_meta(repaired, "greedy")
        if res is not None:
            found[_signature(repaired)] = res[0]
    current = repaired
    while time.monotonic() < deadline and evaluator.evaluations < start_budget:
        if current is None:
            break
        sid = rng.choice(ctx.sids)
        cur_pos = current[sid]
        candidates = sorted(
            (p for p in ctx.domains[sid] if p != cur_pos and ctx.quick_conflicts(current, sid, p) == 0),
            key=lambda p: ctx.position_cost(sid, p),
        )[:4]
        improved = False
        for pos in candidates:
            trial = dict(current)
            trial[sid] = pos
            res = evaluator.get_meta(trial, "greedy")
            if res is None:
                continue
            found[_signature(trial)] = res[0]
            if res[1]["weighted_score"] < evaluator.get_meta(current, "greedy")[1]["weighted_score"] - 1e-9:
                current = trial
                improved = True
                break
        if not improved and rng.random() < 0.4:
            other = rng.choice(ctx.sids)
            trial = dict(current)
            trial[sid], trial[other] = current[other], current[sid]
            res = evaluator.get_meta(trial, "greedy")
            if res is not None:
                found[_signature(trial)] = res[0]
                current = trial
    scored = sorted(found.values(), key=lambda s: s.meta["weighted_score"])
    return scored[:3]


def _random_baseline(
    ctx: _Context,
    evaluator: _Evaluator,
    deadline: float,
    seed: int,
    rng: random.Random,
    budget: int,
) -> list[Schedule]:
    """Asignación aleatoria reparada hasta agotar el presupuesto."""
    start_budget = evaluator.evaluations + max(1, budget)
    evaluator.budget = start_budget
    found: dict[tuple, Schedule] = {}
    attempt = 0
    while time.monotonic() < deadline and evaluator.evaluations < start_budget and attempt < 12:
        attempt += 1
        random_assign = {sid: rng.choice(ctx.domains[sid]) for sid in ctx.sids}
        share = 0.80 if attempt <= 2 else 0.35
        slice_deadline = min(
            deadline, time.monotonic() + share * max(0.2, deadline - time.monotonic())
        )
        repaired = _cpsat_repair(
            ctx, random_assign, slice_deadline, seed + attempt, rng
        )
        if repaired is None:
            repaired = _fallback_assignment(ctx, evaluator, rng, "random")
        if repaired is None:
            break
        res = evaluator.get_meta(repaired, "aleatorio_reparado")
        if res is not None:
            found[_signature(repaired)] = res[0]
    scored = sorted(found.values(), key=lambda s: s.meta["weighted_score"])
    return scored[:3]


def _spacing(vectors: list[list[float]]) -> float:
    if len(vectors) < 2:
        return 0.0
    arr = np.asarray(vectors, dtype=float)
    dists = []
    for i in range(len(arr)):
        others = np.delete(arr, i, axis=0)
        dists.append(float(np.min(np.linalg.norm(others - arr[i], axis=1))))
    return float(np.std(dists))


def optimize(
    instance: SchoolInstance,
    forecast=None,
    weights: dict[str, float] | None = None,
    seed: int = 42,
    time_limit: float = 25.0,
    pop_size: int = 40,
    generations: int = 35,
    perfil: dict | PerfilReglas | None = None,
) -> OptimizationResult:
    """Runs hybrid CP-SAT → LNS → NSGA-III/SMS-EMOA → Pareto front.

    Con ``perfil`` válido, el perfil gobierna todo el flujo (dominios, modelos
    CP-SAT, reparaciones y auditoría) y cada solución devuelta se verifica con
    ``validate(..., perfil=perfil)`` → 0 violaciones activas.
    """
    perfil_activo = _normalizar_perfil(perfil)
    started = time.monotonic()
    deadline = started + max(0.5, float(time_limit) - 0.5)
    rng = random.Random(seed)
    try:
        ctx = _Context(instance, forecast, perfil=perfil)
    except _EmptyDomainError as exc:
        logger.warning("Optimización abortada por dominios vacíos: %s", exc)
        return OptimizationResult(
            front=[],
            baselines={"greedy": [], "aleatorio_reparado": []},
            metrics={
                "reason": f"dominios_vacios: {exc}",
                "evaluations": 0,
                "front_size": 0,
                "hv_2d": 0.0,
                "hv_objectives": list(HV_OBJECTIVE_NAMES),
                "spacing": 0.0,
                "feasible_rate": 0.0,
                "cpsat_status": "INFEASIBLE_DOMAINS",
                "lns_improvements": 0,
                "moea_improvements": 0,
                "runtime_s": round(time.monotonic() - started, 3),
                "violations_best": None,
            },
            runtime_s=round(time.monotonic() - started, 3),
            validated=False,
        )
    evaluator = _Evaluator(ctx, weights)
    cuts: list[frozenset] = []

    cpsat_budget = min(deadline - started, max(1.0, min(0.7 * float(time_limit), 20.0)))
    cpsat_schedule = build_cpsat_feasible(instance, forecast, seed, cpsat_budget, perfil=perfil)
    cpsat_status = "NONE"
    seed_assign = None
    if cpsat_schedule is not None:
        seed_assign = ctx.assignment_from_schedule(cpsat_schedule)
        res = evaluator.get_meta(seed_assign, "cpsat", already_valid=True)
        cpsat_status = "FEASIBLE" if res is not None else "REJECTED"
    else:
        cpsat_status = "INFEASIBLE"

    if seed_assign is None and instance.baseline:
        cpsat_status = "BASELINE_REPAIR"
        repaired = _cpsat_repair(
            ctx, ctx.assignment_from_schedule(
                Schedule(instance.id, dict(instance.baseline))
            ),
            min(deadline, time.monotonic() + max(1.0, 0.2 * float(time_limit))),
            seed,
            rng,
        )
        if repaired is not None:
            seed_assign = repaired
            evaluator.get_meta(repaired, "baseline_repair", already_valid=True)

    if seed_assign is None:
        return OptimizationResult(
            front=[],
            baselines={"greedy": [], "aleatorio_reparado": []},
            metrics={
                "reason": "sin_semilla_factible",
                "evaluations": evaluator.evaluations,
                "front_size": 0,
                "hv_2d": 0.0,
                "hv_objectives": list(HV_OBJECTIVE_NAMES),
                "spacing": 0.0,
                "feasible_rate": 0.0,
                "cpsat_status": cpsat_status,
                "lns_improvements": 0,
                "moea_improvements": 0,
                "runtime_s": round(time.monotonic() - started, 3),
                "violations_best": None,
            },
            runtime_s=round(time.monotonic() - started, 3),
            validated=False,
        )

    diverse_genes = [_assignment_to_genes(ctx, seed_assign)]
    for profile in ("preferences", "efficiency", "compact"):
        if time.monotonic() >= deadline - 0.5 * float(time_limit):
            break
        remaining = deadline - time.monotonic()
        model, x = _build_model(ctx, cuts=cuts, profile=profile)
        solved, _status = _solve_model(model, x, min(0.6, remaining * 0.15), seed + 101)
        if solved is None:
            continue
        res = evaluator.get_meta(solved, f"cpsat_{profile}")
        if res is not None:
            diverse_genes.append(_assignment_to_genes(ctx, solved))

    lns_deadline = min(deadline, max(time.monotonic() + 0.4, started + 0.55 * float(time_limit)))
    _, lns_improvements = _run_lns(ctx, evaluator, seed_assign, lns_deadline, seed, rng, cuts)

    moea_deadline = min(deadline, max(time.monotonic() + 0.4, started + 0.68 * float(time_limit)))
    moea_improvements = _run_moea(
        ctx, evaluator, diverse_genes, seed_assign, moea_deadline,
        seed, pop_size, generations, rng,
    )

    main_evaluations = max(1, evaluator.evaluations)
    evaluator.budget = None
    baseline_deadline = deadline
    greedy_deadline = min(baseline_deadline, time.monotonic() + 0.46 * (baseline_deadline - time.monotonic()))
    greedy = _greedy_baseline(ctx, evaluator, greedy_deadline, seed, rng, main_evaluations)
    rand_repaired = _random_baseline(ctx, evaluator, baseline_deadline, seed + 7, rng, main_evaluations)
    baselines = {"greedy": greedy, "aleatorio_reparado": rand_repaired}

    keys = list(evaluator.cache.keys())
    vectors = [evaluator.cache[k]["objective_vector"] for k in keys]
    front_keys = pareto_front(vectors, keys)
    front = sorted(
        (evaluator.archive[k] for k in front_keys),
        key=lambda s: s.meta["weighted_score"],
    )

    # Verificación final explícita de toda solución devuelta bajo el perfil activo.
    def _auditado(schedule: Schedule) -> bool:
        return validate(instance, schedule, forecast=forecast, perfil=perfil).valid

    front = [s for s in front if _auditado(s)]
    baselines = {
        nombre: [s for s in lista if _auditado(s)]
        for nombre, lista in baselines.items()
    }
    greedy, rand_repaired = baselines["greedy"], baselines["aleatorio_reparado"]

    front_vectors = [s.meta["objective_vector"] for s in front]
    i_pair, j_pair = HV_OBJECTIVE_INDICES
    hv = hypervolume_2d([(v[i_pair], v[j_pair]) for v in front_vectors])
    spacing = _spacing(front_vectors)
    feasible_rate = evaluator.valid_evaluations / max(1, evaluator.evaluations)
    best_report = validate(instance, front[0], forecast=forecast, perfil=perfil) if front else None
    metrics = {
        "evaluations": int(evaluator.evaluations),
        "front_size": len(front),
        "hv_2d": float(hv),
        "hv_objectives": [OBJECTIVE_NAMES[i_pair], OBJECTIVE_NAMES[j_pair]],
        "spacing": float(spacing),
        "feasible_rate": float(feasible_rate),
        "cpsat_status": cpsat_status,
        "lns_improvements": int(lns_improvements),
        "moea_improvements": int(moea_improvements),
        "runtime_s": round(time.monotonic() - started, 3),
        "violations_best": len(best_report.violations) if best_report is not None else None,
        "hard_rules_checked": len(HARD_RULES) - (
            len(perfil_activo.reglas_despachadas) if perfil_activo else 0
        ),
    }
    validated = bool(front) and all(
        _auditado(s) for s in front + greedy + rand_repaired
    )
    return OptimizationResult(
        front=front,
        baselines=baselines,
        metrics=metrics,
        runtime_s=round(time.monotonic() - started, 3),
        validated=validated,
    )
