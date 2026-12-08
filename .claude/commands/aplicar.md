---
description: Envía candidaturas YA APROBADAS en la web de la empresa (no Easy Apply)
argument-hint: <"lote AAAA-MM-DD" o lista de IDs aprobados>
---
Candidaturas a enviar: $ARGUMENTS

Comprueba que en esta conversación te he dado una aprobación explícita que las cubra. Si no, para y pídela.

Para cada candidatura aprobada, de una en una. **Si alguna se bloquea, apárcala (`pendientes.py add`) y pasa a la siguiente en una pestaña nueva; no te pares.** Al terminar cada una, revisa si he escrito "hecho N" y retoma las resueltas.
1. **Relee el seguimiento justo ahora** (`.venv/bin/python scripts/tracker.py exists --empresa ... --puesto ... --url ...`): si ya figura como enviada (también por mí, a mano) → sáltala y dímelo.
2. Abre la oferta en LinkedIn y pulsa "Apply/Solicitar" → te lleva a la web de la empresa. Si resulta ser Easy Apply → no la envíes, márcala "Descartada" con motivo.
3. Si la web pide iniciar sesión o crear cuenta, o aparece un captcha → deja la pestaña tal cual, `.venv/bin/python scripts/pendientes.py add --tipo login|captcha --id <ID> --url ... --motivo ... --accion ...` y sigue con la siguiente.
4. Rellena el formulario solo con `perfil/respuestas.md` y el CV de esa carpeta. Sube **`CV.pdf`** de su carpeta (y `Carta.pdf` si procede). Nunca subas el .docx ni otro archivo.
5. Pregunta sin respuesta aprobada, o requisito que no cumplo con respuesta sí/no → apárcala con `--tipo pregunta` (pon la pregunta literal en `--accion`) y sigue. Cuando te responda, añade la respuesta a `perfil/respuestas.md` si sirve para el futuro. Nunca respondas "sí" a algo que no cumplo.
6. Revisión final de todo lo rellenado antes de pulsar "Enviar/Submit".
7. Solo si ves la confirmación en pantalla: `.venv/bin/python scripts/tracker.py update <ID> --estado "Candidatura enviada" --accion "Seguimiento en 7 días"`. Guarda una captura o el texto de confirmación en `notas_agente/confirmacion.md`. Si no hay confirmación → no la marques como enviada y anota el problema.
8. En LinkedIn, si al volver pregunta "¿Has solicitado este empleo?" → responde "Sí" solo si se envió.

Al terminar: tabla de enviadas / no enviadas (motivo) / aparcadas esperándome (`pendientes.py list`). Si quedan aparcadas y no hay nada más que hacer, `.venv/bin/python scripts/alerta.py --motivo "Terminado: N pendientes te esperan"`.
