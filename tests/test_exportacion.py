"""Pruebas de la exportación útil: CSV, iCalendar, reporte HTML e integración CLI."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pytest

from horarios_pareto import domain as D
from horarios_pareto.exportacion import MAX_ICS_OCTETS, REFERENCE_MONDAY, exportar_salidas
from horarios_pareto.kit import cli, load_config
from horarios_pareto.kit.adaptador import adaptar
from horarios_pareto.optimizer import build_cpsat_feasible

EXAMPLE = Path(__file__).resolve().parent.parent / "horarios_pareto" / "kit" / "ejemplos" / "hospital_guardias.json"
ARCHIVOS = {"horario_por_recurso.csv", "carga_por_actor.csv", "horario.ics", "reporte.html"}
RECURSO_HEADERS = [
    "Recurso", "Sede", "Día", "Bloque", "Hora",
    "Tarea/Asignatura", "Grupo", "Actor", "Participantes", "Turno",
]
CARGA_PREFIX = ["Actor", "Departamento/Área", "Lun", "Mar", "Mié", "Jue", "Vie", "Total semanal"]


def _unfold_ics(text: str) -> list[str]:
    """Despliega el plegado RFC 5545 para inspeccionar propiedades completas."""
    lines = text.replace("\r\n", "\n").split("\n")
    unfolded: list[str] = []
    for line in lines:
        if line.startswith((" ", "\t")) and unfolded:
            unfolded[-1] += line[1:]
        elif line:
            unfolded.append(line)
    return unfolded


@pytest.fixture(scope="module")
def hospital():
    """Instancia y horario factible reales sobre la plantilla de guardias."""
    instance = adaptar(load_config(EXAMPLE))
    schedule = build_cpsat_feasible(instance, time_limit=15.0)
    assert schedule is not None
    assert len(schedule.meetings) == len(instance.session_map())
    return instance, schedule


def test_exportar_salidas_genera_cuatro_archivos_validos(hospital, tmp_path):
    """Los cuatro archivos existen, son parseables y describen el mismo horario."""
    instance, schedule = hospital
    diff = [
        {
            "session_id": "G1-S1",
            "antes": {"dia": "Lun", "bloque": 0, "hora": "07:00-07:50", "aula": "CON-C1"},
            "despues": {"dia": "Mar", "bloque": 2, "hora": "09:00-09:50", "aula": "CON-N1"},
        }
    ]
    target = tmp_path / "salidas_anidadas"
    paths = exportar_salidas(
        schedule, instance, target, titulo="Guardias · Revisión", perfil="hospital", diff=diff
    )
    assert set(paths) == ARCHIVOS
    assert all(Path(path).is_file() for path in paths.values())

    with open(paths["horario_por_recurso.csv"], encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == RECURSO_HEADERS
        resource_rows = list(reader)
    assert len(resource_rows) == len(schedule.meetings)
    assert all(row["Día"] and row["Bloque"] and row["Hora"] for row in resource_rows)
    assert all(not row["Hora"].endswith("-") for row in resource_rows)

    with open(paths["carga_por_actor.csv"], encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames[: len(CARGA_PREFIX)] == CARGA_PREFIX
        assert reader.fieldnames[len(CARGA_PREFIX):] == [
            "Sedes", "Cambios de sede", "Detalle de sedes",
        ]
        carga_rows = list(reader)
    assert len(carga_rows) == len(instance.professors)
    name_to_id = {p.name: p.id for p in instance.professors}
    for row in carga_rows:
        day_sum = sum(int(row[day]) for day in ("Lun", "Mar", "Mié", "Jue", "Vie"))
        actor_id = name_to_id[row["Actor"]]
        assert day_sum == int(row["Total semanal"]) == sum(
            m.duration for m in schedule.meetings.values() if m.professor_id == actor_id
        )
        assert int(row["Sedes"]) >= 0
        assert int(row["Cambios de sede"]) >= 0

    ics_bytes = Path(paths["horario.ics"]).read_bytes()
    assert b"\r\n" in ics_bytes
    for physical in ics_bytes.decode("utf-8").split("\r\n"):
        assert len(physical.encode("utf-8")) <= MAX_ICS_OCTETS
    ics_text = ics_bytes.decode("utf-8")
    assert ics_text.startswith("BEGIN:VCALENDAR\r\n")
    assert "VERSION:2.0\r\n" in ics_text
    assert "PRODID:" in ics_text
    assert "CALSCALE:GREGORIAN\r\n" in ics_text
    assert ics_text.rstrip("\r\n").endswith("END:VCALENDAR")
    unfolded = _unfold_ics(ics_text)
    assert unfolded.count("BEGIN:VEVENT") == len(schedule.meetings)
    assert unfolded.count("END:VEVENT") == len(schedule.meetings)
    uids = [line for line in unfolded if line.startswith("UID:")]
    assert len(set(uids)) == len(schedule.meetings)
    assert sum(1 for line in unfolded if line.startswith("DTSTART:")) == len(schedule.meetings)
    assert sum(1 for line in unfolded if line.startswith("DTEND:")) == len(schedule.meetings)
    assert sum(1 for line in unfolded if line.startswith("SUMMARY:")) == len(schedule.meetings)
    assert sum(1 for line in unfolded if line.startswith("LOCATION:")) == len(schedule.meetings)
    assert sum(1 for line in unfolded if line.startswith("DESCRIPTION:")) == len(schedule.meetings)
    stamp = REFERENCE_MONDAY.strftime("%Y%m%d")
    assert any(line.startswith(f"DTSTART:{stamp}T") for line in unfolded)

    html_text = Path(paths["reporte.html"]).read_text(encoding="utf-8")
    assert "<!doctype html>" in html_text
    assert "<script" not in html_text.lower()
    assert "cdn" not in html_text.lower()
    assert "http://" not in html_text and "https://" not in html_text
    assert "fetch(" not in html_text
    assert "Cambios respecto al horario anterior" in html_text
    assert "G1-S1" in html_text
    assert "2026-01-05" in html_text
    assert "hospital" in html_text
    assert "sintéticos" in html_text and "reproducibles" in html_text
    assert str(len(schedule.meetings)) in html_text


def test_csv_escapa_formulas_y_conserva_negativos(tmp_path):
    """Prefija textos con = + - @ para evitar inyección, sin tocar negativos numéricos."""
    instance = D.SchoolInstance(
        id="kit-prueba",
        name="Prueba",
        rooms=[D.Room(id="R1", name="@Sala Formula", capacity=30, building="+Sede")],
        professors=[D.Professor(id="A1", name="=Actor", department="-Área")],
        courses=[D.Course(id="C1", name="=SUM(A1:A2)", semester=1, area="Área")],
        groups=[
            D.Group(
                id="=Grupo", course_id="C1", turno="M", professor_id="A1",
                enrollment=-5, min_enrollment=1, student_ids=(),
                sessions=(D.SessionSpec(id="S1"),),
            )
        ],
        students=[],
        events=[],
    )
    schedule = D.Schedule(
        instance_id=instance.id,
        meetings={"=Grupo-S1": D.Meeting("=Grupo-S1", "=Grupo", "A1", "R1", 0, 0)},
    )
    paths = exportar_salidas(schedule, instance, tmp_path)
    with open(paths["horario_por_recurso.csv"], encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    assert rows[0] == RECURSO_HEADERS
    cells = rows[1]
    assert cells[0] == "'@Sala Formula"
    assert cells[1] == "'+Sede"
    assert cells[5] == "'=SUM(A1:A2)"
    assert cells[6] == "'=Grupo"
    assert cells[7] == "'=Actor"
    assert cells[8] == "-5"  # negativo numérico legítimo, sin comilla
    assert cells[9] == "M"
    with open(paths["carga_por_actor.csv"], encoding="utf-8", newline="") as handle:
        carga = list(csv.reader(handle))
    assert carga[1][0] == "'=Actor"
    assert carga[1][1] == "'-Área"


def test_ics_escapa_y_pliega_caracteres_especiales(tmp_path):
    """Comas, punto y coma, barras invertidas y saltos de línea se escapan; 75 octetos máximo."""
    titulo = "Título con; coma, \\ barra y " + "ñ" * 60
    instance = D.SchoolInstance(
        id="kit-ics",
        name="Prueba ICS",
        rooms=[D.Room(id="R1", name="Sala, A; B\\C", capacity=10, building="Sede; Norte")],
        professors=[D.Professor(id="A1", name="Actor; Uno", department="Área")],
        courses=[D.Course(id="C1", name="Tarea, con; detalles\\y\nsalto", semester=1, area="Área")],
        groups=[
            D.Group(
                id="G1", course_id="C1", turno="M", professor_id="A1",
                enrollment=8, min_enrollment=1, student_ids=(),
                sessions=(D.SessionSpec(id="S1"),),
            )
        ],
        students=[],
        events=[],
    )
    schedule = D.Schedule(
        instance_id=instance.id,
        meetings={"G1-S1": D.Meeting("G1-S1", "G1", "A1", "R1", 2, 1)},
    )
    paths = exportar_salidas(schedule, instance, tmp_path, titulo=titulo)
    raw = Path(paths["horario.ics"]).read_bytes().decode("utf-8")
    unfolded = _unfold_ics(raw)
    summary = next(line for line in unfolded if line.startswith("SUMMARY:"))
    assert "\\," in summary and "\\;" in summary and "\\\\" in summary and "\\n" in summary
    location = next(line for line in unfolded if line.startswith("LOCATION:"))
    assert "Sala\\, A\\; B\\\\C" in location
    assert next(line for line in unfolded if line.startswith("DTSTART:")) == "DTSTART:20260107T080000"
    assert next(line for line in unfolded if line.startswith("DTEND:")) == "DTEND:20260107T085000"
    for physical in raw.split("\r\n"):
        assert len(physical.encode("utf-8")) <= MAX_ICS_OCTETS


def test_html_escapa_texto_y_muestra_diff(hospital, tmp_path):
    """Todo texto dinámico pasa por html.escape y la tabla de diff aparece."""
    instance, schedule = hospital
    diff = [{"session_id": "<sesion>", "antes": "<b>viejo</b>", "despues": "nuevo; ok"}]
    paths = exportar_salidas(
        schedule, instance, tmp_path,
        titulo="<img src=x onerror=alert(1)>", perfil="<script>alert(2)</script>", diff=diff,
    )
    text = Path(paths["reporte.html"]).read_text(encoding="utf-8")
    assert "<img" not in text and "<script>" not in text and "<b>viejo</b>" not in text
    assert "&lt;img src=x onerror=alert(1)&gt;" in text
    assert "&lt;script&gt;alert(2)&lt;/script&gt;" in text
    assert "&lt;b&gt;viejo&lt;/b&gt;" in text
    assert "<th scope=\"col\">Antes</th>" in text
    assert "<th scope=\"col\">Después</th>" in text


def test_cli_exportar_dir(hospital, tmp_path, monkeypatch, capsys):
    """El flag --exportar-dir escribe los cuatro archivos sin alterar el JSON del kit."""
    out_json = tmp_path / "guardias-horario.json"
    export_dir = tmp_path / "entregable"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "python3 -m horarios_pareto.kit",
            str(EXAMPLE),
            "--out", str(out_json),
            "--time-limit", "6.0",
            "--exportar-dir", str(export_dir),
        ],
    )
    cli.main()
    captured = capsys.readouterr().out
    assert "Exportación en:" in captured

    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["resumen"]["violaciones"] == 0
    assert payload["resumen"]["filas"] == len(hospital[1].meetings)
    assert {p.name for p in export_dir.iterdir()} == ARCHIVOS
    ics_text = (export_dir / "horario.ics").read_text(encoding="utf-8")
    assert _unfold_ics(ics_text).count("BEGIN:VEVENT") == payload["resumen"]["filas"]


def test_sin_exportar_dir_no_escribe_archivos(tmp_path, monkeypatch, capsys):
    """El comportamiento por defecto del CLI permanece intacto."""
    out_json = tmp_path / "sin-exportar.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["python3 -m horarios_pareto.kit", str(EXAMPLE), "--out", str(out_json), "--time-limit", "6.0"],
    )
    cli.main()
    captured = capsys.readouterr().out
    assert "Exportación en:" not in captured
    assert out_json.is_file()
    assert not (tmp_path / "horario.ics").exists()
