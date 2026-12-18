# Denysee Armenta · Medicina Estética

Sitio estático de su consultorio en Guadalajara. Se publica desde `docs/` con GitHub Pages.

- `python3 build.py` genera las páginas en `docs/` a partir de `contenido/tratamientos/*.md`.
- `herramientas/logo.py` pasa su logo a SVG (necesita `potrace`); `herramientas/imagenes.py` prepara las fotos.
- Vista previa: las páginas llevan `noindex`. Para su dominio:
  `SITIO=https://su-dominio.mx BASE=/ INDEXAR=1 python3 build.py` y un archivo `docs/CNAME`.
