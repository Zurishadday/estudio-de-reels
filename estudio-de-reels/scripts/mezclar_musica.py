"""Mezcla la música por escenas y los golpes de un reel, y le pega la portada al final.

Uso (desde la carpeta del estudio, o con REELS_ESTUDIO apuntando a ella):
  python <skill>/scripts/mezclar_musica.py proyectos/<reel>/musica_plan.json [--registrar]

musica_plan.json (las rutas son relativas a la carpeta del reel):
{
  "video": "salida/final_sfx.mp4",        # imagen final (con subtítulos)
  "voz": "salida/05_sfx.mp4",             # opcional: de dónde sale la voz + efectos (si cambiaste efectos); por defecto, "video"
  "salida": "salida/final_musica.mp4",
  "portada": "assets/portada_1.png",      # opcional: se pega como el último medio segundo
  "bloques": [                            # máximo 3 canciones; cambian al terminar una frase
    {"cancion": "lofi-study", "desde": 0.6, "hasta": 29.0, "db": -8},
    {"cancion": "635584", "desde": 28.4, "hasta": "fin", "db": -4, "sube_en": 40.4}
  ],
  "golpes": [{"golpe": "352465", "en": 2.08, "vol": 0.8}]   # "en" = segundo de la palabra; el pico del golpe cae ahí
}
- "cancion" / "golpe": un pedazo del nombre del archivo en musica/catalogo.json (el id de Pixabay basta).
- "db": dB extra sobre la ganancia del catálogo (-8 cuando lo importante es lo que se dice). "entra"/"sale": fundidos (1 s / 1.5 s).
- "sube_en": a partir de ese segundo la canción sube +4 dB en 1.4 s (para el cierre, «empieza por aquí»).
--registrar anota el reel en `usado_en` de cada canción y golpe del catálogo.
"""
import argparse
import json
import os
import subprocess

import estudio

MUSICA = estudio.ruta("musica")
CATALOGO = os.path.join(MUSICA, "catalogo.json")


def buscar(lista, clave, tipo):
    hallados = [x for x in lista if clave in x["archivo"]]
    if len(hallados) != 1:
        raise SystemExit(f"{tipo} «{clave}»: {len(hallados)} coincidencias en el catálogo (debe ser 1).")
    return hallados[0]


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def lufs(ruta, desde=0, hasta=None):
    cmd = ["ffmpeg", "-ss", str(desde)] + (["-t", str(hasta - desde)] if hasta else []) + ["-i", ruta, "-af", "ebur128", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return float(err.rsplit("I:", 1)[1].split("LUFS")[0])


def mezclar(plan, carpeta, cat):
    r = lambda p: os.path.join(carpeta, p)
    video, voz, salida = r(plan["video"]), r(plan.get("voz", plan["video"])), r(plan["salida"])
    fin = duracion(video)
    ent, f, mus = ["-i", video, "-i", voz], [], []
    k = 2
    for b in plan["bloques"]:
        x = buscar(cat["canciones"], b["cancion"], "Canción")
        a = b["desde"]; z = fin if b["hasta"] == "fin" else b["hasta"]; d = z - a
        fi, fo = b.get("entra", 1.0), b.get("sale", 1.5 if b["hasta"] == "fin" else 1.0)
        curva = ""
        if "sube_en" in b:  # +4 dB (x1.58) en 1.4 s
            s = b["sube_en"]
            curva = f",volume='if(lt(t,{s}),1,if(lt(t,{s + 1.4}),1+(t-{s})/1.4*0.58,1.58))':eval=frame"
        ent += ["-i", os.path.join(MUSICA, x["archivo"])]
        f.append(f"[{k}:a]atrim=0:{d:.2f},asetpts=PTS-STARTPTS,volume={x['ganancia_db'] + b.get('db', 0)}dB,"
                 f"afade=t=in:d={fi},afade=t=out:st={d - fo:.2f}:d={fo},adelay={int(a * 1000)}:all=1{curva},"
                 f"aformat=channel_layouts=stereo[m{k}]")
        mus.append(f"[m{k}]"); k += 1
    # hueco de -5 dB en 2.5 kHz para la voz y ducking mínimo (receta probada)
    f.append(f"{''.join(mus)}amix=inputs={len(mus)}:normalize=0,equalizer=f=2500:t=q:w=1.2:g=-5[mus]")
    f.append("[1:a]asplit=2[voz][llave]")
    f.append("[mus][llave]sidechaincompress=threshold=0.06:ratio=1.6[cama]")
    gs = []
    for g in plan.get("golpes", []):
        x = buscar(cat["golpes"], g["golpe"], "Golpe")
        ent += ["-i", os.path.join(MUSICA, x["archivo"])]
        f.append(f"[{k}:a]volume={g.get('vol', 0.7)},adelay={int(max(0, g['en'] - x['pico_s']) * 1000)}:all=1,"
                 f"aformat=channel_layouts=stereo[g{k}]")
        gs.append(f"[g{k}]"); k += 1
    f.append(f"[voz][cama]{''.join(gs)}amix=inputs={2 + len(gs)}:normalize=0,alimiter=limit=0.95,atrim=0:{fin}[a]")
    tmp = salida if not plan.get("portada") else salida.replace(".mp4", "_sin_portada.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", ";".join(f), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", tmp], check=True)
    if plan.get("portada"):  # la portada sin cara, como último medio segundo (se elige como portada al publicar)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-loop", "1", "-framerate", "30", "-t", "0.5", "-i", r(plan["portada"]),
                        "-f", "lavfi", "-t", "0.5", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
                        "[1:v]scale=1080:1920,format=yuvj420p,setsar=1[p];[0:v]setsar=1[v0];[v0][0:a][p][2:a]concat=n=2:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuvj420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida], check=True)
        os.remove(tmp)
    return salida, fin


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--registrar", action="store_true", help="anota el reel en usado_en del catálogo")
    a = ap.parse_args()
    carpeta = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan, encoding="utf-8"))
    if not os.path.exists(CATALOGO):  # catálogo vacío: las canciones se agregan con clasificar_musica.py --aplicar
        os.makedirs(MUSICA, exist_ok=True)
        json.dump({"nota": "Catálogo de música del estudio", "canciones": [], "golpes": []},
                  open(CATALOGO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    cat = json.load(open(CATALOGO, encoding="utf-8"))
    salida, fin = mezclar(plan, carpeta, cat)
    print(f"Listo: {salida}")
    print(f"Volumen total {lufs(salida):.1f} LUFS (meta ≈ -14). Por bloque:")
    for b in plan["bloques"]:
        z = fin if b["hasta"] == "fin" else b["hasta"]
        print(f"  {b['desde']:5.1f}–{z:5.1f} s  {b['cancion']:<14} {lufs(salida, b['desde'], z):.1f} LUFS")
    if plan.get("portada"):
        print(f"Portada: últimos 0.5 s (escoge el cuadro de {fin + 0.2:.1f} s al publicar; en milisegundos: {int((fin + 0.2) * 1000)})")
    if a.registrar:
        uso = os.path.basename(carpeta)
        for b in plan["bloques"]:
            x = buscar(cat["canciones"], b["cancion"], "Canción"); x.setdefault("usado_en", [])
            uso in x["usado_en"] or x["usado_en"].append(uso)
        for g in plan.get("golpes", []):
            x = buscar(cat["golpes"], g["golpe"], "Golpe"); x.setdefault("usado_en", [])
            uso in x["usado_en"] or x["usado_en"].append(uso)
        json.dump(cat, open(CATALOGO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Anotado en el catálogo: usado en {uso}")


if __name__ == "__main__":
    main()
