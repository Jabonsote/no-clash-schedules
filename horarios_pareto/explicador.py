"""Explicación verificada de resultados: el código calcula, el modelo solo narra."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from .objectives import OBJECTIVE_NAMES

ETIQUETAS_OBJETIVO: dict[str, str] = {
    "huecos_alumno": "huecos entre clases para los alumnos",
    "preferencias_docente": "preferencias de horario de los docentes",
    "traslados": "traslados entre edificios",
    "equidad_carga": "reparto equitativo de la carga docente",
    "eficiencia_salas": "desperdicio de aforo",
    "fragilidad": "fragilidad del horario ante cambios",
}

_NUMERO_RE = re.compile(r"(?<![\w.])[-+]?\d+(?:\.(?=\d)\d+)?(?!\w)")
_MARCADOR_LISTA_RE = re.compile(r"(?m)^\s*\d+[.)]\s+|\b\d+[ªº]\b")


@dataclass(frozen=True)
class Explicacion:
    """Resumen ejecutivo verificable contra los resultados del pipeline."""

    titulo: str
    parrafos: list[str]
    trade_offs: list[dict]
    advertencias: list[str]
    facts_used: list[str]
    provider: str

    def to_dict(self) -> dict:
        """Serializa la explicación a tipos nativos de JSON."""
        return {
            "titulo": self.titulo,
            "parrafos": list(self.parrafos),
            "trade_offs": [dict(row) for row in self.trade_offs],
            "advertencias": list(self.advertencias),
            "facts_used": list(self.facts_used),
            "provider": self.provider,
        }


class LLMProvider(Protocol):
    """Interfaz opcional de narración; nunca calcula ni certifica resultados."""

    def narrate(self, facts: dict) -> str: ...


class TemplateProvider:
    """Redacta en español llano un resumen ejecutivo con cifras autorizadas."""

    def narrate(self, facts: dict) -> str:
        """Devuelve los párrafos del resumen separados por línea en blanco."""
        trade = {row["objetivo"]: row for row in facts["trade_offs"]}

        def valor(objetivo: str, campo: str) -> str:
            return trade.get(objetivo, {}).get(campo, "0")

        decision_ml = (
            "Por eso se adoptó el modelo para pronosticar la matrícula, informando su error sin disfrazarlo."
            if facts["uses_model"]
            else "Por eso se descartó el modelo y se usó la baseline, informando su error sin disfrazarlo."
        )
        decision_dl = (
            "Como el MLP sí superó a LightGBM en esta medición, se adoptó como apoyo al filtrado."
            if facts["uses_dl"]
            else "Como el MLP no superó a LightGBM en esta medición, se descartó con honestidad y se conservó "
            "el cómputo exacto de los objetivos."
        )

        parrafos = [
            (
                "Se resolvió la asignación de {sessions} sesiones de {groups} grupos para {students} alumnos "
                "y {professors} docentes en {rooms} aulas, cumpliendo {hard_rules} reglas duras de traslapes, "
                "aforos, laboratorios, turnos, disponibilidad y eventos, con un pronóstico de matrícula "
                "apoyado en {historical_records} registros históricos. Todo proviene de la instancia sintética "
                "{instance_id}, reproducible con semilla {seed}: ninguna cifra pertenece a una escuela real."
            ).format(**facts),
            (
                "Antes, el horario artesanal simulado acumulaba {violations_before} violaciones de esas reglas; "
                "después, la mejor solución (estrategia {strategy}) quedó en {violations_after} violaciones, "
                "es decir {violations_reduced} menos, una reducción del {reduction_pct} por ciento. "
                "No hay un óptimo único: el frente de Pareto conserva {front_size} horarios válidos para que "
                "la coordinadora elija según lo que más le convenga."
            ).format(**facts),
            (
                "Los seis objetivos se minimizan y compiten entre sí. Respecto al horario artesanal, las "
                "preferencias de los docentes pasan de {p_antes} a {p_despues}, los traslados de {t_antes} "
                "a {t_despues} y la fragilidad de {f_antes} a {f_despues}, mientras los huecos de los alumnos "
                "pasan de {h_antes} a {h_despues} y el desperdicio de aforo de {e_antes} a {e_despues}. "
                "La tabla de compromisos muestra el antes y el después de cada objetivo: mejorar unas medidas "
                "exige ceder en otras."
            ).format(
                p_antes=valor("preferencias_docente", "antes"),
                p_despues=valor("preferencias_docente", "despues"),
                t_antes=valor("traslados", "antes"),
                t_despues=valor("traslados", "despues"),
                f_antes=valor("fragilidad", "antes"),
                f_despues=valor("fragilidad", "despues"),
                h_antes=valor("huecos_alumno", "antes"),
                h_despues=valor("huecos_alumno", "despues"),
                e_antes=valor("eficiencia_salas", "antes"),
                e_despues=valor("eficiencia_salas", "despues"),
            ),
            (
                "Decisión de ML: para estimar la matrícula esperada se entrenó un modelo tabular con corte "
                "temporal y se comparó contra la baseline honesta del último valor conocido. El error medio "
                "absoluto (MAE) fue {mae_model} para el modelo frente a {mae_baseline} de la baseline. "
                + decision_ml
            ).format(**facts),
            (
                "Decisión de DL: también se probó una red neuronal (MLP) para estimar los objetivos a partir "
                "de {n_samples} horarios candidatos, frente a LightGBM y a la media. Los MAE medidos fueron "
                "{mae_dl} para el MLP, {mae_lgbm} para LightGBM y {mae_baseline_dl} para la media. "
                + decision_dl
            ).format(**facts),
            (
                "Advertencias para la decisión: los datos son sintéticos y reproducibles; el frente de Pareto "
                "reúne compromisos entre objetivos en conflicto, no una respuesta única correcta; y estas "
                "cifras describen solo esta instancia y semilla, por lo que antes de aplicarlas en un plantel "
                "real se deben revalidar reglas, aulas y matrículas. El código calcula y verifica; el modelo "
                "solo pronostica matrículas; el LLM solo narra lo ya validado."
            ),
        ]
        return "\n\n".join(parrafos)


class MockProvider:
    """Proveedor controlado sin red para probar el grounding y su fallback."""

    def __init__(self, texto: str | None = None, *, inventar_cifra: bool = False) -> None:
        self.texto = texto
        self.inventar_cifra = inventar_cifra

    def narrate(self, facts: dict) -> str:
        """Devuelve un texto controlado; por defecto usa solo cifras autorizadas."""
        if self.texto is not None:
            return self.texto
        texto = (
            "Resumen controlado: el horario pasó de {violations_before} a {violations_after} violaciones "
            "y conserva {front_size} soluciones en el frente de Pareto."
        ).format(**facts)
        if self.inventar_cifra:
            return texto + " Además reduce los traslados en un 99.7 por ciento."
        return texto


def _format_number(value: Any, decimals: int = 4) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "0"
    if not math.isfinite(number):
        return "0"
    text = f"{number:.{decimals}f}" if decimals > 0 else f"{number:.0f}"
    if decimals > 0 and "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def _iter_numbers(value: Any):
    if isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        yield float(value)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iter_numbers(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _iter_numbers(item)


def _variants(value: float) -> set[str]:
    out = {str(value), repr(value)}
    if math.isfinite(value) and abs(value) < 1e15 and value == int(value):
        out.add(str(int(value)))
    for decimals in range(7):
        out.add(_format_number(value, decimals))
    return out


def _derived_facts(resultados: dict) -> set[str]:
    """Cifras e identificadores que se pueden derivar literalmente de resultados."""
    facts: set[str] = set()
    for number in _iter_numbers(resultados):
        facts.update(_variants(number))

    comparison = resultados.get("comparison") or resultados.get("baseline_vs_best") or {}
    baseline = comparison.get("baseline") or resultados.get("baseline") or resultados.get("baseline_report") or {}
    best = comparison.get("best") or resultados.get("best") or resultados.get("best_report") or {}
    raw_before = baseline.get("raw_objectives") or {}
    raw_after = best.get("raw_objectives") or {}
    for name in set(raw_before) | set(raw_after):
        try:
            facts.update(_variants(float(raw_after[name]) - float(raw_before[name])))
        except (KeyError, TypeError, ValueError):
            continue
    try:
        delta = float(comparison.get("violations_before", 0)) - float(comparison.get("violations_after", 0))
        facts.update(_variants(delta))
    except (TypeError, ValueError):
        pass

    for key in ("metadata", "summary"):
        section = resultados.get(key) or {}
        if isinstance(section, dict):
            for field in ("instance_id", "instance_name"):
                if isinstance(section.get(field), str):
                    facts.add(section[field])
    for row in resultados.get("front") or []:
        if isinstance(row, dict) and isinstance(row.get("strategy"), str):
            facts.add(row["strategy"])
    for name in resultados.get("objective_names") or []:
        if isinstance(name, str):
            facts.add(name)
    return facts


def _build_facts(resultados: dict) -> dict:
    """Extrae únicamente cifras e identificadores presentes o derivados de resultados."""
    metadata = resultados.get("metadata") or {}
    summary = resultados.get("summary") or {}
    counts = resultados.get("data_summary") or summary.get("counts") or {}
    comparison = resultados.get("comparison") or resultados.get("baseline_vs_best") or {}
    baseline = comparison.get("baseline") or resultados.get("baseline") or resultados.get("baseline_report") or {}
    best = comparison.get("best") or resultados.get("best") or resultados.get("best_report") or {}
    raw_before = baseline.get("raw_objectives") or {}
    raw_after = best.get("raw_objectives") or {}
    objective_names = resultados.get("objective_names") or list(OBJECTIVE_NAMES)

    trade_offs = []
    for name in objective_names:
        antes = _format_number(raw_before.get(name, 0.0), 4)
        despues = _format_number(raw_after.get(name, 0.0), 4)
        delta = _format_number(float(raw_after.get(name, 0.0)) - float(raw_before.get(name, 0.0)), 4)
        trade_offs.append(
            {
                "objetivo": name,
                "etiqueta": ETIQUETAS_OBJETIVO.get(name, name),
                "antes": antes,
                "despues": despues,
                "delta": delta,
            }
        )

    front = resultados.get("front") or []
    strategy = str(front[0].get("strategy") or "") if front else ""
    ml = resultados.get("ml") or resultados.get("demand") or summary.get("ml") or {}
    dl = resultados.get("dl") or summary.get("dl") or {}
    opt = resultados.get("optimization") or resultados.get("metrics") or summary.get("optimization") or {}

    violations_before = comparison.get("violations_before", baseline.get("total_violations", 0))
    violations_after = comparison.get("violations_after", best.get("total_violations", 0))
    violations_reduced = comparison.get(
        "violations_reduced", float(violations_before or 0) - float(violations_after or 0)
    )
    reduction_pct = comparison.get("reduction_pct", 0.0)
    front_size = opt.get("front_size", len(front))
    n_samples = dl.get("n_samples", 0)

    facts: dict[str, Any] = {
        "instance_id": str(metadata.get("instance_id", "")),
        "instance_name": str(metadata.get("instance_name", "")),
        "seed": _format_number(metadata.get("seed", 0), 0),
        "strategy": strategy,
        "violations_before": _format_number(violations_before, 0),
        "violations_after": _format_number(violations_after, 0),
        "violations_reduced": _format_number(violations_reduced, 0),
        "reduction_pct": _format_number(reduction_pct, 0),
        "front_size": _format_number(front_size, 0),
        "n_samples": _format_number(n_samples, 0),
        "mae_model": _format_number(ml.get("mae_model", 0.0), 5),
        "mae_baseline": _format_number(ml.get("mae_baseline", 0.0), 5),
        "mae_dl": _format_number(dl.get("mae_dl", 0.0), 5),
        "mae_lgbm": _format_number(dl.get("mae_lgbm", 0.0), 5),
        "mae_baseline_dl": _format_number(dl.get("mae_baseline", 0.0), 5),
        "uses_model": bool(ml.get("uses_model", False)),
        "uses_dl": bool(dl.get("uses_dl", False)),
        "objective_names": list(objective_names),
        "trade_offs": trade_offs,
    }
    for key in (
        "groups",
        "sessions",
        "professors",
        "rooms",
        "students",
        "courses",
        "events",
        "hard_rules",
        "historical_records",
    ):
        facts[key] = _format_number(counts.get(key, 0), 0)

    advertencias = [
        "Los datos son sintéticos y reproducibles: no representan a ninguna institución ni a personas reales.",
        "El frente de Pareto es un conjunto de compromisos entre objetivos en conflicto; no existe un óptimo único.",
        ("Estas cifras describen solo esta instancia y semilla: antes de usarlas en un plantel real hay que "
         "revalidar reglas, aulas y matrículas."),
    ]
    if not facts["uses_dl"]:
        advertencias.append(
            "El surrogate neuronal se descartó por no superar a LightGBM en la medición real; "
            "se conservó el cómputo exacto de los objetivos."
        )
    facts["advertencias"] = advertencias

    facts_used: list[str] = []

    def add_fact(value: str) -> None:
        if value and value not in facts_used:
            facts_used.append(value)

    add_fact(facts["instance_id"])
    add_fact(facts["seed"])
    add_fact(facts["strategy"])
    for key in (
        "groups",
        "sessions",
        "professors",
        "rooms",
        "students",
        "hard_rules",
        "historical_records",
    ):
        add_fact(facts[key])
    for key in (
        "violations_before",
        "violations_after",
        "violations_reduced",
        "reduction_pct",
        "front_size",
        "n_samples",
        "mae_model",
        "mae_baseline",
        "mae_dl",
        "mae_lgbm",
        "mae_baseline_dl",
    ):
        add_fact(facts[key])
    for row in trade_offs:
        for key in ("antes", "despues", "delta"):
            add_fact(row[key])
    facts["facts_used"] = facts_used
    return facts


def _numeros_en_texto(texto: str) -> list[str]:
    limpio = _MARCADOR_LISTA_RE.sub(" ", texto)
    return [match.group() for match in _NUMERO_RE.finditer(limpio)]


def valida_grounding(explicacion: Explicacion, resultados: dict) -> bool:
    """Comprueba que toda cifra narrada (párrafos y trade-offs) derive de resultados."""
    facts = set(explicacion.facts_used)
    if not facts:
        return False
    derivados = _derived_facts(resultados)
    if not facts.issubset(derivados):
        return False
    textos = list(explicacion.parrafos)
    for fila in explicacion.trade_offs:
        if isinstance(fila, dict):
            textos.extend(str(value) for value in fila.values() if not isinstance(value, bool))
    for texto in textos:
        for numero in _numeros_en_texto(texto):
            if numero not in facts:
                return False
    return True


def _coerce_resultados(resultados: dict | Any) -> dict:
    if isinstance(resultados, dict):
        return resultados
    if hasattr(resultados, "to_dict"):
        data = resultados.to_dict()
        if isinstance(data, dict):
            return data
    raise TypeError("resultados debe ser un dict o un objeto con to_dict() como PipelineResult.")


def _separar_parrafos(texto: str) -> list[str]:
    return [parte.strip() for parte in re.split(r"\n\s*\n", texto.strip()) if parte.strip()]


def explicar_resultados(resultados: dict | Any, provider: LLMProvider | None = None) -> Explicacion:
    """Genera una explicación verificada, con caída automática a la plantilla."""
    data = _coerce_resultados(resultados)
    facts = _build_facts(data)
    titulo = f"Explicación verificada · {facts['instance_name']}" if facts["instance_name"] else "Explicación verificada"
    elegido = provider if provider is not None else TemplateProvider()
    advertencias = list(facts["advertencias"])

    try:
        texto = elegido.narrate(facts)
        if not isinstance(texto, str) or not texto.strip():
            raise ValueError("El proveedor devolvió un texto vacío.")
        parrafos = _separar_parrafos(texto)
    except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        advertencias.append(
            f"El proveedor {type(elegido).__name__} falló al narrar ({type(exc).__name__}); "
            "se usó la plantilla verificada."
        )
        parrafos = _separar_parrafos(TemplateProvider().narrate(facts))
        return Explicacion(
            titulo=titulo,
            parrafos=parrafos,
            trade_offs=facts["trade_offs"],
            advertencias=advertencias,
            facts_used=facts["facts_used"],
            provider="plantilla",
        )

    etiqueta = "plantilla" if isinstance(elegido, TemplateProvider) else "llm"
    candidata = Explicacion(
        titulo=titulo,
        parrafos=parrafos,
        trade_offs=facts["trade_offs"],
        advertencias=advertencias,
        facts_used=facts["facts_used"],
        provider=etiqueta,
    )
    if not valida_grounding(candidata, data):
        advertencias.append(
            "El texto del proveedor contiene cifras no autorizadas por los resultados; "
            "se sustituyó por la plantilla verificada."
        )
        return Explicacion(
            titulo=titulo,
            parrafos=_separar_parrafos(TemplateProvider().narrate(facts)),
            trade_offs=facts["trade_offs"],
            advertencias=advertencias,
            facts_used=facts["facts_used"],
            provider="plantilla",
        )
    return candidata


def main() -> None:
    """Lee data/resultados.json, verifica el grounding y escribe data/explicacion_demo.json."""
    raiz = Path(__file__).resolve().parent.parent
    origen = Path("data/resultados.json")
    if not origen.exists():
        origen = raiz / "data" / "resultados.json"
    destino = origen.parent / "explicacion_demo.json"
    with origen.open("r", encoding="utf-8") as handle:
        resultados = json.load(handle)

    explicacion = explicar_resultados(resultados)
    valido = valida_grounding(explicacion, resultados)
    if not valido:
        raise RuntimeError("La explicación generada no superó la verificación de grounding.")
    with destino.open("w", encoding="utf-8") as handle:
        json.dump(explicacion.to_dict(), handle, ensure_ascii=False, indent=2)
    print(f"Grounding verificado: {valido}")
    print(f"Trade-offs generados: {len(explicacion.trade_offs)}")
    print(f"Explicación escrita en {destino}")


if __name__ == "__main__":
    main()
