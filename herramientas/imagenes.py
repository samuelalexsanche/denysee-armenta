"""Fotos de su trabajo -> WebP en dos tamaños; casos de antes y después (labios);
imagen para redes (1200x630) e íconos a partir de su logo. Lee las fotos de la carpeta
del cliente en asesor-de-negocios (fuera de este repo)."""
import json
from pathlib import Path
from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
FOTOS = Path.home() / "Downloads/claude/asesor-de-negocios/clientes/denysee-armenta/imagenes"
SALIDA = RAIZ / "docs" / "assets" / "img"
GALERIAS = ["russian-lips", "rinomodelacion", "marcaje-mandibular", "hilos-tensores", "toxina-botulinica", "hifu"]
CASOS = ["04", "07", "10", "12"]  # composiciones de labios: arriba antes, abajo después
MARINO, ORO, MARFIL = (20, 33, 61), (200, 179, 138), (246, 243, 237)


def webp(im, destino, lado):
    im = im.copy()
    im.thumbnail((lado, lado), Image.LANCZOS)
    destino.parent.mkdir(parents=True, exist_ok=True)
    im.save(destino, "WEBP", quality=78, method=6)
    return im.size


inventario = {}
for g in GALERIAS:
    lista = []
    for f in sorted((FOTOS / g).iterdir()):
        if f.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        base = SALIDA / g / f.stem
        chico = webp(im, base.with_name(f"{f.stem}-480.webp"), 480)
        grande = webp(im, base.with_name(f"{f.stem}-1200.webp"), 1200)
        lista.append({"id": f.stem, "chico": list(chico), "grande": list(grande)})
    inventario[g] = lista

casos = []
for c in CASOS:
    im = ImageOps.exif_transpose(Image.open(FOTOS / "russian-lips" / f"{c}.jpeg")).convert("RGB")
    w, h = im.size
    antes, despues = im.crop((0, 0, w, h // 2)), im.crop((0, h // 2, w, h))
    for nombre, parte in (("antes", antes), ("despues", despues)):
        webp(parte, SALIDA / "casos" / f"labios-{c}-{nombre}-1200.webp", 1200)
        webp(parte, SALIDA / "casos" / f"labios-{c}-{nombre}-600.webp", 600)
    casos.append({"id": c, "tam": [1200, 600]})
inventario["casos"] = casos

# Logo sobre marino: alfa por distancia al blanco; dorado se queda dorado, marino pasa a marfil.
logo = Image.open(RAIZ / "fuente" / "logo-facebook.jpg").convert("RGB")
w, h = logo.size
capa = Image.new("RGBA", (w, h))
lp, cp = logo.load(), capa.load()
for y in range(h):
    for x in range(w):
        r, g, b = lp[x, y]
        a = max(0, min(255, int((765 - (r + g + b)) * 2.2)))
        es_oro = r - b > 20
        cp[x, y] = (*(ORO if es_oro else MARFIL), a)
caja = capa.getbbox()
capa = capa.crop(caja)

og = Image.new("RGB", (1200, 630), MARINO)
marca = capa.copy(); marca.thumbnail((620, 400), Image.LANCZOS)
og.paste(marca, ((1200 - marca.width) // 2, (630 - marca.height) // 2), marca)
og.save(RAIZ / "docs" / "og.jpg", quality=88)

# Íconos: solo el monograma (arriba del logo) en dorado sobre marino.
mono = capa.crop((0, 0, capa.width, int(capa.height * 0.53)))
mono = mono.crop(mono.getbbox())
for lado, nombre in ((180, "apple-touch-icon.png"), (32, "favicon-32.png"), (512, "icono-512.png")):
    lienzo = Image.new("RGB", (lado, lado), MARINO)
    m = mono.copy(); m.thumbnail((int(lado * .72), int(lado * .72)), Image.LANCZOS)
    lienzo.paste(m, ((lado - m.width) // 2, (lado - m.height) // 2), m)
    lienzo.save(RAIZ / "docs" / nombre)

(RAIZ / "herramientas" / "inventario.json").write_text(json.dumps(inventario, indent=1))
print({k: len(v) for k, v in inventario.items()})

# Imágenes ilustrativas de cada tratamiento (generadas con Kie, en generadas/; no son resultados).
GENERADAS = RAIZ / "generadas"
ilustrativas = {}
for f in sorted(GENERADAS.glob("*.jpg")):
    im = Image.open(f).convert("RGB")
    a = webp(im, SALIDA / "tratamientos" / f"{f.stem}-480.webp", 600)
    b = webp(im, SALIDA / "tratamientos" / f"{f.stem}-960.webp", 1152)
    ilustrativas[f.stem] = {"chico": list(a), "grande": list(b)}
inventario["ilustrativas"] = ilustrativas
(RAIZ / "herramientas" / "inventario.json").write_text(json.dumps(inventario, indent=1))
print("ilustrativas:", len(ilustrativas))
