#!/usr/bin/env python3
"""Montaje automático con "cámara virtual" a partir de un plan.

Hace en una sola pasada:
  - Zoom alternado frase por frase (parece que hay 2 cámaras)
  - Imágenes que entran justo cuando dices una frase clave
  - Tomas de B-roll encima del video principal (conservando tu voz)
  - Efecto de sonido sutil cuando entra cada imagen o B-roll

Uso (desde la carpeta del estudio, o con REELS_ESTUDIO apuntando a ella):
  python <skill>/scripts/montaje.py proyectos/<reel>/plan_montaje.json
  python <skill>/scripts/montaje.py proyectos/<reel>/plan_montaje.json --vista   (solo muestra la línea de tiempo)
Las rutas del plan son relativas a la carpeta donde está el plan; los efectos de sonido viven en <estudio>/sonidos/.

El plan (plan_montaje.json en la carpeta del reel) se ve así:
{
  "video": "salida/03_cortado.mp4",
  "palabras": "salida/03_cortado.palabras.json",
  "salida": "salida/04_montaje.mp4",
  "zoom": {"activo": true, "factor": 1.18, "empezar_con": "normal"},
  "sonidos": {"activo": true, "volumen": 0.35},
  "sfx": [{"archivo": "ding.wav", "t": 10.0}],
  "eventos": [
    {"tipo": "imagen", "archivo": "assets/lista_1.png", "cuando": "tres errores", "duracion": 3, "modo": "completa"},
    {"tipo": "imagen", "archivo": "assets/dato_1.png", "inicio": 9.5, "fin": 12.0, "modo": "tarjeta", "y": 1320},
    {"tipo": "broll",  "archivo": "crudo/manos.mp4", "cuando": "la luz", "duracion": 2.5, "desde": 0, "pantalla_completa": true}
  ]
}
- "cuando": frase que dices (se busca en la transcripción, sin importar acentos/mayúsculas).
  También acepta "inicio"/"fin" en segundos.
- "duracion" por defecto: hasta el final de esa frase (mínimo 2 s).
- "y": posición vertical de una tarjeta (por defecto 250).
- "pantalla_completa": fuerza que los subtítulos bajen (por defecto solo imágenes "completa").
- "desde": segundo del clip de B-roll donde empezar.
- "sonido": efecto al entrar el evento (por defecto whoosh o pop); false para cortar en seco.
- "sfx": efectos extra (archivo dentro de sonidos/) en un segundo exacto, además del de cada evento.
  Opcionales: "vol" multiplica el volumen general y "dur" corta el efecto a esos segundos (con desvanecido).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

import estudio

ANCHO, ALTO, FPS = 1080, 1920, 30
CARPETA_SFX = estudio.ruta("sonidos")


def norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", t)


def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                        "default=nw=1:nk=1", ruta], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def frases(palabras):
    """Agrupa palabras en frases por puntuación o pausas."""
    grupos, actual = [], []
    for i, p in enumerate(palabras):
        actual.append(p)
        sig = palabras[i + 1] if i + 1 < len(palabras) else None
        corte = p["palabra"][-1:] in ".?!;:" or (sig and sig["inicio"] - p["fin"] > 0.35) \
            or (p["palabra"][-1:] == "," and len(actual) >= 4) or len(actual) >= 14
        if corte or sig is None:
            grupos.append((actual[0]["inicio"], actual[-1]["fin"], actual))
            actual = []
    return grupos


def buscar(palabras, frase):
    """Devuelve (inicio, fin_de_la_frase_que_la_contiene) de la primera aparición."""
    objetivo = norm(frase).split()
    tokens = [norm(p["palabra"]) for p in palabras]
    for i in range(len(tokens) - len(objetivo) + 1):
        if tokens[i:i + len(objetivo)] == objetivo:
            ini = palabras[i]["inicio"]
            fin = palabras[i + len(objetivo) - 1]["fin"]
            for a, b, _ in frases(palabras):
                if a <= ini <= b:
                    fin = max(fin, b)
            return ini, fin
    return None


def asegurar_sonidos():
    os.makedirs(CARPETA_SFX, exist_ok=True)
    recetas = {
        # width_type=h: sin él, "w" se lee como factor Q y el filtro deja el whoosh casi mudo
        "whoosh.wav": "anoisesrc=d=0.45:c=pink:a=0.6,bandpass=f=1800:width_type=h:w=1600,"
                      "afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.2,volume=5",
        # sine sale a 1/8 de amplitud por defecto
        "pop.wav": "sine=f=880:d=0.12,afade=t=out:st=0.02:d=0.1,volume=4",
    }
    for nombre, receta in recetas.items():
        ruta = os.path.join(CARPETA_SFX, nombre)
        if not os.path.exists(ruta):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", receta, "-ar", "48000",
                            "-ac", "2", ruta], check=True)


def resolver(plan, base):
    with open(os.path.join(base, plan["palabras"]), encoding="utf-8") as fh:
        palabras = json.load(fh)
    total = duracion(os.path.join(base, plan["video"]))
    eventos = []
    for e in plan.get("eventos", []):
        e = dict(e)
        if "cuando" in e:
            r = buscar(palabras, e["cuando"])
            if not r:
                print(f"⚠ No encontré la frase \"{e['cuando']}\" en la transcripción; se omite ese evento.")
                continue
            e["inicio"] = r[0]
            e["fin"] = e["inicio"] + e["duracion"] if "duracion" in e else max(r[1], r[0] + 2.0)
        if "inicio" not in e:
            print(f"⚠ Evento sin 'cuando' ni 'inicio': {e}"); continue
        e["fin"] = min(e.get("fin", e["inicio"] + e.get("duracion", 2.5)), total)
        eventos.append(e)
    eventos.sort(key=lambda x: (x["tipo"] == "imagen", x["inicio"]))  # imágenes siempre encima del B-roll
    # zoom alternado por frase (continuo, sin huecos)
    zooms = []
    z = plan.get("zoom", {})
    if z.get("activo", True):
        fs = frases(palabras)
        par = 1 if z.get("empezar_con", "normal") == "normal" else 0
        for i, (ini, _, _) in enumerate(fs):
            fin = fs[i + 1][0] if i + 1 < len(fs) else total
            if i % 2 == par:
                zooms.append((ini, fin))
    return palabras, eventos, zooms, total


def entre(intervalos):
    return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in intervalos) or "0"


def render(plan, base, eventos, zooms, total):
    asegurar_sonidos()
    entradas = ["-i", os.path.join(base, plan["video"])]
    filtros = []
    factor = plan.get("zoom", {}).get("factor", 1.18)
    zw, zh = int(ANCHO * factor) // 2 * 2, int(ALTO * factor) // 2 * 2
    # zoom: escala y recorta un poco más arriba del centro (donde suele estar la cara)
    filtros.append(f"[0:v]split[base][zsrc];[zsrc]scale={zw}:{zh},crop={ANCHO}:{ALTO}:(iw-{ANCHO})/2:(ih-{ALTO})*0.35[zm];"
                   f"[base][zm]overlay=0:0:enable='{entre(zooms)}'[v0]")
    actual, n_in = "v0", 1
    sfx = []
    for k, e in enumerate(eventos):
        ruta = os.path.join(base, e["archivo"])
        if not os.path.exists(ruta):
            sys.exit(f"No existe {ruta}")
        a, b = e["inicio"], e["fin"]
        if e["tipo"] == "imagen":
            entradas += ["-loop", "1", "-t", f"{total:.3f}", "-i", ruta]
            if e.get("modo", "completa") == "tarjeta":
                prep, pos = f"scale={ANCHO}:-1", f"(W-w)/2:{e.get('y', 250)}"
            else:
                prep, pos = f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease", "(W-w)/2:(H-h)/2"
            filtros.append(f"[{n_in}:v]{prep},format=rgba,fps={FPS},"
                           f"fade=t=in:st={a:.3f}:d=0.12:alpha=1,fade=t=out:st={max(a, b - 0.12):.3f}:d=0.12:alpha=1[e{k}];"
                           f"[{actual}][e{k}]overlay={pos}:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
        elif e["tipo"] == "broll":
            desde = e.get("desde", 0)
            entradas += ["-ss", str(desde), "-t", f"{b - a + 0.2:.3f}", "-i", ruta]
            filtros.append(f"[{n_in}:v]scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase,"
                           f"crop={ANCHO}:{ALTO},setsar=1,fps={FPS},setpts=PTS-STARTPTS+{a:.3f}/TB[e{k}];"
                           f"[{actual}][e{k}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
        else:
            sys.exit(f"Tipo desconocido: {e['tipo']}")
        actual = f"v{k + 1}"
        n_in += 1
        sonido = e.get("sonido", "whoosh.wav" if e["tipo"] == "broll" or e.get("modo") != "tarjeta" else "pop.wav")
        if sonido:
            sfx.append((a, sonido, 1, None))
    sfx += [(s["t"], s["archivo"], s.get("vol", 1), s.get("dur")) for s in plan.get("sfx", [])]

    salida_audio = "0:a"
    son = plan.get("sonidos", {})
    if son.get("activo", True) and sfx:
        vol = son.get("volumen", 0.35)
        etiquetas = []
        for j, (t, archivo, v, dur) in enumerate(sfx):
            entradas += ["-i", os.path.join(CARPETA_SFX, archivo)]
            ms = max(0, int((t - 0.08) * 1000))
            corte = f"atrim=0:{dur},afade=t=out:st={max(0, dur - 0.3)}:d=0.3," if dur else ""
            filtros.append(f"[{n_in}:a]{corte}volume={vol * v},adelay={ms}|{ms}[s{j}]")
            etiquetas.append(f"[s{j}]")
            n_in += 1
        filtros.append(f"[0:a]{''.join(etiquetas)}amix=inputs={len(etiquetas) + 1}:duration=first:normalize=0[aout]")
        salida_audio = "[aout]"

    salida = os.path.join(base, plan.get("salida", "salida/04_montaje.mp4"))
    script = salida + ".filtro.txt"
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(";\n".join(filtros))
    cmd = ["ffmpeg", "-y"] + entradas + ["-/filter_complex", script, "-map", f"[{actual}]",
                                         "-map", salida_audio, "-t", f"{total:.3f}",
                                         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                                         "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                                         "-movflags", "+faststart", salida]
    print("→ Renderizando montaje...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    os.remove(script)
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit("ffmpeg falló en el montaje.")
    with open(os.path.splitext(salida)[0] + ".eventos.json", "w", encoding="utf-8") as fh:
        json.dump([{"tipo": e["tipo"], "archivo": e["archivo"], "inicio": round(e["inicio"], 3),
                    "fin": round(e["fin"], 3),
                    "pantalla_completa": e.get("pantalla_completa", e["tipo"] == "imagen" and e.get("modo", "completa") == "completa")}
                   for e in eventos], fh, ensure_ascii=False, indent=1)
    print("Listo:", salida)


def vista(eventos, zooms, total):
    print(f"Duración: {total:.1f} s")
    print(f"Zoom alternado: {len(zooms)} tramos con acercamiento")
    marcas = [(a, b, "ZOOM", "") for a, b in zooms] + \
             [(e["inicio"], e["fin"], e["tipo"].upper(), e["archivo"]) for e in eventos]
    for a, b, t, f in sorted(marcas):
        print(f"  {a:6.2f} – {b:6.2f}  {t:7} {f}")
    # aviso de ritmo: tramos largos sin ningún cambio
    cortes = sorted({0.0, total} | {x for a, b, _, _ in marcas for x in (a, b)})
    largos = [(a, b) for a, b in zip(cortes, cortes[1:]) if b - a > 7]
    for a, b in largos:
        print(f"⚠ {a:.1f}–{b:.1f} s: {b - a:.1f} s sin cambio visual. Considera una imagen o B-roll ahí.")


def main():
    sys.stdout.reconfigure(errors="replace")  # la consola de Windows no imprime "→"
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan")
    p.add_argument("--vista", action="store_true", help="solo mostrar la línea de tiempo")
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("No encuentro ffmpeg.")
    base = os.path.dirname(os.path.abspath(a.plan))
    with open(a.plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    _, eventos, zooms, total = resolver(plan, base)
    vista(eventos, zooms, total)
    if not a.vista:
        render(plan, base, eventos, zooms, total)


if __name__ == "__main__":
    main()
