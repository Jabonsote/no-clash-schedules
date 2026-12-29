# Pitch: vender un horario que se pueda defender el lunes

> **La frase que resume este proyecto:** no prometo el horario perfecto; prometo un horario
> auditable con **0 violaciones** y un menú de compromisos explicables, repetible y portable
> a otros dominios.
>
> Si solo tienes 30 segundos, lee del gancho a la promesa. Si tienes una entrevista, salta
> al final: ahí están los comandos exactos de la demo en vivo.

## 1. Gancho (30 s): así se arma hoy un horario en México

**1 de julio, mediodía.** La Facultad de Ingeniería de la UNAM publica grupos y horarios
programados. Los arma cada División Académica, «pudiendo realizar cambios en cualquier
momento». Los salones definitivos llegan hasta el **15 de agosto**, ya inscritos los
alumnos. Y la propia página lo dice sin anestesia: *«Para los cambios de último momento, no
se validan los posibles traslapes de horario»*; verificar queda bajo responsabilidad del
alumno.

**Ese mismo mes, en el IPN.** La convocatoria de ESIQIE pide llevar **varias propuestas
completas de horario** porque, abierta la cita, solo hay **60 minutos** para reinscribirse
sin traslape ni sobrecupo. Teoría y laboratorio se inscriben en sistemas distintos (SAES y
LABSYS) pero deben coincidir en el mismo grupo, sin excepción.

**Ya en clases, en CONALEP Coyoacán.** El horario publicado del grupo 101 de primer semestre
lista frente a una materia la palabra **`VACANTE 17`**: horas lectivas en el PDF, docente
aún sin asignar.

**Y en una secundaria de la SEP.** El Acuerdo 98 pone nombre y apellido al oficio: el
**subdirector de cada turno** «formula horarios para el desarrollo de todas las actividades
escolares», con dos turnos encadenados y un Consejo Técnico que sesiona sin suspender
clases. La herramienta de autoría no está documentada públicamente; el Excel es el punto de
partida que describe el propio mercado de software escolar en México (*«deja de hacer
horarios en Excel»*), no un documento oficial de la SEP.

**Por qué se rompe el lunes.** Porque el horario no se publica una sola vez: sale por
oleadas, se parchea a mano, se cruza entre vistas (grupo, salón, docente, carga) y la
validación de traslapes se delega en quien menos control tiene: el alumno. Un cambio de
último momento no mueve una celda; desordena toda la semana. El recorrido completo, con 35
documentos públicos verificados, está en
[COMO-SE-HACEN-HORARIOS-MEXICO.md](COMO-SE-HACEN-HORARIOS-MEXICO.md) y
[CASOS-REALES.md](CASOS-REALES.md).

## 2. El conflicto real: no es «asignar materias»

Si esto fuera solo «poner cada materia en una casilla», un sudoku bastaría. No basta. Hay
**30 reglas innegociables** (`H01`–`H30`) que no se rompen ni en silencio ni «porque ya
era lunes»: sin traslape de aula, docente, grupo ni alumno; aforo suficiente; laboratorio
con dos bloques contiguos y su equipo; disponibilidad y carga docente; buffer entre turnos;
un aula de respaldo por edificio y bloque; días sin clase; eventos que bloquean franjas sin
liberar el plantel. Encima compiten **6 objetivos** (`O1`–`O6`): huecos del alumno,
preferencias docentes, traslados entre edificios, equidad de carga, eficiencia de salas y
fragilidad ante imprevistos.

**La analogía:** esto es como organizar el comedor de un plantel para 220 personas en dos
turnos. Las mesas no se duplican, el cocinero no puede estar en dos fogones a la vez, el
grupo de limpieza entra apenas sale el primer turno y hay que dejar una mesa libre por si se
rompe una. Si llenas todos los lugares, no queda respaldo; si dejas holgura, «desperdicias»
capacidad. Si abres una optativa nueva para no dejar a nadie sin oferta, necesitas un
docente con carga disponible, un aula con el equipo adecuado y un mínimo de alumnos para que
el grupo no se caiga. **Abrir optativas y no sobrecargar docentes se pelean.** Por eso no
existe «el horario perfecto»: existe un **menú de horarios válidos** y una decisión humana
sobre qué compromiso conviene hoy.

## 3. La promesa honesta

> **No prometo el horario perfecto; prometo un horario auditable con 0 violaciones y un menú
> de compromisos explicables, repetible y portable a otros dominios.**

- **Auditable:** cada solución pasa `validator.validate()` sobre las 30 reglas y entrega `counts` por regla. Si una se rompe, se dice dónde y cuántas veces; nunca se relaja una dura en silencio.
- **Explicable:** el frente de Pareto no impone un ganador; muestra alternativas válidas con sus seis objetivos y la narración solo cita cifras ya validadas. *El código calcula y audita; el modelo solo pronostica matrículas; el LLM solo narra lo ya validado.*
- **Repetible y portable:** se puede medir bit a bit y la maquinaria está separada del vocabulario escolar.

## 4. Qué se construyó y por qué gana (sin humo)

El paisaje es enorme: **FET** (libre, AGPL-3.0, décadas de constraints con pesos 0–100 %),
**UniTime** (Apache 2.0, campus complejo, soluciones parciales factibles), **aSc
TimeTables** (propietario, «más de 5,000,000 de posibilidades», miles de escuelas y soporte
en México), **Timefold** (Apache 2.0, *score* declarativo e integración en producción
Java/Quarkus). Son mejores para **operar** una institución; este proyecto no compite con
eso. Gana en otra cosa: **la calidad de la evidencia**. Reúne en un solo lugar *factibilidad
certificada → frente Pareto multiobjetivo → repetibilidad medida*, y publica también lo que
falló. Comparativa verificada en [REFERENCIAS-Y-ADAPTACION.md](REFERENCIAS-Y-ADAPTACION.md).

| Qué se construyó | Evidencia verificable | Por qué importa frente a los otros |
|---|---|---|
| **30 reglas duras + validador** | **485 → 0 violaciones** (`seed=42`, CP-SAT `FEASIBLE`), frente de 42 alternativas en [resultados.json](../data/resultados.json) | Timefold declara 3 duras + 3 blandas en su quickstart; FET y aSc ponderan o cierran el motor. Aquí la frontera entre innegociable y negociable está escrita y se audita por regla. |
| **4 MOEAs a presupuesto igual** | NSGA-II, NSGA-III, RVEA y MOEA/D: **120 evaluaciones cada uno** sobre 9 semillas factibles idénticas; `hv_2d` 0.530572–0.530573, frentes 5–8, **0 violaciones** ([MOEAS.md](MOEAS.md)) | No se dice «NSGA-II gana»: se publica el empate y que la calidad depende más de la semilla CP-SAT/LNS que del MOEA. |
| **Determinismo medido** | `evaluaciones`: **3/3 bit a bit idénticos** (160 evaluaciones, frente 18) vs `reloj`: **1/3 idénticos** ([DETERMINISMO.md](DETERMINISMO.md)) | «Fijar la semilla» no basta cuando el corte es por `time.monotonic()`. El diagnóstico y la migración aditiva están documentados. |
| **Robustez multi-semilla** | **10/10 semillas con 0 violaciones** ([VALIDACION.md](VALIDACION.md)); DL **descartado en 10/10** | Un solo resultado favorable no prueba nada; tampoco un resultado negativo se esconde. |
| **Kit reutilizable** | Guardias hospitalarias y exámenes en aulas: **0 violaciones en las 30 reglas**, frentes de 46 y 43 soluciones ([KIT-REUTILIZABLE.md](KIT-REUTILIZABLE.md)) | El patrón sale de la escuela sin heredar sus cifras: el dominio aporta JSON, el motor aporta auditoría. |
| **Procedencia pública mexicana** | **11 fuentes** por separado, **117 filas tabulares** (57 UNAM FI, 60 cupo UNAM FM) y **10 ítems de brecha** ([PUENTE-REAL-MEXICO.md](PUENTE-REAL-MEXICO.md)) | No se mezclan planteles ni se inventa una `SchoolInstance` con campos que la fuente no publica. |
| **Resultados negativos publicados** | MLP sin ventaja sobre LightGBM (`uses_dl=False`), RL no aplicado, LLM solo narración, `hv_6d=None` ([DECISIONES.md](DECISIONES.md)) | La madurez de un portafolio se mide por lo que se atreve a decir «no funcionó». |

## 5. Prueba de valor para una escuela: una semana en modo sombra

No pedimos migrar, cambiar el proceso ni publicar un horario nuevo. Proponemos una prueba de
una semana:

1. **Traer el Excel vigente** (horario por grupo, docente y salón), sin nombres de alumnos y con docentes anonimizados a `DOC-###`.
2. **Auditoría de reglas:** pasarlo por `validator.validate()` y entregar el conteo `H01`–`H30`: qué se rompe hoy, cuántas veces y en qué bloques.
3. **Correr en paralelo, sin publicar:** construir el frente de alternativas válidas con los datos que el plantel sí tenga y declarar por escrito los campos faltantes, con el esquema de [PUENTE-REAL-MEXICO.md](PUENTE-REAL-MEXICO.md).
4. **Comparar con evidencia:** frente vs. horario vigente, **diff de movimientos** y **carga docente** antes y después, con los seis objetivos en la mesa.
5. **Decidir:** la coordinación elige una alternativa, solo el diagnóstico o ninguno. La autoridad sigue siendo humana; el modelo propone y audita, no firma.

Es el modo sombra del backlog de [REFERENCIAS-Y-ADAPTACION.md](REFERENCIAS-Y-ADAPTACION.md)
(P0·3), no un producto desplegado.

## 6. Objeciones y límites: vender sin mentir

- **«¿Corriste un horario real?» No.** La instancia optimizada es **100 % sintética** (`seed=42`: 26 grupos, 61 sesiones, 220 alumnos, 14 docentes, 11 aulas). La «línea base» de 485 violaciones es un greedy inválido creado para exponer fallos, no el horario de una escuela.
- **«¿Y los datos públicos mexicanos?» Existen, pero fragmentados.** Se verificaron 11 fuentes de UNAM, IPN y SEP, pero **matrícula real por grupo, aforo por aula de docencia, disponibilidad docente y equipamiento no son públicos para un mismo plantel**. `CUPO=40` de UNAM FM no es matrícula ni aforo; los aforos publicados son de auditorios. Hoy no hay una `SchoolInstance` real sin inventar campos.
- **«¿Hay convenio o validación institucional?» No.** Ninguna institución ha autorizado ni validado este trabajo.
- **«¿Reemplaza a UNTIS o a aSc en producción?» No.** No hay inscripciones, sustituciones diarias, publicación a familias, soporte ni integración con control escolar. FET, UniTime, aSc y Timefold ganan en operación real; aquí se gana en evidencia.
- **«¿Y deep learning / RL / LLM?» No están listos para decidir.** El MLP no superó a LightGBM en ninguna semilla; RL carece de simulador calibrado y no garantiza 0 violaciones; el LLM solo narra cifras validadas con sello de `grounding`.
- **«¿Es determinista en producción?» A medias.** El modo `evaluaciones` (3/3) es un módulo paralelo de evidencia; `optimizer.optimize()` todavía corta por reloj (1/3). La migración está documentada, no aplicada.
- **«¿El kit ya sirve en hospitales?» Es un patrón, no una validación.** Las dos plantillas son sintéticas y ninguna cifra de esta prepa se transfiere sin medir de nuevo.

## 7. Cierre y CTA: qué se muestra en vivo

En una entrevista, la historia se cuenta en tres pantallas y estos comandos:

```bash
# 1) La promesa: 485 → 0 violaciones y el frente de Pareto (JSON ya generado)
python3 -m horarios_pareto.pipeline
# 2) La evidencia que nadie más publica junto
python3 -m horarios_pareto.moea_benchmark
python3 -m horarios_pareto.determinista
# 3) El puente real y la portabilidad del patrón
python3 -m horarios_pareto.puente_mexico
python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out hospital-horario.json
# Demo interactiva (8 pestañas) y batería sin red
streamlit run horarios_pareto/app.py
python3 -m pytest tests/ -q
```

(`python3 -m horarios_pareto.benchmark_semillas` reproduce las 10 semillas; tarda varios
minutos, así que en la entrevista se lee `data/benchmark_semillas.json` y se ejecuta
aparte.)

**Siguiente paso concreto para un plantel interesado:** autorizar una prueba en modo sombra
de una semana y entregar cinco cosas anonimizadas —catálogo de aulas con aforo y equipo,
matrícula entera por grupo, horario vigente, disponibilidad y carga docente, y
reglas/eventos propios—. Con eso se puede decir, por primera vez y con números del plantel,
cuántas reglas se rompen hoy y qué alternativas válidas existían. Si hoy no se puede
compartir nada de eso, el primer entregable sigue siendo igual de útil: **la auditoría del
Excel vigente, sin publicar ni migrar nada.**

*Storytelling con evidencia: cada cifra apunta a un JSON o a un documento del repositorio, y
cada límite está escrito antes de que alguien lo descubra. Guion completo y comandos en
[../README.md](../README.md).*
