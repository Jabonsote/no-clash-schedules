"""Pruebas del surrogate neuronal y de la regla honesta de adopción de DL."""

from __future__ import annotations

import pytest

from horarios_pareto import dl_surrogate, generator, ml_demanda, objectives


@pytest.fixture(scope="module")
def dl_result():
    instance = generator.generate_instance(42)
    demand = ml_demanda.train_demand_model(instance)
    return dl_surrogate.train_dl_surrogate(
        instance, forecast=demand.forecast, n_samples=80, seed=42
    )


def test_surrogate_devuelve_mediciones_reales(dl_result):
    assert dl_result.backend.startswith("numpy-mlp")
    assert dl_result.n_samples >= 40
    assert dl_result.n_features > 0
    assert 0.0 <= dl_result.valid_rate <= 1.0
    assert dl_result.mae_baseline > 0
    assert dl_result.mae_lgbm > 0
    assert dl_result.mae_dl > 0
    assert dl_result.epochs > 0
    assert len(dl_result.train_loss_curve) >= 2
    assert len(dl_result.val_loss_curve) >= 2
    assert set(dl_result.per_objective_mae) == set(objectives.OBJECTIVE_NAMES)


def test_regla_de_adopcion_es_honesta(dl_result):
    esperado = (
        dl_result.mae_dl < 0.98 * dl_result.mae_lgbm
        and dl_result.mae_dl < dl_result.mae_baseline
    )
    assert dl_result.uses_dl is esperado
    assert dl_result.note


def test_entrenamiento_y_caracteristicas_son_deterministas():
    import numpy as np

    from horarios_pareto.optimizer import build_cpsat_feasible

    instance = generator.generate_instance(42)
    schedule = build_cpsat_feasible(instance, seed=42, time_limit=30.0)
    assert schedule is not None
    feat_a = dl_surrogate._features(instance, schedule)
    feat_b = dl_surrogate._features(instance, schedule)
    assert np.array_equal(feat_a, feat_b)

    rng = np.random.default_rng(7)
    x = rng.normal(size=(40, feat_a.shape[0]))
    y = rng.normal(size=(40, len(objectives.OBJECTIVE_NAMES)))
    net_a = dl_surrogate._NeuralSurrogate(x.shape[1], y.shape[1], seed=7)
    net_b = dl_surrogate._NeuralSurrogate(x.shape[1], y.shape[1], seed=7)
    curve_a, _, _ = net_a.fit(x[:30], y[:30], x[30:], y[30:], epochs=30)
    curve_b, _, _ = net_b.fit(x[:30], y[:30], x[30:], y[30:], epochs=30)
    assert curve_a == pytest.approx(curve_b)
    assert np.array_equal(net_a.predict(x), net_b.predict(x))
