---
description: Informe diario de la sesión
---
Genera `<carpeta CV>/informes/informe_<hoy>.md` usando el seguimiento (`.venv/bin/python scripts/tracker.py list`) y `informes/lote_<hoy>.md`:

1. Ofertas nuevas encontradas en LinkedIn (nº y tabla con enlaces).
2. Ofertas descartadas y motivos (Easy Apply, antiguas, duplicadas, baja compatibilidad…).
3. Mejores 20 oportunidades (enlace y compatibilidad).
4. CV preparados (carpetas con `CV.pdf` y `CV_de_<Puesto>.docx`).
5. Candidaturas pendientes de aprobación.
6. Candidaturas enviadas hoy — separando **agente** y **Candidato (manual)**; solo las confirmadas.
7. Empresas contactadas.
8. Seguimiento: enviadas hace ≥ 7 días sin respuesta → acción propuesta; a los 21 días → "Sin respuesta".
9. Próximas acciones (incluye las carencias que más se repiten y qué aprender).

Muéstrame un resumen de 5–8 líneas.
