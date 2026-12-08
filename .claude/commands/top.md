---
description: Muestra las 20 ofertas más compatibles que aún no se han enviado
argument-hint: "[número, por defecto 20]"
---
Número de ofertas: $ARGUMENTS (si está vacío, 20).

1. `.venv/bin/python scripts/tracker.py top --n <número> --guardar`
2. Muéstrame la tabla en el chat, de mayor a menor compatibilidad, añadiendo para cada una una línea de "por qué encaja" y la principal carencia (léelas de `notas_agente/analisis.md` si existe; si no, de la oferta).
3. Señala las que lleven más de 5 días publicadas (conviene darse prisa) y las que ya estén preparadas pendientes de aprobación.
4. Pregunta qué quiero hacer: `preparar …`, `apruebo …` o nada.
