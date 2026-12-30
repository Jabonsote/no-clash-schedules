"""Benchmark de scale_benchmarkbilidad por réplica de planteles independientes.

Mide el crecimiento del tamaño del modelo y del tiempo de cómputo al replicar
planteles sin acoplamiento entre sedes. No simula un plantel único gigante ni
traslados, docentes compartidos o contención de recursos entre sedes.
"""

from __future__ import annotations

import json
import math
import platform
import time
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

from noclash import domain as D
from noclash.generator import generate_instance
from noclash.optimizer import optimize
from noclash.validator import validate

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
BENCHMARK_PATH = DATA_DIR / "benchmark_scale_benchmark.json"

FACTORES_DEFECTO = (1.0, 1.5, 2.0)
TIME_LIMIT_DEFECTO = 30.0
SEED_DEFECTO = 42

NOTE_TEXT = (
    "Medición clara por réplica de planteles independientes sin acoplamiento entre "
    "ellos: mide el crecimiento del modelo (sesiones, variables CP-SAT y tiempo), NO "
    "simula un plantel único gigante ni traslados, docentes compartidos o contención "
    "de aulas entre sedes."
)


@dataclass
class EscalaRun:
    """Resultado real de una corrida del benchmark de scale_benchmark."""

    factor: float
    planteles: int
    groups: int
    sessions: int
    feasible: bool
    front_size: int
    runtime_s: float
    violations_best: int
    status: str
    nota: str

    def to_dict(self) -> dict:
        """Serializa la corrida a diccionario JSON-compatible."""
        return asdict(self)


def _fracciones_planteles(factor: float) -> list[float]:
    """Devuelve la fracción de grupos de cada plantel para el factor solicitado."""
    if not math.isfinite(factor) or factor <= 0:
        raise ValueError("factor debe ser un número finito mayor que 0")
    planteles = max(1, math.ceil(factor - 1e-12))
    return [min(1.0, max(0.0, factor - index)) for index in range(planteles)]


def _prefijar_instancia(
    base: D.SchoolInstance, fraccion: float, prefix: str
) -> tuple[list[D.Group], list[D.Room], list[D.Professor], list[D.Course],
           list[D.Student], list[D.SchoolEvent], list[D.HistoricalRecord],
           dict[str, D.Meeting]]:
    """Construye un plantel disjunto con IDs prefijados y recorte determinism."""
    count = min(len(base.groups), round(len(base.groups) * fraccion))
    chosen_groups = sorted(base.groups, key=lambda g: g.id)[:count]
    chosen_ids = {g.id for g in chosen_groups}

    rooms = [
        replace(r, id=f"{prefix}{r.id}", name=f"{prefix}{r.name}")
        for r in base.rooms
    ]
    professors = [
        replace(p, id=f"{prefix}{p.id}", name=f"{prefix}{p.name}")
        for p in base.professors
    ]
    courses = [
        replace(
            c,
            id=f"{prefix}{c.id}",
            prerequisites=tuple(f"{prefix}{pid}" for pid in c.prerequisites),
        )
        for c in base.courses
    ]
    students = [replace(s, id=f"{prefix}{s.id}") for s in base.students]

    groups = [
        replace(
            g,
            id=f"{prefix}{g.id}",
            course_id=f"{prefix}{g.course_id}",
            professor_id=f"{prefix}{g.professor_id}",
            student_ids=tuple(f"{prefix}{sid}" for sid in g.student_ids),
            sessions=tuple(
                replace(sp, id=f"{prefix}{sp.id}") for sp in g.sessions
            ),
        )
        for g in chosen_groups
    ]

    events = []
    for ev in base.events:
        scoped = tuple(f"{prefix}{gid}" for gid in ev.group_ids if gid in chosen_ids)
        if ev.group_ids and not scoped:
            continue
        events.append(replace(ev, id=f"{prefix}{ev.id}", group_ids=scoped))

    historical = [
        replace(
            h,
            group_id=f"{prefix}{h.group_id}",
            course_id=f"{prefix}{h.course_id}",
        )
        for h in base.historical
        if h.group_id in chosen_ids
    ]

    allowed_sessions = {sp.id for g in chosen_groups for sp in g.sessions}
    baseline = {
        f"{prefix}{sid}": replace(
            m,
            session_id=f"{prefix}{m.session_id}",
            group_id=f"{prefix}{m.group_id}",
            professor_id=f"{prefix}{m.professor_id}",
            room_id=f"{prefix}{m.room_id}",
        )
        for sid, m in base.baseline.items()
        if sid in allowed_sessions
    }
    return groups, rooms, professors, courses, students, events, historical, baseline


def instancia_scale_benchmarkda(factor: float, seed: int = 42) -> D.SchoolInstance:
    """Replica la instancia base por planteles disjuntos según ``factor``.

    Para ``factor == 1.0`` devuelve exactamente ``generate_instance(seed)``.
    Para ``factor > 1`` crea ``ceil(factor)`` planteles con IDs prefijados
    ``P1-``, ``P2-``, ...; cada plantel parcial conserva el prefijo de grupos
    del base (recorte determinism) junto con todos sus recursos, y el factor
    total de grupos es ``round(n_grupos_base * factor)``.
    """
    fracciones = _fracciones_planteles(factor)
    base = generate_instance(seed)
    if factor == 1.0:
        return base

    groups: list[D.Group] = []
    rooms: list[D.Room] = []
    professors: list[D.Professor] = []
    courses: list[D.Course] = []
    students: list[D.Student] = []
    events: list[D.SchoolEvent] = []
    historical: list[D.HistoricalRecord] = []
    baseline: dict[str, D.Meeting] = {}

    for index, fraccion in enumerate(fracciones, start=1):
        prefix = f"P{index}-"
        plantel = _prefijar_instancia(base, fraccion, prefix)
        groups.extend(plantel[0])
        rooms.extend(plantel[1])
        professors.extend(plantel[2])
        courses.extend(plantel[3])
        students.extend(plantel[4])
        events.extend(plantel[5])
        historical.extend(plantel[6])
        baseline.update(plantel[7])

    planteles = len(fracciones)
    factor_label = f"{factor:g}"
    return D.SchoolInstance(
        id=f"{base.id}-scale_benchmark-{factor_label}x-{planteles}planteles",
        name=(
            f"{base.name} · Escala {factor_label}× "
            f"({planteles} planteles independientes sin acoplamiento)"
        ),
        rooms=rooms,
        professors=professors,
        courses=courses,
        groups=groups,
        students=students,
        events=events,
        historical=historical,
        baseline=baseline,
        block_times=dict(base.block_times),
        days=tuple(base.days),
        seed=base.seed,
    )


def _nota_corrida(
    factor: float,
    fracciones: list[float],
    base_groups: int,
    metrics: dict,
) -> str:
    """Construye una nota verificable con la política de scale_benchmark y métricas reales."""
    recortes = ", ".join(
        f"P{i}={round(base_groups * fraccion)}"
        for i, fraccion in enumerate(fracciones, start=1)
    )
    detalle = (
        f"Recorte determinism de grupos por plantel ({recortes} sobre "
        f"{base_groups} del base); los recursos de cada plantel "
        "se replican completos y no se comparten entre sedes."
        if factor != 1.0
        else "Instancia base sin réplica (factor 1.0)."
    )
    estado = (
        f"CP-SAT={metrics.get('cpsat_status', 'NONE')}, "
        f"LNS={metrics.get('lns_improvements', 0)}, "
        f"NSGA-II={metrics.get('moea_improvements', 0)}, "
        f"evaluaciones={metrics.get('evaluations', 0)}."
    )
    return f"{NOTE_TEXT} {detalle} {estado}"


def benchmark_scale_benchmark(
    factores: tuple[float, ...] = FACTORES_DEFECTO,
    seed: int = SEED_DEFECTO,
    time_limit: float = TIME_LIMIT_DEFECTO,
) -> list[EscalaRun]:
    """Ejecuta ``optimize`` y ``validate`` para cada factor con presupuesto común."""
    corridas: list[EscalaRun] = []
    base_groups = len(generate_instance(seed).groups)
    for factor in factores:
        fracciones = _fracciones_planteles(factor)
        instance = instancia_scale_benchmarkda(factor, seed)
        started = time.monotonic()
        result = optimize(instance, seed=seed, time_limit=time_limit)
        runtime_s = round(time.monotonic() - started, 3)
        best = result.front[0] if result.front else None
        report = validate(instance, best) if best is not None else None
        feasible = bool(best is not None and report is not None and report.valid)
        violations_best = len(report.violations) if report is not None else -1
        status = str(result.metrics.get("cpsat_status", "NONE"))
        if not feasible:
            status = f"SIN_FACTIBLE/{status}"
        corridas.append(
            EscalaRun(
                factor=float(factor),
                planteles=len(fracciones),
                groups=len(instance.groups),
                sessions=len(instance.session_map()),
                feasible=feasible,
                front_size=len(result.front),
                runtime_s=runtime_s,
                violations_best=violations_best,
                status=status,
                nota=_nota_corrida(factor, fracciones, base_groups, result.metrics),
            )
        )
    return corridas


def _versiones() -> dict[str, str]:
    """Devuelve versiones reales de las dependencias relevantes."""
    versions: dict[str, str] = {"python": platform.python_version()}
    for name in ("numpy", "ortools", "pymoo"):
        try:
            module = __import__(name)
            versions[name] = str(getattr(module, "__version__", "desconocida"))
        except ImportError:
            versions[name] = "no instalada"
    return versions


def main() -> None:
    """Escribe ``data/benchmark_scale_benchmark.json`` con corridas y metadatos reales."""
    corridas = benchmark_scale_benchmark(FACTORES_DEFECTO, SEED_DEFECTO, TIME_LIMIT_DEFECTO)
    payload = {
        "meta": {
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "seed": SEED_DEFECTO,
            "factores": list(FACTORES_DEFECTO),
            "time_limit_s": TIME_LIMIT_DEFECTO,
            "plataforma": platform.platform(),
            "versiones": _versiones(),
            "metodo": (
                "Réplica de planteles independientes con IDs disjuntos; optimize() "
                "sin pronóstico de demanda y con la misma semilla y presupuesto por factor; "
                "mejor solución verificada con validate()."
            ),
            "limitacion": NOTE_TEXT,
        },
        "corridas": [run.to_dict() for run in corridas],
        "runs": [run.to_dict() for run in corridas],
        "resumen": {
            "total_corridas": len(corridas),
            "todas_factibles": all(run.feasible for run in corridas),
            "runtime_total_s": round(sum(run.runtime_s for run in corridas), 3),
        },
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BENCHMARK_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    for run in corridas:
        print(
            f"factor={run.factor:g} | planteles={run.planteles} | "
            f"grupos={run.groups} | sesiones={run.sessions} | "
            f"factible={run.feasible} | frente={run.front_size} | "
            f"tiempo={run.runtime_s:.3f}s | violaciones={run.violations_best} | "
            f"estado={run.status}"
        )
    print(f"Escrito {BENCHMARK_PATH}")


if __name__ == "__main__":
    main()
