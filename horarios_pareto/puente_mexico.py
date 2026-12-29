"""Puente honesto entre fuentes públicas mexicanas y ``SchoolInstance``.

La historia es sencilla: México sí publica horarios, cupos y aforos, pero en
pedazos y en documentos de instituciones distintas. Este módulo analiza cada
archivo real de ``data/real/`` por separado, conserva su procedencia, ejecuta
la auditoría informativa donde el esquema encaja y declara sin inventar nada
qué falta para alimentar ``optimizer.optimize()`` con datos reales de un solo
plantel. No se construye ninguna ``SchoolInstance`` falsa.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from horarios_pareto import auditoria_real, ingesta_real

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REAL_DIR = PROJECT_ROOT / "data" / "real"
CAPACIDAD_MD = REAL_DIR / "fuentes_capacidad.md"
README_REAL = REAL_DIR / "README.md"
SALIDA_JSON = REAL_DIR / "puente_mexico.json"

FECHA_CONSULTA_CAPACIDAD = "2026-12-29"

VERIFICADO = "verificado"
NO_DISPONIBLE = "no_disponible_en_fuente"

# Catálogo estable de campos para poder agregar cobertura entre documentos sin
# mezclar sus filas ni sus instituciones. Un campo no listado como verificado en
# un documento se declara explícitamente no disponible en ese documento.
CAMPOS_CANONICOS: tuple[str, ...] = (
    "codigo_asignatura",
    "asignatura",
    "grupo",
    "dia",
    "bloque",
    "aula",
    "docente_anonimizado",
    "cupo_grupo_numerico",
    "cupo_grupo_indicador",
    "aforo_espacios",
    "matricula",
    "disponibilidad_docente",
    "equipamiento",
    "prerrequisitos",
    "turno",
)

# Evidencia textual que debe aparecer en la columna «Campos realmente presentes»
# de cada fila F* de data/real/fuentes_capacidad.md. Si el documento cambiara,
# el puente avisa en lugar de inventar cobertura.
_EVIDENCIA_MD: dict[str, dict[str, str]] = {
    "F2": {
        "codigo_asignatura": "Clave asig.",
        "asignatura": "nombre de asignatura",
        "grupo": "Grupo",
        "dia": "día y rango",
        "bloque": "día y rango",
        "aula": "Salón",
        "cupo_grupo_indicador": "¿Cupo? Si hay cupo",
    },
    "F3": {
        "asignatura": "Materia",
        "grupo": "GRUPO",
        "dia": "Lunes",
        "bloque": "rangos horarios",
        "aula": "Salón",
        "turno": "VESPERTINO",
    },
    "F4": {
        "grupo": "GRUPO",
        "dia": "LUNES",
        "bloque": "horas",
        "aula": "SALÓN",
    },
    "F5": {
        "aforo_espacios": "Aforo numérico",
        "equipamiento": "equipamiento",
    },
    "F6": {
        "aforo_espacios": "Aforo numérico por sala",
    },
    "F7": {
        "aforo_espacios": "Capacidad",
        "equipamiento": "equipo profesional de audio e iluminación",
    },
    "F8": {},  # Plantilla vacía: solo encabezados, sin valores de ningún plantel.
    "F9": {},  # Convención de códigos, sin catálogo de aulas ni capacidad.
    "F10": {},  # Normativa general de CTP, sin cupos numéricos por grupo.
}

# Notas específicas y verificables por documento, tomadas de fuentes_capacidad.md.
_NOTAS_MD: dict[str, tuple[str, ...]] = {
    "F2": (
        ("Posgrado de FI (Plan 4108, sello 9/1/26, 16 páginas): "
        "«¿Cupo? Si hay cupo» es un indicador booleano por color de renglón, "
        "no un número de lugares; muchos Salón son «COMÚN ACUERDO» o vacíos. "
        "La fuente publica nombres completos de profesores (PII): no se "
        "transcriben al repositorio, por lo que docente_anonimizado se marca "
        "como no_disponible_en_fuente."),
    ),
    "F3": (
        ("IPN CECyT 6, ciclo 2025_2 (93 páginas): columnas Lunes–Viernes con "
        "rangos horarios, Salón y grupo; publica nombres completos de profesores "
        "(PII) que no se transcriben. Los códigos L-* sugieren laboratorio, "
        "pero no se infiere equipamiento a partir del nombre."),
    ),
    "F4": (
        ("UNAM CCH Naucalpan, ciclo 2027-1: horarios por grupo con día, horas y "
        "salón de Estudios Técnicos Especializados; sin cupo, matrícula, "
        "docente ni equipamiento declarado."),
    ),
    "F5": (
        ("UNAM DGDC «renta de espacios»: 11 espacios de evento/renta con "
        "capacidades 63, 25, 232, 110, 60, 50, 40, 25, 25, 12 y 250 de pie, "
        "más metros cuadrados y equipamiento (AUDIO 5.1, pantallas, WI-FI, "
        "iluminación, aire acondicionado). No son aulas de docencia: no se "
        "trasladan a los salones de los horarios."),
    ),
    "F6": (
        ("UNAM Facultad de Ciencias «Auditorios y salas»: 8 espacios con aforo "
        "numérico (420, 190, 169, 87, 50 y 34×3; aforo total declarado 1033 "
        "personas) y ubicación. Son auditorios y salas de actividades "
        "académicas y culturales, no aulas de los grupos."),
    ),
    "F7": (
        ("IPN Dirección de Difusión Cultural «Nuestros Espacios»: capacidades "
        "864, 304, 48 y cupo de 20 a 30 personas, dimensión en m² y "
        "equipamiento de audio, iluminación y red inalámbrica. El horario "
        "publicado (9:00–15:00 y 16:00–19:00, Lun–Vie) es de atención de "
        "solicitudes, no disponibilidad docente."),
    ),
    "F8": (
        ("SEP DGB, Anexo RVOE 2025: plantilla oficial VACÍA con encabezados "
        "«Número de aula | Capacidad | Dimensiones (m2 totales) | Tipo de "
        "ventilación | Tipo de iluminación», tablas de laboratorios/talleres y "
        "reglas m2/1.35, m2/2.16 y m2/2.6. Documenta el esquema que un plantel "
        "podría llenar, no datos reales: filas=0 y ningún campo verificado."),
    ),
    "F9": (
        ("UNAM FI SSA «Ubicación Salones y Laboratorios»: convención de códigos "
        "de salón (NB103, B103), listado de Salas de Cómputo 1..4, edificios, "
        "auditorios y laboratorios por división. Sin capacidad, aforo, "
        "equipamiento por aula ni horarios: filas=0, ningún campo verificado."),
    ),
    "F10": (
        ("UNAM FI Coordinación de Administración Escolar, CTP intersemestral "
        "2027-1: regla de «cupo máximo autorizado por las divisiones académicas» "
        "y «cupo mínimo de 10 alumnos(as) registrados(as)». Normativa general "
        "de CTP, no cupos numéricos por grupo ordinario: filas=0."),
    ),
}


@dataclass
class FuenteReal:
    """Un documento mexicano verificado, analizado sin mezclarlo con otros."""

    institucion: str
    pais: str = field(default="México", kw_only=True)
    url: str
    documento: str
    fecha_consulta: str
    campos: dict[str, str]  # campo -> "verificado" | "no_disponible_en_fuente"
    filas: int
    archivo_local: str
    hallazgos: list[dict]
    nota: str

    def to_dict(self) -> dict:
        return {
            "institucion": self.institucion,
            "pais": self.pais,
            "url": self.url,
            "documento": self.documento,
            "fecha_consulta": self.fecha_consulta,
            "campos": dict(self.campos),
            "filas": self.filas,
            "archivo_local": self.archivo_local,
            "hallazgos": [dict(h) for h in self.hallazgos],
            "nota": self.nota,
        }


@dataclass
class PuenteMexicoResult:
    """Cobertura verificada, brecha concreta y mapeo honesto a SchoolInstance."""

    fuentes: list[FuenteReal]
    cobertura_agregada: dict[str, list[str]]
    brecha_para_school_instance: list[str]
    esquema_importacion: dict
    resumen: dict
    nota: str

    def to_dict(self) -> dict:
        return {
            "fuentes": [f.to_dict() for f in self.fuentes],
            "cobertura_agregada": {k: list(v) for k, v in self.cobertura_agregada.items()},
            "brecha_para_school_instance": list(self.brecha_para_school_instance),
            "esquema_importacion": self.esquema_importacion,
            "resumen": dict(self.resumen),
            "nota": self.nota,
        }


def _campos_con_verificados(verificados: dict[str, str]) -> dict[str, str]:
    """Declara todo el catálogo: lo observado como verificado y lo ausente."""
    desconocidos = set(verificados) - set(CAMPOS_CANONICOS)
    if desconocidos:
        raise ValueError(f"Campos fuera del catálogo canónico: {sorted(desconocidos)}")
    return {
        campo: VERIFICADO if campo in verificados else NO_DISPONIBLE
        for campo in CAMPOS_CANONICOS
    }


def _leer_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _fuente_unam_fi() -> tuple[FuenteReal, dict]:
    """Analiza el CSV real de UNAM FI y reutiliza ingesta_real + auditoria_real."""
    proc = ingesta_real.PROCEDENCIA_UNAM_FI
    ingesta = ingesta_real.cargar_csv_real(ingesta_real.DATASET_CSV, proc)
    auditoria = auditoria_real.auditar_registros(ingesta)
    guardado = json.loads(ingesta_real.DATASET_JSON.read_text(encoding="utf-8"))
    auditoria_guardada = json.loads(auditoria_real.AUDITORIA_JSON.read_text(encoding="utf-8"))

    coherente = (
        guardado["conteos"]["filas_leidas"] == ingesta.filas_leidas
        and guardado["conteos"]["filas_validas"] == ingesta.filas_validas
        and len(guardado["registros"]) == len(ingesta.registros)
        and auditoria_guardada["resumen"] == auditoria.to_dict()["resumen"]
        and auditoria_guardada["cobertura"] == auditoria.to_dict()["cobertura"]
    )
    hallazgos: list[dict] = [dict(h) for h in auditoria.to_dict()["hallazgos"]]
    hallazgos.append(
        {
            "tipo": "auditoria_informativa",
            "detalle": (
                f"{ingesta.filas_validas}/{ingesta.filas_leidas} filas válidas y "
                f"{len(ingesta.descartadas)} descartadas; "
                f"{auditoria.resumen['total']} hallazgos de simultaneidad de aula, "
                "docente anonimizado o grupo y de rango horario fuera de 07:00-22:00 "
                "(auditoría informativa sobre la fuente pública, no validación "
                "institucional ni fallo del optimizador)."
            ),
            "resumen": dict(auditoria.resumen),
        }
    )
    hallazgos.append(
        {
            "tipo": "verificacion_cruzada",
            "detalle": (
                "CSV, JSON de ingesta y JSON de auditoría coinciden al recalcularlos "
                if coherente
                else "AVISO: el CSV y los JSON guardados no coinciden al recalcularlos"
            ),
        }
    )
    hallazgos.append(
        {
            "tipo": "alcance_campos",
            "detalle": (
                "Verifica codigo_asignatura, asignatura, grupo, dia, bloque, aula y "
                "docente anonimizado a DOC-###. No publica cupo, matrícula, aforo, "
                "disponibilidad docente, equipamiento ni prerrequisitos."
            ),
        }
    )

    cobertura = auditoria.to_dict()["cobertura"]
    verificados = {campo: VERIFICADO for campo, estado in cobertura.items() if estado == VERIFICADO}
    verificados["codigo_asignatura"] = VERIFICADO
    fuente = FuenteReal(
        institucion=proc.institucion,
        pais="México",
        url=proc.fuente_url,
        documento=proc.documento,
        fecha_consulta=proc.fecha_consulta,
        campos=_campos_con_verificados(verificados),
        filas=ingesta.filas_leidas,
        archivo_local="data/real/unam_fi_2027_1.csv",
        hallazgos=hallazgos,
        nota=(
            "Fragmento real de 57 filas, semestre 2027-1, extraído de tablas HTML "
            "públicas (HTTP 200) y validado con ingesta_real.validar_registros y "
            "auditoria_real.auditar_registros. Los nombres de profesores de la "
            "fuente se anonimizan de forma determinista a DOC-### antes de "
            "guardarse; no hay datos de alumnos. " + proc.licencia_o_nota
        ),
    )
    return fuente, {
        "coherente": coherente,
        "filas_validas": ingesta.filas_validas,
        "auditoria_resumen": auditoria.to_dict()["resumen"],
        "primera_fila": {
            campo: getattr(ingesta.registros[0], campo)
            for campo in ingesta_real.COLUMNAS_CSV
        },
    }


def _fuente_unam_fm() -> tuple[FuenteReal, dict]:
    """Analiza el CSV real de cupos de UNAM FM sin forzar el parser de horarios."""
    filas = _leer_csv(REAL_DIR / "unam_fm_cupo_grupos_2017.csv")
    guardado = json.loads((REAL_DIR / "unam_fm_cupo_grupos_2017.json").read_text(encoding="utf-8"))
    proc = guardado["Procedencia"]
    if not filas:
        raise ValueError("El fragmento real de UNAM FM está vacío")

    cupos = [int(f["cupo"]) for f in filas]
    bloques = sorted({f["bloque"] for f in filas}, key=int)
    fechas = sorted({f["fecha_documento"] for f in filas})
    grupos = {f["grupo"] for f in filas}
    asignaturas = {f["clave_asignatura"] for f in filas}
    coherente = (
        len(filas) == guardado["conteos"]["filas"] == len(guardado["registros"])
        and guardado["conteos"]["cupo_min"] == min(cupos)
        and guardado["conteos"]["cupo_max"] == max(cupos)
        and all(
            all(fila[campo] == proc[campo] for campo in proc)
            for fila in filas
        )
    )

    hallazgos = [
        {
            "tipo": "auditoria_no_aplicable",
            "detalle": (
                "No se ejecuta ingesta_real.validar_registros ni "
                "auditoria_real.auditar_registros porque el esquema no encaja: "
                "este CSV no tiene columna 'dia' de la semana (solo BLOQUE HORARIO "
                "numérico 1..11 con rango '7-9', que no es 'B0'..'B8' ni "
                "'HH:MM-HH:MM'), ni 'aula', ni 'docente'. Forzar el parser "
                "inventaría día y salón; por eso solo se verifican los campos "
                "realmente presentes y la semántica del cupo."
            ),
        },
        {
            "tipo": "semantica_cupo",
            "detalle": (
                f"CUPO = {min(cupos)} en las {len(filas)} filas del fragmento "
                f"(bloques {', '.join(bloques)}, fechas {', '.join(fechas)}, "
                f"{len(grupos)} grupos y {len(asignaturas)} claves de asignatura). "
                "Es cupo autorizado por grupo, NO matrícula observada ni aforo "
                "físico de aula; no se infiere matrícula ni día de la semana."
            ),
        },
        {
            "tipo": "verificacion_cruzada",
            "detalle": (
                "CSV y JSON de capacidad coinciden al recalcularlos"
                if coherente
                else "AVISO: el CSV y el JSON guardados no coinciden al recalcularlos"
            ),
        },
    ]
    fuente = FuenteReal(
        institucion=proc["institucion"],
        pais="México",
        url=proc["fuente_url"],
        documento=proc["documento"],
        fecha_consulta=proc["fecha_consulta"],
        campos=_campos_con_verificados(
            {
                "bloque": VERIFICADO,
                "grupo": VERIFICADO,
                "codigo_asignatura": VERIFICADO,
                "asignatura": VERIFICADO,
                "cupo_grupo_numerico": VERIFICADO,
            }
        ),
        filas=len(filas),
        archivo_local="data/real/unam_fm_cupo_grupos_2017.csv",
        hallazgos=hallazgos,
        nota=(
            "Corresponde a F1 en data/real/fuentes_capacidad.md. Fragmento literal "
            "de 60 filas de un PDF de 2017 (HTTP 200): no se normaliza el rango "
            "horario ni se infiere día, salón o docente. Sin PII: solo códigos de "
            "bloque, grupo, clave, asignatura, cupo y fecha del documento. "
            + proc["licencia_o_nota"]
        ),
    )
    return fuente, {
        "coherente": coherente,
        "cupo_min": min(cupos),
        "cupo_max": max(cupos),
        "primera_fila": {
            campo: filas[0][campo]
            for campo in (
                "bloque",
                "rango_horario",
                "grupo",
                "clave_asignatura",
                "asignatura",
                "cupo",
                "fecha_documento",
            )
        },
    }


def _dividir_celdas_md(linea: str) -> list[str]:
    """Divide una fila de tabla Markdown respetando '|' dentro de comillas invertidas."""
    cuerpo = linea.strip()
    if not (cuerpo.startswith("|") and cuerpo.endswith("|")):
        return []
    celdas: list[str] = []
    actual: list[str] = []
    en_code = False
    for char in cuerpo[1:-1]:
        if char == "`":
            en_code = not en_code
            actual.append(char)
        elif char == "|" and not en_code:
            celdas.append("".join(actual).strip())
            actual = []
        else:
            actual.append(char)
    celdas.append("".join(actual).strip())
    return celdas


def _parsear_tabla_capacidad(texto: str) -> dict[str, dict[str, str]]:
    """Extrae las filas F1..F10 de la tabla 1 de fuentes_capacidad.md."""
    filas: dict[str, dict[str, str]] = {}
    for linea in texto.splitlines():
        celdas = _dividir_celdas_md(linea)
        if len(celdas) != 6:
            continue
        fid, url, http, institucion_doc, presentes, ausentes = celdas
        if not re.fullmatch(r"F(10|[1-9])", fid):
            continue
        institucion, separador, documento = institucion_doc.partition(" — ")
        if not separador:
            raise ValueError(f"No se pudo separar institución y documento en {fid}")
        filas[fid] = {
            "url": url.strip("`"),
            "http": http,
            "institucion": institucion.strip(),
            "documento": documento.strip(),
            "presentes": presentes,
            "ausentes": ausentes,
        }
    return filas


def _fuentes_fuentes_capacidad() -> tuple[list[FuenteReal], dict]:
    """Convierte cada entrada documentada en fuentes separadas (F2..F10).

    F1 se omite aquí a propósito: es el mismo PDF que el fragmento
    ``unam_fm_cupo_grupos_2017.csv`` y ya se analiza por separado arriba,
    evitando contar dos veces la misma fuente.
    """
    texto = CAPACIDAD_MD.read_text(encoding="utf-8")
    tabla = _parsear_tabla_capacidad(texto)
    if set(tabla) != {f"F{i}" for i in range(1, 11)}:
        raise ValueError(f"Se esperaban las fuentes F1..F10, se hallaron {sorted(tabla)}")
    if any(fila["http"] != "200" for fila in tabla.values()):
        raise ValueError("La tabla de fuentes verificadas debe registrar HTTP 200")

    # Fuentes intentadas sin éxito, para reportar la brecha con evidencia.
    no_verificables: list[dict[str, str]] = []
    for linea in texto.splitlines():
        celdas = _dividir_celdas_md(linea)
        if len(celdas) == 3 and celdas[0].startswith("`http") and celdas[1].isdigit():
            url = re.match(r"`([^`]+)`", celdas[0])
            if url:
                no_verificables.append({"url": url.group(1), "http": celdas[1]})

    fuentes: list[FuenteReal] = []
    for fid in (f"F{i}" for i in range(2, 11)):
        fila = tabla[fid]
        verificados: dict[str, str] = {}
        for campo, evidencia in _EVIDENCIA_MD[fid].items():
            if evidencia not in fila["presentes"]:
                raise ValueError(f"{fid}: falta la evidencia '{evidencia}' en fuentes_capacidad.md")
            verificados[campo] = VERIFICADO

        notas = list(_NOTAS_MD[fid])
        hallazgos = [
            {
                "tipo": "campos_observados",
                "id_fuente": fid,
                "http": fila["http"],
                "detalle": notas[0],
            },
            {
                "tipo": "limite_y_ausencias",
                "detalle": (
                    "Campos ausentes o limitación declarados en la ficha: "
                    + fila["ausentes"].replace("**", "").replace("`", "")
                ),
            },
        ]
        if not verificados:
            hallazgos.append(
                {
                    "tipo": "sin_filas_de_datos",
                    "detalle": (
                        "filas=0: este documento no aporta registros numéricos "
                        "ni tabla transcrita al repositorio; solo se documenta su "
                        "contenido/plantilla en fuentes_capacidad.md, por lo que "
                        "no se ejecuta ninguna auditoría de traslapes."
                    ),
                }
            )
        else:
            hallazgos.append(
                {
                    "tipo": "auditoria_no_aplicable",
                    "detalle": (
                        "No se ejecuta auditoria_real.auditar_registros: el "
                        "documento no fue transcrito a filas normalizadas "
                        "codigo,asignatura,grupo,dia,bloque,aula,docente en "
                        "data/real/, y forzar ese esquema inventaría valores "
                        "(por ejemplo docente_anonimizado o día). Solo se "
                        "declaran los campos observados en la ficha verificada."
                    ),
                }
            )

        fuentes.append(
            FuenteReal(
                institucion=fila["institucion"],
                pais="México",
                url=fila["url"],
                documento=fila["documento"],
                fecha_consulta=FECHA_CONSULTA_CAPACIDAD,
                campos=_campos_con_verificados(verificados),
                filas=0,
                archivo_local="data/real/fuentes_capacidad.md",
                hallazgos=hallazgos,
                nota=(
                    f"Entrada {fid} de data/real/fuentes_capacidad.md (HTTP "
                    f"{fila['http']}, consultada el {FECHA_CONSULTA_CAPACIDAD}). "
                    "filas=0 indica que no se transcribieron filas de este "
                    "documento al repositorio; los valores citados en hallazgos "
                    "se leen literalmente de la ficha verificada. Cada documento "
                    "se analiza por separado: sus campos no se combinan con los "
                    "de otros planteles."
                ),
            )
        )
    return fuentes, {"tabla": tabla, "no_verificables": no_verificables}


def _cobertura_agregada(fuentes: list[FuenteReal]) -> dict[str, list[str]]:
    """Campo -> instituciones que lo verifican; lista vacía = nadie lo verifica."""
    cobertura: dict[str, list[str]] = {}
    for campo in CAMPOS_CANONICOS:
        instituciones = sorted(
            {f.institucion for f in fuentes if f.campos.get(campo) == VERIFICADO}
        )
        cobertura[campo] = instituciones
    return cobertura


def _brecha() -> list[str]:
    """Lo concreto que falta para optimize() con datos reales de un solo plantel."""
    return [
        ("Un solo plantel con identificadores coherentes: las fuentes verificadas "
        "pertenecen a dependencias distintas (UNAM FM, UNAM FI, IPN CECyT 6, "
        "UNAM CCH Naucalpan, UNAM DGDC, UNAM FCiencias, IPN Difusión Cultural, "
        "SEP DGB) y sus filas nunca se mezclan como si fueran el mismo plantel."),
        ("Group.enrollment (matrícula real por grupo = alumnos inscritos): ninguna "
        "fuente pública verificada la publica. CUPO=40 de UNAM FM es cupo "
        "autorizado, NO matrícula observada, y no se infiere uno del otro."),
        ("Group.min_enrollment (mínimo real por grupo): la regla de 10 alumnos de "
        "F10 aplica al CTP intersemestral de UNAM FI, no a grupos ordinarios ni "
        "a UNAM FM."),
        ("Group.sessions / Meeting(day, block, duration) y turno: el PDF de UNAM "
        "FM da solo BLOQUE HORARIO numérico (1..11) con rango '7-9' y sin día "
        "de la semana; las fuentes con día y salón pertenecen a otros planteles."),
        ("Room.capacity (aforo por aula de docencia del mismo plantel): F5, F6 y "
        "F7 documentan auditorios y salas de eventos/renta, no aulas de los "
        "horarios; no se trasladan a esos salones ni se copia CUPO=40 como "
        "capacidad de aula."),
        ("Room.equipment y Room.accessible por aula de docencia: F5 y F7 solo "
        "describen espacios culturales/de renta; F8 (SEP DGB) es una plantilla "
        "vacía con los encabezados oficiales, sin valores de ningún plantel."),
        ("Professor.unavailable, preferred, avoided, max_blocks_day, "
        "max_blocks_week, home_building y seniority: no hay declaración pública "
        "de disponibilidad docente (las fichas de CONALEP dieron HTTP 403/404); "
        "no se deriva unavailable de horarios ya asignados."),
        ("Professor.id sin PII para las fuentes con día y salón: F2 y F3 publican "
        "nombres completos de profesores que no se transcriben al repositorio; "
        "habría que anonimizarlos a DOC-### con autorización institucional "
        "antes de cualquier mapeo."),
        ("Course.semester, area, is_elective, prerequisites, requires_lab y "
        "equipment: no declarados de forma verificable para los grupos de un "
        "mismo plantel (no se infieren del nombre de la asignatura ni de un "
        "código de salón)."),
        ("Student (needs_accessible, works), SchoolEvent, HistoricalRecord y "
        "baseline (Schedule): sin datos públicos verificables y sin PII; "
        "Group.student_ids debe permanecer vacío ()."),
    ]


def _esquema_importacion(fila_fi: dict) -> dict:
    """Campo de SchoolInstance -> origen requerido -> estado + fila real de ejemplo."""
    disponible = "disponible_en_algunos_documentos"
    falta = "falta"
    campos = {
        "Room.id": {
            "origen_requerido": "Código de salón/aula en horarios de un único plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv", "F2", "F3", "F4"],
            "ejemplo_real": fila_fi["aula"],
        },
        "Room.name": {
            "origen_requerido": "Nombre o clave pública del aula/salón del mismo plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv", "F3", "F4"],
            "ejemplo_real": fila_fi["aula"],
        },
        "Room.capacity": {
            "origen_requerido": "Aforo por aula de docencia del mismo plantel",
            "estado": falta,
            "fuentes": [],
            "observacion": "F5/F6/F7 son auditorios y salas de eventos, no aulas de docencia; CUPO no es aforo.",
        },
        "Room.equipment": {
            "origen_requerido": "Equipamiento declarado por aula de docencia (esquema F8 lleno)",
            "estado": falta,
            "fuentes": [],
            "observacion": "F5/F7 solo documentan espacios culturales; F8 es una plantilla vacía.",
        },
        "Room.accessible": {
            "origen_requerido": "Accesibilidad declarada por aula de docencia",
            "estado": falta,
            "fuentes": [],
        },
        "Room.building": {
            "origen_requerido": "Edificio del aula en catálogo del plantel (F9 da convención de códigos)",
            "estado": falta,
            "fuentes": [],
        },
        "Room.turno": {
            "origen_requerido": "Turno asignado al aula por la dependencia",
            "estado": falta,
            "fuentes": [],
            "observacion": "F3 declara VESPERTINO para su propio plantel, no para UNAM FI.",
        },
        "Course.id": {
            "origen_requerido": "Clave de asignatura del plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv", "data/real/unam_fm_cupo_grupos_2017.csv"],
            "ejemplo_real": fila_fi["codigo"],
        },
        "Course.name": {
            "origen_requerido": "Nombre de asignatura publicado por el plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv", "data/real/unam_fm_cupo_grupos_2017.csv"],
            "ejemplo_real": fila_fi["asignatura"],
        },
        "Course.semester": {
            "origen_requerido": "Semestre o plan de estudios por asignatura",
            "estado": falta,
            "fuentes": [],
        },
        "Course.area": {
            "origen_requerido": "Área académica declarada por el plantel",
            "estado": falta,
            "fuentes": [],
        },
        "Course.is_elective": {
            "origen_requerido": "Carácter obligatorio/optativo declarado",
            "estado": falta,
            "fuentes": [],
        },
        "Course.prerequisites": {
            "origen_requerido": "Seriación oficial de asignaturas",
            "estado": falta,
            "fuentes": [],
        },
        "Course.requires_lab": {
            "origen_requerido": "Requerimiento de laboratorio declarado (no inferir del nombre)",
            "estado": falta,
            "fuentes": [],
        },
        "Course.equipment": {
            "origen_requerido": "Equipamiento requerido por asignatura",
            "estado": falta,
            "fuentes": [],
        },
        "Group.id": {
            "origen_requerido": "Clave única <curso>-<grupo> dentro de un plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv", "data/real/unam_fm_cupo_grupos_2017.csv"],
            "ejemplo_real": f"{fila_fi['codigo']}-{fila_fi['grupo']}",
        },
        "Group.course_id": {
            "origen_requerido": "Clave de asignatura del mismo plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv"],
            "ejemplo_real": fila_fi["codigo"],
        },
        "Group.turno": {
            "origen_requerido": "Turno del grupo declarado por el plantel",
            "estado": falta,
            "fuentes": [],
        },
        "Group.professor_id": {
            "origen_requerido": "Profesor anonimizado DOC-### en horarios del plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv"],
            "ejemplo_real": fila_fi["docente"],
        },
        "Group.enrollment": {
            "origen_requerido": "Matrícula real (alumnos inscritos) por grupo",
            "estado": falta,
            "fuentes": [],
            "observacion": "Nunca usar CUPO=40 de UNAM FM como matrícula.",
        },
        "Group.min_enrollment": {
            "origen_requerido": "Matrícula mínima real por grupo",
            "estado": falta,
            "fuentes": [],
        },
        "Group.student_ids": {
            "origen_requerido": "Prohibido: () para evitar PII de alumnos",
            "estado": falta,
            "fuentes": [],
        },
        "Group.sessions": {
            "origen_requerido": "Sesiones (day, block) con día de la semana en un mismo plantel",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv"],
            "ejemplo_real": {"dia": fila_fi["dia"], "bloque": fila_fi["bloque"]},
            "observacion": "Únicamente para el plantel de UNAM FI; UNAM FM no publica día.",
        },
        "Professor.id": {
            "origen_requerido": "Seudónimo determinista DOC-### (sin nombre real)",
            "estado": disponible,
            "fuentes": ["data/real/unam_fi_2027_1.csv"],
            "ejemplo_real": fila_fi["docente"],
        },
        "Professor.name": {
            "origen_requerido": "No almacenar nombre real; usar DOC-### o cadena vacía",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.department": {
            "origen_requerido": "Departamento/academia declarada por el plantel",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.unavailable": {
            "origen_requerido": "Declaración explícita de disponibilidad/indisponibilidad docente",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.preferred": {
            "origen_requerido": "Preferencias horarias declaradas por docente",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.avoided": {
            "origen_requerido": "Bloques evitados declarados por docente",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.max_blocks_day": {
            "origen_requerido": "Carga máxima diaria declarada por la dependencia",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.max_blocks_week": {
            "origen_requerido": "Carga máxima semanal declarada por la dependencia",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.home_building": {
            "origen_requerido": "Edificio de adscripción declarado",
            "estado": falta,
            "fuentes": [],
        },
        "Professor.seniority": {
            "origen_requerido": "Antigüedad declarada (sin PII)",
            "estado": falta,
            "fuentes": [],
        },
        "Student": {
            "origen_requerido": "Necesidades de accesibilidad/turno/empleo sin PII",
            "estado": falta,
            "fuentes": [],
        },
        "SchoolEvent": {
            "origen_requerido": "Calendario de eventos institucionales del plantel",
            "estado": falta,
            "fuentes": [],
        },
        "HistoricalRecord": {
            "origen_requerido": "Series históricas de oferta y matrícula por grupo",
            "estado": falta,
            "fuentes": [],
        },
        "baseline": {
            "origen_requerido": "Horario vigente completo de un solo plantel como línea base",
            "estado": falta,
            "fuentes": [],
            "observacion": "El fragmento de 57 filas de UNAM FI es parcial, no un horario completo.",
        },
    }
    campos["ejemplo_fila_real"] = {
        "archivo_local": "data/real/unam_fi_2027_1.csv",
        "institucion": ingesta_real.PROCEDENCIA_UNAM_FI.institucion,
        "fila_cruda_sin_pii": dict(fila_fi),
        "mapeo_ilustrativo": {
            "Course.id": fila_fi["codigo"],
            "Course.name": fila_fi["asignatura"],
            "Group.id": f"{fila_fi['codigo']}-{fila_fi['grupo']}",
            "Group.professor_id": fila_fi["docente"],
            "Room.id": fila_fi["aula"],
            "dia": fila_fi["dia"],
            "bloque": fila_fi["bloque"],
        },
        "no_se_llena_sin_fuente": [
            "Room.capacity",
            "Room.equipment",
            "Group.enrollment",
            "Professor.unavailable",
        ],
        "advertencia": (
            "Ejemplo de mapeo de una fila real, NO de una SchoolInstance válida: "
            "faltan aforo, matrícula y disponibilidad docente del mismo plantel."
        ),
    }
    return campos


NOTA_PUENTE = (
    "México sí publica horarios, cupos y aforos, pero en pedazos y en documentos "
    "distintos. Aquí está lo que se verificó, de qué institución y qué falta: "
    "cada documento de data/real/ se analiza por separado, se conserva su "
    "procedencia y se declaran los campos ausentes en lugar de rellenarlos. "
    "La única auditoría de traslapes se ejecuta sobre el CSV de UNAM FI, donde "
    "el esquema encaja; en UNAM FM (sin día ni salón) y en las fichas de "
    "capacidad se explica por qué no se fuerza el parser. Nunca se mezclan "
    "filas de dependencias distintas como si fueran un mismo plantel y nunca "
    "se infiere matrícula de un cupo (CUPO=40 es cupo autorizado, no inscritos). "
    "No se construye una SchoolInstance falsa: la instancia que ejecuta "
    "optimizer.optimize() sigue siendo 100 % sintética hasta que un solo "
    "plantel entregue matrícula, aforo por aula de docencia, equipamiento y "
    "disponibilidad docente con identificadores coherentes."
)


def construir_puente() -> PuenteMexicoResult:
    """Lee data/real/, analiza cada fuente por separado y devuelve el puente."""
    fuente_fi, ctx_fi = _fuente_unam_fi()
    fuente_fm, ctx_fm = _fuente_unam_fm()
    fuentes_md, ctx_md = _fuentes_fuentes_capacidad()
    fuentes = [fuente_fi, fuente_fm, *fuentes_md]

    cobertura = _cobertura_agregada(fuentes)
    brecha = _brecha()
    esquema = _esquema_importacion(ctx_fi["primera_fila"])
    archivos = sorted(p.name for p in REAL_DIR.iterdir() if p.is_file())
    campos_sin_verificacion = [campo for campo, inst in cobertura.items() if not inst]

    resumen = {
        "fuentes": len(fuentes),
        "instituciones_distintas": len({f.institucion for f in fuentes}),
        "archivos_locales_analizados": archivos,
        "filas_fragmentos_tabulares": fuente_fi.filas + fuente_fm.filas,
        "hallazgos_totales": sum(len(f.hallazgos) for f in fuentes),
        "auditoria_unam_fi": ctx_fi["auditoria_resumen"],
        "coherencia_csv_json": {
            "unam_fi_2027_1": ctx_fi["coherente"],
            "unam_fm_cupo_grupos_2017": ctx_fm["coherente"],
        },
        "campos_verificados_por_al_menos_una_fuente": [
            campo for campo, inst in cobertura.items() if inst
        ],
        "campos_sin_verificacion": campos_sin_verificacion,
        "brecha_items": len(brecha),
        "intentos_no_verificables": ctx_md["no_verificables"],
        "school_instance_construida": False,
        "lectura_adicional": "data/real/README.md" if README_REAL.is_file() else None,
    }
    return PuenteMexicoResult(
        fuentes=fuentes,
        cobertura_agregada=cobertura,
        brecha_para_school_instance=brecha,
        esquema_importacion=esquema,
        resumen=resumen,
        nota=NOTA_PUENTE,
    )


def main() -> None:
    """Escribe el puente completo en data/real/puente_mexico.json."""
    resultado = construir_puente()
    SALIDA_JSON.parent.mkdir(parents=True, exist_ok=True)
    SALIDA_JSON.write_text(
        json.dumps(resultado.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Puente real México: {resultado.resumen['fuentes']} fuentes de "
        f"{resultado.resumen['instituciones_distintas']} instituciones | "
        f"{resultado.resumen['filas_fragmentos_tabulares']} filas de fragmentos | "
        f"{resultado.resumen['brecha_items']} brechas declaradas | "
        f"JSON: {SALIDA_JSON}"
    )


if __name__ == "__main__":
    main()
