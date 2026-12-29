"""Pruebas del determinismo por presupuesto fijo de evaluaciones (M3)."""

from __future__ import annotations

import inspect
import json
import socket

import pytest

from horarios_pareto import determinista as d


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    """Impide cualquier conexión de red durante las pruebas de determinismo."""

    def _bloquear(*_args, **_kwargs):
        raise AssertionError("El módulo de determinismo no debe usar red")

    monkeypatch.setattr(socket, "create_connection", _bloquear)


def test_determinismo_run_to_dict_serializable():
    """DeterminismoRun.to_dict() expone exactamente los campos del contrato."""
    run = d.DeterminismoRun(
        modo="evaluaciones",
        repeticion=1,
        seed=42,
        evaluaciones=160,
        front_size=18,
        hv_2d=0.51551,
        runtime_s=1.22,
        identical_to_first=True,
        nota="corrida de ejemplo verificable",
    )
    data = run.to_dict()
    assert set(data) == {
        "modo", "repeticion", "seed", "evaluaciones", "front_size",
        "hv_2d", "runtime_s", "identical_to_first", "nota",
    }
    assert json.loads(json.dumps(data, ensure_ascii=False)) == data
    assert data["identical_to_first"] is True
    assert data["nota"] == run.nota


def test_modo_evaluaciones_dos_repeticiones_bit_a_bit_identicas():
    """2 repeticiones con presupuesto fijo producen frentes idénticos y 0 violaciones."""
    corridas = d.correr_determinismo(modo="evaluaciones", repeticiones=2, seed=42)
    assert len(corridas) == 2
    assert all(isinstance(r, d.DeterminismoRun) for r in corridas)
    assert [r.modo for r in corridas] == ["evaluaciones", "evaluaciones"]
    assert [r.repeticion for r in corridas] == [1, 2]
    assert [r.seed for r in corridas] == [42, 42]
    assert [r.evaluaciones for r in corridas] == [d.PRESUPUESTO_EVALUACIONES] * 2
    assert all(r.identical_to_first is True for r in corridas)
    assert corridas[0].front_size >= 4
    assert corridas[0].hv_2d > 0
    assert all(r.runtime_s > 0 for r in corridas)
    assert all("validate()" in r.nota for r in corridas)
    assert [r.front_size for r in corridas] == [corridas[0].front_size] * 2
    assert [r.hv_2d for r in corridas] == [corridas[0].hv_2d] * 2

    # Auditoría exacta de los vectores y de las 30 reglas duras.
    instance = d.generate_instance_local()
    audit = [d._ejecutar_evaluaciones(instance, 42, d.PRESUPUESTO_EVALUACIONES) for _ in range(2)]
    assert audit[0]["front_vectors"] == audit[1]["front_vectors"]
    assert audit[0]["semilla_firma"] == audit[1]["semilla_firma"]
    assert all(a["violations_front"] == 0 for a in audit)
    assert all(a["evaluaciones"] == d.PRESUPUESTO_EVALUACIONES for a in audit)
    assert len(d._SEMILLA_CACHE) == 1
    assert json.loads(json.dumps([r.to_dict() for r in corridas])) == [r.to_dict() for r in corridas]


def test_lns_sin_reloj_como_criterio_de_corte():
    """El bucle LNS de presupuesto fijo no contiene time.monotonic()."""
    source = inspect.getsource(d._busqueda_lns)
    assert "time.monotonic" not in source
    assert "max_time_in_seconds" not in inspect.getsource(d._resolver_determinista)
    assert "max_deterministic_time" in inspect.getsource(d._resolver_determinista)


def test_modo_invalido_y_repeticiones():
    """Los argumentos inválidos se rechazan explícitamente."""
    with pytest.raises(ValueError, match="modo desconocido"):
        d.correr_determinismo(modo="otro", repeticiones=1)
    with pytest.raises(ValueError, match="repeticiones"):
        d.correr_determinismo(modo="evaluaciones", repeticiones=0)


def test_main_escribe_benchmark_con_metadatos_reales(monkeypatch, tmp_path):
    """main() serializa metadatos reales y corridas de ambos modos sin red."""
    destino = tmp_path / "benchmark_determinismo.json"
    monkeypatch.setattr(d, "BENCHMARK_PATH", destino)
    monkeypatch.setattr(d, "REPETICIONES_DEFECTO", 1)
    monkeypatch.setattr(d, "TIME_LIMIT_RELOJ", 6.0)
    d.main()
    payload = json.loads(destino.read_text(encoding="utf-8"))
    assert payload["meta"]["presupuesto_evaluaciones"] == d.PRESUPUESTO_EVALUACIONES
    assert payload["meta"]["hv_objectives"] == ["eficiencia_salas", "fragilidad"]
    assert payload["meta"]["ortools"] and payload["meta"]["python"]
    assert len(payload["corridas"]) == 2
    assert {r["modo"] for r in payload["corridas"]} == {"evaluaciones", "reloj"}
    assert payload["resumen"]["evaluaciones_identicas_primera"] == 1
    assert payload["resumen"]["violaciones_front_todas"] == 0
    assert set(payload["frentes_auditoria"]) == {"evaluaciones", "reloj"}
