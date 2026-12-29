# Seguridad

Este proyecto es un prototipo de optimización de horarios (código local, sin servicio en producción).

## Reportar un problema de seguridad

Si encuentras una vulnerabilidad (por ejemplo, ejecución de código insegura al leer archivos, inyección en exportaciones, o exposición de datos), **no abras un issue público con detalles explotables**.

- Contacta al mantenedor por mensaje privado en GitHub (o por el canal indicado en el perfil del repo).
- Incluye: descripción, pasos para reproducir, impacto y, si puedes, una propuesta de mitigación.

## Alcance y prácticas

- Los CSV/JSON de entrada se tratan como datos no confiables: el importador/exportador escapan fórmulas CSV y HTML.
- No se deben incluir secretos (`.env`, tokens, credenciales) en el repo; `.gitignore` ya excluye archivos locales sensibles comunes.
- Los datos reales deben estar anonimizados y con procedencia (`data/real/README.md`).
