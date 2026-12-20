"""Genera el sitio de Denysee Armenta · Medicina Estética en docs/ (HTML estático).

    python3 build.py                 su dominio, abierto a Google (desde el 18-dic, Alex)
    INDEXAR=0 python3 build.py       su dominio, oculto para Google (noindex)

El contenido de cada tratamiento sale de contenido/tratamientos/*.md: es su información,
verificada contra sus mensajes (cifras incluidas). Aquí no se escribe ningún dato nuevo."""
import html
import json
import os
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DOCS = RAIZ / "docs"
SITIO = os.environ.get("SITIO", "https://denyseearmenta.com").rstrip("/")
BASE = os.environ.get("BASE", "/")
INDEXAR = os.environ.get("INDEXAR", "1") == "1"
HOY = date(2026, 12, 18).isoformat()

NEGOCIO = "Denysee Armenta · Medicina Estética"
TELEFONO_VISIBLE = "33 1530 8941"
# Verificación del dominio en su portafolio de Meta (19-dic-2026).
VERIFICACION_META = "rxr1p3l19p88n21e7tdu25azovtno4"
CORREO = "contacto@denyseearmenta.com"  # reenvía al Gmail de Alex (Email Routing, 18-dic)
TELEFONO_E164 = "+523315308941"
WHATSAPP = "523315308941"  # PENDIENTE: confirmar que es su WhatsApp (Facebook lo muestra como 331-530-8941)
DIRECCION = {"calle": "Av. Paseo de la Arboleda 1055", "colonia": "Col. Jardines del Bosque Norte",
             "ciudad": "Guadalajara", "estado": "Jalisco", "pais": "MX"}
FACEBOOK = "https://www.facebook.com/denyseearmentamedicinaestetica"
INSTAGRAM = "https://www.instagram.com/denyseearmenta_medicina/"
CONSULTA_MAPA = "Av. Paseo de la Arboleda 1055, Jardines del Bosque Norte, Guadalajara, Jalisco"
MAPA_EMBED = "https://www.google.com/maps?q=" + CONSULTA_MAPA.replace(" ", "+") + "&output=embed"
MAPA_LINK = "https://www.google.com/maps/search/?api=1&query=" + CONSULTA_MAPA.replace(" ", "+")
FRASE = "La belleza está en ti, yo solo la resalto."

# Frases de sus mensajes que NO se publican en la web: un porcentaje de mejoría es una
# promesa de resultado, que la publicidad médica no permite.
OMITIR = ["Da una mejoría del 80 al 90% en secuelas de acné."]

CATEGORIAS = [
    ("rellenos", "Rellenos con ácido hialurónico",
     "Labios, nariz, mentón, pómulos, mandíbula, ojeras y surcos, con ácido hialurónico de marca: Derma Evolution, Celosome VIP, Juvéderm, Juvéderm Voluma y Restylane."),
    ("toxina", "Toxina botulínica",
     "Líneas de expresión, sonrisa gingival, bruxismo, foxy eyes e hiperhidrosis, con toxina botulínica marca Botox."),
    ("piel", "Firmeza y calidad de la piel",
     "Hilos tensores PDO, HIFU, los bioestimuladores Sculptra y PLLA Incube, y PDRN de salmón."),
    ("cuerpo", "Cuerpo y piel",
     "Lipo sin cirugía con enzimas, relleno y proyección de glúteos y eliminación de lunares."),
]

# slug, archivo, nombre, categoría, galería, precio (tarjeta), detalle del precio, precio para schema,
# breve (de su propia descripción), nombre en el mensaje de WhatsApp
T = [
    ("russian-lips", "01-russian-lips-relleno-de-labios", "Russian Lips", "rellenos", "russian-lips",
     "$1,999", "1.1 ml de Derma Evolution", 1999,
     "Relleno de labios con técnica rusa: evita que se proyecten hacia adelante, la conocida boca de pato.", "Russian Lips"),
    ("rinomodelacion", "02-rinomodelacion-nariz-sin-cirugia", "Rinomodelación", "rellenos", "rinomodelacion",
     "$2,999", "1.0 ml de Juvéderm", 2999,
     "Mejora la anatomía de la nariz y moldea irregularidades con ácido hialurónico, sin cirugía.", "rinomodelación"),
    ("marcaje-mandibular", "04-marcaje-mandibular-acido-hialuronico", "Marcaje mandibular", "rellenos", "marcaje-mandibular",
     "$13,999", "10 ml de Celosome VIP", 13999,
     "Separa el cuello del rostro para que luzca más afilado, fresco y definido.", "marcaje mandibular"),
    ("modelado-de-menton", "06-modelado-de-menton", "Modelado de mentón", "rellenos", None,
     "$2,999", "Juvéderm Voluma", 2999,
     "Proyección y definición del mentón para mejorar la proporción del perfil.", "modelado de mentón"),
    ("proyeccion-de-pomulos", "07-proyeccion-de-pomulos", "Proyección de pómulos", "rellenos", None,
     "$5,999", "2 ml de Juvéderm Voluma", 5999,
     "Volumen y proyección en los pómulos que define la estructura del rostro.", "proyección de pómulos"),
    ("relleno-de-ojeras", "08-relleno-de-ojeras", "Relleno de ojeras", "rellenos", None,
     "$5,499", "1 ml de Restylane", 5499,
     "Rellena el hundimiento de la ojera y devuelve frescura a la mirada.", "relleno de ojeras"),
    ("relleno-de-surco-nasogeniano", "10-relleno-de-surco-nasogeniano", "Relleno de surco nasogeniano", "rellenos", None,
     "$5,999", "2 ml de Juvéderm", 5999,
     "Suaviza los pliegues que van de la nariz a las comisuras de los labios.", "relleno de surco nasogeniano"),
    ("relleno-de-lineas-de-expresion", "09-relleno-de-lineas-de-expresion-profundas", "Relleno de líneas de expresión profundas", "rellenos", None,
     "$1,998", "por ml", 1998,
     "Suaviza las líneas profundas, rellena los surcos y recupera volumen.", "relleno de líneas de expresión"),
    ("armonizacion-facial", "14-armonizacion-facial", "Armonización facial", "rellenos", None,
     "Según lo que elijas", "cada tratamiento con su precio", None,
     "Combina varios procedimientos para mejorar la proporción y la armonía del rostro.", "armonización facial"),
    ("hialuronidasa", "24-hialuronidasa", "Hialuronidasa", "rellenos", None,
     "Se cotiza", "por WhatsApp", None,
     "Enzima que disuelve ácido hialurónico aplicado antes: corrige excesos, asimetrías y migración.", "hialuronidasa"),
    ("botox", "03-toxina-botulinica-botox", "Toxina botulínica (botox)", "toxina", "toxina-botulinica",
     "Desde $999", "por zona", 999,
     "Suaviza y previene las líneas de expresión sin quitarte expresividad.", "botox"),
    ("sonrisa-gingival", "20-sonrisa-gingival", "Sonrisa gingival", "toxina", None,
     "$2,499", "por zona", 2499,
     "Disminuye cuánto se ven las encías al sonreír, con toxina botulínica.", "sonrisa gingival"),
    ("bruxismo", "22-bruxismo", "Bruxismo", "toxina", None,
     "$5,499", "toxina botulínica", 5499,
     "Relaja los maseteros para reducir el apretamiento dental y la tensión de la mandíbula.", "bruxismo"),
    ("foxy-eyes", "23-foxy-eyes", "Foxy eyes", "toxina", None,
     "$999", "toxina botulínica", 999,
     "Eleva la cola de las cejas para una mirada más abierta, con un lifting sutil.", "foxy eyes"),
    ("hiperhidrosis", "21-hiperhidrosis", "Hiperhidrosis", "toxina", None,
     "$5,999", "toxina botulínica", 5999,
     "Disminuye la sudoración excesiva con toxina botulínica.", "hiperhidrosis"),
    ("hilos-tensores-pdo", "11-hilos-tensores-pdo", "Hilos tensores PDO", "piel", "hilos-tensores",
     "$7,999", "hasta 6 hilos", 7999,
     "Reposicionan y tensan los tejidos y favorecen la producción de colágeno.", "hilos tensores"),
    ("hifu", "18-hifu-lifting-sin-cirugia", "HIFU, lifting sin cirugía", "piel", "hifu",
     "$2,999", "por sesión", 2999,
     "Ultrasonido focalizado que estimula colágeno y da un efecto lifting sin cirugía.", "HIFU"),
    ("sculptra", "17-bioestimulador-sculptra", "Sculptra, bioestimulador de colágeno", "piel", None,
     "$7,499", "por sesión", 7499,
     "Bioestimulador de colágeno para firmeza, estructura y flacidez, con efecto lifting.", "Sculptra"),
    ("plla-incube", "16-plla-incube-full-face", "PLLA Incube full face", "piel", None,
     "$11,999", "full face", 11999,
     "Estimula el colágeno de forma progresiva: firmeza, elasticidad y textura de la piel.", "PLLA Incube"),
    ("pdrn-de-salmon", "19-kiara-reju-y-rejuran", "PDRN de salmón: Kiara Reju y Rejuran", "piel", None,
     "Desde $3,999", "por sesión", 3999,
     "Kiara Reju lleva PDRN de salmón, ácido hialurónico y niacinamida; también Rejuran.", "PDRN de salmón"),
    ("enzimas-lipo-sin-cirugia", "12-enzimas-lipo-sin-cirugia", "Enzimas: lipo sin cirugía", "cuerpo", None,
     "$5,999", "por zona", 5999,
     "Ayudan a reducir grasa localizada y a mejorar el contorno de la zona tratada.", "lipo sin cirugía"),
    ("relleno-de-gluteos", "13-relleno-y-proyeccion-de-gluteos", "Relleno y proyección de glúteos", "cuerpo", None,
     "$14,999", "50 ml de Derma Corpus", 14999,
     "Volumen, proyección y simetría en los glúteos; permite corregir hip dips.", "relleno de glúteos"),
    ("eliminacion-de-lunares", "15-eliminacion-de-lunares", "Eliminación de lunares", "cuerpo", None,
     "Se cotiza", "con foto del lunar", None,
     "Por electrocauterización, con resultados inmediatos. Se cotiza con una foto.", "eliminación de lunares"),
]
TRATAMIENTOS = [dict(zip(("slug", "archivo", "nombre", "cat", "galeria", "precio", "detalle", "valor", "breve", "wa"), t)) for t in T]
INVENTARIO = json.loads((RAIZ / "herramientas" / "inventario.json").read_text())
SVG = {n: (DOCS / "assets" / "logo" / f"{n}.svg").read_text().strip() for n in ("monograma", "nombre", "subtitulo")}


def e(t):
    return html.escape(str(t), quote=True)


def url(ruta=""):
    return BASE + ruta


def absoluta(ruta=""):
    return SITIO + "/" + ruta


def wa(tema=None):
    texto = f"Hola, vi su página y quiero información de {tema}" if tema else "Hola, vi su página y quiero agendar una cita"
    from urllib.parse import quote
    return f"https://wa.me/{WHATSAPP}?text={quote(texto)}"


def svg(nombre, clase):
    """Usa el símbolo definido una vez por página (sprite())."""
    _, _, w, h = re.search(r'viewBox="([^"]+)"', SVG[nombre]).group(1).split()
    return f'<svg class="{clase}" viewBox="0 0 {w} {h}" fill="currentColor" focusable="false" aria-hidden="true"><use href="#s-{nombre}" width="{w}" height="{h}"/></svg>'


def sprite():
    simbolos = []
    for nombre in ("monograma", "nombre"):
        vb = re.search(r'viewBox="([^"]+)"', SVG[nombre]).group(1)
        interior = re.search(r"(<g transform.*</g>)", SVG[nombre], re.S).group(1)
        simbolos.append(f'<symbol id="s-{nombre}" viewBox="{vb}">{interior}</symbol>')
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">{"".join(simbolos)}</svg>'


ICONO = {
    "flecha": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 20.5l1.3-4.2A8.5 8.5 0 1 1 8 19.4z"/><path d="M9 8.8c0 3.3 2.9 6.2 6.2 6.2l1.1-1.6-1.9-1-1 .9c-1.2-.5-2.1-1.4-2.6-2.6l.9-1-1-1.9z"/></svg>',
    "mas": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
}


# --- Contenido de sus archivos -----------------------------------------------------------
def leer_md(archivo):
    texto = (RAIZ / "contenido" / "tratamientos" / f"{archivo}.md").read_text(encoding="utf-8")
    for frase in OMITIR:
        texto = texto.replace(frase, "").replace(frase.replace(" ", "\n"), "")
    lineas = texto.splitlines()
    titulo = lineas[0].lstrip("# ").strip()
    secciones, actual = [], None
    parrafo, lista = [], None
    def cerrar():
        nonlocal parrafo, lista
        if parrafo and actual is not None:
            actual[1].append(("p", " ".join(parrafo)))
        if lista and actual is not None:
            actual[1].append(("ul", lista))
        parrafo, lista = [], None
    for linea in lineas[1:]:
        if linea.startswith("## "):
            cerrar()
            actual = (linea[3:].strip(), [])
            secciones.append(actual)
        elif not linea.strip():
            cerrar()
        elif linea.startswith("- "):
            if parrafo:
                actual[1].append(("p", " ".join(parrafo))); parrafo = []
            lista = (lista or []) + [linea[2:].strip()]
        elif lista is not None and linea.startswith("  "):
            lista[-1] += " " + linea.strip()
        else:
            parrafo.append(linea.strip())
    cerrar()
    secciones = [(q, [b for b in bl if not (b[0] == "p" and not b[1].strip())]) for q, bl in secciones]
    return titulo, [s for s in secciones if s[1]]


def bloques_html(bloques):
    out = []
    for tipo, cont in bloques:
        if tipo == "p":
            out.append(f"<p>{e(cont)}</p>")
        else:
            out.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in cont) + "</ul>")
    return "".join(out)


def texto_plano(bloques):
    return " ".join(c if t == "p" else " ".join(c) for t, c in bloques)


# --- Piezas comunes ------------------------------------------------------------------
def cabeza(titulo, descripcion, ruta, jsonld, tema="claro", imagen="og.jpg"):
    robots = "index, follow, max-image-preview:large" if INDEXAR else "noindex, nofollow"
    return f"""<!doctype html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
<meta name="robots" content="{robots}">
<meta name="facebook-domain-verification" content="{VERIFICACION_META}">
<link rel="canonical" href="{absoluta(ruta)}">
<meta name="theme-color" content="#0d1730">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_MX">
<meta property="og:site_name" content="{e(NEGOCIO)}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{absoluta(ruta)}">
<meta property="og:image" content="{absoluta(imagen)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{url('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{url('favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{url('apple-touch-icon.png')}">
<link rel="preload" href="{url('assets/fuentes/dm-serif-display-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{url('assets/fuentes/figtree-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{url('assets/css/fuentes.css')}">
<link rel="stylesheet" href="{url('assets/css/sitio.css')}">
<script>if(!matchMedia("(prefers-reduced-motion: reduce)").matches){{document.documentElement.classList.add("anima");setTimeout(function(){{if(!window.gsap)document.documentElement.classList.remove("anima")}},3500)}}</script>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body data-tema="{tema}">
<a class="saltar" href="#contenido">Saltar al contenido</a>
{sprite()}
"""


NAV = [("tratamientos/", "Tratamientos"), ("#resultados", "Resultados"), ("agenda/", "Tu cita"), ("#ubicacion", "Ubicación")]


def cabecera(actual=""):
    def enlace(ruta, texto):
        destino = url(ruta) if not ruta.startswith("#") else url("") + ruta
        marca = ' aria-current="page"' if actual and ruta == actual else ""
        return f'<li><a href="{destino}"{marca}>{texto}</a></li>'
    items = "".join(enlace(r, t) for r, t in NAV)
    return f"""<header class="cabecera">
 <div class="contenedor">
  <a class="marca" href="{url()}" aria-label="{e(NEGOCIO)}, inicio">{svg('monograma', 'marca-mono')}{svg('nombre', 'marca-nombre')}</a>
  <nav class="nav" aria-label="Principal"><ul>{items}</ul></nav>
  <a class="boton boton--oro" href="{wa()}" data-cta="cabecera">{ICONO['whatsapp']}Agenda por WhatsApp</a>
  <button class="menu-boton" type="button" data-abre-menu aria-expanded="false" aria-controls="menu">Menú</button>
 </div>
</header>
<div class="menu" id="menu" hidden>
 <button class="menu-cerrar" type="button" data-cierra-menu>Cerrar</button>
 <ul>{items}</ul>
 <a class="boton boton--oro" href="{wa()}" data-cta="menu">{ICONO['whatsapp']}Agenda por WhatsApp</a>
</div>
"""


def pie():
    cats = "".join(f'<li><a href="{url("tratamientos/")}#{c}">{e(n)}</a></li>' for c, n, _ in CATEGORIAS)
    return f"""<footer class="pie oscuro">
 <div class="contenedor">
  <div class="pie-rejilla">
   <div>
    <a href="{url()}" aria-label="{e(NEGOCIO)}, inicio">{svg('nombre', 'marca-logo')}</a>
    <p class="tenue" style="margin-top:1.2rem;max-width:34ch">{e(FRASE)}</p>
   </div>
   <div>
    <h2>Tratamientos</h2>
    <ul>{cats}<li><a href="{url('tratamientos/')}">Todos con precio</a></li></ul>
   </div>
   <div>
    <h2>Consultorio</h2>
    <address class="tenue" style="font-size:.95rem;margin:0">{e(DIRECCION['calle'])}<br>{e(DIRECCION['colonia'])}<br>{e(DIRECCION['ciudad'])}, {e(DIRECCION['estado'])}</address>
    <ul style="margin-top:1rem">
     <li><a href="{wa()}" data-cta="pie">WhatsApp {e(TELEFONO_VISIBLE)}</a></li>
     <li><a href="{INSTAGRAM}" rel="me noopener" target="_blank">Instagram</a></li>
     <li><a href="{FACEBOOK}" rel="me noopener" target="_blank">Facebook</a></li>
    </ul>
   </div>
  </div>
  <div class="pie-legal">
   <span>{e(NEGOCIO)}</span>
   <a href="{url('aviso-de-privacidad/')}">Aviso de privacidad</a>
  </div>
 </div>
</footer>
<a class="barra-cta" href="{wa()}" data-cta="barra" aria-label="Agenda por WhatsApp"><span class="boton boton--oro">{ICONO['whatsapp']}Agenda por WhatsApp</span></a>
<dialog class="caja-foto" aria-label="Foto ampliada"><form method="dialog"><button type="submit">Cerrar</button></form><img alt=""><div class="navega"><button type="button" data-paso="-1">Anterior</button><span class="cuenta" aria-live="polite"></span><button type="button" data-paso="1">Siguiente</button></div></dialog>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.13.0/gsap.min.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.13.0/ScrollTrigger.min.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.13.0/SplitText.min.js" defer></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.3.11/dist/lenis.min.js" defer></script>
<script src="{url('assets/js/sitio.js')}" defer></script>
</body>
</html>
"""


def entidad():
    return {
        "@type": ["MedicalClinic", "HealthAndBeautyBusiness"],
        "@id": absoluta("#negocio"),
        "name": NEGOCIO,
        "alternateName": "Denysee Armenta Medicina Estética",
        "slogan": FRASE,
        "url": absoluta(),
        "logo": absoluta("icono-512.png"),
        "image": absoluta("og.jpg"),
        "telephone": TELEFONO_E164,
        "address": {"@type": "PostalAddress", "streetAddress": DIRECCION["calle"] + ", " + DIRECCION["colonia"],
                    "addressLocality": DIRECCION["ciudad"], "addressRegion": DIRECCION["estado"], "addressCountry": DIRECCION["pais"]},
        "areaServed": {"@type": "City", "name": "Guadalajara"},
        "currenciesAccepted": "MXN",
        # Consultorio: lunes a viernes de 9 a 19 h, sábado de 9 a 13:30 h, domingo no se labora. Así lo
        # manda ella a sus pacientes (19-dic); Alex pidió corregirlo el 20-dic (antes 9-20 y 9-14).
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
             "opens": "09:00", "closes": "19:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "13:30"},
        ],
        "sameAs": [FACEBOOK, INSTAGRAM],
    }


def img_trat(slug, alt, tam, prioridad=False):
    d = INVENTARIO["ilustrativas"][slug]
    base = url(f"assets/img/tratamientos/{slug}")
    (w1, h1), (w2, h2) = d["chico"], d["grande"]
    carga = 'fetchpriority="high"' if prioridad else 'loading="lazy"'
    return (f'<img src="{base}-480.webp" srcset="{base}-480.webp {w1}w, {base}-960.webp {w2}w" sizes="{tam}" '
            f'width="{w1}" height="{h1}" {carga} decoding="async" alt="{e(alt)}">')


def img_galeria(g, foto, alt, tam="(max-width: 900px) 70vw, 330px"):
    base = url(f"assets/img/{g}/{foto['id']}")
    w, h = foto["chico"]
    return (f'<img src="{base}-480.webp" srcset="{base}-480.webp 480w, {base}-1200.webp 1200w" sizes="{tam}" '
            f'width="{w}" height="{h}" loading="lazy" decoding="async" alt="{e(alt)}">')


# --- Inicio ----------------------------------------------------------------------------
def monograma_heroe():
    m = re.search(r'viewBox="([^"]+)"', SVG["monograma"]).group(1)
    caminos = re.findall(r'<path d="([^"]+)"', SVG["monograma"])
    d = " ".join(re.sub(r"\s+", " ", c) for c in caminos)
    transf = re.search(r'<g transform="([^"]+)"', SVG["monograma"]).group(1)
    x0, y0, w, h = (float(v) for v in m.split())
    return f"""<svg viewBox="{m}" role="img" aria-label="Monograma DA de Denysee Armenta">
 <defs>
  <linearGradient id="oro-lamina" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stop-color="#efe3c6"/><stop offset=".38" stop-color="#cdb88f"/><stop offset=".7" stop-color="#a88f5f"/><stop offset="1" stop-color="#dccaa2"/>
  </linearGradient>
  <linearGradient id="brillo" x1="0" y1="0" x2="1" y2="0">
   <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="mono-clip"><use href="#mono-ruta"/></clipPath>
 </defs>
 <path id="mono-ruta" class="mono-trazo" pathLength="1" transform="{transf}" d="{d}"/>
 <g clip-path="url(#mono-clip)" class="mono-brillo"><rect class="mono-brillo-barra" x="-900" y="{y0 - 200:.0f}" width="520" height="{h + 400:.0f}" fill="url(#brillo)" transform="skewX(-18)"/></g>
</svg>"""


def pagina_inicio():
    precios_cinta = [t for t in TRATAMIENTOS if t["valor"]]
    cinta_items = "".join(f'<li><span class="nombre">{e(t["nombre"])}</span><span class="precio">{e(t["precio"])}</span></li>' for t in precios_cinta)

    pestanas, paneles = [], []
    for i, (c, n, intro) in enumerate(CATEGORIAS):
        pestanas.append(f'<button class="pestana" type="button" role="tab" id="tab-{c}" aria-controls="panel-{c}" aria-selected="{str(i == 0).lower()}">{e(n)}</button>')
        tarjetas = []
        for t in TRATAMIENTOS:
            if t["cat"] != c:
                continue
            fotos = len(INVENTARIO.get(t["galeria"] or "", []))
            sello = f'<span class="reales">{fotos} {"trabajo real" if fotos == 1 else "trabajos reales"}</span>' if fotos else ""
            tarjetas.append(
                f'<li class="tarjeta"><a href="{url("tratamientos/" + t["slug"] + "/")}">'
                f'<figure>{img_trat(t["slug"], "", "(max-width: 640px) 46vw, (max-width: 1080px) 30vw, 280px")}</figure>'
                f'<div><h4>{e(t["nombre"])}</h4><div class="linea-precio"><strong>{e(t["precio"])}</strong><span>{e(t["detalle"])}</span></div>'
                f'<p>{e(t["breve"])}</p>{sello}</div></a></li>')
        paneles.append(f'<div class="panel-categoria" role="tabpanel" id="panel-{c}" aria-labelledby="tab-{c}"><h3>{e(n)}</h3><p>{e(intro)}</p><ul class="tarjetas">{"".join(tarjetas)}</ul></div>')

    casos = INVENTARIO["casos"]
    def caso_src(c, cual, lado):
        return url(f"assets/img/casos/labios-{c['id']}-{cual}-{lado}.webp")
    def caso_set(c, cual):
        return f"{caso_src(c, cual, 600)} 600w, {caso_src(c, cual, 1200)} 1200w"
    c0 = casos[0]
    botones_casos = "".join(
        f'<button class="caso" type="button" data-caso aria-pressed="{str(i == 0).lower()}" aria-label="Caso {i + 1} de labios" '
        f'data-antes="{caso_src(c, "antes", 1200)}" data-antes-set="{caso_set(c, "antes")}" '
        f'data-despues="{caso_src(c, "despues", 1200)}" data-despues-set="{caso_set(c, "despues")}">'
        f'<img src="{caso_src(c, "despues", 600)}" width="600" height="300" loading="lazy" decoding="async" alt=""></button>'
        for i, c in enumerate(casos))

    marcas = ["Juvéderm", "Juvéderm Voluma", "Restylane", "Derma Evolution", "Celosome VIP", "Botox", "Sculptra", "PLLA Incube", "Rejuran", "Kiara Reju", "Derma Corpus", "HA 1.5"]
    agenda_q = leer_md("50-como-agendar-y-el-apartado")[1]
    reglas_q = leer_md("51-reglas-de-la-cita")[1]
    preguntas = agenda_q + reglas_q + [
        ("¿Dónde está el consultorio?", [("p", f"El consultorio está en {DIRECCION['calle']}, {DIRECCION['colonia']}, {DIRECCION['ciudad']}, {DIRECCION['estado']}.")]),
    ]
    faq_html = "".join(
        f'<details><summary>{e(q)}{ICONO["mas"]}</summary><div class="respuesta">{bloques_html(b)}</div></details>' for q, b in preguntas)

    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": absoluta("#sitio"), "name": NEGOCIO, "url": absoluta(), "inLanguage": "es-MX"},
        {**entidad(), "description": "Medicina estética en Guadalajara: rellenos con ácido hialurónico, toxina botulínica, hilos tensores, bioestimuladores y más, con precios publicados.",
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Tratamientos", "itemListElement": [
             {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t["nombre"], "url": absoluta(f"tratamientos/{t['slug']}/")},
              **({"price": t["valor"], "priceCurrency": "MXN"} if t["valor"] and not t["precio"].startswith("Desde") else {})}
             for t in TRATAMIENTOS]}},
        {"@type": "WebPage", "@id": absoluta("#pagina"), "url": absoluta(), "name": f"{NEGOCIO} en Guadalajara",
         "isPartOf": {"@id": absoluta("#sitio")}, "about": {"@id": absoluta("#negocio")}, "dateModified": HOY, "inLanguage": "es-MX"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": texto_plano(b)}} for q, b in preguntas]},
    ]}

    cuerpo = f"""{cabecera()}
<main id="contenido">
<section class="heroe oscuro" aria-labelledby="titulo-heroe">
 <div class="contenedor heroe-rejilla">
  <div>
   <h1 id="titulo-heroe"><span class="clausula">La belleza está <span class="junto">en ti,</span></span> <em class="clausula">yo solo la resalto.</em></h1>
   <p class="entrada">Medicina estética en Guadalajara: rellenos con ácido hialurónico, toxina botulínica, hilos tensores y bioestimuladores, con precios claros.</p>
   <div class="acciones">
    <a class="boton boton--oro" href="{wa()}" data-cta="heroe">{ICONO['whatsapp']}Agenda por WhatsApp</a>
    <a class="boton boton--linea" href="{url('tratamientos/')}" data-cta="heroe-tratamientos">Ver tratamientos</a>
   </div>
  </div>
  <div class="heroe-mono"><div class="mono-lienzo">{monograma_heroe()}</div></div>
 </div>
 <div class="heroe-pie"><a href="#tratamientos"><span>Tratamientos</span><span class="linea-baja"></span></a></div>
 <span data-centinela style="position:absolute;bottom:0;height:1px;width:1px"></span>
</section>

<section class="cinta" aria-label="Precios de los tratamientos">
 <div class="cinta-pista"><ul>{cinta_items}</ul><ul aria-hidden="true">{cinta_items}</ul></div>
</section>

<section class="seccion" id="tratamientos" aria-labelledby="titulo-tratamientos">
 <div class="contenedor">
  <h2 class="titulo-seccion" id="titulo-tratamientos" data-revela>Tratamientos con <em>precio claro</em></h2>
  <p class="entrada suave" style="margin-top:1.2rem" data-revela>Cada tratamiento dice cuánto cuesta, con qué producto se hace y cuánto dura. Toca uno para ver todo.</p>
  <div class="pestanas" role="tablist" aria-label="Categorías de tratamientos" data-pestanas hidden>{''.join(pestanas)}</div>
  {''.join(paneles)}
  <p class="ilustrativa">Las fotos de estas tarjetas son ilustrativas. Los trabajos reales de Denysee están dentro de cada tratamiento.</p>
  <p style="margin-top:1.6rem"><a class="enlace-flecha" href="{url('tratamientos/')}">Ver los 23 tratamientos con precio{ICONO['flecha']}</a></p>
 </div>
</section>

<section class="seccion resultados" id="resultados" aria-labelledby="titulo-resultados">
 <div class="contenedor">
  <h2 class="titulo-seccion" id="titulo-resultados" data-revela>Antes y después de <em>Russian Lips</em></h2>
  <p class="entrada suave" style="margin-top:1.2rem" data-revela>Pacientes reales de Denysee, con su marca de agua. Cambia entre antes y después.</p>
  <div class="visor" data-visor data-vista="antes">
   <div class="visor-marco" data-profundidad>
    <img class="antes" src="{caso_src(c0, 'antes', 1200)}" srcset="{caso_set(c0, 'antes')}" sizes="(max-width: 900px) 92vw, 900px" width="1200" height="600" alt="Labios antes del Russian Lips, de frente y de perfil" loading="lazy" decoding="async">
    <img class="despues" src="{caso_src(c0, 'despues', 1200)}" srcset="{caso_set(c0, 'despues')}" sizes="(max-width: 900px) 92vw, 900px" width="1200" height="600" alt="Los mismos labios después del Russian Lips" loading="lazy" decoding="async">
    <span class="visor-etiqueta" aria-live="polite">Antes</span>
   </div>
   <div class="visor-lado">
    <div class="interruptor" role="group" aria-label="Ver antes o después">
     <span class="pildora" aria-hidden="true"></span>
     <button type="button" data-vista-boton="antes" aria-pressed="true">Antes</button>
     <button type="button" data-vista-boton="despues" aria-pressed="false">Después</button>
    </div>
    <div class="casos">{botones_casos}</div>
    <p class="nota">Russian Lips: $1,999, 1.1 ml de Derma Evolution, resultado inmediato. <a href="{url('tratamientos/russian-lips/')}">Más casos de labios</a></p>
   </div>
  </div>
 </div>
</section>

<section class="seccion propuesta" aria-labelledby="titulo-propuesta">
 <div class="contenedor">
  <h2 class="declaracion" id="titulo-propuesta" data-revela>Sabes cuánto cuesta, con qué producto y cuánto dura <em>antes de escribirle.</em></h2>
  <p class="entrada suave" style="margin-top:1.6rem" data-revela>En cada tratamiento está el precio, la marca del producto, los mililitros cuando aplica, el tiempo del procedimiento, la anestesia y cuánto dura el efecto.</p>
  <p class="marcas-titulo">Marcas con las que trabaja</p>
  <ul class="marcas">{''.join(f'<li>{e(m)}</li>' for m in marcas)}</ul>
 </div>
</section>

<section class="seccion oscuro sobre" aria-labelledby="titulo-sobre">
 <div class="contenedor sobre-rejilla">
  <div class="retrato" data-profundidad>{svg('monograma', 'marca-mono')}</div>
  <div>
   <h2 class="titulo-seccion" id="titulo-sobre" data-revela>Te atiende <em>Denysee Armenta</em></h2>
   <p class="entrada tenue" style="margin-top:1.4rem" data-revela>Medicina estética en un consultorio pequeño de Jardines del Bosque Norte, en Guadalajara. Su forma de trabajar cabe en su frase: {e(FRASE)}</p>
   <p class="tenue" data-revela>Resultados naturales, productos de marca y precios dichos desde el principio. Cada paciente recibe las indicaciones de su cita y de sus cuidados.</p>
  </div>
 </div>
</section>

<section class="seccion" id="tu-cita" aria-labelledby="titulo-cita">
 <div class="contenedor">
  <h2 class="titulo-seccion" id="titulo-cita" data-revela>Así se agenda <em>tu cita</em></h2>
  <ol class="pasos">
   <li data-revela><h3>Escríbele por WhatsApp</h3><p>Dile qué tratamiento te interesa y te manda su información completa.</p></li>
   <li data-revela><h3>Elige día y horario</h3><p>Le dices qué día se te facilita y ella revisa la disponibilidad de su agenda.</p></li>
   <li data-revela><h3>Aparta tu lugar con $500</h3><p>Por transferencia, con tu nombre completo en el concepto. Se descuentan del costo total de tu procedimiento.</p></li>
   <li data-revela><h3>Recibe tu confirmación</h3><p>Con tu comprobante, tu cita queda confirmada oficialmente y te llegan las indicaciones.</p></li>
  </ol>
  <ul class="reglas" aria-label="Indicaciones de la cita">
   <li>Tolerancia de 10 minutos</li><li>Reagendar cuesta $300</li><li>Acompañantes esperan en recepción</li><li>7 cajones de estacionamiento</li>
  </ul>
  <div class="acciones">
   <a class="boton boton--marino" href="{wa()}" data-cta="cita">{ICONO['whatsapp']}Agenda por WhatsApp</a>
   <a class="enlace-flecha" style="align-self:center" href="{url('agenda/')}">Todas las indicaciones{ICONO['flecha']}</a>
  </div>
 </div>
</section>

<section class="seccion ubicacion" id="ubicacion" aria-labelledby="titulo-ubicacion">
 <div class="contenedor ubica-rejilla">
  <div>
   <h2 class="titulo-seccion" id="titulo-ubicacion" data-revela>Consultorio en <em>Jardines del Bosque Norte</em></h2>
   <address>{e(DIRECCION['calle'])}<br>{e(DIRECCION['colonia'])}<br>{e(DIRECCION['ciudad'])}, {e(DIRECCION['estado'])}</address>
   <dl class="datos">
    <div><dt>Estacionamiento</dt><dd>7 cajones a disponibilidad. Si están ocupados, puedes quedarte sobre la avenida.</dd></div>
    <div><dt>WhatsApp</dt><dd><a href="{wa()}" data-cta="ubicacion">{e(TELEFONO_VISIBLE)}</a></dd></div>
    <div><dt>Horario del consultorio</dt><dd>Lunes a viernes, de 9:00 a. m. a 7:00 p. m.<br>Sábado, de 9:00 a. m. a 1:30 p. m.<br>Domingo no se labora.</dd></div>
   </dl>
   <p style="margin-top:1.8rem"><a class="enlace-flecha" href="{MAPA_LINK}" target="_blank" rel="noopener">Abrir en Google Maps{ICONO['flecha']}</a></p>
  </div>
  <div class="mapa" data-mapa="{e(MAPA_EMBED)}"><button class="boton boton--marino" type="button">Ver el mapa aquí</button></div>
 </div>
</section>

<section class="seccion preguntas" aria-labelledby="titulo-preguntas">
 <div class="contenedor estrecho">
  <h2 class="titulo-seccion" id="titulo-preguntas" data-revela>Preguntas <em>antes de tu cita</em></h2>
  <div style="margin-top:2rem">{faq_html}</div>
 </div>
</section>

<section class="seccion oscuro cierre" aria-labelledby="titulo-cierre">
 <div class="contenedor">
  {svg('monograma', 'marca-mono')}
  <h2 id="titulo-cierre" data-revela>Cuéntale qué te gustaría <em>resaltar</em></h2>
  <div class="acciones"><a class="boton boton--oro" href="{wa()}" data-cta="cierre">{ICONO['whatsapp']}Agenda por WhatsApp</a></div>
 </div>
</section>
</main>
"""
    titulo = "Medicina estética en Guadalajara | Denysee Armenta"
    desc = "Russian Lips desde $1,999, rinomodelación, botox, hilos tensores y más en Guadalajara, con precio, marca del producto y duración. Agenda por WhatsApp."
    return cabeza(titulo, desc, "", jsonld, tema="oscuro") + cuerpo + pie()


# --- Página de cada tratamiento ---------------------------------------------------------
def descripcion_meta(t):
    base = f"{t['nombre']} en Guadalajara"
    precio = f" {t['precio']} {t['detalle']}." if t["valor"] else "."
    texto = base + ":" + precio + " " + t["breve"] + " Agenda por WhatsApp."
    if len(texto) > 160:
        texto = (base + ":" + precio + " " + t["breve"])[:157].rsplit(" ", 1)[0] + "…"
    return texto


def pagina_tratamiento(t):
    titulo_md, secciones = leer_md(t["archivo"])
    ruta = f"tratamientos/{t['slug']}/"
    cat = next(c for c in CATEGORIAS if c[0] == t["cat"])
    qa = "".join(f'<h2>{e(q)}</h2>{bloques_html(b)}' for q, b in secciones)
    fotos = INVENTARIO.get(t["galeria"] or "", [])
    if fotos:
        partes = []
        for i, f in enumerate(fotos):
            grande = url("assets/img/" + t["galeria"] + "/" + f["id"] + "-1200.webp")
            alt = t["nombre"] + ": antes y después, trabajo " + str(i + 1) + " de Denysee"
            partes.append(f'<li><button type="button" data-amplia="{grande}" data-grupo="trabajos">'
                          f'{img_galeria(t["galeria"], f, alt, "(max-width: 640px) 46vw, (max-width: 1080px) 31vw, 290px")}</button></li>')
        recorte = len(fotos) > 8
        mas = (f'<button class="boton boton--linea ver-todos" type="button" data-ver-todos aria-expanded="false" aria-controls="rejilla-trabajos">'
               f'Ver los {len(fotos)} trabajos</button>') if recorte else ""
        galeria = f"""<section class="seccion--corta trabajos" id="trabajos" aria-labelledby="titulo-trabajos">
 <div class="contenedor">
  <h2 class="titulo-seccion" id="titulo-trabajos" style="font-size:clamp(1.8rem,3.4vw,2.6rem)" data-revela>Trabajos de Denysee <em>en {e(t["wa"])}</em></h2>
  <p class="suave" style="margin-top:.8rem">{len(fotos)} {"caso real" if len(fotos) == 1 else "casos reales"}, antes y después, con su marca de agua. Toca una foto para verla grande.</p>
  <ul class="trabajos-rejilla{' recortada' if recorte else ''}" id="rejilla-trabajos">{"".join(partes)}</ul>
  {mas}
 </div>
</section>"""
    else:
        galeria = f"""<section class="seccion--corta" id="trabajos" style="padding-top:0">
 <div class="contenedor"><div class="sin-trabajos">
  <div><h2>¿Quieres ver casos reales de {e(t["wa"])}?</h2><p>Pídele a Denysee fotos de sus trabajos por WhatsApp.</p></div>
  <a class="boton boton--marino" href="{wa(t['wa'])}" data-cta="casos-{t['slug']}">{ICONO['whatsapp']}Agenda por WhatsApp</a>
 </div></div>
</section>"""
    relacionados = "".join(
        f'<li><a href="{url("tratamientos/" + r["slug"] + "/")}">{e(r["nombre"])}</a> <span class="suave">{e(r["precio"])}</span></li>'
        for r in TRATAMIENTOS if r["cat"] == t["cat"] and r["slug"] != t["slug"])
    precio_html = f'<div class="cifra">{e(t["precio"])}</div><p class="detalle">{e(t["detalle"])}</p>'
    servicio = {"@type": "Service", "@id": absoluta(ruta + "#servicio"), "name": t["nombre"], "serviceType": cat[1],
                "description": t["breve"], "image": absoluta(f"assets/img/tratamientos/{t['slug']}-960.webp"), "provider": {"@id": absoluta("#negocio")}, "areaServed": {"@type": "City", "name": "Guadalajara"},
                "url": absoluta(ruta)}
    if t["valor"]:
        oferta = {"@type": "Offer", "priceCurrency": "MXN", "url": absoluta(ruta)}
        if t["precio"].startswith("Desde"):
            oferta = {"@type": "AggregateOffer", "priceCurrency": "MXN", "lowPrice": t["valor"]}
        else:
            oferta["price"] = t["valor"]
        servicio["offers"] = oferta
    jsonld = {"@context": "https://schema.org", "@graph": [
        entidad(), servicio,
        {"@type": "WebPage", "@id": absoluta(ruta), "url": absoluta(ruta), "name": f"{t['nombre']} en Guadalajara",
         "about": {"@id": absoluta(ruta + "#servicio")}, "dateModified": HOY, "inLanguage": "es-MX"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": absoluta()},
            {"@type": "ListItem", "position": 2, "name": "Tratamientos", "item": absoluta("tratamientos/")},
            {"@type": "ListItem", "position": 3, "name": t["nombre"], "item": absoluta(ruta)}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": texto_plano(b)}} for q, b in secciones]},
    ]}
    cuerpo = f"""{cabecera('tratamientos/')}
<main id="contenido">
<section class="cabeza-pagina">
 <div class="contenedor">
  <nav class="migas" aria-label="Migas de pan"><ol><li><a href="{url()}">Inicio</a></li><li><a href="{url('tratamientos/')}">Tratamientos</a></li><li aria-current="page">{e(t['nombre'])}</li></ol></nav>
  <div class="cabeza-trat">
   <div>
    <h1>{e(t['nombre'])} <em>en Guadalajara</em></h1>
    <p class="entrada">{e(t['breve'])}</p>
   <aside class="ficha-precio" aria-label="Precio" style="position:relative">
    {precio_html}
    <a class="boton boton--marino" href="{wa(t['wa'])}" data-cta="ficha-{t['slug']}">{ICONO['whatsapp']}Agenda por WhatsApp</a>
    <p class="apartado">Apartas tu cita con $500, que se descuentan del total.</p>
    <span data-centinela style="position:absolute;bottom:0;height:1px;width:1px"></span>
   </aside>
   </div>
   <figure class="foto-trat"><div class="marco">{img_trat(t['slug'], 'Imagen ilustrativa de ' + t['nombre'], '(max-width: 900px) 92vw, 460px', True)}</div><figcaption>Imagen ilustrativa.{' Sus trabajos reales están abajo.' if fotos else ''}</figcaption></figure>
  </div>
 </div>
</section>
{galeria}
<section class="seccion--corta" style="padding-top:0">
 <div class="contenedor cuerpo-pagina">
  <article class="qa">{qa}
   <p class="actualizado">Información de Denysee Armenta. Actualizada el 18 de diciembre de 2026.</p>
  </article>
  <div class="lateral">
   <div class="caja"><h2>Antes de tu cita</h2><ul><li><a href="{url('agenda/')}">Cómo se aparta y las indicaciones</a></li><li><a href="{url('')}#ubicacion">Dónde está el consultorio</a></li></ul></div>
   {f'<div class="caja"><h2>{e(cat[1])}</h2><ul>{relacionados}</ul></div>' if relacionados else ''}
  </div>
 </div>
</section>
<section class="seccion oscuro cierre" aria-labelledby="titulo-cierre">
 <div class="contenedor">
  {svg('monograma', 'marca-mono')}
  <h2 id="titulo-cierre">Pregúntale por tu <em>{e(t['wa'])}</em></h2>
  <div class="acciones"><a class="boton boton--oro" href="{wa(t['wa'])}" data-cta="cierre-{t['slug']}">{ICONO['whatsapp']}Agenda por WhatsApp</a></div>
 </div>
</section>
</main>
"""
    titulo = f"{t['nombre']} en Guadalajara | Denysee Armenta"
    if len(titulo) > 62:
        titulo = f"{t['nombre']} en Guadalajara"
    return cabeza(titulo, descripcion_meta(t), ruta, jsonld) + cuerpo + pie()


# --- Índice de tratamientos -----------------------------------------------------------------
def pagina_tratamientos():
    grupos = []
    for c, n, intro in CATEGORIAS:
        filas = "".join(
            f'<tr><th scope="row"><a href="{url("tratamientos/" + t["slug"] + "/")}">{e(t["nombre"])}</a></th>'
            f'<td class="detalle-col suave">{e(t["breve"])}</td><td class="precio">{e(t["precio"])} <span class="suave" style="font-weight:500">{e(t["detalle"])}</span></td></tr>'
            for t in TRATAMIENTOS if t["cat"] == c)
        grupos.append(f'<section class="tabla-grupo" id="{c}" aria-labelledby="g-{c}"><h2 id="g-{c}">{e(n)}</h2><p class="suave" style="margin-top:.6rem;max-width:60ch">{e(intro)}</p>'
                      f'<table class="tabla-precios"><thead><tr><th scope="col">Tratamiento</th><th scope="col" class="detalle-col">Qué hace</th><th scope="col">Precio</th></tr></thead><tbody>{filas}</tbody></table></section>')
    jsonld = {"@context": "https://schema.org", "@graph": [
        entidad(),
        {"@type": "CollectionPage", "@id": absoluta("tratamientos/"), "url": absoluta("tratamientos/"), "name": "Tratamientos y precios",
         "dateModified": HOY, "inLanguage": "es-MX",
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": absoluta(f"tratamientos/{t['slug']}/"), "name": t["nombre"]} for i, t in enumerate(TRATAMIENTOS)]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": absoluta()},
            {"@type": "ListItem", "position": 2, "name": "Tratamientos", "item": absoluta("tratamientos/")}]},
    ]}
    cuerpo = f"""{cabecera('tratamientos/')}
<main id="contenido">
<section class="cabeza-pagina">
 <div class="contenedor">
  <nav class="migas" aria-label="Migas de pan"><ol><li><a href="{url()}">Inicio</a></li><li aria-current="page">Tratamientos</li></ol></nav>
  <h1 style="margin-top:1.4rem">Tratamientos y precios <em>en Guadalajara</em></h1>
  <p class="entrada">Los 23 tratamientos de Denysee Armenta con su precio, el producto y lo que hace cada uno. Apartas tu cita con $500, que se descuentan del total.</p>
  <div class="acciones" style="position:relative"><a class="boton boton--marino" href="{wa()}" data-cta="tratamientos">{ICONO['whatsapp']}Agenda por WhatsApp</a><span data-centinela style="position:absolute;bottom:0;height:1px;width:1px"></span></div>
 </div>
</section>
<div class="contenedor" style="padding-bottom:clamp(4rem,8vw,7rem)">{''.join(grupos)}
 <p class="actualizado">Precios de Denysee Armenta, actualizados el 18 de diciembre de 2026.</p>
</div>
</main>
"""
    desc = "Precios de medicina estética en Guadalajara: Russian Lips $1,999, rinomodelación $2,999, botox desde $999 por zona, HIFU $2,999 y 19 tratamientos más."
    return cabeza("Tratamientos y precios de medicina estética en Guadalajara", desc, "tratamientos/", jsonld) + cuerpo + pie()


# --- Agenda ------------------------------------------------------------------------------
def pagina_agenda():
    secciones = leer_md("50-como-agendar-y-el-apartado")[1] + leer_md("51-reglas-de-la-cita")[1]
    qa = "".join(f'<h2>{e(q)}</h2>{bloques_html(b)}' for q, b in secciones)
    jsonld = {"@context": "https://schema.org", "@graph": [
        entidad(),
        {"@type": "WebPage", "@id": absoluta("agenda/"), "url": absoluta("agenda/"), "name": "Cómo agendar tu cita", "dateModified": HOY, "inLanguage": "es-MX"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": texto_plano(b)}} for q, b in secciones]},
    ]}
    cuerpo = f"""{cabecera('agenda/')}
<main id="contenido">
<section class="cabeza-pagina">
 <div class="contenedor">
  <nav class="migas" aria-label="Migas de pan"><ol><li><a href="{url()}">Inicio</a></li><li aria-current="page">Tu cita</li></ol></nav>
  <h1 style="margin-top:1.4rem">Cómo agendar <em>tu cita</em></h1>
  <p class="entrada">Se aparta con $500 por transferencia, que se descuentan del costo total de tu procedimiento. Aquí están todas las indicaciones.</p>
  <div class="acciones" style="position:relative"><a class="boton boton--marino" href="{wa()}" data-cta="agenda">{ICONO['whatsapp']}Agenda por WhatsApp</a><span data-centinela style="position:absolute;bottom:0;height:1px;width:1px"></span></div>
 </div>
</section>
<section class="seccion--corta" style="padding-top:0">
 <div class="contenedor cuerpo-pagina">
  <article class="qa">{qa}</article>
  <div class="lateral"><div class="caja"><h2>Consultorio</h2><p class="suave" style="margin:0">{e(DIRECCION['calle'])}, {e(DIRECCION['colonia'])}, {e(DIRECCION['ciudad'])}.</p><p style="margin-top:.8rem"><a class="enlace-flecha" href="{MAPA_LINK}" target="_blank" rel="noopener">Abrir en Google Maps{ICONO['flecha']}</a></p></div></div>
 </div>
</section>
</main>
"""
    desc = "Cómo agendar con Denysee Armenta en Guadalajara: apartado de $500 que se descuenta, tolerancia de 10 minutos, reagendar y estacionamiento."
    return cabeza("Cómo agendar tu cita | Denysee Armenta", desc, "agenda/", jsonld) + cuerpo + pie()


def pagina_aviso():
    # Redactado el 19-dic-2026 a pedido de Alex, con los datos que ya publica el sitio. Base para
    # que ella lo revise; no sustituye asesoría legal.
    jsonld = {"@context": "https://schema.org", "@type": "WebPage", "name": "Aviso de privacidad",
              "url": absoluta("aviso-de-privacidad/"), "dateModified": "2026-12-19"}
    domicilio = f"{DIRECCION['calle']}, {DIRECCION['colonia']}, {DIRECCION['ciudad']}, {DIRECCION['estado']}, México"
    correo = f'<a href="mailto:{CORREO}">{CORREO}</a>'
    cuerpo = f"""{cabecera()}
<main id="contenido">
<section class="cabeza-pagina"><div class="contenedor estrecho">
 <h1>Aviso de privacidad</h1>
 <p class="entrada">Cómo cuidamos los datos que nos compartes cuando nos escribes, agendas o te atiendes en el consultorio.</p>
 <p class="suave" style="margin-top:1rem">Última actualización: 19 de diciembre de 2026.</p>
</div></section>

<section class="seccion" style="padding-top:0"><div class="contenedor estrecho">
 <article class="qa">
  <h2>Quién es responsable de tus datos</h2>
  <p>Denysee Armenta, que atiende con el nombre comercial {e(NEGOCIO)}, con domicilio en {e(domicilio)}, es responsable del uso y la protección de tus datos personales, conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.</p>
  <p>Para cualquier tema de este aviso puedes escribir a {correo} o al WhatsApp <a href="{wa()}">{e(TELEFONO_VISIBLE)}</a>.</p>

  <h2>Qué datos recabamos</h2>
  <ul>
   <li><strong>De identificación y contacto:</strong> nombre, teléfono y número de WhatsApp, y edad o fecha de nacimiento.</li>
   <li><strong>De salud:</strong> antecedentes médicos, alergias, medicamentos que tomas, embarazo o lactancia, tratamientos estéticos previos y lo que nos cuentes sobre cómo te sientes después de un procedimiento.</li>
   <li><strong>Fotografías</strong> de la zona tratada, antes y después, para tu expediente y tu seguimiento.</li>
   <li><strong>De pago:</strong> los comprobantes de transferencia del anticipo o del tratamiento, con el nombre de quien paga, el banco, el monto y la fecha.</li>
  </ul>
  <p>Los recabamos cuando nos escribes por WhatsApp, cuando agendas y durante tu consulta.</p>

  <h2>Para qué los usamos</h2>
  <p>Para atenderte, que es lo necesario:</p>
  <ul>
   <li>Responder tus preguntas sobre tratamientos, precios y disponibilidad.</li>
   <li>Agendar, confirmar y, si hace falta, cambiar tus citas.</li>
   <li>Valorar si un tratamiento es adecuado para ti y realizarlo de forma segura.</li>
   <li>Integrar y conservar tu expediente.</li>
   <li>Enviarte las indicaciones de antes y después de tu cita, y darte seguimiento.</li>
   <li>Registrar y confirmar tus pagos y anticipos.</li>
  </ul>
  <p>Y, solo si estás de acuerdo, para:</p>
  <ul>
   <li>Publicar fotografías de tus resultados en este sitio y en nuestras redes sociales. Siempre te pediremos tu autorización antes.</li>
   <li>Enviarte promociones y novedades del consultorio.</li>
  </ul>
  <p>Puedes negarte a estos dos usos en cualquier momento, por WhatsApp o por correo, y tu atención no cambia en nada.</p>

  <h2>Tus datos de salud</h2>
  <p>Son datos sensibles. Te pediremos tu consentimiento expreso para tratarlos, los usamos solo para atenderte y los conoce únicamente quien participa en tu atención.</p>

  <h2>Con quién los compartimos</h2>
  <p>No vendemos tus datos ni los compartimos con nadie para sus propios fines. Solo los compartiríamos sin tu consentimiento en los casos que permite la ley, por ejemplo, si lo requiere una autoridad competente.</p>
  <p>Para atenderte nos apoyamos en proveedores que tratan tus datos por cuenta nuestra y siguiendo nuestras instrucciones: servicios de mensajería, almacenamiento en la nube y herramientas tecnológicas que nos ayudan a responder y dar seguimiento a tus mensajes. Cuando nos escribes por WhatsApp, esa plataforma también trata tus datos conforme a sus propias políticas.</p>

  <h2>Tus derechos y cómo ejercerlos</h2>
  <p>Puedes pedirnos saber qué datos tenemos de ti, corregirlos si están mal, que los eliminemos u oponerte a que los usemos para un fin específico. También puedes retirar tu consentimiento.</p>
  <p>Escríbenos a {correo} con:</p>
  <ul>
   <li>Tu nombre y un medio para responderte.</li>
   <li>Una identificación oficial, o la de quien te represente junto con el documento que lo acredite.</li>
   <li>Qué quieres hacer y con qué datos.</li>
   <li>Cualquier dato que nos ayude a localizar tu información.</li>
  </ul>
  <p>Te responderemos en los plazos que marca la ley. Aunque nos pidas eliminarlos, algunos datos de tu expediente podemos estar obligados a conservarlos por las disposiciones que aplican a la atención médica.</p>
  <p>Para dejar de recibir promociones basta con escribirnos por WhatsApp «ya no quiero promociones».</p>

  <h2>Cuánto tiempo los guardamos</h2>
  <p>El tiempo necesario para lo que se describe en este aviso y el que exijan las disposiciones aplicables, como las del expediente. Después los eliminamos de forma segura.</p>

  <h2>Este sitio web</h2>
  <p>denyseearmenta.com no tiene formularios ni cuentas de usuario y no usa cookies propias ni herramientas de analítica. Se aloja en GitHub Pages, que registra datos técnicos de cada visita, como la dirección IP, para operar el servicio. Las animaciones se cargan desde servicios públicos de distribución de archivos (cdnjs y jsDelivr), que también reciben tu dirección IP. Si abres el mapa del consultorio, se carga contenido de Google Maps, que puede usar sus propias cookies.</p>

  <h2>Cambios a este aviso</h2>
  <p>Si cambiamos este aviso, lo publicaremos en esta misma página con su nueva fecha.</p>
  <p>Si consideras que no atendimos tus derechos, puedes acudir a la autoridad en materia de protección de datos personales.</p>
 </article>
</div></section>
</main>
"""
    return cabeza("Aviso de privacidad | Denysee Armenta",
                  "Cómo Denysee Armenta · Medicina Estética recaba, usa y protege tus datos personales y de salud, y cómo ejercer tus derechos.",
                  "aviso-de-privacidad/", jsonld) + cuerpo + pie()


def pagina_404():
    cuerpo = f"""{cabecera()}
<main id="contenido">
<section class="cabeza-pagina"><div class="contenedor estrecho">
 <h1>Esta página <em>no existe</em></h1>
 <p class="entrada" style="margin-top:1.2rem">Puede que el enlace haya cambiado. Aquí están todos los tratamientos con su precio.</p>
 <div class="acciones"><a class="boton boton--marino" href="{url('tratamientos/')}">Ver tratamientos</a><a class="boton boton--linea" href="{wa()}" data-cta="404">Agenda por WhatsApp</a></div>
</div></section>
</main>
"""
    return cabeza("Página no encontrada | Denysee Armenta", "La página que buscas no existe.", "404.html", {"@context": "https://schema.org", "@type": "WebPage"}) + cuerpo + pie()


# --- Archivos para buscadores e IA ---------------------------------------------------------
def archivos_raiz(rutas):
    if INDEXAR:
        robots = f"User-agent: *\nAllow: /\n\nSitemap: {absoluta('sitemap.xml')}\n"
    else:
        robots = f"# Las páginas llevan noindex hasta abrir el sitio a Google.\nUser-agent: *\nAllow: /\n\nSitemap: {absoluta('sitemap.xml')}\n"
    (DOCS / "robots.txt").write_text(robots)
    # Dominio propio en GitHub Pages: sin este archivo, cada publicación lo quitaría.
    if BASE == "/":
        (DOCS / "CNAME").write_text(SITIO.split("://", 1)[1] + "\n")
    urls = "".join(f"<url><loc>{absoluta(r)}</loc><lastmod>{HOY}</lastmod></url>" for r in rutas)
    (DOCS / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    lineas = [f"# {NEGOCIO}", "", f"> Medicina estética en Guadalajara, Jalisco. {DIRECCION['calle']}, {DIRECCION['colonia']}. "
              f"Consultorio: lunes a viernes de 9:00 a 19:00 y sábado de 9:00 a 13:30; domingo no se labora. "
              f"Citas por WhatsApp ({TELEFONO_VISIBLE}); se apartan con $500 que se descuentan del total.", "",
              "## Tratamientos y precios (MXN)", ""]
    for c, n, _ in CATEGORIAS:
        lineas.append(f"### {n}")
        for t in TRATAMIENTOS:
            if t["cat"] == c:
                lineas.append(f"- [{t['nombre']}]({absoluta('tratamientos/' + t['slug'] + '/')}): {t['precio']} {t['detalle']}. {t['breve']}")
        lineas.append("")
    lineas += ["## Más", "", f"- [Todos los tratamientos con precio]({absoluta('tratamientos/')})",
               f"- [Cómo agendar y las indicaciones de la cita]({absoluta('agenda/')})", ""]
    (DOCS / "llms.txt").write_text("\n".join(lineas))
    mono = SVG["monograma"]
    vb = re.search(r'viewBox="([^"]+)"', mono).group(1)
    x0, y0, w, h = (float(v) for v in vb.split())
    lado = max(w, h) * 1.25
    cx, cy = x0 + w / 2, y0 + h / 2
    interior = re.search(r"(<g transform.*</g>)", mono, re.S).group(1)
    (DOCS / "favicon.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - lado / 2:.0f} {cy - lado / 2:.0f} {lado:.0f} {lado:.0f}">'
        f'<rect x="{cx - lado / 2:.0f}" y="{cy - lado / 2:.0f}" width="{lado:.0f}" height="{lado:.0f}" rx="{lado * .18:.0f}" fill="#0d1730"/>'
        f'<g fill="#c8b38a">{interior}</g></svg>\n')
    (DOCS / ".nojekyll").write_text("")


def escribir(ruta, contenido):
    destino = DOCS / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding="utf-8")


def main():
    rutas = [""]
    escribir("index.html", pagina_inicio())
    escribir("tratamientos/index.html", pagina_tratamientos()); rutas.append("tratamientos/")
    for t in TRATAMIENTOS:
        escribir(f"tratamientos/{t['slug']}/index.html", pagina_tratamiento(t)); rutas.append(f"tratamientos/{t['slug']}/")
    escribir("agenda/index.html", pagina_agenda()); rutas.append("agenda/")
    escribir("aviso-de-privacidad/index.html", pagina_aviso())
    escribir("404.html", pagina_404())
    archivos_raiz(rutas)
    print(f"{len(rutas) + 2} páginas en docs/ · base {BASE} · {'se indexa' if INDEXAR else 'noindex'}")


if __name__ == "__main__":
    main()
