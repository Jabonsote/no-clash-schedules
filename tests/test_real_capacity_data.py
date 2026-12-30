"""Pruebas sin red de la búsqueda verificada de capacidad, procedencia y PII (M2)."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

REAL_DIR = Path(__file__).resolve().parent.parent / "data" / "real"
CSV_PATH = REAL_DIR / "unam_fm_cupo_grupos_2017.csv"
JSON_PATH = REAL_DIR / "unam_fm_cupo_grupos_2017.json"
DOC_PATH = REAL_DIR / "fuentes_capacidad.md"

FUENTE_URL = "https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf"
FECHA_CONSULTA = "2026-12-29"
COLUMNAS_DATOS = (
    "bloque",
    "rango_horario",
    "grupo",
    "clave_asignatura",
    "asignatura",
    "cupo",
    "fecha_documento",
)
COLUMNAS_PROCEDENCIA = (
    "fuente_url",
    "institucion",
    "documento",
    "fecha_consulta",
    "licencia_o_nota",
)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MATRICULA_RE = re.compile(r"\b\d{8,12}\b")
CURP_RE = re.compile(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b")


def _leer_csv() -> list[dict[str, str]]:
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        assert tuple(reader.fieldnames or ()) == COLUMNAS_DATOS + COLUMNAS_PROCEDENCIA
        return list(reader)


def _leer_json() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def _sin_pii(texto: str) -> None:
    assert not EMAIL_RE.search(texto)
    assert not MATRICULA_RE.search(texto)
    assert not CURP_RE.search(texto)


def test_documento_declara_cuatro_campos_y_fecha_de_consulta() -> None:
    assert DOC_PATH.is_file()
    doc = DOC_PATH.read_text(encoding="utf-8")
    for campo in ("aforo", "cupo", "matrícula", "disponibilidad docente", "equipamiento"):
        assert campo.lower() in doc.lower(), f"Falta documentar '{campo}'"
    assert FECHA_CONSULTA in doc
    assert "SchoolInstance" in doc
    assert "una única fuente" in doc
    assert "No se infiere matrícula" in doc or "no se infieren" in doc.lower()
    for codigo in ("200", "403", "404", "504", "521"):
        assert codigo in doc


def test_documento_cita_urls_exactas_verificadas_y_no_verificables() -> None:
    doc = DOC_PATH.read_text(encoding="utf-8")
    urls_verificadas = (
        FUENTE_URL,
        "https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf",
        "https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf",
        "https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf",
        "https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf",
        "https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas",
        "https://www.ipn.mx/cultura/espacios/",
        "https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc",
    )
    for url in urls_verificadas:
        assert url in doc, f"Falta citar {url}"
    for url_no_verificable in (
        "https://www.siged.sep.gob.mx/SIGED/escuelas.html",
        "http://consulta.siiau.udg.mx/wco/sspseca.forma_consulta",
        "http://conaleptlahuac230.eninfinitum.mx/c7fd9d553a/activos/10580/DISPONIBILIDAD%20DE%20HORARIO%20MAESTROS.pdf",
    ):
        assert url_no_verificable in doc


def test_csv_y_json_existen_y_tienen_procedencia_completa() -> None:
    assert CSV_PATH.is_file() and JSON_PATH.is_file()
    filas = _leer_csv()
    datos = _leer_json()
    proc = datos["Procedencia"]
    assert set(proc) == set(COLUMNAS_PROCEDENCIA)
    assert proc["fuente_url"] == FUENTE_URL
    assert proc["fecha_consulta"] == FECHA_CONSULTA
    assert "Facultad de Medicina" in proc["institucion"]
    assert "RELACIÓN DE GRUPOS" in proc["documento"]
    assert "no declara licencia" in proc["licencia_o_nota"]

    for fila in filas:
        for campo in COLUMNAS_PROCEDENCIA:
            assert fila[campo] == proc[campo]


def test_formato_cupo_numerico_y_conteos_coinciden() -> None:
    filas = _leer_csv()
    datos = _leer_json()
    assert 1 <= len(filas) <= 60
    assert len(filas) == 60 == datos["conteos"]["filas"]
    assert len(datos["registros"]) == len(filas)

    cupos = []
    for fila, reg in zip(filas, datos["registros"], strict=True):
        assert {k: fila[k] for k in COLUMNAS_DATOS} == {
            k: str(reg[k]) for k in COLUMNAS_DATOS
        }
        assert reg["bloque"].isdigit() and 1 <= int(reg["bloque"]) <= 11
        assert re.fullmatch(r"\d{1,2}-\d{1,2}", reg["rango_horario"])
        assert reg["grupo"].isdigit() and len(reg["grupo"]) == 4
        assert reg["clave_asignatura"].isdigit() and len(reg["clave_asignatura"]) == 4
        assert reg["asignatura"].strip()
        assert isinstance(reg["cupo"], int) and reg["cupo"] > 0
        assert reg["fecha_documento"] in {"26/09/2017", "27/09/2017"}
        cupos.append(reg["cupo"])

    assert datos["conteos"]["cupo_min"] == min(cupos) == 40
    assert datos["conteos"]["cupo_max"] == max(cupos) == 40
    assert datos["conteos"]["cupos_distintos"] == [40]
    assert datos["conteos"]["grupos_distintos"] == len({f["grupo"] for f in filas})
    assert datos["conteos"]["asignaturas_distintas"] == len(
        {f["clave_asignatura"] for f in filas}
    )
    assert datos["formato"] == "no-clash-schedules/capacidad-real"
    assert datos["version"] == 1


def test_ausencia_total_de_pii_en_csv_json_y_documento() -> None:
    textos = (
        CSV_PATH.read_text(encoding="utf-8"),
        JSON_PATH.read_text(encoding="utf-8"),
        DOC_PATH.read_text(encoding="utf-8"),
    )
    for texto in textos:
        _sin_pii(texto)
        for nombre_fuente_ajena in ("ELIO AGUSTIN", "DAVID RIVERA", "JUAN PEREZ"):
            assert nombre_fuente_ajena not in texto
    assert "DOC-" not in CSV_PATH.read_text(encoding="utf-8")


def test_no_se_mezclan_planteles_ni_se_infiere_matricula() -> None:
    filas = _leer_csv()
    instituciones = {fila["institucion"] for fila in filas}
    assert len(instituciones) == 1
    assert "Facultad de Medicina" in next(iter(instituciones))
    for otra in ("CECyT", "CCH", "Facultad de Ingeniería"):
        assert otra not in next(iter(instituciones))

    datos = _leer_json()
    limitaciones = " ".join(datos["limitaciones"]).lower()
    assert "no matrícula observada" in limitaciones
    assert "aforo de aula" in limitaciones
    assert "día de la semana" in limitaciones
    assert "salón/aula" in limitaciones
    assert "matrícula" not in {k for reg in datos["registros"] for k in reg}
