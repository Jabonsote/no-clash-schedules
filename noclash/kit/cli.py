"""Command line for the kit: from a domain JSON to a validated schedule."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from noclash import domain as D
from noclash.kit.adaptador import adaptar, desadaptar
from noclash.kit.schema import load_config, validate_config
from noclash.demand_ml import train_demand_model
from noclash.optimizer import optimize


def _resolver(
    config_path: str | Path | dict[str, Any],
    out_path: str | Path | None = None,
    time_limit: float = 30.0,
    seed: int = 42,
) -> tuple[dict, D.SchoolInstance, D.Schedule]:
    """Solve the domain and return the payload, instance, and schedule.

    Internal path so the CLI can export without running twice or changing
    the JSON content returned by ``ejecutar``.
    """
    config = load_config(config_path)
    errors = validate_config(config)
    if errors:
        raise ValueError("Invalid config:\n" + "\n".join(f"  - {e}" for e in errors))

    instance = adaptar(config)
    demand = train_demand_model(instance)
    result = optimize(instance, forecast=demand.forecast, seed=int(seed), time_limit=float(time_limit))
    if not result.front:
        reason = result.metrics.get("reason", "unknown")
        raise RuntimeError(f"No feasible schedule found ({reason})")

    best = result.front[0]
    payload = desadaptar(instance, best, config)
    payload["semilla"] = int(seed)
    payload["tiempo_limite_s"] = float(time_limit)
    payload["demanda"] = demand.to_dict()
    payload["optimizacion"] = dict(result.metrics)
    payload["frente_pareto"] = [
        {
            "estrategia": s.strategy,
            "objective_vector": s.meta.get("objective_vector", []),
            "weighted_score": s.meta.get("weighted_score"),
        }
        for s in result.front
    ]

    target: Path | None = None
    if out_path is not None:
        target = Path(out_path)
    elif not isinstance(config_path, dict):
        source = Path(config_path)
        target = source.with_name(f"{source.stem}-horario.json")
    if target is not None:
        payload["archivo_salida"] = str(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return payload, instance, best


def ejecutar(
    config_path: str | Path | dict[str, Any],
    out_path: str | Path | None = None,
    time_limit: float = 30.0,
    seed: int = 42,
) -> dict:
    """Validate the domain, run the full engine, and write a generic JSON result.

    If the domain includes ``historical`` data, the demand model is trained with a
    temporal split and used only when it beats the baseline MAE; otherwise the
    pipeline falls back to the baseline forecast and records that.
    """
    payload, _, _ = _resolver(config_path, out_path, time_limit, seed)
    return payload


def main() -> None:
    """Entry point for ``python3 -m noclash.kit``."""
    parser = argparse.ArgumentParser(
        prog="python3 -m noclash.kit",
        description="Solve a scheduling domain from a JSON config.",
    )
    parser.add_argument("config", help="Path to the domain JSON config")
    parser.add_argument("--out", default=None, help="Output JSON path")
    parser.add_argument("--time-limit", type=float, default=30.0, help="Time limit in seconds")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--export-dir", "--exportar-dir",
        default=None,
        help="Folder for exported files (CSV, ICS, HTML report)",
    )
    args = parser.parse_args()

    try:
        payload, instance, schedule = _resolver(args.config, args.out, args.time_limit, args.seed)
        exportados: dict[str, str] = {}
        if args.export_dir is not None:
            from noclash.export import export_outputs

            exportados = export_outputs(
                schedule,
                instance,
                args.export_dir,
                title=payload.get("configuracion","Schedule"),
            )
    except (ValueError, RuntimeError) as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")

    resumen = payload["resumen"]
    demanda = payload["demanda"]
    assignments = resumen.get("total_asignaciones", resumen.get("filas", "?"))
    violations = resumen.get("violaciones_reglas_duras", resumen.get("violaciones", "?"))
    print(
        f"Schedule: {assignments} assignments | "
        f"violations={violations} | "
        f"demand={demanda.get('note','')}"
    )
    if payload.get("archivo_salida"):
        print(f"Output: {payload['archivo_salida']}")
    if exportados:
        print("Exported:")
        for name, path in exportados.items():
            print(f"  - {name}: {path}")


if __name__ == "__main__":
    main()
