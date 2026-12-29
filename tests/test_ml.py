"""Pruebas del pronóstico de demanda y de la regla de honestidad del modelo."""

from __future__ import annotations

import math

import pytest

from horarios_pareto import generator, ml_demanda


@pytest.fixture(scope="module")
def instance():
    """Instancia sintética determinista compartida por las pruebas del módulo."""
    return generator.generate_instance(42)


@pytest.fixture(scope="module")
def demand(instance):
    """Resultado del entrenamiento tabular con corte temporal."""
    return ml_demanda.train_demand_model(instance)


def test_forecast_cubre_todos_los_grupos_dentro_de_limites(instance, demand):
    """Hay un pronóstico entero por grupo, acotado a [min_enrollment, aforo máximo]."""
    groups = instance.group_map()
    max_capacity = max(room.capacity for room in instance.rooms)
    assert set(demand.forecast) == set(groups)
    for group_id, value in demand.forecast.items():
        group = groups[group_id]
        assert isinstance(value, (int, float)) and int(value) == value
        assert group.min_enrollment <= value <= max_capacity
        assert value >= 0
    assert isinstance(demand.feature_importance, list)
    assert all(isinstance(name, str) and isinstance(weight, (int, float))
               for name, weight in demand.feature_importance)
    assert isinstance(demand.note, str) and demand.note
    assert isinstance(demand.split_info, str) and demand.split_info


def test_maes_finitos_y_regla_de_honestidad(demand):
    """Los MAE son finitos y uses_model solo es True si supera el baseline en un 2 %."""
    assert math.isfinite(demand.mae_model)
    assert math.isfinite(demand.mae_baseline)
    assert demand.mae_model >= 0.0
    assert demand.mae_baseline >= 0.0
    esperado = demand.mae_baseline > 0 and demand.mae_model < 0.98 * demand.mae_baseline
    assert demand.uses_model is esperado


def test_fallback_sin_historial_suficiente(instance):
    """Con historial insuficiente no se activa el modelo y se usa la matrícula declarada."""
    tiny = generator.generate_instance(42)
    tiny.historical = tiny.historical[:2]
    result = ml_demanda.train_demand_model(tiny)
    assert result.uses_model is False
    assert result.mae_model == 0.0
    assert result.mae_baseline == 0.0
    assert set(result.forecast) == set(instance.group_map())
    assert all(result.forecast[g.id] >= g.min_enrollment for g in tiny.groups)
