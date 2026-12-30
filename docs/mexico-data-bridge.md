# Puente real México: qué se verificó, de qué institución y qué falta

> **La historia en una frase:** México sí publica horarios, cupos y aforos, pero
> en pedazos y en documentos de dependencias distintas; aquí está lo que se
> verificó con procedencia, y la lista honesta de lo que todavía impide correr
> `optimizer.optimize()` con datos reales de un solo plantel.

## 1. Gancho y conflicto

Si abrimos la web de una universidad mexicana encontramos horarios por grupo,
salones, cupos y hasta aforos de auditorios. Parece que solo falta «descargar y
correr el optimizador». Al leer de verdad los documentos aparece el conflicto:
**ninguna fuente pública verificada reúne para un mismo plantel** la matrícula
real por grupo, el aforo por aula de docencia, el equipamiento de esas aulas y
la disponibilidad de los docentes.

Lo que sí hay son piezas verificables, repartidas entre UNAM, IPN y SEP. Por
eso este puente no arma un rompecabezas falso con pedazos de planteles
distintos: **cada documento se analiza por separado, con su procedencia y sus
campos ausentes declarados**. El resultado ejecutable es
`data/real/puente_mexico.json`, generado por
`python3 -m horarios_pareto.puente_mexico`.

## 2. Qué se hizo (evidencia verificable)

Se leyeron los siete archivos de `data/real/`: los dos fragmentos tabulares
reales (`unam_fi_2027_1.csv` y `unam_fm_cupo_grupos_2017.csv`), sus JSON
compañeros, `auditoria_unam_fi.json`, `README.md` y `fuentes_capacidad.md`.

- **UNAM FI (SSA), 57 filas:** el esquema sí encaja con
  `ingesta_real.validar_registros` y `auditoria_real.auditar_registros`. Se
  recalcularon las 57/57 filas válidas, 0 descartadas y **0 hallazgos** de
  simultaneidad de aula, docente anonimizado o grupo, ni de rango fuera de
  07:00–22:00. Es una auditoría informativa sobre la fuente pública: no es
  validación institucional ni fallo del optimizador. Los profesores ya están
  anonimizados de forma determinista a `DOC-###`.
- **UNAM FM, 60 filas (`cupo=40`):** **no se forzó el parser**. El PDF solo da
  `BLOQUE HORARIO` numérico (1..11) con rango `7-9`, `9-11`, …, `19-21`, sin
  día de la semana, sin salón y sin docente; un `bloque` así no es `B0`..`B8`
  ni `HH:MM-HH:MM`. Se verificó la transcripción literal, la coherencia CSV/JSON
  y la semántica de `CUPO`: **cupo autorizado por grupo, no matrícula ni aforo
  de salón**.
- **Fichas F2–F10 de `fuentes_capacidad.md`:** cada entrada se registra como
  fuente independiente con `filas=0`, porque no se transcribieron filas al
  repositorio; los valores citados (capacidades, aforos, reglas) se leen
  literalmente de la ficha verificada con HTTP 200. F1 se omite como entrada
  duplicada porque ya está representada por el CSV de UNAM FM.
- **Intentos fallidos:** 9 URLs documentadas devolvieron HTTP 403, 404, 504 o
  521 (SIGED SEP, SIIAU UDG, SIAA BUAP, fichas de disponibilidad de CONALEP,
  planeación SEP). No se transcribe contenido no verificado.

## 3. Tabla de fuentes mexicanas verificadas por separado

Todas se consultaron con `web_fetch` (HTTP 200) y ninguna se mezcla con otra.
`filas` cuenta filas extraídas a `data/real/`; `0` significa documentación sin
filas transcritas.

| ID | Institución / dependencia | Documento y URL | Fecha consulta | Filas | Campos verificados | Límite principal |
|---|---|---|---|---:|---|---|
| CSV-FI | UNAM · Facultad de Ingeniería (SSA) | [Horarios 2027-1](https://www.ssa.ingenieria.unam.mx/horarios.html) | 2026-12-28 | 57 | `codigo_asignatura`, `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `docente_anonimizado` | Sin cupo, matrícula, aforo, equipamiento ni disponibilidad; fragmento parcial |
| CSV-FM (F1) | UNAM · Facultad de Medicina (Secretaría de Servicios Escolares) | [RELACIÓN DE GRUPOS, 2017](https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf) | 2026-12-29 | 60 | `codigo_asignatura`, `asignatura`, `grupo`, `bloque`, `cupo_grupo_numerico` (`40`) | Sin día, salón ni docente; vigencia 2017; cupo ≠ matrícula ni aforo |
| F2 | UNAM · Facultad de Ingeniería | [Horarios del programa de Posgrado, Plan 4108](https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf) | 2026-12-29 | 0 | `codigo_asignatura`, `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `cupo_grupo_indicador` | Cupo solo booleano por color; muchos salones «COMÚN ACUERDO»; nombres de profesores = PII, no transcritos |
| F3 | IPN · CECyT 6 «Miguel Othón de Mendizábal» | [RELACIÓN DE HORARIOS POR GRUPO, 2025_2](https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf) | 2026-12-29 | 0 | `asignatura`, `grupo`, `dia`, `bloque`, `aula`, `turno` | Sin cupo ni matrícula; nombres de profesores = PII, no transcritos; `L-*` no implica equipo |
| F4 | UNAM · CCH Naucalpan | [Horarios y salones ETES 2027-1](https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf) | 2026-12-29 | 0 | `grupo`, `dia`, `bloque`, `aula` | Sin cupo, matrícula, docente ni equipamiento |
| F5 | UNAM · Dirección General de Difusión Cultural | [Renta de espacios](https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf) | 2026-12-29 | 0 | `aforo_espacios`, `equipamiento` | 11 espacios de evento/renta, **no aulas de docencia** |
| F6 | UNAM · Facultad de Ciencias | [Auditorios y salas](https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas) | 2026-12-29 | 0 | `aforo_espacios` | 8 espacios (420, 190, 169, 87, 50 y 34×3; total 1033), **no aulas de grupos** |
| F7 | IPN · Dirección de Difusión Cultural | [Nuestros Espacios](https://www.ipn.mx/cultura/espacios/) | 2026-12-29 | 0 | `aforo_espacios`, `equipamiento` | Espacios culturales (864, 304, 48, 20–30); su horario es de ventanilla, no disponibilidad docente |
| F8 | SEP · Dirección General del Bachillerato | [Anexo RVOE 2025](https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc) | 2026-12-29 | 0 | *(ninguno)* | **Plantilla vacía**: documenta el esquema oficial (`aula`, `capacidad`, `m²`, ventilación, iluminación), sin datos de ningún plantel |
| F9 | UNAM · Facultad de Ingeniería, SSA | [Ubicación Salones y Laboratorios](https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf) | 2026-12-29 | 0 | *(ninguno)* | Solo convención de códigos de salón; sin capacidad ni equipamiento por aula |
| F10 | UNAM · Facultad de Ingeniería, Administración Escolar | [CTP intersemestral 2027-1](https://escolar.ingenieria.unam.mx/ctp/) | 2026-12-29 | 0 | *(ninguno)* | Normativa de CTP (cupo máximo autorizado, mínimo 10 registrados), no cupos numéricos por grupo ordinario |

**Total:** 11 fuentes de 11 procedencias institucionales distintas, 117 filas en
los dos fragmentos CSV y 33 hallazgos informativos registrados en el JSON.

## 4. Cobertura agregada por campo

Cada celda lista **solo** las instituciones que verifican el campo en su propio
documento; una lista vacía significa que **ninguna** fuente verificada lo
publica. Esta tabla es agregación de procedencia, **no una combinación de
filas**.

| Campo | Instituciones que lo verifican |
|---|---|
| `codigo_asignatura` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado) |
| `asignatura` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6 |
| `grupo` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `dia` | UNAM FI (SSA), UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `bloque` | UNAM FI (SSA), UNAM FM, UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `aula` | UNAM FI (SSA), UNAM FI (Posgrado), IPN CECyT 6, UNAM CCH Naucalpan |
| `docente_anonimizado` | UNAM FI (SSA) — único fragmento con `DOC-###` en el repo |
| `cupo_grupo_numerico` | UNAM FM (`40`, 2017) |
| `cupo_grupo_indicador` | UNAM FI (Posgrado, booleano por color) |
| `aforo_espacios` | UNAM DGDC, UNAM FCiencias, IPN Difusión Cultural (auditorios/salas de eventos) |
| `equipamiento` | UNAM DGDC, IPN Difusión Cultural (espacios culturales/de renta) |
| `turno` | IPN CECyT 6 (`VESPERTINO`) |
| **`matricula`** | **Ninguna** |
| **`disponibilidad_docente`** | **Ninguna** |
| **`prerrequisitos`** | **Ninguna** |

## 5. La brecha: por qué todavía no corre el optimizador con datos reales

`SchoolInstance` (en `horarios_pareto/domain.py`) exige aulas con
`capacity`, grupos con `enrollment` y profesores con `unavailable`, además de
sesiones con día y bloque coherentes. Ninguna fuente verificada entrega ese
conjunto para **un mismo plantel**. `brecha_para_school_instance` en el JSON
enumera los 10 faltantes concretos; en palabras llanas:

1. **Un solo plantel** con identificadores coherentes entre horarios, cupos y
   aforos. Hoy las piezas están en FM, FI, CECyT 6, CCH Naucalpan, DGDC,
   FCiencias e IPN Cultura; mezclarlas sería inventar una escuela inexistente.
2. **`Group.enrollment` (matrícula real = inscritos):** no aparece en ninguna
   fuente. `CUPO=40` de UNAM FM es un límite administrativo autorizado, **no**
   el número de alumnos inscritos; usarlo como matrícula sería mentir.
3. **`Group.min_enrollment`:** la regla «mínimo 10» de F10 aplica al CTP de FI,
   no a grupos ordinarios ni a FM.
4. **Día de la semana y sesiones:** el PDF de FM da solo bloque numérico y
   rango horario; sin día no se puede construir `SessionSpec` ni `Meeting`.
5. **`Room.capacity` por aula de docencia:** los aforos de F5/F6/F7 son de
   auditorios y salas de eventos, no de los salones `J205`, `B404` o `01`..`40`
   de los horarios. Tampoco se puede copiar `CUPO=40` como capacidad de aula.
6. **`Room.equipment` y `Room.accessible`:** solo se documentan en espacios
   culturales/de renta; F8 es la plantilla vacía que un plantel podría llenar.
7. **`Professor.unavailable`, `preferred`, `avoided`, cargas máximas, edificio
   y antigüedad:** no hay declaración de disponibilidad (las fichas de
   CONALEP dieron 403/404). Tampoco se deriva `unavailable` de horarios ya
   asignados.
8. **Identificadores docentes sin PII en las fuentes con día y salón:** F2 y F3
   publican nombres completos que no se transcriben; habría que anonimizarlos
   a `DOC-###` con autorización antes de cualquier mapeo.
9. **Atributos de `Course`** (`semester`, `area`, `is_elective`,
   `prerequisites`, `requires_lab`, `equipment`): no declarados para esos
   grupos; no se infieren del nombre de la materia ni del código del salón.
10. **`Student`, `SchoolEvent`, `HistoricalRecord` y `baseline`:** sin datos
    públicos verificables sin PII; `Group.student_ids` debe quedarse vacío.

### Una fila real, para ilustrar el mapeo (sin construir la instancia)

Fila literal de `data/real/unam_fi_2027_1.csv` (sin PII):

| `codigo` | `asignatura` | `grupo` | `dia` | `bloque` | `aula` | `docente` |
|---|---|---|---|---|---|---|
| `1433` | `ANALISIS NUMERICO` | `1` | `Lun` | `07:00-09:00` | `J205` | `DOC-001` |

Mapeo ilustrativo: `Course.id=1433`, `Course.name=ANALISIS NUMERICO`,
`Group.id=1433-1`, `Group.professor_id=DOC-001`, `Room.id=J205`,
sesión `(Lun, 07:00-09:00)`. **Quedan sin llenar** `Room.capacity`,
`Room.equipment`, `Group.enrollment` y `Professor.unavailable` porque la fuente
no los publica. El diccionario completo campo → origen requerido → estado
(`disponible_en_algunos_documentos` / `falta`) está en
`esquema_importacion` del JSON.

## 6. Qué habría que firmar o recabar de un plantel

Para pasar de la demostración a una instancia real, **una sola dependencia**
debe entregar, con autorización institucional para su uso académico y con
identificadores cruzables:

1. **Catálogo de aulas de docencia** (`salón → aforo, edificio, equipamiento,
   accesibilidad, turno`), llenando el esquema que F8 ya documenta. No basta
   con el aforo de auditorios ni con el `CUPO` de un grupo.
2. **Matrícula real por grupo** (inscritos y mínimo autorizado), sin nombres ni
   matrículas de alumnos: solo enteros por `grupo/clave`.
3. **Horario completo del periodo** (`grupo/clave → día, bloque, salón,
   docente`), con `docente` anonimizado deterministamente a `DOC-###` antes de
   escribirse; y el día de la semana para los grupos que hoy solo publican
   bloque numérico.
4. **Declaración de disponibilidad y carga docente** (`unavailable`,
   preferencias, límites diarios/semanales), firmada por la coordinación
   académica; no deducida de los horarios asignados.
5. **Reglas académicas** (seriación, electivas, laboratorios, eventos y línea
   base vigente) y autorización explícita de reutilización de datos, que las
   páginas consultadas no declaran.

## 7. Conclusión honesta

El puente demuestra que la ingesta real funciona y es auditable, pero también
que **los datos públicos mexicanos aún no cierran el ciclo del optimizador**.
Por eso no se construye una `SchoolInstance` falsa ni se mezclan planteles: la
instancia que corre `optimizer.optimize()` sigue siendo 100 % sintética y
reproducible (`generate_instance(seed=42)`), y este puente queda como evidencia
verificable de lo que sí existe, de dónde viene y de lo que falta recabar.
