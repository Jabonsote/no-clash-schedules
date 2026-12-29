"""Pruebas del puente honesto entre fuentes mexicanas y SchoolInstance (N1)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from horarios_pareto import puente_mexico

ROOT = Path(__file__).resolve().parent.parent
SALIDA = ROOT / "data" / "real" / "puente_mexico.json"
DOCS = ROOT / "docs" / "PUENTE-REAL-MEXICO.md"

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MATRICULA_RE = re.compile(r"\b\d{8,12}\b")
CURP_RE = re.compile(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b")
ESTADOS = {"disponible_en_algunos_documentos", "falta"}


def _sin_pii(texto: str) -> None:
    assert not EMAIL_RE.search(texto)
    assert not MATRICULA_RE.search(texto)
    assert not CURP_RE.search(texto)


def test_contrato_api_y_por_defecto_pais() -> None:
    fuente = puente_mexico.FuenteReal(
        institucion="UNAM · prueba",
        url="https://example.org",
        documento="doc",
        fecha_consulta="2026-12-29",
        campos={},
        filas=0,
        archivo_local="data/real/README.md",
        hallazgos=[],
        nota="nota",
    )
    assert fuente.pais == "México"
    assert set(fuente.to_dict()) == {
        "institucion",
        "pais",
        "url",
        "documento",
        "fecha_consulta",
        "campos",
        "filas",
        "archivo_local",
        "hallazgos",
        "nota",
    }


def test_construir_puente_devuelve_fuentes_mexicanas_con_procedencia() -> None:
    resultado = puente_mexico.construir_puente()
    assert len(resultado.fuentes) >= 2
    for fuente in resultado.fuentes:
        assert fuente.pais == "México"
        assert fuente.institucion.strip()
        assert fuente.url.startswith(("http://", "https://"))
        assert fuente.documento.strip()
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", fuente.fecha_consulta)
        assert isinstance(fuente.filas, int) and fuente.filas >= 0
        assert fuente.archivo_local.startswith("data/real/")
        assert fuente.nota.strip()
        assert isinstance(fuente.hallazgos, list) and fuente.hallazgos
        assert set(fuente.campos) == set(puente_mexico.CAMPOS_CANONICOS)
        assert set(fuente.campos.values()) <= {
            puente_mexico.VERIFICADO,
            puente_mexico.NO_DISPONIBLE,
        }

    nombres = [f.institucion for f in resultado.fuentes]
    assert len(set(nombres)) == len(nombres), "Cada fuente debe ser una institución/documento aparte"
    assert any("Facultad de Ingeniería" in n for n in nombres)
    assert any("Facultad de Medicina" in n for n in nombres)
    assert any("CECyT 6" in n for n in nombres)


def test_fuentes_tabulares_conservan_filas_y_procedencia_real() -> None:
    resultado = puente_mexico.construir_puente()
    fi = next(f for f in resultado.fuentes if f.archivo_local.endswith("unam_fi_2027_1.csv"))
    fm = next(
        f for f in resultado.fuentes if f.archivo_local.endswith("unam_fm_cupo_grupos_2017.csv")
    )
    assert fi.filas == 57
    assert fi.url == "https://www.ssa.ingenieria.unam.mx/horarios.html"
    assert fm.filas == 60
    assert fm.url == "https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf"
    assert "Facultad de Medicina" in fm.institucion
    assert "Facultad de Ingeniería" in fi.institucion
    assert resultado.resumen["filas_fragmentos_tabulares"] == 117
    assert resultado.resumen["coherencia_csv_json"] == {
        "unam_fi_2027_1": True,
        "unam_fm_cupo_grupos_2017": True,
    }


def test_auditoria_se_ejecuta_donde_encaja_y_se_explica_donde_no() -> None:
    resultado = puente_mexico.construir_puente()
    fi = next(f for f in resultado.fuentes if f.archivo_local.endswith("unam_fi_2027_1.csv"))
    fm = next(
        f for f in resultado.fuentes if f.archivo_local.endswith("unam_fm_cupo_grupos_2017.csv")
    )
    tipos_fi = {h["tipo"] for h in fi.hallazgos}
    assert "auditoria_informativa" in tipos_fi
    assert resultado.resumen["auditoria_unam_fi"]["total"] == 0
    tipos_fm = {h["tipo"] for h in fm.hallazgos}
    assert "auditoria_no_aplicable" in tipos_fm
    assert "semantica_cupo" in tipos_fm
    assert any("dia" in h["detalle"] and "aula" in h["detalle"] for h in fm.hallazgos)
    for fuente in resultado.fuentes:
        if fuente.archivo_local == "data/real/fuentes_capacidad.md":
            tipos = {h["tipo"] for h in fuente.hallazgos}
            assert "campos_observados" in tipos
            assert "auditoria_no_aplicable" in tipos or "sin_filas_de_datos" in tipos


def test_cobertura_agregada_declara_campos_verificados_y_no_disponibles() -> None:
    resultado = puente_mexico.construir_puente()
    cobertura = resultado.cobertura_agregada
    assert set(cobertura) == set(puente_mexico.CAMPOS_CANONICOS)
    for campo, instituciones in cobertura.items():
        assert isinstance(instituciones, list)
        assert len(instituciones) == len(set(instituciones))
        verifican = [
            f.institucion
            for f in resultado.fuentes
            if f.campos[campo] == puente_mexico.VERIFICADO
        ]
        assert instituciones == sorted(set(verifican)), campo

    # Ninguna fuente pública verificada da matrícula, disponibilidad ni prerrequisitos.
    for campo in ("matricula", "disponibilidad_docente", "prerrequisitos"):
        assert cobertura[campo] == []
    assert len(cobertura["cupo_grupo_numerico"]) == 1
    assert "Facultad de Medicina" in cobertura["cupo_grupo_numerico"][0]
    assert len(cobertura["docente_anonimizado"]) == 1
    assert "Facultad de Ingeniería" in cobertura["docente_anonimizado"][0]
    assert all("Difusión Cultural" in i or "Ciencias" in i for i in cobertura["aforo_espacios"])
    assert set(resultado.resumen["campos_sin_verificacion"]) >= {
        "matricula",
        "disponibilidad_docente",
    }


def test_brecha_concreta_y_sin_instancia_falsa() -> None:
    resultado = puente_mexico.construir_puente()
    brecha = resultado.brecha_para_school_instance
    assert len(brecha) >= 5
    texto = " ".join(brecha).lower()
    for termino in (
        "group.enrollment",
        "matrícula",
        "room.capacity",
        "professor.unavailable",
        "room.equipment",
        "día de la semana",
        "cupo",
        "un solo plantel",
    ):
        assert termino in texto, termino
    assert "no se infiere" in texto or "nunca" in texto
    assert resultado.resumen["school_instance_construida"] is False


def test_esquema_importacion_estados_y_fila_real_sin_pii() -> None:
    resultado = puente_mexico.construir_puente()
    esquema = resultado.esquema_importacion
    campos = {k: v for k, v in esquema.items() if k != "ejemplo_fila_real"}
    assert len(campos) >= 20
    for campo, info in campos.items():
        assert "origen_requerido" in info and info["origen_requerido"].strip(), campo
        assert info["estado"] in ESTADOS, campo
        assert isinstance(info.get("fuentes", []), list)
    assert esquema["Group.enrollment"]["estado"] == "falta"
    assert esquema["Room.capacity"]["estado"] == "falta"
    assert esquema["Professor.unavailable"]["estado"] == "falta"
    assert esquema["Course.id"]["estado"] == "disponible_en_algunos_documentos"

    ejemplo = esquema["ejemplo_fila_real"]
    assert ejemplo["archivo_local"] == "data/real/unam_fi_2027_1.csv"
    fila = ejemplo["fila_cruda_sin_pii"]
    assert fila == {
        "codigo": "1433",
        "asignatura": "ANALISIS NUMERICO",
        "grupo": "1",
        "dia": "Lun",
        "bloque": "07:00-09:00",
        "aula": "J205",
        "docente": "DOC-001",
    }
    assert ejemplo["mapeo_ilustrativo"]["Group.id"] == "1433-1"
    assert ejemplo["mapeo_ilustrativo"]["Room.id"] == "J205"
    assert "Room.capacity" in ejemplo["no_se_llena_sin_fuente"]


def test_to_dict_serializable_y_sin_pii() -> None:
    resultado = puente_mexico.construir_puente()
    for objeto in (resultado, *resultado.fuentes):
        serial = json.dumps(objeto.to_dict(), ensure_ascii=False)
        assert isinstance(json.loads(serial), dict)
    texto = json.dumps(resultado.to_dict(), ensure_ascii=False)
    _sin_pii(texto)
    assert "DOC-001" in texto
    for nombre_ajeno in ("ELIO AGUSTIN", "DAVID RIVERA", "JUAN PEREZ"):
        assert nombre_ajeno not in texto


def test_main_genera_el_json() -> None:
    puente_mexico.main()
    assert SALIDA.is_file()
    datos = json.loads(SALIDA.read_text(encoding="utf-8"))
    esperado = puente_mexico.construir_puente().to_dict()
    assert datos == esperado
    _sin_pii(SALIDA.read_text(encoding="utf-8"))


def test_documento_cuenta_la_historia_y_no_construye_instancia_falsa() -> None:
    assert DOCS.is_file()
    doc = DOCS.read_text(encoding="utf-8")
    _sin_pii(doc)
    for termino in (
        "México sí publica",
        "procedencia",
        "cobertura",
        "brecha",
        "SchoolInstance",
        "no se infiere",
        "FUENTE",
        "firmar",
    ):
        assert termino.lower() in doc.lower(), termino
    for url in (
        "https://www.ssa.ingenieria.unam.mx/horarios.html",
        "https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf",
        "https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf",
    ):
        assert url in doc
