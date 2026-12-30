"""Tests del benchmark comparativo de MOEAs reales de pymoo (sin red)."""

from __future__ import annotations

import inspect
import json
from dataclasses import fields

import numpy as np
import pytest
from pymoo.algorithms.moo.moead import MOEAD
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.algorithms.moo.rvea import RVEA
from pymoo.algorithms.moo.sms import SMSEMOA

from horarios_pareto import moea_benchmark as mb

CAMPOS_CONTRATO = {
    "algoritmo",
    "seed",
    "evaluaciones",
    "front_size",
    "hv_2d",
    "hv_6d",
    "spacing",
    "改进_lns",
    "runtime_s",
    "todas_validas",
    "violaciones_max",
    "nota",
}
BUDGET_TEST = 90
MARGEN = mb.POP_SIZE  # tolerancia por evaluación en lote / semilla común


@pytest.fixture(scope="module")
def corridas():
    """Una sola ejecución real de los cuatro MOEAs compartida por los tests."""
    return mb.comparar_moeas(seed=42, budget=BUDGET_TEST, time_limit=25.0)


def test_api_exacta():
    """La API expone exactamente los símbolos y valores por defecto del contrato."""
    assert {f.name for f in fields(mb.MoeaRun)} == CAMPOS_CONTRATO
    firma = inspect.signature(mb.comparar_moeas)
    assert firma.parameters["seed"].default == 42
    assert firma.parameters["budget"].default == 120
    assert firma.parameters["time_limit"].default == 30.0
    assert callable(mb.main)
    assert mb.ALGORITMOS == ("NSGA-III", "SMS-EMOA", "MOEA/D", "RVEA")
    assert mb.HV_OBJECTIVE_NAMES == ("eficiencia_salas", "fragilidad")
    assert mb.HV_REF == (1.1, 1.1)


def test_pool_semilla_cacheado_tiene_cero_violaciones():
    """El conjunto inicial cacheado se revalida contra H01–H30."""
    from horarios_pareto.generator import generate_instance
    from horarios_pareto.optimizer import _Context
    from horarios_pareto.validator import validate

    instance = generate_instance(42)
    ctx = _Context(instance)
    assert len(mb.POOL_SEMILLA_42) == 9
    for assign in mb.POOL_SEMILLA_42:
        report = validate(instance, ctx.schedule_from_assignment(assign, "cache"))
        assert report.valid and not report.violations


def test_real_pymoo_classes_and_ref_dirs():
    """Se instancian las cuatro clases reales con 21 direcciones 6D compartidas."""
    genes = [np.zeros(61, dtype=int)]
    esperadas = {
        "NSGA-III": NSGA3,
        "SMS-EMOA": SMSEMOA,
        "MOEA/D": MOEAD,
        "RVEA": RVEA,
    }
    for name, cls in esperadas.items():
        alg = mb._make_algorithm(name, genes)
        assert isinstance(alg, cls)
        assert alg.pop_size == mb.POP_SIZE
        if name not in ("SMS-EMOA",):
            assert alg.ref_dirs.shape == (mb.POP_SIZE, 6)
    assert mb.REF_DIRS.shape == (21, 6)


def test_cuatro_moeas_campos_serializables_y_validos(corridas):
    """Los 4 devuelven MoeaRun serializable, factible y con frente no vacío."""
    assert len(corridas) == 4
    assert [r.algoritmo for r in corridas] == list(mb.ALGORITMOS)
    for run in corridas:
        assert isinstance(run, mb.MoeaRun)
        data = run.to_dict()
        assert set(data) == CAMPOS_CONTRATO
        json.dumps(data, ensure_ascii=False)
        assert run.seed == 42
        assert run.todas_validas is True
        assert run.violaciones_max == 0
        assert run.front_size >= 1
        assert run.hv_2d > 0.0
        assert run.spacing >= 0.0
        assert run.hv_6d is None
        assert run.改进_lns >= 0
        assert run.runtime_s > 0.0
        assert run.evaluaciones <= BUDGET_TEST + MARGEN
        assert isinstance(run.nota, str) and len(run.nota) > 40


def test_presupuesto_igual_y_configuracion_documentada(corridas):
    """Todos consumen el mismo presupuesto y documentan su parametrización."""
    assert len({run.evaluaciones for run in corridas}) == 1
    tokens = {
        "NSGA-III": "Das-Dennis",
        "SMS-EMOA": "hypervolume",
        "MOEA/D": "PBI(theta=5.0)",
        "RVEA": "APDSurvival",
    }
    for run in corridas:
        assert tokens[run.algoritmo] in run.nota
        assert "hv_6d=None" in run.nota
        assert "validate() con 0 violaciones" in run.nota


def test_main_escribe_benchmark_json(corridas, tmp_path, monkeypatch):
    """main() exporta metadatos y las cuatro corridas sin tocar archivos ajenos."""
    destino = tmp_path / "benchmark_moea.json"
    monkeypatch.setattr(mb, "BENCHMARK_PATH", destino)
    monkeypatch.setattr(mb, "comparar_moeas", lambda *a, **kw: corridas)
    mb.main()
    payload = json.loads(destino.read_text(encoding="utf-8"))
    assert payload["meta"]["pymoo"].startswith("0.6.1")
    assert payload["meta"]["seed"] == 42
    assert payload["meta"]["budget"] == 10500
    assert payload["meta"]["hv_pares"] == ["eficiencia_salas", "fragilidad"]
    assert payload["meta"]["hv_ref"] == [1.1, 1.1]
    assert len(payload["corridas"]) == 4
    assert payload["resumen"]["todas_validas"] is True
    assert payload["resumen"]["presupuestos"] == [r.evaluaciones for r in corridas]
