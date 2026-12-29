"""Auditoría informativa de horarios públicos reales normalizados y sin PII.

Solo se comprueba lo que la fuente pública realmente contiene: simultaneidad de
aula, docente anonimizado y grupo en el mismo ``(dia, bloque)``, y validez del
rango horario cuando el bloque es un intervalo ``HH:MM-HH:MM``. Los campos que
la fuente no publica se declaran explícitamente como no disponibles; nunca se
infieren ni se inventan.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from horarios_pareto.domain import DAYS
from horarios_pareto.ingesta_real import (
    DATASET_CSV,
    DATASET_JSON,
    PROCEDENCIA_UNAM_FI,
    IngestaRealResult,
    Procedencia,
    RegistroHorarioReal,
    cargar_csv_real,
    validar_registros,
)

AUDITORIA_JSON = DATASET_JSON.parent / "auditoria_unam_fi.json"

TIPOS_HALLAZGO: tuple[str, ...] = (
    "sala_simultanea",
    "docente_simultaneo",
    "grupo_simultaneo",
    "hora_fuera_de_rango",
)
COBERTURA_VERIFICADA: tuple[str, ...] = (
    "dia",
    "bloque",
    "aula",
    "docente_anonimizado",
    "asignatura",
    "grupo",
)
COBERTURA_NO_DISPONIBLE: tuple[str, ...] = (
    "aforo",
    "matricula",
    "disponibilidad_docente",
    "prerrequisitos",
    "equipamiento",
)
INICIO_JORNADA_MIN = 7 * 60
FIN_JORNADA_MIN = 22 * 60

NOTA_HONESTIDAD = (
    "Estos son datos públicos reales de muestra (fragmento verificado de horarios "
    "de la UNAM Facultad de Ingeniería, semestre 2027-1), normalizados y sin datos "
    "personales: los docentes se anonimizan de forma determinista a DOC-### y no "
    "hay nombres, matrículas ni información de alumnos. Los hallazgos son "
    "informativos sobre la fuente pública: hallazgo sobre datos públicos, no "
    "validación institucional ni fallo del optimizador (la instancia optimizada "
    "es 100 % sintética). Solo se auditan los campos verificados (día, bloque, "
    "aula, docente anonimizado, asignatura y grupo); aforo, matrícula (matricula), "
    "disponibilidad docente (disponibilidad_docente), prerrequisitos y equipamiento "
    "no aparecen en la fuente y se marcan como no_disponible_en_fuente, por lo que "
    "no se emite ningún juicio sobre factibilidad académica, capacidad ni "
    "restricciones institucionales. Las Divisiones Académicas pueden modificar los "
    "grupos en cualquier momento: consulte la fuente antes de cualquier uso posterior."
)

_RANGO_RE = re.compile(r"^(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})$")
_DOC_ANONIMO_RE = re.compile(r"^DOC-\d{3}$")


@dataclass
class Hallazgo:
    """Simultaneidad o rango horario irregular detectado en la fuente pública."""

    tipo: str
    severidad: str
    dia: str
    bloque: str
    filas: list[int]
    detalle: str


@dataclass
class AuditoriaRealResult:
    """Resultado de la auditoría de un fragmento de horarios públicos reales."""

    procedencia: dict
    filas: int
    filas_validas: int
    hallazgos: list[Hallazgo]
    cobertura: dict[str, str]
    resumen: dict[str, int]
    nota: str

    def to_dict(self) -> dict:
        """Devuelve un diccionario JSON-serializable con el resultado completo."""
        return {
            "procedencia": dict(self.procedencia),
            "filas": self.filas,
            "filas_validas": self.filas_validas,
            "hallazgos": [asdict(h) for h in self.hallazgos],
            "cobertura": dict(self.cobertura),
            "resumen": dict(self.resumen),
            "nota": self.nota,
        }


def _minutos(hhmm: str) -> int:
    horas, minutos = hhmm.split(":")
    return int(horas) * 60 + int(minutos)


def _clave_orden(hallazgo: Hallazgo) -> tuple:
    """Orden determinista por día lectivo, bloque, tipo y filas."""
    dia = DAYS.index(hallazgo.dia) if hallazgo.dia in DAYS else len(DAYS)
    tipo = TIPOS_HALLAZGO.index(hallazgo.tipo) if hallazgo.tipo in TIPOS_HALLAZGO else len(TIPOS_HALLAZGO)
    return (dia, hallazgo.bloque, tipo, tuple(hallazgo.filas))


def _detectar_simultaneos(registros: list[RegistroHorarioReal]) -> list[Hallazgo]:
    """Agrupa por (dia, bloque) + aula / docente anonimizado / (asignatura, grupo)."""
    especificaciones = (
        ("sala_simultanea", "aula", lambda r: ("aula", r.aula), "aula"),
        (
            "docente_simultaneo",
            "docente anonimizado",
            lambda r: ("docente", r.docente),
            "docente anonimizado",
        ),
        (
            "grupo_simultaneo",
            "asignatura y grupo",
            lambda r: ("asignatura", r.asignatura, r.grupo),
            "grupo",
        ),
    )
    hallazgos: list[Hallazgo] = []
    for tipo, etiqueta, extraer_valor, nombre_campo in especificaciones:
        grupos: dict[tuple, list[tuple[int, RegistroHorarioReal]]] = defaultdict(list)
        for numero, reg in enumerate(registros, start=1):
            valor = extraer_valor(reg)
            if any(not parte for parte in valor):
                continue
            if tipo == "docente_simultaneo" and not _DOC_ANONIMO_RE.match(reg.docente):
                continue  # solo se auditan seudónimos DOC-###, nunca nombres
            grupos[(reg.dia, reg.bloque, valor)].append((numero, reg))

        for (dia, bloque, valor), filas_reg in sorted(
            grupos.items(), key=lambda item: (str(item[0][0]), str(item[0][1]), str(item[0][2]))
        ):
            indices = sorted({numero for numero, _ in filas_reg})
            if len(indices) < 2:
                continue
            descripcion = " / ".join(str(parte) for parte in valor)
            hallazgos.append(
                Hallazgo(
                    tipo=tipo,
                    severidad="alta",
                    dia=dia,
                    bloque=bloque,
                    filas=indices,
                    detalle=(
                        f"Mismo {nombre_campo} ({descripcion}) en {len(indices)} filas "
                        f"distintas con ({dia}, {bloque}); {etiqueta} simultánea en la "
                        "fuente pública. Hallazgo sobre datos públicos, no validación "
                        "institucional ni fallo del optimizador."
                    ),
                )
            )
    return hallazgos


def _detectar_hora_fuera_de_rango(registros: list[RegistroHorarioReal]) -> list[Hallazgo]:
    """Verifica inicio < fin y que el intervalo quede dentro de 07:00-22:00."""
    hallazgos: list[Hallazgo] = []
    for numero, reg in enumerate(registros, start=1):
        coincidencia = _RANGO_RE.match(reg.bloque)
        if not coincidencia:
            continue  # bloques simbólicos B0..B8 no tienen rango horario que auditar
        h1, m1, h2, m2 = (int(x) for x in coincidencia.groups())
        if not (0 <= h1 <= 23 and 0 <= h2 <= 23 and 0 <= m1 <= 59 and 0 <= m2 <= 59):
            motivo = "horas o minutos fuera de formato válido"
        else:
            inicio, fin = h1 * 60 + m1, h2 * 60 + m2
            if inicio >= fin:
                motivo = "el inicio no es anterior al fin"
            elif inicio < INICIO_JORNADA_MIN or fin > FIN_JORNADA_MIN:
                motivo = "el intervalo rebasa la jornada 07:00-22:00"
            else:
                continue
        hallazgos.append(
            Hallazgo(
                tipo="hora_fuera_de_rango",
                severidad="media",
                dia=reg.dia,
                bloque=reg.bloque,
                filas=[numero],
                detalle=(
                    f"Bloque '{reg.bloque}' en la fila {numero}: {motivo}. "
                    "Hallazgo sobre datos públicos, no validación institucional "
                    "ni fallo del optimizador."
                ),
            )
        )
    return hallazgos


def auditar_registros(result_ingesta: IngestaRealResult) -> AuditoriaRealResult:
    """Audita los registros válidos de una ingesta real sin inventar datos ausentes.

    Los números de fila de los hallazgos son 1-indexados sobre
    ``result_ingesta.registros``, coherentes con ``ingesta_real.validar_registros``.
    """
    registros = result_ingesta.registros
    hallazgos = _detectar_simultaneos(registros) + _detectar_hora_fuera_de_rango(registros)
    hallazgos.sort(key=_clave_orden)

    resumen = {tipo: 0 for tipo in TIPOS_HALLAZGO}
    for hallazgo in hallazgos:
        resumen[hallazgo.tipo] = resumen.get(hallazgo.tipo, 0) + 1
    resumen["total"] = len(hallazgos)

    cobertura = {campo: "verificado" for campo in COBERTURA_VERIFICADA}
    cobertura.update({campo: "no_disponible_en_fuente" for campo in COBERTURA_NO_DISPONIBLE})

    return AuditoriaRealResult(
        procedencia=result_ingesta.procedencia.to_dict(),
        filas=result_ingesta.filas_leidas,
        filas_validas=result_ingesta.filas_validas,
        hallazgos=hallazgos,
        cobertura=cobertura,
        resumen=resumen,
        nota=NOTA_HONESTIDAD,
    )


def _cargar_json_real(ruta: str | Path) -> IngestaRealResult:
    """Reconstruye una IngestaRealResult desde el JSON exportado por ingesta_real."""
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    procedencia = Procedencia(**datos["Procedencia"])
    crudos = [
        RegistroHorarioReal(**{**fila, "procedencia": procedencia})
        for fila in datos["registros"]
    ]
    validos, descartadas = validar_registros(crudos)
    return IngestaRealResult(
        registros=validos,
        procedencia=procedencia,
        filas_leidas=datos["conteos"]["filas_leidas"],
        filas_validas=len(validos),
        descartadas=descartadas,
    )


def main() -> None:
    """Carga el JSON real vía ingesta_real, verifica el CSV y exporta la auditoría."""
    desde_json = _cargar_json_real(DATASET_JSON)
    desde_csv = cargar_csv_real(DATASET_CSV, PROCEDENCIA_UNAM_FI)
    if (
        desde_json.filas_validas != desde_csv.filas_validas
        or [r.to_dict() for r in desde_json.registros]
        != [r.to_dict() for r in desde_csv.registros]
    ):
        raise ValueError("El JSON exportado y el CSV real no coinciden; se detiene la auditoría")

    resultado = auditar_registros(desde_json)
    AUDITORIA_JSON.parent.mkdir(parents=True, exist_ok=True)
    AUDITORIA_JSON.write_text(
        json.dumps(resultado.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Auditoría real: {resultado.filas_validas}/{resultado.filas} filas válidas | "
        f"hallazgos: {resultado.resumen['total']} "
        f"({', '.join(f'{k}={v}' for k, v in resultado.resumen.items() if k != 'total')}) | "
        f"JSON: {AUDITORIA_JSON}"
    )


if __name__ == "__main__":
    main()
