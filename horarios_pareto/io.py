"""Serialización JSON con round-trip exacto y exportación tabular de horarios."""

from __future__ import annotations

import csv
import json
from dataclasses import fields, is_dataclass
from pathlib import Path

from horarios_pareto import domain as D
from horarios_pareto.generator import generate_instance

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

INSTANCE_FORMAT = "horarios-pareto/instance"
SCHEDULE_FORMAT = "horarios-pareto/schedule"
NOTE = (
    "Datos 100 % sintéticos y reproducibles. La línea base es un horario "
    "artesanal simulado con greedy first-fit sin validar reglas duras: "
    "sintético y defectuoso a propósito."
)
ROW_COLUMNS = (
    "Materia",
    "Grupo",
    "Turno",
    "Docente",
    "Aula",
    "Edificio",
    "Día",
    "Bloque",
    "Hora",
    "Duración",
    "Matrícula",
)


def _encode(value: object) -> object:
    if is_dataclass(value) and not isinstance(value, type):
        return {
            "__dataclass__": type(value).__name__,
            "data": {f.name: _encode(getattr(value, f.name)) for f in fields(value)},
        }
    if isinstance(value, tuple):
        return {"__tuple__": [_encode(item) for item in value]}
    if isinstance(value, dict):
        return {"__dict__": [[_encode(k), _encode(v)] for k, v in value.items()]}
    if isinstance(value, list):
        return {"__list__": [_encode(item) for item in value]}
    return value


def _decode(value: object) -> object:
    if isinstance(value, dict):
        if "__dataclass__" in value:
            cls = getattr(D, value["__dataclass__"])
            if not (isinstance(cls, type) and is_dataclass(cls)):
                raise ValueError(f"Clase desconocida: {value['__dataclass__']}")
            data = {key: _decode(item) for key, item in value["data"].items()}
            return cls(**data)
        if "__tuple__" in value:
            return tuple(_decode(item) for item in value["__tuple__"])
        if "__dict__" in value:
            return {_decode(k): _decode(v) for k, v in value["__dict__"]}
        if "__list__" in value:
            return [_decode(item) for item in value["__list__"]]
        return {key: _decode(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_decode(item) for item in value]
    return value


def _write_json(payload: dict, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_instance(instance: D.SchoolInstance, path: str | Path) -> None:
    """Guarda una `SchoolInstance` completa en JSON tributario del round-trip."""
    payload = {
        "format": INSTANCE_FORMAT,
        "version": 1,
        "note": NOTE,
        "data": _encode(instance),
    }
    _write_json(payload, path)


def load_instance(path: str | Path) -> D.SchoolInstance:
    """Reconstruye una `SchoolInstance` idéntica a la serializada."""
    payload = _read_json(path)
    if payload.get("format") != INSTANCE_FORMAT:
        raise ValueError("El archivo no contiene una instancia de Horarios-Pareto")
    obj = _decode(payload["data"])
    if not isinstance(obj, D.SchoolInstance):
        raise TypeError("El contenido no es una SchoolInstance")
    return obj


def save_schedule(schedule: D.Schedule, path: str | Path) -> None:
    """Guarda un `Schedule` completo en JSON."""
    payload = {
        "format": SCHEDULE_FORMAT,
        "version": 1,
        "note": NOTE,
        "data": _encode(schedule),
    }
    _write_json(payload, path)


def load_schedule(path: str | Path) -> D.Schedule:
    """Reconstruye un `Schedule` idéntico al serializado."""
    payload = _read_json(path)
    if payload.get("format") != SCHEDULE_FORMAT:
        raise ValueError("El archivo no contiene un horario de Horarios-Pareto")
    obj = _decode(payload["data"])
    if not isinstance(obj, D.Schedule):
        raise TypeError("El contenido no es un Schedule")
    return obj


def schedule_to_rows(instance: D.SchoolInstance, schedule: D.Schedule) -> list[dict]:
    """Convierte las reuniones de un horario en filas legibles para CSV."""
    group_map = instance.group_map()
    course_map = instance.course_map()
    professor_map = instance.professor_map()
    room_map = instance.room_map()
    block_times = instance.block_times

    ordered = sorted(schedule.meetings.values(), key=lambda m: (m.day, m.block, m.group_id, m.room_id))
    rows: list[dict] = []
    for meeting in ordered:
        group = group_map[meeting.group_id]
        course = course_map[group.course_id]
        room = room_map[meeting.room_id]
        start = block_times[meeting.block][0]
        end = block_times[meeting.end_block][1]
        rows.append(
            {
                "Materia": course.name,
                "Grupo": group.id,
                "Turno": group.turno,
                "Docente": professor_map[meeting.professor_id].name,
                "Aula": room.name,
                "Edificio": room.building,
                "Día": instance.days[meeting.day],
                "Bloque": meeting.block,
                "Hora": f"{start}-{end}",
                "Duración": meeting.duration,
                "Matrícula": group.enrollment,
            }
        )
    return rows


def main() -> None:
    """Genera `data/instancia_prepa.json` y el CSV del horario baseline."""
    instance = generate_instance()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    save_instance(instance, DATA_DIR / "instancia_prepa.json")

    baseline = D.Schedule(
        instance_id=instance.id,
        meetings=dict(instance.baseline),
        strategy="baseline_artesanal_sintetico",
        meta={"origen": "base", "sintetico": True, "defectuoso_a_proposito": True},
    )
    rows = schedule_to_rows(instance, baseline)
    for row in rows:
        row["Origen"] = "base"
    fieldnames = list(ROW_COLUMNS) + ["Origen"]
    with (DATA_DIR / "instancia_prepa.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Instancia: {instance.id} | sesiones: {len(instance.baseline)} | filas CSV: {len(rows)}")


if __name__ == "__main__":
    main()
