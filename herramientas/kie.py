"""Cliente mínimo de Kie AI con los candados aprendidos:
- se niega a generar si la red manda tempfile.aiquickdraw.com a un sinkhole;
- fuerza IPv4 (en IPv6 las llamadas se quedaban colgadas);
- anota cada taskId en generadas/tareas.json ANTES de esperar o bajar;
- un fallo de descarga nunca regenera: se vuelve a bajar por taskId.
La llave se lee de ~/.claude/skills/carrusel/SKILL.md y nunca se imprime."""
import json
import re
import socket
import ssl
import subprocess
import time
import urllib.request
from pathlib import Path

_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]

BASE = "https://api.kie.ai"
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
RAIZ = Path(__file__).resolve().parent.parent
TAREAS = RAIZ / "generadas" / "tareas.json"


def llave():
    texto = (Path.home() / ".claude/skills/carrusel/SKILL.md").read_text()
    m = re.search(r"Key:\s*`([^`]+)`", texto)
    if not m:
        raise SystemExit("No encontré la llave de Kie en la skill de carruseles.")
    return m.group(1).strip()


def red_bloqueada():
    salida = subprocess.run(["dig", "A", "tempfile.aiquickdraw.com", "+short"], capture_output=True, text=True).stdout
    return "sinkhole" in salida.lower() or not salida.strip()


def _pedir(metodo, ruta, cuerpo=None):
    req = urllib.request.Request(BASE + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Authorization": f"Bearer {llave()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return json.loads(r.read())


def saldo():
    return _pedir("GET", "/api/v1/chat/credit").get("data")


def tareas():
    return json.loads(TAREAS.read_text()) if TAREAS.exists() else {}


def guardar(t):
    TAREAS.parent.mkdir(parents=True, exist_ok=True)
    TAREAS.write_text(json.dumps(t, indent=1, ensure_ascii=False))


def crear(nombre, prompt, aspecto="4:5", resolucion="2K", modelo="nano-banana-pro"):
    t = tareas()
    if nombre in t:
        return t[nombre]["taskId"]  # ya existe: nunca regenera
    if red_bloqueada():
        raise SystemExit("La red bloquea las descargas de Kie (sinkhole). No genero nada.")
    if modelo == "google/nano-banana":
        entrada = {"prompt": prompt, "image_size": aspecto, "output_format": "jpeg"}
    else:
        entrada = {"prompt": prompt, "aspect_ratio": aspecto, "resolution": resolucion, "output_format": "jpg"}
    r = _pedir("POST", "/api/v1/jobs/createTask", {"model": modelo, "input": entrada})
    if r.get("code") != 200:
        raise SystemExit(f"Kie rechazó {nombre}: {r.get('msg')}")
    t[nombre] = {"taskId": r["data"]["taskId"], "prompt": prompt}
    guardar(t)
    return t[nombre]["taskId"]


def estado(task_id):
    d = _pedir("GET", f"/api/v1/jobs/recordInfo?taskId={task_id}")["data"]
    urls = []
    if d.get("resultJson"):
        urls = json.loads(d["resultJson"]).get("resultUrls", [])
    return d.get("state"), urls, d.get("failMsg")


def bajar(nombre, destino, espera=600):
    t = tareas()
    hasta = time.time() + espera
    while time.time() < hasta:
        est, urls, falla = estado(t[nombre]["taskId"])
        if est == "success" and urls:
            t[nombre]["url"] = urls[0]; guardar(t)
            for intento in range(4):
                try:
                    with urllib.request.urlopen(urls[0], timeout=90, context=CTX) as r:
                        datos = r.read()
                    if datos:
                        Path(destino).parent.mkdir(parents=True, exist_ok=True)
                        Path(destino).write_bytes(datos)
                        return True
                except Exception:
                    time.sleep(5 * (intento + 1))
            return False
        if est == "fail":
            t[nombre]["falla"] = falla; guardar(t)
            return False
        time.sleep(6)
    return False


if __name__ == "__main__":
    print("red bloqueada:", red_bloqueada())
    print("saldo:", saldo())
