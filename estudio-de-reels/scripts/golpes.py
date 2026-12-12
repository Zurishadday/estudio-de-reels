"""Prepara un golpe (sonido corto) y lo agrega a la biblioteca del estudio.

Uso (desde la carpeta del estudio):
  python <skill>/scripts/golpes.py <archivo.mp3> --tipo B.3 --titulo "Magic Surprise" --fuente <url> [--uso "destello de la revelación"]

Tipos: B.1 apertura · B.2 giro de trama · B.3 revelación · B.4 transición · B.5 cierre.
Hace lo que funcionó en reels reales:
- lo corta donde deja de sonar (a -40 dB del pico), con un máximo de 4 s;
- le pone un desvanecido al final y limita el pico a -1 dB;
- mide en qué segundo pega (`pico_s`): mezclar_musica.py lo usa para que el golpe caiga justo en la palabra;
- lo guarda en musica/golpes/<tipo>/ y le hace su ficha en musica/catalogo.json → golpes.
El archivo original no se toca.
"""
import argparse
import json
import os
import subprocess

import numpy as np

import estudio

CARPETAS = {"B.1": "B-1_apertura", "B.2": "B-2_giro-de-trama", "B.3": "B-3_revelacion", "B.4": "B-4_transicion", "B.5": "B-5_cierre"}
SR = 48000


def leer(ruta):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo")
    ap.add_argument("--tipo", required=True, choices=sorted(CARPETAS))
    ap.add_argument("--titulo", default="")
    ap.add_argument("--autor", default="")
    ap.add_argument("--fuente", default="")
    ap.add_argument("--uso", default="", help="para qué momento sirve, en una frase")
    ap.add_argument("--licencia", default="Pixabay Content License")
    a = ap.parse_args()

    y = leer(a.archivo)
    if not len(y):
        raise SystemExit("El archivo no tiene audio.")
    env = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, "same"))   # envolvente de 10 ms
    vivo = np.where(env > env.max() * 10 ** (-40 / 20))[0]
    fin = min(len(y) / SR, vivo[-1] / SR + 0.05, 4.0)
    pico = float(np.argmax(env) / SR)
    fade = min(0.3, fin / 4)

    carpeta = estudio.ruta("musica", "golpes", CARPETAS[a.tipo])
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, os.path.splitext(os.path.basename(a.archivo))[0] + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.archivo, "-t", f"{fin:.2f}", "-af",
                    f"afade=t=out:st={fin - fade:.2f}:d={fade:.2f},alimiter=limit=0.89", "-ar", str(SR), "-b:a", "192k", destino],
                   check=True)
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", destino, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    lufs = float(err.rsplit("I:", 1)[1].split("LUFS")[0])

    cat_ruta = estudio.ruta("musica", "catalogo.json")
    cat = json.load(open(cat_ruta, encoding="utf-8")) if os.path.exists(cat_ruta) else {"canciones": [], "golpes": []}
    cat.setdefault("golpes", [])
    rel = os.path.relpath(destino, estudio.ruta("musica")).replace("\\", "/")
    cat["golpes"] = [g for g in cat["golpes"] if g["archivo"] != rel]
    cat["golpes"].append({"archivo": rel, "momento": a.tipo, "uso": a.uso, "titulo": a.titulo,
                          "autor": a.autor or os.path.basename(a.archivo).split("-")[0], "fuente": a.fuente,
                          "duracion_s": round(fin, 2), "pico_s": round(pico, 2), "lufs": round(lufs, 1), "licencia": a.licencia})
    with open(cat_ruta, "w", encoding="utf-8") as fh:
        json.dump(cat, fh, ensure_ascii=False, indent=1)
    # volumen de partida para que suene parejo con la voz (≈ -18 LUFS)
    vol = round(min(1.0, 10 ** ((-18 - lufs) / 20)), 2)
    print(f"Listo: {rel} · {fin:.2f} s · pega en {pico:.2f} s · {lufs:.1f} LUFS · vol sugerido en musica_plan.json: {vol}")


if __name__ == "__main__":
    main()
