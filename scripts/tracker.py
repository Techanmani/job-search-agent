#!/usr/bin/env python3
"""Registro común de candidaturas: CV/seguimiento_candidaturas.csv

Lo usáis tú y el agente. Puedes abrirlo y editarlo en Excel (separador ';', UTF-8).
Si añades filas a mano, rellena al menos Empresa, Puesto y Estado.

Uso:
  python scripts/tracker.py add --empresa X --puesto Y --url URL [--ubicacion ..] [--publicada AAAA-MM-DD]
                               [--compat 82] [--keywords "aws, linux"] [--estado ..] [--tipo externa]
  python scripts/tracker.py manual --empresa X --puesto Y [--url URL]   # una que has enviado TÚ
  python scripts/tracker.py update ID --estado "Candidatura enviada" [--cv ..] [--respuesta ..] [--accion ..]
  python scripts/tracker.py list [--estado ..] [--hoy]
  python scripts/tracker.py top [--n 20] [--guardar]                   # ranking de las más compatibles
  python scripts/tracker.py exists --empresa X --puesto Y [--url URL]   # exit 0 = ya existe → NO aplicar
"""
import argparse
import csv
import io
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from carpeta_cv import carpeta_cv  # noqa: E402

COLUMNAS = [
    "ID", "Fecha busqueda", "Empresa", "Puesto", "Ubicacion", "Enlace oferta", "Fecha publicacion",
    "Compatibilidad", "Categoria", "Palabras clave ATS", "Tipo solicitud", "Version CV", "Estado",
    "Fecha solicitud", "Enviada por", "Respuesta empresa", "Proxima accion",
]
ESTADOS = [
    "Oferta identificada", "Pendiente de personalización", "Pendiente de aprobación",
    "Candidatura enviada", "Primera entrevista", "Segunda entrevista", "Rechazado",
    "Sin respuesta", "Oferta recibida", "Descartada", "Esperando al candidato",
]


def ruta():
    return carpeta_cv() / "seguimiento_candidaturas.csv"


def norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode().lower()
    texto = re.sub(r"\((?:m|w|f|d|x|all genders)(?:\s*/\s*(?:m|w|f|d|x))*\)|\b(?:m|w|f)/(?:m|w|f)/(?:d|x)\b", "", texto)
    texto = re.sub(r"\b(gmbh|ag|s\.?l\.?u?|s\.?a\.?|ltd|inc|se|co\.? kg|& co)\b", "", texto)
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def url_clave(url: str) -> str:
    m = re.search(r"linkedin\.com/jobs/view/(?:[^/]*?-)?(\d+)", url or "") or re.search(r"currentJobId=(\d+)", url or "")
    return f"li:{m.group(1)}" if m else (url or "").split("?")[0].rstrip("/").lower()


def leer():
    p = ruta()
    if not p.exists():
        return []
    raw = p.read_bytes()
    for cod in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            texto = raw.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    primera = texto.splitlines()[0] if texto else ""
    delim = ";" if primera.count(";") >= primera.count(",") else ","
    filas = []
    for f in csv.DictReader(io.StringIO(texto), delimiter=delim):
        f = {k.strip(): (v or "").strip() for k, v in f.items() if k}
        if f.get("Empresa") or f.get("Puesto"):
            filas.append(f)
    return filas


def escribir(filas):
    with ruta().open("w", newline="", encoding="utf-8-sig") as f:  # BOM → Excel lo abre bien
        w = csv.DictWriter(f, fieldnames=COLUMNAS, delimiter=";")
        w.writeheader()
        for fila in filas:
            w.writerow({c: fila.get(c, "") for c in COLUMNAS})
    exportar_xlsx(filas)


def exportar_xlsx(filas=None):
    """Copia en Excel (.xlsx) del seguimiento: se abre sin asistente de importación.
    El CSV sigue siendo la fuente; este archivo se regenera en cada cambio."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        return
    filas = leer() if filas is None else filas
    wb = Workbook()
    ws = wb.active
    ws.title = "Seguimiento"
    ws.append(COLUMNAS)
    for fila in filas:
        ws.append([fila.get(c, "") for c in COLUMNAS])
    cab = PatternFill("solid", fgColor="1F4E78")
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = cab
        c.alignment = Alignment(vertical="center", wrap_text=True)
    colores = {"Descartada": "EDEDED", "Esperando al candidato": "FFF2CC",
               "Pendiente de aprobación": "DDEBF7", "Primera entrevista": "00B050",
               "Segunda entrevista": "00B050", "Oferta recibida": "00B050", "Rechazado": "FF0000"}
    i_estado = COLUMNAS.index("Estado") + 1
    i_enlace = COLUMNAS.index("Enlace oferta") + 1
    for r in range(2, ws.max_row + 1):
        color = colores.get(ws.cell(r, i_estado).value or "")
        if color:
            for c in range(1, len(COLUMNAS) + 1):
                ws.cell(r, c).fill = PatternFill("solid", fgColor=color)
                if ws.cell(r, i_estado).value == "Rechazado":
                    ws.cell(r, c).font = Font(bold=True, color="FFFFFF")
        enlace = ws.cell(r, i_enlace)
        if (enlace.value or "").startswith("http"):
            enlace.hyperlink = enlace.value
            rech = ws.cell(r, i_estado).value == "Rechazado"
            enlace.font = Font(color="FFFFFF" if rech else "0563C1", underline="single", bold=rech)
        for c in range(1, len(COLUMNAS) + 1):
            ws.cell(r, c).alignment = Alignment(vertical="top", wrap_text=True)
    anchos = {"ID": 5, "Fecha busqueda": 11, "Empresa": 22, "Puesto": 34, "Ubicacion": 22, "Enlace oferta": 30,
              "Fecha publicacion": 11, "Compatibilidad": 8, "Categoria": 6, "Palabras clave ATS": 40,
              "Tipo solicitud": 16, "Version CV": 30, "Estado": 18, "Fecha solicitud": 11, "Enviada por": 9,
              "Respuesta empresa": 20, "Proxima accion": 34}
    for i, col in enumerate(COLUMNAS, 1):
        ws.column_dimensions[get_column_letter(i)].width = anchos.get(col, 15)
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    destino = ruta().with_suffix(".xlsx")
    try:
        wb.save(destino)
    except PermissionError:
        print(f"AVISO: no se pudo actualizar {destino.name} (¿abierto en Excel?).", file=sys.stderr)


def categoria(compat: str) -> str:
    try:
        n = int(float(str(compat).replace("%", "")))
    except (TypeError, ValueError):
        return ""
    return "A" if n >= 85 else "B" if n >= 70 else "C" if n >= 60 else "Descartar"


def buscar_duplicado(filas, empresa, puesto, url=""):
    e, p, u = norm(empresa), norm(puesto), url_clave(url) if url else ""
    for fila in filas:
        if u and url_clave(fila.get("Enlace oferta", "")) == u:
            return fila
        if norm(fila.get("Empresa")) == e and norm(fila.get("Puesto")) == p:
            return fila
    return None


def misma_empresa(filas, empresa):
    e = norm(empresa)
    return [f for f in filas if norm(f.get("Empresa")) == e]


def validar_estado(estado):
    if estado and estado not in ESTADOS:
        sys.exit(f"Estado no válido: {estado!r}. Usa uno de: {', '.join(ESTADOS)}")


def siguiente_id(filas):
    return str(max([int(f["ID"]) for f in filas if str(f.get("ID", "")).isdigit()] or [0]) + 1)


def asignar_ids(filas):
    """Da ID a filas añadidas a mano en Excel sin ID."""
    cambio = False
    for f in filas:
        if not str(f.get("ID", "")).isdigit():
            f["ID"] = siguiente_id(filas)
            f.setdefault("Enviada por", "")
            if not f["Enviada por"]:
                f["Enviada por"] = "Candidato (manual)"
            cambio = True
    return cambio


def cmd_add(a, manual=False):
    validar_estado(a.estado)
    filas = leer()
    asignar_ids(filas)
    dup = buscar_duplicado(filas, a.empresa, a.puesto, a.url)
    if dup:
        print(f"DUPLICADO: ya existe ID={dup['ID']} ({dup['Empresa']} – {dup['Puesto']}, "
              f"estado: {dup['Estado']}, enviada por: {dup.get('Enviada por') or '-'})")
        sys.exit(2)
    otras = misma_empresa(filas, a.empresa)
    if otras:
        print(f"AVISO: ya hay {len(otras)} candidatura(s) en {a.empresa}: " +
              "; ".join(f"{o['Puesto']} ({o['Estado']})" for o in otras))
    nuevo = siguiente_id(filas)
    hoy = date.today().isoformat()
    filas.append({
        "ID": nuevo, "Fecha busqueda": hoy, "Empresa": a.empresa, "Puesto": a.puesto,
        "Ubicacion": a.ubicacion, "Enlace oferta": a.url, "Fecha publicacion": a.publicada,
        "Compatibilidad": a.compat, "Categoria": categoria(a.compat), "Palabras clave ATS": a.keywords,
        "Tipo solicitud": a.tipo, "Estado": "Candidatura enviada" if manual else a.estado,
        "Fecha solicitud": hoy if manual else "", "Enviada por": "Candidato (manual)" if manual else "",
        "Proxima accion": a.accion,
    })
    escribir(filas)
    print(f"Añadida ID={nuevo}: {a.empresa} – {a.puesto}")


def cmd_update(a):
    validar_estado(a.estado)
    filas = leer()
    asignar_ids(filas)
    for fila in filas:
        if fila["ID"] == str(a.id):
            if a.estado:
                fila["Estado"] = a.estado
                if a.estado == "Candidatura enviada" and not fila.get("Fecha solicitud"):
                    fila["Fecha solicitud"] = date.today().isoformat()
                    fila["Enviada por"] = fila.get("Enviada por") or "Agente"
            for campo, valor in (("Version CV", a.cv), ("Respuesta empresa", a.respuesta),
                                 ("Proxima accion", a.accion), ("Compatibilidad", a.compat),
                                 ("Palabras clave ATS", a.keywords), ("Tipo solicitud", a.tipo)):
                if valor is not None:
                    fila[campo] = valor
            fila["Categoria"] = categoria(fila.get("Compatibilidad"))
            escribir(filas)
            print(f"Actualizada ID={a.id}: estado={fila['Estado']}")
            return
    sys.exit(f"No existe ID={a.id}")


def cmd_list(a):
    filas = leer()
    if asignar_ids(filas):
        escribir(filas)
    if a.estado:
        filas = [f for f in filas if f.get("Estado") == a.estado]
    if a.hoy:
        hoy = date.today().isoformat()
        filas = [f for f in filas if hoy in (f.get("Fecha busqueda"), f.get("Fecha solicitud"))]
    print(f"Archivo: {ruta()}")
    if not filas:
        print("(sin resultados)")
        return
    print("| ID | Empresa | Puesto | Compat | Cat | Estado | Enviada por | Publicada | Enlace |")
    print("|---|---|---|---|---|---|---|---|---|")
    for f in filas:
        print(f"| {f.get('ID')} | {f.get('Empresa')} | {f.get('Puesto')} | {f.get('Compatibilidad')} | "
              f"{f.get('Categoria')} | {f.get('Estado')} | {f.get('Enviada por')} | {f.get('Fecha publicacion')} | "
              f"{f.get('Enlace oferta')} |")


def cmd_top(a):
    """Ranking de ofertas aún no enviadas, de mayor a menor compatibilidad."""
    filas = leer()
    if asignar_ids(filas):
        escribir(filas)
    abiertas = {"Oferta identificada", "Pendiente de personalización", "Pendiente de aprobación", "Esperando al candidato"}

    def num(f):
        try:
            return float(str(f.get("Compatibilidad", "")).replace("%", ""))
        except ValueError:
            return -1

    cand = [f for f in filas if f.get("Estado") in abiertas and num(f) >= a.min]
    cand.sort(key=lambda f: (num(f), f.get("Fecha publicacion", "")), reverse=True)
    cand = cand[: a.n]
    lineas = [f"| # | ID | Compat | Cat | Empresa | Puesto | Ubicación | Publicada | Estado | Enlace |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for i, f in enumerate(cand, 1):
        lineas.append(f"| {i} | {f.get('ID')} | {f.get('Compatibilidad')} | {f.get('Categoria')} | {f.get('Empresa')} | "
                      f"{f.get('Puesto')} | {f.get('Ubicacion')} | {f.get('Fecha publicacion')} | {f.get('Estado')} | "
                      f"{f.get('Enlace oferta')} |")
    texto = "\n".join(lineas)
    print(texto if cand else "(no hay ofertas abiertas con esa compatibilidad)")
    if a.guardar and cand:
        destino = carpeta_cv() / "informes" / f"top{a.n}_{date.today().isoformat()}.md"
        destino.write_text(f"# Top {len(cand)} ofertas más compatibles — {date.today().isoformat()}\n\n{texto}\n",
                           encoding="utf-8")
        print(f"\nGuardado en {destino}")


def cmd_exists(a):
    filas = leer()
    if asignar_ids(filas):
        escribir(filas)
    dup = buscar_duplicado(filas, a.empresa, a.puesto, a.url or "")
    if dup:
        print(f"SÍ: ID={dup['ID']} estado={dup['Estado']} enviada por={dup.get('Enviada por') or '-'}")
        sys.exit(0)
    otras = misma_empresa(filas, a.empresa)
    print("NO" + (f" (aviso: {len(otras)} otra(s) candidatura(s) en esta empresa)" if otras else ""))
    sys.exit(1)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    for nombre in ("add", "manual"):
        s = sub.add_parser(nombre)
        s.add_argument("--empresa", required=True)
        s.add_argument("--puesto", required=True)
        s.add_argument("--url", default="")
        s.add_argument("--ubicacion", default="")
        s.add_argument("--publicada", default="")
        s.add_argument("--compat", default="")
        s.add_argument("--keywords", default="")
        s.add_argument("--tipo", default="Externa (web empresa)")
        s.add_argument("--estado", default="Oferta identificada")
        s.add_argument("--accion", default="")
        s.set_defaults(f=(lambda a: cmd_add(a, manual=True)) if nombre == "manual" else cmd_add)

    s = sub.add_parser("update")
    s.add_argument("id")
    for opt in ("--estado", "--cv", "--respuesta", "--accion", "--compat", "--keywords", "--tipo"):
        s.add_argument(opt)
    s.set_defaults(f=cmd_update)

    s = sub.add_parser("list")
    s.add_argument("--estado")
    s.add_argument("--hoy", action="store_true")
    s.set_defaults(f=cmd_list)

    s = sub.add_parser("top")
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--min", type=float, default=60)
    s.add_argument("--guardar", action="store_true")
    s.set_defaults(f=cmd_top)

    s = sub.add_parser("exists")
    s.add_argument("--empresa", required=True)
    s.add_argument("--puesto", required=True)
    s.add_argument("--url")
    s.set_defaults(f=cmd_exists)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
