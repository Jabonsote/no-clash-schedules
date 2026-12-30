# Exportación útil: del solver a las manos de quienes operan

> **Un solver no termina en un JSON: termina en el CSV que abre la coordinadora, el
> calendario que importa al celular y el reporte que firma la dirección.**

Un horario factible con 0 violaciones H01–H30 es un resultado matemático; todavía no
es una entrega. La coordinadora necesita filtros y columnas legibles, el personal necesita
ver sus bloques en el teléfono, y quien autoriza el cambio necesita un documento que
explique qué se generó, cuánto carga cada actor y qué se movió respecto al horario anterior.
`horarios_pareto/exportacion.py` convierte un `Schedule` ya resuelto en esos cuatro
artefactos, sin red, sin dependencias nuevas y sin inventar datos.

## Uso exacto desde el kit

El kit declarativo resuelve cualquier dominio (preparatoria, guardias hospitalarias,
exámenes) y, con `--exportar-dir`, entrega los cuatro archivos en una sola corrida:

```bash
# Guardias hospitalarias (plantilla sintética de dos sedes)
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json \
  --exportar-dir data/exportacion-hospital --time-limit 6 --seed 42

# Exámenes por aula
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/examenes_aulas.json \
  --exportar-dir data/exportacion-examenes --time-limit 6 --seed 42
```

Además del JSON de siempre (`<config>-horario.json`, o la ruta de `--out`), se crea la
carpeta indicada si no existe y se escriben `horario_por_recurso.csv`,
`carga_por_actor.csv`, `horario.ics` y `reporte.html`. Sin `--exportar-dir` el
comportamiento y la API `ejecutar()` no cambian.

Desde Python, con la instancia y el horario ya resueltos:

```python
from horarios_pareto.exportacion import exportar_salidas

archivos = exportar_salidas(
    schedule, instance, "data/exportacion-hospital",
    titulo="Guardias hospitalarias · Dos sedes",
    perfil="hospital",          # etiqueta del perfil aplicado; "" = reglas base
    diff=resultado_modo_sombra.diff,  # opcional, lista de dicts
)
# {"horario_por_recurso.csv": "...", "carga_por_actor.csv": "...",
#  "horario.ics": "...", "reporte.html": "..."}
```

## Los cuatro archivos

| Archivo | Para quién | Qué contiene |
|---|---|---|
| `horario_por_recurso.csv` | Coordinación y operación diaria | Una fila por sesión, ordenada por **recurso → día → bloque**, con columnas `Recurso, Sede, Día, Bloque, Hora, Tarea/Asignatura, Grupo, Actor, Participantes, Turno`. `Bloque` usa `B0`…`B8` y `Hora` combina el inicio del bloque con el fin del último bloque de la sesión (las sesiones de laboratorio duran 2 bloques). `Participantes` es la matrícula/participantes declarados del grupo, no una estimación. |
| `carga_por_actor.csv` | Revisión de sobrecarga y traslados | Una fila por actor con `Actor, Departamento/Área, Lun, Mar, Mié, Jue, Vie, Total semanal, Sedes, Cambios de sede, Detalle de sedes`. Los bloques cuentan la duración real de cada sesión. `Sedes` es el número de sedes distintas; `Cambios de sede` cuenta los cambios de edificio entre bloques **contiguos** ocupados por el mismo actor en un mismo día (regla H13). |
| `horario.ics` | Calendario del celular o cliente de correo | iCalendar RFC 5545: `BEGIN:VCALENDAR`, `VERSION:2.0`, `PRODID`, `CALSCALE:GREGORIAN`, un `VEVENT` por sesión con `UID`, `DTSTAMP`, `DTSTART`/`DTEND`, `SUMMARY`, `LOCATION` y `DESCRIPTION` (actor, grupo, participantes, turno, bloque, perfil e instancia). Saltos de línea CRLF, plegado a 75 octetos y escapado de `,`, `;`, `\` y saltos de línea. |
| `reporte.html` | Dirección y revisión firmada | Página única autocontenida y responsive, sin CDN, `fetch` ni `<script>`. Sigue el hilo **gancho → qué se generó → KPIs → asignaciones → diff (si se pasa) → nota honesta**. Los KPIs (sesiones, recursos, actores, violaciones H01–H30 y perfil) se calculan sobre la solución entregada; todo texto dinámico pasa por `html.escape`. |

### Seguridad de los CSV

Las celdas que empiezan por `=`, `+`, `-` o `@` se prefijan con una comilla simple
(`'`) para evitar **inyección de fórmulas** al abrir el archivo en Excel o Sheets.
Los números negativos legítimos (`-5`, `-2.5`) se conservan sin el prefijo. El CSV se
escribe en UTF-8 sin BOM y con salto de línea `\n`, de modo que es directamente
parseable por `csv.DictReader` y por herramientas de análisis.

### La tabla de `diff`

`diff` es opcional. Acepta las entradas producidas por `horarios_pareto/modo_sombra.py`
(`session_id`, `antes`, `despues`, con `dia`, `bloque`, `hora`, `aula`, `docente`) y
también diccionarios genéricos de cambios. Si hay `antes`/`despues`, se muestra una
tabla de movimientos; si no, una tabla de claves y valores. El kit **no inventa un
horario anterior**: cuando no se pasa `diff`, la sección sencillamente no aparece.

## Storytelling del reporte

1. **Gancho:** «un solver no termina en un JSON…»: el horario solo existe cuando alguien
   puede usarlo.
2. **Qué se generó:** nombre e id de la instancia, estrategia y perfil declarado, y la
   relación entre los cuatro archivos y sus destinatarios.
3. **KPIs:** sesiones, recursos utilizados, actores con carga, violaciones reales del
   validador H01–H30 y perfil. Sin cifras inventadas: si la solución no fuera válida,
   el reporte mostraría las violaciones reales.
4. **Asignaciones:** tabla completa de sesiones, con desplazamiento horizontal en pantallas
   estrechas.
5. **Cambios:** tabla de `diff` únicamente si se proporcionó, para revisar movimientos
   antes de publicar.
6. **Nota honesta:** datos sintéticos, sin PII, semana de referencia del `.ics`.

## Límites honestos

- **Datos sintéticos:** las plantillas del kit y los datos de demostración son
  reproducibles (`seed=42`), sin nombres reales de personas ni instituciones.
- **Semana genérica en `.ics`:** `DTSTART`/`DTEND` se anclan al lunes **2026-01-05**
  y a los `block_times` de la instancia. Es una referencia para importar y revisar la
  estructura semanal, **no** un calendario de fechas reales de clases, exámenes o
  guardias; tampoco incluye `RRULE` de repetición ni zonas horarias (hora local flotante).
- **Perfil:** `perfil` es una etiqueta declarada por quien llama a `exportar_salidas`.
  La invocación actual del kit no selecciona un perfil en el optimizador, por lo que el
  reporte indica «reglas base H01–H30 (sin perfil declarado)» salvo que se pase el
  argumento explícitamente.
- **CSV y Excel:** el archivo está en UTF-8 sin BOM; al abrirlo en versiones de Excel
  que no detectan la codificación, impórtelo especificando UTF-8 para conservar acentos.
- **Sin red:** el HTML no carga fuentes, estilos ni scripts externos y puede abrirse
  desconectado; ninguno de los archivos realiza peticiones.

## Verificación

```bash
python3 -m pytest tests/test_exportacion.py tests/test_kit.py -q
ruff check horarios_pareto/exportacion.py horarios_pareto/kit/cli.py tests/test_exportacion.py
```
