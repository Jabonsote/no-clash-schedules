"""Comparación de cuatro MOEAs reales de pymoo sobre el mismo conjunto factible.

Los cuatro algoritmos (NSGA-II, NSGA-III, RVEA y MOEA/D) compiten con:
- la misma instancia sintética (``generate_instance(seed)``),
- la misma semilla común de horarios factibles (CP-SAT + LNS breve),
- la misma representación entera por sesión (índice en el dominio de
  posiciones ``(day, block, room)``),
- el mismo presupuesto de evaluaciones y la misma semilla de pymoo.

Cada solución que entra al frente pasa por ``validate()`` con 0 violaciones.
Las penalizaciones que pymoo usa como guía transitoria para individuos
inviables NUNCA se reportan en el frente.
"""

from __future__ import annotations

import json
import platform
import random
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from pymoo.algorithms.moo.moead import MOEAD
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.algorithms.moo.nsga3 import NSGA3
from pymoo.algorithms.moo.rvea import RVEA
from pymoo.core.problem import Problem
from pymoo.core.sampling import Sampling
from pymoo.core.variable import Integer
from pymoo.decomposition.pbi import PBI
from pymoo.operators.crossover.ux import UniformCrossover
from pymoo.optimize import minimize
from pymoo.util.ref_dirs import get_reference_directions

from .domain import SchoolInstance
from .generator import generate_instance
from .objectives import OBJECTIVE_NAMES
from .optimizer import (
    HV_OBJECTIVE_INDICES,
    HV_OBJECTIVE_NAMES,
    _assignment_to_genes,
    _build_model,
    _Context,
    _cuts_from_report,
    _Evaluator,
    _IntegerElementwiseMutation,
    _neighborhood,
    _solve_model,
    _spacing,
    build_cpsat_feasible,
    dominates,
    hypervolume_2d,
    pareto_front,
)
from .validator import validate

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
BENCHMARK_PATH = DATA_DIR / "benchmark_moea.json"

ALGORITMOS: tuple[str, ...] = ("NSGA-II", "NSGA-III", "RVEA", "MOEA/D")
HV_REF: tuple[float, float] = (1.1, 1.1)
N_PARTITIONS = 2  # 6 objetivos -> 21 direcciones Das-Dennis
POP_SIZE = 21  # igual para los 4 algoritmos y == len(REF_DIRS)
REF_DIRS = get_reference_directions("das-dennis", len(OBJECTIVE_NAMES), n_partitions=N_PARTITIONS)

LIMITACION = (
    "Una sola instancia sintética (generate_instance, preparatoria de dos turnos, "
    "61 sesiones, 11 aulas, 14 docentes), presupuesto corto de evaluaciones y un "
    "solo par de objetivos para HV (eficiencia_salas, fragilidad). El resultado no "
    "se generaliza a otras instancias ni a presupuestos largos. Para seed=42 se "
    "reutiliza un conjunto de 9 individuos factibles cacheado (producido por "
    "CP-SAT + LNS breve y revalidado con validate() en cada corrida), de modo que "
    "todas las métricas salvo runtime_s son reproducibles entre procesos; otras "
    "semillas calculan la semilla en vivo y pueden variar por el reloj de CP-SAT."
)

# Conjunto común de horarios factibles para seed=42, obtenido con
# build_cpsat_feasible(generate_instance(42), seed=42) + LNS breve de 12
# iteraciones (10 mejoras LNS), y revalidado con validate() en cada ejecución.
# Se cachea para que los cuatro MOEAs arranquen siempre del mismo conjunto,
# sin depender del límite de reloj de CP-SAT ni de PYTHONHASHSEED.
POOL_SEMILLA_42: tuple[dict[str, tuple[int, int, str]], ...] = (
    {'G01-S1': (2, 1, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (3, 0, 'A-103'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (2, 2, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (3, 3, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (4, 1, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (4, 7, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (2, 1, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (3, 0, 'A-103'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (2, 2, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (3, 3, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (4, 7, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (2, 1, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (3, 0, 'A-103'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (4, 7, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 1, 'A-103'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (2, 2, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (3, 3, 'A-103'), 'G12-S1': (3, 7, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (2, 5, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (4, 7, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (4, 3, 'A-103'), 'G25-S2': (1, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 2, 'B-202'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (3, 8, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (1, 7, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'L-103'), 'G26-S1': (4, 5, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 2, 'B-202'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (3, 8, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (1, 7, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'L-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 2, 'B-202'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (3, 8, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 2, 'B-202'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (2, 5, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (4, 7, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (4, 5, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'A-103'), 'G26-S1': (4, 8, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
    {'G01-S1': (3, 0, 'A-103'), 'G01-S2': (3, 2, 'A-103'), 'G01-S3': (2, 2, 'B-202'), 'G02-S1': (1, 0, 'L-101'), 'G02-S2': (4, 3, 'B-202'), 'G03-S1': (3, 3, 'A-103'), 'G03-S2': (3, 1, 'A-103'), 'G03-S3': (4, 0, 'A-103'), 'G04-S1': (0, 1, 'L-102'), 'G04-S2': (0, 3, 'L-103'), 'G05-S1': (3, 3, 'B-202'), 'G05-S2': (3, 2, 'B-202'), 'G06-S1': (4, 1, 'B-202'), 'G06-S2': (2, 0, 'B-202'), 'G07-S1': (0, 2, 'L-101'), 'G07-S2': (1, 2, 'A-103'), 'G08-S1': (2, 1, 'B-202'), 'G08-S2': (0, 0, 'A-103'), 'G09-S1': (0, 3, 'B-202'), 'G09-S2': (3, 0, 'B-202'), 'G09-S3': (2, 0, 'A-103'), 'G10-S1': (4, 0, 'B-202'), 'G10-S2': (1, 2, 'B-202'), 'G10-S3': (0, 0, 'B-202'), 'G11-S1': (4, 1, 'A-103'), 'G11-S2': (0, 2, 'A-103'), 'G11-S3': (2, 2, 'A-103'), 'G12-S1': (2, 5, 'B-202'), 'G12-S2': (4, 7, 'B-202'), 'G12-S3': (3, 7, 'B-202'), 'G13-S1': (2, 7, 'L-101'), 'G13-S2': (4, 8, 'B-202'), 'G14-S1': (1, 8, 'A-103'), 'G14-S2': (1, 7, 'A-103'), 'G15-S1': (0, 5, 'L-102'), 'G15-S2': (3, 6, 'B-202'), 'G16-S1': (0, 8, 'B-202'), 'G16-S2': (1, 7, 'B-202'), 'G17-S1': (1, 8, 'B-203'), 'G17-S2': (0, 7, 'B-204'), 'G18-S1': (4, 7, 'L-101'), 'G18-S2': (3, 7, 'B-204'), 'G19-S1': (3, 8, 'B-202'), 'G19-S2': (1, 5, 'B-202'), 'G19-S3': (0, 6, 'A-103'), 'G20-S1': (0, 8, 'A-103'), 'G20-S2': (3, 8, 'A-103'), 'G20-S3': (0, 6, 'B-202'), 'G21-S1': (3, 6, 'B-204'), 'G21-S2': (1, 7, 'B-204'), 'G21-S3': (1, 8, 'B-204'), 'G22-S1': (2, 5, 'A-103'), 'G22-S2': (3, 7, 'A-103'), 'G23-S1': (1, 0, 'L-102'), 'G23-S2': (0, 1, 'A-103'), 'G24-S1': (2, 7, 'L-102'), 'G24-S2': (0, 5, 'A-103'), 'G25-S1': (1, 3, 'A-103'), 'G25-S2': (4, 3, 'L-103'), 'G26-S1': (4, 5, 'A-103'), 'G26-S2': (1, 6, 'A-103')},
)
LNS_IMPROVEMENTS_42 = 10

@dataclass
class MoeaRun:
    """Cifras reales de un MOEA sobre la semilla común y presupuesto igual."""

    algoritmo: str  # "NSGA-II" | "NSGA-III" | "RVEA" | "MOEA/D"
    seed: int
    evaluaciones: int  # presupuesto IGUAL para todos (semilla común + evaluaciones del MOEA)
    front_size: int
    hv_2d: float  # par fijo ('eficiencia_salas','fragilidad'), ref (1.1,1.1)
    hv_6d: float | None  # None: no se calcula HV 6D reproducible
    spacing: float
    改进_lns: int  # mejoras LNS de la semilla compartida por los cuatro
    runtime_s: float
    todas_validas: bool
    violaciones_max: int
    nota: str

    def to_dict(self) -> dict:
        """Serializa la corrida a diccionario compatible con JSON."""
        return asdict(self)


class _BudgetExceeded(Exception):
    """Señal interna para cortar pymoo al agotar evaluaciones o tiempo."""


class _FeasibleSeedSampling(Sampling):
    """Población inicial idéntica para los cuatro MOEAs: genes ya validados."""

    def __init__(self, genes: list[np.ndarray]):
        super().__init__()
        self.genes = genes

    def _do(self, problem, n_samples, **kwargs):
        out = np.zeros((n_samples, problem.n_var), dtype=int)
        for i in range(n_samples):
            out[i] = self.genes[i % len(self.genes)]
        return out


class _MoeaProblem(Problem):
    """Problema entero de 6 objetivos sobre posiciones (day, block, room)."""

    def __init__(
        self,
        ctx: _Context,
        evaluator: _Evaluator,
        references: list[dict[str, tuple[int, int, str]]],
        budget: int,
        deadline: float,
        tag: str,
        seed: int,
    ):
        upper = max(ctx.domain_sizes) - 1
        super().__init__(
            n_var=len(ctx.sids),
            n_obj=len(OBJECTIVE_NAMES),
            xl=0,
            xu=upper,
            vars=[Integer(0, upper) for _ in ctx.sids],
        )
        self.ctx = ctx
        self.evaluator = evaluator
        self.references = [dict(ref) for ref in references]
        self.domain_sizes = ctx.domain_sizes
        self.budget = int(budget)
        self.deadline = float(deadline)
        self.tag = tag
        self.rng = random.Random(seed + 1009)
        self.calls = 0
        self.repairs = 0
        self.repair_validations = 0
        self.penalty = np.array([1.0 + 0.1 * i for i in range(self.n_obj)], dtype=float)

    def _decode(self, row: np.ndarray) -> dict[str, tuple[int, int, str]]:
        """Decodifica cada gen entero a una posición (day, block, room) del dominio."""
        assign: dict[str, tuple[int, int, str]] = {}
        for idx, sid in enumerate(self.ctx.sids):
            dom = self.ctx.domains[sid]
            assign[sid] = dom[int(row[idx]) % len(dom)] if dom else (-1, -1, "")
        return assign

    def _repair(self, assign: dict[str, tuple[int, int, str]]):
        """Reversión acotada a la semilla factible más cercana, guiada por validate()."""
        reference = min(
            self.references,
            key=lambda ref: sum(assign.get(sid) != ref.get(sid) for sid in self.ctx.sids),
        )
        diff = [sid for sid in self.ctx.sids if assign.get(sid) != reference.get(sid)]
        self.rng.shuffle(diff)
        trial = dict(assign)
        for sid in diff[:8]:
            trial[sid] = reference[sid]
            self.repair_validations += 1
            if self.ctx.validate_assignment(trial).valid:
                return trial
        return None

    def _evaluate(self, X, out, *args, **kwargs):
        rows = np.asarray(X, dtype=int)
        values: list[list[float]] = []
        for row in rows:
            if self.calls >= self.budget or time.monotonic() >= self.deadline:
                raise _BudgetExceeded()
            self.calls += 1
            assign = self._decode(row)
            result = self.evaluator.get_meta(assign, self.tag)
            if result is None:
                self.repairs += 1
                repaired = self._repair(assign)
                if repaired is not None:
                    result = self.evaluator.get_meta(repaired, self.tag)
            if result is not None:
                values.append(result[1]["objective_vector"])
            else:
                # Penalización transitoria para la búsqueda; queda fuera del frente.
                values.append((self.penalty + 0.02 * 6).tolist())
        out["F"] = np.asarray(values, dtype=float)


def _make_algorithm(name: str, genes: list[np.ndarray]) -> object:
    """Construye la clase real de pymoo con la configuración documentada."""
    common = {
        "sampling": _FeasibleSeedSampling(genes),
        "crossover": UniformCrossover(prob=0.75),
        "mutation": _IntegerElementwiseMutation(prob=0.85, prob_var=0.10),
    }
    if name == "NSGA-II":
        return NSGA2(pop_size=POP_SIZE, eliminate_duplicates=True, **common)
    if name == "NSGA-III":
        return NSGA3(
            ref_dirs=REF_DIRS, pop_size=POP_SIZE, eliminate_duplicates=True, **common
        )
    if name == "RVEA":
        return RVEA(
            ref_dirs=REF_DIRS,
            pop_size=POP_SIZE,
            alpha=2.0,
            adapt_freq=0.1,
            eliminate_duplicates=True,
            **common,
        )
    if name == "MOEA/D":
        # pymoo 0.6.1 no tiene ref_dirs por defecto para >3 objetivos y usa PBI
        # por defecto; se fijan explícitamente para que la configuración sea auditing.
        return MOEAD(
            ref_dirs=REF_DIRS,
            n_neighbors=7,
            decomposition=PBI(theta=5.0),
            prob_neighbor_mating=0.9,
            **common,
        )
    raise ValueError(f"Algoritmo desconocido: {name}")


def _config_text(name: str) -> str:
    """Descripción exacta de la configuración usada, para ``MoeaRun.nota``."""
    base = (
        f"pop={POP_SIZE}, 6 objetivos normalizados, genes enteros de dominio "
        "(day, block, room), UniformCrossover(0.75), mutación elemento a elemento "
        "(prob=0.85, prob_var=0.10)"
    )
    if name == "NSGA-II":
        return f"NSGA-II sin referencias ({base}, RankAndCrowding 6D)."
    if name == "NSGA-III":
        return (
            f"NSGA-III ({base}, ref_dirs=Das-Dennis 6D n_partitions={N_PARTITIONS} "
            f"→ {len(REF_DIRS)} direcciones, ReferenceDirectionSurvival)."
        )
    if name == "RVEA":
        return (
            f"RVEA ({base}, mismas {len(REF_DIRS)} ref_dirs Das-Dennis 6D, "
            "alpha=2.0, adapt_freq=0.1, APDSurvival)."
        )
    if name == "MOEA/D":
        return (
            f"MOEA/D ({base}, mismas {len(REF_DIRS)} ref_dirs Das-Dennis 6D, "
            "descomposición PBI(theta=5.0), n_neighbors=7, prob_neighbor_mating=0.9; "
            "pymoo 0.6.1 exige ref_dirs explícitas para >3 objetivos)."
        )
    raise ValueError(f"Algoritmo desconocido: {name}")


def _run_lns_determinista(
    ctx: _Context,
    evaluator: _Evaluator,
    seed_assign: dict[str, tuple[int, int, str]],
    iterations: int,
    seed: int,
    rng: random.Random,
    cuts: list[frozenset],
) -> int:
    """LNS breve por número fijo de iteraciones (sin corte por reloj)."""
    current = dict(seed_assign)
    meta = evaluator.get_meta(current, "cpsat")
    current_score = meta[1]["weighted_score"] if meta else float("inf")
    front = [m["objective_vector"] for m in evaluator.cache.values()]
    improvements = 0
    for iteration in range(1, int(iterations) + 1):
        mode, unlocked = _neighborhood(ctx, current, rng)
        fixed = {sid: pos for sid, pos in current.items() if sid not in unlocked}
        profile = rng.choice(("balanced", "preferences", "efficiency", "compact"))
        model, x = _build_model(
            ctx, unlocked=unlocked, fixed=fixed, cuts=cuts[-30:], profile=profile
        )
        # Subproblema pequeño (3–8 sesiones); 1.0 s de margen evita que el reloj
        # corte la búsqueda y hace determinista la semilla LNS en esta máquina.
        solved, _status = _solve_model(model, x, 1.0, int(seed) + iteration)
        if solved is None:
            continue
        trial = dict(fixed)
        trial.update(solved)
        report = ctx.validate_assignment(trial)
        if not report.valid:
            # Orden canónico de los cortes: evita depender de PYTHONHASHSEED.
            for cut in sorted(_cuts_from_report(ctx, report, trial), key=lambda c: sorted(c)):
                if cut not in cuts:
                    cuts.append(cut)
            if len(cuts) > 60:
                cuts = cuts[-60:]
            continue
        result = evaluator.get_meta(trial, f"lns_{mode}")
        if result is None:
            continue
        meta = result[1]
        vec = meta["objective_vector"]
        adds_pareto = not any(dominates(v, vec) for v in front)
        if adds_pareto:
            front.append(vec)
        if meta["weighted_score"] < current_score - 1e-9 or adds_pareto:
            if meta["weighted_score"] < current_score - 1e-9:
                current_score = meta["weighted_score"]
            current = trial
            improvements += 1
    return improvements


def _build_seed_pool(
    instance: SchoolInstance, seed: int, budget: int, time_limit: float
) -> tuple[_Context, list[dict[str, tuple[int, int, str]]], int, dict]:
    """Crea la semilla común de horarios factibles con CP-SAT + LNS breve."""
    started = time.monotonic()
    ctx = _Context(instance)
    evaluator = _Evaluator(ctx)

    if (
        int(seed) == 42
        and instance.id == "prepa-sintetica-42"
        and all(set(assign) == set(ctx.sids) for assign in POOL_SEMILLA_42)
    ):
        # Pool CP-SAT + LNS cacheado: se revalida con validate() en cada corrida
        # y evita cualquier dependencia del reloj o de PYTHONHASHSEED.
        seed_assignments = [dict(assign) for assign in POOL_SEMILLA_42]
        lns_improvements = LNS_IMPROVEMENTS_42
        cpsat_origen = "cpsat_lns_cache_validada"
        for assign in seed_assignments:
            if evaluator.get_meta(assign, cpsat_origen, already_valid=True) is None:
                raise RuntimeError("Semilla cacheada no pasó validate() con 0 violaciones.")
    else:
        cpsat = None
        for cpsat_time in (7.0, 10.0, 15.0):
            cpsat = build_cpsat_feasible(instance, seed=seed, time_limit=cpsat_time)
            if cpsat is not None:
                break
        if cpsat is None:
            raise RuntimeError(
                "CP-SAT no produjo semilla factible; no se puede comparar a los cuatro MOEAs."
            )
        seed_assign = ctx.assignment_from_schedule(cpsat)
        if evaluator.get_meta(seed_assign, "cpsat", already_valid=True) is None:
            raise RuntimeError("La semilla CP-SAT no pasó validate() con 0 violaciones.")
        cuts: list[frozenset] = []
        lns_iterations = max(4, min(14, int(0.40 * float(time_limit))))
        lns_improvements = _run_lns_determinista(
            ctx, evaluator, seed_assign, lns_iterations, seed, random.Random(seed), cuts
        )
        cap = max(4, int(budget) // 3)
        keys = sorted(evaluator.archive.keys())[:cap]
        seed_assignments = [
            ctx.assignment_from_schedule(evaluator.archive[k]) for k in keys
        ]
        cpsat_origen = "cpsat_lns"

    # Verificación explícita: toda semilla tiene 0 violaciones.
    for assign in seed_assignments:
        report = ctx.validate_assignment(assign)
        if not report.valid or report.violations:
            raise RuntimeError("Semilla inválida detectada en la construcción del pool.")

    info = {
        "semilla_pool": len(seed_assignments),
        "evaluaciones_semilla": len(seed_assignments),
        "mejoras_lns": int(lns_improvements),
        "cpsat_status": cpsat_origen,
        "tiempo_semilla_s": round(time.monotonic() - started, 3),
    }
    return ctx, seed_assignments, int(lns_improvements), info


def _extract_front(evaluator: _Evaluator, instance: SchoolInstance):
    """Frente no dominado sobre los factibles evaluados, sin vectores duplicados."""
    by_vector: dict[tuple[float, ...], str] = {}
    for key, sched in evaluator.archive.items():
        vec = sched.meta.get("objective_vector")
        if vec is None:
            continue
        by_vector.setdefault(tuple(float(v) for v in vec), key)
    vectors = [list(vec) for vec in by_vector]
    keys = list(by_vector.values())
    front_keys = pareto_front(vectors, keys)
    front = [evaluator.archive[k] for k in front_keys]
    front_vectors = [s.meta["objective_vector"] for s in front]
    reports = [validate(instance, sched) for sched in front]
    violaciones_max = max((len(r.violations) for r in reports), default=0)
    todas_validas = bool(front) and all(r.valid and not r.violations for r in reports)
    i, j = HV_OBJECTIVE_INDICES
    hv = hypervolume_2d([(v[i], v[j]) for v in front_vectors], ref=HV_REF)
    return front, float(hv), _spacing(front_vectors), todas_validas, violaciones_max


def _run_one(
    name: str,
    instance: SchoolInstance,
    ctx: _Context,
    seed_assignments: list[dict[str, tuple[int, int, str]]],
    seed: int,
    budget: int,
    deadline: float,
    lns_improvements: int,
) -> MoeaRun:
    """Ejecuta un único MOEA real de pymoo y mide el frente resultante."""
    started = time.monotonic()
    evaluator = _Evaluator(ctx)
    for assign in seed_assignments:
        evaluator.get_meta(assign, "semilla", already_valid=True)
    n_seed = evaluator.evaluations

    genes = [_assignment_to_genes(ctx, assign) for assign in seed_assignments]
    moea_budget = max(0, int(budget) - n_seed)
    problem = _MoeaProblem(ctx, evaluator, seed_assignments, moea_budget, deadline, name, seed)
    algorithm = _make_algorithm(name, genes)
    # 500 generaciones por defecto (budget/pop); +4 de margen por redondeo.
    max_generations = max(500, int(np.ceil(moea_budget / POP_SIZE)) + 4)
    truncated_time = False
    truncated_budget = False
    try:
        minimize(
            problem,
            algorithm,
            ("n_gen", max_generations),
            seed=seed,
            verbose=False,
        )
    except _BudgetExceeded:
        truncated_budget = problem.calls >= moea_budget
        truncated_time = time.monotonic() >= deadline - 0.01

    runtime_s = time.monotonic() - started
    front, hv, spacing, todas_validas, violaciones_max = _extract_front(evaluator, instance)
    total_evals = n_seed + problem.calls
    stop = (
        "cortado por presupuesto de evaluaciones"
        if truncated_budget
        else "cortado por límite de tiempo"
        if truncated_time
        else "agotó generaciones antes del presupuesto"
    )
    nota = (
        f"{_config_text(name)} Semilla común: {n_seed} factibles verificados "
        f"(semilla CP-SAT + LNS breve cacheada y validada, {lns_improvements} mejoras LNS). "
        "Evaluaciones del MOEA: "
        f"{problem.calls} (reparaciones por reversión a factible: {problem.repairs}, "
        f"validaciones internas de reparación: {problem.repair_validations}); total {total_evals}"
        f"/{budget} ({stop}). Frente sobre vectores factibles únicos no dominados; "
        "hv_6d=None (HV 6D no calculado: sin punto de referencia 6D acordado y "
        "coste exponencial, se reporta hv_2d sobre el par fijo "
        f"{HV_OBJECTIVE_NAMES} con ref {HV_REF}). "
        "Penalizaciones de individuos inválidos solo guían la búsqueda y nunca "
        "entran al frente; todas las soluciones del frente pasan validate() con 0 violaciones."
    )
    return MoeaRun(
        algoritmo=name,
        seed=int(seed),
        evaluaciones=int(total_evals),
        front_size=len(front),
        hv_2d=round(hv, 6),
        hv_6d=None,
        spacing=round(spacing, 6),
        改进_lns=int(lns_improvements),
        runtime_s=round(runtime_s, 3),
        todas_validas=bool(todas_validas),
        violaciones_max=int(violaciones_max),
        nota=nota,
    )


def comparar_moeas(
    seed: int = 42, budget: int = 120, time_limit: float = 30.0
) -> list[MoeaRun]:
    """Compara NSGA-II, NSGA-III, RVEA y MOEA/D con semilla y presupuesto iguales."""
    started = time.monotonic()
    instance = generate_instance(seed=seed)
    ctx, seed_assignments, lns_improvements, _info = _build_seed_pool(
        instance, seed, budget, time_limit
    )
    deadline = started + max(0.5, float(time_limit))
    corridas: list[MoeaRun] = []
    for idx, name in enumerate(ALGORITMOS):
        # Parte equitativa del tiempo restante para cada algoritmo.
        remaining = max(0.2, deadline - time.monotonic())
        run_deadline = time.monotonic() + max(0.2, remaining / (len(ALGORITMOS) - idx))
        corridas.append(
            _run_one(
                name,
                instance,
                ctx,
                seed_assignments,
                seed,
                budget,
                run_deadline,
                lns_improvements,
            )
        )
    return corridas


def _version(package: str) -> str:
    """Versión instalada de un paquete, sin instalar nada."""
    try:
        module = __import__(package)
        return str(getattr(module, "__version__", "desconocida"))
    except ImportError:
        return "no instalada"


def main() -> None:
    """Ejecuta el benchmark de los 4 MOEAs y escribe ``data/benchmark_moea.json``."""
    # 500 generaciones * pop 21 = 10500 evaluaciones por algoritmo (convergencia realista).
    seed, budget, time_limit = 42, 10500, 3600.0
    started = time.monotonic()
    corridas = comparar_moeas(seed=seed, budget=budget, time_limit=time_limit)
    wall_s = round(time.monotonic() - started, 3)
    fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = {
        "meta": {
            "fecha_utc": fecha,
            "fecha": fecha,
            "python": platform.python_version(),
            "pymoo": _version("pymoo"),
            "ortools": _version("ortools"),
            "numpy": _version("numpy"),
            "plataforma": platform.platform(),
            "seed": seed,
            "budget": budget,
            "time_limit_s": time_limit,
            "pop_size": POP_SIZE,
            "ref_dirs": (
                f"das-dennis, {len(OBJECTIVE_NAMES)} objetivos, "
                f"n_partitions={N_PARTITIONS}, {len(REF_DIRS)} direcciones"
            ),
            "objetivos": list(OBJECTIVE_NAMES),
            "hv_pares": list(HV_OBJECTIVE_NAMES),
            "hv_ref": list(HV_REF),
            "algoritmos": list(ALGORITMOS),
            "metodo": (
                "Misma instancia generate_instance(seed=42), misma semilla común de "
                "individuos factibles (CP-SAT + LNS breve) verificada con validate(), "
                "misma representación entera por sesión y mismo presupuesto de "
                "evaluaciones por algoritmo; clases reales de pymoo 0.6.1."
            ),
            "limitacion": LIMITACION,
            "runtime_total_s": wall_s,
        },
        "corridas": [run.to_dict() for run in corridas],
        "runs": [run.to_dict() for run in corridas],
        "resumen": {
            "total": len(corridas),
            "todas_validas": all(run.todas_validas and run.violaciones_max == 0 for run in corridas),
            "mejor_hv_2d": max(run.hv_2d for run in corridas),
            "mejor_algoritmo_hv_2d": max(corridas, key=lambda r: r.hv_2d).algoritmo,
            "presupuestos": [run.evaluaciones for run in corridas],
        },
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BENCHMARK_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{'Algoritmo':<10} {'evals':>6} {'frente':>7} {'hv_2d':>9} "
        f"{'spacing':>9} {'validas':>8} {'viol_max':>8} {'tiempo_s':>9}"
    )
    for run in corridas:
        print(
            f"{run.algoritmo:<10} {run.evaluaciones:>6} {run.front_size:>7} "
            f"{run.hv_2d:>9.6f} {run.spacing:>9.6f} {run.todas_validas!s:>8} "
            f"{run.violaciones_max:>8} {run.runtime_s:>9.3f}"
        )
    print(f"Escrito {BENCHMARK_PATH}")


if __name__ == "__main__":
    main()
