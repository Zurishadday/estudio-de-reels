#!/usr/bin/env python3
"""Imágenes de apoyo para reels (1080x1920 o tarjeta 1080x800 transparente).

Tipos:
  titulo   "Frase grande" [--sub "subtítulo"]
  lista    "Título" "punto 1" "punto 2" ...
  comparar "Etiqueta izq" "Etiqueta der" --izq "texto" --der "texto"
  dato     "73%" "explicación corta"
  pasos    "Paso 1" "Paso 2" "Paso 3" ...
  portada  "Título del reel" [--foto frame.jpg]

Opciones comunes: --modo completa|tarjeta  --tema oscuro|claro|marca  --salida ruta.png

Colores y fuente salen de marca.json del estudio (temas oscuro/claro; «marca» usa colores). Sin marca.json,
usa los temas de fábrica y la fuente gruesa que encuentre (fuentes/ del estudio o la del sistema).

Ejemplo (desde la carpeta del estudio):
  python <skill>/scripts/imagenes.py lista "3 errores al grabar" "Contraluz" "Audio con eco" "Video horizontal" --salida proyectos/x/assets/lista.png
"""
import argparse
import json
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    sys.exit("Falta Pillow. Instala con:  pip install Pillow")

import estudio

W = 1080
SEGURA = {"arriba": 250, "abajo": 420, "izq": 70, "der": 160}
LIMITE_CONTENIDO = 1360  # de 1360 a 1500 px se reserva para los subtítulos

FUENTES_SISTEMA = [
    "C:/Windows/Fonts/ariblk.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf",
    "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]


TEMAS_BASE = {
    "oscuro": {"fondo": "#111318", "fondo2": "#1E222B", "texto": "#FFFFFF", "suave": "#A9B0BD", "acento": "#FFD400", "acento2": "#FF4D6D"},
    "claro": {"fondo": "#F7F5F0", "fondo2": "#FFFFFF", "texto": "#14161A", "suave": "#5C6370", "acento": "#FF5A1F", "acento2": "#1F6FFF"},
}


def cargar_marca():
    m = estudio.marca()
    temas = {**TEMAS_BASE, **m.get("temas", {})}
    temas["marca"] = estudio.tema_marca() or temas.get("marca") or TEMAS_BASE["oscuro"]
    m["temas"] = temas
    return m


def ruta_fuente(marca):
    f = marca.get("fuente_titulos") or marca.get("fuente")
    if f:
        r = f if os.path.isabs(f) else estudio.ruta(f)
        if not os.path.exists(r):
            r = estudio.ruta("fuentes", f)
        if os.path.exists(r):
            return r
    carpeta = estudio.ruta("fuentes")
    if os.path.isdir(carpeta):
        ttfs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith((".ttf", ".otf")))
        for pref in ("black", "extrabold", "bold"):
            for f in ttfs:
                if pref in f.lower():
                    return os.path.join(carpeta, f)
        if ttfs:
            return os.path.join(carpeta, ttfs[0])
    for r in FUENTES_SISTEMA:
        if os.path.exists(r):
            return r
    sys.exit("No encontré una fuente. Pon un .ttf en la carpeta fuentes/ del estudio (ej. Montserrat Black de Google Fonts).")


class Lienzo:
    def __init__(self, a, alto):
        self.marca = cargar_marca()
        self.t = self.marca["temas"][a.tema]
        self.fuente = ruta_fuente(self.marca)
        self.tarjeta = a.modo == "tarjeta"
        self.h = alto
        if self.tarjeta:
            self.img = Image.new("RGBA", (W, alto), (0, 0, 0, 0))
            d = ImageDraw.Draw(self.img)
            d.rounded_rectangle((40, 0, W - 40, alto - 10), radius=48, fill=self.t["fondo"])
            self.x0, self.x1, self.y0, self.y1 = 100, W - 100, 60, alto - 70
        else:
            self.img = Image.new("RGBA", (W, alto), self.t["fondo"])
            self.x0, self.x1 = SEGURA["izq"] + 20, W - SEGURA["der"]
            # arriba: firma (@usuario); abajo de 1360 queda libre la franja de subtítulos
            self.y0, self.y1 = SEGURA["arriba"] + 100, LIMITE_CONTENIDO
        self.d = ImageDraw.Draw(self.img)

    def f(self, tam):
        return ImageFont.truetype(self.fuente, tam)

    def envolver(self, texto, tam, ancho):
        fuente, lineas, linea = self.f(tam), [], ""
        for palabra in texto.split():
            prueba = (linea + " " + palabra).strip()
            if self.d.textlength(prueba, font=fuente) <= ancho or not linea:
                linea = prueba
            else:
                lineas.append(linea); linea = palabra
        if linea:
            lineas.append(linea)
        return lineas

    def ajustar(self, texto, ancho, alto_max, tam_max, tam_min=36, interlinea=1.12):
        """Busca el tamaño más grande que quepa en ancho x alto_max."""
        for tam in range(tam_max, tam_min - 1, -4):
            lineas = self.envolver(texto, tam, ancho)
            fuente = self.f(tam)
            if all(self.d.textlength(l, font=fuente) <= ancho for l in lineas) \
                    and len(lineas) * tam * interlinea <= alto_max:
                return tam, lineas
        return tam_min, self.envolver(texto, tam_min, ancho)

    def texto(self, texto, y, tam_max, color, ancho=None, alto_max=400, centro=True, x=None, interlinea=1.12):
        ancho = ancho or (self.x1 - self.x0)
        tam, lineas = self.ajustar(texto, ancho, alto_max, tam_max, interlinea=interlinea)
        fuente = self.f(tam)
        for l in lineas:
            lw = self.d.textlength(l, font=fuente)
            px = (self.x0 + (self.x1 - self.x0 - lw) / 2) if centro and x is None else (x if x is not None else self.x0)
            self.d.text((px, y), l, font=fuente, fill=color)
            y += int(tam * interlinea)
        return y

    def firma(self):
        if not self.tarjeta and self.marca.get("usuario"):
            fuente = self.f(34)
            u = self.marca["usuario"]
            lw = self.d.textlength(u, font=fuente)
            self.d.text(((W - lw) / 2, SEGURA["arriba"] + 20), u, font=fuente, fill=self.t["suave"])

    def guardar(self, ruta):
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        self.firma()
        self.img.save(ruta)
        print("Listo:", ruta)


def alto_para(a):
    return 800 if a.modo == "tarjeta" else 1920


def t_titulo(a):
    c = Lienzo(a, alto_para(a))
    centro = (c.y0 + c.y1) // 2
    alto_txt = (c.y1 - c.y0) * (0.55 if a.sub else 0.8)
    tam, lineas = c.ajustar(a.textos[0], c.x1 - c.x0, alto_txt, 150)
    bloque = len(lineas) * int(tam * 1.12) + (110 if a.sub else 0)
    y = centro - bloque // 2
    # barra de acento
    cx = (c.x0 + c.x1) / 2
    c.d.rounded_rectangle((cx - 60, y - 50, cx + 60, y - 34), radius=8, fill=c.t["acento"])
    y = c.texto(a.textos[0], y, tam, c.t["texto"], alto_max=alto_txt)
    if a.sub:
        c.texto(a.sub, y + 30, 58, c.t["acento"], alto_max=180)
    c.guardar(a.salida)


def t_lista(a):
    titulo, items = a.textos[0], a.textos[1:]
    if not items:
        sys.exit("lista necesita título y al menos un punto.")
    c = Lienzo(a, alto_para(a))
    tam_t, lin_t = c.ajustar(titulo, c.x1 - c.x0, 260 if not c.tarjeta else 150, 100 if not c.tarjeta else 70)
    alto_t = len(lin_t) * int(tam_t * 1.12) + (60 if not c.tarjeta else 20)
    paso = min((c.y1 - c.y0 - alto_t) // len(items), 250 if not c.tarjeta else 140)
    y = c.y0 + max(0, (c.y1 - c.y0 - alto_t - paso * len(items)) // 2)
    y = c.texto(titulo, y, tam_t, c.t["texto"], alto_max=260 if not c.tarjeta else 150)
    y += 60 if not c.tarjeta else 20
    r = int(paso * 0.32)
    for n, item in enumerate(items, 1):
        cy = y + paso // 2
        cx = c.x0 + r
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c.t["acento"])
        fnum = c.f(int(r * 1.1))
        nw = c.d.textlength(str(n), font=fnum)
        c.d.text((cx - nw / 2, cy - r * 0.68), str(n), font=fnum, fill=c.t["fondo"])
        xt = cx + r + 34
        tam, lineas = c.ajustar(item, c.x1 - xt, paso * 0.85, 76 if not c.tarjeta else 46, tam_min=30)
        ht = len(lineas) * int(tam * 1.12)
        yy = cy - ht // 2 - int(tam * 0.1)
        for l in lineas:
            c.d.text((xt, yy), l, font=c.f(tam), fill=c.t["texto"]); yy += int(tam * 1.12)
        y += paso
    c.guardar(a.salida)


def t_comparar(a):
    if len(a.textos) < 2 or not a.izq or not a.der:
        sys.exit('comparar necesita: "Etiqueta izq" "Etiqueta der" --izq "..." --der "..."')
    c = Lienzo(a, alto_para(a))
    if c.tarjeta:
        mitad = W // 2
        cols = [(c.x0, mitad - 20, a.textos[0], a.izq, c.t["acento2"]),
                (mitad + 20, c.x1, a.textos[1], a.der, c.t["acento"])]
        for x0, x1, etiqueta, texto, color in cols:
            c.d.rounded_rectangle((x0, c.y0, x1, c.y0 + 90), radius=24, fill=color)
            fe = c.f(48); ew = c.d.textlength(etiqueta, font=fe)
            c.d.text((x0 + (x1 - x0 - ew) / 2, c.y0 + 18), etiqueta, font=fe, fill=c.t["fondo"])
            tam, lineas = c.ajustar(texto, x1 - x0 - 20, c.y1 - c.y0 - 130, 64, tam_min=28)
            yy = c.y0 + 90 + (c.y1 - c.y0 - 90 - len(lineas) * int(tam * 1.12)) // 2
            for l in lineas:
                lw = c.d.textlength(l, font=c.f(tam))
                c.d.text((x0 + (x1 - x0 - lw) / 2, yy), l, font=c.f(tam), fill=c.t["texto"]); yy += int(tam * 1.12)
    else:
        alto_bloque = (c.y1 - c.y0 - 60) // 2
        bloques = [(c.y0, a.textos[0], a.izq, c.t["acento2"], "✕"),
                   (c.y0 + alto_bloque + 60, a.textos[1], a.der, c.t["acento"], "✓")]
        for y0, etiqueta, texto, color, _ in bloques:
            c.d.rounded_rectangle((c.x0, y0, c.x1, y0 + alto_bloque), radius=40, fill=c.t["fondo2"])
            c.d.rounded_rectangle((c.x0, y0, c.x1, y0 + 110), radius=40, fill=color)
            c.d.rectangle((c.x0, y0 + 70, c.x1, y0 + 110), fill=color)
            fe = c.f(62); ew = c.d.textlength(etiqueta, font=fe)
            c.d.text((c.x0 + (c.x1 - c.x0 - ew) / 2, y0 + 22), etiqueta, font=fe, fill=c.t["fondo"])
            ancho = c.x1 - c.x0 - 80
            tam, lineas = c.ajustar(texto, ancho, alto_bloque - 170, 76, tam_min=34)
            ht = len(lineas) * int(tam * 1.12)
            yy = y0 + 110 + (alto_bloque - 110 - ht) // 2
            for l in lineas:
                lw = c.d.textlength(l, font=c.f(tam))
                c.d.text((c.x0 + (c.x1 - c.x0 - lw) / 2, yy), l, font=c.f(tam), fill=c.t["texto"])
                yy += int(tam * 1.12)
    c.guardar(a.salida)


def t_dato(a):
    if len(a.textos) < 2:
        sys.exit('dato necesita: "73%" "explicación"')
    c = Lienzo(a, alto_para(a))
    centro = (c.y0 + c.y1) // 2
    tam_num = 300 if not c.tarjeta else 200
    tam, lineas = c.ajustar(a.textos[0], c.x1 - c.x0, tam_num * 1.2, tam_num)
    y = centro - int(tam * 1.0) - (40 if not c.tarjeta else 10)
    if c.tarjeta:
        y = c.y0
    y = c.texto(a.textos[0], y, tam, c.t["acento"], alto_max=tam * 1.2)
    c.texto(a.textos[1], y + 20, 72 if not c.tarjeta else 52, c.t["texto"],
            alto_max=(c.y1 - y - 20))
    c.guardar(a.salida)


def t_pasos(a):
    pasos = a.textos
    c = Lienzo(a, alto_para(a))
    if c.tarjeta:
        n = len(pasos)
        ancho = (c.x1 - c.x0 - (n - 1) * 50) // n
        for i, p in enumerate(pasos):
            x0 = c.x0 + i * (ancho + 50)
            c.d.rounded_rectangle((x0, c.y0 + 100, x0 + ancho, c.y1 - 60), radius=28, fill=c.t["fondo2"],
                                  outline=c.t["acento"], width=5)
            tam, lineas = c.ajustar(p, ancho - 30, c.y1 - c.y0 - 200, 48, tam_min=24)
            yy = (c.y0 + c.y1 + 40) // 2 - len(lineas) * int(tam * 1.12) // 2
            for l in lineas:
                lw = c.d.textlength(l, font=c.f(tam))
                c.d.text((x0 + (ancho - lw) / 2, yy), l, font=c.f(tam), fill=c.t["texto"]); yy += int(tam * 1.12)
            if i < n - 1:
                ym = (c.y0 + c.y1 + 40) // 2
                c.d.polygon([(x0 + ancho + 10, ym - 18), (x0 + ancho + 40, ym), (x0 + ancho + 10, ym + 18)],
                            fill=c.t["acento"])
    else:
        n = len(pasos)
        flecha = 70
        alto = (c.y1 - c.y0 - (n - 1) * flecha) // n
        alto = min(alto, 220)
        total = n * alto + (n - 1) * flecha
        y = c.y0 + (c.y1 - c.y0 - total) // 2
        for i, p in enumerate(pasos):
            c.d.rounded_rectangle((c.x0, y, c.x1, y + alto), radius=36, fill=c.t["fondo2"],
                                  outline=c.t["acento"], width=6)
            fnum = c.f(54)
            c.d.text((c.x0 + 40, y + alto / 2 - 34), str(i + 1), font=fnum, fill=c.t["acento"])
            xt = c.x0 + 120
            tam, lineas = c.ajustar(p, c.x1 - xt - 40, alto - 40, 68, tam_min=30)
            yy = y + alto // 2 - len(lineas) * int(tam * 1.12) // 2 - int(tam * 0.1)
            for l in lineas:
                c.d.text((xt, yy), l, font=c.f(tam), fill=c.t["texto"]); yy += int(tam * 1.12)
            y += alto
            if i < n - 1:
                cx = (c.x0 + c.x1) // 2
                c.d.polygon([(cx - 30, y + 15), (cx + 30, y + 15), (cx, y + flecha - 12)], fill=c.t["acento"])
                y += flecha
    c.guardar(a.salida)


def t_portada(a):
    a.modo = "completa"
    c = Lienzo(a, 1920)
    if a.foto:
        foto = Image.open(a.foto).convert("RGB")
        escala = max(W / foto.width, 1920 / foto.height)
        foto = foto.resize((int(foto.width * escala) + 1, int(foto.height * escala) + 1))
        x = (foto.width - W) // 2; y = (foto.height - 1920) // 2
        foto = foto.crop((x, y, x + W, y + 1920)).convert("RGBA")
        sombra = Image.new("RGBA", (W, 1920), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sombra)
        for i in range(1920):  # degradado para que el texto se lea
            alfa = int(170 * max(0, (i - 700) / 1220)) + 40
            ds.line((0, i, W, i), fill=(0, 0, 0, min(alfa, 210)))
        c.img = Image.alpha_composite(foto, sombra)
        c.d = ImageDraw.Draw(c.img)
    # el texto de portada va en la zona central: es lo que se ve en la cuadrícula del perfil (recorte 3:4)
    zona_y0, zona_y1 = 560, 1360
    tam, lineas = c.ajustar(a.textos[0].upper(), c.x1 - c.x0, zona_y1 - zona_y0, 140)
    fuente = c.f(tam)
    ht = len(lineas) * int(tam * 1.08)
    y = (zona_y0 + zona_y1) // 2 - ht // 2
    for i, l in enumerate(lineas):
        lw = c.d.textlength(l, font=fuente)
        x = (W - lw) / 2
        color = c.t["acento"] if i == len(lineas) - 1 and len(lineas) > 1 else "#FFFFFF" if a.foto else c.t["texto"]
        c.d.text((x, y), l, font=fuente, fill=color, stroke_width=8 if a.foto else 0, stroke_fill="#000000")
        y += int(tam * 1.08)
    c.marca["usuario"] = c.marca.get("usuario") if not a.foto else ""
    c.guardar(a.salida)


TIPOS = {"titulo": t_titulo, "lista": t_lista, "comparar": t_comparar, "dato": t_dato,
         "pasos": t_pasos, "portada": t_portada}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tipo", choices=TIPOS)
    p.add_argument("textos", nargs="+")
    p.add_argument("--sub"); p.add_argument("--izq"); p.add_argument("--der"); p.add_argument("--foto")
    p.add_argument("--modo", choices=["completa", "tarjeta"], default="completa")
    p.add_argument("--tema", choices=["oscuro", "claro", "marca"], default="oscuro")
    p.add_argument("--salida")
    a = p.parse_args()
    if not a.salida:
        os.makedirs("assets", exist_ok=True)
        n = 1
        while os.path.exists(f"assets/{a.tipo}_{n}.png"):
            n += 1
        a.salida = f"assets/{a.tipo}_{n}.png"
    TIPOS[a.tipo](a)


if __name__ == "__main__":
    main()
