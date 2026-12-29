# Cómo presentar los datos del proyecto

Esta guía define qué mostrar en el portafolio/GitHub/demo para que un reclutador o una escuela entienda el valor en 30 segundos y pueda auditarlo en 5 minutos.

## Mensaje (storytelling)

1. **Gancho (dolor real):** en México los horarios se arman por oleadas/citas/Excel y se rompen (traslapes, vacantes, cambios tardíos).
2. **Conflicto:** 30 reglas duras + 6 objetivos que se pelean (no hay “horario perfecto”).
3. **Promesa honesta:** horario **auditable** (0 violaciones) + **menú** de compromisos (Pareto), no una caja negra.
4. **Prueba:** 485→0 violaciones, 10/10 semillas válidas, 4 MOEAs comparados, 31 corridas estadísticas + frente consolidado, kit replicable (hospital/exámenes).
5. **Límite:** datos sintéticos; datos reales MX fragmentados; modo sombra.

## Qué gráfico usar para cada dato

| Dato | Mejor visualización | Dónde está |
|---|---|---|
| 485 → 0 violaciones | Barras antes/después (rojo→verde) | `site/index.html` sección Impacto / README |
| 30 reglas H01–H30 | Tabla con semáforo (pasa/falla) | sitio + `docs/FORMULACION.md` |
| 6 objetivos en conflicto | Tarjetas + radar/tabla de trade-offs | sitio + `data/resultados.json` |
| Frente de Pareto | Dispersión 2D seleccionable (2 objetivos) | sitio (Pareto) + `data/resultados.json` |
| Comparación 4 MOEAs | Barras/tabla con HV, spacing, frente, tiempo | `data/benchmark_moea.json` |
| Robustez estadística (>=31) | Caja/intervalo por algoritmo (mediana, IQR, min/max) + tabla | `data/benchmark_moea_31.json` + `docs/MOEAS.md` |
| Frente consolidado | Dispersión de soluciones no dominadas (unión filtrada) | `data/benchmark_moea_31_frente_consolidado.csv` |
| Horario real generado | Rejilla semanal por turno/aula/docente | sitio + exportación CSV/ICS/HTML |
| Carga docente | Tabla/barras de bloques por docente | `carga_por_actor.csv` |
| Datos reales MX | Tarjetas por fuente (qué trae / qué falta) | `data/real/puente_mexico.json`, sitio |

## Archivos de datos (fuente de verdad)

| Archivo | Qué contiene | Formato |
|---|---|---|
| `data/resultados.json` | Corrida base: métricas, frente, validación | JSON |
| `data/benchmark_semillas.json` | 10 semillas, 0 violaciones | JSON |
| `data/benchmark_moea.json` | 4 MOEAs, 1 corrida comparativa (presupuesto igual) | JSON |
| `data/benchmark_moea_31.json` | >=31 corridas por algoritmo + resumen estadístico + frente consolidado | JSON |
| `data/benchmark_moea_31_corridas.csv` | Una fila por corrida (para Excel/graficar) | CSV |
| `data/benchmark_moea_31_frente_consolidado.csv` | Soluciones no dominadas del frente consolidado | CSV |
| `data/real/puente_mexico.json` | 11 fuentes MX, cobertura y brecha | JSON |
| `kit/ejemplos/*.json` | Instancias replicables (hospital/exámenes) | JSON |

## Regla de presentación

Nunca mostrar una métrica sin su contexto: semilla, presupuesto, instancia, y si la cifra es determinista o depende de reloj. Las cifras volátiles se leen del JSON, no se hardcodean en el README.
