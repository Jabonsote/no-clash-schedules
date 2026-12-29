# Cómo se hacen realmente los horarios en México: Excel, convocatorias y cambios de último minuto

> **K3 · Procesos reales MX** · Investigación web verificada con `web_search` / `web_fetch` (consulta: 29–30 de diciembre de 2026).
> **35 documentos únicos verificados con HTTP 200 y contenido leído** (22 leídos en esta investigación + 13 ya verificados en [`docs/CASOS-REALES.md`](CASOS-REALES.md) y [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md)); **19 URL intentadas sin verificación**, con códigos HTTP en la sección final.
> **Aviso de honestidad:** este documento describe **procesos y artefactos públicos**, no copia datos de alumnos, docentes ni instituciones al repositorio. Los nombres de personas que aparecen en los PDFs consultados se omiten deliberadamente (PII). La instancia ejecutable de este proyecto sigue siendo 100 % sintética (`seed=42`). Donde no hay evidencia pública se dice **«no documentado públicamente»**, no se supone.

---

## Gancho: la semana en que se arma un semestre

Imagina tres escenas reales, con fechas y horas tomadas de documentos públicos:

**1 de julio, 12:00 h.** La Facultad de Ingeniería de la UNAM publica *grupos y horarios programados* para el semestre 2027-1. No los arma Servicios Escolares: los programa cada **División Académica**, «pudiendo realizar cambios en cualquier momento». Del 15 al 19 de junio los alumnos contestaron una *Encuesta de Asignaturas a Inscribir* que la Facultad usa «para adecuar la oferta de grupos»; el 28, 29 y 30 de julio se inscriben por internet según un turno calculado por aprovechamiento; hasta el **15 de agosto** no se publican los **salones asignados**; las clases empiezan el 17 de agosto y los cambios de grupo siguen el 21 y 24. Si un grupo se queda sin vacantes, la Facultad abre una consulta y entrega la información a las Divisiones «para que analicen y, en la medida de lo posible, realicen una ampliación de cupos o la apertura de nuevos grupos». Y si el día anterior a tu inscripción la División movió un grupo, la propia página lo avisa sin anestesia: **«Para los cambios de último momento, no se validan los posibles traslapes de horario»** ([V1], [V3]).

**Ese mismo mes, en el IPN.** La convocatoria de ESIQIE para 2026-2 pide: «Prepara y ten a la mano varias **propuestas de horario**, una vez iniciada la hora de tu cita cuentas con **60 minutos** para realizar tu reinscripción». Avisa además que «el Departamento de Gestión Escolar **no tiene injerencia en la ocupabilidad** que ofrece cada departamento académico», que teoría y laboratorio compartirán grupo sí o sí en SAES y LABSYS, y que «no hay cambios ni sobrecupos» ([V7]).

**Ya en clases, en CONALEP Coyoacán.** El horario publicado del grupo 101 de primer semestre, turno matutino, lista frente a una materia la palabra **`VACANTE 17`**; el grupo 102 muestra **`VACANTE 16`**, el 103 **`VACANTE 19`**. El PDF lleva las firmas de la *Jefatura de Proyecto de Formación Técnica*, la *Dirección* y la *Coordinación Académica* ([V17]). No es un error de maquetación: es un horario publicado con horas lectivas aún sin docente asignado.

Y en la Escuela Preparatoria Oficial No. 87 del Estado de México, dos claves de centro de trabajo distintas atienden turno matutino (7:00–14:00) y vespertino (14:00–20:10): **el reloj de salida de uno es el de entrada del otro**, sin holgura explícita en la tabla publicada ([V15]).

Ése es el verdadero oficio de armar un horario en México: **no es rellenar una cuadrícula**, es coordinar oleadas de publicación, cupos, turnos, laboratorios, plazas docentes y cambios que llegan tarde. Este documento recorre ese proceso en tres actos —universidad, preparatoria, secundaria—, muestra qué se rompe, qué puede hacer nuestro modelo y **qué no puede sustituir todavía**.

---

## Acto I · Universidad: la oferta se programa por división y se publica por oleadas

### I.1 UNAM Ingeniería: la cronología es parte del diseño

La Fuente rectora es la *Guía Escolar 2027-1* de la Secretaría de Servicios Académicos (SSA), actualizada el 4 de septiembre de 2026 por acuerdo del Consejo Técnico ([V3]). La secuencia documentada:

| Momento | Qué ocurre | Quién decide / interviene |
|---|---|---|
| 15–19 jun 2026 | **Encuesta obligatoria de asignaturas a inscribir** (solo teoría); «la información recabada es de mucha utilidad para adecuar la oferta de grupos» | Alumnado → SSA / Divisiones |
| 22–26 jun 2026 | Cuestionario de opinión, actualización de datos y optativas DIMEI (con autorización por sistema de la Coordinación de Carrera) | Coordinación de Carrera |
| **1 jul 2026, 12:00** | **Publicación de grupos y horarios programados** (sin salón definitivo) | Divisiones Académicas |
| Julio (10:00–18:00) | **Consulta de asignaturas sin vacantes**: lo recabado va a las Divisiones para «ampliar cupos o abrir nuevos grupos» | Divisiones Académicas |
| 27 jul 2026 | Número de inscripción y **turno de inscripción**, calculado por aprovechamiento escolar | Sistema de Inscripción |
| 28–30 jul 2026 (09:00–20:00) | Inscripción por internet; el botón «Cambio» reserva el lugar de origen mientras verifica el nuevo | Alumnado / Sistema |
| **15 ago 2026** | **Horarios de clase con salones asignados**; aclaraciones por salón «SIN», «LAB», «CUB», grupo cancelado, horario modificado o «profesor por asignar» → Secretaría Académica de la División | Divisiones / SSA |
| 17 ago 2026 | Inicio de clases | — |
| 21 y 24 ago 2026 | Cambios de grupo, altas y bajas (teoría y laboratorio) | Alumnado / Divisiones |
| 31 ago 2026 | Bajas extemporáneas (sin cambios de grupo ni altas) | Sistema |

Dos detalles hacen especial este proceso: (a) la **demanda se mide antes de programar** con una encuesta obligatoria, y (b) la **asignación de aula y docente llega después de la inscripción a grupo**, lo que obliga a reconciliar dos publicaciones. La página de *Horarios de Asignaturas* ([V1]) y la de CTP intersemestral ([V2]) repiten la misma autoridad: *«Las Divisiones Académicas de la Facultad son las responsables de la programación de grupos»*. Para CTP, la Coordinación de Administración Escolar documenta «cupo máximo autorizado por las divisiones» y «cupo mínimo de 10 alumnos(as) registrados(as)» ([V35]).

**Cambios de último momento:** [V1] es explícito —*«pudiendo realizar cambios en cualquier momento»* y *«Para los cambios de último momento, no se validan los posibles traslapes de horario derivados de dichos cambios, por lo que queda bajo responsabilidad del alumno verificar su horario. El traslape no es motivo de baja automática ni justificación de cambio a un grupo sin vacantes»*. La Guía [V3] añade que las Divisiones «podrían haber realizado ajustes de último momento» y recomienda verificar horarios el día anterior a la inscripción. **La validación de traslapes no existe como puerta automática: se delega en el alumno.**

### I.2 IPN: convocatorias de propuestas de horario, cupo y teoría–laboratorio

En ESIQIE, la convocatoria 2026-2 ([V7]) y la de 2026-1 ya verificada ([V23]) muestran quién manda en cada pieza:

- **Departamentos académicos** fijan la «ocupabilidad» de sus grupos; **Gestión Escolar** genera citas (por avance, promedio y situación académica), resuelve cargas menor a la mínima / mayor a la máxima (32–56 créditos para regulares) y puede **modificar la sección de laboratorio** «por necesidades del Departamento de Gestión Escolar», siempre dentro del mismo grupo de teoría.
- **SAES** gestiona teoría; **LABSYS** gestiona laboratorios compartidos al día hábil siguiente a la cita. Regla sin excepción: «El laboratorio debe de quedar inscrito en el mismo grupo en el que realizaste la inscripción de teoría en SAES»; «Los traslapes no se encuentran permitidos, sin excepción alguna»; «no se permite traslape ni sobrecupo».
- El alumno debe traer **varias propuestas de horario** porque tiene **60 minutos** y la elección está sujeta a cupo en tiempo real. Se recomienda «inscribirte a grupo completo y un mismo turno».

Los horarios grupales publicados por CECyT 7 ([V24], turno matutino `1IM…` 07:00–14:00 y vespertino `1IV…` 14:00–22:00, con salón, unidad de aprendizaje, docente y bloques, incluyendo titulares y auxiliares de laboratorio) y CECyT 6 ([V28], PDF de 93 páginas, grupos `2IV…`, salones `01`–`40`, `SA`, `SB`, `L-1 BIO`, `L-4 ING`, `D-1`, `AH`) son el **producto final** de ese proceso. En los CECyT, como en la FI, los nombres de docentes son PII y no se transcriben a este repositorio.

### I.3 Otras dependencias: sistemas, PDFs y una herramienta sí documentada

| Dependencia | Qué se verificó | Herramienta documentada |
|---|---|---|
| **UNAM Facultad de Medicina** | «RELACIÓN DE GRUPOS» (2017): `BLOQUE HORARIO`, `GRUPO`, `CLAVE`, `ASIGNATURA`, **`CUPO = 40`** en las 60 filas extraídas; sin día, salón ni docente ([V26], fragmento en `data/real/unam_fm_cupo_grupos_2017.csv`) | **PDF** de salida; autoría **no documentada públicamente** |
| **UNAM FI · Posgrado** | «Horarios del programa de Posgrado» (Plan 4108, sello 9/1/26): `¿Cupo? Si hay cupo` (indicador booleano por color azul/rojo), `Horario` (día+rango), `Salón`, `Profesor`; muchos salones «COMÚN ACUERDO» o vacíos ([V27]) | **PDF**; autoría interna **no documentada públicamente** |
| **UDG · SIIAU** | Portal con catálogo de materias, carreras y oferta académica ([V25]); pantalla *Horario del profesor* por código y ciclo escolar ([V22]) | **SIIAU / SIIAU Escolar** (consulta pública). **Quién arma la rejilla y con qué herramienta: no documentado públicamente** |
| **UABC · FIAD (Ensenada)** | Página de *Horarios 2027-1* por programa educativo, más un enlace explícito **«Horarios de salones»** ([V9]) que abre una instancia alojada en **`fiad.edupage.org/timetable/`**, con pie *«Powered by aSc EduPage»* y enlace a *aSc Timetables* ([V10]) | **aSc EduPage / aSc TimeTables** (único caso de software de horarios con evidencia institucional pública en esta investigación). *Salvedad honesta:* la instancia conserva datos de contacto de plantilla («La dirección de su escuela va aquí»), así que se verifica el despliegue público de aSc, **no** el alcance completo de su uso administrativo |
| **UAEMEX · UAEM Temascaltepec** | *Horario de clases 2024-A* de Contaduría: una página por **aula** (`AULA: 11`, `10`, `09`, `12`), rejilla lunes–viernes con bloques de 2 h y, al pie, tabla **`NOMBRE DEL PROFESOR / MATERIA / HORAS / TOTAL`** (28, 30, 32, 24 h) ([V8]) | **PDF**; el propio artefacto revela la lógica: primero se llena el aula y luego se cuadra la carga docente. Autoría **no documentada públicamente** |
| **BUAP** | Se verificó la página *Programación Académica* de la Dirección de Educación Superior ([V4]) y el selector de periodos del *Horario Dinámico* en el índice de búsqueda, pero el PDF de programación y el autoservicio **no pudieron abrirse** (504, ver sección final) | **No documentado públicamente** con contenido leído |

> **Nota sobre Excel:** el distribuidor mexicano de aSc ([V12]) vende precisamente contra esa práctica —*«Deja de hacer horarios en Excel y crea horarios escolares sin errores»*, *«Siempre hay errores o empalmes de maestros»*, *«Un cambio arruina todo el trabajo»*—, y el distribuidor regional ([V13]) ofrece exportar a Microsoft Excel. Es evidencia de que el **Excel es el punto de partida habitual del mercado**, pero **ninguna institución pública consultada declara «armamos el horario en Excel»**: la herramienta de autoría institucional es **no documentada públicamente** salvo el caso UABC/aSc.

---

## Acto II · Preparatoria: dos turnos, bloques y el cupo que se acaba

### II.1 ENP y CCH (UNAM): reinscripción escalonada, seriación y equilibrio

La ENP 9 «Pedro de Alba» ([V5]) documenta el mecanismo con precisión quirúrgica:

- El acceso a la pre-inscripción se escalona: «El sistema de pre-inscripción te permitirá hacer tu registro **únicamente en el horario y día indicado en tu diagnóstico**»; se pide «**planear tus opciones de grupo**» en una hoja porque la selección «está sujeta al cupo disponible (art. 34 RGI)».
- «**La asignación de grupos se realiza de manera computarizada** y bajo demanda de solicitud»; el sistema busca «un número equilibrado de estudiantes en todos los grupos» y equilibrio de aprovechamiento «con el fin de poder atender las medidas indicadas por **protección civil**». **No se reciben solicitudes de cambio de grupo.**
- **Seriación:** si no se acreditó la antecedente (p. ej. Matemáticas IV), «el sistema no te asignará inscripción a la materia consecuente» (Matemáticas V).
- **Optativas e idioma:** 1 o 2 optativas según el área de interés (Áreas 1–2: una; Áreas 3–4: dos); cambiar de idioma o inscribirlo en otro grupo solo es posible «**siempre y cuando los horarios sean compatibles**».

En el CCH, el *Calendario del ciclo escolar 2026-2027* fue **aprobado por el Consejo Técnico el 28 de abril de 2026** ([V6]), y CCH Naucalpan publica *Horarios y salones para Estudios Técnicos Especializados* 2027-1 con `ESTUDIO TÉCNICO`, `GRUPO`, `LUNES`–`VIERNES` y `SALÓN` (`ACC "Z"`, `S24b "H"`, `Edif "I" Lab. de Opc. Técnicas`, `Bcc"Z" Centro de Computo`) ([V29]). **Quién arma internamente esas rejillas del CCH: no documentado públicamente**; lo verificable es la aprobación del calendario por el Consejo Técnico y la publicación de horarios por plantel.

### II.2 CECyTE, CONALEP y preparatorias oficiales estatales

| Institución | Hallazgo verificado | Implicación para el horario |
|---|---|---|
| **CECyTE Guanajuato** | Sitio oficial *HORARIO DE CLASES*: «DESCARGA EL HORARIO DEL GRUPO AL QUE PERTENECES» + **«CROQUIS DEL PLANTEL»** ([V19]) | La oferta se publica **por grupo** y se acompaña de mapa de edificios: mover a un alumno de aula implica poder caminar entre bloques |
| **CECyTEM (Edomex)** | Se confirmó la existencia del *Sistema de Control Escolar WEB (DEO Rev. 587)* y la página de *Reinscripción* solo por fragmento indexado; ambas URL dieron **521 / 504** al abrirlas (sección final) | **No se transcribe contenido no leído**; herramienta de control escolar **no verificada** |
| **CONALEP · Coyoacán** | Horarios 2026-2027 por **semestre y turno** (matutino/vespertino, PDFs de primer, tercer y quinto semestres) ([V16]); el PDF de 1.er semestre matutino ([V17]) incluye `CCT`, `TURNO`, `GRUPO`, `MATERIA`, `SIGLEMA`, `HRS`, columnas `LUN`–`VIE` con horas, `PROFESOR`, y cabecera con *Jefe de Proyecto de Formación Técnica*, *Director* y *Coordinador Académico* | Un solo documento mezcla **grupo, asignatura, docente y jornada**; las etiquetas **`VACANTE 6 / 10 / 16 / 17 / 19`** muestran huecos de personal publicados |
| **CONALEP · Magdalena Contreras** | *Calendario de trámites especiales 125-26* ([V18]): «**TODAS LAS READMISIONES Y CAMBIO DE PLANTEL SE INSCRIBEN EN EL TURNO VESPERTINO (SIN EXCEPCIÓN)**»; «LOS CAMBIOS DE TURNO ESTÁN SUJETOS A DISPONIBILIDAD DE ESPACIO»; firmas de *J. P. de Servicios Escolares*, *J. P. de Formación Técnica* y *Director* | El **turno es una variable de capacidad** decidida por la escuela, no solo una preferencia del alumno; la aprobación es una cadena de tres firmas |
| **EPO 87 (Edomex)** | Dos CCT distintos para matutino y vespertino; entradas/salidas **7:00–14:00** y **14:00–20:10** (martes marca 13:10) ([V15]) | Transición turno a turno **sin margen visible** en la tabla publicada; any reposición o limpieza tiene que negociarse fuera de ese reloj |
| **EPO 34 y EPO anexa a la Normal de Cuautitlán Izcalli** | Ya registradas en `CASOS-REALES.md` (F6, F7): claves por turno y equipos directivos/docentes «en ambos turnos»; **sitio respondió 521**, solo fragmento indexado | Dos turnos con equipos separados; **no se infiere nada adicional** |

### II.3 Consejo técnico, tutorías, carga docente y sindicato: lo que sí y lo que no

- **Consejo Técnico:** está documentado como autoridad que **aprueba el calendario escolar** en el CCH ([V6]) y, en secundarias, como órgano consultivo presidido por el director (Acuerdo 98, [V20]). Para **CECyTE/CONALEP/EPO estatales no se encontró documento público que describa si el Consejo Técnico participa en el armado semanal de horarios**: **no documentado públicamente**.
- **Tutorías:** la ENP 9 remite la revisión de idioma con la *secretaría de grupo* y el CCH cuenta con un *Tutorial de estrategias de aprendizaje* ([V6, enlace]), pero **la asignación de horas de tutoría dentro de la rejilla no está documentada públicamente** en las fuentes consultadas. Tampoco se verificó una ficha de disponibilidad docente: las URL de CONALEP intentadas devolvieron **403 / 404** ([data/real/fuentes_capacidad.md]).
- **Carga docente y sindicato:** los PDFs publicados permiten *ver el resultado* de la carga (tabla `HORAS / TOTAL` de UAEMEX [V8]; `HRS` y `VACANTE` de CONALEP [V17]; `TIT`/`AUX` en CECyT 7 [V24]). En el marco laboral de la SEP, el *Reglamento de las Condiciones Generales de Trabajo del Personal de la SEP* ([V21], texto de 1946 reimpreso por un instituto tecnológico) establece que la Secretaría trata con el **Sindicato de Trabajadores de la Educación** los asuntos colectivos (art. 2), que las jornadas de cada dependencia se precisan **«oyendo el parecer del Sindicato»** (art. 33) y, en su reglamento interior para docentes de institutos tecnológicos, que el docente tiene derecho a «conservar el horario de labores que le sea asignado» y no debe «modificar los horarios de clase, salvo autorización de las autoridades». **Es un marco laboral histórico, no un manual de armado de horarios de preparatoria**: cómo negocia hoy una seccional sindical la carga o los cambios de turno en un plantel dado es **no documentado públicamente** en esta investigación.

---

## Acto III · Secundaria: el subdirector formula el horario

### III.1 El actor que nadie nombra en las noticias: el subdirector

El **Acuerdo número 98** de la SEP, *por el que se establece la organización y el funcionamiento de las escuelas de educación secundaria* (DOF 07/12/1982; texto completo leído en [V20]), responde con una claridad sorprendente a la pregunta «¿quién arma el horario?»:

> **Artículo 21, fracción XII** — Corresponde al **subdirector**: *«Formular horarios para el desarrollo de todas las actividades escolares, de acuerdo a las disposiciones que al respecto dicten las autoridades educativas»*.

Y lo rodea de una estructura deroles precisa:

| Artículo | Qué establece | Conexión con el horario |
|---|---|---|
| Art. 4 | Escuelas diurnas o para adolescentes **en turnos matutinos y vespertinos**; también para trabajadores y particulares incorporadas | Dos turnos como unidad de planeación |
| Arts. 12 y 17 | **Un director y un subdirector por cada turno** (salvo disposición superior) | Cada turno tiene su propio responsable de formulación |
| Art. 19 | El director «planear, organizar, dirigir y evaluar» y **presidir el Consejo Técnico Escolar** | Autoridad final y convocatoria |
| Art. 21 V, XII | Subdirector: vigilar documentación de control escolar y **formular horarios de todas las actividades** | Quien arma la rejilla |
| Art. 15 y 19 XVIII | SEP designa y adscribe personal conforme al Reglamento de Condiciones Generales de Trabajo y al **Reglamento de Escalafón**; el director propone nombramientos/remociones | El docente **no es una variable libre** del optimizador: llega por adscripción y escalafón |
| Arts. 31–38 | **Consejo Técnico Escolar**: director (presidente), secretario electo, subdirectores, **un jefe local de clase por cada área o asignatura**, orientador y representantes de alumnos, cooperativa y padres; sesiones ordinarias al final de cada periodo de evaluación; **«por ningún motivo darán lugar a la suspensión de clases»** | El CTE es un **evento que bloquea franjas sin liberar aulas**; los jefes locales son el vínculo por asignatura |
| Arts. 39–43 | **Academias locales** por especialidad o área, presididas por el jefe local, para asuntos técnico-pedagógicos | Coordinación vertical por asignatura |
| Arts. 24 y 66 | Maestros con horas de servicio escolar siguen normas de la Dirección General de Educación Secundaria; el plantel maneja **plantillas y nóminas** | Carga docente como expediente administrativo |

*Salvedad de vigencia:* [V20] es un acuerdo de **1982** que sigue alojado por autoridades estatales y es la norma que describe con más detalle la organización interna; la operación cotidiana actual convive con acuerdos curriculares posteriores (Plan de Estudio 2022, USICAMM) que **no pudieron leerse completos** (501/504/521 en la sección final). Por eso no se citan cifras de horas semanales por asignatura: **no verificamos una tabla oficial vigente de distribución horaria con contenido leído**.

### III.2 Sustituciones y software: la frontera de lo público

- **Sustituciones:** no se encontró un procedimiento público vigente de la SEP que detalle cómo se cubre una ausencia docente diaria en secundaria y cómo se revalida que la reposición no genere traslape. El Reglamento de Condiciones Generales de Trabajo ([V21]) regula licencias, ausencias y jornadas del personal, **no la reasignación horaria del día**. El único flujo de sustituciones verificado con contenido leído es el **comercial** de aSc ([V13], [V11]): «aSc Suplencia asesorará al mejor maestro de cobertura, pero usted es libre de elegir su propio candidato» y refleja cambios en registros y calendarios. **No es evidencia de uso en secundarias públicas mexicanas.**
- **Software usado por secundarias de la SEP: no documentado públicamente.** No aparece en las fuentes oficiales consultadas ninguna mención a UNTIS, aSc, FET ni a otro generador automático. Las búsquedas sobre UNTIS devolvieron distribuidores de Chile/Latinoamérica, y sobre FET el proyecto de software libre en SourceForge — **ninguno con cliente mexicano verificable**. Lo único verificable en México es: (i) UABC FIAD usa **aSc EduPage** en nivel superior ([V10]), (ii) hay **reventa y capacitación de aSc en español con teléfono mexicano** ([V12], [V13]), y (iii) el mercado describe la práctica habitual como «hacer horarios en Excel» ([V12], afirmación comercial). **No se afirma que la SEP o las secundarias usen aSc, UNTIS o FET.**

---

## Conflicto: qué se rompe en la vida real

Cuando juntas los tres actos, el conflicto deja de ser abstracto. Esto es lo que se rompe, con evidencia:

| # | Qué se rompe | Evidencia pública verificada | Costo real |
|---|---|---|---|
| 1 | **Validación de traslapes en cambios tardíos** | UNAM FI: «no se validan los posibles traslapes… responsabilidad del alumno» ([V1]); Guía 2027-1 recomienda revisar el día anterior ([V3]) | El alumno descubre el choque ya inscrito, sin baja automática ni cambio a grupo lleno |
| 2 | **Oferta vs. demanda real** | UNAM FI encuesta «para adecuar la oferta» + consulta de «asignaturas sin vacantes» → ampliar cupos o abrir grupos ([V3]); ESIQIE «60 minutos» y «ocupabilidad» por departamento ([V7]); ENP «balancear número de estudiantes y aprovechamiento» por protección civil ([V5]) | Un grupo mal dimensionado se llena en minutos o queda subutilizado; reacomodar implica abrir/cerrar grupos, no solo mover celdas |
| 3 | **Teoría–laboratorio y consistencia entre sistemas** | ESIQIE SAES + LABSYS, mismo grupo sin excepción ([V7]); UNAM FI laboratorios `L` (mismo grupo) y `L+` (clave = teoría + 5000) ([V3]); CECyT 7 TIT/AUX ([V24]); (en el repo, `unam_fi_2027_1.csv` muestra `codigo,asignatura,grupo,dia,bloque,aula,docente` sin cupo ni disponibilidad) | El horario no es una tabla: es una **familia de vistas** que deben coincidir |
| 4 | **Transición entre turnos y limpieza** | EPO 87: matutino sale 14:00 y vespertino entra 14:00 ([V15]); CECyT 7: 07:00–14:00 y 14:00–22:00 ([V24]); CECyT 6 usa salas `L-*`, `SA/SB`, `D-1`, `AH` en un mismo día ([V28]) | Sin buffer, no hay tiempo de limpieza ni margen para una reposición |
| 5 | **Docentes y plazas sin cubrir** | CONALEP Coyoacán publica `VACANTE 6/10/16/17/19` ([V17]); UNAM FI contempla «profesor por asignar» y salones «SIN/LAB/CUB» ([V3]); UAEMEX cuadra `HORAS / TOTAL` por profesor ([V8]) | Un horario «válido» en papel puede ser **inejecutable** si no hay quien imparta la clase o si el salón no es identificable |
| 6 | **Coherencia entre vistas publicadas** | SIIAU oferta + *Horario del profesor* por código y ciclo ([V22], [V25]); UABC horarios por programa + *Horarios de salones* ([V9], [V10]); UAEMEX horario por aula + carga por docente ([V8]) | Un parche en una vista desactualiza las demás |
| 7 | **Eventos del calendario que no liberan el plantel** | CCH: Consejo Técnico aprueba el calendario 2026-2027 ([V6]); Acuerdo 98 art. 36: sesiones del CTE **«por ningún motivo darán lugar a la suspensión de clases»** ([V20]) | Los eventos no son «días libres»: son **franjas bloqueadas** con alumnos presentes |

---

## Qué aporta Horarios-Pareto

Nuestro modelo no intenta reemplazar ninguna de esas instituciones; ataca **la capa que todas comparten y ninguna valida en conjunto**: decidir `(día, bloque, aula)` para cada sesión garantizando 30 reglas duras y explorando compromisos medibles. En la corrida base (`data/resultados.json`, semilla 42, instancia sintética de 26 grupos, 61 sesiones, 14 docentes, 11 aulas, 220 alumnos, 5 eventos): **485 violaciones** en la línea base artesanal → **0 violaciones** en la mejor solución, con **42 soluciones no dominadas**.

### Mapeo a las reglas duras H01–H30

| Familia (`docs/DEFINICION-DEL-PROBLEMA.md`) | Reglas | Dolor real que cubre (fuente) |
|---|---|---|
| **A · Integridad del catálogo** | **H01, H19, H20, H21, H22** | Seriación ENP y requisitos de inscripción FI ([V5], [V3]); «grupo completo y un mismo turno» ESIQIE ([V7]); cupo máximo autorizado por división y mínimo de 10 en CTP FI ([V35]) |
| **B · Sin traslapes** | **H02 (sala), H03 (docente), H04 (grupo), H14 (alumno)** | El traslape no validado de UNAM FI ([V1]); «no se permite traslape ni sobrecupo» de ESIQIE ([V7]); horarios compatibles para idioma/optativas en ENP ([V5]) |
| **C · Salón, aforo y equipo** | **H05, H06, H07, H16, H23, H27, H30** | `CUPO = 40` de FM ([V26]) vs. aforo de aula **ausente**; laboratorios `L`/`L+` FI ([V3]) y `L-*` CECyT 6 ([V28]); `Lab. de Opc. Técnicas` y `Centro de Computo` CCH Naucalpan ([V29]); protección civil ENP ([V5]); esquema oficial `Número de aula | Capacidad | m²` en RVOE DGB ([V33]) |
| **D · Tiempo y jornadas** | **H11, H15, H18, H24, H25, H26, H28** | Bloques de 2 h en UAEMEX ([V8]); turnos matutino/vespertino Acuerdo 98 ([V20]); comida/receso y jornada CONALEP ([V17]); `: TURNS` y bloque 4 del modelo |
| **E · Docentes** | **H08, H09, H13, H22** | `HORAS / TOTAL` por docente en UAEMEX ([V8]); `VACANTE` y `TIT`/`AUX` en CONALEP/CECyT 7 ([V17], [V24]); disponibilidad docente **no pública** (403/404 en fichas CONALEP) |
| **F · Calendario, transición y colchón** | **H10, H12, H17, H29** | 14:00 → 14:00 en EPO 87 ([V15]); calendarios aprobados por Consejo Técnico y CTE sin suspensión de clases ([V6], [V20]); croquis de plantel CECyTEG ([V19]) y `Croquis_FI.pdf` ([V34]) para distancias entre edificios |

Los **6 objetivos en conflicto (O1–O6)** traducen los compromisos que los actores ya negocian a mano: `huecos_alumno` (O1) ↔ `preferencias_docente` (O2); `traslados` (O3) ↔ `eficiencia_salas` (O5); y sobre todo `eficiencia_salas` ↔ `fragilidad` (O6), que es exactamente la tensión entre «llenar todos los salones» y «dejar un aula de respaldo para el cambio de último momento» de la UNAM FI.

### Mapeo al kit reutilizable

**Estado honesto:** en la fecha de redacción, `horarios_pareto/kit/*` y `docs/KIT-REUTILIZABLE.md` (asignados a K1 por [`CONTRATO-NIVEL6.md`](../CONTRATO-NIVEL6.md)) **aún no existen en el repositorio**. Por tanto no se inventa una API del kit: el mapeo se hace contra los módulos existentes que el kit debe empaquetar y contra `domain.py`:

| Pieza reutilizable (módulo actual) | Qué toma de los procesos reales | Para qué institución / nivel |
|---|---|---|
| `domain.py` (`SchoolInstance`, `SchoolEvent`, `TURNS`, `Meeting`) | Dos turnos y horas de entrada/salida ([V15], [V20], [V24]); eventos aprobados por Consejo Técnico ([V6], [V20]) | Prepa y secundaria de dos turnos; universidad con bloques |
| `ingesta_real.py` + `auditoria_real.py` | PDFs con `grupo, día, bloque, salón, docente, cupo` ([V1], [V3], [V8], [V17], [V26], [V27], [V28], [V29]) — **nunca mezclando instituciones** | Puente de datos públicos, con anonimización `DOC-###` |
| `validator.py` (`HARD_RULES`, `validate()`) | Traslapes UNAM FI, cupo ENP/ESIQIE, laboratorio SAES/LABSYS, buffer entre turnos EPO 87 | Los tres niveles |
| `ml_demanda.py` (LightGBM con corte temporal + fallback) | Encuesta previa de asignaturas FI ([V3]) y cupo/ocupabilidad DINÁMICA ESIQIE ([V7]) como señales de demanda **si un plantel las compartiera** | Universidades y preparatorias con historial |
| `optimizer.py` (CP-SAT → LNS → NSGA-II) | Generación de alternativas (`varias propuestas de horario` de ESIQIE [V7]) con puerta dura de factibilidad | Los tres niveles |
| `objectives.py` (O1–O6) | Huecos, caminatas entre edificios (croquis [V19], [V34]), carga docente ([V8]) y respaldo ante imprevistos ([V1]) | Los tres niveles |
| `contingencia.py` | Cambios de último momento ([V1], [V3]), modificación de sección de laboratorio por Gestión Escolar ([V7]), apertura de grupos por sin vacantes ([V3]) | Universidades y preparatorias |
| `explicador.py`, `pipeline.py`, `app.py`, `build_site.py` | Trazabilidad de decisiones y evidencia auditable frente a convocatorias y PDFs | Portafolio / demo |

---

## Qué NO puede sustituir todavía

La honestidad es el diferenciador. Con la evidencia verificada, **Horarios-Pareto no puede reemplazar**:

1. **La autoridad académica y colegiada.** Las Divisiones de la FI ([V1], [V3]), los departamentos académicos del IPN ([V7]), la Jefatura de Proyecto de Formación Técnica y la Dirección de CONALEP ([V17], [V18]), el director y el Consejo Técnico de la secundaria ([V20]) toman decisiones normativas, dictámenes y aprobaciones. Nuestro modelo **propone y audita**; no firma.
2. **La decisión de oferta, cupos y contratación.** Ampliar cupos, abrir un grupo, cerrarlo por baja matrícula o cubrir un `VACANTE 17` ([V3], [V17]) son decisiones presupuestarias y laborales (escalafón, adscripción, Sindicato: [V20], [V21]) fuera de `SchoolInstance`.
3. **La inscripción, las citas y los sistemas transversales.** No sustituye SIAE, SAES, LABSYS, DEO, SIIAU ni el cobro/validación de documentos ([V3], [V7], [V22], [V25]); no asigna alumnos a grupos ni determina seriación oficial ([V5]).
4. **Sustituciones diarias y avisos en tiempo real.** Los cambios de último momento y las suplencias necesitan un canal de notificación, un registro de asistencia y un responsable de turno; eso hoy lo hace el personal escolar (y, donde se compró, aSc *Suplencia* [V13], [V11]).
5. **Correr con datos reales de un plantel hoy.** Como demuestra [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md), **no existe una fuente pública** que reúna para un mismo plantel: matrícula real por grupo, aforo de **aulas de docencia**, disponibilidad docente y equipamiento. Los aforos verificados son de auditorios/salas de renta ([V30]–[V32]) y la ficha RVOE ([V33]) es una **plantilla vacía**. Sin esos datos no se construye una `SchoolInstance` real sin inventar campos.
6. **Publicación multicanal y experiencia de usuario.** aSc EduPage ([V10], [V13]) ofrece publicación web, móvil, libro de clase y reserva de salas; nuestro sitio estático es una demo de portafolio, no un servicio escolar.
7. **Calendario anual, exámenes, pagos, transporte ni nómina** (alcance explícito de `docs/DEFINICION-DEL-PROBLEMA.md`, sección 3).

### Tres hallazgos accionables para el proyecto

1. **Modelar el calendario de oleadas, no solo el bloque semanal.** UNAM FI publica grupos el 1 de julio, salones el 15 de agosto y permite cambios el 21/24 ([V3]); ESIQIE abre una «consulta de asignaturas sin vacantes» que deriva en ampliación de cupos o nuevos grupos ([V3], [V7]). Incorporar `SchoolEvent` de **corte de publicación** y una acción de contingencia «abrir grupo / ampliar cupo» con evidencia de quién la autoriza cerraría la brecha entre «horario válido» y «horario inscribible».
2. **Tratar «profesor no asignado» como contingencia de primera clase.** `VACANTE 6/10/16/17/19` en CONALEP ([V17]) y «profesor por asignar» en FI ([V3]) significan que H03/H09/H22 se verifican sobre un docente que quizá aún no existe. Un estado explícito de vacante docente y una métrica de fragilidad docente en O6 harían el modelo honesto ante el dolor más visible de los PDFs reales.
3. **Exportar las vistas que la coordinación ya usa y hacer configurable el buffer entre turnos.** UAEMEX publica *horario por aula* + *carga por docente* ([V8]); SIIAU *horario del profesor* + *oferta* ([V22], [V25]); UABC *programa* + *salones* ([V9], [V10]). Un exportador de «horario por salón» y «carga horaria por docente», junto con un `H12` parametrizable (porque EPO 87 publica 14:00→14:00 [V15]), permitiría cotejar nuestro resultado contra la documentación real **sin pedirle a la escuela que cambie su formato**.

---

## Tabla actor × decisión × herramienta × fuente verificada

| Actor | Decisión que toma | Herramienta (evidencia) | Fuente verificada |
|---|---|---|---|
| **Alumnado UNAM FI** | Contesta encuesta de asignaturas (para dimensionar la oferta); elige grupos en su turno de inscripción | Sistema de Inscripción vía `ssa.ingenieria.unam.mx` / SIAE | [V3] (200), [V1] (200) |
| **Divisiones Académicas · UNAM FI** | Programan grupos, ajustan horarios «en cualquier momento», analizan sin vacantes para ampliar cupos o abrir grupos, atienden aclaraciones de salón/profesor | `ssa.ingenieria.unam.mx` (consulta), directorio de asesores; **herramienta de autoría: no documentada públicamente** | [V1] (200), [V2] (200), [V3] (200) |
| **Secretaría de Servicios Académicos / CAE · UNAM FI** | Publica grupos/horarios, salones asignados, calendario y lineamientos; calcula número y turno de inscripción | Portal SSA, Guía Escolar PDF; **autoría de la rejilla: no documentada públicamente** | [V3] (200), [V35] (200) |
| **Secretaría de Servicios Escolares · UNAM FM** | Publica relación de grupos con `CUPO` numérico por bloque horario | PDF (`GrupoAsignHoraFecha.pdf`, 2017); **autoría: no documentada públicamente** | [V26] (200) |
| **Coordinación / Sistemas · UNAM FI Posgrado** | Publica horarios con indicador booleano de cupo, salón y docente | PDF (`Horarios.pdf`, 2026II); **autoría: no documentada públicamente** | [V27] (200) |
| **Departamentos académicos · IPN ESIQIE** | Definen la «ocupabilidad» de sus unidades de aprendizaje y laboratorios | SAES + LABSYS (inscripción); PDF de convocatoria; **autoría interna: no documentada públicamente** | [V7] (200), [V23] (200) |
| **Departamento de Gestión Escolar · IPN ESIQIE** | Genera citas por avance/promedio, valida carga y **puede modificar la sección de laboratorio** del mismo grupo | SAES + LABSYS, convocatoria PDF | [V7] (200), [V23] (200) |
| **Gestión Escolar · IPN CECyT 6 y 7** | Publica horarios grupales de dos turnos con salón, docente, TIT/AUX y bloques | PDFs por periodo (`horarios-2026-1.pdf`, `grupo-completo-vespertino.pdf`) | [V24] (200), [V28] (200) |
| **Servicios Escolares · UDG** | Publica oferta académica y consulta de horario por docente y ciclo | **SIIAU / SIIAU Escolar** (`siphora.pcodigo`); **quién arma la rejilla: no documentado públicamente** | [V22] (200), [V25] (200) |
| **Coordinación de Horarios · UABC FIAD** | Publica horarios por programa y «Horarios de salones» | **aSc EduPage / aSc TimeTables** (`fiad.edupage.org/timetable/`), PDFs por programa | [V9] (200), [V10] (200) |
| **Dirección / Secretaría Académica · UAEM Temascaltepec** | Publica horario por aula y cuadre de horas por docente | PDF (`HORARIO_DE_CLASES_2024_salones_1.pdf`); **autoría: no documentada públicamente** | [V8] (200) |
| **Dirección de Educación Superior · BUAP** | Programación académica (solo se verificó el portal que enlaza el PDF) | Portal `des.buap.mx`; PDF **no verificable (504)** → **no documentado públicamente** | [V4] (200); PDF 504 en sección final |
| **Secretarías / Coordinación de Grupo · UNAM ENP 9** | Pre-inscripción escalonada por diagnóstico; asignación computarizada equilibrada; seriación, idiomas y optativas | `escolaresp9.enp.unam.mx` + guía PDF; **reglas internas de generación: no documentadas públicamente** | [V5] (200) |
| **Consejo Técnico · UNAM CCH** | Aprueba el calendario del ciclo escolar 2026-2027 | PDF de Gaceta CCH; **armado de rejillas por plantel: no documentado públicamente** | [V6] (200), [V29] (200) |
| **Planteles CECyTE (Guanajuato)** | Publican horario por grupo y croquis del plantel | Google Sites institucional + carpetas de Drive | [V19] (200) |
| **Jefatura de Proyecto de Formación Técnica / Coordinación Académica / Dirección · CONALEP Coyoacán** | Publican horarios por semestre y turno con horas, docentes y **vacantes** | PDFs por semestre/turno | [V16] (200), [V17] (200) |
| **Servicios Escolares + Formación Técnica + Dirección · CONALEP Magdalena Contreras** | Asignan **turno vespertino** a readmisiones/cambios de plantel; condicionan cambios de turno al espacio | Calendario de trámites especiales PDF (cadena de elaboración y autorización) | [V18] (200) |
| **Dirección de turno · EPO 87 (Edomex)** | Fija entradas/salidas de matutino y vespertino con CCT distintos | Página pública del plantel | [V15] (200) |
| **Director · Secundaria SEP** | Máxima autoridad; preside el Consejo Técnico Escolar; propone nombramientos | Acuerdo 98; **herramienta: no documentada públicamente** | [V20] (200) |
| **Subdirector por turno · Secundaria SEP** | **Formula los horarios de todas las actividades escolares** y vigila control escolar | Acuerdo 98 art. 21 XII; **herramienta: no documentada públicamente** | [V20] (200) |
| **Jefes locales de clase / Academias locales · Secundaria SEP** | Coordinación técnico-pedagógica por área o asignatura; vocales del CTE | Acuerdo 98 arts. 32, 39–43; **herramienta: no documentada públicamente** | [V20] (200) |
| **SEP + Sindicato de Trabajadores de la Educación** | Designación y adscripción por escalafón; jornadas «oyendo el parecer del Sindicato» | Reglamento de Condiciones Generales de Trabajo del Personal de la SEP (marco laboral histórico); **incidencia en el horario semanal: no documentada públicamente** | [V20] (200), [V21] (200) |
| **Personal escolar / aSc (donde se adopta)** | Sustituciones, reserva de salas y avisos | **aSc Suplencia / EduPage** (evidencia de producto comercial, no de adopción en secundarias públicas MX) | [V14] (200), [V12] (200), [V13] (200) |

---

## Herramientas: evidencia pública vs. «no documentado públicamente»

| Herramienta | Veredicto verificable | Fuente |
|---|---|---|
| **aSc TimeTables / aSc EduPage** | **Sí hay evidencia institucional en México (nivel superior):** UABC FIAD enlaza `fiad.edupage.org/timetable/` con pie «Powered by aSc EduPage». También hay distribuidor mexicano y demostración de revendedor. **No se verificó uso en secundarias ni ENP/CONALEP.** | [V9], [V10], [V11], [V12], [V13], [V14] |
| **SIIAU / SIIAU Escolar** | **Sí, como sistema de consulta pública** de oferta y «Horario del profesor» por código y ciclo en la UDG. **Su motor de programación interna: no documentado públicamente.** | [V22], [V25] |
| **SAES + LABSYS** | **Sí, plataformas de inscripción** de ESIQIE (teoría y laboratorios compartidos). No son generadores de horarios. | [V7], [V23] |
| **DEO (Control Escolar WEB, CECyTEM)** | **Solo fragmento indexado** (`DEO Rev. 587`); la URL devolvió 504 → **no verificado**. | 504 en sección final |
| **Excel** | **No documentado públicamente como herramienta de autoría institucional.** Un revendedor mexicano de aSc lo usa como contraejemplo de mercado (*«Deja de hacer horarios en Excel»*) y otro documenta exportación a Excel. | [V12], [V13] |
| **UNTIS** | **Sin evidencia de adopción en institución mexicana**; los resultados públicos corresponden a distribuidores de Chile/Latinoamérica. | búsqueda focalizada; sin fuente institucional MX |
| **FET (Free Timetabling Software)** | **Sin evidencia de adopción en institución mexicana**; solo el proyecto de software libre (SourceForge / Microsoft Store). | búsqueda focalizada; sin fuente institucional MX |
| **PDF / páginas web como artefacto de publicación** | **Sí, dominante en todas las fuentes verificadas**: UNAM FI/FM/Posgrado, IPN CECyT 6/7, UAEMEX, CONALEP, CCH Naucalpan, CECyTEG, EPO 87. | [V1], [V3], [V5], [V8], [V15]–[V19], [V24], [V26]–[V29] |

---

## Fuentes no verificables (códigos HTTP)

Se intentaron abrir con `web_fetch` y **no se les extrajo contenido**; por eso **no se transcribe ningún fragmento de ellas** ni se usa para afirmar cifras o procesos.

| URL exacta | HTTP | Motivo / alcance |
|---|---|---|
| `https://des.buap.mx/sites/default/files/Programaci%C3%B3n%20Acad%C3%A9mica.pdf` | **504** | Timeout; no se pudo leer el documento de programación académica de BUAP |
| `https://secreacademica.cs.buap.mx/horarios/Primavera2025/PA_PRIMAVERA_2025_CUATRIMESTRAL.pdf` | **504** | Timeout |
| `http://escolares.prepa2.unam.mx/AsuntosEscolares/doc/GUIA_REINSCRIPCION_2026-2027.pdf` | **504** | Timeout; no se cita su contenido, solo el resultado de búsqueda |
| `http://enp3.unam.mx/paginaprincipal/reinscripcion.html` | **504** | Timeout |
| `https://cecytem.edomex.gob.mx/reinscripcion` | **521** | Sitio no disponible; el fragmento de *Reinscripción* queda sin verificar |
| `https://cecytem.mx/deo/gui/LogIn.jsp` | **504** | Timeout; no se confirma el contenido del sistema DEO |
| `https://www.aefcm.gob.mx/convivencia/conoce_marco/archivos/acuerdo98.pdf` | **504** | Timeout (se usó la copia íntegra [V20]) |
| `https://www.seg.gob.mx/unidad_de_transparencia/wp-content/uploads/sites/18/2025/04/Acuerdo-98-org-fun-Escs-Educacion-Secundaria.pdf` | **504** | Timeout |
| `http://transparencia.setab.gob.mx/subsecretariadeeducacionbasica/Despacho/acuerdo98_sec_fed.pdf` | **504** | Timeout |
| `https://sites.google.com/site/normatividadsep/acuerdo-98` | **504** | Timeout |
| `https://www.coahuilatransparente.gob.mx/acuerdos/documentos_acuerdos/acuerdo98.pdf` | **504** | Timeout |
| `https://dof.gob.mx/nota_detalle.php?codigo=5661846&fecha=19/08/2022` | **521** | No disponible; no se verifican las horas lectivas del Acuerdo 592 |
| `https://educacionbasica.sep.gob.mx/wp-content/uploads/2023/01/Anexo-Secundaria-FINAL.pdf` | **504** | Timeout; no se cita la tabla de organización de jornada |
| `https://educacionbasica.sep.gob.mx/segunda-sesion-ordinaria/` | **521** | No disponible |
| `http://www.seiem.edu.mx/web/sites/seiem.gob.mx/pdf/CARGA%20HORARIA%20SECUNDARIA%202022%20PDF%20.pdf` | **504** | Timeout; no se transcribe carga horaria por asignatura |
| `https://usicamm.sep.gob.mx/usicamm_dsk08/2026-2027/compilacion/EB/Acuerdo_PromocionHrsAdc_EB.pdf` | **504** | Timeout; no se verifican reglas vigentes de horas adicionales |
| `https://www.gob.mx/cms/uploads/attachment/file/570784/Educacion_Secundaria.pdf` | **504** | Timeout |
| `https://www.planeacion.sep.gob.mx/Doc/CalendarioEscolar/calendario_escolar_2026_2027.pdf` | **501** | Método no implementado por el servidor |
| `http://transparencia.sepen.gob.mx/1/manuales/SEPEN_MANUAL_34_20170908.pdf` | **504** | Timeout; *Manual de Organización de la Escuela de Educación Secundaria* no leído |

**Ya registradas como no verificables en [`docs/CASOS-REALES.md`](CASOS-REALES.md) y [`data/real/fuentes_capacidad.md`](../data/real/fuentes_capacidad.md)** (no reintentadas en esta sesión, se respetan sus códigos): ENP 8 Prepa 8 PDF (**504**), EPO 34 (**521**), EPO anexa a la Normal de Cuautitlán Izcalli (**521**), `consulta.siiau.udg.mx` (**504**), SIGED SEP (`escuelas.html`, `estadistica_educativa.html`, `sigedqa`: **521**), `webserver1.siiaa.siu.buap.mx` (**504**), fichas de disponibilidad de CONALEP (**403** y **404**), `principales_cifras_2024_2025.pdf` (**504**).

---

## Índice de fuentes verificadas (HTTP 200, contenido leído)

**Leídas en esta investigación (22):**

| ID | Documento | URL |
|---|---|---|
| [V1] | UNAM FI · SSA, *Horarios de Asignaturas* | `https://www.ssa.ingenieria.unam.mx/horarios.html` |
| [V2] | UNAM FI · SSA, *Programación CTP intersemestral 2027-1* | `https://www.ssa.ingenieria.unam.mx/programacion_ctp.html` |
| [V3] | UNAM FI · SSA, *Guía Escolar 2027-1* (actualización 4 sep 2026) | `https://escolar.ingenieria.unam.mx/_adicionales/escolar/Guia_2027-1%20(ACTUALIZACION%20POR%20ACUERDO%20DE%20CONSEJO%20TECNICO).pdf` |
| [V4] | BUAP · DES, *Programación Académica* (portal que enlaza el PDF) | `https://des.buap.mx/?q=pdf/programaci%C3%B3n-acad%C3%A9mica` |
| [V5] | UNAM · ENP 9 «Pedro de Alba», *Reinscripciones 2025-2026* | `https://www.prepa9.unam.mx/alumno/info/Reinscripcion2026.pdf` |
| [V6] | UNAM · CCH, *Calendario escolar 2026-2027* (Gaceta) | `https://gaceta.cch.unam.mx/sites/default/files/2026-05/calendario-cch-2026-2027-gaceta.pdf` |
| [V7] | IPN · ESIQIE, *Convocatoria de reinscripciones 2026-2* | `https://www.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-2/convocatoria-26-2.pdf` |
| [V8] | UAEM · UAEM Temascaltepec, *Horario de clases 2024-A (salones)* | `https://cutemascaltepec.uaemex.mx/images/HORARIOS2024-A/HORARIO_DE_CLASES_2024_salones_1.pdf` |
| [V9] | UABC · FIAD, *Horarios 2027-1* | `https://fiad.ens.uabc.mx/horarios/index.php` |
| [V10] | UABC · FIAD, *Horarios de salones* (aSc EduPage) | `https://fiad.edupage.org/timetable/` |
| [V11] | Distribuidor mexicano de aSc, *aSc TimeTables* | `https://software.com.mx/produto/asc-timetables/` |
| [V12] | *aSc Horarios* (revendedor MX, mensaje contra Excel) | `https://aschorarios.com/` |
| [V13] | aSc Applied Software Consultants, *Página principal (es)* | `https://www.asctimetables.com/timetables_es.html` |
| [V14] | Demo del revendedor (`horariosmexico.edupage.org` → `aschorarios.edupage.org`) | `https://aschorarios.edupage.org/timetable/` |
| [V15] | EPO No. 87 (Edomex), *Horarios de entrada y salida* | `https://epoem87.wixsite.com/prepa87/horarios-de-entrada-y-salida` |
| [V16] | CONALEP CDMX · Coyoacán, *Horarios de clase 2026-2027* | `https://cdmx.conalep.edu.mx/coyoacan/horarios` |
| [V17] | CONALEP CDMX · Coyoacán, *Horario 1.er semestre matutino 2027-1* | `https://cdmx.conalep.edu.mx/coyoacan/sites/default/files/2027-1/PRIMEROS/1-MAT.pdf` |
| [V18] | CONALEP CDMX · Magdalena Contreras, *Calendario de trámites especiales 125-26* | `https://cdmx.conalep.edu.mx/magdacon/sites/default/files/2025-07/CALENDARIO%20TRAMITES%20ESPECIALES%2012526.pdf` |
| [V19] | CECyTE Guanajuato, *Horario de clases* (por grupo + croquis) | `https://sites.google.com/cecyteg.edu.mx/horariodeclases/p%C3%A1gina-principal` |
| [V20] | SEP, *Acuerdo número 98* (organización y funcionamiento de secundarias, DOF 1982) | `https://iebem.edu.mx/sites/iebem.edu.mx/files/ACUERDO%2098%20POR%20EL%20QUE%20SE%20ESTABLECE%20LA%20ORGANIZACION%20Y%20EL%20FUNCIONAMIENTO%20DE%20LAS%20ESCUELAS%20DE%20EDUCACION%20SECUNDARIA.pdf` |
| [V21] | SEP, *Reglamento de las Condiciones Generales de Trabajo del Personal de la SEP* (marco laboral histórico) | `https://itsanjuan.edu.mx/images/Docentes/reglamento_docentes_itsjr.pdf` |
| [V22] | UDG · SIIAU Escolar, *Horario del profesor* | `https://siiauescolar.siiau.udg.mx/wse/siphora.pcodigo` |

**Ya verificadas en `CASOS-REALES.md` y `fuentes_capacidad.md` (13 adicionales, HTTP 200):**

| ID | Documento | URL |
|---|---|---|
| [V23] | IPN · ESIQIE, *Convocatoria 2026-1* (CASOS F4) | `https://www.esiqie.ipn.mx/assets/files/esiqie/docs/inicio/banner/26-1/convocatoria-26-1.pdf` |
| [V24] | IPN · CECyT 7, *Horarios grupales 2026-1* (CASOS F5) | `https://www.cecyt7.ipn.mx/assets/files/cecyt7/docs/estudiantes/horarios-guias/horarios-2026-1.pdf` |
| [V25] | UDG · SIIAU, portal (CASOS F8) | `https://siiau.udg.mx/` |
| [V26] | UNAM · FM, *Relación de grupos* 2017, `CUPO = 40` (M2 F1) | `https://www.facmed.unam.mx/registro/regresa/docs/GrupoAsignHoraFecha.pdf` |
| [V27] | UNAM · FI, *Horarios del programa de Posgrado* 2026II (M2 F2) | `https://www.ingenieria.unam.mx/sistemas/docs/2026II/Horarios.pdf` |
| [V28] | IPN · CECyT 6, *Relación de horarios por grupo* 2025_2 (M2 F3) | `https://www.cecyt6.ipn.mx/assets/files/cecyt6/docs/estudiantes/25-2/horarios/grupo-completo-vespertino.pdf` |
| [V29] | UNAM · CCH Naucalpan, *Horarios y salones ETES 2027-1* (M2 F4) | `https://www.cch-naucalpan.unam.mx/mensajes/HorariosETES2027-1.pdf` |
| [V30] | UNAM · DGDC, *Renta de espacios* (M2 F5) | `https://www.dgdc.unam.mx/assets/pdfs/renta-de-espacios.pdf` |
| [V31] | UNAM · Facultad de Ciencias, *Auditorios y salas* (M2 F6) | `https://www.fciencias.unam.mx/vida-en-ciencias/instalaciones/cu/espacios/auditorios-y-salas` |
| [V32] | IPN · Difusión Cultural, *Nuestros Espacios* (M2 F7) | `https://www.ipn.mx/cultura/espacios/` |
| [V33] | SEP · DGB, *Anexo Instalaciones, Equipamiento y Material Didáctico* (RVOE 2025, plantilla vacía) (M2 F8) | `https://dgb.sep.gob.mx/storage/recursos/2025/01/FOvLdkK1Uv-Formato_Anexo_instalaciones_RVOE_2025.doc` |
| [V34] | UNAM · FI SSA, *Ubicación Salones y Laboratorios* (`Croquis_FI.pdf`) (M2 F9) | `https://www.ssa.ingenieria.unam.mx/rsc/salones/Croquis_FI.pdf` |
| [V35] | UNAM · FI CAE, *CTP intersemestral 2027-1* (M2 F10) | `https://escolar.ingenieria.unam.mx/ctp/` |

---

## Cierre

En México el horario no nace de un algoritmo: nace de **una encuesta, una convocatoria, una cita de 60 minutos, una firma de autorización y un parche de último momento**. El Excel y los PDFs son apenas la superficie visible de un proceso donde la autoridad real está repartida entre divisiones, jefaturas, departamentos académicos, subdirectores y consejos técnicos. Nuestro modelo no reemplaza ese entramado; le ofrece algo que hoy falta casi en todas partes: **una puerta de validación que detecta los 30 conflictos antes de publicar y un frente de alternativas factibles para que el decisor elija con evidencia**. Hasta que un plantel comparta matrícula, aforo de aulas, disponibilidad docente y equipamiento de un mismo lugar, esa promesa se demuestra sobre datos sintéticos —y decirlo así, sin disfrazarlo, es parte del trabajo.
