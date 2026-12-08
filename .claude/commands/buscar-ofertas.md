---
description: Busca en LinkedIn ofertas de los últimos 7 días SIN Easy Apply, las puntúa y las registra
---
Solo LinkedIn. Usa Claude in Chrome con mi sesión iniciada.

1. `.venv/bin/python scripts/carpeta_cv.py` → apunta la ruta de la carpeta CV.
2. `.venv/bin/python scripts/tracker.py list` → carga lo que ya está en el seguimiento (incluidas mis candidaturas manuales).
3. (Opcional pero recomendado) Abre https://www.linkedin.com/my-items/saved-jobs/?cardType=APPLIED y anota las ofertas que figuran como solicitadas; si alguna no está en el seguimiento, regístrala con `.venv/bin/python scripts/tracker.py manual --empresa ... --puesto ... --url ...`.
4. `.venv/bin/python scripts/linkedin_busqueda.py` → URLs de búsqueda (últimos 7 días, más recientes primero).
5. Recorre cada búsqueda **a ritmo humano**, como máximo las 2 primeras páginas de resultados. Para cada tarjeta:
   - Descarta sin abrir si el título está en `excluir_titulo`, la empresa en `excluir_empresas`, o la tarjeta ya muestra "Easy Apply" / "Solicitud sencilla" / "Einfach bewerben" o "Applied" / "Solicitado".
   - Comprueba duplicado: `.venv/bin/python scripts/tracker.py exists --empresa "..." --puesto "..." --url "<url linkedin>"`. Si existe → saltar.
   - Abre la oferta. **Verifica**: botón de solicitud externa (Apply/Solicitar con icono de enlace externo, no Easy Apply), fecha de publicación ≤ 7 días ("hace 3 días", "1 week ago" = límite → descarta si no es seguro), que no diga "No longer accepting applications".
   - Lee la descripción completa: requisitos obligatorios/deseables, idioma, nivel, modalidad, salario.
   - Puntúa con la rúbrica de `CLAUDE.md` (estricto).
   - Si ≥ 60: `.venv/bin/python scripts/tracker.py add --empresa ... --puesto ... --url <url /jobs/view/ID> --ubicacion ... --publicada AAAA-MM-DD --compat N --keywords "..." --tipo "Externa (web empresa)"`
6. Usa siempre la URL limpia `https://www.linkedin.com/jobs/view/<ID>/`.
   - Si LinkedIn muestra captcha, verificación o aviso de actividad inusual → `.venv/bin/python scripts/pendientes.py add --tipo captcha --url ... --motivo "Captcha en LinkedIn"` y sigue con el trabajo que no necesite LinkedIn (ver `CLAUDE.md`). Retoma la búsqueda cuando escriba "hecho".
7. Si NO estás dentro de `/lote-diario` (que ya avisa en su paso 4): `.venv/bin/python scripts/alerta.py --sonido fin --segundos 30 --motivo "Búsqueda terminada"`.
8. Responde con una tabla A/B/C (empresa, puesto, ubicación, modalidad, publicada, salario, compat, enlace) y los descartes agrupados por motivo (Easy Apply, antigua, duplicada, baja compatibilidad…).
