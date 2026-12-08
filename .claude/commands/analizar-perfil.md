---
description: Diagnóstico del perfil, ranking de puestos y palabras clave ATS (primera tarea)
---
Lee `perfil/cv_maestro.md` y `perfil/preferencias.yaml`. Actúa como recruiter senior IT exigente.

Ejecuta `.venv/bin/python scripts/carpeta_cv.py` y entrega en `<carpeta CV>/informes/analisis_perfil.md`:

1. **Diagnóstico**: experiencia real (años totales y años en IT técnico, por separado y sin inflar), stack, sectores, puntos fuertes, carencias, y posicionamiento honesto (Junior/Mid) en Alemania y España.
2. **Ranking de puestos** (hasta 50, pero solo los que encajen de verdad; probablemente 25–35). Tabla con: puesto EN, equivalente ES, nivel, % adecuación, experiencia que lo justifica, tecnologías que piden, keywords ATS, carencias, salario bruto anual estimado (solo si encuentras datos fiables con búsqueda web; cita la fuente; si no, "sin dato fiable"), sectores/empresas típicos.
3. **Palabras clave ATS**: (a) las que ya tengo respaldadas, (b) las que piden mucho y no tengo → plan de aprendizaje corto (p. ej. Terraform, Kubernetes, Ansible, Azure, CI/CD), sin añadirlas al CV.
4. **Recomendación de foco**: 3–4 familias de puestos donde tengo más probabilidad de entrevista, y qué términos de búsqueda de LinkedIn poner en `perfil/preferencias.yaml` (sección `linkedin.busquedas`) → propón el cambio y aplícalo si te lo apruebo.
5. Lista de dudas para mí (lo marcado como PENDIENTE DE VERIFICAR en el CV maestro y lo que falte en `perfil/respuestas.md`).

Después genera el CV maestro en Word: `.venv/bin/python scripts/generar_cv.py perfil/cv_maestro.md --maestro` (queda en la carpeta CV).
