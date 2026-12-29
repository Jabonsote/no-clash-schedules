"""Perfiles declarativos de reglas por institución (Nivel 7, agente P1).

Una preparatoria, un hospital y un centro de exámenes no comparten las mismas
cargas ni los mismos colchones, pero sí comparten el muro: H01–H05 nunca se
desactivan. Este módulo traduce esa diferencia institucional a parámetros
explícitos que ``validator.validate`` aplica sobre límites reales del motor.

El perfil no relaja nada en silencio: ``validar_perfil`` rechaza claves o
valores fuera del catálogo, y todo perfil pasado a ``validate`` queda registrado
en el ``ValidationReport`` para la bitácora de auditoría.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .validator import HARD_RULES

# Reglas que ningún perfil puede desactivar: choques duros y aforo.
REGLAS_BLOQUEADAS: frozenset[str] = frozenset({"H01", "H02", "H03", "H04", "H05"})


@dataclass(frozen=True)
class _LimiteParametro:
    """Rango admitido y regla gobernada por un parámetro ajustable."""

    minimo: int
    maximo: int
    regla: str
    descripcion: str


# Catálogo cerrado: cada clave se conecta de forma real en validator.validate.
PARAMETROS_PERMITIDOS: dict[str, _LimiteParametro] = {
    "max_daily_student_blocks": _LimiteParametro(
        1, 9, "H15", "Bloques lectivos máximos por alumno y día (_MAX_DAILY_STUDENT_BLOCKS = 6)."
    ),
    "max_daily_group_sessions": _LimiteParametro(
        1, 4, "H24", "Sesiones máximas de un grupo en un día (_MAX_DAILY_GROUP_SESSIONS = 3)."
    ),
    "max_daily_room_blocks": _LimiteParametro(
        1, 8, "H27", "Bloques ocupados máximos por sala y día (_MAX_DAILY_ROOM_BLOCKS = 6)."
    ),
    "max_daily_lab_sessions": _LimiteParametro(
        0, 4, "H30", "Sesiones de laboratorio máximas por sala y día (_MAX_DAILY_LAB_SESSIONS = 2)."
    ),
    "max_daily_professor_building_changes": _LimiteParametro(
        0, 4, "H22", "Cambios de edificio máximos por docente y día (_MAX_DAILY_PROFESSOR_BUILDING_CHANGES = 1)."
    ),
    "min_free_rooms": _LimiteParametro(
        0, 5, "H17", "Aulas libres mínimas por edificio y bloque para el colchón (base = 1)."
    ),
    "max_blocks_day": _LimiteParametro(
        1, 9, "H09", "Tope diario de bloques por docente; sin perfil usa Professor.max_blocks_day (4)."
    ),
    "max_blocks_week": _LimiteParametro(
        1, 45, "H09", "Tope semanal de bloques por docente; sin perfil usa Professor.max_blocks_week (12)."
    ),
    "buffer_turnos": _LimiteParametro(
        2, 4, "H12", "Bloques libres mínimos entre una sesión M y una V en la misma sala (base = 2)."
    ),
    "min_free_days_professor": _LimiteParametro(
        1, 3, "H28", "Días sin clase mínimos por docente en la semana (base = 1)."
    ),
}

# Valores vigentes del validador sin perfil, documentados para comparar perfiles.
VALORES_BASE: dict[str, int] = {
    "max_daily_student_blocks": 6,
    "max_daily_group_sessions": 3,
    "max_daily_room_blocks": 6,
    "max_daily_lab_sessions": 2,
    "max_daily_professor_building_changes": 1,
    "min_free_rooms": 1,
    "buffer_turnos": 2,
    "min_free_days_professor": 1,
}


@dataclass(frozen=True)
class PerfilReglas:
    """Declaración serializable de la variación institucional de las reglas duras."""

    nombre: str
    descripcion: str
    parametros: dict[str, int | float | bool] = field(default_factory=dict)
    reglas_despachadas: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        """Devuelve una copia plana y serializable a JSON del perfil."""
        return {
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "parametros": dict(self.parametros),
            "reglas_despachadas": list(self.reglas_despachadas),
        }


PERFIL_PREPA_MX = PerfilReglas(
    nombre="prepa_mx",
    descripcion=(
        "Preparatoria de dos turnos: catálogo H01–H30 sin ajustes; parametros vacío "
        "significa conservar idénticamente los límites vigentes del validador."
    ),
    parametros={},
    reglas_despachadas=(),
)

PERFIL_HOSPITAL = PerfilReglas(
    nombre="hospital",
    descripcion=(
        "Guardias hospitalarias en dos sedes: jornadas más largas, descanso clínico "
        "reforzado y mayor buffer de esterilización entre turnos. Se despachan "
        "explícitamente H25 y H29 por no existir semestres escolares."
    ),
    parametros={
        "max_blocks_day": 5,
        "max_blocks_week": 14,
        "min_free_days_professor": 2,
        "buffer_turnos": 3,
        "min_free_rooms": 1,
    },
    reglas_despachadas=("H25", "H29"),
)

PERFIL_EXAMENES = PerfilReglas(
    nombre="examenes",
    descripcion=(
        "Aplicación de exámenes en aulas: un examen por grupo al día, jornadas cortas "
        "para participantes y menor uso diario por aula. Se despachan explícitamente "
        "H25 y H29 por no existir semestres escolares."
    ),
    parametros={
        "max_blocks_week": 10,
        "max_daily_group_sessions": 1,
        "max_daily_student_blocks": 4,
        "max_daily_room_blocks": 4,
    },
    reglas_despachadas=("H25", "H29"),
)

PERFILES_INCLUIDOS: dict[str, PerfilReglas] = {
    "prepa_mx": PERFIL_PREPA_MX,
    "hospital": PERFIL_HOSPITAL,
    "examenes": PERFIL_EXAMENES,
}


def cargar_perfil(path_or_dict: str | Path | dict | PerfilReglas) -> PerfilReglas:
    """Construye un ``PerfilReglas`` desde un dict, un JSON o el propio perfil.

    No ejecuta ``validar_perfil``: la carga preserva el contenido para que el
    auditor pueda inspeccionar los errores devueltos por ``validar_perfil``.
    """
    if isinstance(path_or_dict, PerfilReglas):
        return path_or_dict
    if isinstance(path_or_dict, (str, Path)):
        data = json.loads(Path(path_or_dict).read_text(encoding="utf-8"))
    elif isinstance(path_or_dict, dict):
        data = path_or_dict
    else:
        raise TypeError("Se esperaba una ruta a JSON, un dict o un PerfilReglas.")

    if not isinstance(data, dict):
        raise TypeError("El perfil debe ser un objeto JSON/dict con nombre y descripcion.")
    for clave in ("nombre", "descripcion"):
        if clave not in data:
            raise ValueError(f"Falta la clave obligatoria '{clave}' en el perfil.")
    parametros = data.get("parametros", {})
    reglas = data.get("reglas_despachadas", ())
    if not isinstance(parametros, dict):
        raise TypeError("'parametros' debe ser un dict de límites ajustables.")
    if isinstance(reglas, str) or not isinstance(reglas, (list, tuple)):
        raise TypeError("'reglas_despachadas' debe ser una lista o tupla de códigos.")
    return PerfilReglas(
        nombre=data["nombre"],
        descripcion=data["descripcion"],
        parametros=dict(parametros),
        reglas_despachadas=tuple(reglas),
    )


def validar_perfil(perfil: PerfilReglas | dict) -> list[str]:
    """Devuelve errores de catálogo, rango y reglas protegidas (vacío = válido)."""
    if isinstance(perfil, dict):
        try:
            perfil = cargar_perfil(perfil)
        except (TypeError, ValueError) as exc:
            return [str(exc)]
    if not isinstance(perfil, PerfilReglas):
        return [f"Se esperaba un PerfilReglas, se recibió {type(perfil).__name__}."]

    errores: list[str] = []
    if not isinstance(perfil.nombre, str) or not perfil.nombre.strip():
        errores.append("'nombre' debe ser una cadena no vacía.")
    if not isinstance(perfil.descripcion, str) or not perfil.descripcion.strip():
        errores.append("'descripcion' debe ser una cadena no vacía.")

    if not isinstance(perfil.parametros, dict):
        errores.append("'parametros' debe ser un dict.")
    else:
        for clave, valor in perfil.parametros.items():
            limite = PARAMETROS_PERMITIDOS.get(clave) if isinstance(clave, str) else None
            if limite is None:
                errores.append(f"Parámetro no permitido '{clave}'.")
                continue
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not float(valor).is_integer():
                errores.append(f"El parámetro '{clave}' debe ser un número entero.")
                continue
            if not limite.minimo <= int(valor) <= limite.maximo:
                errores.append(
                    f"El parámetro '{clave}'={valor} está fuera del rango "
                    f"[{limite.minimo}, {limite.maximo}] (regla {limite.regla})."
                )

    reglas = perfil.reglas_despachadas
    if isinstance(reglas, str) or not isinstance(reglas, (list, tuple)):
        errores.append("'reglas_despachadas' debe ser una tupla o lista de códigos.")
    else:
        vistas: set[str] = set()
        for codigo in reglas:
            if not isinstance(codigo, str):
                errores.append(f"Código de regla inválido: {codigo!r}.")
                continue
            if codigo in REGLAS_BLOQUEADAS:
                errores.append(
                    f"La regla dura '{codigo}' no puede desactivarse: "
                    "choques y aforo son infranqueables."
                )
            elif codigo not in HARD_RULES:
                errores.append(f"Regla desconocida '{codigo}' (catálogo H01–H30).")
            if codigo in vistas:
                errores.append(f"Regla duplicada '{codigo}' en reglas_despachadas.")
            vistas.add(codigo)
    return errores


def perfil_por_defecto(dominio: str = "prepa") -> PerfilReglas:
    """Devuelve el perfil incluido para ``prepa``, ``hospital`` o ``examenes``."""
    clave = str(dominio).strip().lower().replace("á", "a")
    alias = {"prepa": "prepa_mx", "prepa-mx": "prepa_mx", "examen": "examenes"}
    clave = alias.get(clave, clave)
    if clave not in PERFILES_INCLUIDOS:
        raise ValueError(
            f"Dominio de perfil desconocido '{dominio}'; "
            f"disponibles: {', '.join(sorted(PERFILES_INCLUIDOS))}."
        )
    base = PERFILES_INCLUIDOS[clave]
    return PerfilReglas(
        nombre=base.nombre,
        descripcion=base.descripcion,
        parametros=dict(base.parametros),
        reglas_despachadas=tuple(base.reglas_despachadas),
    )
