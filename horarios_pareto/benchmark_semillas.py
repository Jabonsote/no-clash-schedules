"""Benchmark multi-semilla del pipeline completo con cifras reales y sin red.

Ejecuta ``pipeline.run_pipeline`` para cada semilla con el mismo presupuesto de
reloj de pared y registra las cifras obtenidas sin interpolaciones ni valores
inventados. Si una corrida falla o no produce frente, se conserva como
``valido=False`` con la razón en ``nota``.
"""

from __future__ import annotations

import json
import platform
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from .pipeline import PipelineResult, run_pipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
BENCHMARK_PATH = DATA_DIR / "benchmark_semillas.json"

SEMILLAS_DEFECTO = (1, 2, 3, 4, 5, 6, 7, 42, 99, 2026)
TIME_LIMIT_DEFECTO = 30.0
SENTINELA_INT = -1
SENTINELA_FLOAT = -1.0

LIMITACION = (
    "Datos 100 % sintéticos de una sola familia de instancias (preparatoria de dos "
    "turnos generada por generate_instance), sin validación institucional. El presupuesto "
    "de optimización es de reloj de pared para CP-SAT/LNS/NSGA-II; la variabilidad entre "
    "semillas afecta al frente y al tiempo, NO a la fiabilidad de 0 violaciones de las "
    "30 reglas duras en las corridas válidas."
)


@dataclass
class SemillaRun:
    """Cifras reales de una corrida completa del pipeline para una semilla."""

    seed: int
    valido: bool
    violations_base: int
    violations_mejor: int
    front_size: int
    mae_ml: float
    mae_ml_baseline: float
    uses_model: bool
    mae_dl: float
    mae_lgbm: float
    uses_dl: bool
    runtime_s: float
    hv_2d: float
    nota: str

    def to_dict(self) -> dict:
        """Serializa la corrida a un diccionario compatible con JSON."""
        return asdict(self)


def _version(package: str) -> str:
    """Devuelve la versión instalada de una dependencia, sin instalar nada."""
    try:
        module = __import__(package)
        return str(getattr(module, "__version__", "desconocida"))
    except ImportError:
        return "no instalada"


def _versiones() -> dict[str, str]:
    """Versiones reales del entorno de ejecución."""
    return {
        "python": platform.python_version(),
        "ortools": _version("ortools"),
        "pymoo": _version("pymoo"),
        "lightgbm": _version("lightgbm"),
    }


def _run_fallido(seed: int, razon: str, wall_s: float) -> SemillaRun:
    """Construye un registro explícito de fallo con centinelas, sin cifras inventadas."""
    return SemillaRun(
        seed=int(seed),
        valido=False,
        violations_base=SENTINELA_INT,
        violations_mejor=SENTINELA_INT,
        front_size=SENTINELA_INT,
        mae_ml=SENTINELA_FLOAT,
        mae_ml_baseline=SENTINELA_FLOAT,
        uses_model=False,
        mae_dl=SENTINELA_FLOAT,
        mae_lgbm=SENTINELA_FLOAT,
        uses_dl=False,
        runtime_s=round(wall_s, 3),
        hv_2d=SENTINELA_FLOAT,
        nota=(
            f"FALLO (semilla {seed}): {razon.rstrip('.')}. "
            "Los valores -1 son centinela de 'no medido'."
        ),
    )


def _nota_corrida(result: PipelineResult, time_limit: float, wall_s: float) -> str:
    """Nota verificable con estado de CP-SAT, vecindarios y validez auditada."""
    metrics = result.optimization.metrics
    dl = result.dl
    ml = result.demand
    estado = (
        f"CP-SAT={metrics.get('cpsat_status', 'NONE')}, "
        f"LNS={metrics.get('lns_improvements', 0)}, "
        f"NSGA-II={metrics.get('moea_improvements', 0)}, "
        f"evaluaciones={metrics.get('evaluations', 0)}"
    )
    ml_estado = "modelo" if ml.uses_model else "baseline"
    dl_estado = "adoptado" if (dl and dl.uses_dl) else "descartado"
    return (
        f"Presupuesto optimize={time_limit:.1f}s (reloj de pared); tiempo total "
        f"run_pipeline={wall_s:.3f}s; {estado}. Demanda: {ml_estado} "
        f"(MAE {ml.mae_model:.4f} vs {ml.mae_baseline:.4f}); "
        f"DL surrogate: {dl_estado}"
        + (
            f" (MLP {dl.mae_dl:.5f} vs LightGBM {dl.mae_lgbm:.5f})."
            if dl is not None
            else " (no calculado)."
        )
        + " Auditoría: mejor solución validada con validate() sobre H01–H30; "
        "datos sintéticos, sin validación institucional."
    )


def _correr_semilla(seed: int, time_limit: float) -> SemillaRun:
    """Ejecuta ``run_pipeline`` para una semilla y extrae únicamente cifras reales."""
    started = time.monotonic()
    try:
        result = run_pipeline(seed=seed, time_limit=time_limit)
    except Exception as exc:  # noqa: BLE001
        return _run_fallido(
            seed,
            f"excepción {type(exc).__name__}: {exc}",
            time.monotonic() - started,
        )
    wall_s = round(time.monotonic() - started, 3)

    front_size = len(result.optimization.front)
    if front_size == 0:
        return _run_fallido(seed, "el optimizador no devolvió frente de Pareto", wall_s)

    metrics = result.optimization.metrics
    dl = result.dl
    n_base = len(result.baseline_report.violations)
    n_best = len(result.best_report.violations)
    valido = bool(result.best_report.valid and n_best == 0 and result.optimization.validated)
    nota = _nota_corrida(result, time_limit, wall_s)
    if not valido:
        nota += (
            f" ADVERTENCIA: validate().valid={result.best_report.valid}, "
            f"violaciones_mejor={n_best} → corrida NO válida."
        )

    return SemillaRun(
        seed=int(seed),
        valido=valido,
        violations_base=n_base,
        violations_mejor=n_best,
        front_size=front_size,
        mae_ml=round(float(result.demand.mae_model), 4),
        mae_ml_baseline=round(float(result.demand.mae_baseline), 4),
        uses_model=bool(result.demand.uses_model),
        mae_dl=round(float(dl.mae_dl), 5) if dl is not None else SENTINELA_FLOAT,
        mae_lgbm=round(float(dl.mae_lgbm), 5) if dl is not None else SENTINELA_FLOAT,
        uses_dl=bool(dl.uses_dl) if dl is not None else False,
        runtime_s=round(float(result.optimization.runtime_s), 3),
        hv_2d=round(float(metrics.get("hv_2d", SENTINELA_FLOAT)), 6),
        nota=nota,
    )


def correr_benchmark(
    semillas: tuple[int, ...] = SEMILLAS_DEFECTO,
    time_limit: float = 30.0,
) -> list[SemillaRun]:
    """Corre el pipeline real para cada semilla con el mismo presupuesto temporal."""
    corridas: list[SemillaRun] = []
    for seed in semillas:
        run = _correr_semilla(seed, time_limit)
        corridas.append(run)
        print(
            f"seed={run.seed} | valido={run.valido} | base={run.violations_base} → "
            f"mejor={run.violations_mejor} | frente={run.front_size} | "
            f"tiempo={run.runtime_s:.3f}s | hv_2d={run.hv_2d:.4f}",
            flush=True,
        )
        if not run.valido:
            print(f"  motivo: {run.nota}", flush=True)
    return corridas


def main() -> None:
    """Ejecuta el benchmark de las 10 semillas y escribe ``data/benchmark_semillas.json``."""
    corridas = correr_benchmark(SEMILLAS_DEFECTO, TIME_LIMIT_DEFECTO)
    tiempos = [run.runtime_s for run in corridas if run.runtime_s >= 0]
    fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = {
        "meta": {
            "fecha_utc": fecha,
            "fecha": fecha,
            "python": platform.python_version(),
            "ortools": _version("ortools"),
            "pymoo": _version("pymoo"),
            "lightgbm": _version("lightgbm"),
            "plataforma": platform.platform(),
            "semillas": list(SEMILLAS_DEFECTO),
            "presupuesto_s": TIME_LIMIT_DEFECTO,
            "time_limit_s": TIME_LIMIT_DEFECTO,
            "metodo": (
                "pipeline.run_pipeline(seed=s, time_limit=30.0) para cada semilla; "
                "cifras tomadas de demand, optimization y los reportes de validate() "
                "sin interpolación ni fabricación de datos."
            ),
            "limitacion": LIMITACION,
        },
        "corridas": [run.to_dict() for run in corridas],
        "runs": [run.to_dict() for run in corridas],
        "resumen": {
            "total_corridas": len(corridas),
            "validas": sum(1 for run in corridas if run.valido),
            "semillas_no_validas": [run.seed for run in corridas if not run.valido],
            "tiempo_optimizacion_total_s": round(sum(tiempos), 3),
            "violaciones_base": [run.violations_base for run in corridas],
            "violaciones_mejor": [run.violations_mejor for run in corridas],
        },
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BENCHMARK_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Escrito {BENCHMARK_PATH}")


if __name__ == "__main__":
    main()
