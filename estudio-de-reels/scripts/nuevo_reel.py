#!/usr/bin/env python3
"""Crea la carpeta de un reel nuevo dentro de <estudio>/proyectos/.

Uso (desde la carpeta del estudio):  python <skill>/scripts/nuevo_reel.py "tema del reel"
Copia guion.md y publicacion.md desde las plantillas del estudio (si las hay) o de la skill."""
import datetime
import os
import re
import shutil
import sys
import unicodedata

import estudio


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:40] or "reel"


def main():
    if len(sys.argv) < 2:
        sys.exit('Uso: python <skill>/scripts/nuevo_reel.py "tema del reel"')
    tema = " ".join(sys.argv[1:])
    carpeta = estudio.ruta("proyectos", f"{datetime.date.today():%Y-%m-%d}_{slug(tema)}")
    if os.path.exists(carpeta):
        sys.exit(f"Ya existe: {carpeta}")
    for sub in ("crudo", "assets", "salida"):
        os.makedirs(os.path.join(carpeta, sub))
    for plantilla in ("guion.md", "publicacion.md"):
        destino = os.path.join(carpeta, plantilla)
        propia = estudio.ruta("plantillas", plantilla)  # el creador puede tener su propia versión
        shutil.copy(propia if os.path.exists(propia) else estudio.plantilla(plantilla), destino)
        with open(destino, encoding="utf-8") as fh:
            contenido = fh.read().replace("{{TEMA}}", tema)
        with open(destino, "w", encoding="utf-8") as fh:
            fh.write(contenido)
    print(f"Reel creado: {carpeta}\nPon tus videos grabados en: {os.path.join(carpeta, 'crudo')}")


if __name__ == "__main__":
    main()
