#!/usr/bin/env python3
"""Subtítulos estilo TikTok/Reels.

  transcribir  Saca palabras con tiempos (faster-whisper) → .palabras.json + .srt
  quemar       Dibuja los subtítulos en el video (estilos: resaltado, palabra, simple)
  guion        Corrige la ortografía del .palabras.json con el texto del guion (conserva los tiempos)
  srt          Regenera el .srt desde un .palabras.json corregido

En el .palabras.json, envuelve términos técnicos en `backticks` (ej. `Whisper`, o en dos palabras: `Claude + Code`)
para pintarlos de otro color al quemar; los backticks nunca se muestran.

Colores y fuente por defecto salen de marca.json del estudio (colores.acento = resalte, colores.primario = términos,
fuente_titulos o la primera .ttf de fuentes/); sin marca.json: resalte amarillo y Arial.

Ejemplos (desde la carpeta del reel, con REELS_ESTUDIO apuntando al estudio, o desde el estudio):
  python <skill>/scripts/subtitulos.py transcribir salida/03_cortado.mp4 [--dispositivo cpu]
  python <skill>/scripts/subtitulos.py quemar salida/04_img.mp4 salida/03_cortado.palabras.json salida/final.mp4
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

import estudio


# ---------- transcripción ----------

def transcribir(a):
    try:  # redes con certificados corporativos: usa los del sistema para bajar el modelo
        import truststore
        truststore.inject_into_ssl()
    except ImportError:
        pass
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Falta faster-whisper. Instala con:  pip install faster-whisper")
    print(f"Cargando modelo '{a.modelo}' (la primera vez se descarga, puede tardar)...")
    def palabras_con(dispositivo):
        modelo = WhisperModel(a.modelo, device=dispositivo, compute_type="int8")
        segmentos, _ = modelo.transcribe(a.video, language=a.idioma, word_timestamps=True,
                                         vad_filter=True, initial_prompt=a.contexto)
        return [{"palabra": w.word.strip(), "inicio": round(w.start, 3), "fin": round(w.end, 3)}
                for seg in segmentos for w in seg.words or [] if w.word.strip()]
    try:
        palabras = palabras_con(a.dispositivo)
    except RuntimeError as e:
        # "auto" elige la GPU aunque falten las librerías de CUDA; el error sale al transcribir
        print(f"GPU no disponible ({e}). Transcribiendo con CPU...")
        palabras = palabras_con("cpu")
    base = os.path.splitext(a.video)[0]
    with open(base + ".palabras.json", "w", encoding="utf-8") as fh:
        json.dump(palabras, fh, ensure_ascii=False, indent=1)
    escribir_srt(palabras, base + ".srt", a.max_palabras)
    print(f"{len(palabras)} palabras → {base}.palabras.json y {base}.srt")
    print("Revisa el texto antes de quemarlo (nombres, términos, números).")


def marcar(palabras):
    """Copia las palabras sin backticks y con "termino" (True dentro de `...`, incluso entre tokens)."""
    abierto, salida = False, []
    for p in palabras:
        n = p["palabra"].count("`")
        salida.append({**p, "palabra": p["palabra"].replace("`", ""), "termino": abierto or n > 0})
        abierto ^= n % 2 == 1
    return salida


def agrupar(palabras, maximo):
    """Bloques de hasta `maximo` palabras; corta antes si hay pausa o fin de frase."""
    grupos, actual = [], []
    for i, p in enumerate(palabras):
        actual.append(p)
        siguiente = palabras[i + 1] if i + 1 < len(palabras) else None
        pausa = siguiente is not None and siguiente["inicio"] - p["fin"] > 0.4
        fin_frase = p["palabra"][-1:] in ".?!,;:"
        if len(actual) >= maximo or pausa or fin_frase or siguiente is None:
            grupos.append(actual)
            actual = []
    return grupos


def ts_srt(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


def escribir_srt(palabras, ruta, maximo):
    palabras = marcar(palabras)
    with open(ruta, "w", encoding="utf-8") as fh:
        for n, g in enumerate(agrupar(palabras, maximo), 1):
            texto = " ".join(p["palabra"] for p in g)
            fh.write(f"{n}\n{ts_srt(g[0]['inicio'])} --> {ts_srt(g[-1]['fin'])}\n{texto}\n\n")


# ---------- quemado (ASS) ----------

def ts_ass(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def limpiar(txt, mayus):
    txt = txt.replace("{", "(").replace("}", ")")
    return txt.upper() if mayus else txt


def crear_ass(palabras, a, evitar=()):
    palabras = marcar(palabras)
    tam = {"resaltado": 88, "palabra": 120, "simple": 76}[a.estilo]
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,{a.fuente},{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,8,90,160,{a.posicion},1
Style: Abajo,{a.fuente},{int(tam * 0.85)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,8,90,160,1385,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    resalte = a.color_resalte
    def pieza(x, color=None):
        t = limpiar(x["palabra"], a.mayusculas)
        color = color or (a.color_termino if x["termino"] else None)
        return f"{{\\c{color}}}{t}{{\\c&H00FFFFFF&}}" if color else t
    eventos = []
    grupos = agrupar(palabras, 1 if a.estilo == "palabra" else a.max_palabras)
    for gi, g in enumerate(grupos):
        sig = grupos[gi + 1][0]["inicio"] if gi + 1 < len(grupos) else g[-1]["fin"] + 0.5
        fin_grupo = sig if sig - g[-1]["fin"] < 0.6 else g[-1]["fin"] + 0.2
        if a.estilo == "resaltado":
            for wi, w in enumerate(g):
                ini = w["inicio"] if wi else g[0]["inicio"]
                fin = g[wi + 1]["inicio"] if wi + 1 < len(g) else fin_grupo
                partes = [pieza(x, resalte if wj == wi else None) for wj, x in enumerate(g)]
                eventos.append((ini, fin, " ".join(partes)))
        else:
            texto = " ".join(pieza(x) for x in g)
            pop = "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}" if a.estilo == "palabra" else ""
            eventos.append((g[0]["inicio"], fin_grupo, pop + texto))
    def estilo(i, f):
        # durante imágenes de pantalla completa, los subtítulos bajan a la franja reservada
        return "Abajo" if any(x <= (i + f) / 2 <= y for x, y in evitar) else "Base"
    lineas = [f"Dialogue: 0,{ts_ass(i)},{ts_ass(f)},{estilo(i, f)},,0,0,0,,{t}" for i, f, t in eventos if f > i]
    return cab + "\n".join(lineas) + "\n"


def quemar(a):
    if not shutil.which("ffmpeg"):
        sys.exit("No encuentro ffmpeg.")
    a.fuente = a.fuente or estudio.fuente_para_subtitulos()
    a.fuentes = a.fuentes or estudio.ruta("fuentes")
    with open(a.palabras, encoding="utf-8") as fh:
        palabras = json.load(fh)
    evitar = []
    ruta_eventos = os.path.splitext(a.video)[0] + ".eventos.json"
    if os.path.exists(ruta_eventos):
        with open(ruta_eventos, encoding="utf-8") as fh:
            evitar = [(e["inicio"], e["fin"]) for e in json.load(fh) if e.get("pantalla_completa")]
        print(f"Usando {ruta_eventos}: {len(evitar)} imágenes completas (subtítulos bajan ahí).")
    ass = crear_ass(palabras, a, evitar)
    carpeta = tempfile.mkdtemp()
    ruta_ass = os.path.join(carpeta, "subs.ass")
    with open(ruta_ass, "w", encoding="utf-8") as fh:
        fh.write(ass)
    copia = os.path.splitext(a.salida)[0] + ".ass"
    shutil.copy(ruta_ass, copia)
    filtro = "ass=subs.ass"
    if a.fuentes and os.path.isdir(a.fuentes):
        for f in os.listdir(a.fuentes):
            if f.lower().endswith((".ttf", ".otf")):
                shutil.copy(os.path.join(a.fuentes, f), carpeta)
        filtro += ":fontsdir=."
    cmd = ["ffmpeg", "-y", "-i", os.path.abspath(a.video), "-vf", filtro,
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "copy", "-movflags", "+faststart", os.path.abspath(a.salida)]
    # se ejecuta dentro de la carpeta temporal para evitar problemas de rutas (sobre todo en Windows)
    r = subprocess.run(cmd, cwd=carpeta, capture_output=True, text=True, encoding="utf-8", errors="replace")
    shutil.rmtree(carpeta, ignore_errors=True)
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit("ffmpeg falló al quemar subtítulos.")
    print(f"Listo: {a.salida}  (archivo de subtítulos editable: {copia})")


def normal(t):
    import unicodedata
    t = unicodedata.normalize("NFD", t.lower().replace("`", ""))
    return "".join(c for c in t if c.isalnum())


def con_guion(a):
    """Corrige la ortografía con el texto del guion y deja los tiempos de Whisper.
    Lo que coincide se queda; donde Whisper oyó mal, se reparten las palabras del guion en ese tramo;
    lo que dijiste fuera del guion se conserva tal cual. Revisa el resultado igual."""
    import difflib
    with open(a.palabras, encoding="utf-8") as fh:
        oidas = json.load(fh)
    with open(a.texto, encoding="utf-8") as fh:
        guion = fh.read().split()
    sm = difflib.SequenceMatcher(a=[normal(w["palabra"]) for w in oidas], b=[normal(w) for w in guion], autojunk=False)
    salida = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            salida += [{**w, "palabra": g} for w, g in zip(oidas[i1:i2], guion[j1:j2])]
        elif op == "replace":
            ini, fin = oidas[i1]["inicio"], oidas[i2 - 1]["fin"]
            paso = (fin - ini) / (j2 - j1)
            salida += [{"palabra": g, "inicio": round(ini + k * paso, 3), "fin": round(ini + (k + 1) * paso, 3)}
                       for k, g in enumerate(guion[j1:j2])]
        elif op == "delete":
            salida += oidas[i1:i2]
        elif j2 - j1 <= 2 and salida:
            # 1–2 palabras que Whisper no oyó (suele perder "o", "y", "de"): se pegan a la anterior
            t = salida[-1]["fin"]
            salida += [{"palabra": g, "inicio": t, "fin": t} for g in guion[j1:j2]]
        # un "insert" más largo = frases del guion que no dijiste → no van
    with open(a.palabras, "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    print(f"Coincidió el {sm.ratio():.0%} con el guion. {len(salida)} palabras en {a.palabras}")


def regenerar_srt(a):
    with open(a.palabras, encoding="utf-8") as fh:
        palabras = json.load(fh)
    destino = a.palabras.replace(".palabras.json", ".srt")
    escribir_srt(palabras, destino, a.max_palabras)
    print("Listo:", destino)


def main():
    sys.stdout.reconfigure(errors="replace")  # la consola de Windows no imprime "→"
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("transcribir"); s.add_argument("video")
    s.add_argument("--idioma", default="es"); s.add_argument("--modelo", default="small",
                                                              help="tiny, base, small, medium, large-v3")
    s.add_argument("--contexto", default=None, help="palabras clave del tema para mejorar precisión")
    s.add_argument("--max-palabras", type=int, default=4)
    s.add_argument("--dispositivo", default="auto", help="auto, cpu o cuda (auto prueba la GPU y cae a CPU si falla)")
    s.set_defaults(f=transcribir)

    s = sp.add_parser("quemar"); s.add_argument("video"); s.add_argument("palabras"); s.add_argument("salida")
    s.add_argument("--estilo", choices=["resaltado", "palabra", "simple"], default="resaltado")
    s.add_argument("--max-palabras", type=int, default=3)
    s.add_argument("--posicion", type=int, default=1115, help="px desde arriba del cuadro de 1920 (1115 = bajo el centro; nunca sobre la cara)")
    colores = estudio.marca().get("colores", {})
    s.add_argument("--color-resalte", default=estudio.hex_a_ass(colores.get("acento"), "&H0000FFFF&"),
                   help="ASS &HBBGGRR& (por defecto: colores.acento de marca.json, o amarillo)")
    s.add_argument("--color-termino", default=estudio.hex_a_ass(colores.get("primario"), "&H00FFD08C&"),
                   help="términos entre `backticks` (por defecto: colores.primario de marca.json, o celeste)")
    s.add_argument("--fuente", default=None, help="nombre de la fuente (por defecto: marca.json → fuente_titulos, la primera de fuentes/ o Arial)")
    s.add_argument("--fuentes", default=None, help="carpeta con archivos .ttf/.otf extra (por defecto: <estudio>/fuentes)")
    s.add_argument("--mayusculas", action="store_true")
    s.set_defaults(f=quemar)

    s = sp.add_parser("guion", help="corrige el .palabras.json con el texto del guion (tiempos de Whisper)")
    s.add_argument("palabras"); s.add_argument("texto", help="archivo con lo que dices; términos en `backticks`")
    s.set_defaults(f=con_guion)

    s = sp.add_parser("srt"); s.add_argument("palabras"); s.add_argument("--max-palabras", type=int, default=4)
    s.set_defaults(f=regenerar_srt)

    a = p.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
