"""Ingesta verificable y sin PII de horarios públicos de instituciones mexicanas.

El módulo define el contrato de procedencia, normaliza y valida filas CSV con
columnas ``codigo,asignatura,grupo,dia,bloque,aula,docente`` y exporta un JSON
con procedencia, registros y conteos.

El dataset incluido en ``data/real/unam_fi_2027_1.csv`` es un fragmento real
verificado con ``web_fetch`` de la Facultad de Ingeniería de la UNAM (semestre
2027-1, sello ``Horario Actualizado: 20:00:02 11-12-2026``). Los nombres de
los docentes en la fuente pública se anonimizan a ``DOC-###`` antes de
escribirse; no se conserva ningún nombre personal ni matrícula.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from horarios_pareto.domain import DAYS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DIR = PROJECT_ROOT / "data" / "real"
DATASET_CSV = REAL_DIR / "unam_fi_2027_1.csv"
DATASET_JSON = REAL_DIR / "unam_fi_2027_1.json"
FORMATO_INGESTA = "horarios-pareto/ingesta-real"
COLUMNAS_CSV = ("codigo", "asignatura", "grupo", "dia", "bloque", "aula", "docente")

# URLs verificadas con web_fetch en la sesión de extracción (HTTP 200).
FUENTES_VERIFICADAS: tuple[str, ...] = (
    "https://www.ssa.ingenieria.unam.mx/horarios.html",
    "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/listaAsignatura.js",
    "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1433.html",
    "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1644.html",
    "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/406.html",
)


@dataclass(frozen=True)
class Procedencia:
    """Metadatos de origen verificable de un fragmento de horarios públicos."""

    fuente_url: str
    institucion: str
    documento: str
    fecha_consulta: str
    licencia_o_nota: str

    def to_dict(self) -> dict[str, str]:
        return {
            "fuente_url": self.fuente_url,
            "institucion": self.institucion,
            "documento": self.documento,
            "fecha_consulta": self.fecha_consulta,
            "licencia_o_nota": self.licencia_o_nota,
        }


PROCEDENCIA_UNAM_FI = Procedencia(
    fuente_url="https://www.ssa.ingenieria.unam.mx/horarios.html",
    institucion="Universidad Nacional Autónoma de México — Facultad de Ingeniería (SSA)",
    documento=(
        "Horarios de asignaturas, semestre 2027-1; tablas HTML públicas de "
        "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1433.html "
        "(ANÁLISIS NUMÉRICO), "
        "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1644.html "
        "(BASES DE DATOS y LAB. BASES DE DATOS 6644), "
        "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/406.html "
        "(INTELIGENCIA ARTIFICIAL) e índice "
        "https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/listaAsignatura.js; "
        "sello en la fuente: 'Horario Actualizado: 20:00:02 11-12-2026'. "
        "Fragmento de 57 filas, días Lun-Vie, con 'Mie' normalizado a 'Mié' y "
        "rangos 'HH:MM a HH:MM' normalizados a 'HH:MM-HH:MM'."
    ),
    fecha_consulta="2026-12-28",
    licencia_o_nota=(
        "Fuente institucional pública de consulta académica; la página no declara "
        "una licencia de reutilización, por lo que se usa un fragmento pequeño con "
        "fines de demostración académica y atribución explícita, sin fines comerciales. "
        "Sin datos personales de alumnos; docentes anonimizados de forma determinista "
        "a DOC-###. Consultar la fuente antes de cualquier uso posterior: las "
        "Divisiones Académicas pueden modificar los grupos en cualquier momento."
    ),
)


@dataclass
class RegistroHorarioReal:
    """Una sesión horaria normalizada, con su procedencia y docente anonimizado."""

    codigo: str
    asignatura: str
    grupo: str
    dia: str
    bloque: str
    aula: str
    docente: str = ""
    procedencia: Procedencia | None = None

    def to_dict(self) -> dict:
        return {
            "codigo": self.codigo,
            "asignatura": self.asignatura,
            "grupo": self.grupo,
            "dia": self.dia,
            "bloque": self.bloque,
            "aula": self.aula,
            "docente": self.docente,
            "procedencia": self.procedencia.to_dict() if self.procedencia else None,
        }


@dataclass
class IngestaRealResult:
    """Resultado de cargar y validar un CSV de horarios públicos."""

    registros: list[RegistroHorarioReal]
    procedencia: Procedencia
    filas_leidas: int
    filas_validas: int
    descartadas: list[str]

    def to_dict(self) -> dict:
        return {
            "formato": FORMATO_INGESTA,
            "version": 1,
            "Procedencia": self.procedencia.to_dict(),
            "conteos": {
                "filas_leidas": self.filas_leidas,
                "filas_validas": self.filas_validas,
                "descartadas": len(self.descartadas),
            },
            "registros": [r.to_dict() for r in self.registros],
            "descartadas": list(self.descartadas),
        }


# ---------------------------------------------------------------------------
# Normalización y control de PII
# ---------------------------------------------------------------------------

_DIAS_ALIAS = {
    "lun": "Lun", "lunes": "Lun",
    "mar": "Mar", "martes": "Mar",
    "mie": "Mié", "mié": "Mié", "miercoles": "Mié", "miércoles": "Mié",
    "jue": "Jue", "jueves": "Jue",
    "vie": "Vie", "viernes": "Vie",
}
_BLOQUE_RE = re.compile(r"^B([0-8])$", re.IGNORECASE)
_RANGO_RE = re.compile(r"^(\d{1,2}):(\d{2})\s*(?:[-–—]|a)\s*(\d{1,2}):(\d{2})$", re.IGNORECASE)
_DOC_ANONIMO_RE = re.compile(r"^DOC-\d{3}$")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_MATRICULA_RE = re.compile(r"\b\d{8,12}\b")
_CURP_RE = re.compile(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]{2}\b")
_TITULO_RE = re.compile(
    r"^(ING|DR|DRA|M\.?I\.?|MTRO|MTRA|M\.?C\.?|LIC|MA|PROF|TEC|ARQ|QFB|BIOL|MED)\b\.?",
    re.IGNORECASE,
)


def _normalizar_dia(valor: str) -> str | None:
    limpio = valor.strip()
    if limpio in DAYS:
        return limpio
    return _DIAS_ALIAS.get(limpio.casefold())


def _normalizar_bloque(valor: str) -> str | None:
    """Acepta B0..B8 o un rango HH:MM-HH:MM (también 'HH:MM a HH:MM')."""
    limpio = valor.strip()
    if _BLOQUE_RE.match(limpio):
        return limpio.upper()
    m = _RANGO_RE.match(limpio)
    if not m:
        return None
    h1, m1, h2, m2 = (int(x) for x in m.groups())
    if not (0 <= h1 <= 23 and 0 <= h2 <= 23 and 0 <= m1 <= 59 and 0 <= m2 <= 59):
        return None
    if (h1, m1) >= (h2, m2):
        return None
    return f"{h1:02d}:{m1:02d}-{h2:02d}:{m2:02d}"


def _tiene_pii(valor: str) -> str | None:
    """Detecta correos, matrículas largas y CURP sin devolver el dato detectado."""
    if _EMAIL_RE.search(valor):
        return "correo electrónico"
    if _MATRICULA_RE.search(valor):
        return "posible matrícula o número largo"
    if _CURP_RE.search(valor):
        return "posible CURP"
    return None


def _parece_nombre_de_persona(valor: str) -> bool:
    """Heurística conservadora para campos que no deberían contener nombres."""
    limpio = valor.strip()
    if _TITULO_RE.match(limpio):
        return True
    palabras = limpio.split()
    return (
        len(palabras) >= 3
        and all(re.fullmatch(r"[A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜa-záéíóúñü.'-]*", p) for p in palabras)
        and len(limpio) > 20
    )


def _anonimizar_docente(valor: str) -> str:
    """Sustituye cualquier nombre de docente por DOC-### determinista.

    Se usa un hash del nombre en memoria y nunca se conserva el texto original;
    el mismo docente recibe el mismo seudónimo entre archivos y corridas.
    """
    clave = " ".join(valor.strip().casefold().split())
    if not clave:
        return ""
    if _DOC_ANONIMO_RE.match(valor.strip()):
        return valor.strip()
    digest = hashlib.sha256(clave.encode("utf-8")).hexdigest()
    return f"DOC-{int(digest[:8], 16) % 900 + 100:03d}"


def validar_registros(
    registros: list[RegistroHorarioReal],
) -> tuple[list[RegistroHorarioReal], list[str]]:
    """Valida filas y anonimiza docentes; devuelve (válidas, razones de descarte).

    Reglas: día lunes a viernes (Lun..Mié/Jue/Vie), bloque B0..B8 o rango
    horario HH:MM-HH:MM, campos código/asignatura/grupo/aula no vacíos y
    ausencia de PII (correos, matrículas, CURP, nombres personales fuera del
    campo docente, que siempre se anonimiza).
    """
    validos: list[RegistroHorarioReal] = []
    descartadas: list[str] = []

    for i, reg in enumerate(registros, start=1):
        motivo: str | None = None
        for campo in ("codigo", "asignatura", "grupo", "dia", "bloque", "aula", "docente"):
            valor = str(getattr(reg, campo) or "").strip()
            setattr(reg, campo, valor)
            pii = _tiene_pii(valor)
            if pii:
                motivo = f"fila {i}: posible PII ({pii}) en campo '{campo}'"
                break
            if campo in ("codigo", "grupo", "aula") and _parece_nombre_de_persona(valor):
                motivo = f"fila {i}: posible nombre de persona en campo '{campo}'"
                break

        if motivo:
            descartadas.append(motivo)
            continue

        if not reg.codigo or not reg.asignatura or not reg.grupo or not reg.aula:
            descartadas.append(f"fila {i}: campo obligatorio vacío (codigo/asignatura/grupo/aula)")
            continue
        if any(len(v) > 24 for v in (reg.codigo, reg.grupo, reg.aula)):
            descartadas.append(f"fila {i}: código, grupo o aula demasiado largo")
            continue

        dia = _normalizar_dia(reg.dia)
        if dia is None:
            descartadas.append(f"fila {i}: día fuera de Lun-Vie ('{reg.dia}')")
            continue
        bloque = _normalizar_bloque(reg.bloque)
        if bloque is None:
            descartadas.append(f"fila {i}: bloque inválido ('{reg.bloque}')")
            continue

        reg.dia = dia
        reg.bloque = bloque
        reg.docente = _anonimizar_docente(reg.docente)
        validos.append(reg)

    return validos, descartadas


def cargar_csv_real(path: str | Path, procedencia: Procedencia) -> IngestaRealResult:
    """Lee un CSV normalizado, valida sus filas y propaga la procedencia."""
    origen = Path(path)
    with origen.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or any(c not in reader.fieldnames for c in COLUMNAS_CSV):
            raise ValueError(
                f"El CSV {origen} debe tener las columnas: {', '.join(COLUMNAS_CSV)}"
            )
        crudos = [
            RegistroHorarioReal(
                codigo=row.get("codigo") or "",
                asignatura=row.get("asignatura") or "",
                grupo=row.get("grupo") or "",
                dia=row.get("dia") or "",
                bloque=row.get("bloque") or "",
                aula=row.get("aula") or "",
                docente=row.get("docente") or "",
                procedencia=procedencia,
            )
            for row in reader
        ]

    validos, descartadas = validar_registros(crudos)
    return IngestaRealResult(
        registros=validos,
        procedencia=procedencia,
        filas_leidas=len(crudos),
        filas_validas=len(validos),
        descartadas=descartadas,
    )


def exportar_json(result: IngestaRealResult, path: str | Path) -> None:
    """Escribe procedencia, registros y conteos en JSON UTF-8."""
    destino = Path(path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    """Valida el dataset real incluido y exporta su JSON con procedencia."""
    resultado = cargar_csv_real(DATASET_CSV, PROCEDENCIA_UNAM_FI)
    exportar_json(resultado, DATASET_JSON)
    print(
        f"Fuente: {PROCEDENCIA_UNAM_FI.institucion} | "
        f"filas leídas: {resultado.filas_leidas} | "
        f"válidas: {resultado.filas_validas} | "
        f"descartadas: {len(resultado.descartadas)} | "
        f"JSON: {DATASET_JSON}"
    )


if __name__ == "__main__":
    main()
