# Importador asistido: trae tu Excel/CSV, mira el semáforo antes de correr nada

> **Gancho.** Tienes un horario en Excel, lo exportas a CSV y quieres que el
> optimizador te devuelva una propuesta en minutos. Antes de apretar «correr»,
> este módulo enciende un semáforo: te dice qué columnas reconoció, de dónde
> vinieron, cuántas filas traen datos de verdad y qué falta. **No adivina ni
> rellena nada.**

## 1. El conflicto: un encabezado no es un horario

En México los horarios se publican con nombres distintos en cada dependencia:
`Clave asig.` o `CLAVE`, `Asignatura` o `Materia`, `Hora`, `Horario` o
`Bloque`, `Salón` o `Aula`, `Profesor` o `Docente`, `Cupo`, `Aforo` o
`Capacidad`; a veces en mayúsculas, con acentos o con espacios raros de Excel.
Si el optimizador recibiera ese archivo «tal cual», tendría que inventar el día
de la semana, el salón o la matrícula para poder construir un `Meeting`. Eso
sería una mentira con forma de horario.

Por eso `horarios_pareto/importador.py` hace primero una **vista previa**:
mapea cabeceras a un esquema canónico, mide cobertura real y declara
`bloqueante=True` si falta cualquiera de los cuatro campos críticos
(`materia`, `grupo`, `dia`, `bloque`). Sin día no hay `Meeting(day, block)`;
sin bloque no hay sesión; sin materia o grupo no se sabe quién se reúne.

## 2. Cómo se usa

Desde la raíz del repositorio:

```bash
python3 -m horarios_pareto.importador data/real/unam_fi_2027_1.csv
python3 -m horarios_pareto.importador data/real/unam_fm_cupo_grupos_2017.csv
# Salida estructurada:
python3 -m horarios_pareto.importador data/real/unam_fi_2027_1.csv --json
```

En Python:

```python
from horarios_pareto.importador import vista_previa_csv

vista = vista_previa_csv("mi_plantel.csv")
print(vista.bloqueante, vista.faltantes_criticos, vista.cobertura)
print(vista.recomendacion)
```

La API congelada en `CONTRATO-NIVEL7.md` expone `ColumnaMapeada`,
`VistaPreviaImportacion` (con `to_dict()`), `detectar_delimitador`,
`mapear_columnas`, `vista_previa_csv` y `main`. El delimitador se detecta entre
`,`, `;`, tabulación y `|` comparando cuántas columnas produce la cabecera y
cuántas filas mantienen esa estructura; si el archivo está vacío o roto, cae a
`,` y enciende el semáforo rojo sin lanzar excepciones.

### Mapeo asistido (normaliza mayúsculas, acentos y espacios)

| Destino | Alias reconocidos (español / inglés) | Rol |
|---|---|---|
| `codigo` | `clave`, `codigo`, `codigo_asignatura`, `clave_asignatura`, `clave_asig`, `code`, `course_code` | Identificador de asignatura |
| `materia` | `materia`, `asignatura`, `subject`, `course` | **Crítico** |
| `grupo` | `grupo`, `group`, `seccion` | **Crítico** |
| `dia` | `dia`, `day`, `dia_semana`, `weekday` | **Crítico** |
| `bloque` | `hora`, `horario`, `bloque`, `block`, `hour`, `rango_horario` | **Crítico** |
| `salon` | `salon`, `aula`, `room`, `classroom` | Aula del plantel |
| `profesor` | `profesor`, `docente`, `teacher`, `professor` | Se anonimiza |
| `cupo` | `cupo`, `matricula`, `enrollment`, `cupo_autorizado` | **No es matrícula ni aforo** |
| `aforo` | `aforo`, `capacidad`, `capacity` | Capacidad física del aula |

También puedes pasar `alias={destino: [nombres]}` a `mapear_columnas` o
`vista_previa_csv` para añadir encabezados propios de tu institución. Si dos
columnas apuntan al mismo destino, se conserva la primera y la otra se anota
como duplicada: nunca se sobrescribe en silencio.

`cobertura` es el porcentaje de filas no vacías por campo (0.0 % cuando la
columna no existe o no hay filas). `muestra` trae las **primeras 3 filas ya
normalizadas**: días a `Lun`..`Vie`, rangos `HH:MM a HH:MM` a `HH:MM-HH:MM`,
espacios recortados y docentes anonimizados.

## 3. Evidencia con los dos CSV reales (analizados por separado)

Estos dos fragmentos pertenecen a **instituciones distintas** y no se mezclan
nunca: cada corrida lee un solo archivo y la muestra de uno no contiene filas
del otro.

| Archivo | Filas | Semáforo | Cobertura real | Faltantes críticos |
|---|---:|---|---|---|
| `data/real/unam_fi_2027_1.csv` (UNAM FI, 2027-1) | 57 | **Verde** para la vista previa | 100 % en `codigo`, `materia`, `grupo`, `dia`, `bloque`, `salon`, `profesor`; 0 % en `cupo` y `aforo` | ninguno |
| `data/real/unam_fm_cupo_grupos_2017.csv` (UNAM FM, 2017) | 60 | **Rojo (bloqueante)** | 100 % en `codigo`, `materia`, `grupo`, `bloque`, `cupo`; 0 % en `dia`, `salon`, `profesor`, `aforo` | `dia` |

¿Por qué UNAM FM queda en rojo aunque traiga 60 filas completas? Su columna
`bloque` es un índice numérico (`1`..`11`) con rango `7-9`, `9-11`, … sin día
de la semana, y no hay salón ni docente. El optimizador no puede saber si ese
bloque es lunes o jueves; **inventar el día estaría fuera del contrato**. En
cambio, UNAM FI sí trae día, bloque `HH:MM-HH:MM`, aula y docente ya
anonimizado, así que su semáforo pasa a verde *para la vista previa*, no para
sustituir la instancia del optimizador.

## 4. La trampa del `cupo`: autorizado ≠ matrícula ≠ aforo

Este es el matiz más importante del mapeo. Cuando el CSV trae `cupo` (UNAM FM
publica `CUPO = 40` en las 60 filas), el importador lo nombra `cupo` y añade
una nota explícita: **es cupo autorizado por grupo**, un límite administrativo,
**no** el número de alumnos inscritos (`Group.enrollment`) **ni** la capacidad
física del salón (`Room.capacity`). Tampoco un encabezado llamado `matrícula`
debe copiarse sin verificar si la fuente habla de inscritos o de cupo
autorizado.

La evidencia está en `data/real/fuentes_capacidad.md` y en
`horarios_pareto/puente_mexico.py`: los aforos verificados (F5, F6, F7)
pertenecen a auditorios y salas de eventos o renta, **no a las aulas de
docencia** de los horarios; no se trasladan a esos salones. Ninguna fuente
pública verificada publica matrícula real por grupo. Por eso la recomendación
del importador cita la brecha de `puente_mexico` sin inventar campos nuevos:
hacen falta un solo plantel con identificadores coherentes, matrícula real,
aforo y equipamiento por aula de docencia, y declaración de disponibilidad
docente.

## 5. Privacidad: la muestra no expone personas

Si la columna `profesor`/`docente` contiene un nombre real, la muestra lo
sustituye por un seudónimo `DOC-###` **determinista** (SHA-256 del nombre
normalizado, la misma función que `ingesta_real._anonimizar_docente`): el mismo
docente recibe el mismo código entre archivos y corridas, y el nombre original
nunca se imprime ni se guarda. Los seudónimos `DOC-###` ya anonimizados se
conservan tal cual.

Además, cualquier valor con correo electrónico, matrícula larga (8–12 dígitos)
o CURP se redacta a `[REDACTADO]` antes de entrar a `muestra`. Los campos de
procedencia (URL, institución, notas de licencia) **no** se copian a la muestra:
solo se muestran los destinos mapeados. `Group.student_ids` debe permanecer
vacío `()`; no se almacenan datos personales de alumnos.

## 6. Límites honestos

- **Una sola fuente por corrida.** Los fragmentos de UNAM FI y UNAM FM no se
  combinan: juntar filas de planteles distintos produciría horarios imposibles.
- **Verde no significa «optimizable».** El semáforo verde del importador solo
  valida que los cuatro campos críticos estén presentes y con datos; la
  instancia que ejecuta `optimizer.optimize()` sigue siendo sintética hasta que
  un único plantel entregue matrícula, aforo de aulas de docencia, equipamiento
  y disponibilidad docente con identificadores coherentes
  (`docs/PUENTE-REAL-MEXICO.md`).
- **Cobertura no es validez.** Un 100 % de cobertura mide celdas no vacías, no
  que el día esté entre `Lun` y `Vie`, que el bloque sea `B0`..`B8` o
  `HH:MM-HH:MM`, ni que no haya traslapes. Esas validaciones viven en
  `ingesta_real.validar_registros`, `auditoria_real` y `validator.py`.
- **Sin inventos ni rellenos.** Si falta una columna, `origen=None`,
  `estado="falta"`, `cobertura=0.0` y el campo entra a `faltantes_criticos`
  cuando es crítico. El CSV vacío o mal formado devuelve una vista previa
  bloqueante en lugar de lanzar una excepción.

**Conclusión.** El semáforo convierte un Excel ajeno en una conversación
verificable: «esto sí lo leí, esto no existe, y esto otro no se puede inferir».
Con esa evidencia sobre la mesa, correr el optimizador deja de ser un acto de
fe y pasa a ser una decisión con procedencia.
