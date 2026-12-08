---
description: Rutina diaria — buscar en LinkedIn, enseñarme el top 20, preparar las elegidas y pedir aprobación
---
Rutina diaria en 3 fases. No envía nada.

## Fase 1 — Buscar y mostrar el top 20 (y PARAR)
1. Ejecuta el flujo de `/buscar-ofertas`.
2. `.venv/bin/python scripts/tracker.py top --n 20 --guardar`
3. Muéstrame en el chat la tabla del top 20, ordenada de mayor a menor compatibilidad, con estas columnas:
   nº · compat · cat. · empresa · puesto · ubicación/modalidad · publicada · salario · 1 línea de "por qué encaja" · principal carencia · enlace LinkedIn.
   Debajo: cuántas se descartaron hoy y por qué (Easy Apply, antiguas, duplicadas, baja compatibilidad).
4. `.venv/bin/python scripts/pendientes.py add --tipo aprobacion --sonido fin --segundos 30 --motivo "Búsqueda terminada: top 20 listo, elige cuáles preparo"` (sonido de fin de búsqueda, distinto del de aviso) y pregunta: "¿Cuáles preparo? Responde `preparar todas`, `preparar 1-10` o `preparar 1, 4, 7`."
   No crees ninguna carpeta ni CV hasta que conteste. Mientras esperas, sigue investigando (otras búsquedas, leer a fondo las ofertas del top y apuntar requisitos y web de solicitud en el seguimiento). Si ya está enviando candidaturas aprobadas de días anteriores, continúa con ellas.

## Fase 2 — Preparar las elegidas
5. Para cada oferta elegida, en orden de compatibilidad, ejecuta el flujo de `/preparar-candidatura` (incluye el control de palabras clave y la relectura de estilo).
6. Crea `<carpeta CV>/informes/lote_<hoy>.md`: nº, ID, empresa, puesto, compat, cobertura de keywords (imprescindibles/respaldadas %), enlace LinkedIn, web de solicitud (Workday/Greenhouse/…), ¿pide cuenta?, carpeta, preguntas pendientes.

## Fase 3 — Pedir aprobación de envío
7. `.venv/bin/python scripts/pendientes.py add --tipo aprobacion --motivo "Lote listo para aprobar"` y pídelo así:
   "Revisa `informes/lote_<hoy>.md` y los `CV.pdf` de cada carpeta. Para enviar responde `apruebo el lote <hoy>` o `apruebo 1, 3, 7`. Preguntas pendientes: ..."
