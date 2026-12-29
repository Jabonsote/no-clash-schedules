# Contribuir

Gracias por el interés. Este repo es un **prototipo de portafolio** (demo técnica), así que las contribuciones más útiles son las que mejoran la claridad, la reproducibilidad o la utilidad real.

## Antes de abrir un cambio

- Lee el [README](README.md) y la [definición del problema](docs/DEFINICION-DEL-PROBLEMA.md).
- Respeta el contrato de dominio en `horarios_pareto/domain.py` y los contratos `CONTRATO*.md` (no romper APIs sin actualizar tests/docs).
- No agregues datos personales reales. Los datos públicos deben ir anonimizados y con procedencia en `data/real/README.md`.

## Desarrollo local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m ruff check .
python -m horarios_pareto.build_site
```

## Buenas prácticas del proyecto

- **Reglas duras = validador determinista.** Nunca “arreglar” una violación relajando `validator.py` en silencio.
- **Sin humo:** si un modelo (ML/DL/MOEA) no gana, se reporta el resultado negativo.
- **Storytelling honesto:** toda cifra en README/docs debe salir de un JSON/artefacto reproducible o declararse como sintética.
- **Reproducibilidad:** fija semilla; documenta presupuesto (evaluaciones/tiempo) y limitaciones.
- **Sin PII:** no nombres reales, correos, matrículas ni datos sensibles.

## Pull requests

1. Crea una rama desde `main`.
2. Incluye tests para el comportamiento nuevo/corregido.
3. Pasa `pytest -q` y `ruff check .`.
4. Describe el cambio, el porqué y cómo se verificó (comandos/salida).
