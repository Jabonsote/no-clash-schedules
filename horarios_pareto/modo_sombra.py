"""Modo sombra y bitácora append-only: auditar y comparar sin publicar nada.

La mejor forma de venderle un horario nuevo a una escuela es no cambiarle el suyo:
se corre el horario vigente y una propuesta en paralelo, y se entrega el diff.
``modo_sombra`` nunca muta ``schedule_actual`` ni la instancia, y
``registrar_bitacora`` solo anexa entradas a un JSONL UTF-8.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from . import io, optimizer
from .domain import Meeting, Schedule, SchoolInstance, ValidationReport
from .objectives import OBJECTIVE_NAMES, evaluate
from .validator import validate

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RESULTS = ROOT / "data" / "resultados.json"
DEFAULT_INSTANCE = ROOT / "data" / "instancia_prepa.json"
DEFAULT_BITACORA_DEMO = ROOT / "data" / "bitacora_demo.jsonl"
DEFAULT_TIME_LIMIT = 30.0
ACCION = "modo_sombra"


@dataclass
class BitacoraEntry:
    """Registro auditable de una corrida de modo sombra."""

    fecha: str
    accion: str
    perfil: str
    semilla: int
    procedencia: str
    violaciones_antes: int
    violaciones_despues: int
    movimientos: int
    resumen: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Serializa la entrada a tipos nativos de JSON."""
        return {
            "fecha": self.fecha,
            "accion": self.accion,
            "perfil": self.perfil,
            "semilla": int(self.semilla),
            "procedencia": self.procedencia,
            "violaciones_antes": int(self.violaciones_antes),
            "violaciones_despues": int(self.violaciones_despues),
            "movimientos": int(self.movimientos),
            "resumen": self.resumen,
        }


@dataclass
class ModoSombraResult:
    """Auditoría del horario vigente frente a una propuesta nunca publicada."""

    validacion_actual: ValidationReport
    propuesta: Schedule | None
    validacion_propuesta: ValidationReport | None
    diff: list[dict]
    afectados: dict
    comparacion_objetivos: dict
    bitacora: BitacoraEntry

    def to_dict(self) -> dict:
        """Serializa el resultado completo a tipos nativos de JSON."""
        return {
            "validacion_actual": self.validacion_actual.to_dict(),
            "propuesta": _propuesta_payload(self.propuesta),
            "validacion_propuesta": (
                self.validacion_propuesta.to_dict() if self.validacion_propuesta is not None else None
            ),
            "diff": self.diff,
            "afectados": self.afectados,
            "comparacion_objetivos": self.comparacion_objetivos,
            "bitacora": self.bitacora.to_dict(),
        }


def _propuesta_payload(propuesta: Schedule | None) -> dict | None:
    if propuesta is None:
        return None
    return {
        "instance_id": propuesta.instance_id,
        "strategy": propuesta.strategy,
        "meetings": [
            asdict(meeting)
            for meeting in sorted(propuesta.meetings.values(), key=lambda m: m.session_id)
        ],
    }


def _perfil_nombre(perfil: Any) -> str:
    """Obtiene un nombre estable del perfil sin inventar uno cuando no se pasó."""
    if perfil is None:
        return "por_defecto"
    if isinstance(perfil, str):
        return perfil
    if isinstance(perfil, dict):
        return str(perfil.get("nombre") or perfil.get("name") or "personalizado")
    nombre = getattr(perfil, "nombre", None)
    return str(nombre) if nombre else type(perfil).__name__


def _validate(
    instance: SchoolInstance,
    schedule: Schedule,
    forecast: dict[str, int] | None,
    perfil: Any = None,
) -> ValidationReport:
    """Valida respetando el contrato backwards-compatible de ``validator.validate``."""
    if perfil is not None and "perfil" in inspect.signature(validate).parameters:
        return validate(instance, schedule, forecast=forecast, perfil=perfil)
    if perfil is not None:
        logger.warning(
            "validate() aún no acepta perfil; se audita con las reglas por defecto."
        )
    return validate(instance, schedule, forecast=forecast)


def _meeting_detail(instance: SchoolInstance, meeting: Meeting | None) -> dict:
    """Describe una posición con el mismo formato que ``contingencia.cambios``."""
    if meeting is None:
        return {
            "dia": "",
            "dia_indice": -1,
            "bloque": -1,
            "aula": "",
            "docente": "",
            "hora": "",
        }
    times = instance.block_times
    start = times.get(meeting.block, ("", ""))[0]
    end = times.get(meeting.end_block, ("", ""))[1]
    return {
        "dia": (
            instance.days[meeting.day]
            if 0 <= meeting.day < len(instance.days)
            else str(meeting.day)
        ),
        "dia_indice": meeting.day,
        "bloque": meeting.block,
        "aula": meeting.room_id,
        "docente": meeting.professor_id,
        "hora": f"{start}-{end}" if start and end else "",
    }


def _empty_afectados() -> dict:
    return {"alumnos": [], "docentes": [], "aulas": [], "sesiones": 0}


def _diff(
    instance: SchoolInstance,
    actual: Schedule,
    propuesta: Schedule,
) -> tuple[list[dict], dict]:
    """Calcula el diff solo de sesiones que cambiaron de (day, block, room_id)."""
    session_map = instance.session_map()
    groups = instance.group_map()
    cambios: list[dict] = []
    alumnos: set[str] = set()
    docentes: set[str] = set()
    aulas: set[str] = set()
    for sid in sorted(set(actual.meetings) | set(propuesta.meetings)):
        before = actual.meetings.get(sid)
        after = propuesta.meetings.get(sid)
        if before is None or after is None:
            moved = True
        else:
            moved = (before.day, before.block, before.room_id) != (
                after.day,
                after.block,
                after.room_id,
            )
        if not moved:
            continue
        reference = after or before
        assert reference is not None
        group_id = reference.group_id
        cambios.append(
            {
                "session_id": sid,
                "group_id": group_id,
                "antes": _meeting_detail(instance, before),
                "despues": _meeting_detail(instance, after),
            }
        )
        group = session_map.get(sid, (None, None))[0] or groups.get(group_id)
        if group is not None:
            alumnos.update(group.student_ids)
        for meeting in (before, after):
            if meeting is not None:
                docentes.add(meeting.professor_id)
                aulas.add(meeting.room_id)
    afectados = {
        "alumnos": sorted(alumnos),
        "docentes": sorted(docentes),
        "aulas": sorted(aulas),
        "sesiones": len(cambios),
    }
    return cambios, afectados


def _comparar_objetivos(
    instance: SchoolInstance,
    actual: Schedule,
    propuesta: Schedule | None,
    forecast: dict[str, int] | None,
) -> dict[str, dict]:
    """Compara los seis objetivos crudos; delta = despues - antes (menor es mejor)."""
    try:
        antes_raw = evaluate(instance, actual, forecast=forecast)
    except (KeyError, TypeError, ValueError, AttributeError, ZeroDivisionError) as exc:
        logger.warning("No se pudieron calcular los objetivos del horario vigente: %s", exc)
        antes_raw = {}
    try:
        despues_raw = (
            evaluate(instance, propuesta, forecast=forecast) if propuesta is not None else {}
        )
    except (KeyError, TypeError, ValueError, AttributeError, ZeroDivisionError) as exc:
        logger.warning("No se pudieron calcular los objetivos de la propuesta: %s", exc)
        despues_raw = {}
    resultado: dict[str, dict] = {}
    for name in OBJECTIVE_NAMES:
        antes = antes_raw.get(name)
        despues = despues_raw.get(name) if propuesta is not None else None
        antes_val = float(antes) if antes is not None else None
        despues_val = float(despues) if despues is not None else None
        delta = (
            despues_val - antes_val
            if antes_val is not None and despues_val is not None
            else None
        )
        resultado[name] = {"antes": antes_val, "despues": despues_val, "delta": delta}
    return resultado


def _incompatibilidad(
    actual: Schedule,
    instance_id: str,
    session_map: dict,
) -> str:
    """Detecta horarios vigentes que no se pueden comparar con la instancia."""
    if actual.instance_id != instance_id:
        return (
            f"Schedule.instance_id '{actual.instance_id}' no coincide con "
            f"instance.id '{instance_id}'."
        )
    claves = set(actual.meetings)
    catalogo = set(session_map)
    faltan = sorted(catalogo - claves)
    sobran = sorted(claves - catalogo)
    desalineadas = sorted(
        key for key, meeting in actual.meetings.items() if key != meeting.session_id
    )
    partes = []
    if faltan:
        partes.append(f"faltan {len(faltan)} sesiones del catálogo (p. ej. {faltan[:3]})")
    if sobran:
        partes.append(f"hay {len(sobran)} session_id fuera del catálogo (p. ej. {sobran[:3]})")
    if desalineadas:
        partes.append(f"{len(desalineadas)} claves no coinciden con Meeting.session_id")
    return "; ".join(partes)


def _safe_optimize(
    instance: SchoolInstance,
    forecast: dict[str, int] | None,
    seed: int,
    time_limit: float,
) -> optimizer.OptimizationResult:
    """Aísla fallos del optimizador para que el modo sombra siempre audite sin excepción."""
    try:
        return optimizer.optimize(
            instance, forecast=forecast, seed=seed, time_limit=time_limit
        )
    except Exception as exc:  # noqa: BLE001 — auditoría: reportar la causa, no derribar
        logger.warning("optimize() falló durante el modo sombra: %s", exc)
        return optimizer.OptimizationResult(
            front=[],
            metrics={"reason": f"excepcion_en_optimizador: {type(exc).__name__}: {exc}"},
            validated=False,
        )


def _firmar(resumen: dict, entrada: BitacoraEntry) -> dict:
    """Añade un hash SHA-256 del contenido para detectar ediciones accidentales."""
    base = {
        "fecha": entrada.fecha,
        "accion": entrada.accion,
        "perfil": entrada.perfil,
        "semilla": entrada.semilla,
        "procedencia": entrada.procedencia,
        "violaciones_antes": entrada.violaciones_antes,
        "violaciones_despues": entrada.violaciones_despues,
        "movimientos": entrada.movimientos,
        "resumen": resumen,
    }
    canonico = json.dumps(base, ensure_ascii=False, sort_keys=True)
    return {**resumen, "firma_sha256": hashlib.sha256(canonico.encode("utf-8")).hexdigest()}


def modo_sombra(
    instance: SchoolInstance,
    schedule_actual: Schedule,
    *,
    forecast: dict[str, int] | None = None,
    seed: int = 42,
    time_limit: float = 30.0,
    perfil: Any = None,
    procedencia: str = "horario vigente anonimizado",
) -> ModoSombraResult:
    """Audita el horario vigente y compara con una propuesta optimizada sin publicarla.

    Si el horario vigente no es compatible con el catálogo de sesiones de la
    instancia, devuelve ``validacion_actual`` con violaciones H01,
    ``propuesta=None``, ``diff=[]`` y una bitácora que explica la causa.
    """
    session_map = instance.session_map()
    causa_incompatibilidad = _incompatibilidad(schedule_actual, instance.id, session_map)
    optimization: optimizer.OptimizationResult | None = None

    if causa_incompatibilidad:
        validacion_actual = _validate(instance, schedule_actual, forecast, perfil)
        propuesta = None
        validacion_propuesta = None
        diff: list[dict] = []
        afectados = _empty_afectados()
        causa = (
            "El horario vigente no es compatible con la instancia "
            f"({causa_incompatibilidad}); no se propuso ni publicó ningún cambio."
        )
    else:
        # Auditoría y optimización corren en paralelo sobre copias de solo lectura.
        with ThreadPoolExecutor(max_workers=2) as pool:
            futuro_audit = pool.submit(_validate, instance, schedule_actual, forecast, perfil)
            futuro_opt = pool.submit(_safe_optimize, instance, forecast, seed, time_limit)
            validacion_actual = futuro_audit.result()
            optimization = futuro_opt.result()
        propuesta = optimization.front[0] if optimization.front else None
        if propuesta is not None:
            validacion_propuesta = _validate(instance, propuesta, forecast, perfil)
            diff, afectados = _diff(instance, schedule_actual, propuesta)
            causa = ""
        else:
            validacion_propuesta = None
            diff = []
            afectados = _empty_afectados()
            reason = (optimization.metrics or {}).get("reason", "sin frente factible")
            causa = f"El optimizador no devolvió un horario factible ({reason})."

    comparacion_objetivos = _comparar_objetivos(
        instance, schedule_actual, propuesta, forecast
    )
    violaciones_antes = len(validacion_actual.violations)
    violaciones_despues = (
        len(validacion_propuesta.violations) if validacion_propuesta is not None else -1
    )
    resumen_base = {
        "horario_publicado": False,
        "validacion_actual": {
            "valid": bool(validacion_actual.valid),
            "total_violations": violaciones_antes,
            "counts": {code: n for code, n in validacion_actual.counts.items() if n > 0},
            "reglas_despachadas": list(
                getattr(validacion_actual, "reglas_despachadas", ())
            ),
        },
        "propuesta_valida": (
            bool(validacion_propuesta.valid) if validacion_propuesta is not None else None
        ),
        "afectados": {
            "alumnos": len(afectados["alumnos"]),
            "docentes": len(afectados["docentes"]),
            "aulas": len(afectados["aulas"]),
            "sesiones": afectados["sesiones"],
        },
        "comparacion_objetivos": comparacion_objetivos,
        "causa": causa,
        "nota": (
            "Prueba en paralelo: el horario oficial no se modifica ni se publica."
            if propuesta is not None
            else "Sin propuesta: no se inventa un horario ni un diff."
        ),
    }
    bitacora = BitacoraEntry(
        fecha=date.today().isoformat(),
        accion=ACCION,
        perfil=_perfil_nombre(perfil),
        semilla=int(seed),
        procedencia=str(procedencia),
        violaciones_antes=violaciones_antes,
        violaciones_despues=violaciones_despues,
        movimientos=len(diff),
        resumen={},
    )
    bitacora.resumen = _firmar(resumen_base, bitacora)
    return ModoSombraResult(
        validacion_actual=validacion_actual,
        propuesta=propuesta,
        validacion_propuesta=validacion_propuesta,
        diff=diff,
        afectados=afectados,
        comparacion_objetivos=comparacion_objetivos,
        bitacora=bitacora,
    )


def registrar_bitacora(entry: BitacoraEntry, path: str | Path = "data/bitacora.jsonl") -> None:
    """Anexa una entrada a un JSONL UTF-8 sin sobrescribir las anteriores."""
    if not isinstance(entry, BitacoraEntry):
        raise TypeError("registrar_bitacora espera una BitacoraEntry")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")


def main() -> None:
    """Demo reproducible sobre la línea base artesanal sintética, sin tocar otros JSON."""
    payload = json.loads(DEFAULT_RESULTS.read_text(encoding="utf-8"))
    instance = io.load_instance(DEFAULT_INSTANCE)
    metadata = payload.get("metadata") or {}
    if metadata.get("instance_id") and metadata["instance_id"] != instance.id:
        raise ValueError(
            f"La instancia '{instance.id}' no coincide con "
            f"metadata.instance_id '{metadata['instance_id']}'."
        )
    forecast = (payload.get("demand") or {}).get("forecast") or {}
    actual = Schedule(
        instance_id=instance.id,
        meetings=dict(instance.baseline),
        strategy="artesanal_simulado_sintetico",
        meta={
            "origen": str(DEFAULT_INSTANCE),
            "sintetico": True,
            "defectuoso_a_proposito": True,
        },
    )
    procedencia = (
        "línea base artesanal sintética (data/instancia_prepa.json + "
        "data/resultados.json; seed=42; sin PII)"
    )
    result = modo_sombra(
        instance,
        actual,
        forecast=forecast,
        seed=42,
        time_limit=DEFAULT_TIME_LIMIT,
        procedencia=procedencia,
    )
    registrar_bitacora(result.bitacora, DEFAULT_BITACORA_DEMO)
    n_entries = len(
        [line for line in DEFAULT_BITACORA_DEMO.read_text(encoding="utf-8").splitlines() if line]
    )
    entry = result.bitacora
    afectados = result.afectados
    print(f"Modo sombra · {procedencia} · horario oficial NO publicado")
    print(
        f"Violaciones: antes {entry.violaciones_antes} → después {entry.violaciones_despues}"
        f" | propuesta válida: {entry.resumen['propuesta_valida']}"
    )
    print(
        f"Movimientos: {entry.movimientos} | Alumnos: {len(afectados['alumnos'])}"
        f" | Docentes: {len(afectados['docentes'])} | Aulas: {len(afectados['aulas'])}"
        f" | Sesiones: {afectados['sesiones']}"
    )
    for name in OBJECTIVE_NAMES:
        cmp = result.comparacion_objetivos[name]
        print(
            f"  {name}: {cmp['antes']} → {cmp['despues']} (delta {cmp['delta']})"
        )
    if entry.resumen.get("causa"):
        print(f"Causa: {entry.resumen['causa']}")
    print(f"Bitácora anexada: {DEFAULT_BITACORA_DEMO} (entrada #{n_entries})")


if __name__ == "__main__":
    main()
