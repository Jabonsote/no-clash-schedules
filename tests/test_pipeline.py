"""Pruebas extremo a extremo del pipeline y de la exportación de resultados."""

from __future__ import annotations

import json

import pytest

from horarios_pareto import generator, objectives, pipeline, validator


@pytest.fixture(scope="module")
def result():
    """Ejecuta el pipeline completo una sola vez para las pruebas del módulo."""
    return pipeline.run_pipeline(seed=42, time_limit=25.0)


def test_run_pipeline_devuelve_auditoria_y_frente(result):
    """El pipeline devuelve la comparación completa, con 0 violaciones en la mejor solución."""
    assert result.instance.id == generator.generate_instance(42).id
    assert result.baseline_report.valid is False
    assert len(result.baseline_report.violations) > 0
    assert result.best_report.valid is True
    assert result.best_report.violations == []
    assert len(result.optimization.front) >= 4
    assert set(result.summary) >= {"instance_id", "seed", "counts", "ml", "comparison", "technique_map"}
    assert result.summary["comparison"]["violations_after"] == 0
    assert result.summary["comparison"]["violations_before"] > 0
    assert result.summary["counts"]["hard_rules"] == len(validator.HARD_RULES)


@pytest.mark.parametrize(
    "key",
    [
        "metadata",
        "data_summary",
        "demand",
        "ml",
        "dl",
        "metrics",
        "technique_map",
        "hard_rules",
        "objective_names",
        "front",
        "best_meetings",
        "baseline",
        "best",
        "baseline_report",
        "best_report",
        "comparison",
        "baseline_violations",
        "best_violations",
    ],
)
def test_export_results_claves_acordadas(result, tmp_path, key):
    """El JSON exportado incluye las secciones acordadas en el contrato."""
    path = tmp_path / "resultados.json"
    pipeline.export_results(result, path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert key in data


def test_export_results_best_violations_vacio_y_reuniones(result, tmp_path):
    """La mejor solución no tiene violaciones y sus reuniones se exportan para el sitio."""
    path = tmp_path / "resultados.json"
    pipeline.export_results(result, path)
    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["best_violations"] == []
    assert data["best"]["valid"] is True
    assert data["best"]["total_violations"] == 0
    assert data["baseline"]["total_violations"] > 0
    assert len(data["hard_rules"]) == len(validator.HARD_RULES)
    assert tuple(data["objective_names"]) == objectives.OBJECTIVE_NAMES
    assert len(data["front"]) >= 4
    assert all("objective_vector" in entry and "weighted_score" in entry for entry in data["front"])
    assert len(data["best_meetings"]) == len(result.instance.session_map())
    assert len(data["technique_map"]) >= 6
    assert data["metadata"]["seed"] == 42
    assert data["dl"]["n_samples"] >= 40
    assert data["dl"]["mae_dl"] > 0
    assert data["dl"]["uses_dl"] == (
        data["dl"]["mae_dl"] < 0.98 * data["dl"]["mae_lgbm"]
        and data["dl"]["mae_dl"] < data["dl"]["mae_baseline"]
    )
