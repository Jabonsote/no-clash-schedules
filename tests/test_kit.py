"""Pruebas del kit reutilizable: esquema, adaptador, plantillas y CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from horarios_pareto import io
from horarios_pareto.kit import (
    adaptar,
    desadaptar,
    ejecutar,
    load_config,
    validate_config,
)
from horarios_pareto.optimizer import build_cpsat_feasible
from horarios_pareto.validator import HARD_RULES, validate

EXAMPLES = Path(__file__).resolve().parent.parent / "horarios_pareto" / "kit" / "ejemplos"
ROW_KEYS = {
    "task_id", "label", "actor_id", "resource_id", "day", "day_name",
    "block", "block_label", "time", "duration", "turno", "participants",
}
TEMPLATES = ("hospital_guardias.json", "examenes_aulas.json")


@pytest.fixture(scope="module")
def configs():
    """Carga las dos plantillas sintéticas del kit."""
    return {name: load_config(EXAMPLES / name) for name in TEMPLATES}


@pytest.fixture(scope="module")
def instances(configs):
    """Adapta las dos plantillas a SchoolInstance."""
    return {name: adaptar(cfg) for name, cfg in configs.items()}


@pytest.fixture(scope="module")
def schedules(instances):
    """Resuelve ambas plantillas con CP-SAT y verifica 0 violaciones."""
    out = {}
    for name, instance in instances.items():
        schedule = build_cpsat_feasible(instance, time_limit=15.0)
        assert schedule is not None, f"CP-SAT no encontró factible para {name}"
        report = validate(instance, schedule)
        assert report.valid is True
        assert report.violations == []
        assert report.hard_checked == len(HARD_RULES) >= 25
        out[name] = schedule
    return out


def _base_config() -> dict:
    """Configuración mínima válida para construir casos de referencia rota."""
    return {
        "name": "Dominio de prueba",
        "domain": "prueba",
        "days": ["Lun", "Mar", "Mié", "Jue", "Vie"],
        "turnos": ["M", "V"],
        "resources": [
            {"id": "R1", "name": "Sala 1", "capacity": 10, "site": "Sede A", "turno": "MV"},
            {"id": "R2", "name": "Sala 2", "capacity": 10, "site": "Sede A", "turno": "MV"},
        ],
        "actors": [{"id": "A1", "name": "Actor 1", "group": "Equipo"}],
        "participants": [{"id": "P1", "turno": "M"}],
        "events": [],
        "tasks": [
            {
                "id": "T1", "label": "Tarea 1", "actor_id": "A1",
                "participant_ids": ["P1"], "turno": "M", "enrollment": 4,
            }
        ],
    }


def test_validate_config_plantillas_limpias(configs):
    """Las plantillas entregadas pasan todas las comprobaciones estáticas."""
    for name, cfg in configs.items():
        assert validate_config(cfg) == [], f"{name}: {validate_config(cfg)}"


@pytest.mark.parametrize(
    ("mutacion", "fragmento"),
    [
        (lambda d: d["tasks"][0].update(actor_id="A-INEJISTENTE"), "actor_id"),
        (lambda d: d["tasks"][0].update(participant_ids=["P-INEJISTENTE"]), "participant_id"),
        (
            lambda d: d["tasks"].append({
                "id": "T2", "label": "Tarea 2", "actor_id": "A1",
                "prerequisites": ["T-INEJISTENTE"], "enrollment": 2,
            }),
            "prerrequisito",
        ),
        (
            lambda d: d["events"].append({
                "id": "EV1", "name": "Evento", "day": 0, "block": 1,
                "scope": "group", "group_ids": ["T-INEJISTENTE"],
            }),
            "group_id",
        ),
        (
            lambda d: d["tasks"][0].update(
                sessions=[{"id": "S1", "duration": 1, "needs_lab": True}],
                equipment=["lab_cirugia"],
            ),
            "needs_lab exige duration=2",
        ),
        (lambda d: d["tasks"][0].update(enrollment=99), "ningún recurso"),
        (lambda d: d["actors"][0].update(home_site="Sede Fantasma"), "home_site"),
        (lambda d: d["participants"][0].update(turno="V"), "H20"),
    ],
)
def test_validate_config_detecta_referencias_rotas(mutacion, fragmento):
    """Cada referencia rota o imposibilidad física se reporta antes de optimizar."""
    raw = _base_config()
    mutacion(raw)
    errors = validate_config(load_config(raw))
    assert any(fragmento in err for err in errors), errors


def test_adaptar_roundtrip_io(configs, instances, schedules, tmp_path):
    """La instancia adaptada y su horario sobreviven al round-trip de io."""
    for name, cfg in configs.items():
        instance = instances[name]
        assert instance.name == cfg.name
        assert instance.days == cfg.days
        assert len(instance.groups) == len(cfg.tasks)
        assert len(instance.students) == len(cfg.participants)
        assert len(instance.rooms) == len(cfg.resources)
        assert len(instance.professors) == len(cfg.actors)
        assert len(instance.events) == len(cfg.events)
        assert set(schedules[name].meetings) == set(instance.session_map())

        instance_path = tmp_path / f"{name}-instancia.json"
        schedule_path = tmp_path / f"{name}-horario.json"
        io.save_instance(instance, instance_path)
        io.save_schedule(schedules[name], schedule_path)
        assert io.load_instance(instance_path) == instance
        assert io.load_schedule(schedule_path) == schedules[name]


def test_desadaptar_filas_coherentes(configs, instances, schedules):
    """Las filas genéricas describen el mismo horario y auditan H01–H30."""
    for name, cfg in configs.items():
        payload = desadaptar(instances[name], schedules[name], cfg)
        rows = payload["filas"]
        assert len(rows) == len(schedules[name].meetings)
        assert payload["validacion"]["valid"] is True
        assert payload["resumen"]["violaciones"] == 0
        tasks = {t.id: t for t in cfg.tasks}
        for row in rows:
            assert set(row) == ROW_KEYS
            task = tasks[row["task_id"]]
            assert row["label"] == task.label
            assert row["actor_id"] == task.actor_id
            assert row["turno"] == task.turno
            assert row["participants"] == list(task.participant_ids)
            assert row["day_name"] == cfg.days[row["day"]]
            assert row["block_label"].startswith("B")
            assert "-" in row["time"]
            assert row["duration"] >= 1
            assert row["resource_id"] in {r.id for r in cfg.resources}


@pytest.mark.parametrize("name", TEMPLATES)
def test_ejecutar_escribe_json_valido(name, tmp_path):
    """El comando de extremo a extremo produce un JSON analizable y sin violaciones."""
    out_path = tmp_path / "horario.json"
    payload = ejecutar(EXAMPLES / name, out_path, time_limit=6.0, seed=42)
    assert out_path.exists()
    written = json.loads(out_path.read_text(encoding="utf-8"))
    assert written == payload
    assert payload["resumen"]["violaciones"] == 0
    assert payload["resumen"]["filas"] > 0
    assert payload["validacion"]["valid"] is True
    assert payload["frente_pareto"]
    assert isinstance(payload["demanda"], dict)
    # Sin histórico cae a baseline; con histórico también puede caer honestamente
    # si el modelo no baja el MAE en ≥ 2 % frente al último valor conocido.
    assert payload["demanda"]["uses_model"] in (True, False)
