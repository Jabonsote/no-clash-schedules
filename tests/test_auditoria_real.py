"""Pruebas de la auditoría informativa sobre horarios públicos reales."""

from __future__ import annotations

import json
import re
from pathlib import Path

from horarios_pareto import auditoria_real as AR
from horarios_pareto import ingesta_real as IR

PROC = IR.PROCEDENCIA_UNAM_FI


def _ingesta(filas: list[dict]) -> IR.IngestaRealResult:
    """Construye una ingesta válida a partir de filas de prueba pequeñas."""
    crudos = [IR.RegistroHorarioReal(**fila, procedencia=PROC) for fila in filas]
    validos, descartadas = IR.validar_registros(crudos)
    assert descartadas == []
    return IR.IngestaRealResult(
        registros=validos,
        procedencia=PROC,
        filas_leidas=len(crudos),
        filas_validas=len(validos),
        descartadas=descartadas,
    )


def _fila(**cambios) -> dict:
    base = {
        "codigo": "1433",
        "asignatura": "ANALISIS NUMERICO",
        "grupo": "1",
        "dia": "Lun",
        "bloque": "07:00-09:00",
        "aula": "J205",
        "docente": "DOC-001",
    }
    base.update(cambios)
    return base


def test_carga_y_audita_57_filas_reales_sin_errores() -> None:
    desde_csv = IR.cargar_csv_real(IR.DATASET_CSV, PROC)
    desde_json = json.loads(IR.DATASET_JSON.read_text(encoding="utf-8"))
    reconstruidos = [
        IR.RegistroHorarioReal(**{**fila, "procedencia": PROC})
        for fila in desde_json["registros"]
    ]
    assert desde_csv.filas_leidas == desde_csv.filas_validas == 57
    assert reconstruidos == desde_csv.registros

    resultado = AR.auditar_registros(desde_csv)
    assert resultado.filas == resultado.filas_validas == 57
    assert resultado.procedencia == PROC.to_dict()
    assert len(resultado.hallazgos) == resultado.resumen["total"]
    assert resultado.resumen == {
        "sala_simultanea": 0,
        "docente_simultaneo": 0,
        "grupo_simultaneo": 0,
        "hora_fuera_de_rango": 0,
        "total": 0,
    }


def test_cobertura_declara_campos_verificados_y_no_disponibles() -> None:
    resultado = AR.auditar_registros(IR.cargar_csv_real(IR.DATASET_CSV, PROC))
    assert resultado.cobertura == {
        "dia": "verificado",
        "bloque": "verificado",
        "aula": "verificado",
        "docente_anonimizado": "verificado",
        "asignatura": "verificado",
        "grupo": "verificado",
        "aforo": "no_disponible_en_fuente",
        "matricula": "no_disponible_en_fuente",
        "disponibilidad_docente": "no_disponible_en_fuente",
        "prerrequisitos": "no_disponible_en_fuente",
        "equipamiento": "no_disponible_en_fuente",
    }
    assert "datos públicos reales de muestra" in resultado.nota
    assert "no hay" in resultado.nota.lower() or "sin datos personales" in resultado.nota
    assert "hallazgo sobre datos públicos, no validación institucional" in resultado.nota
    assert "optimizador" in resultado.nota
    for campo in AR.COBERTURA_NO_DISPONIBLE:
        assert campo in resultado.nota


def test_detecta_traslape_de_sala() -> None:
    ingesta = _ingesta(
        [
            _fila(),
            _fila(asignatura="BASES DE DATOS", grupo="2", docente="DOC-002"),
        ]
    )
    resultado = AR.auditar_registros(ingesta)
    assert resultado.resumen["sala_simultanea"] == 1
    assert resultado.resumen["total"] == 1
    hallazgo = resultado.hallazgos[0]
    assert hallazgo.tipo == "sala_simultanea"
    assert hallazgo.severidad == "alta"
    assert (hallazgo.dia, hallazgo.bloque) == ("Lun", "07:00-09:00")
    assert hallazgo.filas == [1, 2]
    assert "J205" in hallazgo.detalle


def test_detecta_traslape_de_docente_anonimizado() -> None:
    ingesta = _ingesta(
        [
            _fila(),
            _fila(asignatura="BASES DE DATOS", grupo="2", aula="B404"),
        ]
    )
    resultado = AR.auditar_registros(ingesta)
    assert resultado.resumen["docente_simultaneo"] == 1
    assert resultado.resumen["total"] == 1
    hallazgo = resultado.hallazgos[0]
    assert hallazgo.tipo == "docente_simultaneo"
    assert hallazgo.filas == [1, 2]
    assert "DOC-001" in hallazgo.detalle


def test_detecta_traslape_de_grupo() -> None:
    ingesta = _ingesta(
        [
            _fila(),
            _fila(aula="B404", docente="DOC-002", dia="Lun", bloque="07:00-09:00"),
        ]
    )
    resultado = AR.auditar_registros(ingesta)
    assert resultado.resumen["grupo_simultaneo"] == 1
    assert resultado.resumen["total"] == 1
    assert resultado.hallazgos[0].filas == [1, 2]


def test_no_confunde_filas_en_dias_o_bloques_distintos() -> None:
    ingesta = _ingesta(
        [
            _fila(),
            _fila(dia="Mar"),
            _fila(bloque="09:00-11:00"),
        ]
    )
    resultado = AR.auditar_registros(ingesta)
    assert resultado.resumen["total"] == 0


def test_detecta_hora_fuera_de_rango_sin_modificar_la_fuente() -> None:
    crudos = [
        IR.RegistroHorarioReal(**_fila(bloque="06:00-08:00")),
        IR.RegistroHorarioReal(**_fila(grupo="2", bloque="21:00-23:00")),
        IR.RegistroHorarioReal(**_fila(grupo="3", bloque="B3")),
    ]
    ingesta = IR.IngestaRealResult(
        registros=crudos,
        procedencia=PROC,
        filas_leidas=3,
        filas_validas=3,
        descartadas=[],
    )
    resultado = AR.auditar_registros(ingesta)
    assert resultado.resumen["hora_fuera_de_rango"] == 2
    assert [h.filas for h in resultado.hallazgos] == [[1], [2]]
    assert all(h.tipo == "hora_fuera_de_rango" and h.severidad == "media" for h in resultado.hallazgos)


def test_to_dict_es_serializable_y_sin_pii(tmp_path: Path) -> None:
    nombre_real = "ING. CARLOS ALBERTO ROSAS GUTIERREZ"
    ingesta = _ingesta(
        [
            _fila(docente=nombre_real),
            _fila(asignatura="BASES DE DATOS", grupo="2", aula="B404", docente=nombre_real),
        ]
    )
    resultado = AR.auditar_registros(ingesta)
    serializado = json.dumps(resultado.to_dict(), ensure_ascii=False, indent=2)
    datos = json.loads(serializado)
    assert set(datos) == {
        "procedencia",
        "filas",
        "filas_validas",
        "hallazgos",
        "cobertura",
        "resumen",
        "nota",
    }
    assert nombre_real not in serializado
    assert "ROSAS" not in serializado
    assert "CARLOS" not in serializado
    assert "@" not in serializado
    assert not re.search(r"\b\d{8,12}\b", serializado)
    destino = tmp_path / "auditoria.json"
    destino.write_text(serializado, encoding="utf-8")
    assert json.loads(destino.read_text(encoding="utf-8")) == datos


def test_main_genera_json_sin_pii_y_coincide_con_ingesta() -> None:
    AR.main()
    assert AR.AUDITORIA_JSON.is_file()
    texto = AR.AUDITORIA_JSON.read_text(encoding="utf-8")
    datos = json.loads(texto)
    assert datos["filas"] == datos["filas_validas"] == 57
    assert datos["procedencia"] == PROC.to_dict()
    assert datos["resumen"]["total"] == len(datos["hallazgos"])
    assert "@" not in texto
    assert not re.search(r"\b\d{8,12}\b", texto)
    assert not re.search(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b", texto)
    assert AR.auditar_registros(IR.cargar_csv_real(IR.DATASET_CSV, PROC)).to_dict() == datos
