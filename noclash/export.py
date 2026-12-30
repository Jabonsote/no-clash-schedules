"""Exportación útil de horarios: del JSON del solver a artefactos para personas reales.

Un solver no termina en un JSON: termina en el CSV que abre la coordinadora, el
calendario que importa al celular y el reporte que firma la dirección. Este módulo
traduce un ``Schedule`` ya resuelto a cuatro archivos autocontenidos, sin red y sin
suponer nada que no esté en la instancia.

Los archivos conservan los identificadores del dominio y etiquetas legibles en español.
Las fechas del ``.ics`` son una semana de referencia genérica (lunes 2026-01-05):
el horario describe la repetición semanal, no un calendario de un ciclo escolar real.
Los datos del proyecto son sintéticos y no contienen nombres reales de personas.
"""

from __future__ import annotations

import csv
import html
import re
from datetime import date
from itertools import pairwise
from pathlib import Path
from typing import Any

from noclash.domain import Meeting, Schedule, SchoolInstance
from noclash.validator import validate

REFERENCE_MONDAY = date(2026, 1, 5)
DTSTAMP = "20260105T000000Z"
PRODID = "-//No-Clash Schedules//Exportación de horarios//ES"
MAX_ICS_OCTETS = 75

RECURSO_HEADERS = (
    "Recurso",
    "Sede",
    "Día",
    "Bloque",
    "Hora",
    "Tarea/Asignatura",
    "Grupo",
    "Actor",
    "Participantes",
    "Turno",
)
CARGA_HEADERS = (
    "Actor",
    "Departamento/Área",
    "Lun",
    "Mar",
    "Mié",
    "Jue",
    "Vie",
    "Total semanal",
    "Sedes",
    "Cambios de sede",
    "Detalle de sedes",
)

_FORMULA_PREFIXES = frozenset("=+-@")
_NEGATIVE_NUMBER = re.compile(r"^-(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


def _cell(value: Any) -> str:
    """Devuelve un valor apto para CSV, neutralizando fórmulas sin dañar negativos.

    Excel/Sheets interpretan celdas que empiezan por ``=``, ``+``, ``-`` o ``@``
    como fórmulas. Se antepone una comilla simple a los textos sospechosos; los
    números negativos legítimos (``-3``, ``-2.5``) se conservan intactos.
    """
    text = "" if value is None else str(value)
    probe = text.lstrip(" \t\r\n")
    if probe[:1] in _FORMULA_PREFIXES and not _NEGATIVE_NUMBER.fullmatch(probe):
        return "'" + text
    return text


def _write_csv(path: Path, headers: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(headers)
        for row in rows:
            writer.writerow([_cell(row.get(header, "")) for header in headers])


def _day_name(instance: SchoolInstance, day: int) -> str:
    if 0 <= day < len(instance.days):
        return str(instance.days[day])
    return str(day)


def _time_range(instance: SchoolInstance, meeting: Meeting) -> str:
    start = instance.block_times.get(meeting.block, ("", ""))[0]
    end = instance.block_times.get(meeting.end_block, ("", ""))[1]
    return f"{start}-{end}" if start and end else ""


def _session_rows(instance: SchoolInstance, schedule: Schedule) -> list[dict[str, Any]]:
    """Una fila por sesión, ordenada por recurso → día → bloque."""
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    groups = instance.group_map()
    meetings = sorted(
        schedule.meetings.values(),
        key=lambda m: (
            (rooms[m.room_id].name if m.room_id in rooms else m.room_id),
            m.day,
            m.block,
            m.session_id,
        ),
    )
    rows: list[dict[str, Any]] = []
    for meeting in meetings:
        room = rooms.get(meeting.room_id)
        group = groups.get(meeting.group_id)
        course = courses.get(group.course_id) if group else None
        professor = professors.get(meeting.professor_id)
        rows.append(
            {
                "Recurso": room.name if room else meeting.room_id,
                "Sede": room.building if room else "",
                "Día": _day_name(instance, meeting.day),
                "Bloque": f"B{meeting.block}",
                "Hora": _time_range(instance, meeting),
                "Tarea/Asignatura": course.name if course else (group.id if group else meeting.group_id),
                "Grupo": meeting.group_id,
                "Actor": professor.name if professor else meeting.professor_id,
                "Participantes": group.enrollment if group else "",
                "Turno": group.turno if group else "",
                "_session_id": meeting.session_id,
                "_room_id": meeting.room_id,
                "_actor_id": meeting.professor_id,
            }
        )
    return rows


def _carga_rows(instance: SchoolInstance, schedule: Schedule) -> list[dict[str, Any]]:
    """Bloques asignados por día y actor, sedes distintas y cambios entre bloques contiguos."""
    rooms = instance.room_map()
    days = instance.days[:5]
    by_actor: dict[str, dict[int, dict[int, str]]] = {p.id: {} for p in instance.professors}
    sites_by_actor: dict[str, set[str]] = {p.id: set() for p in instance.professors}

    for meeting in schedule.meetings.values():
        actor_id = meeting.professor_id
        per_day = by_actor.setdefault(actor_id, {})
        building = rooms[meeting.room_id].building if meeting.room_id in rooms else ""
        slots = per_day.setdefault(meeting.day, {})
        for block in meeting.blocks:
            slots[block] = building
        if building:
            sites_by_actor.setdefault(actor_id, set()).add(building)

    rows: list[dict[str, Any]] = []
    for professor in sorted(instance.professors, key=lambda p: (p.name, p.id)):
        per_day = by_actor.get(professor.id, {})
        sites = sorted(sites_by_actor.get(professor.id, set()))
        changes = 0
        for slots in per_day.values():
            blocks = sorted(slots)
            for earlier, later in pairwise(blocks):
                if later == earlier + 1 and slots[earlier] != slots[later]:
                    changes += 1
        day_counts = [len(per_day.get(index, {})) for index in range(len(days))]
        row: dict[str, Any] = {
            "Actor": professor.name or professor.id,
            "Departamento/Área": professor.department,
            "Total semanal": sum(day_counts),
            "Sedes": len(sites),
            "Cambios de sede": changes,
            "Detalle de sedes": " | ".join(sites),
        }
        for index, label in enumerate(days):
            row[str(label)] = day_counts[index] if index < len(day_counts) else 0
        rows.append(row)
    return rows


def _ics_escape(text: Any) -> str:
    """Escapa texto iCalendar (RFC 5545 §3.3.11) en el orden correcto."""
    return (
        str(text if text is not None else "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "\\n")
    )


def _fold_line(line: str, limit: int = MAX_ICS_OCTETS) -> list[str]:
    """Pliega una línea a ``limit`` octetos sin partir caracteres UTF-8."""
    chunks: list[str] = []
    current = ""
    current_bytes = 0
    for char in line:
        char_bytes = len(char.encode("utf-8"))
        cap = limit if not chunks else limit - 1  # la continuación lleva un espacio inicial
        if current and current_bytes + char_bytes > cap:
            chunks.append(current)
            current = char
            current_bytes = char_bytes
        else:
            current += char
            current_bytes += char_bytes
    if current or not chunks:
        chunks.append(current)
    return [chunks[0], *(f" {chunk}" for chunk in chunks[1:])]


def _ics_time(text: str) -> str:
    """Convierte ``HH:MM`` (o ``HH:MM:SS``) en ``HHMMSS`` para iCalendar."""
    digits = re.sub(r"\D", "", text)
    if len(digits) >= 6:
        return digits[:6]
    if len(digits) == 4:
        return digits + "00"
    return "000000"


def _ics_datetime(day: date, clock: str) -> str:
    """Combina la fecha de referencia con la hora del bloque en formato iCalendar."""
    return f"{day.strftime('%Y%m%d')}T{_ics_time(clock)}"


def _ics_content(
    instance: SchoolInstance,
    schedule: Schedule,
    titulo: str,
    perfil: str,
) -> str:
    """Construye el VCALENDAR completo con CRLF y líneas plegadas a 75 octetos."""
    rooms = instance.room_map()
    professors = instance.professor_map()
    courses = instance.course_map()
    groups = instance.group_map()
    profile_label = perfil.strip() or "reglas base H01–H30"

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{_ics_escape(PRODID)}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_ics_escape(titulo)}",
    ]
    meetings = sorted(
        schedule.meetings.values(),
        key=lambda m: (m.day, m.block, m.room_id, m.session_id),
    )
    for meeting in meetings:
        room = rooms.get(meeting.room_id)
        group = groups.get(meeting.group_id)
        course = courses.get(group.course_id) if group else None
        professor = professors.get(meeting.professor_id)
        subject = course.name if course else (group.id if group else meeting.group_id)
        location = " · ".join(
            part for part in (room.name if room else meeting.room_id, room.building if room else "") if part
        )
        description = "\n".join(
            part
            for part in (
                f"Tarea/Asignatura: {subject}",
                f"Grupo: {meeting.group_id}",
                f"Actor: {professor.name if professor else meeting.professor_id}",
                f"Participantes: {group.enrollment if group else ''}",
                f"Turno: {group.turno if group else ''}",
                f"Bloque: B{meeting.block} ({_time_range(instance, meeting)})",
                f"Perfil: {profile_label}",
                f"Instancia: {instance.id}",
                "Semana de referencia: lunes 2026-01-05; datos sintéticos, no fecha real.",
            )
            if part
        )
        day = REFERENCE_MONDAY.fromordinal(REFERENCE_MONDAY.toordinal() + meeting.day)
        start = instance.block_times.get(meeting.block, ("00:00", "00:00"))[0]
        end = instance.block_times.get(meeting.end_block, ("00:00", "00:00"))[1]
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{_ics_escape(f'{meeting.session_id}@no-clash-schedules.local')}",
                f"DTSTAMP:{DTSTAMP}",
                f"DTSTART:{_ics_datetime(day, start)}",
                f"DTEND:{_ics_datetime(day, end)}",
                f"SUMMARY:{_ics_escape(f'{subject} ({meeting.group_id})')}",
                f"LOCATION:{_ics_escape(location)}",
                f"DESCRIPTION:{_ics_escape(description)}",
                "END:VEVENT",
            ]
        )
    lines.append("END:VCALENDAR")
    folded = [folded_line for line in lines for folded_line in _fold_line(line)]
    return "\r\n".join(folded) + "\r\n"


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _table(headers: tuple[str, ...] | list[str], rows: list[list[Any]]) -> str:
    """Tabla HTML sobria con todo el contenido escapado."""
    head = "".join(f"<th scope=\"col\">{_e(h)}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{_e(cell)}</td>" for cell in row) + "</tr>" for row in rows
    )
    return f'<div class="tabla-scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _fmt_value(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, dict):
        if any(key in value for key in ("dia", "bloque", "hora", "aula", "docente")):
            pieces = []
            if value.get("dia"):
                pieces.append(str(value["dia"]))
            if str(value.get("bloque", "")) not in ("", "-1"):
                pieces.append(f"B{value['bloque']}")
            if value.get("hora"):
                pieces.append(str(value["hora"]))
            if value.get("aula"):
                pieces.append(str(value["aula"]))
            if value.get("docente"):
                pieces.append(str(value["docente"]))
            return " · ".join(pieces) if pieces else "—"
        return " | ".join(f"{key}: {val}" for key, val in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(str(item) for item in value)
    return str(value)


def _diff_section(diff: list[dict]) -> str:
    """Representa el diff (p. ej. de shadow_mode) o entradas genéricas clave/valor."""
    if not diff:
        return ""
    has_movements = any("antes" in entry or "despues" in entry for entry in diff)
    if has_movements:
        extra_keys = sorted(
            {
                key
                for entry in diff
                for key in entry
                if key not in ("session_id", "antes", "despues")
            }
        )
        headers = ["Sesión", "Antes", "Después", *extra_keys]
        rows = [
            [
                entry.get("session_id", entry.get("sesion", entry.get("group_id", ""))),
                _fmt_value(entry.get("antes")),
                _fmt_value(entry.get("despues")),
                *[_fmt_value(entry.get(key)) for key in extra_keys],
            ]
            for entry in diff
        ]
    else:
        headers = sorted({key for entry in diff for key in entry})
        rows = [[_fmt_value(entry.get(key)) for key in headers] for entry in diff]
    return (
        '<section id="diff"><h2>Cambios respecto al horario anterior</h2>'
        "<p>Estas son las diferencias registradas antes de publicar: cada movimiento "
        "se revisa con personas, no se aplica en silencio.</p>"
        f"{_table(headers, rows)}</section>"
    )


def _html_content(
    instance: SchoolInstance,
    schedule: Schedule,
    rows: list[dict[str, Any]],
    titulo: str,
    perfil: str,
    diff: list[dict] | None,
) -> str:
    """Página autocontenida y responsive, sin CDN, fetch ni scripts."""
    report = validate(instance, schedule)
    violations = len(report.violations)
    resources = len({row["_room_id"] for row in rows})
    actors = len({row["_actor_id"] for row in rows})
    profile_label = perfil.strip() or "Reglas base H01–H30 (sin perfil declarado)"
    diff_section = _diff_section(diff or [])

    assignment_rows = [
        [
            row["Recurso"],
            row["Sede"],
            row["Día"],
            row["Bloque"],
            row["Hora"],
            row["Tarea/Asignatura"],
            row["Grupo"],
            row["Actor"],
            row["Participantes"],
            row["Turno"],
        ]
        for row in rows
    ]
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(titulo)} · No-Clash Schedules</title>
<style>
:root {{ --tinta: #1c2430; --suave: #566274; --linea: #dde3ea; --fondo: #f6f8fa; --acento: #145369; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font: 16px/1.6 system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--tinta); background: var(--fondo); }}
.hero {{ background: #123847; color: #f4f8fa; padding: 2.5rem 1.25rem; }}
.hero-inner, main, footer {{ max-width: 1100px; margin: 0 auto; }}
.hero h1 {{ margin: 0 0 .5rem; font-size: clamp(1.6rem, 3.5vw, 2.5rem); line-height: 1.2; }}
.hero p {{ margin: .35rem 0; max-width: 70ch; color: #d9e8ef; }}
main {{ padding: 1.5rem 1.25rem 3rem; }}
section {{ background: #fff; border: 1px solid var(--linea); border-radius: 10px; padding: 1.25rem 1.5rem; margin-bottom: 1.25rem; }}
h2 {{ margin: 0 0 .6rem; font-size: 1.25rem; color: var(--acento); }}
p {{ margin: .4rem 0; }}
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .75rem; margin-top: 1rem; }}
.kpi {{ border: 1px solid var(--linea); border-radius: 8px; padding: .85rem; background: #fbfcfd; }}
.kpi strong {{ display: block; font-size: 1.7rem; color: var(--acento); }}
.kpi span {{ color: var(--suave); font-size: .85rem; }}
.tabla-scroll {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; font-size: .88rem; }}
th, td {{ text-align: left; padding: .5rem .65rem; border-bottom: 1px solid var(--linea); white-space: nowrap; }}
th {{ background: #eef3f6; color: var(--tinta); position: sticky; top: 0; }}
tbody tr:nth-child(even) {{ background: #fafbfc; }}
.nota {{ border-left: 4px solid var(--acento); background: #f1f6f8; }}
footer {{ padding: 0 1.25rem 2rem; color: var(--suave); font-size: .85rem; }}
@media (max-width: 720px) {{ .hero {{ padding: 1.5rem 1rem; }} section {{ padding: 1rem; }} th, td {{ font-size: .82rem; }} }}
</style>
</head>
<body>
<header class="hero"><div class="hero-inner">
<h1>{_e(titulo)}</h1>
<p>Un solver no termina en un JSON: termina en el CSV que abre la coordinadora,
el calendario que importa al celular y el reporte que firma la dirección.</p>
</div></header>
<main>
<section id="contexto">
<h2>Qué se generó</h2>
<p>Instancia <strong>{_e(instance.name or instance.id)}</strong> ({_e(instance.id)}),
estrategia <strong>{_e(schedule.strategy or "sin etiqueta")}</strong>,
perfil <strong>{_e(profile_label)}</strong>.</p>
<p>Se publican cuatro archivos: <code>horario_por_recurso.csv</code> para la operación diaria,
<code>carga_por_actor.csv</code> para revisar sobrecarga y traslados,
<code>horario.ics</code> para importar a un calendario y este <code>reporte.html</code>
para documentar la entrega.</p>
</section>
<section id="kpis">
<h2>KPIs de la solución</h2>
<div class="kpis">
<div class="kpi"><strong>{len(rows)}</strong><span>sesiones asignadas</span></div>
<div class="kpi"><strong>{resources}</strong><span>recursos utilizados</span></div>
<div class="kpi"><strong>{actors}</strong><span>actores con carga</span></div>
<div class="kpi"><strong>{violations}</strong><span>violaciones H01–H30 ({report.hard_checked} reglas)</span></div>
<div class="kpi"><strong>{_e(perfil.strip() or "base")}</strong><span>perfil aplicado</span></div>
</div>
</section>
<section id="asignaciones">
<h2>Asignaciones por sesión</h2>
<p>Ordenadas por recurso, día y bloque; los bloques B0–B8 corresponden a los horarios
declarados en la instancia.</p>
{_table(RECURSO_HEADERS, assignment_rows)}
</section>
{diff_section}
<section id="nota" class="nota">
<h2>Nota clara sobre los datos</h2>
<p>Los datos de este proyecto son <strong>sintéticos y reproducibles</strong>: no representan
personas, instituciones ni horarios reales, y no contienen información personal.</p>
<p>El archivo <code>horario.ics</code> usa la semana genérica que empieza el lunes
<strong>2026-01-05</strong> como referencia: sirve para importar y revisar la estructura
semanal, no como calendario de una fecha real de clases ni de guardias.</p>
<p>El perfil declarado es <strong>{_e(profile_label)}</strong>; los conteos de arriba se
calculan sobre la solución entregada, sin estimaciones.</p>
</section>
</main>
<footer>Generado por No-Clash Schedules · documento autocontenido, sin conexión a red.</footer>
</body>
</html>
"""


def exportar_salidas(
    schedule: Schedule,
    instance: SchoolInstance,
    directorio: str | Path,
    *,
    titulo: str = "Horario generado",
    perfil: str = "",
    diff: list[dict] | None = None,
) -> dict[str, str]:
    """Escribe los cuatro artefactos útiles del horario y devuelve ``{archivo: ruta}``.

    No modifica ``schedule`` ni ``instance``; crea ``directorio`` si no existe.
    El ``diff`` acepta tanto las entradas de ``shadow_mode`` (``session_id``,
    ``antes``, ``despues``) como diccionarios genéricos de cambios.
    """
    target = Path(directorio)
    target.mkdir(parents=True, exist_ok=True)

    rows = _session_rows(instance, schedule)
    carga = _carga_rows(instance, schedule)
    paths: dict[str, str] = {}

    csv_recurso = target / "horario_por_recurso.csv"
    _write_csv(csv_recurso, RECURSO_HEADERS, rows)
    paths["horario_por_recurso.csv"] = str(csv_recurso)

    csv_carga = target / "carga_por_actor.csv"
    carga_headers = tuple(CARGA_HEADERS[: 3 + len(instance.days[:5])]) + CARGA_HEADERS[8:]
    _write_csv(csv_carga, carga_headers, carga)
    paths["carga_por_actor.csv"] = str(csv_carga)

    ics_path = target / "horario.ics"
    ics_path.write_bytes(_ics_content(instance, schedule, titulo, perfil).encode("utf-8"))
    paths["horario.ics"] = str(ics_path)

    html_path = target / "reporte.html"
    html_path.write_text(
        _html_content(instance, schedule, rows, titulo, perfil, diff),
        encoding="utf-8",
    )
    paths["reporte.html"] = str(html_path)
    return paths


def export_outputs(schedule, instance, out_dir="outputs", title="Schedule", profile="default", diff=None):
    """English alias for exportar_salidas."""
    return exportar_salidas(schedule, instance, out_dir, titulo=title, perfil=profile, diff=diff)
