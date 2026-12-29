"""Pruebas de importación masiva CSV con vista previa y mapeo asistido (P2).

Los dos CSV reales de ``data/real/`` se prueban **por separado**: pertenecen a
instituciones distintas y nunca deben mezclarse en una sola vista previa.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

from horarios_pareto import importador

ROOT = Path(__file__).resolve().parent.parent
REAL = ROOT / "data" / "real"
UNAM_FI = REAL / "unam_fi_2027_1.csv"
UNAM_FM = REAL / "unam_fm_cupo_grupos_2017.csv"

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MATRICULA_RE = re.compile(r"\b\d{8,12}\b")
CURP_RE = re.compile(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b")
DOC_RE = re.compile(r"^DOC-\d{3}$")


def _sin_pii(texto: str) -> None:
    assert not EMAIL_RE.search(texto)
    assert not MATRICULA_RE.search(texto)
    assert not CURP_RE.search(texto)


def test_contrato_api() -> None:
    columna = importador.ColumnaMapeada("materia", "asignatura", "disponible", "nota")
    assert columna.destino == "materia"
    assert columna.origen == "asignatura"
    assert columna.estado == "disponible"
    assert columna.nota == "nota"

    vista = importador.vista_previa_csv(UNAM_FI)
    assert isinstance(vista, importador.VistaPreviaImportacion)
    diccionario = vista.to_dict()
    assert set(diccionario) == {
        "filas_leidas",
        "mapeo",
        "cobertura",
        "bloqueante",
        "faltantes_criticos",
        "muestra",
        "recomendacion",
    }
    json.dumps(diccionario, ensure_ascii=False)
    assert all(set(c) == {"destino", "origen", "estado", "nota"} for c in diccionario["mapeo"])
    assert [c.destino for c in vista.mapeo] == list(importador.CAMPOS_DESTINO)
    assert {c.estado for c in vista.mapeo} <= {"disponible", "falta"}


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("a,b,c\n1,2,3\n", ","),
        ("CLAVE;ASIGNATURA;GRUPO\n1433;ANÁLISIS;1\n", ";"),
        ("codigo\tmateria\tgrupo\n1433\tANALISIS\t1\n", "\t"),
        ("clave|asignatura|grupo\n1433|ANALISIS|1\n", "|"),
        ("", ","),
        ("archivo roto sin delimitador\n\"sin cerrar\n1;2;3\n", ","),
    ],
)
def test_detectar_delimitador(texto: str, esperado: str) -> None:
    assert importador.detectar_delimitador(texto) == esperado


def test_mapear_columnas_bilingue_acentos_y_alias_personalizados() -> None:
    cabeceras = [
        "  CLAVE  ASIG. ",
        "Asignatura",
        "GRUPO",
        "DÍA",
        "HORA",
        "AULA",
        "DOCENTE",
        "Matrícula",
        "Capacidad",
    ]
    mapeo = {c.destino: c for c in importador.mapear_columnas(cabeceras)}
    assert {c.origen for c in mapeo.values() if c.estado == "disponible"} == set(cabeceras)
    assert mapeo["codigo"].origen == "  CLAVE  ASIG. "
    assert mapeo["dia"].origen == "DÍA"
    assert mapeo["cupo"].origen == "Matrícula"
    assert "confirmar semántica" in mapeo["cupo"].nota
    assert mapeo["aforo"].origen == "Capacidad"
    assert all(c.estado == "disponible" for c in mapeo.values())

    ingles = importador.mapear_columnas(
        ["course_code", "Subject", "Group", "Day", "Block", "Room", "Teacher", "Enrollment", "Capacity"]
    )
    assert {c.destino for c in ingles if c.estado == "disponible"} == set(
        importador.CAMPOS_DESTINO
    )

    personalizado = importador.mapear_columnas(
        ["ID_MATERIA", "GRUPO", "DIA", "BLOQUE"], {"materia": ["id_materia"]}
    )
    materia = next(c for c in personalizado if c.destino == "materia")
    assert materia.origen == "ID_MATERIA"
    with pytest.raises(ValueError, match="Destinos de alias desconocidos"):
        importador.mapear_columnas(["x"], {"campo_inexistente": ["x"]})


def test_mapear_columnas_marca_duplicadas_sin_inventar() -> None:
    mapeo = {c.destino: c for c in importador.mapear_columnas(["Materia", "ASIGNATURA", "Grupo"])}
    assert mapeo["materia"].origen == "Materia"
    assert "duplicada" in mapeo["materia"].nota
    assert mapeo["dia"].estado == "falta"
    assert mapeo["dia"].origen is None


def test_vista_previa_unam_fi_real_por_separado() -> None:
    vista = importador.vista_previa_csv(UNAM_FI)
    assert vista.filas_leidas == 57
    assert vista.bloqueante is False
    assert vista.faltantes_criticos == []
    disponibles = {c.destino: c.origen for c in vista.mapeo if c.estado == "disponible"}
    assert disponibles == {
        "codigo": "codigo",
        "materia": "asignatura",
        "grupo": "grupo",
        "dia": "dia",
        "bloque": "bloque",
        "salon": "aula",
        "profesor": "docente",
    }
    assert all(vista.cobertura[campo] == 100.0 for campo in disponibles)
    assert vista.cobertura["cupo"] == 0.0
    assert vista.cobertura["aforo"] == 0.0
    assert len(vista.muestra) == 3
    assert vista.muestra[0] == {
        "codigo": "1433",
        "materia": "ANALISIS NUMERICO",
        "grupo": "1",
        "dia": "Lun",
        "bloque": "07:00-09:00",
        "salon": "J205",
        "profesor": "DOC-001",
    }
    assert all(DOC_RE.fullmatch(fila["profesor"]) for fila in vista.muestra)
    texto = json.dumps(vista.to_dict(), ensure_ascii=False)
    _sin_pii(texto)
    assert "puente_mexico" in vista.recomendacion
    assert "Group.enrollment" in vista.recomendacion
    assert "Room.capacity" in vista.recomendacion
    # Nunca mezclar con el fragmento de UNAM FM.
    assert "1122" not in texto
    assert '"cupo": "40"' not in texto


def test_vista_previa_unam_fm_real_por_separado() -> None:
    vista = importador.vista_previa_csv(UNAM_FM)
    assert vista.filas_leidas == 60
    assert vista.bloqueante is True
    assert vista.faltantes_criticos == ["dia"]
    disponibles = {c.destino: c.origen for c in vista.mapeo if c.estado == "disponible"}
    assert disponibles == {
        "codigo": "clave_asignatura",
        "materia": "asignatura",
        "grupo": "grupo",
        "bloque": "bloque",
        "cupo": "cupo",
    }
    assert all(vista.cobertura[campo] == 100.0 for campo in disponibles)
    assert vista.cobertura["dia"] == 0.0
    assert vista.cobertura["salon"] == 0.0
    assert vista.cobertura["profesor"] == 0.0
    assert vista.cobertura["aforo"] == 0.0
    assert len(vista.muestra) == 3
    assert vista.muestra[0] == {
        "codigo": "1122",
        "materia": "BIOQUIMICA Y BIOLOGIA MOLECULAR",
        "grupo": "1101",
        "bloque": "1",
        "cupo": "40",
    }
    texto = json.dumps(vista.to_dict(), ensure_ascii=False)
    _sin_pii(texto)
    assert "cupo autorizado" in vista.recomendacion
    assert "no matrícula" in vista.recomendacion
    assert "puente_mexico" in vista.recomendacion
    # Nunca mezclar con el fragmento de UNAM FI.
    assert "1433" not in texto
    assert "ANALISIS NUMERICO" not in texto
    assert "J205" not in texto


def test_csv_punto_y_coma_acentos_anonimizacion_y_cobertura_parcial(tmp_path: Path) -> None:
    archivo = tmp_path / "plantel_acentos.csv"
    archivo.write_text(
        "CLAVE ASIG.;ASIGNATURA;GRUPO;DÍA;HORA;AULA;DOCENTE\n"
        "101;CÁLCULO;A;LUNES;07:00 a 09:00;A101;ING. MARÍA GARCÍA LÓPEZ\n"
        "102;ÁLGEBRA;B;MIÉ;09:00-11:00;;Dra. Ana Torres Ruiz\n"
        "103;FÍSICA;C;Vie;11:00-13:00;C202;DOC-001\n",
        encoding="utf-8-sig",
    )
    vista = importador.vista_previa_csv(archivo)
    assert vista.filas_leidas == 3
    assert vista.bloqueante is False
    assert vista.faltantes_criticos == []
    assert vista.cobertura["salon"] == 66.7
    assert vista.cobertura["materia"] == 100.0
    assert len(vista.muestra) == 3
    assert vista.muestra[0]["dia"] == "Lun"
    assert vista.muestra[0]["bloque"] == "07:00-09:00"
    assert vista.muestra[1]["dia"] == "Mié"
    assert vista.muestra[1]["salon"] == ""
    nombres = [fila["profesor"] for fila in vista.muestra]
    assert all(DOC_RE.fullmatch(n) for n in nombres)
    assert importador._normalizar_valor("profesor", "ING. MARÍA GARCÍA LÓPEZ") == nombres[0]
    assert importador._normalizar_valor("profesor", "Dra. Ana Torres Ruiz") == nombres[1]
    assert importador._normalizar_valor("profesor", "DOC-001") == "DOC-001"
    texto = json.dumps(vista.to_dict(), ensure_ascii=False)
    assert "GARCÍA" not in texto and "Torres" not in texto
    _sin_pii(texto)


def test_redaccion_de_pii_en_campo_no_docente(tmp_path: Path) -> None:
    archivo = tmp_path / "pii.csv"
    archivo.write_text(
        "clave,asignatura,grupo,dia,bloque,aula,docente\n"
        "101,MATERIA,1,Lun,07:00-09:00,profesor@universidad.mx,DOC-001\n",
        encoding="utf-8",
    )
    vista = importador.vista_previa_csv(archivo)
    assert vista.muestra[0]["salon"] == "[REDACTADO]"
    _sin_pii(json.dumps(vista.to_dict(), ensure_ascii=False))


@pytest.mark.parametrize("contenido", ["", "\n\n", "sin_encabezado\n\"sin cerrar\n1;2;3\n"])
def test_csv_vacio_o_mal_formado_es_bloqueante_y_no_explota(
    tmp_path: Path, contenido: str
) -> None:
    archivo = tmp_path / "roto.csv"
    archivo.write_text(contenido, encoding="utf-8")
    vista = importador.vista_previa_csv(archivo)
    assert vista.bloqueante is True
    assert vista.faltantes_criticos == list(importador.CAMPOS_CRITICOS)
    assert vista.muestra == []
    assert all(v == 0.0 for v in vista.cobertura.values())
    assert "Semáforo en rojo" in vista.recomendacion


def test_cli_imprime_semasforo_tabla_muestra_y_json(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["importador", str(UNAM_FM)])
    importador.main()
    salida = capsys.readouterr().out
    assert "Semáforo: ROJO (bloqueante)" in salida
    assert "filas leídas: 60" in salida
    assert "Campo → origen → estado → cobertura" in salida
    assert "Faltantes críticos: dia" in salida
    assert "BIOQUIMICA Y BIOLOGIA MOLECULAR" in salida
    assert "Recomendación:" in salida

    monkeypatch.setattr(sys, "argv", ["importador", str(UNAM_FI), "--json"])
    importador.main()
    cargado = json.loads(capsys.readouterr().out)
    assert cargado["filas_leidas"] == 57
    assert cargado["bloqueante"] is False
    assert cargado["faltantes_criticos"] == []
