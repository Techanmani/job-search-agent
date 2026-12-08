#!/usr/bin/env python3
"""Comprueba la cobertura de palabras clave ATS de un CV adaptado frente a una oferta.

El agente escribe en notas_agente/keywords.txt las palabras clave de la oferta (una por línea),
marcando cada una:
    + Microsoft Entra ID | Azure AD | Entra ID        ← respaldada por mi CV (sinónimos con |)
    - Kubernetes                                        ← NO la tengo: no debe aparecer en el CV
    * AWS | Amazon Web Services                         ← imprescindible (requisito obligatorio)  ⇒ también respaldada

Uso:
  python scripts/keywords_ats.py "<carpeta>/notas_agente"
Muestra en qué secciones aparece cada palabra (titular, resumen, competencias, experiencia),
el % de cobertura y avisos. Objetivo: imprescindibles 100 % (en titular/resumen/competencias), respaldadas ≥ 80 %,
ninguna "-" en el CV, y sin repetir una palabra más de 3–5 veces.
"""
import re
import sys
from pathlib import Path


def secciones(md: str):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    partes, actual = {"cabecera": ""}, "cabecera"
    for linea in md.splitlines():
        if linea.startswith("## "):
            actual = linea[3:].strip().lower()
            partes[actual] = ""
        else:
            partes[actual] = partes.get(actual, "") + linea + "\n"
    grupos = {"titular": "", "resumen": "", "competencias": "", "experiencia": "", "otros": ""}
    for nombre, texto in partes.items():
        if nombre in ("headline", "titular", "cabecera"):
            grupos["titular"] += texto
        elif nombre in ("summary", "resumen", "perfil profesional", "professional summary", "profil"):
            grupos["resumen"] += texto
        elif nombre in ("skills", "key skills", "competencias", "competencias clave", "kenntnisse"):
            grupos["competencias"] += texto
        elif nombre in ("experience", "experiencia", "professional experience", "experiencia profesional",
                        "projects", "proyectos", "berufserfahrung", "projekte"):
            grupos["experiencia"] += texto
        else:
            grupos["otros"] += texto
    return grupos


def aparece(termino: str, texto: str) -> int:
    patron = r"(?<![A-Za-z0-9])" + re.escape(termino.strip()) + r"(?![A-Za-z0-9])"
    return len(re.findall(patron, texto, flags=re.I))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    notas = Path(sys.argv[1])
    cv = (notas / "cv.md").read_text(encoding="utf-8")
    kw_file = notas / "keywords.txt"
    if not kw_file.exists():
        sys.exit(f"Falta {kw_file}")
    grupos = secciones(cv)

    filas, avisos = [], []
    tot = {"*": [0, 0], "+": [0, 0]}
    for linea in kw_file.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea[0] not in "+-*":
            continue
        marca, terminos = linea[0], [t.strip() for t in linea[1:].split("|") if t.strip()]
        donde = {g: sum(aparece(t, txt) for t in terminos) for g, txt in grupos.items()}
        total = sum(donde.values())
        if marca == "-":
            if total:
                avisos.append(f"❌ '{terminos[0]}' NO está respaldada y aparece en el CV → quitar")
            filas.append((marca, terminos[0], "—", "no la tengo (correcto que no aparezca)" if not total else "¡QUITAR!"))
            continue
        tot[marca][1] += 1
        if total:
            tot[marca][0] += 1
        lugares = ", ".join(f"{g} ×{n}" for g, n in donde.items() if n) or "NO APARECE"
        estado = "ok"
        if not total:
            estado = "falta"
            avisos.append(f"⚠️ '{terminos[0]}' está respaldada pero no aparece → añadir con la redacción de la oferta")
        elif marca == "*" and not (donde["resumen"] or donde["titular"] or donde["competencias"]):
            estado = "solo en experiencia"
            avisos.append(f"⚠️ imprescindible '{terminos[0]}' no está en titular/resumen/competencias")
        elif total - donde["otros"] > 7:
            estado = "repetida en exceso"
            avisos.append(f"⚠️ '{terminos[0]}' aparece {total - donde['otros']} veces: suena a relleno, deja 3–5")
        filas.append((marca, terminos[0], lugares, estado))

    print("| tipo | palabra clave | dónde aparece | estado |\n|---|---|---|---|")
    for f in filas:
        print("| " + " | ".join(f) + " |")
    for marca, nombre in (("*", "Imprescindibles"), ("+", "Respaldadas")):
        ok, n = tot[marca]
        if n:
            print(f"\n{nombre}: {ok}/{n} ({round(100 * ok / n)} %)")
    print("\n" + ("\n".join(avisos) if avisos else "Sin avisos ✅"))
    sys.exit(1 if any(a.startswith("❌") for a in avisos) else 0)


if __name__ == "__main__":
    main()
