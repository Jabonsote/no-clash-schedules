# Tutorial: cómo usarlo en una escuela (o en otro horario real)

> Guía corta, honesta y práctica. No necesitas saber optimización para probar el flujo; sí necesitas los datos mínimos de tu plantel.

## La idea en una frase

Traes el horario y las reglas de tu escuela en un archivo sencillo, el sistema busca horarios que **no rompan reglas duras** y te muestra un **menú de opciones** (frente de Pareto) para que la coordinación elija el compromiso.

## ¿Qué datos necesito?

Piensa en cuatro listas. Puedes empezar en Excel y exportar a CSV/JSON.

| Lista | Ejemplo | Campos mínimos |
|---|---|---|
| Recursos | aulas, laboratorios, quirófanos | nombre, capacidad, sede/edificio, equipamiento |
| Personas que imparten | docentes, médicos | nombre, disponibilidad, tope de horas |
| Grupos/participantes | 2°A matutino, equipo de guardia | nombre, turno, tamaño |
| Tareas/sesiones | Matemáticas 5 h/semana, guardia nocturna | qué, quién, para quién, cuántas horas, qué recurso necesita |

Formato de ejemplo (JSON, kit reutilizable): `horarios_pareto/kit/ejemplos/hospital_guardias.json` y `examenes_aulas.json`.

### Formato mínimo (esquema)

```json
{
  "name": "Mi plantel",
  "domain": "prepa",
  "days": ["Lun","Mar","Mie","Jue","Vie"],
  "turnos": {"M": {"label":"Matutino","blocks":[0,1,2,3,5,6,7,8]}},
  "block_times": [["07:00","07:50"], ["07:50","08:40"]],
  "resources": [{"id":"A1","name":"Aula 1","capacity":35,"site":"A","turno":"M"}],
  "actors": [{"id":"D1","name":"Docente 1","max_blocks_day":5,"max_blocks_week":20,"home_site":"A"}],
  "participants": [{"id":"G1","turno":"M"}],
  "tasks": [{"id":"MAT1","label":"Matemáticas","actor_id":"D1","participant_ids":["G1"],"turno":"M","enrollment":30,"sessions":[{"id":"S1","duration":1}]}]
}
```

Regla de oro: **no inventes datos**. Si no tienes aforo real, disponibilidad o equipamiento, decláralo como faltante; el sistema lo marca en la brecha (ver `docs/PUENTE-REAL-MEXICO.md`).

## Paso a paso (modo sombra, recomendado)

1. **Exporta tu horario actual** (aunque sea en Excel) y la lista de aulas/docentes/grupos.
2. **Mapea columnas** con el importador: `python3 -m horarios_pareto.importador data/real/unam_fi_2027_1.csv` (ejemplo real).
3. **Ejecuta el kit** con un ejemplo parecido al tuyo:
   ```bash
   python3 -m horarios_pareto.kit horarios_pareto/kit/ejemplos/hospital_guardias.json --out /tmp/resultado.json
   ```
4. **Revisa el reporte**: `horario_por_recurso.csv` (para la coordinadora), `carga_por_actor.csv` (carga docente), `horario.ics` (calendario), `reporte.html` (resumen).
5. **Modo sombra 1 semana**: compara el horario actual vs la propuesta sin publicarla. Mira el diff de movimientos y la bitácora.

## Cómo leer los resultados

- **0 violaciones H01–H30** = el horario respeta todas las reglas duras (no hay choques, no se rebasa aforo, etc.). Si no es 0, no se publica.
- **Frente de Pareto** = varias opciones válidas. Ejemplo: la opción A reduce huecos de alumnos; la opción B reduce traslados. La coordinación elige.
- **HV / spacing** = métricas técnicas para comparar algoritmos (no para decidir el horario de una escuela).

## Límites honestos

- Este demo usa una instancia sintética; para un plantel real faltan matrícula, aforo por aula, disponibilidad docente y equipo en una misma fuente.
- No sustituye a sistemas escolares en producción (inscripciones, suplencias, publicación oficial).
- El modo recomendado es **paralelo/sombra**: nunca reemplazar el horario oficial sin revisión humana.
