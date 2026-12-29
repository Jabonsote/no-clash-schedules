"""Pruebas del benchmark multi-semilla con cifras reales y sin red."""

from __future__ import annotations

import json
import socket
from types import SimpleNamespace

import pytest

from horarios_pareto import benchmark_semillas as bm


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    """Impide cualquier conexión de red durante las pruebas del benchmark."""

    def _bloquear(*_args, **_kwargs):
        raise AssertionError("El benchmark no debe realizar conexiones de red")

    monkeypatch.setattr(socket, "create_connection", _bloquear)


def test_semilla_run_to_dict_serializable():
    """SemillaRun.to_dict() expone exactamente los campos del contrato y es JSON-serializable."""
    run = bm.SemillaRun(
        seed=42,
        valido=True,
        violations_base=485,
        violations_mejor=0,
        front_size=33,
        mae_ml=0.8043,
        mae_ml_baseline=1.0,
        uses_model=True,
        mae_dl=0.00512,
        mae_lgbm=0.00487,
        uses_dl=False,
        runtime_s=24.931,
        hv_2d=0.5270,
        nota="corrida de ejemplo verificable",
    )
    data = run.to_dict()
    assert set(data) == {
        "seed", "valido", "violations_base", "violations_mejor", "front_size",
        "mae_ml", "mae_ml_baseline", "uses_model", "mae_dl", "mae_lgbm",
        "uses_dl", "runtime_s", "hv_2d", "nota",
    }
    assert json.loads(json.dumps(data, ensure_ascii=False)) == data
    assert data["nota"] == run.nota


def test_correr_benchmark_semilla_42_valida():
    """correr_benchmark(semillas=(42,), time_limit=30.0) devuelve una corrida válida y coherente."""
    corridas = bm.correr_benchmark(semillas=(42,), time_limit=30.0)
    assert len(corridas) == 1
    run = corridas[0]
    assert isinstance(run, bm.SemillaRun)
    assert run.seed == 42
    assert run.valido is True
    assert run.violations_base > 0
    assert run.violations_mejor == 0
    assert run.front_size >= 1
    assert run.runtime_s > 0
    assert run.hv_2d > 0
    assert run.mae_ml >= 0
    assert run.mae_ml_baseline > 0
    assert isinstance(run.uses_model, bool)
    assert run.mae_dl >= 0
    assert run.mae_lgbm >= 0
    assert isinstance(run.uses_dl, bool)
    assert "CP-SAT=" in run.nota
    assert json.loads(json.dumps(run.to_dict(), ensure_ascii=False)) == run.to_dict()


def test_correr_benchmark_registra_excepcion_sin_ocultarla(monkeypatch):
    """Una excepción en run_pipeline se registra con valido=False, centinelas y razón."""
    def _fallar(*_args, **_kwargs):
        raise RuntimeError("fallo simulado del solver")

    monkeypatch.setattr(bm, "run_pipeline", _fallar)
    corridas = bm.correr_benchmark(semillas=(7,), time_limit=1.0)
    assert len(corridas) == 1
    run = corridas[0]
    assert run.seed == 7
    assert run.valido is False
    assert run.violations_base == bm.SENTINELA_INT
    assert run.violations_mejor == bm.SENTINELA_INT
    assert run.front_size == bm.SENTINELA_INT
    assert run.mae_ml == bm.SENTINELA_FLOAT
    assert "RuntimeError" in run.nota
    assert "fallo simulado del solver" in run.nota
    assert json.loads(json.dumps(run.to_dict())) == run.to_dict()


def test_correr_benchmark_registra_sin_frente(monkeypatch):
    """Un pipeline sin frente de Pareto se registra como fallo explícito."""
    vacio = SimpleNamespace(optimization=SimpleNamespace(front=[]))
    monkeypatch.setattr(bm, "run_pipeline", lambda **_kwargs: vacio)
    corridas = bm.correr_benchmark(semillas=(99,), time_limit=1.0)
    assert len(corridas) == 1
    run = corridas[0]
    assert run.valido is False
    assert "no devolvió frente" in run.nota
    assert run.front_size == bm.SENTINELA_INT


def test_metadatos_incluyen_versiones_reales():
    """Las versiones declaradas en metadatos se leen del entorno, sin instalación."""
    versiones = bm._versiones()
    assert set(versiones) == {"python", "ortools", "pymoo", "lightgbm"}
    assert all(isinstance(v, str) and v for v in versiones.values())
    assert bm.SEMILLAS_DEFECTO == (1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)
    assert bm.TIME_LIMIT_DEFECTO == 30.0
