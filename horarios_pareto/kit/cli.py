"""Línea de comandos del kit: de un JSON de dominio a un horario validado."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from horarios_pareto import domain as D
from horarios_pareto.kit.adaptador import adaptar, desadaptar
from horarios_pareto.kit.schema import load_config, validate_config
from horarios_pareto.ml_demanda import train_demand_model
from horarios_pareto.optimizer import optimize


def _resolver(
    config_path: str | Path | dict[str, Any],
    out_path: str | Path | None = None,
    time_limit: float = 30.0,
    seed: int = 42,
) -> tuple[dict, D.SchoolInstance, D.Schedule]:
    """Resuelve el dominio y devuelve el payload junto con la instancia y el horario.

    Vía interna para que el CLI pueda exportar sin duplicar la corrida ni cambiar
    la API ni el contenido JSON de ``ejecutar``.
    """
    config = load_config(config_path)
    errors = validate_config(config)
    if errors:
        raise ValueError("Configuración inválida:\n" + "\n".join(f"  - {e}" for e in errors))

    instance = adaptar(config)
    demand = train_demand_model(instance)
    result = optimize(instance, forecast=demand.forecast, seed=int(seed), time_limit=float(time_limit))
    if not result.front:
        reason = result.metrics.get("reason", "desconocido")
        raise RuntimeError(f"No se encontró horario factible ({reason})")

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
    """Valida el dominio, corre el motor completo y escribe un JSON genérico.

    Si el dominio tiene ``historical``, se entrena el modelo de demanda con corte
    temporal y solo se adopta si baja el MAE frente al baseline; si está vacío,
    el pipeline cae honestamente al pronóstico baseline y lo documenta.
    """
    payload, _, _ = _resolver(config_path, out_path, time_limit, seed)
    return payload


def main() -> None:
    """Punto de entrada de ``python3 -m horarios_pareto.kit``."""
    parser = argparse.ArgumentParser(
        prog="python3 -m horarios_pareto.kit",
        description="Resuelve un dominio de horarios declarado en JSON sin tocar código.",
    )
    parser.add_argument("config", help="Ruta al JSON de configuración del dominio")
    parser.add_argument("--out", default=None, help="Ruta del JSON de salida")
    parser.add_argument("--time-limit", type=float, default=30.0, help="Límite de tiempo en segundos")
    parser.add_argument("--seed", type=int, default=42, help="Semilla determinista")
    parser.add_argument(
        "--exportar-dir",
        default=None,
        help="Carpeta donde escribir los archivos útiles (CSV, ICS y reporte HTML)",
    )
    args = parser.parse_args()

    try:
        payload, instance, schedule = _resolver(args.config, args.out, args.time_limit, args.seed)
        exportados: dict[str, str] = {}
        if args.exportar_dir is not None:
            from horarios_pareto.exportacion import exportar_salidas

            exportados = exportar_salidas(
                schedule,
                instance,
                args.exportar_dir,
                titulo=payload["configuracion"],
            )
    except (ValueError, RuntimeError) as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")

    resumen = payload["resumen"]
    demanda = payload["demanda"]
    print(
        f"Dominio: {payload['dominio']} · {payload['configuracion']} "
        f"({payload['instancia_id']})"
    )
    print(
        f"Horario: {resumen['filas']} sesiones en {resumen['tareas']} tareas · "
        f"estrategia '{payload['estrategia']}' · frente {len(payload['frente_pareto'])} soluciones"
    )
    print(
        f"Auditoría H01–H30: {resumen['violaciones']} violaciones "
        f"({resumen['reglas_verificadas']} reglas verificadas)"
    )
    print(
        f"Demanda: {'modelo' if demanda['uses_model'] else 'baseline'} · "
        f"{demanda['note']}"
    )
    print(f"Escrito en: {payload['archivo_salida']}")
    if exportados:
        print(f"Exportación en: {args.exportar_dir} ({', '.join(sorted(exportados))})")


if __name__ == "__main__":
    main()
