# Contrato Nivel 8 (congelado) — Perfiles en el solver y salidas útiles

Extiende los contratos anteriores. No modificar `domain.py`, contratos previos ni archivos de otros agentes.

## Agentes y archivos propios

| Agente | Archivos |
|---|---|
| Q1 · Perfiles en CP-SAT | `horarios_pareto/optimizer.py` (parámetro opcional `perfil`), `tests/test_perfiles_solver.py` |
| Q2 · Exportación útil | `horarios_pareto/exportacion.py`, `horarios_pareto/kit/cli.py` (flag `--exportar-dir`), `tests/test_exportacion.py`, `docs/EXPORTACION.md` |

## Q1 · Perfiles conectados al modelo CP-SAT
- Añadir `perfil: dict | PerfilReglas | None = None` a `build_cpsat_feasible(...)` y
  `optimize(...)` **al final de la firma**, con `None` por defecto → comportamiento idéntico
  a hoy (los 199+ tests no deben cambiar).
- Cuando se pasa un perfil válido (`perfiles.validar_perfil` / `cargar_perfil`), el modelo
  CP-SAT debe respetar los parámetros que afectan factibilidad:
  `max_blocks_day`, `max_blocks_week`, `min_free_rooms`, `buffer_turnos`,
  `max_daily_student_blocks`, `max_daily_group_sessions`, `max_daily_room_blocks`,
  `max_daily_lab_sessions`, `min_free_days_professor`, `max_daily_professor_building_changes`;
  y **no generar restricciones** para reglas listadas en `reglas_despachadas`.
- Toda solución devuelta se verifica con `validate(..., perfil=perfil)` → 0 violaciones
  activas. Rechazar perfiles inválidos con `ValueError` explícito.
- Verificar en tests con `perfil_por_defecto("hospital")` y `perfil_por_defecto("examenes")`
  sobre `horarios_pareto/kit/ejemplos/hospital_guardias.json` y `examenes_aulas.json`
  (vía `kit.adaptar`), comparando contra `perfil=None` y demostrando que el perfil cambia
  el espacio factible/oferta sin romper la auditoría.
- **Storytelling** en docstring del módulo: «el perfil no es un adorno del auditor: cambia
  las reglas con las que el solver construye el horario».

## Q2 · Exportación útil para personas reales
```python
def exportar_salidas(schedule: Schedule, instance: SchoolInstance, directorio: str | Path,
                     *, titulo: str = "Horario generado", perfil: str = "",
                     diff: list[dict] | None = None) -> dict[str, str]
```
Genera en `directorio` (crea si falta), devolviendo `{nombre_archivo: ruta}`:
1. `horario_por_recurso.csv`: una fila por sesión ordenada por recurso→día→bloque, con
   cabeceras legibles (Recurso, Sede, Día, Bloque, Hora, Tarea/Asignatura, Grupo, Actor,
   Participantes, Turno). **Escapar CSV formula injection** (`=`, `+`, `-`, `@`).
2. `carga_por_actor.csv`: filas por actor con bloques por día (Lun–Vie), total semanal,
   número de sedes y cambios de sede; útil para revisar sobrecarga real.
3. `horario.ics`: calendario iCalendar RFC 5545 válido con `VEVENT` por sesión,
   `DTSTART`/`DTEND` sobre una semana de referencia lunes, `SUMMARY`, `LOCATION`,
   `DESCRIPTION`; líneas plegadas a 75 octetos y escapado de `,;\\` y newlines.
4. `reporte.html`: página autocontenida (sin CDN ni fetch) con storytelling: gancho,
   KPIs (sesiones, recursos, actores, violaciones 0, perfil), tabla de asignaciones y
   tabla de `diff` si se pasa; texto escapado con `html.escape`, responsive y sobria.
- Integrar en `horarios_pareto/kit/cli.py`: flag `--exportar-dir <carpeta>` que llama a
  `exportar_salidas` con el `Schedule` y la `SchoolInstance` ya resueltos (sin cambiar el
  comportamiento por defecto ni la API `ejecutar`).
- `docs/EXPORTACION.md`: storytelling «un solver no termina en un JSON: termina en el CSV
  que la coordinadora abre, el calendario que importa al celular y el reporte que firma»;
  campos de cada archivo, cómo usarlo desde el kit, límites (semana genérica en `.ics`,
  sin nombres reales en los ejemplos).
- Tests: los 4 archivos se generan y son válidos (CSV parseable, `.ics` con `BEGIN:VCALENDAR`/
  `END:VCALENDAR` y nº de `VEVENT` = nº de sesiones, HTML sin `<script>` ni CDN),
  escaping de fórmulas y caracteres especiales, `diff` aparece en el HTML,
  integración `--exportar-dir` en el CLI del kit; sin red.
- `ruff check` limpio y tests en verde.

## Reglas comunes
Storytelling siempre, español en docs/UI, identificadores en inglés, sin `git init`,
sin PII, sin cifras inventadas.
