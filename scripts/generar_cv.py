#!/usr/bin/env python3
"""Convierte un CV en Markdown (mismo formato que perfil/cv_maestro.md) en Word + PDF compatibles con ATS
(una columna, sin tablas ni imágenes, fuentes estándar).

Para una candidatura (lo normal):
  python scripts/generar_cv.py "<carpeta candidatura>/notas_agente/cv.md" --puesto "Cloud Engineer"
  → <carpeta candidatura>/CV_de_Cloud_Engineer.docx   (tu copia en Word)
  → <carpeta candidatura>/CV.pdf                (el que se envía a la empresa)

Carta de presentación (opcional):
  python scripts/generar_cv.py "<carpeta>/notas_agente/carta.md" --carta   → <carpeta>/Carta.pdf

CV maestro:
  python scripts/generar_cv.py perfil/cv_maestro.md --maestro   → CV/CV_maestro.docx

PDF: usa Microsoft Word (docx2pdf) si está instalado; si no, LibreOffice.
"""
import argparse
import re
import shutil
import subprocess
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from carpeta_cv import carpeta_cv, limpiar_nombre  # noqa: E402

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

FUENTE = "Calibri"
GRIS = RGBColor(0x40, 0x40, 0x40)


def linea_inferior(parrafo):
    pPr = parrafo._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "808080")):
        b.set(qn(k), v)
    bdr.append(b)
    pPr.append(bdr)


def texto_con_negritas(parrafo, texto, size=10.5):
    for i, trozo in enumerate(re.split(r"\*\*(.+?)\*\*", texto)):
        if trozo:
            r = parrafo.add_run(trozo)
            r.bold = i % 2 == 1
            r.font.size = Pt(size)


def construir(md: str, destino: Path):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(1.6)
        s.left_margin = s.right_margin = Cm(1.8)
    estilo = doc.styles["Normal"]
    estilo.font.name = FUENTE
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
    estilo.font.size = Pt(10.5)
    estilo.paragraph_format.space_after = Pt(2)

    # Reglas del candidato (2026-11-19): sin titular, texto justificado y cada puesto entero en una página.
    seccion = None
    bloque = []  # párrafos del puesto actual (cabecera + viñetas): se mantienen juntos

    def cerrar_bloque():
        for par in bloque[:-1]:
            par.paragraph_format.keep_with_next = True
        for par in bloque:
            par.paragraph_format.keep_together = True
        bloque.clear()

    for raw in md.splitlines():
        linea = raw.rstrip()
        if not linea.strip():
            continue
        if linea.startswith("# "):
            cerrar_bloque()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(linea[2:].strip())
            r.bold, r.font.size = True, Pt(20)
            continue
        if linea.startswith("## "):
            cerrar_bloque()
            seccion = linea[3:].strip()
            if seccion.lower() in ("headline", "titular"):
                continue  # el titular no se imprime
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(seccion.upper())
            r.bold, r.font.size = True, Pt(11.5)
            linea_inferior(p)
            continue
        if seccion and seccion.lower() in ("headline", "titular"):
            continue
        if linea.startswith("### "):
            cerrar_bloque()
            partes = [x.strip() for x in linea[4:].split("|")]
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            r = p.add_run(partes[0])
            r.bold, r.font.size = True, Pt(11)
            if len(partes) > 1:
                r = p.add_run(f"  ·  {partes[1]}")
                r.bold, r.font.size = True, Pt(11)
            bloque.append(p)
            if len(partes) > 2:
                p2 = doc.add_paragraph()
                r = p2.add_run("  ·  ".join(partes[2:]))
                r.italic, r.font.size, r.font.color.rgb = True, Pt(10), GRIS
                bloque.append(p2)
            continue
        if re.match(r"^\s*[-*] ", linea):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(1)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            texto_con_negritas(p, re.sub(r"^\s*[-*] ", "", linea))
            if bloque:
                bloque.append(p)
            continue
        cerrar_bloque()
        p = doc.add_paragraph()
        if seccion is None:  # línea de contacto bajo el nombre
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            texto_con_negritas(p, linea, 10)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            texto_con_negritas(p, linea)
    cerrar_bloque()

    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(destino)
    return destino


def a_pdf(docx: Path, pdf: Path):
    """Convierte a PDF con Word (docx2pdf) o LibreOffice. Lanza error si no hay ninguno."""
    pdf.unlink(missing_ok=True)
    try:
        from docx2pdf import convert
        convert(str(docx), str(pdf))
        if pdf.exists():
            return pdf
    except Exception as e:  # sin Word, o Linux
        print(f"  (docx2pdf no disponible: {e.__class__.__name__}; pruebo LibreOffice)")
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    for cand in (r"C:\Program Files\LibreOffice\program\soffice.exe",
                 "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        if not soffice and Path(cand).exists():
            soffice = cand
    if not soffice:
        raise SystemExit("ERROR: no puedo crear el PDF. Instala Microsoft Word o LibreOffice (gratis).")
    tmp = docx.parent / "notas_agente" if (docx.parent / "notas_agente").is_dir() else docx.parent
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(docx)],
                   check=True, capture_output=True)
    (tmp / (docx.stem + ".pdf")).replace(pdf)
    return pdf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada", help="cv.md / carta.md")
    ap.add_argument("--puesto", help="nombre del puesto → CV_de_<puesto>.docx + CV.pdf")
    ap.add_argument("--carta", action="store_true", help="genera Carta.pdf")
    ap.add_argument("--maestro", action="store_true", help="genera CV/CV_maestro.docx")
    ap.add_argument("--sin-pdf", action="store_true")
    a = ap.parse_args()
    entrada = Path(a.entrada).resolve()
    md = entrada.read_text(encoding="utf-8")
    # la carpeta de la candidatura es la que contiene notas_agente/
    carpeta = entrada.parent.parent if entrada.parent.name == "notas_agente" else entrada.parent

    if a.maestro:
        destino = construir(md, carpeta_cv() / "CV_maestro.docx")
        print(f"OK Word: {destino}")
        return
    if a.carta:
        tmp = construir(md, carpeta / "notas_agente" / "Carta.docx")
        print(f"OK PDF:  {a_pdf(tmp, carpeta / 'Carta.pdf')}")
        return
    if not a.puesto:
        raise SystemExit("Indica --puesto \"Nombre del puesto\" (o --maestro / --carta).")
    docx = construir(md, carpeta / f"CV_de_{limpiar_nombre(a.puesto)}.docx")
    print(f"OK Word: {docx}")
    if not a.sin_pdf:
        # PDF con Chrome (md2pdf): misma maquetación siempre y sin depender de los permisos de Word.
        from md2pdf import generar_pdf  # noqa: E402
        print(f"OK PDF:  {generar_pdf(entrada, carpeta / 'CV.pdf')}")


if __name__ == "__main__":
    main()
