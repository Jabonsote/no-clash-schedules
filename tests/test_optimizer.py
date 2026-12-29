"""Pruebas de CP-SAT, frente de Pareto no dominado y métricas del optimizador."""

from __future__ import annotations

import pytest

from horarios_pareto import generator, objectives, optimizer, validator


@pytest.fixture(scope="module")
def instance():
    """Instancia sintética determinista compartida por las pruebas del módulo."""
    return generator.generate_instance(42)


def test_cpsat_feasible_valida(instance):
    """CP-SAT devuelve un horario completo con 0 violaciones de las reglas duras."""
    schedule = optimizer.build_cpsat_feasible(instance, seed=42, time_limit=30.0)
    assert schedule is not None
    assert schedule.instance_id == instance.id
    assert set(schedule.meetings) == set(instance.session_map())
    report = validator.validate(instance, schedule)
    assert report.valid is True
    assert report.violations == []
    assert report.hard_checked == len(validator.HARD_RULES) >= 25
    assert set(objectives.evaluate(instance, schedule)) == set(objectives.OBJECTIVE_NAMES)


def test_optimize_frente_no_dominado(instance):
    """El frente tiene ≥ 4 soluciones válidas, no dominadas entre sí y con metadatos."""
    result = optimizer.optimize(
        instance, seed=42, time_limit=25.0, pop_size=40, generations=35
    )
    assert result.validated is True
    assert len(result.front) >= 4
    assert result.runtime_s > 0
    assert set(result.baselines) >= {"greedy", "aleatorio_reparado"}
    assert isinstance(result.metrics, dict) and result.metrics

    vectors = []
    for schedule in result.front:
        report = validator.validate(instance, schedule)
        assert report.valid is True
        assert report.counts.get("H01", 0) == 0
        assert len(report.violations) == 0
        for key in ("objective_vector", "raw_objectives", "weighted_score", "strategy", "evaluations"):
            assert key in schedule.meta
        assert len(schedule.meta["objective_vector"]) == len(objectives.OBJECTIVE_NAMES)
        assert all(0.0 <= v <= 1.0 for v in schedule.meta["objective_vector"])
        vectors.append([float(v) for v in schedule.meta["objective_vector"]])

    for i, vec_a in enumerate(vectors):
        for j, vec_b in enumerate(vectors):
            if i != j:
                assert not optimizer.dominates(vec_a, vec_b)


def test_dominates_casos_conocidos():
    """Comprueba la relación de dominancia para minimización."""
    assert optimizer.dominates([0.2, 0.3], [0.4, 0.5]) is True
    assert optimizer.dominates([0.2, 0.5], [0.2, 0.5]) is False
    assert optimizer.dominates([0.2, 0.5], [0.4, 0.3]) is False
    assert optimizer.dominates([0.4, 0.3], [0.2, 0.5]) is False
    assert optimizer.dominates([0.2, 0.3], [0.2, 0.5]) is True
    assert optimizer.dominates([0.5, 0.3], [0.2, 0.3]) is False


def test_hypervolume_2d_casos_conocidos():
    """Hipervolumen 2D con punto de referencia (1.1, 1.1) en casos analíticos."""
    assert optimizer.hypervolume_2d([]) == pytest.approx(0.0)
    assert optimizer.hypervolume_2d([[0.5, 0.5]]) == pytest.approx(0.36)
    assert optimizer.hypervolume_2d([[0.5, 0.5], [0.8, 0.8]]) == pytest.approx(0.36)
    assert optimizer.hypervolume_2d([[0.2, 0.6], [0.6, 0.2]]) == pytest.approx(0.65)
    assert optimizer.hypervolume_2d([[0.2, 0.6], [0.6, 0.2]], ref=(1.0, 1.0)) == pytest.approx(0.48)


def test_pareto_front_filtra_dominados():
    """Solo sobreviven los vectores no dominados, conservando los valores originales."""
    values = ["a", "b", "c", "d"]
    vectors = [[0.2, 0.4], [0.4, 0.6], [0.4, 0.2], [0.5, 0.5]]
    assert optimizer.pareto_front(vectors, values) == ["a", "c"]
