"""Pruebas del explicador verificado: grounding, trade-offs, fallback y sin red."""

from __future__ import annotations

import json
import socket
from pathlib import Path
from types import SimpleNamespace

import pytest

from horarios_pareto.explicador import (
    Explicacion,
    MockProvider,
    explicar_resultados,
    valida_grounding,
)

RESULTADOS_PATH = Path(__file__).resolve().parent.parent / "data" / "resultados.json"


@pytest.fixture(scope="module")
def resultados() -> dict:
    with RESULTADOS_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def test_plantilla_genera_parrafos_y_seis_trade_offs(resultados: dict) -> None:
    explicacion = explicar_resultados(resultados)

    assert isinstance(explicacion, Explicacion)
    assert explicacion.provider == "plantilla"
    assert len(explicacion.parrafos) >= 5
    assert all(isinstance(p, str) and p.strip() for p in explicacion.parrafos)
    assert len(explicacion.trade_offs) == 6
    assert [row["objetivo"] for row in explicacion.trade_offs] == resultados["objective_names"]
    for row in explicacion.trade_offs:
        assert set(row) == {"objetivo", "etiqueta", "antes", "despues", "delta"}
        assert row["etiqueta"].strip()
        assert row["antes"] != ""
        assert row["despues"] != ""

    texto = " ".join(explicacion.parrafos)
    assert "sintéticos" in texto
    assert "frente de Pareto" in texto
    assert "óptimo único" in texto
    assert "MAE" in texto
    assert resultados["metadata"]["instance_id"] in explicacion.facts_used
    assert any(
        fila["strategy"] in explicacion.facts_used
        for fila in resultados["front"]
    )
    advertencias = " ".join(explicacion.advertencias).lower()
    assert "sintéticos" in advertencias
    assert "pareto" in advertencias
    assert "óptimo único" in advertencias


def test_valida_grounding_true_para_explicacion_real(resultados: dict) -> None:
    explicacion = explicar_resultados(resultados)
    assert valida_grounding(explicacion, resultados) is True
    assert explicacion.facts_used


def test_valida_grounding_rechaza_cifra_inventada_y_cae_a_plantilla(resultados: dict) -> None:
    base = explicar_resultados(resultados)
    candidata = Explicacion(
        titulo="Prueba",
        parrafos=["El horario reduce los traslados en un 99.7 por ciento."],
        trade_offs=[],
        advertencias=[],
        facts_used=base.facts_used,
        provider="llm",
    )
    assert valida_grounding(candidata, resultados) is False

    explicacion = explicar_resultados(resultados, provider=MockProvider(inventar_cifra=True))
    assert explicacion.provider == "plantilla"
    assert valida_grounding(explicacion, resultados) is True
    assert any("no autorizadas" in aviso for aviso in explicacion.advertencias)
    assert explicacion.parrafos == explicar_resultados(resultados).parrafos


def test_valida_grounding_rechaza_facts_used_no_derivado(resultados: dict) -> None:
    explicacion = explicar_resultados(resultados)
    manipulada = Explicacion(
        titulo=explicacion.titulo,
        parrafos=explicacion.parrafos,
        trade_offs=explicacion.trade_offs,
        advertencias=explicacion.advertencias,
        facts_used=[*explicacion.facts_used, "987654.32"],
        provider=explicacion.provider,
    )
    assert valida_grounding(manipulada, resultados) is False


def test_proveedor_controlado_sin_cifras_inventadas(resultados: dict) -> None:
    explicacion = explicar_resultados(resultados, provider=MockProvider())
    assert explicacion.provider == "llm"
    assert valida_grounding(explicacion, resultados) is True
    assert not any("no autorizadas" in aviso or "falló" in aviso for aviso in explicacion.advertencias)


def test_fallback_cuando_proveedor_lanza(resultados: dict) -> None:
    class ProveedorRoto:
        def narrate(self, facts: dict) -> str:
            raise RuntimeError("sin conexión")

    explicacion = explicar_resultados(resultados, provider=ProveedorRoto())
    assert explicacion.provider == "plantilla"
    assert valida_grounding(explicacion, resultados) is True
    assert any("falló al narrar" in aviso for aviso in explicacion.advertencias)


def test_funciona_con_pipeline_result_simulado(resultados: dict) -> None:
    pipeline_result = SimpleNamespace(to_dict=lambda: resultados)
    desde_objeto = explicar_resultados(pipeline_result)
    desde_dict = explicar_resultados(resultados)
    assert desde_objeto == desde_dict
    assert valida_grounding(desde_objeto, resultados) is True

    class PipelineResultSimulado:
        def to_dict(self) -> dict:
            return json.loads(RESULTADOS_PATH.read_text(encoding="utf-8"))

    otro = explicar_resultados(PipelineResultSimulado())
    assert len(otro.trade_offs) == 6
    assert valida_grounding(otro, json.loads(RESULTADOS_PATH.read_text(encoding="utf-8"))) is True


def test_sin_red(monkeypatch: pytest.MonkeyPatch, resultados: dict) -> None:
    def sin_red(*args, **kwargs):
        raise AssertionError("El explicador no debe abrir conexiones de red.")

    monkeypatch.setattr(socket, "socket", sin_red)
    monkeypatch.setattr(socket, "create_connection", sin_red)

    explicacion = explicar_resultados(resultados)
    assert valida_grounding(explicacion, resultados) is True
    assert explicar_resultados(resultados, provider=MockProvider()).provider == "llm"
