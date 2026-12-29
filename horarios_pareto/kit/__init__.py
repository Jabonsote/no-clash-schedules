"""K1 · Kit reutilizable de horarios para dominios distintos a la preparatoria.

El problema nunca fue de escuelas: fue encajar personas, recursos y tiempo sin
romper reglas. Escriba un JSON con su dominio y ejecute::

    python3 -m horarios_pareto.kit mi_dominio.json --out horario.json

El adaptador convierte el JSON en ``SchoolInstance``, reutiliza el motor maduro
(CP-SAT → LNS → NSGA-II + validador H01–H30 + ML si hay histórico) y devuelve
filas genéricas auditablemente validadas.
"""

from horarios_pareto.kit.adaptador import adaptar, desadaptar, session_id
from horarios_pareto.kit.cli import ejecutar, main
from horarios_pareto.kit.schema import (
    ActorSpec,
    DomainConfig,
    EventSpec,
    ParticipantSpec,
    ResourceSpec,
    TaskSessionSpec,
    TaskSpec,
    load_config,
    validate_config,
)

__all__ = [
    "ActorSpec",
    "DomainConfig",
    "EventSpec",
    "ParticipantSpec",
    "ResourceSpec",
    "TaskSessionSpec",
    "TaskSpec",
    "adaptar",
    "desadaptar",
    "ejecutar",
    "load_config",
    "main",
    "session_id",
    "validate_config",
]
