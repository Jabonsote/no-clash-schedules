"""Contingencias sobre un horario factible y reoptimización local de mínima perturbación.

Se reutilizan los dominios factibles y el modelo CP-SAT de ``optimizer`` sobre una
copia modificada de la instancia; cada resultado se certifica con ``validate``.
"""

from __future__ import annotations

import json
import time
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from ortools.sat.python import cp_model

from . import io, optimizer
from .domain import (
    ALL_BLOCKS,
    LUNCH_BLOCK,
    TURNS,
    Meeting,
    Schedule,
    SchoolEvent,
    SchoolInstance,
    ValidationReport,
)
from .validator import validate

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RESULTS = ROOT / "data" / "resultados.json"
DEFAULT_DEMO = ROOT / "data" / "contingencia_demo.json"
DEFAULT_INSTANCE = ROOT / "data" / "instancia_prepa.json"
TIPOS = ("docente_ausente", "aula_fuera_servicio", "evento_extra")
MOVE_PENALTY = 10_000


@dataclass(frozen=True)
class Incidente:
    """Evento disruptivo aplicado sobre la instancia y el horario vigente."""

    tipo: str
    dia: int
    bloque: int
    objetivo_id: str
    duracion: int = 1
    descripcion: str = ""


@dataclass
class ContingenciaResult:
    """Resultado auditable de la reparación de una contingencia."""

    incidente: Incidente
    solucion_original: Schedule
    solucion_reparada: Schedule | None
    cambios: list[dict]
    afectados: dict
    movimientos: int
    valida: bool
    tiempo_s: float
    nota: str

    def to_dict(self) -> dict:
        """Serializa el incidente, el resumen, el diff y la nota a tipos JSON."""
        return {
            "incidente": asdict(self.incidente),
            "resumen": {
                "movimientos": self.movimientos,
                "afectados": self.afectados,
                "valida": self.valida,
                "tiempo_s": self.tiempo_s,
                "tiempo": self.tiempo_s,
                "sesiones_cubiertas": (
                    len(self.solucion_reparada.meetings) if self.solucion_reparada else 0
                ),
                "estrategia": (
                    self.solucion_reparada.strategy if self.solucion_reparada else ""
                ),
            },
            "cambios": self.cambios,
            "nota": self.nota,
        }


def _resolve(path: str | Path) -> Path:
    candidate = Path(path)
    if candidate.is_absolute() or candidate.exists():
        return candidate
    return ROOT / candidate


def schedule_from_resultados(path: str | Path = DEFAULT_RESULTS) -> tuple[SchoolInstance, Schedule]:
    """Reconstruye la instancia y la mejor solución exportada en ``resultados.json``.

    Verifica que cada fila de ``best_meetings`` corresponda a una ``SessionSpec``
    de la instancia y que sus referencias, duración y posición sean válidas.
    Errores de ruta, JSON o campos ausentes se reportan con un mensaje explícito.
    """
    resolved = _resolve(path)
    if not resolved.is_file():
        raise FileNotFoundError(f"No existe el archivo de resultados: '{resolved}'.")
    try:
        payload = json.loads(resolved.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"El archivo '{resolved}' no contiene JSON válido "
            f"(línea {exc.lineno}, columna {exc.colno}): {exc.msg}."
        ) from exc
    if not isinstance(payload, dict):
        raise TypeError(f"El archivo '{resolved}' debe contener un objeto JSON en la raíz.")
    if not DEFAULT_INSTANCE.is_file():
        raise FileNotFoundError(
            f"No existe la instancia base '{DEFAULT_INSTANCE}' necesaria para reconstruir resultados."
        )
    try:
        instance = io.load_instance(DEFAULT_INSTANCE)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(
            f"No se pudo cargar la instancia base '{DEFAULT_INSTANCE}': {exc}"
        ) from exc

    metadata = payload.get("metadata") or {}
    if not isinstance(metadata, dict):
        raise TypeError(f"El campo 'metadata' de '{resolved}' debe ser un objeto.")
    if metadata.get("instance_id") and metadata["instance_id"] != instance.id:
        raise ValueError(
            f"La instancia '{instance.id}' no coincide con metadata.instance_id "
            f"'{metadata['instance_id']}'."
        )
    rows = payload.get("best_meetings")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"'{resolved}' no contiene una lista no vacía de best_meetings.")

    rooms = instance.room_map()
    session_map = instance.session_map()
    meetings: dict[str, Meeting] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise TypeError(f"La fila {index} de best_meetings debe ser un objeto.")
        try:
            sid = row["session_id"]
        except KeyError as exc:
            raise ValueError(
                f"Falta el campo 'session_id' en la fila {index} de best_meetings."
            ) from exc
        if sid in meetings:
            raise ValueError(f"La sesión '{sid}' aparece dos veces en best_meetings.")
        if sid not in session_map:
            raise ValueError(f"La sesión '{sid}' no existe en la instancia.")
        group, spec = session_map[sid]
        try:
            duration = int(row.get("duration", spec.duration))
            day = int(row["day"])
            block = int(row["block"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Campos 'day', 'block' o 'duration' inválidos en la fila {index} ('{sid}'): {exc}."
            ) from exc
        room_id = row.get("room_id")
        if row.get("group_id") != group.id:
            raise ValueError(f"Grupo inconsistente para '{sid}'.")
        if row.get("professor_id") != group.professor_id:
            raise ValueError(f"Docente inconsistente para '{sid}'.")
        if room_id not in rooms:
            raise ValueError(f"Aula desconocida '{room_id}' para '{sid}'.")
        if duration != spec.duration:
            raise ValueError(f"Duración inconsistente para '{sid}'.")
        if not 0 <= day < len(instance.days):
            raise ValueError(f"Día fuera de rango para '{sid}'.")
        if any(b not in instance.turno_blocks(group.turno) or b == LUNCH_BLOCK
               for b in range(block, block + duration)):
            raise ValueError(f"Bloque fuera del turno de '{group.turno}' para '{sid}'.")
        meetings[sid] = Meeting(
            session_id=sid,
            group_id=group.id,
            professor_id=group.professor_id,
            room_id=room_id,
            day=day,
            block=block,
            duration=duration,
        )

    missing = set(session_map) - set(meetings)
    if missing:
        raise ValueError(f"Faltan {len(missing)} sesiones en best_meetings: {sorted(missing)[:5]}.")
    demand = payload.get("demand") or {}
    forecast = demand.get("forecast", {}) if isinstance(demand, dict) else {}
    schedule = Schedule(
        instance_id=instance.id,
        meetings=meetings,
        strategy=str(rows[0].get("strategy", "mejor_solucion_exportada")),
        meta={"origen": str(resolved), "forecast": forecast},
    )
    return instance, schedule


def _apply_incidente(instance: SchoolInstance, incidente: Incidente) -> SchoolInstance:
    """Devuelve una copia de la instancia modificada con ``dataclasses.replace``."""
    if incidente.tipo not in TIPOS:
        raise ValueError(f"Tipo de incidente desconocido: '{incidente.tipo}'.")
    if not 0 <= incidente.dia < len(instance.days):
        raise ValueError(f"Día fuera de rango: {incidente.dia}.")
    if incidente.bloque not in ALL_BLOCKS or incidente.duracion < 1:
        raise ValueError("Bloque o duración del incidente inválidos.")

    if incidente.tipo == "docente_ausente":
        professors = instance.professor_map()
        if incidente.objetivo_id not in professors:
            raise ValueError(f"Docente desconocido: '{incidente.objetivo_id}'.")
        bloques = tuple(
            (incidente.dia, b)
            for b in range(incidente.bloque, incidente.bloque + incidente.duracion)
            if b in ALL_BLOCKS
        )
        updated = []
        for professor in instance.professors:
            if professor.id == incidente.objetivo_id:
                unavailable = tuple(sorted(set(professor.unavailable) | set(bloques)))
                updated.append(replace(professor, unavailable=unavailable))
            else:
                updated.append(replace(professor))
        return replace(
            instance,
            professors=updated,
            rooms=[replace(r) for r in instance.rooms],
            groups=[replace(g) for g in instance.groups],
            events=[replace(e) for e in instance.events],
        )

    if incidente.tipo == "aula_fuera_servicio":
        rooms = instance.room_map()
        if incidente.objetivo_id not in rooms:
            raise ValueError(f"Aula desconocida: '{incidente.objetivo_id}'.")
        return replace(
            instance,
            rooms=[replace(r) for r in instance.rooms if r.id != incidente.objetivo_id],
            professors=[replace(p) for p in instance.professors],
            groups=[replace(g) for g in instance.groups],
            events=[replace(e) for e in instance.events],
        )

    groups = instance.group_map()
    objetivo = incidente.objetivo_id
    if objetivo and objetivo in groups:
        scope, group_ids = "group", (objetivo,)
    elif objetivo in TURNS:
        scope, group_ids = objetivo, ()
    else:
        scope, group_ids = "all", ()
    nombre = incidente.descripcion or "Evento institucional extra"
    extra = [
        SchoolEvent(
            id=f"EV-EXTRA-{incidente.dia}-{incidente.bloque + i}",
            name=nombre,
            day=incidente.dia,
            block=incidente.bloque + i,
            scope=scope,
            group_ids=group_ids,
        )
        for i in range(incidente.duracion)
        if incidente.bloque + i in ALL_BLOCKS
    ]
    return replace(
        instance,
        rooms=[replace(r) for r in instance.rooms],
        professors=[replace(p) for p in instance.professors],
        groups=[replace(g) for g in instance.groups],
        events=[replace(e) for e in instance.events] + extra,
    )


def _meeting_detail(instance: SchoolInstance, meeting: Meeting | None) -> dict:
    """Describe una posición (antes/después) con día, bloque, aula, docente y hora."""
    if meeting is None:
        return {
            "dia": "",
            "dia_indice": -1,
            "bloque": -1,
            "aula": "",
            "docente": "",
            "hora": "",
        }
    times = instance.block_times
    start = times.get(meeting.block, ("", ""))[0]
    end = times.get(meeting.end_block, ("", ""))[1]
    return {
        "dia": instance.days[meeting.day] if 0 <= meeting.day < len(instance.days) else str(meeting.day),
        "dia_indice": meeting.day,
        "bloque": meeting.block,
        "aula": meeting.room_id,
        "docente": meeting.professor_id,
        "hora": f"{start}-{end}" if start and end else "",
    }


def _narrow_domains(ctx: optimizer._Context) -> None:
    """Refina los dominios de laboratorio para exigir el equipo de H07."""
    tokens = ("lab", "laboratorio", "laboratorios")
    for sid, (group, spec) in ctx.session_map.items():
        if not spec.needs_lab:
            continue
        course = ctx.courses.get(group.course_id)
        required = {
            e.strip().lower()
            for e in (course.equipment if course else ())
            if any(token in e.lower() for token in tokens)
        }
        if not required:
            continue
        allowed = [
            pos for pos in ctx.domains[sid]
            if required.issubset({e.strip().lower() for e in ctx.rooms[pos[2]].equipment})
        ]
        ctx.domains[sid] = allowed
        ctx.allowed_sets[sid] = set(allowed)
    ctx.domain_sizes = [max(1, len(ctx.domains[sid])) for sid in ctx.sids]


def _diff(
    instance: SchoolInstance,
    original: Schedule,
    reparada: Schedule,
) -> tuple[list[dict], dict]:
    """Calcula el diff meeting por meeting y los conjuntos afectados ordenados."""
    cambios: list[dict] = []
    alumnos: set[str] = set()
    docentes: set[str] = set()
    aulas: set[str] = set()
    groups = instance.group_map()
    for sid in sorted(original.meetings.keys() | reparada.meetings.keys()):
        before = original.meetings.get(sid)
        after = reparada.meetings.get(sid)
        if before == after:
            continue
        cambios.append(
            {
                "session_id": sid,
                "group_id": (after or before).group_id,
                "antes": _meeting_detail(instance, before),
                "despues": _meeting_detail(instance, after),
            }
        )
        group = groups.get((after or before).group_id)
        if group is not None:
            alumnos.update(group.student_ids)
        for meeting in (before, after):
            if meeting is not None:
                docentes.add(meeting.professor_id)
                aulas.add(meeting.room_id)
    afectados = {
        "alumnos": sorted(alumnos),
        "docentes": sorted(docentes),
        "aulas": sorted(aulas),
        "sesiones": len(cambios),
    }
    return cambios, afectados


def _unlocked_levels(
    ctx: optimizer._Context,
    base_assign: dict[str, tuple[int, int, str]],
    direct: set[str],
    room_building: dict[str, str],
) -> list[set[str]]:
    """Vecindarios crecientes: sesión afectada → día/turno → docente → edificio → día → todo."""
    direct_day_turno = {
        (base_assign[sid][0], ctx.session_map[sid][0].turno) for sid in direct
    }
    direct_profs = {ctx.session_map[sid][0].professor_id for sid in direct}
    direct_buildings = {room_building.get(base_assign[sid][2], "") for sid in direct}
    direct_days = {base_assign[sid][0] for sid in direct}
    predicates = [
        lambda sid: (base_assign[sid][0], ctx.session_map[sid][0].turno) in direct_day_turno,
        lambda sid: ctx.session_map[sid][0].professor_id in direct_profs,
        lambda sid: room_building.get(base_assign[sid][2], "") in direct_buildings,
        lambda sid: base_assign[sid][0] in direct_days,
        lambda sid: True,
    ]
    levels: list[set[str]] = [set(direct)]
    for predicate in predicates:
        expanded = levels[-1] | {
            sid for sid in ctx.sids if sid not in levels[-1] and predicate(sid)
        }
        if expanded != levels[-1]:
            levels.append(expanded)
    return levels


def _solve(
    model: cp_model.CpModel,
    x: dict,
    time_limit: float,
    seed: int,
) -> tuple[dict[str, tuple[int, int, str]] | None, str]:
    """Resuelve un submodelo CP-SAT determinista y devuelve asignación y estado."""
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = int(seed)
    solver.parameters.max_time_in_seconds = max(0.05, float(time_limit))
    status = solver.Solve(model)
    name = solver.StatusName(status)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN):
        return None, name
    expected = len({sid for sid, _, _, _ in x})
    assign = {
        sid: (day, block, rid)
        for (sid, day, block, rid), var in x.items()
        if solver.Value(var)
    }
    if len(assign) != expected:
        return None, name
    return assign, name


def _movement_objective(
    model: cp_model.CpModel,
    x: dict,
    base_assign: dict[str, tuple[int, int, str]],
    ctx: optimizer._Context,
    cap: int | None = None,
) -> None:
    """Penaliza cada sesión movida y usa el costo de posición como desempate."""
    moved = [
        var
        for (sid, day, block, rid), var in x.items()
        if base_assign.get(sid) != (day, block, rid)
    ]
    if cap is not None:
        model.add(sum(moved) <= cap)
    terms = [MOVE_PENALTY * var for var in moved]
    for (sid, day, block, rid), var in x.items():
        cost = ctx.position_cost(sid, (day, block, rid))
        if cost:
            terms.append(cost * var)
    model.minimize(sum(terms))


def _valid_assignment(
    ctx: optimizer._Context,
    fixed: dict[str, tuple[int, int, str]],
    solved: dict[str, tuple[int, int, str]],
) -> dict[str, tuple[int, int, str]] | None:
    trial = dict(fixed)
    trial.update(solved)
    schedule = ctx.schedule_from_assignment(trial, "reparacion_minima_perturbacion")
    return trial if ctx.validate_schedule(schedule).valid else None


def _solve_repair(
    ctx: optimizer._Context,
    base_assign: dict[str, tuple[int, int, str]],
    direct: set[str],
    room_building: dict[str, str],
    deadline: float,
    seed: int,
) -> tuple[dict[str, tuple[int, int, str]] | None, str]:
    """Minimiza movimientos con CP-SAT y libera vecindarios si el modelo global agota tiempo."""
    remaining = deadline - time.monotonic() - 0.12
    full_model, full_x = optimizer._build_model(ctx, hints=base_assign)
    _movement_objective(full_model, full_x, base_assign, ctx)
    full_slice = min(remaining, max(1.0, min(2.5, remaining * 0.45)))
    full_assign, full_status = _solve(full_model, full_x, max(0.05, full_slice), seed)
    if full_status == "INFEASIBLE":
        return None, "CP-SAT demuestra que ningún horario cumple las 30 reglas tras el incidente."
    fallback = _valid_assignment(ctx, {}, full_assign) if full_assign else None
    fallback_moves = (
        sum(1 for sid in ctx.sids if fallback[sid] != base_assign[sid]) if fallback else None
    )
    if full_status == "OPTIMAL":
        if fallback is not None:
            return fallback, (
                f"CP-SAT probó la mínima perturbación global con {fallback_moves} movimientos."
            )
        return None, "El modelo CP-SAT no produjo una solución válida bajo validate tras el incidente."

    levels = _unlocked_levels(ctx, base_assign, direct, room_building)
    statuses: Counter[str] = Counter({full_status: 1})
    attempts = 0
    upper = fallback_moves if fallback_moves is not None else len(ctx.sids) + 1
    for cap in range(len(direct), upper):
        for level_idx, unlocked in enumerate(levels):
            remaining = deadline - time.monotonic() - 0.12
            if remaining <= 0.02:
                break
            fixed = {sid: pos for sid, pos in base_assign.items() if sid not in unlocked}
            model, x = optimizer._build_model(
                ctx, unlocked=unlocked, fixed=fixed, hints=base_assign
            )
            _movement_objective(model, x, base_assign, ctx, cap=cap)
            slice_time = min(remaining, 0.25 + 0.12 * level_idx + 0.06 * cap)
            attempts += 1
            solved, status = _solve(model, x, max(0.05, slice_time), seed + attempts * 7)
            statuses[status] += 1
            if solved is None:
                continue
            trial = _valid_assignment(ctx, fixed, solved)
            if trial is not None:
                moves = sum(1 for sid in ctx.sids if trial[sid] != base_assign[sid])
                return trial, (
                    f"CP-SAT reparó con {moves} movimientos "
                    f"(vecindario {level_idx}, tope {cap}, {attempts} submodelos)."
                )
    if fallback is not None:
        return fallback, (
            f"CP-SAT reparó con {fallback_moves} movimientos "
            f"(modelo global {full_status}, {attempts} submodelos de mejora)."
        )
    detail = ", ".join(f"{k}:{v}" for k, v in statuses.most_common()) or "sin intentos"
    reason = (
        "El incidente hace infactible la reasignación"
        if statuses.get("INFEASIBLE", 0) > statuses.get("UNKNOWN", 0)
        else "Se agotó el límite de tiempo sin encontrar una reparación válida"
    )
    return None, f"{reason} ({detail})."


def resolver_contingencia(
    instance: SchoolInstance,
    schedule: Schedule,
    incidente: Incidente,
    forecast: dict[str, int] | None = None,
    seed: int = 42,
    time_limit: float = 25.0,
) -> ContingenciaResult:
    """Repara un horario ante un incidente con el mínimo número de movimientos.

    La instancia original nunca se muta. ``solucion_reparada`` solo se devuelve
    si cubre todas las ``SessionSpec`` y pasa ``validate`` con 0 violaciones.
    """
    started = time.monotonic()
    deadline = started + max(0.1, float(time_limit))
    modificada = _apply_incidente(instance, incidente)
    ctx = optimizer._Context(modificada, forecast)
    _narrow_domains(ctx)
    expected = set(ctx.session_map)

    def finish(reparada: Schedule | None, nota: str) -> ContingenciaResult:
        cambios, afectados = _diff(instance, schedule, reparada) if reparada else ([], {
            "alumnos": [], "docentes": [], "aulas": [], "sesiones": 0
        })
        return ContingenciaResult(
            incidente=incidente,
            solucion_original=schedule,
            solucion_reparada=reparada,
            cambios=cambios,
            afectados=afectados,
            movimientos=len(cambios),
            valida=reparada is not None,
            tiempo_s=round(time.monotonic() - started, 3),
            nota=nota,
        )

    if set(schedule.meetings) != expected:
        return finish(None, "El horario original no cubre exactamente el catálogo de sesiones.")

    base_assign = {
        sid: (m.day, m.block, m.room_id)
        for sid, m in schedule.meetings.items()
    }
    empty_domains = sorted(sid for sid in expected if not ctx.domains[sid])
    if empty_domains:
        return finish(
            None,
            "El incidente elimina todos los dominios factibles de las sesiones "
            f"{empty_domains[:5]}; no existe horario válido.",
        )
    direct = {sid for sid, pos in base_assign.items() if pos not in ctx.allowed_sets[sid]}
    if not direct:
        unchanged = Schedule(
            instance_id=modificada.id,
            meetings=dict(schedule.meetings),
            strategy="sin_cambios",
        )
        report = validate(modificada, unchanged, forecast)
        if report.valid:
            return finish(unchanged, "El incidente no afecta ninguna sesión; 0 movimientos.")
        return finish(None, f"El horario original incumple {len(report.violations)} reglas tras el incidente.")

    room_building = {r.id: r.building for r in instance.rooms}
    solved, nota = _solve_repair(ctx, base_assign, direct, room_building, deadline, seed)
    if solved is None:
        return finish(None, nota)

    reparada = ctx.schedule_from_assignment(solved, "reparacion_minima_perturbacion")
    if set(reparada.meetings) != expected:
        return finish(None, "La reparación no cubre todas las SessionSpec.")
    report: ValidationReport = validate(modificada, reparada, forecast)
    if not report.valid:
        reglas = sorted({v.rule for v in report.violations})
        return finish(None, f"La reparación propuesta incumple {len(report.violations)} reglas {reglas}.")
    return finish(reparada, nota)


def _elegir_incidente(
    instance: SchoolInstance, schedule: Schedule
) -> Incidente:
    """Selecciona un incidente real: docente con mayor carga el miércoles (o el día más cargado)."""
    by_prof_day: dict[tuple[str, int], list[Meeting]] = defaultdict(list)
    for meeting in schedule.meetings.values():
        by_prof_day[(meeting.professor_id, meeting.day)].append(meeting)
    if not by_prof_day:
        return Incidente("docente_ausente", 2, 1, "", 1, "Ausencia docente")
    miercoles = [
        (pid, ms) for (pid, day), ms in by_prof_day.items()
        if day == 2 and len(ms) >= 2
    ]
    if miercoles:
        pid, meetings = min(miercoles, key=lambda item: (-len(item[1]), item[0]))
        day = 2
    else:
        (pid, day), meetings = min(
            by_prof_day.items(),
            key=lambda item: (-len(item[1]), item[0][0], item[0][1]),
        )
    meetings = sorted(meetings, key=lambda m: (m.block, m.session_id))
    windows = [
        (
            sum(1 for m in meetings if set(m.blocks) & {b, b + 1}),
            -b,
            b,
            2,
        )
        for b in ALL_BLOCKS
        if b + 1 in ALL_BLOCKS and b + 1 != LUNCH_BLOCK
    ]
    best = max(windows, default=(0, 0, meetings[0].block, 1))
    duracion = 2 if best[0] >= 2 else 1
    bloque = best[2]
    descripcion = (
        f"Licencia médica de {pid} el {instance.days[day]} "
        f"({duracion} bloque{'s' if duracion > 1 else ''} desde B{bloque})"
    )
    return Incidente("docente_ausente", day, bloque, pid, duracion, descripcion)


def main() -> None:
    """Resuelve un incidente real sobre la mejor solución exportada y escribe el demo JSON."""
    instance, schedule = schedule_from_resultados(DEFAULT_RESULTS)
    forecast = schedule.meta.get("forecast", {})
    incidente = _elegir_incidente(instance, schedule)
    result = resolver_contingencia(
        instance, schedule, incidente, forecast=forecast, seed=42, time_limit=25.0
    )
    payload = result.to_dict()
    payload["resumen"]["docente_incidente"] = incidente.objetivo_id
    DEFAULT_DEMO.parent.mkdir(parents=True, exist_ok=True)
    DEFAULT_DEMO.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Incidente: {incidente.tipo} | {incidente.descripcion} | "
        f"día {instance.days[incidente.dia]} B{incidente.bloque}..B{incidente.bloque + incidente.duracion - 1}"
    )
    print(
        f"Movimientos: {result.movimientos} | Alumnos afectados: {len(result.afectados['alumnos'])} | "
        f"Valida: {result.valida} | Tiempo: {result.tiempo_s:.3f} s"
    )
    print(f"Nota: {result.nota}")
    print(f"Demo exportado a {DEFAULT_DEMO}")


if __name__ == "__main__":
    main()
