"""Pasa a vector el logo de su Facebook (fuente/logo-facebook.jpg): monograma "DA" y
"Medicina Estética" en dorado, "Denysee Armenta" en azul marino. Separa por color y
traza cada parte con potrace. Salida: docs/assets/logo/*.svg"""
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "fuente" / "logo-facebook.jpg"
SALIDA = RAIZ / "docs" / "assets" / "logo"
ESCALA = 4

im = Image.open(ORIGEN).convert("RGB")
im = im.resize((im.width * ESCALA, im.height * ESCALA), Image.LANCZOS)
w, h = im.size
px = im.load()


def mascara(es, y0, y1):
    m = Image.new("1", (w, h), 1)  # 1 = blanco (fondo) para potrace
    mp = m.load()
    for y in range(int(y0 * ESCALA), int(y1 * ESCALA)):
        for x in range(w):
            if es(px[x, y]):
                mp[x, y] = 0
    # Quita el ruido del JPG: desenfoca la máscara y vuelve a umbralizar.
    from PIL import ImageFilter
    suave = m.convert("L").filter(ImageFilter.GaussianBlur(ESCALA * 1.1))
    return suave.point(lambda v: 255 if v > 128 else 0).convert("1")


def dorado(p):
    r, g, b = p
    return r - b > 28 and r > 120 and (r + g + b) < 690


def marino(p):
    r, g, b = p
    return b - r > 8 and (r + g + b) < 330


def trazar(m, nombre):
    pbm = SALIDA / f"{nombre}.pbm"
    m.save(pbm)
    svg = SALIDA / f"{nombre}.svg"
    subprocess.run(["potrace", str(pbm), "-s", "-o", str(svg), "--turdsize", "6", "--alphamax", "1.3",
                    "--opttolerance", "0.6", "--flat"], check=True)
    pbm.unlink()
    texto = svg.read_text()
    # Recorta el lienzo a lo dibujado: potrace deja todo el tamaño de la imagen.
    caja = m.point(lambda v: 255 - v * 255).getbbox()
    x0, y0, x1, y1 = caja
    vb = f"{x0 / ESCALA * 10:.0f} {y0 / ESCALA * 10:.0f} {(x1 - x0) / ESCALA * 10:.0f} {(y1 - y0) / ESCALA * 10:.0f}"
    return texto, caja


# Zonas del logo original (812×811): monograma arriba, nombre al centro, subtítulo abajo.
partes = {
    "monograma": (dorado, 150, 410),
    "nombre": (marino, 420, 580),
    "subtitulo": (dorado, 590, 650),
}
for nombre, (es, y0, y1) in partes.items():
    m = mascara(es, y0, y1)
    texto, caja = trazar(m, nombre)
    print(nombre, "caja", caja)


# --- Limpieza: viewBox al contorno real, color heredable y logo completo ---------
ALTO = h
def limpio(nombre, caja, pad=12):
    texto = (SALIDA / f"{nombre}.svg").read_text()
    g = re.search(r"<g transform=\"[^\"]+\"[^>]*>(.*?)</g>", texto, re.S).group(1)
    x0, y0, x1, y1 = caja
    vb = (x0 - pad, y0 - pad, x1 - x0 + 2 * pad, y1 - y0 + 2 * pad)
    cuerpo = f'<g transform="translate(0,{ALTO}) scale(0.1,-0.1)">{g.strip()}</g>'
    return vb, cuerpo


cajas = {}
for nombre, (es, y0, y1) in partes.items():
    m = mascara(es, y0, y1)
    cajas[nombre] = m.point(lambda v: 255 - v * 255).getbbox()

piezas = {}
for nombre, caja in cajas.items():
    vb, cuerpo = limpio(nombre, caja)
    piezas[nombre] = (vb, cuerpo)
    (SALIDA / f"{nombre}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(str(v) for v in vb)}" '
        f'fill="currentColor" role="img" aria-label="{ {"monograma": "DA", "nombre": "Denysee Armenta", "subtitulo": "Medicina Estética"}[nombre] }">'
        f"{cuerpo}</svg>\n")

# Logo completo con sus colores: dorado champán y azul marino.
x0 = min(c[0] for c in cajas.values()) - 12; y0 = min(c[1] for c in cajas.values()) - 12
x1 = max(c[2] for c in cajas.values()) + 12; y1 = max(c[3] for c in cajas.values()) + 12
colores = {"monograma": "#C8B38A", "nombre": "#14213D", "subtitulo": "#C8B38A"}
grupos = "".join(f'<g fill="{colores[n]}">{piezas[n][1]}</g>' for n in partes)
(SALIDA / "logo.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" role="img" '
    f'aria-label="Denysee Armenta, Medicina Estética">{grupos}</svg>\n')
for f in sorted(SALIDA.glob("*.svg")):
    print(f.name, f.stat().st_size, "bytes")
