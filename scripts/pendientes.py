#!/usr/bin/env python3
"""Cola de cosas que esperan al candidato, para que el agente NO se pare.

Cuando una candidatura necesita tu intervención (captcha, login, pregunta…), el agente la aparca aquí,
te avisa (sonido + móvil, en segundo plano) y sigue con las demás. Puedes ver la cola en
  CV/PENDIENTES.md
y responder en el chat en cualquier momento: "hecho 2", "hecho todo", o la respuesta a una pregunta.

Uso (lo usa el agente):
  python scripts/pendientes.py add --motivo "Captcha en Workday" [--id ID_SEGUIMIENTO] [--url URL]
                                   [--tipo captcha|login|pregunta|aprobacion|otro] [--accion "qué debe hacer el candidato"]
  python scripts/pendientes.py list                    → pendientes abiertos
  python scripts/pendientes.py resolver N [--nota ..]  → marca resuelto (y devuelve la candidatura a su estado)
  python scripts/pendientes.py recordar                → re-avisa si hay pendientes > 20 min sin aviso
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from carpeta_cv import carpeta_cv  # noqa: E402
import tracker  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FMT = "%Y-%m-%d %H:%M"


def ruta_json():
    return carpeta_cv() / ".pendientes.json"


def cargar():
    p = ruta_json()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def guardar(items):
    ruta_json().write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    abiertos = [i for i in items if not i.get("resuelto")]
    lineas = ["# Pendientes para el candidato", "",
              f"Actualizado: {datetime.now().strftime(FMT)} · Abiertos: {len(abiertos)}", "",
              "Resuélvelos cuando puedas y escribe en el chat `hecho N` (o la respuesta a la pregunta).",
              "El agente sigue trabajando con el resto mientras tanto.", ""]
    if abiertos:
        lineas += ["| N | Desde | Tipo | Empresa / puesto | Qué necesito | Enlace |", "|---|---|---|---|---|---|"]
        for i in abiertos:
            lineas.append(f"| {i['n']} | {i['desde']} | {i['tipo']} | {i.get('oferta', '-')} | "
                          f"{i['motivo']}{' → ' + i['accion'] if i.get('accion') else ''} | {i.get('url', '')} |")
    else:
        lineas.append("Nada pendiente ✅")
    (carpeta_cv() / "PENDIENTES.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def alerta_en_segundo_plano(motivo, sonido="aviso", segundos=None):
    """Lanza la alerta sin esperar a que termine el sonido."""
    kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    cmd = [sys.executable, str(RAIZ / "scripts" / "alerta.py"), "--motivo", motivo, "--sonido", sonido]
    if segundos:
        cmd += ["--segundos", str(segundos)]
    subprocess.Popen(cmd, **kwargs)


def cmd_add(a):
    items = cargar()
    oferta = ""
    if a.id:
        filas = tracker.leer()
        for f in filas:
            if f.get("ID") == str(a.id):
                oferta = f"{f.get('Empresa')} – {f.get('Puesto')}"
                if any(i.get("id") == str(a.id) and not i.get("resuelto") for i in items):
                    print(f"Ya hay un pendiente abierto para ID={a.id}; no lo duplico.")
                    return
                estado_previo = f.get("Estado")
                f["Estado"] = "Esperando al candidato"
                f["Proxima accion"] = a.motivo
                tracker.escribir(filas)
                break
        else:
            estado_previo = ""
    else:
        estado_previo = ""
    n = max([i["n"] for i in items] or [0]) + 1
    ahora = datetime.now().strftime(FMT)
    items.append({"n": n, "desde": ahora, "ultimo_aviso": ahora, "tipo": a.tipo, "motivo": a.motivo,
                  "accion": a.accion, "id": str(a.id) if a.id else "", "oferta": oferta, "url": a.url,
                  "estado_previo": estado_previo, "resuelto": False})
    guardar(items)
    alerta_en_segundo_plano(f"[{n}] {a.motivo}" + (f" · {oferta}" if oferta else ""), a.sonido, a.segundos)
    print(f"Pendiente N={n} aparcado y avisado. SIGUE con lo siguiente.")


def cmd_list(a):
    abiertos = [i for i in cargar() if not i.get("resuelto")]
    if not abiertos:
        print("Sin pendientes.")
        return
    for i in abiertos:
        print(f"N={i['n']} · {i['tipo']} · desde {i['desde']} · {i.get('oferta') or '-'} · {i['motivo']} · {i.get('url', '')}")


def cmd_resolver(a):
    items = cargar()
    for i in items:
        if i["n"] == a.n and not i.get("resuelto"):
            i["resuelto"] = True
            i["resuelto_en"] = datetime.now().strftime(FMT)
            i["nota"] = a.nota or ""
            if i.get("id"):
                filas = tracker.leer()
                for f in filas:
                    if f.get("ID") == i["id"] and f.get("Estado") == "Esperando al candidato":
                        f["Estado"] = i.get("estado_previo") or "Pendiente de aprobación"
                        f["Proxima accion"] = "Retomar: " + (a.nota or "resuelto por el candidato")
                tracker.escribir(filas)
            guardar(items)
            print(f"N={a.n} resuelto. Retoma la candidatura {i.get('oferta') or ''}".strip())
            return
    sys.exit(f"No hay pendiente abierto N={a.n}")


def cmd_recordar(a):
    items = cargar()
    ahora = datetime.now()
    viejos = [i for i in items if not i.get("resuelto")
              and ahora - datetime.strptime(i["ultimo_aviso"], FMT) >= timedelta(minutes=a.minutos)]
    if not viejos:
        print("Nada que recordar.")
        return
    for i in viejos:
        i["ultimo_aviso"] = ahora.strftime(FMT)
    guardar(items)
    abiertos = sum(1 for i in items if not i.get("resuelto"))
    alerta_en_segundo_plano(f"Recordatorio: {abiertos} pendiente(s) te esperan (ver PENDIENTES.md)")
    print(f"Recordatorio enviado ({abiertos} abiertos).")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--motivo", required=True)
    s.add_argument("--id")
    s.add_argument("--url", default="")
    s.add_argument("--tipo", default="otro", choices=["captcha", "login", "pregunta", "aprobacion", "otro"])
    s.add_argument("--accion", default="")
    s.add_argument("--sonido", choices=["aviso", "fin"], default="aviso",
                   help="fin = sonido distinto para 'búsqueda terminada'")
    s.add_argument("--segundos", type=float, help="duración del sonido (por defecto la de alerta.py)")
    s.set_defaults(f=cmd_add)
    s = sub.add_parser("list")
    s.set_defaults(f=cmd_list)
    s = sub.add_parser("resolver")
    s.add_argument("n", type=int)
    s.add_argument("--nota")
    s.set_defaults(f=cmd_resolver)
    s = sub.add_parser("recordar")
    s.add_argument("--minutos", type=int, default=20)
    s.set_defaults(f=cmd_recordar)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
