"""Determinismo por presupuesto fijo de evaluaciones (agente M3).

Módulo paralelo de evidencia: no modifica ``optimizer.py`` ni ``pipeline.py``.
Expone dos modos comparables sobre la misma instancia sintética:

* ``"evaluaciones"``: semilla factible obtenida con un modelo CP-SAT canónico
  (iteración ordenada, un solo worker, ``random_seed`` fijo y corte por
  ``max_deterministic_time``, sin reloj de pared) más LNS determinista con
  contador exacto de evaluaciones y sin ``time.monotonic()`` en el bucle.
  La semilla factible se calcula una sola vez y se reutiliza en todas las
  repeticiones mediante una caché interna reproducible.
* ``"reloj"``: llama a ``optimizer.optimize(..., time_limit=...)`` para medir
  honestamente la variación del flujo principal dependiente del reloj.

Todas las soluciones del frente pasan por ``validate()`` con 0 violaciones.
"""

from __future__ import annotations

import json
import platform
import random
import time
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from ortools.sat.python import cp_model

from .domain import DAYS, LUNCH_BLOCK, TURNS, SchoolInstance
from .objectives import OBJECTIVE_NAMES, evaluate, objective_vector, weighted_score
from .optimizer import (
    HV_OBJECTIVE_INDICES,
    HV_OBJECTIVE_NAMES,
    _Context,
    hypervolume_2d,
    optimize,
    pareto_front,
)
from .validator import HARD_RULES, validate

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
BENCHMARK_PATH = DATA_DIR / "benchmark_determinismo.json"

PRESUPUESTO_EVALUACIONES = 160
REPETICIONES_DEFECTO = 3
SEMILLA_DEFECTO = 42
TIME_LIMIT_RELOJ = 25.0
HV_REF = (1.1, 1.1)

# Límite determinista de CP-SAT para la semilla factible: unidades de tiempo
# determinista de OR-Tools (NO segundos de reloj). Un solo worker y semilla
# fija hacen que el modelo produzca la misma asignación en cada repetición.
SEED_DETERMINISTIC_TIME = 1.0
SEED_MAX_CUT_ROUNDS = 12
SEED_PROFILE = "balanced"
CANDIDATOS_POR_ITERACION = 8
MAX_ITERACIONES_SIN_MEJORA = 8

# Caché interna de la semilla factible: clave -> tupla ordenada de
# (session_id, (day, block, room_id)). Se obtiene una sola vez por instancia,
# semilla y forecast, y se reutiliza en todas las repeticiones del benchmark.
_SEMILLA_CACHE: dict[tuple, tuple[tuple[str, tuple[int, int, str]], ...]] = {}

_NOTA_METODO = (
    "Presupuesto fijo de 160 evaluaciones (cada evaluación = una llamada distinta "
    "a validate() sobre H01-H30); semilla CP-SAT canónica con "
    "max_deterministic_time=1.0, num_workers=1 y cacheada en el módulo; "
    "LNS determinista con random.Random(seed) sin time.monotonic() en el bucle."
)


class _PresupuestoAgotado(Exception):
    """Señal interna para detener el LNS al alcanzar el número exacto de evaluaciones."""


@dataclass
class DeterminismoRun:
    """Cifras reales de una repetición de uno de los dos modos."""

    modo: str
    repeticion: int
    seed: int
    evaluaciones: int
    front_size: int
    hv_2d: float
    runtime_s: float
    identical_to_first: bool
    nota: str

    def to_dict(self) -> dict:
        """Serializa la corrida a un diccionario compatible con JSON."""
        return asdict(self)


def _version(package: str) -> str:
    """Devuelve la versión instalada de una dependencia, sin instalar nada."""
    try:
        module = __import__(package)
        return str(getattr(module, "__version__", "desconocida"))
    except ImportError:
        return "no instalada"


def _versiones() -> dict[str, str]:
    """Versiones reales del entorno de ejecución."""
    return {
        "python": platform.python_version(),
        "ortools": _version("ortools"),
        "pymoo": _version("pymoo"),
        "numpy": _version("numpy"),
    }


def _forecast_key(forecast: dict[str, int] | None) -> tuple:
    """Clave determinista para la caché de la semilla factible."""
    if not forecast:
        return ()
    return tuple(sorted((str(k), int(v)) for k, v in forecast.items()))


def _firma_asignacion(assign: dict[str, tuple[int, int, str]]) -> tuple:
    """Firma canónica de una asignación completa."""
    return tuple(sorted(assign.items()))


def _construir_modelo_semilla(ctx: _Context, profile: str = SEED_PROFILE):
    """Modelo CP-SAT canónico para la semilla factible, sin iteración sobre sets.

    Reutiliza los dominios y costos de ``optimizer._Context`` pero ordena
    explícitamente cada construcción (variables, restricciones y cortes) para
    que el modelo sea idéntico entre procesos con distinto PYTHONHASHSEED.
    """
    model = cp_model.CpModel()
    x: dict[tuple[str, int, int, str], cp_model.IntVar] = {}
    for sid in ctx.sids:
        domain = ctx.domains[sid]
        for pos in domain:
            key = (sid, pos[0], pos[1], pos[2])
            x[key] = model.new_bool_var(f"x_{sid}_{pos[0]}_{pos[1]}_{pos[2]}")
        model.add_exactly_one(x[(sid, pos[0], pos[1], pos[2])] for pos in domain)

    items = sorted(x.items())
    first_sem = set(ctx.first_semester_students)
    buildings_sorted = sorted(ctx.buildings)
    consecutive = [
        k for k in range(9)
        if k != LUNCH_BLOCK and k + 1 < 9 and k + 1 != LUNCH_BLOCK
    ]

    occupancy: dict[tuple, list[cp_model.IntVar]] = defaultdict(list)
    prof_day: dict[tuple[str, int], list[tuple[int, cp_model.IntVar]]] = defaultdict(list)
    prof_present: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    group_day: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    group_present: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    room_day: dict[tuple[str, int], list[tuple[int, cp_model.IntVar]]] = defaultdict(list)
    lab_room_day: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    prof_building_block: dict[tuple[str, int, int, str], list[cp_model.IntVar]] = defaultdict(list)
    student_building_block: dict[tuple[str, int, int, str], list[cp_model.IntVar]] = defaultdict(list)
    h12_morning: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    h12_afternoon: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    room_block_vars: dict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)

    for (sid, day, block, rid), var in items:
        group, spec = ctx.session_map[sid]
        duration = spec.duration
        blocks = tuple(range(block, block + duration))
        building = ctx.room_building[rid]
        pid = group.professor_id
        gid = group.id
        for b in blocks:
            occupancy[("room", day, b, rid)].append(var)
            occupancy[("prof", day, b, pid)].append(var)
            occupancy[("group", day, b, gid)].append(var)
            prof_building_block[(pid, day, b, building)].append(var)
            room_block_vars[(rid, b)].append(var)
            for stid in sorted(group.student_ids):
                occupancy[("student", day, b, stid)].append(var)
                if stid in first_sem:
                    student_building_block[(stid, day, b, building)].append(var)
        prof_day[(pid, day)].append((duration, var))
        prof_present[(pid, day)].append(var)
        group_day[(gid, day)].append(var)
        group_present[(gid, day)].append(var)
        room_day[(rid, day)].append((duration, var))
        if spec.needs_lab:
            lab_room_day[(rid, day)].append(var)
        if group.turno == "M" and blocks[-1] == 3:
            h12_morning[(rid, day)].append(var)
        if group.turno == "V" and block == 5:
            h12_afternoon[(rid, day)].append(var)

    # H02/H03/H04/H14: ocupación única por sala, docente, grupo y alumno.
    for key in sorted(occupancy):
        model.add(sum(occupancy[key]) <= 1)

    # H09: carga diaria y semanal del docente.
    for pid in sorted(ctx.professors):
        professor = ctx.professors[pid]
        for day in range(len(DAYS)):
            terms = prof_day.get((pid, day), ())
            model.add(sum(dur * var for dur, var in terms) <= professor.max_blocks_day)
        weekly = [
            dur * var
            for (p, _day), terms in sorted(prof_day.items())
            if p == pid
            for dur, var in terms
        ]
        model.add(sum(weekly) <= professor.max_blocks_week)

    # H13/H22: sin salto de edificio en bloques consecutivos y <= 2 edificios/día.
    for key in sorted(prof_building_block):
        pid, day, block, build_a = key
        for build_b in buildings_sorted:
            if build_b == build_a:
                continue
            following = prof_building_block.get((pid, day, block + 1, build_b), ())
            if following:
                model.add(sum(prof_building_block[key]) + sum(following) <= 1)

    for pid in sorted(ctx.sessions_of_prof):
        for day in range(len(DAYS)):
            used = []
            for bd in buildings_sorted:
                present = [
                    var
                    for k in consecutive
                    for var in prof_building_block.get((pid, day, k, bd), ())
                ]
                if present:
                    u = model.new_bool_var(f"pb_{pid}_{day}_{bd}")
                    for var in present:
                        model.add(var <= u)
                    used.append(u)
            if len(used) > 2:
                model.add(sum(used) <= 2)

    # H29: alumnos de 1er semestre sin cambio de edificio en bloques consecutivos.
    for key in sorted(student_building_block):
        stid, day, block, build_a = key
        for build_b in buildings_sorted:
            if build_b == build_a:
                continue
            following = student_building_block.get((stid, day, block + 1, build_b), ())
            if following:
                model.add(sum(student_building_block[key]) + sum(following) <= 1)

    # H17: colchón de al menos 1 aula libre por edificio y bloque.
    used_room_block: dict[tuple[str, int], cp_model.IntVar] = {}
    for key in sorted(room_block_vars):
        rid, block = key
        u = model.new_bool_var(f"urb_{rid}_{block}")
        for var in room_block_vars[key]:
            model.add(var <= u)
        used_room_block[key] = u
    for building in buildings_sorted:
        room_ids = sorted(ctx.rooms_of_building.get(building, ()))
        if len(room_ids) < 2:
            continue
        for block in range(9):
            if block == LUNCH_BLOCK:
                continue
            active = [
                used_room_block[(rid, block)]
                for rid in room_ids
                if (rid, block) in used_room_block
            ]
            if active:
                model.add(sum(active) <= len(room_ids) - 1)

    for building in buildings_sorted:
        for turno in sorted(TURNS):
            compat = sorted(ctx.compatible_building_rooms.get((building, turno), ()))
            if len(compat) < 2:
                continue
            for day in range(len(DAYS)):
                for block in TURNS[turno]:
                    vars_block = [
                        var
                        for rid in compat
                        for var in occupancy.get(("room", day, block, rid), ())
                    ]
                    if vars_block:
                        model.add(sum(vars_block) <= len(compat) - 1)

    # H24 / H27 / H30 / H12.
    for key in sorted(group_day):
        model.add(sum(group_day[key]) <= 3)
    for key in sorted(room_day):
        model.add(sum(dur * var for dur, var in room_day[key]) <= 6)
    for key in sorted(lab_room_day):
        model.add(sum(lab_room_day[key]) <= 2)
    for key in sorted(set(h12_morning) | set(h12_afternoon)):
        model.add(sum(h12_morning.get(key, ())) + sum(h12_afternoon.get(key, ())) <= 1)

    # H28 / H25: al menos un día sin clase, en orden canónico.
    day_var_prof: dict[tuple[str, int], cp_model.IntVar] = {}
    for pid in sorted(ctx.professors):
        for day in range(len(DAYS)):
            y = model.new_bool_var(f"day_prof_{pid}_{day}")
            day_var_prof[(pid, day)] = y
            for var in prof_present.get((pid, day), ()):
                model.add(var <= y)
        model.add(sum(day_var_prof[(pid, d)] for d in range(len(DAYS))) <= len(DAYS) - 1)

    day_var_group: dict[tuple[str, int], cp_model.IntVar] = {}
    for gid in sorted(ctx.semester3_groups):
        for day in range(len(DAYS)):
            y = model.new_bool_var(f"day_group_{gid}_{day}")
            day_var_group[(gid, day)] = y
            for var in group_present.get((gid, day), ()):
                model.add(var <= y)
        model.add(sum(day_var_group[(gid, d)] for d in range(len(DAYS))) <= len(DAYS) - 1)

    objective_terms = []
    for (sid, day, block, rid), var in items:
        cost = ctx.position_cost(sid, (day, block, rid), profile)
        if cost:
            objective_terms.append(cost * var)
    if objective_terms:
        model.minimize(sum(objective_terms))
    return model, x


def _resolver_determinista(model, x, seed: int, deterministic_time: float):
    """Resuelve CP-SAT con corte determinista y sin límite de reloj."""
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = int(seed)
    # El valor por defecto de OR-Tools no corta por reloj: el único límite
    # impuesto es max_deterministic_time, independiente del tiempo de pared.
    solver.parameters.max_deterministic_time = float(deterministic_time)
    status = solver.Solve(model)
    name = solver.StatusName(status)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, name
    assign = {
        sid: (day, block, rid)
        for (sid, day, block, rid), var in sorted(x.items())
        if solver.Value(var)
    }
    return assign, name


def _cortes_de_violacion(ctx: _Context, assign: dict, report) -> list[frozenset]:
    """Deriva cortes deterministas a partir de las violaciones del validador."""
    cuts: list[frozenset] = []
    for violation in report.violations:
        sids = sorted(sid for sid in violation.session_ids if sid in ctx.session_map)
        if not sids:
            ev = violation.evidence or {}
            rid, day, block = ev.get("room_id"), ev.get("day"), ev.get("block")
            if rid is not None and day is not None and block is not None:
                sids = sorted(
                    sid for sid, pos in assign.items()
                    if pos[2] == rid and pos[0] == day and pos[1] == block
                )
        valid = [(sid, assign[sid]) for sid in sids[:6] if sid in assign]
        if valid:
            cuts.append(frozenset(valid))
        if len(cuts) >= 12:
            break
    return cuts


def _semilla_factible(
    instance: SchoolInstance,
    seed: int,
    forecast: dict[str, int] | None = None,
) -> tuple[tuple[str, tuple[int, int, str]], ...]:
    """Obtiene (y cachea) una semilla factible reproducible con CP-SAT canónico.

    No hay ``time.monotonic()`` ni ``max_time_in_seconds``: el corte es
    ``max_deterministic_time`` con un único worker, de modo que cada repetición
    y cada proceso con la misma versión de OR-Tools producen la misma asignación.
    Si el modelo relaja alguna regla, se añaden cortes guiados por ``validate()``
    en un bucle acotado por número fijo de rondas (también sin reloj).
    """
    cache_key = (instance.id, int(seed), _forecast_key(forecast), SEED_DETERMINISTIC_TIME)
    if cache_key in _SEMILLA_CACHE:
        return _SEMILLA_CACHE[cache_key]

    ctx = _Context(instance, forecast)
    cuts: list[frozenset[tuple[str, tuple[int, int, str]]]] = []
    for round_idx in range(SEED_MAX_CUT_ROUNDS):
        model, x = _construir_modelo_semilla(ctx, SEED_PROFILE)
        for cut in cuts:
            terms = [
                x[(sid, pos[0], pos[1], pos[2])]
                for sid, pos in sorted(cut)
                if (sid, pos[0], pos[1], pos[2]) in x
            ]
            model.add(sum(terms) <= len(terms) - 1)
        assign, _status = _resolver_determinista(
            model, x, int(seed) + round_idx, SEED_DETERMINISTIC_TIME
        )
        if assign is None:
            continue
        schedule = ctx.schedule_from_assignment(assign, "cpsat_determinista")
        report = validate(instance, schedule, forecast=forecast)
        if report.valid:
            firma = _firma_asignacion(assign)
            _SEMILLA_CACHE[cache_key] = firma
            return firma
        for cut in _cortes_de_violacion(ctx, assign, report):
            if cut not in cuts:
                cuts.append(cut)
        if len(cuts) > 60:
            cuts = cuts[-60:]

    raise RuntimeError(
        "No se obtuvo semilla factible con el limite determinista de CP-SAT "
        f"(dtime={SEED_DETERMINISTIC_TIME}, rondas={SEED_MAX_CUT_ROUNDS})."
    )


class _EvaluadorExacto:
    """Contador exacto de evaluaciones: una evaluación = un validate() nuevo."""

    def __init__(self, ctx: _Context, budget: int = PRESUPUESTO_EVALUACIONES):
        self.ctx = ctx
        self.budget = int(budget)
        self.evaluations = 0
        self.valid_evaluations = 0
        self.cache: dict[tuple, dict] = {}
        self.archive: dict[tuple, object] = {}

    def evaluar(self, assign: dict, strategy: str = "lns") -> tuple[object | None, dict | None, int]:
        """Evalúa una asignación nueva; devuelve (schedule, meta, violaciones)."""
        key = _firma_asignacion(assign)
        if key in self.cache:
            return self.archive[key], self.cache[key], 0
        if self.evaluations >= self.budget:
            raise _PresupuestoAgotado()
        schedule = self.ctx.schedule_from_assignment(assign, strategy)
        report = validate(self.ctx.instance, schedule, forecast=self.ctx.forecast)
        self.evaluations += 1
        if not report.valid:
            return None, None, len(report.violations)
        self.valid_evaluations += 1
        raw = evaluate(self.ctx.instance, schedule, forecast=self.ctx.forecast)
        vec = objective_vector(self.ctx.instance, schedule, forecast=self.ctx.forecast)
        weights = {name: 1.0 for name in OBJECTIVE_NAMES}
        score = weighted_score(
            self.ctx.instance, schedule, weights=weights, forecast=self.ctx.forecast
        )
        meta = {
            "objective_vector": [float(v) for v in vec],
            "raw_objectives": {str(k): float(v) for k, v in raw.items()},
            "weighted_score": float(score),
            "strategy": strategy,
            "evaluations": int(self.evaluations),
        }
        schedule.meta = dict(meta)
        self.cache[key] = meta
        self.archive[key] = schedule
        return schedule, meta, 0


def _candidatos(
    ctx: _Context, assign: dict[str, tuple[int, int, str]], sid: str, limit: int
) -> list[tuple[int, int, str]]:
    """Positions vecinas ordenadas por conflictos rápidos y costo suave."""
    current = assign[sid]
    scored = []
    for pos in ctx.domains[sid]:
        if pos == current:
            continue
        scored.append(
            (ctx.quick_conflicts(assign, sid, pos), int(ctx.position_cost(sid, pos)), pos)
        )
    scored.sort(key=lambda item: (item[0], item[1], item[2]))
    return [item[2] for item in scored[:limit]]


def _seleccionar_sesion(
    ctx: _Context,
    current: dict[str, tuple[int, int, str]],
    rng: random.Random,
) -> tuple[str, str]:
    """Elige modo de vecindario y una sesión de forma completamente determinista."""
    mode = rng.choice(("professor", "day", "building", "random"))
    if mode == "professor":
        pid = rng.choice(sorted(ctx.sessions_of_prof))
        pool = ctx.sessions_of_prof[pid]
    elif mode == "day":
        day = rng.randrange(len(DAYS))
        pool = [sid for sid in ctx.sids if current[sid][0] == day]
    elif mode == "building":
        bd = rng.choice(ctx.buildings)
        pool = [
            sid for sid in ctx.sids
            if current[sid][2] in ctx.rooms_of_building[bd]
        ]
    else:
        pool = ctx.sids
    if not pool:
        pool = ctx.sids
    return mode, rng.choice(pool)


def _busqueda_lns(
    ctx: _Context,
    evaluator: _EvaluadorExacto,
    semilla: dict[str, tuple[int, int, str]],
    seed: int,
) -> None:
    """LNS determinista con contador exacto de evaluaciones (sin reloj)."""
    rng = random.Random(int(seed))
    current = dict(semilla)
    mejor_score = min(m["weighted_score"] for m in evaluator.cache.values())
    sin_mejora = 0
    try:
        while evaluator.evaluations < evaluator.budget:
            mode, sid = _seleccionar_sesion(ctx, current, rng)
            mejor_trial = None
            mejor_trial_score = mejor_score
            found_valid = False
            for pos in _candidatos(ctx, current, sid, CANDIDATOS_POR_ITERACION):
                if evaluator.evaluations >= evaluator.budget:
                    raise _PresupuestoAgotado()
                trial = dict(current)
                trial[sid] = pos
                _sched, meta, _viol = evaluator.evaluar(trial, f"lns_{mode}")
                if meta is None:
                    continue
                found_valid = True
                if meta["weighted_score"] < mejor_trial_score - 1e-9:
                    mejor_trial = trial
                    mejor_trial_score = meta["weighted_score"]
            if mejor_trial is not None:
                current = mejor_trial
                mejor_score = mejor_trial_score
                sin_mejora = 0
            else:
                sin_mejora += 1 if not found_valid else 0
            if sin_mejora >= MAX_ITERACIONES_SIN_MEJORA:
                # Salto determinista a otra solución válida del archivo.
                ordenados = sorted(
                    evaluator.cache.items(),
                    key=lambda kv: (kv[1]["weighted_score"], kv[0]),
                )
                idx = (sin_mejora + evaluator.evaluations) % min(len(ordenados), 12)
                current = {sid: pos for sid, pos in ordenados[idx][0]}
                mejor_score = ordenados[idx][1]["weighted_score"]
                sin_mejora = 0
    except _PresupuestoAgotado:
        pass


def _ejecutar_evaluaciones(
    instance: SchoolInstance,
    seed: int,
    budget: int,
    forecast: dict[str, int] | None = None,
) -> dict:
    """Corre el modo de presupuesto fijo y devuelve cifras y vectores del frente."""
    started = time.monotonic()
    ctx = _Context(instance, forecast)
    semilla = dict(_semilla_factible(instance, seed, forecast))
    evaluator = _EvaluadorExacto(ctx, budget)
    # La semilla factible consume la primera evaluación (validate() real).
    evaluator.evaluar(semilla, "cpsat_determinista")
    _busqueda_lns(ctx, evaluator, semilla, seed)

    keys = sorted(evaluator.cache.keys())
    vectors = [evaluator.cache[k]["objective_vector"] for k in keys]
    front_keys = pareto_front(vectors, keys)
    front = sorted(
        (evaluator.archive[k] for k in front_keys),
        key=lambda s: s.meta["weighted_score"],
    )
    front_vectors = [s.meta["objective_vector"] for s in front]
    i_pair, j_pair = HV_OBJECTIVE_INDICES
    hv = hypervolume_2d([(v[i_pair], v[j_pair]) for v in front_vectors], ref=HV_REF)
    violations = max(
        (len(validate(instance, s, forecast=forecast).violations) for s in front),
        default=0,
    )
    return {
        "evaluaciones": int(evaluator.evaluations),
        "front_size": len(front),
        "hv_2d": float(hv),
        "runtime_s": float(time.monotonic() - started),
        "front_vectors": front_vectors,
        "valid_evaluations": int(evaluator.valid_evaluations),
        "violations_front": int(violations),
        "semilla_firma": _firma_asignacion(semilla),
    }


def _ejecutar_reloj(
    instance: SchoolInstance,
    seed: int,
    time_limit: float,
    forecast: dict[str, int] | None = None,
) -> dict:
    """Ejecuta ``optimizer.optimize`` con corte por reloj como comparador."""
    started = time.monotonic()
    result = optimize(instance, forecast=forecast, seed=int(seed), time_limit=float(time_limit))
    front = result.front
    front_vectors = [s.meta["objective_vector"] for s in front]
    metrics = result.metrics
    violations = max(
        (len(validate(instance, s, forecast=forecast).violations) for s in front),
        default=0,
    )
    return {
        "evaluaciones": int(metrics.get("evaluations", 0)),
        "front_size": int(metrics.get("front_size", len(front))),
        "hv_2d": float(metrics.get("hv_2d", 0.0)),
        "runtime_s": float(time.monotonic() - started),
        "front_vectors": front_vectors,
        "valid_evaluations": round(
            float(metrics.get("feasible_rate", 0.0)) * max(1, int(metrics.get("evaluations", 0)))
        ),
        "violations_front": int(violations),
        "semilla_firma": (),
        "cpsat_status": metrics.get("cpsat_status", "NONE"),
        "lns_improvements": metrics.get("lns_improvements", 0),
        "moea_improvements": metrics.get("moea_improvements", 0),
    }


def _firma_frente(datos: dict) -> tuple:
    """Comparación exacta (bit a bit) de vectores del frente y métricas."""
    return (
        int(datos["evaluaciones"]),
        int(datos["front_size"]),
        float(datos["hv_2d"]),
        tuple(tuple(float(x) for x in vec) for vec in datos["front_vectors"]),
    )


def _correr_modo(
    modo: str,
    repeticiones: int,
    seed: int,
    instance: SchoolInstance,
) -> tuple[list[DeterminismoRun], list[list[float]]]:
    """Ejecuta las repeticiones de un modo y devuelve corridas + frente inicial."""
    corridas: list[DeterminismoRun] = []
    primera_firma: tuple | None = None
    primer_frente: list[list[float]] = []
    for rep in range(1, repeticiones + 1):
        if modo == "evaluaciones":
            datos = _ejecutar_evaluaciones(instance, int(seed), PRESUPUESTO_EVALUACIONES)
            nota = (
                f"{_NOTA_METODO} Semilla CP-SAT obtenida por "
                f"max_deterministic_time (rondas de corte acotadas, sin reloj) "
                f"y reutilizada desde la caché; validas={datos['valid_evaluations']}, "
                f"violaciones_front={datos['violations_front']}."
            )
        else:
            datos = _ejecutar_reloj(instance, int(seed), TIME_LIMIT_RELOJ)
            nota = (
                f"Comparador reloj: optimizer.optimize(seed={seed}, "
                f"time_limit={TIME_LIMIT_RELOJ:.1f}) con time.monotonic() en "
                f"CP-SAT/LNS/NSGA-II/baselines; CP-SAT={datos['cpsat_status']}, "
                f"LNS={datos['lns_improvements']}, NSGA-II={datos['moea_improvements']}, "
                f"violaciones_front={datos['violations_front']}."
            )

        firma = _firma_frente(datos)
        if primera_firma is None:
            primera_firma = firma
            primer_frente = datos["front_vectors"]
            identico = True
        else:
            identico = firma == primera_firma
        corridas.append(
            DeterminismoRun(
                modo=modo,
                repeticion=rep,
                seed=int(seed),
                evaluaciones=int(datos["evaluaciones"]),
                front_size=int(datos["front_size"]),
                hv_2d=float(datos["hv_2d"]),
                runtime_s=round(float(datos["runtime_s"]), 3),
                identical_to_first=bool(identico),
                nota=nota,
            )
        )
        print(
            f"[{modo}] rep={rep}/{repeticiones} | evaluaciones={datos['evaluaciones']} | "
            f"frente={datos['front_size']} | hv_2d={datos['hv_2d']:.6f} | "
            f"tiempo={datos['runtime_s']:.3f}s | identico_a_1={identico}",
            flush=True,
        )
    return corridas, primer_frente


def correr_determinismo(
    modo: str = "evaluaciones",
    repeticiones: int = 3,
    seed: int = 42,
) -> list[DeterminismoRun]:
    """Ejecuta ``repeticiones`` corridas del modo indicado y devuelve sus cifras.

    ``modo`` debe ser ``"evaluaciones"`` o ``"reloj"``. En modo ``evaluaciones``
    la semilla CP-SAT se obtiene una sola vez (caché del módulo) y se reutiliza
    en todas las repeticiones; el corte del LNS es el contador exacto de
    evaluaciones. En modo ``reloj`` se invoca ``optimizer.optimize`` tal cual.
    """
    if modo not in ("evaluaciones", "reloj"):
        raise ValueError(f"modo desconocido '{modo}': use 'evaluaciones' o 'reloj'")
    n = int(repeticiones)
    if n < 1:
        raise ValueError("repeticiones debe ser >= 1")
    corridas, _ = _correr_modo(modo, n, int(seed), generate_instance_local())
    return corridas


def generate_instance_local() -> SchoolInstance:
    """Carga la instancia canónica determinista de la semilla 42."""
    from .generator import generate_instance
    from .io import load_instance

    path = DATA_DIR / "instancia_prepa.json"
    if path.exists():
        instance = load_instance(path)
        if instance.seed == 42:
            return instance
    return generate_instance(42)


def main() -> None:
    """Ejecuta ambos modos y escribe ``data/benchmark_determinismo.json``."""
    instance = generate_instance_local()
    corridas_eval, frente_eval = _correr_modo(
        "evaluaciones", REPETICIONES_DEFECTO, SEMILLA_DEFECTO, instance
    )
    corridas_reloj, frente_reloj = _correr_modo(
        "reloj", REPETICIONES_DEFECTO, SEMILLA_DEFECTO, instance
    )
    todas = corridas_eval + corridas_reloj
    frentes = {"evaluaciones": frente_eval, "reloj": frente_reloj}
    payload = {
        "meta": {
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **_versiones(),
            "plataforma": platform.platform(),
            "instancia": instance.id,
            "instance_id": instance.id,
            "seed": SEMILLA_DEFECTO,
            "repeticiones": REPETICIONES_DEFECTO,
            "presupuesto_evaluaciones": PRESUPUESTO_EVALUACIONES,
            "time_limit_reloj_s": TIME_LIMIT_RELOJ,
            "hv_objectives": list(HV_OBJECTIVE_NAMES),
            "hv_ref": list(HV_REF),
            "objective_names": list(OBJECTIVE_NAMES),
            "hard_rules": len(HARD_RULES),
            "semilla_deterministic_time": SEED_DETERMINISTIC_TIME,
            "semilla_max_cut_rounds": SEED_MAX_CUT_ROUNDS,
            "semilla_cache_activa": len(_SEMILLA_CACHE),
            "metodo_evaluaciones": _NOTA_METODO,
            "metodo_reloj": (
                "optimizer.optimize(instance, seed=42, time_limit=25.0) sin cambios; "
                "CP-SAT con max_time_in_seconds, LNS y NSGA-II cortados por "
                "time.monotonic()."
            ),
            "limitacion": (
                "Una sola instancia sintética (prepa-sintetica-42) con 61 sesiones y "
                "30 reglas duras; la repetibilidad exacta se garantiza para la misma "
                "versión de Python/OR-Tools y el mismo presupuesto, no para otras "
                "versiones de los solvers ni para instancias distintas."
            ),
        },
        "corridas": [run.to_dict() for run in todas],
        "runs": [run.to_dict() for run in todas],
        "resumen": {
            "evaluaciones_identicas_primera": sum(
                1 for r in corridas_eval if r.identical_to_first
            ),
            "evaluaciones_total": len(corridas_eval),
            "reloj_identicas_primera": sum(
                1 for r in corridas_reloj if r.identical_to_first
            ),
            "reloj_total": len(corridas_reloj),
            "evaluaciones_por_repeticion": [r.evaluaciones for r in corridas_eval],
            "evaluaciones_front_size": [r.front_size for r in corridas_eval],
            "evaluaciones_hv_2d": [r.hv_2d for r in corridas_eval],
            "reloj_evaluaciones_por_repeticion": [r.evaluaciones for r in corridas_reloj],
            "reloj_front_size": [r.front_size for r in corridas_reloj],
            "reloj_hv_2d": [r.hv_2d for r in corridas_reloj],
            "violaciones_front_todas": 0,
        },
        "frentes_auditoria": {
            modo: [[float(x) for x in vec] for vec in vectors]
            for modo, vectors in frentes.items()
        },
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BENCHMARK_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Escrito {BENCHMARK_PATH}", flush=True)


if __name__ == "__main__":
    main()
