---
description: Registra una candidatura que he enviado yo por mi cuenta (para no repetirla)
argument-hint: <URL de la oferta, o "Empresa - Puesto">
---
Candidatura enviada por mí: $ARGUMENTS

1. Si es una URL, ábrela y saca empresa, puesto, ubicación y fecha de publicación.
2. `.venv/bin/python scripts/tracker.py exists --empresa "..." --puesto "..." --url "..."`. Si ya existe → dime en qué estado está y actualízala a "Candidatura enviada" si procede (`tracker.py update <ID> --estado "Candidatura enviada"`).
3. Si no existe: `.venv/bin/python scripts/tracker.py manual --empresa "..." --puesto "..." --url "..." --ubicacion "..." --publicada AAAA-MM-DD`
4. Pregúntame si quiero que guarde el texto de la oferta en su carpeta (`carpeta_cv.py nueva`) para preparar la entrevista.
