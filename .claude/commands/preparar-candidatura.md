---
description: Prepara CV (CV.pdf + CV_de_<Puesto>.docx), carta y respuestas para una oferta
argument-hint: <ID del seguimiento o URL de LinkedIn>
---
Oferta: $ARGUMENTS

1. Relee el seguimiento (`.venv/bin/python scripts/tracker.py exists ...`). Si ya está **enviada** (por mí o por ti) → para y avísame.
2. Abre la oferta en LinkedIn. Confirma: no es Easy Apply, fecha ≤ 7 días, sigue activa. Si es nueva, regístrala con `tracker.py add`.
3. Crea su carpeta: `.venv/bin/python scripts/carpeta_cv.py nueva --empresa "<Empresa>" --puesto "<Puesto>"`. Dentro:
   - `Oferta.md`: URL de LinkedIn, URL de la web de solicitud de la empresa, empresa, puesto, ubicación, modalidad, fecha de publicación, salario y **texto íntegro** de la descripción.
   - `notas_agente/analisis.md`: requisitos obligatorios/deseables → ✅ respaldado (cita la línea del CV maestro) / ⚠️ parcial / ❌ no. Puntuación, keywords ATS, carencias y cómo tratarlas en la entrevista.
   - `notas_agente/keywords.txt`: palabras clave de la oferta marcadas `*` / `+` / `-` según `CLAUDE.md`.
   - `notas_agente/cv.md`: copia de `perfil/cv_maestro.md` adaptada: titular, resumen orientado al puesto (3–4 líneas), competencias reordenadas, viñetas relevantes primero, recorta lo irrelevante (1–2 páginas), vocabulario de la oferta **solo si describe algo que realmente hago**. Idioma = el de la oferta. Nada inventado.
   - `notas_agente/carta.md` (si la piden o aporta): 180–250 palabras, específica para esa empresa, 2–3 logros cuantificados conectados con sus requisitos, sin clichés.
   - `notas_agente/respuestas.md`: respuestas previsibles del formulario usando solo `perfil/respuestas.md`; lo que falte → `PREGUNTAR`.
4. Genera los documentos:
   - `.venv/bin/python scripts/generar_cv.py "<carpeta>/notas_agente/cv.md" --puesto "<Puesto>"` → `CV_de_<Puesto>.docx` + `CV.pdf`
   - si hay carta: `.venv/bin/python scripts/generar_cv.py "<carpeta>/notas_agente/carta.md" --carta` → `Carta.pdf`
5. Controles antes de dar por buena la candidatura (corrige y repite hasta que pasen):
   - **Veracidad:** relee `cv.md` y `carta.md` contra `perfil/cv_maestro.md`; cero afirmaciones sin respaldo.
   - **Palabras clave:** `.venv/bin/python scripts/keywords_ats.py "<carpeta>/notas_agente"` → imprescindibles 100 %, respaldadas ≥ 80 %, ninguna `-` en el CV.
   - **Estilo humano:** revisa CV, carta y respuestas con la lista de "estilo típico de IA" de `CLAUDE.md`; reescribe lo que suene genérico. La carta debe contener al menos un detalle que solo valga para esta empresa.
   Si cambias `cv.md` después de generar el Word/PDF, vuelve a ejecutar `generar_cv.py`.
6. `.venv/bin/python scripts/tracker.py update <ID> --estado "Pendiente de aprobación" --cv "<nombre carpeta>"`
7. Resumen para mí: puntuación, cobertura de palabras clave, 3 cambios clave del CV, carencias, preguntas pendientes, ruta de la carpeta.
