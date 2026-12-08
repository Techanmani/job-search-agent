#!/usr/bin/env python3
"""Localiza (o crea) la carpeta CV en tu ordenador y gestiona sus subcarpetas.

Estructura:
  CV/
  ├── seguimiento_candidaturas.csv      ← registro común (agente + tú). Se abre con Excel.
  ├── CV_maestro.docx
  ├── informes/                         ← análisis, lotes diarios, informes
  └── candidaturas/
      └── 2026-11-17_Empresa_Puesto/
          ├── CV.pdf             ← lo que se envía a la empresa
          ├── CV_de_<Puesto>.docx       ← tu copia en Word (para la entrevista)
          ├── Carta.pdf          ← solo si hay carta
          ├── Oferta.md                 ← texto de la oferta (útil para la entrevista)
          └── notas_agente/             ← cv.md, analisis.md, respuestas.md

Orden de búsqueda:
  1. `carpeta_cv` en perfil/preferencias.yaml (si está puesta)
  2. Ruta ya recordada en .carpeta_cv
  3. Carpetas llamadas CV / CVs en Documentos, Escritorio, OneDrive, inicio y junto al proyecto
  4. Si no hay ninguna → crea Documentos/CV

Uso:
  python scripts/carpeta_cv.py                         → muestra la ruta (y la crea si no existe)
  python scripts/carpeta_cv.py nueva --empresa X --puesto Y   → crea y muestra la carpeta de esa candidatura
"""
import argparse
import re
import unicodedata
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MEMORIA = RAIZ / ".carpeta_cv"
NOMBRES = {"cv", "cvs", "curriculum", "curriculums"}


def _config_ruta():
    try:
        import yaml
        cfg = yaml.safe_load((RAIZ / "perfil" / "preferencias.yaml").read_text(encoding="utf-8")) or {}
        return cfg.get("carpeta_cv")
    except Exception:
        return None


def _raices():
    home = Path.home()
    raices = [home / n for n in ("Documents", "Documentos", "Desktop", "Escritorio", "Dokumente", "Schreibtisch")]
    for od in sorted(home.glob("OneDrive*")):
        raices += [od] + [od / n for n in ("Documents", "Documentos", "Desktop", "Escritorio", "Dokumente")]
    raices += [home, RAIZ.parent, RAIZ]
    return [r for r in raices if r.is_dir()]


def _buscar():
    for raiz in _raices():
        try:
            for hijo in raiz.iterdir():
                if hijo.is_dir() and hijo.name.lower() in NOMBRES:
                    return hijo
            # un nivel más (p. ej. Documentos/Trabajo/CV)
            for sub in raiz.iterdir():
                if sub.is_dir() and not sub.name.startswith((".", "$")) and raiz != Path.home():
                    for hijo in sub.iterdir():
                        if hijo.is_dir() and hijo.name.lower() in NOMBRES:
                            return hijo
        except (PermissionError, OSError):
            continue
    return None


def _crear():
    home = Path.home()
    for nombre in ("Documentos", "Documents", "Dokumente"):
        for base in [home / nombre] + [od / nombre for od in sorted(home.glob("OneDrive*"))]:
            if base.is_dir():
                destino = base / "CV"
                destino.mkdir(parents=True, exist_ok=True)
                return destino
    destino = home / "CV"
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def carpeta_cv(verbose=False) -> Path:
    ruta = _config_ruta()
    if ruta:
        p = Path(ruta).expanduser()
        p.mkdir(parents=True, exist_ok=True)
        origen = "preferencias.yaml"
    elif MEMORIA.exists() and Path(MEMORIA.read_text(encoding="utf-8").strip()).is_dir():
        p, origen = Path(MEMORIA.read_text(encoding="utf-8").strip()), "recordada"
    else:
        p = _buscar()
        origen = "encontrada"
        if p is None:
            p, origen = _crear(), "CREADA (no existía ninguna carpeta CV)"
        MEMORIA.write_text(str(p), encoding="utf-8")
    (p / "candidaturas").mkdir(exist_ok=True)
    (p / "informes").mkdir(exist_ok=True)
    if verbose:
        print(f"Carpeta CV ({origen}): {p}")
    return p


def limpiar_nombre(texto: str, max_len=60) -> str:
    texto = re.sub(r"\((?:m|w|f|d|x|all genders)(?:\s*/\s*(?:m|w|f|d|x))*\)|\b(?:m|w|f)/(?:m|w|f)/(?:d|x)\b", "",
                   texto or "", flags=re.I)
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^A-Za-z0-9]+", "_", texto).strip("_")
    return texto[:max_len].rstrip("_") or "Puesto"


def carpeta_candidatura(empresa: str, puesto: str, fecha: str = None) -> Path:
    base = carpeta_cv() / "candidaturas"
    patron = f"*_{limpiar_nombre(empresa, 30)}_{limpiar_nombre(puesto, 40)}"
    existentes = sorted(base.glob(patron))
    if existentes:
        return existentes[-1]
    p = base / f"{fecha or date.today().isoformat()}_{limpiar_nombre(empresa, 30)}_{limpiar_nombre(puesto, 40)}"
    (p / "notas_agente").mkdir(parents=True, exist_ok=True)
    return p


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("nueva")
    s.add_argument("--empresa", required=True)
    s.add_argument("--puesto", required=True)
    a = ap.parse_args()
    if a.cmd == "nueva":
        print(carpeta_candidatura(a.empresa, a.puesto))
    else:
        carpeta_cv(verbose=True)


if __name__ == "__main__":
    main()
