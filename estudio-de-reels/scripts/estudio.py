"""Dónde está el «estudio» (la carpeta de trabajo del creador) y su marca.

La skill vive en un lugar y el estudio de cada persona en otro. El estudio es:
  1. la carpeta de la variable de entorno REELS_ESTUDIO, o si no está,
  2. la carpeta desde la que corres el comando (la carpeta actual).

Dentro del estudio: marca.json, fuentes/, sonidos/, proyectos/, musica/.
Todos los scripts importan esto en vez de calcular rutas por su cuenta.
"""
import json
import os
import struct

CARPETA_SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def raiz():
    return os.path.abspath(os.environ.get("REELS_ESTUDIO") or os.getcwd())


def ruta(*partes):
    return os.path.join(raiz(), *partes)


def plantilla(nombre):
    """Archivo de plantillas/ que viene dentro de la skill."""
    return os.path.join(CARPETA_SKILL, "plantillas", nombre)


def marca():
    """Contenido de marca.json del estudio; {} si no existe o está mal escrito."""
    try:
        with open(ruta("marca.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def fuentes_del_estudio():
    carpeta = ruta("fuentes")
    if not os.path.isdir(carpeta):
        return []
    return sorted(os.path.join(carpeta, f) for f in os.listdir(carpeta) if f.lower().endswith((".ttf", ".otf")))


def hex_a_ass(color, defecto):
    """'#RRGGBB' → '&H00BBGGRR&' (formato de color de los subtítulos ASS)."""
    c = (color or "").lstrip("#")
    if len(c) != 6:
        return defecto
    try:
        int(c, 16)
    except ValueError:
        return defecto
    return f"&H00{c[4:6]}{c[2:4]}{c[0:2]}&".upper()


def nombre_de_fuente(archivo):
    """Nombre completo de un .ttf/.otf (tabla 'name', id 4) leído a mano; None si no se puede."""
    try:
        with open(archivo, "rb") as fh:
            datos = fh.read()
        n = struct.unpack(">H", datos[4:6])[0]
        for i in range(n):
            tag, _, off, ln = struct.unpack(">4sIII", datos[12 + 16 * i:28 + 16 * i])
            if tag == b"name":
                base = off
                cuenta, almacen = struct.unpack(">HH", datos[base + 2:base + 6])
                for j in range(cuenta):
                    plat, _, _, nid, largo, desp = struct.unpack(">HHHHHH", datos[base + 6 + 12 * j:base + 18 + 12 * j])
                    if nid == 4:
                        crudo = datos[base + almacen + desp:base + almacen + desp + largo]
                        return crudo.decode("utf-16-be" if plat in (0, 3) else "latin-1")
    except Exception:
        pass
    return None


def fuente_para_subtitulos():
    """Nombre de familia para ASS: fuente_titulos de marca.json, o la primera de fuentes/, o Arial."""
    m = marca()
    if m.get("fuente_titulos") and not m["fuente_titulos"].lower().endswith((".ttf", ".otf")):
        return m["fuente_titulos"]
    for f in ([m["fuente_titulos"]] if m.get("fuente_titulos") else []) + fuentes_del_estudio():
        f = f if os.path.isabs(f) else ruta(f)
        if os.path.exists(f):
            return nombre_de_fuente(f) or os.path.splitext(os.path.basename(f))[0]
    return "Arial"


def tema_marca():
    """Colores para las imágenes con --tema marca, desde marca.json → colores."""
    c = marca().get("colores", {})
    if not c:
        return None
    fondo = c.get("fondo", "#0B2D4F")
    return {"fondo": fondo, "fondo2": c.get("primario", "#123E6B"), "texto": c.get("texto", "#FFFFFF"),
            "suave": c.get("texto", "#B9CBE0"), "acento": c.get("acento", "#FFD400"),
            "acento2": c.get("primario", "#FF4D6D")}
