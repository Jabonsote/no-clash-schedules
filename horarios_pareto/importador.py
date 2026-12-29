"""Importación masiva CSV con vista previa y mapeo asistido (P2).

La historia: «trae tu Excel/CSV, mira el semáforo antes de correr nada». Este
módulo no construye una ``SchoolInstance`` ni inventa valores: lee un archivo,
reconoce cabeceras en español/inglés con o sin acentos, mide la cobertura real
de cada campo y declara en voz alta qué falta para pasar al optimizador.

Cada archivo se analiza por sí solo. Los dos fragmentos reales de ``data/real/``
pertenecen a instituciones distintas (UNAM FI y UNAM FM) y nunca se mezclan.
La referencia de la brecha hacia ``SchoolInstance`` es
``horarios_pareto.puente_mexico``; los nombres de docentes se anonimizan con
la misma función determinista de ``horarios_pareto.ingesta_real``.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

from horarios_pareto import ingesta_real, puente_mexico

CAMPOS_DESTINO: tuple[str, ...] = (
    "codigo",
    "materia",
    "grupo",
    "dia",
    "bloque",
    "salon",
    "profesor",
    "cupo",
    "aforo",
)

CAMPOS_CRITICOS: tuple[str, ...] = ("materia", "grupo", "dia", "bloque")

# Alias bilingües y con acentos. Se normalizan mayúsculas, acentos y espacios.
ALIAS_POR_DEFECTO: dict[str, list[str]] = {
    "codigo": [
        "clave",
        "codigo",
        "codigo_asignatura",
        "clave_asignatura",
        "clave_asig",
        "codigo_curso",
        "clave_curso",
        "code",
        "course_code",
        "subject_code",
    ],
    "materia": [
        "materia",
        "asignatura",
        "nombre_asignatura",
        "nombre_materia",
        "subject",
        "course",
        "course_name",
    ],
    "grupo": ["grupo", "group", "seccion", "section"],
    "dia": ["dia", "day", "dia_semana", "weekday"],
    "bloque": [
        "hora",
        "horario",
        "bloque",
        "block",
        "hour",
        "horas",
        "rango_horario",
        "hora_clase",
    ],
    "salon": ["salon", "aula", "room", "classroom", "salon_clase"],
    "profesor": [
        "profesor",
        "docente",
        "teacher",
        "professor",
        "profesor_anonimizado",
        "docente_anonimizado",
    ],
    "cupo": ["cupo", "matricula", "enrollment", "cupo_autorizado", "capacidad_grupo"],
    "aforo": ["aforo", "capacidad", "capacity", "aforo_salon", "capacidad_aula"],
}

DELIMITADORES: tuple[str, ...] = (",", ";", "\t", "|")
_MAX_MUESTRA = 3
_REDACTADO = "[REDACTADO]"


@dataclass
class ColumnaMapeada:
    """Destino canónico ↔ cabecera encontrada (o ausente) en el CSV."""

    destino: str
    origen: str | None
    estado: str  # "disponible" | "falta"
    nota: str = ""


@dataclass
class VistaPreviaImportacion:
    """Semáforo antes de optimizar: mapeo, cobertura real, muestra sin PII y brecha."""

    filas_leidas: int
    mapeo: list[ColumnaMapeada]
    cobertura: dict[str, float]
    bloqueante: bool
    faltantes_criticos: list[str]
    muestra: list[dict]
    recomendacion: str

    def to_dict(self) -> dict:
        return {
            "filas_leidas": self.filas_leidas,
            "mapeo": [asdict(columna) for columna in self.mapeo],
            "cobertura": dict(self.cobertura),
            "bloqueante": self.bloqueante,
            "faltantes_criticos": list(self.faltantes_criticos),
            "muestra": [dict(fila) for fila in self.muestra],
            "recomendacion": self.recomendacion,
        }


def _normalizar_clave(texto: str) -> str:
    """Mayúsculas, acentos, puntuación y espacios → clave estable en minúsculas."""
    descompuesto = unicodedata.normalize("NFKD", str(texto))
    sin_acentos = "".join(char for char in descompuesto if not unicodedata.combining(char))
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", sin_acentos.casefold())).strip("_")


def _cargar_alias(alias: dict[str, list[str]] | None) -> dict[str, list[str]]:
    resultado = {destino: list(nombres) for destino, nombres in ALIAS_POR_DEFECTO.items()}
    if alias is None:
        return resultado
    desconocidos = set(alias) - set(CAMPOS_DESTINO)
    if desconocidos:
        raise ValueError(
            "Destinos de alias desconocidos: "
            + ", ".join(sorted(desconocidos))
            + f"; permitidos: {', '.join(CAMPOS_DESTINO)}"
        )
    for destino, nombres in alias.items():
        nuevos = [_normalizar_clave(nombre) for nombre in nombres]
        resultado[destino] = [
            nombre for nombre in nuevos if nombre
        ] + [nombre for nombre in resultado[destino] if nombre not in nuevos]
    return resultado


def _nota_columna(destino: str, origen: str | None, estado: str) -> str:
    notas: list[str] = []
    if destino in CAMPOS_CRITICOS:
        notas.append("campo crítico para formar sesiones")
    if estado == "falta":
        notas.append("sin cabecera reconocida; no se inventa")
        return "; ".join(notas)
    clave = _normalizar_clave(origen or "")
    if destino == "cupo":
        notas.append("cupo autorizado por grupo; no es matrícula ni aforo")
        if clave in ("matricula", "enrollment"):
            notas.append("alias «matrícula/inscritos»: confirmar semántica antes de usarlo")
    elif destino == "aforo":
        notas.append("capacidad física del aula; no se rellena con cupo de grupo")
    elif destino == "profesor":
        notas.append("anonimizado a DOC-### en la muestra (sin PII)")
    elif destino == "bloque" and clave in ("rango_horario", "hora", "horario"):
        notas.append("verificar que sea día y bloque, no solo rango sin día")
    return "; ".join(notas)


def detectar_delimitador(texto: str) -> str:
    """Detecta el delimitador del CSV (``,``, ``;``, tabulación o ``|``).

    Usa las primeras líneas no vacías y puntúa cuántas columnas produce la
    cabecera y cuántas filas mantienen ese mismo número de campos. Si no hay
    evidencia (archivo vacío o mal formado), devuelve ``,`` sin lanzar.
    """
    lineas = [linea for linea in texto.splitlines() if linea.strip()][:25]
    if not lineas:
        return ","
    mejor, mejor_puntuacion = ",", (0, 0)
    for delimitador in DELIMITADORES:
        try:
            filas = list(csv.reader(lineas, delimiter=delimitador))
        except csv.Error:
            continue
        if not filas:
            continue
        cabecera = len(filas[0])
        if cabecera < 2:
            continue
        consistencia = sum(1 for fila in filas if len(fila) == cabecera)
        puntuacion = (consistencia, cabecera)
        if puntuacion > mejor_puntuacion:
            mejor, mejor_puntuacion = delimitador, puntuacion
    return mejor


def mapear_columnas(
    cabeceras: list[str], alias: dict[str, list[str]] | None = None
) -> list[ColumnaMapeada]:
    """Mapea cabeceras del CSV a los campos del esquema real sin inventar columnas."""
    tabla_alias = _cargar_alias(alias)
    indice: dict[str, str] = {}
    for destino, nombres in tabla_alias.items():
        for nombre in nombres:
            indice.setdefault(nombre, destino)

    asignados: dict[str, str] = {}
    duplicadas: dict[str, list[str]] = {}
    for cabecera in cabeceras:
        destino = indice.get(_normalizar_clave(cabecera))
        if destino is None:
            continue
        if destino in asignados:
            duplicadas.setdefault(destino, []).append(cabecera)
        else:
            asignados[destino] = cabecera

    mapeo: list[ColumnaMapeada] = []
    for destino in CAMPOS_DESTINO:
        origen = asignados.get(destino)
        estado = "disponible" if origen is not None else "falta"
        nota = _nota_columna(destino, origen, estado)
        if destino in duplicadas:
            nota += "; cabecera duplicada ignorada: " + ", ".join(duplicadas[destino])
        mapeo.append(ColumnaMapeada(destino=destino, origen=origen, estado=estado, nota=nota))
    return mapeo


def _normalizar_valor(destino: str, valor: str) -> str:
    """Limpia espacios, normaliza día/bloque cuando es posible y anonimiza PII."""
    limpio = " ".join(str(valor or "").split())
    if not limpio:
        return ""
    if ingesta_real._tiene_pii(limpio):
        return _REDACTADO
    if destino == "dia":
        return ingesta_real._normalizar_dia(limpio) or limpio
    if destino == "bloque":
        return ingesta_real._normalizar_bloque(limpio) or limpio
    if destino == "profesor":
        return ingesta_real._anonimizar_docente(limpio)
    return limpio


def _recomendacion(
    filas_leidas: int,
    mapeo: list[ColumnaMapeada],
    cobertura: dict[str, float],
    faltantes_criticos: list[str],
) -> str:
    """Gancho → conflicto → evidencia → conclusión honesta, en español llano."""
    partes: list[str] = []
    if filas_leidas == 0:
        partes.append(
            "Semáforo en rojo: el archivo está vacío o no tiene encabezados legibles. "
            "Trae tu Excel/CSV exportado con la primera fila de nombres de columnas y "
            "vuelve a mirar el semáforo antes de correr nada."
        )
    elif faltantes_criticos:
        campos = ", ".join(f"`{campo}`" for campo in faltantes_criticos)
        partes.append(
            "Semáforo en rojo: este archivo todavía no pasa al optimizador. Faltan o "
            f"están vacíos los campos críticos {campos}. Sin ellos no se puede formar "
            "una sesión de clase (día y bloque) ni asociarla a un grupo y una "
            "asignatura; no rellenamos nada por invento."
        )
    else:
        partes.append(
            "Semáforo en verde para la vista previa: `materia`, `grupo`, `dia` y "
            f"`bloque` están mapeados con datos en las {filas_leidas} filas leídas. "
            "Eso permite revisar tu archivo, no todavía optimizar un plantel real."
        )

    disponibles = [columna for columna in mapeo if columna.estado == "disponible"]
    if disponibles:
        evidencia = ", ".join(
            f"{columna.destino} ← {columna.origen} ({cobertura.get(columna.destino, 0.0):.1f}%)"
            for columna in disponibles
        )
        partes.append("Esto es lo que realmente leímos: " + evidencia + ".")

    if any(c.destino == "cupo" and c.estado == "disponible" for c in mapeo):
        partes.append(
            "Cuidado con la semántica: `cupo` es el cupo autorizado por grupo (como "
            "CUPO=40 en UNAM FM), no matrícula de alumnos inscritos ni aforo del "
            "salón; no se copia a Group.enrollment ni a Room.capacity."
        )
    if any(c.destino == "profesor" and c.estado == "disponible" for c in mapeo):
        partes.append(
            "Privacidad: si la columna de docente trae nombres, la muestra los "
            "convierte en DOC-### deterministas; ningún nombre personal sale impreso."
        )

    # Brecha literal de puente_mexico: matrícula, sesiones/turno, aforo y
    # disponibilidad docente, sin añadir campos nuevos.
    brecha = puente_mexico._brecha()
    partes.append(
        "El conflicto de fondo está documentado en `puente_mexico` (10 ítems de "
        "brecha; cada CSV se analiza solo, nunca se mezclan planteles): "
        + " ".join(brecha[i] for i in (1, 3, 4, 6))
    )
    partes.append(
        "Conclusión honesta: aquí no se inventa día, salón, aforo, matrícula ni "
        "disponibilidad. Para que `optimizer.optimize()` trabaje con datos reales, "
        "un solo plantel debe entregar identificadores coherentes, matrícula real, "
        "aforo y equipamiento por aula de docencia y disponibilidad docente."
    )
    return "\n\n".join(partes)


def vista_previa_csv(
    path: str | Path, alias: dict[str, list[str]] | None = None
) -> VistaPreviaImportacion:
    """Lee un CSV por separado y devuelve su semáforo, cobertura y muestra sin PII."""
    origen = Path(path)
    try:
        texto = origen.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        texto = origen.read_text(encoding="latin-1")
    delimitador = detectar_delimitador(texto)

    try:
        reader = csv.DictReader(io.StringIO(texto), delimiter=delimitador)
        cabeceras = [str(cabecera or "").strip() for cabecera in (reader.fieldnames or [])]
        filas = [
            fila
            for fila in reader
            if any(str(valor or "").strip() for clave, valor in fila.items() if clave is not None)
        ]
    except csv.Error:
        cabeceras, filas = [], []

    mapeo = mapear_columnas(cabeceras, alias)
    columnas_origen = {
        columna.destino: columna.origen for columna in mapeo if columna.estado == "disponible"
    }
    filas_leidas = len(filas)

    cobertura: dict[str, float] = {}
    for destino in CAMPOS_DESTINO:
        cabecera = columnas_origen.get(destino)
        if cabecera is None or filas_leidas == 0:
            cobertura[destino] = 0.0
        else:
            no_vacias = sum(1 for fila in filas if str(fila.get(cabecera) or "").strip())
            cobertura[destino] = round(100.0 * no_vacias / filas_leidas, 1)

    faltantes_criticos = [
        campo
        for campo in CAMPOS_CRITICOS
        if campo not in columnas_origen or cobertura.get(campo, 0.0) == 0.0
    ]
    bloqueante = bool(faltantes_criticos)

    muestra: list[dict] = []
    for fila in filas:
        if len(muestra) >= _MAX_MUESTRA:
            break
        normalizada = {
            destino: _normalizar_valor(destino, fila.get(cabecera) or "")
            for destino, cabecera in columnas_origen.items()
        }
        if any(normalizada.values()):
            muestra.append(normalizada)

    return VistaPreviaImportacion(
        filas_leidas=filas_leidas,
        mapeo=mapeo,
        cobertura=cobertura,
        bloqueante=bloqueante,
        faltantes_criticos=faltantes_criticos,
        muestra=muestra,
        recomendacion=_recomendacion(filas_leidas, mapeo, cobertura, faltantes_criticos),
    )


def main() -> None:
    """CLI: ``python3 -m horarios_pareto.importador <archivo.csv>``."""
    parser = argparse.ArgumentParser(
        description="Vista previa y mapeo asistido de un CSV de horarios (sin optimizar)."
    )
    parser.add_argument("archivo", help="Ruta al CSV de un solo plantel")
    parser.add_argument("--json", action="store_true", help="Imprime la vista previa en JSON")
    args = parser.parse_args()

    vista = vista_previa_csv(args.archivo)
    if args.json:
        print(json.dumps(vista.to_dict(), ensure_ascii=False, indent=2))
        return

    semaforo = "ROJO (bloqueante)" if vista.bloqueante else "VERDE (vista previa OK)"
    print(f"Archivo: {args.archivo}")
    print(f"Semáforo: {semaforo} | filas leídas: {vista.filas_leidas}")
    print("\nCampo → origen → estado → cobertura")
    for columna in vista.mapeo:
        cobertura = vista.cobertura.get(columna.destino, 0.0)
        origen = columna.origen or "(sin columna)"
        print(
            f"  {columna.destino:<10} ← {origen:<22} "
            f"{columna.estado:<11} {cobertura:5.1f}%  {columna.nota}"
        )
    print("\nFaltantes críticos: " + (", ".join(vista.faltantes_criticos) or "ninguno"))
    print("\nMuestra (primeras 3 filas normalizadas, sin PII):")
    print(json.dumps(vista.muestra, ensure_ascii=False, indent=2))
    print("\nRecomendación:")
    print(vista.recomendacion)


if __name__ == "__main__":
    main()
