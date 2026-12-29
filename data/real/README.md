# Ingesta de datos reales públicos (`data/real`)

Este directorio contiene un **fragmento real verificado** de horarios públicos
universitarios mexicanos, normalizado y sin PII, para complementar la instancia
100 % sintética del proyecto con una demostración reproducible de ingesta.

## Fuente verificada

- **Institución:** Universidad Nacional Autónoma de México (UNAM), Facultad de
  Ingeniería — Secretaría de Servicios Académicos (SSA).
- **Documento:** Horarios de asignaturas, semestre **2027-1**. Cada fragmento
  lleva el sello público `Horario Actualizado: 20:00:02 11-12-2026`.
- **Fecha de consulta:** 2026-12-28.
- **Verificación:** todas las URLs fueron consultadas con `web_fetch` en esta
  sesión y devolvieron **HTTP 200**; el portal carga los horarios mediante
  fragmentos HTML estáticos por clave de asignatura (sin CSV/JSON oficial),
  por lo que se extrajeron las tablas HTML de tres claves y el índice JS de
  nombres de asignatura:

| URL exacta | Estado | Contenido |
|---|---|---|
| `https://www.ssa.ingenieria.unam.mx/horarios.html` | 200 | Portal de consulta; indica semestre 2027-1 y la ruta `cj/tmp/programacion_horarios/<clave>.html` |
| `https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/listaAsignatura.js` | 200 | Índice `asignatura[clave] = nombre` |
| `https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1433.html` | 200 | Tabla HTML de `1433` — ANÁLISIS NUMÉRICO |
| `https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/1644.html` | 200 | Tablas HTML de `1644` — BASES DE DATOS y `6644` — LAB. BASES DE DATOS |
| `https://www.ssa.ingenieria.unam.mx/cj/tmp/programacion_horarios/406.html` | 200 | Tabla HTML de `406` — INTELIGENCIA ARTIFICIAL |

## Archivos

- `unam_fi_2027_1.csv`: 57 filas reales con columnas
  `codigo,asignatura,grupo,dia,bloque,aula,docente`.
- `unam_fi_2027_1.json`: mismo fragmento con `Procedencia`, `conteos`,
  `registros` y `descartadas`, generado por
  `python3 -m horarios_pareto.ingesta_real`.

## Normalización aplicada

- Los días compuestos de la tabla (`Lun, Mie, Vie`) se expanden a una fila por
  día; `Mie` se normaliza a `Mié` (canonical `domain.DAYS`).
- Los sábados (`Sab`, 3 sesiones en los fragmentos consultados) se descartan
  porque el validador acepta únicamente `Lun`–`Vie`.
- Los rangos `HH:MM a HH:MM` de la fuente se normalizan a `HH:MM-HH:MM`.
- Se conservan códigos de aula públicos como `J205`, `T101` y `EXTR`
  (sede externa, según nota oficial de la fuente).

## Privacidad (sin PII)

- La fuente pública lista nombres completos de profesores en la columna
  `Profesor`. **Ningún nombre real se guarda en este repositorio**: cada
  docente recibe un seudónimo determinista `DOC-###` (hash del nombre en
  memoria), estable entre asignaturas y corridas.
- No se incluyen nombres, matrículas ni datos personales de alumnos. El
  validador `validar_registros` rechaza además correos, números de 8–12 dígitos,
  CURP y posibles nombres personales en campos que no sean docente.
- Los textos de descarte no incluyen valores de campos con posible PII.

## Licencia y uso

La página institucional es de consulta académica pública y **no declara una
licencia de reutilización de datos**. Este fragmento pequeño (57 filas) se
incluye únicamente con atribución explícita para demostrar el camino de
ingesta real en el portafolio, sin fines comerciales. Las Divisiones Académicas
pueden modificar los grupos en cualquier momento; para cualquier uso posterior
debe verificarse la fuente original.

## Formato de importación para otras fuentes

Para incorporar otra institución, prepare un CSV UTF-8 con encabezado exacto:

```csv
codigo,asignatura,grupo,dia,bloque,aula,docente
1433,ANALISIS NUMERICO,1,Lun,07:00-09:00,J205,DOC-001
```

`dia` debe estar en `Lun, Mar, Mié, Jue, Vie`; `bloque` en `B0`..`B8` o un
rango `HH:MM-HH:MM`; `codigo`, `asignatura`, `grupo` y `aula` no pueden estar
vacíos; `docente` es opcional y cualquier nombre real se anonimiza a `DOC-###`.
Luego:

```python
from horarios_pareto.ingesta_real import (
    Procedencia, cargar_csv_real, exportar_json,
)

proc = Procedencia(
    fuente_url="https://...",
    institucion="...",
    documento="...",
    fecha_consulta="2026-12-28",
    licencia_o_nota="...",
)
resultado = cargar_csv_real("ruta/al/archivo.csv", proc)
exportar_json(resultado, "data/real/nuevo.json")
```
