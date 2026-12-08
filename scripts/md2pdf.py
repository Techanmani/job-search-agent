#!/usr/bin/env python3
"""cv.md (formato cv_maestro) -> PDF con Chrome headless (no necesita Word).

Reglas de maquetación (2026-11-19):
- El titular (## Titular / ## Headline) NO se imprime.
- Todo el texto va justificado.
- Cada puesto (cabecera + viñetas) se mantiene entero en una página: nunca se corta a mitad.

Uso: python scripts/md2pdf.py <cv.md> <salida.pdf>
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHROMES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
SECCIONES_TITULAR = ("headline", "titular")
ETIQUETAS_EN = {"summary": "Summary", "resumen": "Summary", "skills": "Skills", "experience": "Experience",
                "projects": "Projects", "certifications": "Certifications", "education": "Education",
                "languages": "Languages", "training": "Training"}
ETIQUETAS_ES = {"Summary": "Perfil", "Skills": "Competencias", "Experience": "Experiencia", "Projects": "Proyectos",
                "Certifications": "Certificaciones", "Education": "Formación", "Languages": "Idiomas",
                "Training": "Formación complementaria"}


def es_espanol(md: str) -> bool:
    return bool(re.search(r"\b(Actualidad|actualidad|España|Experiencia|nativo)\b", md))


def inline(t: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(t))


def convertir(md: str, lang: str) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    out = []
    seccion = None
    en_lista = False
    en_puesto = False

    def cerrar_lista():
        nonlocal en_lista
        if en_lista:
            out.append("</ul>")
            en_lista = False

    def cerrar_puesto():
        nonlocal en_puesto
        cerrar_lista()
        if en_puesto:
            out.append("</div>")
            en_puesto = False

    for linea in md.splitlines():
        s = linea.rstrip()
        if not s.strip():
            cerrar_lista()
            continue
        if s.startswith("# "):
            cerrar_puesto()
            out.append(f"<h1>{inline(s[2:])}</h1>")
            continue
        if s.startswith("## "):
            cerrar_puesto()
            seccion = s[3:].strip().lower()
            if seccion in SECCIONES_TITULAR:
                continue
            etiqueta = ETIQUETAS_EN.get(seccion, s[3:].strip())
            if lang == "es":
                etiqueta = ETIQUETAS_ES.get(etiqueta, etiqueta)
            out.append(f"<h2>{html.escape(etiqueta)}</h2>")
            continue
        if seccion in SECCIONES_TITULAR:
            continue  # el titular no se imprime
        if s.startswith("### "):
            cerrar_puesto()
            p = [x.strip() for x in s[4:].split("|")]
            rol, org = p[0], (p[1] if len(p) > 1 else "")
            cuando, donde = (p[2] if len(p) > 2 else ""), (p[3] if len(p) > 3 else "")
            out.append('<div class="puesto">')
            en_puesto = True
            out.append(f'<div class="job"><div class="jl"><b>{inline(rol)}</b>{" · " + inline(org) if org else ""}</div>'
                       f'<div class="jr">{inline(cuando)}{" · " + inline(donde) if donde else ""}</div></div>')
            continue
        if s.lstrip().startswith(("- ", "* ")):
            if not en_lista:
                out.append("<ul>")
                en_lista = True
            out.append(f"<li>{inline(s.lstrip()[2:])}</li>")
            continue
        cerrar_lista()
        if seccion is None:
            out.append(f'<div class="contact">{inline(s)}</div>')
        else:
            out.append(f"<p>{inline(s)}</p>")
    cerrar_puesto()
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 15mm 16mm; }
body { font-family: Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.32; color: #111; }
h1 { font-size: 20pt; margin: 0 0 2pt; }
.contact { font-size: 9.5pt; color: #333; margin-bottom: 6pt; }
h2 { font-size: 11pt; text-transform: uppercase; letter-spacing: .5pt; color: #1f3d6b; border-bottom: 1px solid #1f3d6b;
     margin: 10pt 0 4pt; padding-bottom: 1pt; break-after: avoid; page-break-after: avoid; }
p, li { text-align: justify; hyphens: none; }
p { margin: 0 0 4pt; }
ul { margin: 2pt 0 5pt 0; padding-left: 14pt; }
li { margin: 0 0 2pt; }
.puesto { break-inside: avoid; page-break-inside: avoid; }
.job { display: flex; justify-content: space-between; margin-top: 6pt; }
.jr { color: #444; font-size: 9pt; white-space: nowrap; padding-left: 8pt; }
"""


def generar_pdf(md_path: Path, pdf_path: Path) -> Path:
    md = md_path.read_text(encoding="utf-8")
    lang = "es" if es_espanol(md) else "en"
    nombre = re.search(r"^# (.+)$", md, re.M).group(1)
    doc = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{html.escape(nombre)} CV</title>'
           f"<style>{CSS}</style></head><body>{convertir(md, lang)}</body></html>")
    chrome = next((c for c in CHROMES if Path(c).exists()), None)
    if not chrome:
        raise SystemExit("ERROR: no encuentro Google Chrome para generar el PDF.")
    with tempfile.TemporaryDirectory() as td:
        h = Path(td) / "cv.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf_path}", h.as_uri()], check=True, capture_output=True)
    return pdf_path


if __name__ == "__main__":
    print("OK PDF:", generar_pdf(Path(sys.argv[1]), Path(sys.argv[2])))
