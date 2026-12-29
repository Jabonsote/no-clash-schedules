"""Pruebas de la ingesta real verificable: parser, validación, PII y procedencia."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pytest

from horarios_pareto import ingesta_real as IR

PROC = IR.Procedencia(
    fuente_url="https://www.ssa.ingenieria.unam.mx/horarios.html",
    institucion="UNAM — Facultad de Ingeniería",
    documento="Fragmento de prueba",
    fecha_consulta="2026-12-28",
    licencia_o_nota="Uso académico con atribución",
)
CAMPOS = list(IR.COLUMNAS_CSV)


def _escribir_csv(path: Path, filas: list[dict]) -> Path:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CAMPOS)
        writer.writeheader()
        writer.writerows(filas)
    return path


def _fila(**cambios) -> dict:
    base = {
        "codigo": "1433",
        "asignatura": "ANALISIS NUMERICO",
        "grupo": "1",
        "dia": "Lun",
        "bloque": "B3",
        "aula": "J205",
        "docente": "DOC-001",
    }
    base.update(cambios)
    return base


def test_parser_carga_csv_y_cuenta_filas(tmp_path: Path) -> None:
    archivo = _escribir_csv(
        tmp_path / "muestra.csv",
        [
            _fila(),
            _fila(dia="Mie", bloque="07:00 a 09:00", grupo="2", aula="I302"),
            _fila(dia="Sab", grupo="3"),  # se descarta
        ],
    )
    res = IR.cargar_csv_real(archivo, PROC)
    assert res.filas_leidas == 3
    assert res.filas_validas == 2
    assert len(res.descartadas) == 1
    assert "Sab" in res.descartadas[0]
    assert res.registros[1].dia == "Mié"
    assert res.registros[1].bloque == "07:00-09:00"
    assert res.procedencia == PROC


def test_parser_rechaza_encabezado_incompleto(tmp_path: Path) -> None:
    archivo = tmp_path / "mal.csv"
    archivo.write_text("codigo,grupo\n1433,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="columnas"):
        IR.cargar_csv_real(archivo, PROC)


@pytest.mark.parametrize(
    "cambios",
    [
        {"dia": "Sab"},
        {"dia": "Dom"},
        {"dia": ""},
        {"bloque": "B9"},
        {"bloque": "10:00-09:00"},
        {"bloque": "25:00-26:00"},
        {"bloque": "mediodia"},
        {"codigo": ""},
        {"asignatura": ""},
        {"grupo": ""},
        {"aula": ""},
        {"codigo": "202612345"},  # matrícula
        {"aula": "correo@universidad.mx"},  # correo
        {"asignatura": "CAMP1 CURP GOMJ820514HDFRRN01"},  # CURP
        {"aula": "ING. JUAN PEREZ LOPEZ"},  # nombre de persona
    ],
)
def test_validacion_rechaza_filas_malas(cambios: dict) -> None:
    registro = IR.RegistroHorarioReal(**_fila(**cambios))
    validos, descartadas = IR.validar_registros([registro])
    assert validos == []
    assert len(descartadas) == 1
    # El motivo no debe filtrar el posible PII en el texto de descarte
    for secreto in ("202612345", "correo@universidad.mx", "GOMJ820514HDFRRN01", "JUAN PEREZ"):
        assert secreto not in descartadas[0]


def test_validacion_acepta_bloques_b0_a_b8_y_alias_de_dias() -> None:
    filas = [
        IR.RegistroHorarioReal(**_fila(dia=alias, bloque=f"B{b}"))
        for alias in ("Lun", "lunes", "Mar", "Mie", "Miercoles", "Jue", "Vie")
        for b in range(9)
    ]
    validos, descartadas = IR.validar_registros(filas)
    assert len(validos) == len(filas)
    assert descartadas == []
    assert {r.dia for r in validos} == set(IR.DAYS)


def test_anonimizacion_de_docentes_es_determinista_y_sin_nombres() -> None:
    nombre_real = "ING. CARLOS ALBERTO ROSAS GUTIERREZ"
    registros = [
        IR.RegistroHorarioReal(**_fila(docente=nombre_real)),
        IR.RegistroHorarioReal(**_fila(grupo="2", docente=nombre_real)),
        IR.RegistroHorarioReal(**_fila(grupo="3", docente="DOC-777")),
    ]
    validos, descartadas = IR.validar_registros(registros)
    assert descartadas == []
    assert len(validos) == 3
    assert re.fullmatch(r"DOC-\d{3}", validos[0].docente)
    assert validos[0].docente == validos[1].docente
    assert validos[2].docente == "DOC-777"
    serializado = json.dumps([r.to_dict() for r in validos], ensure_ascii=False)
    assert nombre_real not in serializado
    assert "ROSAS" not in serializado
    assert "CARLOS" not in serializado


def test_procedencia_se_propaga_y_round_trip_json(tmp_path: Path) -> None:
    origen = _escribir_csv(tmp_path / "in.csv", [_fila(), _fila(dia="Sab", grupo="2")])
    res = IR.cargar_csv_real(origen, PROC)
    assert all(r.procedencia == PROC for r in res.registros)

    destino = tmp_path / "out.json"
    IR.exportar_json(res, destino)
    data = json.loads(destino.read_text(encoding="utf-8"))
    assert data["Procedencia"] == PROC.to_dict()
    assert data["conteos"] == {"filas_leidas": 2, "filas_validas": 1, "descartadas": 1}
    assert len(data["registros"]) == 1
    assert data["registros"][0]["procedencia"] == PROC.to_dict()
    assert len(data["descartadas"]) == 1

    # Reconstrucción de registros a partir del JSON exportado
    reconstruidos = [
        IR.RegistroHorarioReal(
            **{**r, "procedencia": IR.Procedencia(**r["procedencia"])}
        )
        for r in data["registros"]
    ]
    assert reconstruidos == res.registros
    assert IR.Procedencia(**data["Procedencia"]) == res.procedencia


def test_dataset_real_incluido_carga_sin_errores_y_sin_pii() -> None:
    assert IR.DATASET_CSV.is_file(), "Falta el fragmento real verificado"
    res = IR.cargar_csv_real(IR.DATASET_CSV, IR.PROCEDENCIA_UNAM_FI)
    assert res.filas_leidas == res.filas_validas == 57
    assert res.descartadas == []
    assert 20 <= res.filas_validas <= 60
    assert {r.codigo for r in res.registros} == {"1433", "1644", "6644", "406"}
    assert all(r.procedencia == IR.PROCEDENCIA_UNAM_FI for r in res.registros)
    assert all(r.dia in IR.DAYS for r in res.registros)
    assert all(re.fullmatch(r"DOC-\d{3}", r.docente) for r in res.registros)
    assert IR.PROCEDENCIA_UNAM_FI.fecha_consulta == "2026-12-28"
    assert "https://www.ssa.ingenieria.unam.mx/horarios.html" in IR.PROCEDENCIA_UNAM_FI.fuente_url

    texto = IR.DATASET_CSV.read_text(encoding="utf-8")
    assert "@" not in texto  # sin correos electrónicos
    assert not re.search(r"\b\d{8,12}\b", texto)  # sin matrículas


def test_json_incluido_coincide_con_csv_y_main(tmp_path: Path) -> None:
    IR.main()  # regenera el JSON incluido de forma determinista
    res = IR.cargar_csv_real(IR.DATASET_CSV, IR.PROCEDENCIA_UNAM_FI)
    destino = tmp_path / "verificacion.json"
    IR.exportar_json(res, destino)
    assert json.loads(destino.read_text(encoding="utf-8")) == json.loads(
        IR.DATASET_JSON.read_text(encoding="utf-8")
    )
