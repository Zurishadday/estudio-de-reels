#!/usr/bin/env python3
"""Edición básica de reels con ffmpeg.

Comandos:
  vertical   Convierte a 1080x1920, 30 fps, audio normalizado (-14 LUFS)
  silencios  Corta silencios automáticamente
  unir       Une varios clips en uno (los pasa a vertical)
  imagen     Superpone una imagen PNG entre dos tiempos
  zoom       Acercamiento (punch-in) entre dos tiempos
  info       Muestra datos del video

Ejemplos:
Se corre desde la carpeta del estudio (o con REELS_ESTUDIO apuntando a ella):
  python <skill>/scripts/editar.py vertical crudo/toma.mp4 salida/02_vertical.mp4
  python <skill>/scripts/editar.py silencios salida/02_vertical.mp4 salida/03_cortado.mp4
  python <skill>/scripts/editar.py imagen salida/03_cortado.mp4 assets/lista_1.png salida/04_img.mp4 --inicio 5 --fin 8
(las rutas de los videos son relativas a donde estés parado, normalmente dentro de proyectos/<reel>/)
"""
import argparse
import json
import re
import shutil
import subprocess
import sys

ANCHO, ALTO, FPS = 1080, 1920, 30
EXPORT = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
          "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]


def revisar_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("No encuentro ffmpeg. Instálalo (corre scripts/comprobar.py para ver cómo) y vuelve a intentar.")


def correr(cmd):
    print("→", " ".join(str(c) for c in cmd[:6]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit("ffmpeg falló (arriba el detalle).")
    return r


def info(ruta):
    import os
    if not os.path.isfile(ruta):
        carpeta = os.path.dirname(os.path.abspath(ruta))
        hay = sorted(os.listdir(carpeta)) if os.path.isdir(carpeta) else []
        sys.exit(f"No existe {ruta}. En esa carpeta hay: {', '.join(hay) or 'nada todavía'}.")
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                        "-show_format", ruta], capture_output=True, text=True)
    datos = json.loads(r.stdout or "{}")
    v = next((s for s in datos.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in datos.get("streams", []) if s["codec_type"] == "audio"), None)
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    if rot in (90, 270):
        w, h = h, w
    return {"ancho": w, "alto": h, "duracion": float(datos.get("format", {}).get("duration", 0)),
            "tiene_audio": a is not None}


def filtro_vertical(modo):
    if modo == "fondo":
        return (f"split[a][b];[a]scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase,"
                f"crop={ANCHO}:{ALTO},gblur=sigma=30,eq=brightness=-0.08[fondo];"
                f"[b]scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease[frente];"
                f"[fondo][frente]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={FPS}")
    # recorte al centro
    return (f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase,"
            f"crop={ANCHO}:{ALTO},setsar=1,fps={FPS}")


def filtro_audio(limpiar):
    f = "highpass=f=80,afftdn=nf=-25," if limpiar else ""
    return f + "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"


def cmd_vertical(a):
    datos = info(a.entrada)
    print(f"Entrada: {datos['ancho']}x{datos['alto']}, {datos['duracion']:.1f} s")
    if datos["ancho"] > datos["alto"] and a.modo == "recorte":
        print("Aviso: el video es horizontal; se recorta al centro. Usa --modo fondo si se corta algo importante.")
    cmd = ["ffmpeg", "-y", "-i", a.entrada, "-filter_complex", f"[0:v]{filtro_vertical(a.modo)}[v]",
           "-map", "[v]"]
    if datos["tiene_audio"]:
        cmd += ["-map", "0:a:0", "-af", filtro_audio(a.limpiar)]
    correr(cmd + EXPORT + [a.salida])
    print("Listo:", a.salida)


def detectar_silencios(ruta, umbral, minimo):
    r = subprocess.run(["ffmpeg", "-i", ruta, "-af", f"silencedetect=noise={umbral}dB:d={minimo}",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    inicios = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    fines = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(inicios, fines + [None] * (len(inicios) - len(fines))))


def cmd_silencios(a):
    datos = info(a.entrada)
    if not datos["tiene_audio"]:
        sys.exit("El video no tiene audio; no hay silencios que detectar.")
    dur = datos["duracion"]
    sil = detectar_silencios(a.entrada, a.umbral, a.minimo)
    margen = a.margen
    tramos, cursor = [], 0.0
    for ini, fin in sil:
        fin = dur if fin is None else fin
        corte_ini = max(0.0, ini + margen)
        corte_fin = min(dur, fin - margen)
        if corte_fin - corte_ini <= 0.05:
            continue
        if corte_ini > cursor:
            tramos.append((cursor, corte_ini))
        cursor = corte_fin
    if cursor < dur:
        tramos.append((cursor, dur))
    tramos = [(i, f) for i, f in tramos if f - i > 0.08]
    if not tramos:
        sys.exit("Todo el video parece silencio. Prueba con --umbral -45.")
    total = sum(f - i for i, f in tramos)
    print(f"Silencios detectados: {len(sil)} · duración {dur:.1f}s → {total:.1f}s")

    partes, etiquetas = [], []
    for n, (i, f) in enumerate(tramos):
        partes.append(f"[0:v]trim={i:.3f}:{f:.3f},setpts=PTS-STARTPTS[v{n}];"
                      f"[0:a]atrim={i:.3f}:{f:.3f},asetpts=PTS-STARTPTS[a{n}];")
        etiquetas.append(f"[v{n}][a{n}]")
    filtro = "".join(partes) + "".join(etiquetas) + f"concat=n={len(tramos)}:v=1:a=1[v][a]"
    script = a.salida + ".filtro.txt"
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(filtro)
    correr(["ffmpeg", "-y", "-i", a.entrada, "-/filter_complex", script,
            "-map", "[v]", "-map", "[a]"] + EXPORT + [a.salida])
    import os
    os.remove(script)
    print("Listo:", a.salida)


def cmd_unir(a):
    entradas = []
    for e in a.entradas:
        if not info(e)["tiene_audio"]:
            sys.exit(f"{e} no tiene audio; únelo después de agregarle audio.")
        entradas += ["-i", e]
    partes = [f"[{n}:v]{filtro_vertical(a.modo)}[v{n}];[{n}:a]aresample=48000[a{n}];"
              for n in range(len(a.entradas))]
    etiquetas = "".join(f"[v{n}][a{n}]" for n in range(len(a.entradas)))
    filtro = "".join(partes) + etiquetas + f"concat=n={len(a.entradas)}:v=1:a=1[v][a0];[a0]{filtro_audio(False)}[a]"
    correr(["ffmpeg", "-y"] + entradas + ["-filter_complex", filtro, "-map", "[v]", "-map", "[a]"]
           + EXPORT + [a.salida])
    print("Listo:", a.salida)


def cmd_imagen(a):
    if a.modo == "completa":
        prep = f"[1:v]scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease,format=rgba[img]"
        pos = "(W-w)/2:(H-h)/2"
    else:  # tarjeta en el tercio superior, dentro de la zona segura
        prep = f"[1:v]scale={ANCHO}:-1,format=rgba[img]"
        pos = "(W-w)/2:250"
    fade = ""
    if a.transicion > 0:
        d = a.transicion
        fade = (f",fade=t=in:st={a.inicio}:d={d}:alpha=1,"
                f"fade=t=out:st={max(a.inicio, a.fin - d)}:d={d}:alpha=1")
    filtro = (f"{prep};[img]loop=-1:1:0,setpts=N/{FPS}/TB{fade}[img2];"
              f"[0:v][img2]overlay={pos}:enable='between(t,{a.inicio},{a.fin})':shortest=1[v]")
    cmd = ["ffmpeg", "-y", "-i", a.entrada, "-i", a.imagen, "-filter_complex", filtro, "-map", "[v]"]
    if info(a.entrada)["tiene_audio"]:
        cmd += ["-map", "0:a", "-c:a", "copy"]
    exp = [x for x in EXPORT]
    if "-c:a" in cmd:
        i = exp.index("-c:a"); del exp[i:i + 6]
    correr(cmd + exp + [a.salida])
    print("Listo:", a.salida)


def cmd_zoom(a):
    z = a.factor
    zw, zh = int(ANCHO * z) // 2 * 2, int(ALTO * z) // 2 * 2
    filtro = (f"[0:v]split[a][b];[b]scale={zw}:{zh},crop={ANCHO}:{ALTO}[z];"
              f"[a][z]overlay=0:0:enable='between(t,{a.inicio},{a.fin})'[v]")
    cmd = ["ffmpeg", "-y", "-i", a.entrada, "-filter_complex", filtro, "-map", "[v]"]
    if info(a.entrada)["tiene_audio"]:
        cmd += ["-map", "0:a", "-c:a", "copy"]
    exp = list(EXPORT)
    if "-c:a" in cmd:
        i = exp.index("-c:a"); del exp[i:i + 6]
    correr(cmd + exp + [a.salida])
    print("Listo:", a.salida)


def main():
    sys.stdout.reconfigure(errors="replace")  # la consola de Windows no imprime "→"
    revisar_ffmpeg()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("vertical"); s.add_argument("entrada"); s.add_argument("salida")
    s.add_argument("--modo", choices=["recorte", "fondo"], default="recorte")
    s.add_argument("--limpiar", action="store_true", help="reduce ruido de fondo")
    s.set_defaults(f=cmd_vertical)

    s = sp.add_parser("silencios"); s.add_argument("entrada"); s.add_argument("salida")
    s.add_argument("--umbral", type=float, default=-35, help="dB; más negativo = más sensible")
    s.add_argument("--minimo", type=float, default=0.35, help="segundos mínimos de silencio a cortar")
    s.add_argument("--margen", type=float, default=0.08, help="aire que se deja antes/después de hablar")
    s.set_defaults(f=cmd_silencios)

    s = sp.add_parser("unir"); s.add_argument("salida"); s.add_argument("entradas", nargs="+")
    s.add_argument("--modo", choices=["recorte", "fondo"], default="recorte")
    s.set_defaults(f=cmd_unir)

    s = sp.add_parser("imagen"); s.add_argument("entrada"); s.add_argument("imagen"); s.add_argument("salida")
    s.add_argument("--inicio", type=float, required=True); s.add_argument("--fin", type=float, required=True)
    s.add_argument("--modo", choices=["completa", "tarjeta"], default="completa")
    s.add_argument("--transicion", type=float, default=0.15, help="segundos de fundido (0 = corte seco)")
    s.set_defaults(f=cmd_imagen)

    s = sp.add_parser("zoom"); s.add_argument("entrada"); s.add_argument("salida")
    s.add_argument("--inicio", type=float, required=True); s.add_argument("--fin", type=float, required=True)
    s.add_argument("--factor", type=float, default=1.15)
    s.set_defaults(f=cmd_zoom)

    s = sp.add_parser("info"); s.add_argument("entrada")
    s.set_defaults(f=lambda a: print(json.dumps(info(a.entrada), indent=2)))

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
