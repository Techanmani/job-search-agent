#!/usr/bin/env python3
"""Genera las URLs de búsqueda de LinkedIn Jobs a partir de perfil/preferencias.yaml.

Filtros: publicadas en los últimos N días (f_TPR), ordenadas por fecha, ubicación y modalidad.
LinkedIn no tiene filtro para EXCLUIR Easy Apply: el agente lo comprueba oferta a oferta.

Uso:  python scripts/linkedin_busqueda.py            → lista de URLs (una por línea, con etiqueta)
"""
from pathlib import Path
from urllib.parse import urlencode

import yaml

RAIZ = Path(__file__).resolve().parent.parent
MODALIDAD = {"presencial": "1", "remoto": "2", "hibrido": "3"}


def urls():
    cfg = yaml.safe_load((RAIZ / "perfil" / "preferencias.yaml").read_text(encoding="utf-8"))
    li = cfg.get("linkedin", {})
    dias = cfg.get("dias_maximos_publicacion", 7)
    terminos = li.get("busquedas", [])
    salida = []
    for ub in li.get("ubicaciones", []):
        for t in terminos:
            params = {"keywords": t, "location": ub["location"], "f_TPR": f"r{dias * 86400}", "sortBy": "DD"}
            mods = ub.get("modalidad") or cfg.get("modalidad_aceptada", [])
            wt = ",".join(MODALIDAD[m] for m in mods if m in MODALIDAD)
            if wt:
                params["f_WT"] = wt
            if ub.get("distancia_millas"):
                params["distance"] = ub["distancia_millas"]
            if li.get("nivel_experiencia"):
                params["f_E"] = ",".join(str(x) for x in li["nivel_experiencia"])
            salida.append((f"{t} · {ub['location']}", "https://www.linkedin.com/jobs/search/?" + urlencode(params)))
    return salida


if __name__ == "__main__":
    for etiqueta, url in urls():
        print(f"{etiqueta}\n  {url}")
