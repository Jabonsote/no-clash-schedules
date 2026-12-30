"""Benchmark estadístico de MOEAs: >=31 ejecuciones independientes.

Por qué 31: en optimización multiobjetivo una sola corrida puede tener suerte
o mala suerte. La práctica común reporta al menos 30/31 ejecuciones
independientes por algoritmo y resume la distribución (mediana, IQR,
min/max) antes de comparar. Aquí hacemos eso de forma honesta y reproducible.

Qué se controla:
- misma instancia base y misma semilla de factibilidad por ejecución,
- mismo presupuesto (120 evaluaciones) para los 4 algoritmos,
- solo cambia la semilla del MOEA (1..N),
- cada solución del frente pasa por validate() (0 violaciones).

Qué se reporta:
- distribución por algoritmo de HV_2d, spacing y tamaño de frente,
- frente consolidado = unión de soluciones factibles no dominadas de todas
  las ejecuciones (filtrado por dominancia de Pareto),
- CSV simple para graficar o auditar en Excel/Sheets.

Limitación honesta: una sola instancia sintética y HV en 2D
(`eficiencia_salas`, `fragilidad`). No demuestra superioridad general.
"""
from __future__ import annotations

import csv
import json
import math
import platform
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from .generator import generate_instance
from .moea_benchmark import (
    ALGORITMOS,
    HV_OBJECTIVE_INDICES,
    HV_OBJECTIVE_NAMES,
    HV_REF,
    _build_seed_pool,
    _extract_front,
    _version,
)
from .moea_benchmark import (
    LIMITACION as LIMITACION_BASE,
)
from .optimizer import dominates, hypervolume_2d

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUT_JSON = DATA_DIR / "benchmark_moea_31.json"
OUT_CSV = DATA_DIR / "benchmark_moea_31_corridas.csv"
OUT_FRONT_CSV = DATA_DIR / "benchmark_moea_31_frente_consolidado.csv"


def _stats(values: list[float]) -> dict:
    vals = [float(v) for v in values]
    if not vals:
        return {"n": 0}
    vals_sorted = sorted(vals)
    q1 = statistics.quantiles(vals_sorted, n=4, method="inclusive")[0] if len(vals_sorted) >= 4 else vals_sorted[0]
    q3 = statistics.quantiles(vals_sorted, n=4, method="inclusive")[2] if len(vals_sorted) >= 4 else vals_sorted[-1]
    return {
        "n": len(vals),
        "mean": round(statistics.fmean(vals), 6),
        "median": round(statistics.median(vals), 6),
        "std": round(statistics.pstdev(vals), 6) if len(vals) > 1 else 0.0,
        "min": round(min(vals), 6),
        "max": round(max(vals), 6),
        "q1": round(q1, 6),
        "q3": round(q3, 6),
        "iqr": round(q3 - q1, 6),
    }

def _statistical_tests(corridas: list[dict], algos: list[str], metric: str = "hv_2d") -> dict:
    """Paired non-parametric tests over 31 runs (same run seed = pairing)."""
    by_run = {}
    for r in corridas:
        by_run.setdefault(r["run"], {})[r["algoritmo"]] = float(r[metric])
    runs = sorted(by_run)
    if not runs or any(a not in by_run[runs[0]] for a in algos):
        return {"error": "missing paired data"}
    data = [[by_run[run][a] for run in runs] for a in algos]
    result = {"metric": metric, "n_runs": len(runs), "paired_by": "run/seed_moea (same instance + same feasible seed pool)"}
    try:
        from scipy import stats as spstats
        friedman_stat, friedman_p = spstats.friedmanchisquare(*data)
        result["friedman"] = {"statistic": round(float(friedman_stat), 6), "p_value": round(float(friedman_p), 6), "significant_0_05": bool(friedman_p < 0.05)}
        pairs = []
        for i in range(len(algos)):
            for j in range(i + 1, len(algos)):
                x = [by_run[run][algos[i]] for run in runs]
                y = [by_run[run][algos[j]] for run in runs]
                try:
                    w, p = spstats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided")
                    pairs.append({"a": algos[i], "b": algos[j], "wilcoxon_statistic": round(float(w), 6), "p_value_raw": round(float(p), 6)})
                except Exception as e:
                    pairs.append({"a": algos[i], "b": algos[j], "wilcoxon_statistic": None, "p_value_raw": None, "note": str(e)})
        valid = sorted([pitem for pitem in pairs if pitem.get("p_value_raw") is not None], key=lambda t: t["p_value_raw"])
        m = len(valid)
        for k, item in enumerate(valid, start=1):
            item["p_holm"] = round(min(1.0, item["p_value_raw"] * (m - k + 1)), 6)
        prev = 0.0
        for item in valid:
            item["p_holm"] = round(max(prev, item["p_holm"]), 6)
            prev = item["p_holm"]
        for item in valid:
            item["significant_0_05"] = item["p_holm"] < 0.05
        result["pairwise_wilcoxon_holm"] = pairs
        result["alpha"] = 0.05
        result["interpretation"] = (
            "Friedman detects a global difference when p<0.05; pairwise Wilcoxon signed-rank uses Holm correction. "
            "Interpret with median/IQR overlap and the single synthetic instance/budget limitation."
        )
    except Exception as e:  # noqa: BLE001 - optional stats dependency
        result["error"] = str(e)
        result["note"] = "Install scipy for Friedman/Wilcoxon tests."
    return result


def _consolidar_frentes(frentes: list[dict]) -> list[dict]:
    """Une frentes y filtra por no dominancia (Pareto consolidado)."""
    pool = []
    for item in frentes:
        vec = [float(x) for x in item["objective_vector"]]
        pool.append({**item, "objective_vector": vec})
    # dedup por vector
    seen = set()
    uniq = []
    for item in pool:
        key = tuple(round(v, 10) for v in item["objective_vector"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(item)
    nd = []
    for i, cand in enumerate(uniq):
        dominated = False
        for j, other in enumerate(uniq):
            if i == j:
                continue
            if dominates(other["objective_vector"], cand["objective_vector"]):
                dominated = True
                break
        if not dominated:
            nd.append(cand)
    # orden estable por HV pair
    i, j = HV_OBJECTIVE_INDICES
    nd.sort(key=lambda x: (x["objective_vector"][i], x["objective_vector"][j]))
    return nd


def run_estadistico(*, runs: int = 31, budget: int = 120, time_limit: float = 30.0, base_seed: int = 42) -> dict:
    """Ejecuta N corridas independientes por algoritmo y consolida el frente de Pareto."""
    started = time.monotonic()
    instance = generate_instance(seed=base_seed)
    ctx, seed_assignments, lns_improvements, info = _build_seed_pool(
        instance, base_seed, budget, time_limit
    )
    corridas = []
    todos_vectores = []  # para consolidado
    run_fronts = []
    for run_idx in range(1, runs + 1):
        run_seed = run_idx
        deadline = time.monotonic() + max(1.0, float(time_limit))
        for alg_idx, name in enumerate(ALGORITMOS):
            remaining = max(0.2, deadline - time.monotonic())
            run_deadline = time.monotonic() + max(0.2, remaining / (len(ALGORITMOS) - alg_idx))
            run, front_vectors = _run_one_collect(
                name, instance, ctx, seed_assignments, run_seed, budget, run_deadline, lns_improvements
            )
            row = {
                "run": run_idx,
                "algoritmo": name,
                "seed_moea": run_seed,
                "evaluaciones": run.evaluaciones,
                "front_size": run.front_size,
                "hv_2d": run.hv_2d,
                "spacing": run.spacing,
                "todas_validas": run.todas_validas,
                "violaciones_max": run.violaciones_max,
                "runtime_s": round(run.runtime_s, 4),
            }
            corridas.append(row)
            for vec in front_vectors:
                item = {"objective_vector": [float(v) for v in vec], "algoritmo": name, "run": run_idx, "seed_moea": run_seed}
                todos_vectores.append(item)
                run_fronts.append(item)
        print(f"  corrida {run_idx}/{runs} lista ({len(todos_vectores)} vectores acumulados)")

    consolidado_items = _consolidar_frentes(todos_vectores)
    i, j = HV_OBJECTIVE_INDICES
    hv_consolidado = hypervolume_2d([(v["objective_vector"][i], v["objective_vector"][j]) for v in consolidado_items], ref=HV_REF)

    resumen = {}
    for name in ALGORITMOS:
        vals = [c for c in corridas if c["algoritmo"] == name]
        resumen[name] = {
            "hv_2d": _stats([c["hv_2d"] for c in vals]),
            "spacing": _stats([c["spacing"] for c in vals]),
            "front_size": _stats([c["front_size"] for c in vals]),
            "runtime_s": _stats([c["runtime_s"] for c in vals]),
            "todas_validas": all(c["todas_validas"] and c["violaciones_max"] == 0 for c in vals),
        }
    ranking_hv = sorted(ALGORITMOS, key=lambda n: resumen[n]["hv_2d"]["median"], reverse=True)
    ranking_spacing = sorted(ALGORITMOS, key=lambda n: resumen[n]["spacing"]["median"])

    statistical_tests = _statistical_tests(corridas, list(ALGORITMOS), metric="hv_2d")

    payload = {
        "meta": {
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "python": platform.python_version(),
            "pymoo": _version("pymoo"),
            "ortools": _version("ortools"),
            "numpy": _version("numpy"),
            "plataforma": platform.platform(),
            "base_seed_instancia": base_seed,
            "runs_por_algoritmo": runs,
            "total_corridas": len(corridas),
            "budget_evaluaciones": budget,
            "time_limit_s": time_limit,
            "algoritmos": list(ALGORITMOS),
            "objetivos": list(HV_OBJECTIVE_NAMES),
            "hv_ref": list(HV_REF),
            "metodo": (
                "31 ejecuciones independientes por algoritmo (semilla MOEA = 1..31) sobre la misma "
                "instancia sintética y el mismo pool factible validado (CP-SAT+LNS, 0 violaciones). "
                "Mismo presupuesto de 120 evaluaciones. Se reporta mediana/IQR/min/max y se construye "
                "un frente consolidado no dominado uniendo frentes de todas las corridas."
            ),
            "limitacion": LIMITACION_BASE + " El consolidado une corridas de una sola instancia sintética; no sustituye un estudio multi-instancia.",
            "runtime_total_s": round(time.monotonic() - started, 3),
            "pool_info": info,
        },
        "corridas": corridas,
        "resumen": resumen,
        "ranking": {"mejor_hv_mediana": ranking_hv, "mejor_spacing_mediana": ranking_spacing},
        "frente_consolidado": {
            "size": len(consolidado_items),
            "hv_2d": round(hv_consolidado, 6),
            "hv_ref": list(HV_REF),
            "objetivos": list(HV_OBJECTIVE_NAMES),
            "soluciones": consolidado_items,
        },
        "statistical_tests": statistical_tests,
        "_run_vectors": run_fronts,
    }
    return payload


def _run_one_collect(name, instance, ctx, seed_assignments, seed, budget, deadline, lns_improvements):
    """Como _run_one pero también devuelve vectores del frente."""
    from pymoo.optimize import minimize

    from .moea_benchmark import POP_SIZE, MoeaRun, _BudgetExceeded, _make_algorithm, _MoeaProblem
    from .optimizer import _assignment_to_genes, _Evaluator

    started = time.monotonic()
    evaluator = _Evaluator(ctx)
    for assign in seed_assignments:
        evaluator.get_meta(assign, "semilla", already_valid=True)
    n_seed = evaluator.evaluations
    genes = [_assignment_to_genes(ctx, assign) for assign in seed_assignments]
    moea_budget = max(0, int(budget) - n_seed)
    problem = _MoeaProblem(ctx, evaluator, seed_assignments, moea_budget, deadline, name, seed)
    algorithm = _make_algorithm(name, genes)
    max_generations = max(12, math.ceil(moea_budget / POP_SIZE) + 4)
    try:
        minimize(problem, algorithm, ("n_gen", max_generations), seed=seed, verbose=False)
    except _BudgetExceeded:
        pass
    runtime_s = time.monotonic() - started
    front, hv, spacing, todas_validas, violaciones_max = _extract_front(evaluator, instance)
    total_evals = n_seed + problem.calls
    front_vectors = [list(s.meta["objective_vector"]) for s in front]
    run = MoeaRun(
        algoritmo=name,
        seed=seed,
        evaluaciones=total_evals,
        front_size=len(front),
        hv_2d=hv,
        hv_6d=None,
        spacing=spacing,
        改进_lns=int(lns_improvements),
        runtime_s=runtime_s,
        todas_validas=todas_validas,
        violaciones_max=violaciones_max,
        nota=f"{name} run seed={seed}",
    )
    return run, front_vectors


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = run_estadistico()
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # CSV corridas
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        cols = ["run","algoritmo","seed_moea","evaluaciones","front_size","hv_2d","spacing","todas_validas","violaciones_max","runtime_s"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for row in payload["corridas"]:
            w.writerow({k: row.get(k) for k in cols})
    # CSV frente consolidado
    with OUT_FRONT_CSV.open("w", newline="", encoding="utf-8") as f:
        cols = ["algoritmo","run","seed_moea","eficiencia_salas","fragilidad"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        i, j = HV_OBJECTIVE_INDICES
        for sol in payload["frente_consolidado"]["soluciones"]:
            v = sol["objective_vector"]
            w.writerow({"algoritmo": sol["algoritmo"], "run": sol["run"], "seed_moea": sol["seed_moea"],
                        "eficiencia_salas": v[i], "fragilidad": v[j]})
    # POF exports (compatible with MOEA benchmark apps): one point per line, 2 objectives
    pof_dir = DATA_DIR / "pof"
    pof_dir.mkdir(parents=True, exist_ok=True)
    # consolidated non-dominated front (filtered)
    cons = payload["frente_consolidado"]["soluciones"]
    cons_lines = [f"# {len(cons)} 2", *[f"{sol['objective_vector'][i]:.10f} {sol['objective_vector'][j]:.10f} " for sol in cons]]
    (pof_dir / "CONSOLIDATED_HorariosPareto_02D_N0_R0.pof").write_text("\n".join(cons_lines) + "\n", encoding="utf-8")
    # per algorithm median-run representative: pick run whose HV is closest to median
    for name in ALGORITMOS:
        vals = [c for c in payload["corridas"] if c["algoritmo"] == name]
        med = payload["resumen"][name]["hv_2d"]["median"]
        rep = min(vals, key=lambda c: abs(c["hv_2d"] - med)) if vals else None
        if not rep:
            continue
        # collect vectors for that run
        run_vecs = [s["objective_vector"] for s in payload.get("_run_vectors", []) if s.get("algoritmo")==name and s.get("run")==rep["run"]]
        # fallback: filter from consolidado source not stored; store not needed
        if not run_vecs:
            # reconstruct by re-filtering todos_vectores isn't stored; skip representative pof when absent
            continue
        lines = [f"# {len(run_vecs)} 2", *[f"{v[i]:.10f} {v[j]:.10f} " for v in run_vecs]]
        safe = name.replace('/', '-')
        (pof_dir / f"{safe}_HorariosPareto_02D_N{len(run_vecs)}_R{rep['run']}.pof").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Escrito {OUT_JSON}")
    print(f"Escrito {OUT_CSV}")
    print(f"Escrito {OUT_FRONT_CSV}")
    print(f"Escrito {pof_dir / 'CONSOLIDATED_HorariosPareto_02D_N0_R0.pof'}")
    print(f"Frente consolidado: {payload['frente_consolidado']['size']} soluciones, HV_2d={payload['frente_consolidado']['hv_2d']}")
    for name, s in payload["resumen"].items():
        h = s["hv_2d"]
        print(f"{name:<10} HV mediana={h['median']:.6f} IQR=[{h['q1']:.6f},{h['q3']:.6f}] min={h['min']:.6f} max={h['max']:.6f} validas={s['todas_validas']}")


if __name__ == "__main__":
    main()
