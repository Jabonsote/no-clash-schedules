"""Esquema declarativo del kit reutilizable: un JSON describe un dominio propio.

La idea central del kit es que el problema nunca fue «de preparatorias»:
siempre fue encajar personas, recursos y tiempo sin romper reglas. Este módulo
define las siete piezas de ese vocabulario y las valida antes de tocar el motor.

Los identificadores van en inglés; los mensajes de error y la documentación,
en español. Sin datos personales: los ejemplos usan etiquetas sintéticas.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from horarios_pareto import domain as D

VALID_TURNOS = frozenset(D.TURNS)
VALID_RESOURCE_TURNOS = frozenset({"MV", "M", "V"})
VALID_EVENT_SCOPES = frozenset({"all", "M", "V", "group"})
LAB_TOKENS = ("lab", "laboratorio", "laboratorios")


@dataclass(frozen=True)
class ResourceSpec:
    """Un espacio, aula, quirófano o equipo físico con capacidad y ubicación."""

    id: str
    name: str
    capacity: int
    site: str
    equipment: tuple[str, ...] = ()
    accessible: bool = False
    turno: str = "MV"


@dataclass(frozen=True)
class ActorSpec:
    """Quien atiende o imparte una tarea (médico, supervisor, docente)."""

    id: str
    name: str
    group: str
    unavailable: tuple[tuple[int, int], ...] = ()
    preferred: tuple[tuple[int, int], ...] = ()
    avoided: tuple[tuple[int, int], ...] = ()
    max_blocks_day: int = 4
    max_blocks_week: int = 12
    home_site: str = ""
    seniority: int = 1


@dataclass(frozen=True)
class ParticipantSpec:
    """Persona o equipo al que se le asignan tareas (alumno, paciente, grupo)."""

    id: str
    turno: str
    needs_accessible: bool = False
    works: bool = False


@dataclass(frozen=True)
class TaskSessionSpec:
    """Una sesión concreta de una tarea; ``needs_lab`` exige 2 bloques y equipo lab."""

    id: str
    duration: int = 1
    needs_lab: bool = False


@dataclass(frozen=True)
class TaskSpec:
    """Tarea a programar: quién la atiende, a quién y con qué requerimientos."""

    id: str
    label: str
    actor_id: str
    participant_ids: tuple[str, ...] = ()
    turno: str = "M"
    enrollment: int = 20
    min_enrollment: int = 1
    sessions: tuple[TaskSessionSpec, ...] = (TaskSessionSpec("S1"),)
    equipment: tuple[str, ...] = ()
    needs_lab: bool = False
    category: str = ""
    semester: int = 2
    is_elective: bool = False
    prerequisites: tuple[str, ...] = ()


@dataclass(frozen=True)
class EventSpec:
    """Ventana prohibida: mantenimiento, limpieza, simulacro o reunión."""

    id: str
    name: str
    day: int
    block: int
    scope: str = "all"
    group_ids: tuple[str, ...] = ()


@dataclass
class DomainConfig:
    """Configuración completa de un dominio de horarios ajeno a la preparatoria."""

    name: str
    domain: str
    days: tuple[str, ...]
    turnos: tuple[str, ...]
    block_times: dict[int, tuple[str, str]]
    resources: list[ResourceSpec]
    actors: list[ActorSpec]
    participants: list[ParticipantSpec]
    tasks: list[TaskSpec]
    events: tuple[EventSpec, ...] = ()
    historical: tuple[dict[str, Any] | D.HistoricalRecord, ...] = field(default_factory=tuple)


def _items(raw: Any, key: str) -> list[dict[str, Any]]:
    """Acepta una lista de diccionarios (JSON) o de objetos ya tipados."""
    value = raw.get(key, ()) or ()
    if isinstance(value, dict):
        raise TypeError(f"'{key}' debe ser una lista, no un objeto")
    result = []
    for item in value:
        if isinstance(item, dict):
            result.append(dict(item))
        elif hasattr(item, "__dict__"):
            result.append(vars(item))
        else:
            raise ValueError(f"Entrada inválida en '{key}': se esperaba un objeto")
    return result


def _tuple(value: Any) -> tuple:
    if value is None:
        return ()
    if isinstance(value, (str, bytes)):
        return (value,)
    if isinstance(value, (list, tuple)):
        return tuple(value)
    raise ValueError(f"Se esperaba una lista o tupla, se recibió {type(value).__name__}")


def _slots(value: Any, field_name: str) -> tuple[tuple[int, int], ...]:
    """Normaliza pares [día, bloque] de disponibilidad a tuplas de enteros."""
    pairs = []
    for slot in _tuple(value):
        if isinstance(slot, dict):
            try:
                pair = (slot["day"], slot["block"])
            except KeyError as exc:
                raise ValueError(f"En '{field_name}' falta la clave {exc} en {slot}") from exc
        else:
            pair = _tuple(slot)
        if len(pair) != 2:
            raise ValueError(f"En '{field_name}' cada franja debe ser [día, bloque]: {slot!r}")
        try:
            pairs.append((int(pair[0]), int(pair[1])))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"En '{field_name}' día y bloque deben ser enteros: {slot!r}") from exc
    return tuple(pairs)


def _spec(cls: type, data: Any, slot_fields: tuple[str, ...] = ()) -> Any:
    """Construye un dataclass de especificación convirtiendo listas a tuplas."""
    if not isinstance(data, dict):
        if hasattr(data, "__dict__"):
            data = vars(data)
        else:
            raise ValueError(f"Se esperaba un objeto o diccionario para {cls.__name__}")
    allowed = {f.name for f in cls.__dataclass_fields__.values()}
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise ValueError(f"Campos desconocidos en {cls.__name__}: {', '.join(unknown)}")
    kwargs: dict[str, Any] = {}
    for name in allowed:
        if name not in data:
            continue
        value = data[name]
        if name in slot_fields:
            value = _slots(value, name)
        elif isinstance(value, list):
            value = tuple(value)
        kwargs[name] = value
    return cls(**kwargs)


def load_config(path_or_dict: str | Path | dict[str, Any]) -> DomainConfig:
    """Carga un JSON (o dict) de dominio y devuelve un ``DomainConfig`` tipado.

    No decide si el dominio es resoluble: eso lo hace ``validate_config``.
    """
    if isinstance(path_or_dict, dict):
        raw = dict(path_or_dict)
    else:
        path = Path(path_or_dict)
        raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise TypeError("La configuración debe ser un objeto JSON")

    unknown = sorted(set(raw) - {
        "name", "domain", "days", "turnos", "block_times", "resources",
        "actors", "participants", "tasks", "events", "historical",
    })
    if unknown:
        raise ValueError(f"Campos desconocidos en la configuración: {', '.join(unknown)}")

    block_times_raw = raw.get("block_times") or dict(D.BLOCK_TIMES)
    block_times: dict[int, tuple[str, str]] = {}
    for key, value in block_times_raw.items():
        pair = _tuple(value)
        if len(pair) != 2:
            raise ValueError(f"block_times[{key}] debe ser [inicio, fin]")
        block_times[int(key)] = (str(pair[0]), str(pair[1]))

    days = tuple(str(d) for d in _tuple(raw.get("days", D.DAYS)))
    turnos = tuple(str(t) for t in _tuple(raw.get("turnos", ("M", "V"))))

    resources = [_spec(ResourceSpec, item) for item in _items(raw, "resources")]
    actors = [
        _spec(ActorSpec, item, ("unavailable", "preferred", "avoided"))
        for item in _items(raw, "actors")
    ]
    participants = [_spec(ParticipantSpec, item) for item in _items(raw, "participants")]
    tasks = []
    for item in _items(raw, "tasks"):
        raw_sessions = item.get("sessions", (TaskSessionSpec("S1"),))
        sessions = [_spec(TaskSessionSpec, s) for s in _tuple(raw_sessions)]
        item = {**item, "sessions": tuple(sessions)}
        tasks.append(_spec(TaskSpec, item))
    events = [_spec(EventSpec, item) for item in _items(raw, "events")]

    historical_raw = raw.get("historical", ()) or ()
    historical: tuple[dict[str, Any] | D.HistoricalRecord, ...] = tuple(
        dict(item) if isinstance(item, dict) else item for item in historical_raw
    )

    return DomainConfig(
        name=str(raw.get("name", "")),
        domain=str(raw.get("domain", "")),
        days=days,
        turnos=turnos,
        block_times=block_times,
        resources=resources,
        actors=actors,
        participants=participants,
        tasks=tasks,
        events=tuple(events),
        historical=historical,
    )


def _is_lab(text: str) -> bool:
    return any(token in text.lower() for token in LAB_TOKENS)


def _room_is_lab(resource: ResourceSpec) -> bool:
    return _is_lab(" ".join((resource.id, resource.name, *resource.equipment)))


def _plain_equipment(items: tuple[str, ...]) -> set[str]:
    return {
        str(item).strip().lower()
        for item in items
        if not _is_lab(str(item))
    }


def _lab_equipment(items: tuple[str, ...]) -> set[str]:
    return {str(item).strip().lower() for item in items if _is_lab(str(item))}


def _slot_ok(slot: tuple[int, int], days_count: int) -> bool:
    day, block = slot
    return (
        isinstance(day, int)
        and isinstance(block, int)
        and 0 <= day < days_count
        and block in D.ALL_BLOCKS
        and block != D.LUNCH_BLOCK
    )


def _compatible_resources(config: DomainConfig, task: TaskSpec, spec: TaskSessionSpec) -> list[ResourceSpec]:
    """Recursos que pueden albergar una sesión según capacidad, equipo y acceso."""
    need_accessible = any(
        p.needs_accessible
        for p in config.participants
        if p.id in task.participant_ids
    )
    required_plain = _plain_equipment(task.equipment)
    required_lab = _lab_equipment(task.equipment)
    lab_session = bool(spec.needs_lab)
    out = []
    for resource in config.resources:
        if resource.turno != "MV" and task.turno not in resource.turno:
            continue
        if resource.capacity < task.enrollment:
            continue
        if need_accessible and not resource.accessible:
            continue
        room_equipment = {str(e).strip().lower() for e in resource.equipment}
        if not required_plain.issubset(room_equipment):
            continue
        if _room_is_lab(resource) != lab_session:
            continue
        if lab_session and not required_lab.issubset(room_equipment):
            continue
        out.append(resource)
    return out


def validate_config(config: DomainConfig) -> list[str]:
    """Devuelve una lista de errores de coherencia; vacía significa dominio válido.

    Detecta referencias rotas, franjas fuera de rango, equipos imposibles y
    configuraciones que dejarían al motor sin ninguna posición factible.
    """
    errors: list[str] = []
    days_count = len(D.DAYS)

    if not config.name.strip():
        errors.append("'name' no puede estar vacío")
    if not config.domain.strip():
        errors.append("'domain' no puede estar vacío")
    if len(config.days) != days_count or len(set(config.days)) != days_count:
        errors.append(f"'days' debe tener {days_count} nombres únicos (el motor usa 5 días)")
    if not config.turnos or not set(config.turnos) <= VALID_TURNOS:
        errors.append(f"'turnos' debe ser un subconjunto no vacío de {sorted(VALID_TURNOS)}")
    for block in D.ALL_BLOCKS:
        if block not in config.block_times:
            errors.append(f"block_times falta el bloque {block}")
        elif len(config.block_times[block]) != 2:
            errors.append(f"block_times[{block}] debe tener inicio y fin")
        elif not all(str(x).strip() for x in config.block_times[block]):
            errors.append(f"block_times[{block}] tiene horarios vacíos")

    def unique_ids(items: Any, kind: str) -> set[str]:
        ids = [str(getattr(item, "id", "")) for item in items]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        for dup in duplicates:
            errors.append(f"{kind} duplicado: '{dup}'")
        empty = sum(1 for i in ids if not i.strip())
        if empty:
            errors.append(f"Hay {empty} {kind}(s) con id vacío")
        return set(ids)

    unique_ids(config.resources, "recurso")
    actor_ids = unique_ids(config.actors, "actor")
    participant_ids = unique_ids(config.participants, "participante")
    task_ids = unique_ids(config.tasks, "tarea")
    unique_ids(config.events, "evento")

    sites = {r.site for r in config.resources}
    for resource in config.resources:
        if resource.turno not in VALID_RESOURCE_TURNOS:
            errors.append(f"Recurso '{resource.id}': turno '{resource.turno}' inválido (use MV, M o V)")
        if not isinstance(resource.capacity, int) or resource.capacity < 1:
            errors.append(f"Recurso '{resource.id}': capacity debe ser entero ≥ 1")
        if not resource.site.strip():
            errors.append(f"Recurso '{resource.id}': site no puede estar vacío")

    for actor in config.actors:
        if actor.home_site and actor.home_site not in sites:
            errors.append(f"Actor '{actor.id}': home_site '{actor.home_site}' no existe en resources")
        for field_name in ("unavailable", "preferred", "avoided"):
            for slot in getattr(actor, field_name):
                if not _slot_ok(slot, days_count):
                    errors.append(f"Actor '{actor.id}': franja inválida en {field_name}: {slot}")
        if actor.max_blocks_day < 1 or actor.max_blocks_week < actor.max_blocks_day:
            errors.append(
                f"Actor '{actor.id}': max_blocks_week debe ser ≥ max_blocks_day ≥ 1"
            )
        if actor.seniority < 1:
            errors.append(f"Actor '{actor.id}': seniority debe ser ≥ 1")

    for participant in config.participants:
        if participant.turno not in config.turnos:
            errors.append(
                f"Participante '{participant.id}': turno '{participant.turno}' no está en config.turnos"
            )

    session_ids: set[str] = set()
    for task in config.tasks:
        prefix = f"Tarea '{task.id}'"
        if task.actor_id not in actor_ids:
            errors.append(f"{prefix}: actor_id '{task.actor_id}' no existe en actors")
        if task.turno not in config.turnos:
            errors.append(f"{prefix}: turno '{task.turno}' no está en config.turnos")
        if task.enrollment < 1 or task.min_enrollment < 1:
            errors.append(f"{prefix}: enrollment y min_enrollment deben ser ≥ 1")
        if task.enrollment < task.min_enrollment:
            errors.append(
                f"{prefix}: enrollment ({task.enrollment}) < min_enrollment ({task.min_enrollment})"
            )
        for pid in task.participant_ids:
            if pid not in participant_ids:
                errors.append(f"{prefix}: participant_id '{pid}' no existe en participants")
            elif next(p for p in config.participants if p.id == pid).turno != task.turno:
                errors.append(f"{prefix}: participante '{pid}' pertenece a otro turno (H20)")
        for prereq in task.prerequisites:
            if prereq not in task_ids:
                errors.append(f"{prefix}: prerrequisito '{prereq}' no existe en tasks (H19)")
        if not task.sessions:
            errors.append(f"{prefix}: necesita al menos una sesión")
        local_ids = set()
        for spec in task.sessions:
            key = f"{task.id}-{spec.id}"
            if key in session_ids:
                errors.append(f"{prefix}: id de sesión duplicado '{key}'")
            session_ids.add(key)
            if spec.id in local_ids:
                errors.append(f"{prefix}: id de sesión repetido dentro de la tarea: '{spec.id}'")
            local_ids.add(spec.id)
            if not isinstance(spec.duration, int) or spec.duration < 1:
                errors.append(f"{prefix}/{spec.id}: duration debe ser entero ≥ 1")
            elif spec.duration > 4:
                errors.append(f"{prefix}/{spec.id}: duration {spec.duration} supera un turno")
            if spec.needs_lab and spec.duration != 2:
                errors.append(f"{prefix}/{spec.id}: needs_lab exige duration=2 (H07)")
            if spec.needs_lab and not _lab_equipment(task.equipment):
                errors.append(
                    f"{prefix}/{spec.id}: needs_lab requiere equipo con 'lab' en task.equipment (H07)"
                )
        if task.needs_lab and not any(s.needs_lab for s in task.sessions):
            errors.append(f"{prefix}: needs_lab=True pero ninguna sesión tiene needs_lab")
        if any(s.needs_lab for s in task.sessions) and not task.needs_lab:
            errors.append(f"{prefix}: hay sesiones needs_lab pero task.needs_lab=False")
        for spec in task.sessions:
            if not _compatible_resources(config, task, spec):
                errors.append(
                    f"{prefix}/{spec.id}: ningún recurso cumple turno, aforo, equipo, "
                    "laboratorio y accesibilidad"
                )

    # Colchón H17: cada sede necesita ≥ 2 recursos y ≥ 2 por turno compatible.
    for site in sorted(sites):
        site_resources = [r for r in config.resources if r.site == site]
        if len(site_resources) < 2:
            errors.append(f"Sede '{site}': se requieren ≥ 2 recursos para el colchón H17")
        for turno in config.turnos:
            compat = [
                r for r in site_resources
                if r.turno == "MV" or turno in r.turno
            ]
            if len(compat) < 2:
                errors.append(
                    f"Sede '{site}', turno '{turno}': se requieren ≥ 2 recursos compatibles (H17)"
                )

    for event in config.events:
        if not (isinstance(event.day, int) and 0 <= event.day < days_count):
            errors.append(f"Evento '{event.id}': day {event.day} fuera de 0..{days_count - 1}")
        if event.block not in D.ALL_BLOCKS:
            errors.append(f"Evento '{event.id}': block {event.block} fuera de {list(D.ALL_BLOCKS)}")
        if event.scope not in VALID_EVENT_SCOPES:
            errors.append(f"Evento '{event.id}': scope '{event.scope}' inválido (use all, M, V o group)")
        for gid in event.group_ids:
            if gid not in task_ids:
                errors.append(f"Evento '{event.id}': group_id '{gid}' no existe en tasks")

    for index, rec in enumerate(config.historical):
        payload = vars(rec) if isinstance(rec, D.HistoricalRecord) else rec
        if not isinstance(payload, dict):
            errors.append(f"historical[{index}]: se esperaba un objeto")
            continue
        if not str(payload.get("period", "")).strip():
            errors.append(f"historical[{index}]: falta 'period'")
        gid = payload.get("group_id")
        if gid not in task_ids:
            errors.append(f"historical[{index}]: group_id '{gid}' no existe en tasks")
        for numeric in ("enrolled", "prior_enrolled", "capacity"):
            value = payload.get(numeric)
            if numeric != "prior_enrolled" and (not isinstance(value, int) or value < 1):
                errors.append(f"historical[{index}]: '{numeric}' debe ser entero ≥ 1")

    return errors
