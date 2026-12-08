#!/usr/bin/env python3
"""Te avisa cuando el agente te necesita (captcha, inicio de sesión, pregunta, lista lista para revisar).

- Suena durante --segundos (10 por defecto) o hasta que muevas el ratón, lo que pase antes.
- Muestra una notificación en el escritorio.
- (Opcional) Te manda un aviso al móvil con la app gratuita ntfy (ver README / preferencias.yaml).

Solo usa la librería estándar de Python. Funciona en Windows y Mac (en Linux, sonido básico).

Uso:
  python scripts/alerta.py --motivo "Captcha en LinkedIn"
  python scripts/alerta.py --motivo "Top 20 listo para revisar" --segundos 5
  python scripts/alerta.py --motivo "Búsqueda terminada" --sonido fin --segundos 30   → sonido distinto (fin de búsqueda)
  python scripts/alerta.py --prueba        → prueba sonido + notificación + móvil
"""
import argparse
import math
import platform
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SO = platform.system()  # "Windows", "Darwin", "Linux"

# Sonidos de macOS: "aviso" = te necesito (Glass) · "fin" = búsqueda terminada (Hero)
SONIDOS_MAC = {"aviso": "Sosumi", "fin": "Submarine"}
SONIDO = "aviso"


# ---------------------------------------------------------------- posición del ratón (sin dependencias)

def posicion_raton():
    try:
        if SO == "Windows":
            import ctypes
            from ctypes import wintypes
            pt = wintypes.POINT()
            ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
            return pt.x, pt.y
        if SO == "Darwin":
            import ctypes
            import ctypes.util
            cg = ctypes.cdll.LoadLibrary(ctypes.util.find_library("ApplicationServices"))

            class CGPoint(ctypes.Structure):
                _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]

            cg.CGEventCreate.restype = ctypes.c_void_p
            cg.CGEventCreate.argtypes = [ctypes.c_void_p]
            cg.CGEventGetLocation.restype = CGPoint
            cg.CGEventGetLocation.argtypes = [ctypes.c_void_p]
            cg.CFRelease.argtypes = [ctypes.c_void_p]
            ev = cg.CGEventCreate(None)
            p = cg.CGEventGetLocation(ev)
            cg.CFRelease(ev)
            return p.x, p.y
        if shutil.which("xdotool"):
            out = subprocess.run(["xdotool", "getmouselocation"], capture_output=True, text=True).stdout
            partes = dict(x.split(":") for x in out.split()[:2])
            return int(partes["x"]), int(partes["y"])
    except Exception:
        pass
    return None


# ---------------------------------------------------------------- sonido

def pitido():
    """Un pitido de ~0,6 s."""
    try:
        if SO == "Windows":
            import winsound
            if SONIDO == "fin":
                winsound.Beep(600, 300)
                winsound.Beep(800, 300)
                winsound.Beep(1000, 300)
            else:
                winsound.Beep(1200, 250)
                winsound.Beep(900, 250)
            return
        if SO == "Darwin":
            subprocess.run(["afplay", f"/System/Library/Sounds/{SONIDOS_MAC[SONIDO]}.aiff"], timeout=4)
            return
        for cmd in (["paplay", "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga"],
                    ["aplay", "-q", "/usr/share/sounds/alsa/Front_Center.wav"]):
            if shutil.which(cmd[0]) and Path(cmd[-1]).exists():
                subprocess.run(cmd, timeout=5)
                return
    except Exception:
        pass
    sys.stdout.write("\a")
    sys.stdout.flush()
    time.sleep(0.6)


def sonar(segundos: float):
    """Suena hasta `segundos` o hasta que el ratón se mueva más de 40 px."""
    inicio = posicion_raton()
    fin = time.time() + segundos
    while time.time() < fin:
        pitido()
        # pequeña pausa entre pitidos, comprobando el ratón
        hasta = time.time() + 0.4
        while time.time() < hasta:
            ahora = posicion_raton()
            if inicio and ahora and math.dist(inicio, ahora) > 40:
                print("Ratón movido: alerta detenida.")
                return True
            time.sleep(0.1)
    return False


# ---------------------------------------------------------------- notificaciones

def notificar_escritorio(titulo: str, texto: str):
    try:
        if SO == "Darwin":
            t = texto.replace('"', "'")
            subprocess.Popen(["osascript", "-e", f'display notification "{t}" with title "{titulo}" sound name "{SONIDOS_MAC[SONIDO]}"'])
        elif SO == "Windows":
            t = texto.replace("'", "’")
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$n=New-Object System.Windows.Forms.NotifyIcon;"
                "$n.Icon=[System.Drawing.SystemIcons]::Warning;$n.Visible=$true;"
                f"$n.ShowBalloonTip(15000,'{titulo}','{t}',[System.Windows.Forms.ToolTipIcon]::Warning);"
                "Start-Sleep -s 16;$n.Dispose()"
            )
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        elif shutil.which("notify-send"):
            subprocess.Popen(["notify-send", "-u", "critical", titulo, texto])
    except Exception:
        pass


def tema_ntfy():
    try:
        import yaml
        cfg = yaml.safe_load((RAIZ / "perfil" / "preferencias.yaml").read_text(encoding="utf-8")) or {}
        return (cfg.get("alertas") or {}).get("ntfy_tema")
    except Exception:
        return None


def notificar_movil(titulo: str, texto: str):
    tema = tema_ntfy()
    if not tema:
        return False
    try:
        req = urllib.request.Request(f"https://ntfy.sh/{tema}", data=texto.encode("utf-8"), method="POST",
                                     headers={"Title": titulo.encode("utf-8"), "Priority": "high",
                                              "Tags": "warning"})
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception as e:
        print(f"(aviso al móvil no enviado: {e})")
        return False


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--motivo", default="El agente de empleo te necesita")
    ap.add_argument("--segundos", type=float, default=10)
    ap.add_argument("--sin-movil", action="store_true")
    ap.add_argument("--sonido", choices=["aviso", "fin"], default="aviso",
                    help="aviso = te necesito (por defecto) · fin = búsqueda terminada")
    ap.add_argument("--prueba", action="store_true")
    ap.add_argument("--desde-hook", action="store_true", help="lo llama Claude Code (lee el mensaje por stdin)")
    a = ap.parse_args()
    global SONIDO
    SONIDO = a.sonido
    if a.desde_hook:
        try:
            import json
            datos = json.loads(sys.stdin.read() or "{}")
            a.motivo = datos.get("message") or "Claude está esperando tu respuesta"
        except Exception:
            a.motivo = "Claude está esperando tu respuesta"
    if a.prueba:
        a.motivo = "Prueba de alerta del agente de empleo"
        print(f"Sistema: {SO} · ratón detectable: {posicion_raton() is not None} · móvil: {bool(tema_ntfy())}")

    titulo = "Agente de empleo"
    notificar_escritorio(titulo, a.motivo)
    if not a.sin_movil:
        threading.Thread(target=notificar_movil, args=(titulo, a.motivo), daemon=True).start()
    print(f"🔔 ALERTA: {a.motivo}")
    sonar(a.segundos)
    time.sleep(0.5)  # deja terminar el envío al móvil


if __name__ == "__main__":
    main()
