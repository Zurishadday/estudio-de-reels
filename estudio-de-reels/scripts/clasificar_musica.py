#!/usr/bin/env python3
"""Clasifica música de fondo por la escena de película que acompaña (ver referencias/ de la skill).

Junta dos pistas:
  1. Lo que dice Pixabay: etiquetas de ánimo, género y título (--etiquetas). Es la pista que más pesa.
  2. Lo que se mide en el audio: ritmo (BPM), energía, brillo, contrastes y si la canción crece o tiene golpes.

Uso (desde la carpeta del estudio, o con REELS_ESTUDIO; <skill> = carpeta de la skill):
  python <skill>/scripts/clasificar_musica.py                         # mide y sugiere para todo lo de musica/entrada/
  python <skill>/scripts/clasificar_musica.py cancion.mp3 --etiquetas "suspense, dark, horror, cinematic"
  python <skill>/scripts/clasificar_musica.py cancion.mp3 --etiquetas "..." --aplicar   # la mueve a su escena y la anota en el catálogo
  python <skill>/scripts/clasificar_musica.py --escena 2.1 cancion.mp3 --aplicar         # cuando el creador decide la escena
  python <skill>/scripts/clasificar_musica.py --prueba                 # se mide contra las canciones ya clasificadas
  python <skill>/scripts/clasificar_musica.py --elegir 4.1             # qué canción encaja con un momento del reel (8 criterios, 100 pts)
  python <skill>/scripts/clasificar_musica.py --remedir                # vuelve a medir el audio del catálogo

Si la sugerencia no es clara, no mueve nada: dice las 2–3 escenas posibles para que el creador elija.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

import estudio

MUSICA = estudio.ruta("musica")
CATALOGO = os.path.join(MUSICA, "catalogo.json")
VACIO = {"nota": "Catálogo de música del estudio: lo llena clasificar_musica.py --aplicar", "canciones": [], "golpes": []}
SR = 22050
OBJETIVO_LUFS = -17.5  # nivel de la cama antes del hueco para la voz (ver referencias/ de la skill)

# Escena → carpeta (camas/ o golpes/).
ESCENAS = {
    "1.1": "camas/1_contar/1-1_anecdota-casual", "1.2": "camas/1_contar/1-2_flashback",
    "1.3": "camas/1_contar/1-3_explicacion-tranquila",
    "2.1": "camas/2_intriga/2-1_el-chisme", "2.2": "camas/2_intriga/2-2_detective-de-datos",
    "2.3": "camas/2_intriga/2-3_algo-no-cuadra", "2.4": "camas/2_intriga/2-4_sube-al-climax",
    "2.5": "camas/2_intriga/2-5_el-plan-en-marcha", "2.6": "camas/2_intriga/2-6_contra-el-reloj",
    "3.1": "camas/3_humor/3-1_situacion-graciosa-ligera", "3.2": "camas/3_humor/3-2_el-oso",
    "3.3": "camas/3_humor/3-3_ironia", "3.4": "camas/3_humor/3-4_momento-incomodo",
    "3.5": "camas/3_humor/3-5_todo-se-descontrola",
    "4.1": "camas/4_emocion/4-1_tocar-fondo", "4.2": "camas/4_emocion/4-2_la-mano-que-te-ayuda",
    "4.3": "camas/4_emocion/4-3_la-leccion", "4.4": "camas/4_emocion/4-4_ternura",
    "5.1": "camas/5_opinion/5-1_lo-que-nadie-te-dice", "5.2": "camas/5_opinion/5-2_dato-que-sorprende",
    "6.1": "camas/6_triunfo/6-1_lo-logre", "6.2": "camas/6_triunfo/6-2_aqui-todas-las-puedo",
    "6.3": "camas/6_triunfo/6-3_montaje-de-entrenamiento", "6.4": "camas/6_triunfo/6-4_antes-y-despues",
    "6.5": "camas/6_triunfo/6-5_tu-tambien-puedes",
    "7.1": "camas/7_fondo-neutro/7-1_tutorial", "7.2": "camas/7_fondo-neutro/7-2_tecnologia-y-futuro",
    "7.3": "camas/7_fondo-neutro/7-3_datos-y-negocios", "7.4": "camas/7_fondo-neutro/7-4_temporada",
    "7.5": "camas/7_fondo-neutro/7-5_en-la-zona",
    "B.1": "golpes/B-1_apertura", "B.2": "golpes/B-2_giro-de-trama", "B.3": "golpes/B-3_revelacion",
    "B.4": "golpes/B-4_transicion", "B.5": "golpes/B-5_cierre",
}
NOMBRES = {k: v.split("/")[-1].split("_", 1)[1].replace("-", " ") for k, v in ESCENAS.items()}

# Etiquetas de Pixabay → escenas. El género pesa más que el ánimo: en Pixabay casi todo es «bright» o «laid back».
# Cada entrada: texto de la etiqueta (en inglés, como viene) → [(escena, puntos)].
GENERO = {
    "lofi": [("1.3", 3), ("7.1", 1.5)], "lo fi": [("1.3", 3)], "chillhop": [("1.3", 3)], "study": [("1.3", 2)],
    "acoustic": [("1.1", 2)], "folk": [("1.1", 1.5)], "ukulele": [("1.1", 1.5), ("3.1", 1)],
    "vintage": [("1.2", 1)], "nostalgic": [("1.2", 2.5)],
    "elevator music": [("2.1", 3)], "bossa nova": [("2.1", 2)], "lounge": [("2.1", 1)], "jazz": [("2.1", 1), ("2.5", 1)],
    "noir": [("2.2", 3)], "detective": [("2.2", 3)], "investigation": [("2.2", 3)], "spy": [("2.5", 2), ("2.2", 1)],
    "mystery": [("2.3", 2.5)], "horror scene": [("2.4", 3)], "horror": [("2.4", 3)], "suspense": [("2.4", 2), ("2.3", 1)],
    "thriller": [("2.4", 2)], "supernatural": [("2.3", 1)], "heist": [("2.5", 3)], "funk": [("2.5", 1.5), ("6.2", 1)],
    "comedy": [("3.1", 2), ("3.2", 2)], "cartoon": [("3.2", 3)], "children": [("3.2", 1)], "circus": [("3.5", 3)],
    "france": [("3.1", 3)], "french": [("3.1", 3)], "waltz": [("3.1", 1)], "cafe": [("3.1", 0.5), ("2.1", 0.5)],
    "piano": [("4.3", 1), ("4.1", 0.5)], "classical": [("4.3", 1)], "rock": [("5.1", 2)], "metal": [("5.1", 2)],
    "upbeat": [("6.1", 3)], "pop": [("6.1", 1)], "dance": [("6.1", 2)], "rnb": [("6.1", 0.5)],
    "synthwave": [("6.2", 3)], "retrowave": [("6.2", 3)], "80s": [("6.2", 2)], "trap": [("6.2", 1.5)],
    "workout": [("6.3", 3)], "sport": [("6.3", 2)], "epic": [("6.5", 3)], "cinematic": [("6.5", 1.5)],
    "main title": [("6.5", 1)], "orchestral": [("6.5", 1.5)],
    "ambient": [("7.1", 1), ("1.3", 0.5)], "beats": [("7.1", 0.5), ("1.3", 0.5)], "minimal": [("7.1", 2)],
    "electronic": [("7.2", 1)], "technology": [("7.2", 3)], "future": [("7.2", 2)], "corporate": [("7.3", 2), ("6.1", 0.5)],
    "christmas": [("7.4", 4)], "holiday": [("7.4", 3)], "halloween": [("7.4", 3)],
}
# Palabras del título de la canción (Pixabay o nombre del archivo): separan escenas dentro de una familia.
TITULO = {
    "sneaky": [("2.1", 2), ("3.3", 2)], "gossip": [("2.1", 3)], "awkward": [("3.4", 3)], "cringe": [("3.4", 3)],
    "chaos": [("3.5", 3)], "panic": [("3.5", 2)], "chase": [("3.5", 1.5), ("2.6", 1)], "clumsy": [("3.2", 3)], "cartoon": [("3.2", 1)],
    "mischief": [("3.2", 2)], "detective": [("2.2", 3)], "investigation": [("2.2", 3)], "heist": [("2.5", 3)],
    "clock": [("2.6", 3)], "ticking": [("2.6", 3)], "countdown": [("2.6", 3)], "mystery": [("2.3", 2)],
    "nostalgic": [("1.2", 3)], "nostalgia": [("1.2", 3)], "memories": [("1.2", 2)], "acoustic": [("1.1", 1.5)], "vlog": [("1.1", 2)],
    "sad": [("4.1", 2)], "hopeful": [("4.2", 3)], "reflective": [("4.3", 3)], "comforts": [("4.3", 1.5)], "tender": [("4.4", 3)],
    "wonder": [("5.2", 3)], "magical": [("5.2", 2)], "rock": [("5.1", 1)], "workout": [("6.3", 3)], "transformation": [("6.4", 3)],
    "inspiring": [("6.5", 2)], "epic": [("6.5", 1)], "tutorial": [("7.1", 3)], "technology": [("7.2", 3)], "corporate": [("7.3", 3)], "focus": [("7.5", 3)], "concentration": [("7.5", 3)], "deep": [("7.5", 1)], "coding": [("7.5", 2)],
    "christmas": [("7.4", 3)], "elevator": [("2.1", 2)], "synthwave": [("6.2", 1)], "lofi": [("1.3", 1)], "study": [("1.3", 1)],
}
ANIMO = {
    "happy": [("6.1", 2)], "uplifting": [("6.1", 1), ("6.5", 1), ("4.2", 0.5)], "bright": [("6.1", 0.3), ("3.1", 0.3)],
    "laid back": [("1.1", 0.7), ("1.3", 0.7), ("2.1", 0.7)], "relaxing": [("1.3", 1), ("7.1", 0.5)],
    "romantic": [("4.4", 0.7)], "dreamy": [("1.2", 0.7), ("1.3", 0.3)], "glamorous": [("6.2", 0.5)],
    "restless": [("2.6", 1), ("6.2", 0.5)], "groovy": [("6.2", 1), ("2.5", 1)], "playful": [("3.1", 1.5), ("2.1", 1)],
    "funny": [("3.1", 2), ("3.2", 1)], "quirky": [("3.2", 1.5), ("3.1", 1)], "scary": [("2.4", 2)], "dark": [("2.4", 1), ("2.3", 1)],
    "suspense": [("2.4", 1.5)], "mysterious": [("2.3", 1.5), ("2.2", 1)], "sad": [("4.1", 2.5)], "melancholic": [("4.1", 2)],
    "hopeful": [("4.2", 2)], "sentimental": [("4.3", 1.5), ("4.4", 1)], "epic": [("6.5", 2)], "angry": [("5.1", 2.5)],
    "heavy": [("5.1", 1)], "inspiring": [("6.5", 2), ("4.2", 1)], "peaceful": [("1.3", 1)], "chill": [("1.3", 1)],
}


def leer_etiquetas(etiquetas):
    """'genre: lofi, cafe | mood: relaxing' (o texto suelto) → (géneros, ánimos)."""
    t = etiquetas.lower()
    gen = re.search(r"genre:([^|]*)", t)
    mood = re.search(r"mood:([^|]*)", t)
    partes = lambda x: [w.strip() for w in x.split(",") if w.strip()]
    if gen or mood:
        return partes(gen.group(1) if gen else ""), partes(mood.group(1) if mood else "")
    return partes(t), partes(t)  # texto suelto: se busca en las dos tablas


def leer_audio(ruta):
    """Audio mono a 22 kHz y su volumen integrado (LUFS) medidos con ffmpeg."""
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.float32)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", ruta, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace").stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    lra = float(re.findall(r"LRA:\s+([\d.]+) LU", r)[-1])
    return a, lufs, lra


def medir(ruta):
    a, lufs, lra = leer_audio(ruta)
    dur = len(a) / SR
    hop, n = 512, 2048
    marcos = np.lib.stride_tricks.sliding_window_view(a, n)[::hop] * np.hanning(n)
    esp = np.abs(np.fft.rfft(marcos, axis=1))
    frec = np.fft.rfftfreq(n, 1 / SR)
    rms_db = 20 * np.log10(np.sqrt(np.mean(marcos ** 2, axis=1)) + 1e-9)
    sonando = rms_db > rms_db.max() - 40  # ignora silencios al inicio y al final
    # brillo: centro de masa del espectro; graves: parte de la energía debajo de 200 Hz
    centro = (esp * frec).sum(1) / (esp.sum(1) + 1e-9)
    brillo = float(np.median(centro[sonando]))
    graves = float(np.median((esp[:, frec < 200] ** 2).sum(1)[sonando] / ((esp ** 2).sum(1)[sonando] + 1e-9)))
    # medios: parte de la energía entre 1 y 4 kHz, donde vive la claridad de la voz (menos = más espacio para hablar)
    medios = float(np.median((esp[:, (frec >= 1000) & (frec <= 4000)] ** 2).sum(1)[sonando] / ((esp ** 2).sum(1)[sonando] + 1e-9)))
    # ritmo: autocorrelación de los ataques (flujo espectral), entre 60 y 180 BPM
    flujo = np.maximum(np.diff(esp, axis=0), 0).sum(1)
    flujo = (flujo - flujo.mean()) / (flujo.std() + 1e-9)
    fps = SR / hop
    ac = np.correlate(flujo, flujo, "full")[len(flujo) - 1:]
    retrasos = np.arange(len(ac))
    validos = (retrasos >= fps * 60 / 180) & (retrasos <= fps * 60 / 60)
    mejor = retrasos[validos][np.argmax(ac[validos])]
    bpm = 60 * fps / mejor
    pulso = float(ac[mejor] / (ac[0] + 1e-9))  # qué tan marcado es el ritmo (0 = sin pulso)
    ataques = float((flujo > 2).mean() * fps)   # ataques fuertes por segundo
    # arco: volumen por bloques de 2 s; golpes = saltos bruscos sobre lo que venía sonando
    bloque = int(fps * 2)
    vol = np.array([np.mean(rms_db[i:i + bloque]) for i in range(0, len(rms_db) - bloque + 1, bloque)])
    tercio = max(1, len(vol) // 3)
    crece = float(np.mean(vol[-tercio:]) - np.mean(vol[:tercio])) if len(vol) >= 3 else 0.0
    corto = int(fps * 0.25)
    env = np.array([np.max(rms_db[i:i + corto]) for i in range(0, len(rms_db) - corto, corto)])
    golpes = []
    for i in range(8, len(env)):
        if env[i] - np.median(env[i - 8:i]) > 9 and (not golpes or i * corto / fps - golpes[-1] > 3):
            golpes.append(round(i * corto / fps, 1))
    return {
        "duracion_s": round(dur, 1), "lufs": round(lufs, 1), "rango_lu": round(lra, 1),
        "ganancia_db": round(OBJETIVO_LUFS - lufs, 1), "bpm": round(bpm), "pulso": round(pulso, 2),
        "ataques_s": round(ataques, 2), "brillo_hz": round(brillo), "graves": round(graves, 2), "medios": round(medios, 3),
        "crece_db": round(crece, 1), "golpes_s": golpes[:8] if pulso < 0.4 else [],
        # energía 1–5: lo que mejor la sigue es el brillo (piano triste ~500 Hz, rock ~2,400 Hz), con un ajuste por volumen.
        # Es aproximada (12-dic: falla por ~1 punto en 1 de cada 3): se corrige a mano en el catálogo al oírla.
        "energia": int(np.clip(round(1 + (brillo - 400) / 450 + (0.5 if lufs > -10 else -0.5 if lufs < -15 else 0)), 1, 5)),
        "ritmo": "marcado" if pulso >= 0.4 else ("libre" if pulso < 0.3 else "suave"),
        "arco": "con golpes" if pulso < 0.4 and len(golpes) >= 2 else ("crece" if crece > 4 else "plana"),
    }


def puntuar(m, etiquetas, titulo=""):
    """Puntos por escena: géneros de Pixabay (3 pts) > ánimos (0.3–2.5) > audio (para desempatar)."""
    p = {k: 0.0 for k in ESCENAS}
    corto = m["duracion_s"] < 4
    for k in p:
        p[k] = (1.0 if corto else -9) if k.startswith("B") else (-9 if corto else 0.0)
    if corto:
        p["B.3" if m["golpes_s"] else "B.4"] += 1
        return p
    generos, animos = leer_etiquetas(etiquetas)
    palabras = set(re.findall(r"[a-z]+", titulo.lower()))
    for tabla, lista in ((GENERO, generos), (ANIMO, animos), (TITULO, palabras)):
        for etiqueta in lista:
            for esc, pts in tabla.get(etiqueta, []):
                p[esc] += pts
    e = m["energia"]
    # audio: solo lo que mide bien (calma vs. energía, ritmo fijo vs. libre, golpes, oscuro vs. brillante)
    if m["ritmo"] == "libre":
        for k in ("2.3", "2.4", "4.1", "4.3"):
            p[k] += 1
        if m["arco"] == "con golpes":
            p["2.4"] += 1.5
    if e <= 2:
        for k in ("1.3", "7.1", "1.1", "4.3"):
            p[k] += 1
    if e >= 4 and m["ritmo"] == "marcado":
        for k in ("6.1", "6.2", "6.3"):
            p[k] += 1
    if m["brillo_hz"] < 1200 and e <= 3:
        p["1.3"] += 0.5
    if m["arco"] == "crece":
        for k in ("2.4", "6.5", "6.3"):
            p[k] += 1
    return p


def sugerir(m, etiquetas, titulo=""):
    p = puntuar(m, etiquetas, titulo)
    orden = sorted(p, key=p.get, reverse=True)
    top = [k for k in orden[:3] if p[k] > 0]
    claro = bool(top) and (len(top) == 1 or p[top[0]] - p[top[1]] >= 2)
    return top, claro, p


def catalogo():
    if not os.path.exists(CATALOGO):  # primera vez: catálogo vacío
        os.makedirs(MUSICA, exist_ok=True)
        guardar_catalogo(dict(VACIO))
    with open(CATALOGO, encoding="utf-8") as fh:
        return json.load(fh)


def guardar_catalogo(c):
    with open(CATALOGO, "w", encoding="utf-8") as fh:
        json.dump(c, fh, ensure_ascii=False, indent=1)


def aplicar(ruta, escena, m, etiquetas, otras, ficha=None):
    destino_dir = os.path.join(MUSICA, ESCENAS[escena])
    os.makedirs(destino_dir, exist_ok=True)
    destino = os.path.join(destino_dir, os.path.basename(ruta))
    if os.path.abspath(ruta) != os.path.abspath(destino):
        shutil.move(ruta, destino)
    c = catalogo()
    rel = os.path.relpath(destino, MUSICA).replace("\\", "/")
    c["canciones"] = [x for x in c["canciones"] if os.path.basename(x["archivo"]) != os.path.basename(rel)]
    pid = re.search(r"-(\d{5,})\.mp3$", rel)
    c["canciones"].append({
        "archivo": rel, "titulo": "", "autor": "", "fuente": f"Pixabay {pid.group(1)}" if pid else "",
        "escena": escena, "otras_escenas": otras, "etiquetas_pixabay": etiquetas,
        **{k: m[k] for k in ("duracion_s", "lufs", "ganancia_db", "energia", "arco", "golpes_s", "bpm")},
        "instrumentos": [], "letra": False, "tono_marca": "", "usado_en": [],
        "licencia": "Pixabay Content License: uso comercial gratis, sin crédito obligatorio",
        **(ficha or {}),
    })
    guardar_catalogo(c)
    return rel


def informe(nombre, m, top, claro, p):
    print(f"\n{nombre}")
    print(f"  {m['duracion_s']} s · {m['lufs']} LUFS (bajarla {m['ganancia_db']} dB) · {m['bpm']} BPM · "
          f"energía {m['energia']}/5 · ritmo {m['ritmo']} · {m['arco']}" + (f" en {m['golpes_s']}" if m["golpes_s"] else "")
          + f" · brillo {m['brillo_hz']} Hz · contraste {m['rango_lu']} LU")
    if not top:
        print("  → No sé: pásame sus etiquetas de Pixabay o dime la escena.")
        return
    opciones = ", ".join(f"{k} {NOMBRES[k]} ({p[k]:.1f})" for k in top)
    print(("  → " if claro else "  → No es claro, que elija el creador entre: ") + opciones)


def _vecinos(tipo):
    pares = perfiles()["vecinos"].get(tipo, [])
    return {frozenset(x) for x in pares}


def _parecido(a, b, tipo, max_pts):
    """Igual = máximo · vecino = mitad · opuesto = 0."""
    if a == b:
        return max_pts
    return max_pts / 2 if frozenset((a, b)) in _vecinos(tipo) else 0


def perfiles():
    propio = os.path.join(MUSICA, "perfiles.json")
    if not os.path.exists(propio):  # si el estudio no lo tiene, el de la skill
        propio = estudio.plantilla("perfiles.json")
    with open(propio, encoding="utf-8") as fh:
        return json.load(fh)


def puntos_cancion(x, perfil, energia_momento):
    """Los 8 criterios de encaje musical (máximo 100). Derechos y duración no suman: se avisan aparte."""
    pts = {}
    # Emoción, carácter y energía: mitad lo anotado, mitad lo que oyó la IA (oir_musica.py).
    # Cuando el creador la escucha y la confirma ("confirmada": true), cuenta solo lo anotado.
    oido = None if x.get("confirmada") else x.get("oido")
    def mezcla(campo, tipo, max_pts):
        mano = max(_parecido(v, perfil[campo], tipo, max_pts) for v in [x.get(campo)] + x.get("otras_" + campo, []))  # una canción puede tener más de una emoción o carácter
        if not oido:
            return mano
        ia = max(_parecido(n, perfil[campo], tipo, max_pts) for n, _ in oido[campo][:1])
        return (mano + ia) / 2
    pts["Emoción"] = mezcla("emocion", "emocion", 20)
    ene = x.get("energia_manual", x.get("energia", 3))
    if oido:
        ene = (ene + oido["energia"]) / 2
    pts["Energía"] = max(0, 15 - 5 * abs(ene - energia_momento))
    lo, hi = perfil["bpm"]
    bpm = x.get("bpm") or 0
    # el BPM medido a veces sale al doble o a la mitad: se toma la lectura más cercana al rango
    cerca = min((b for b in (bpm, bpm * 2, bpm / 2) if b), key=lambda b: 0 if lo <= b <= hi else min(abs(b - lo), abs(b - hi)), default=0)
    pts["Pulso"] = 10 if lo <= cerca <= hi else 5 if lo * 0.85 <= cerca <= hi * 1.15 else 0
    pts["Carácter"] = mezcla("caracter", "caracter", 15)
    ins = x.get("instrumentos", [])
    pts["Timbre"] = 10 if ins and ins[0] in perfil["timbre"] else 5 if set(ins) & set(perfil["timbre"]) else 0
    pts["Arco"] = _parecido(x.get("arco"), perfil["arco"], "arco", 10)
    medios = x.get("medios")
    pts["Voz"] = (0 if x.get("letra") else 5) + (0 if x.get("melodia_solista") else 5) + (
        5 if medios is not None and medios < 0.15 else 2.5 if medios is not None and medios < 0.25 else 0)
    tiene = bool(x.get("golpes_s"))
    pts["Golpes"] = 5 if tiene == perfil["golpes"] else 0
    return pts


def elegir(escena, energia=None, n=5):
    """La canción que mejor encaja con un momento del reel, con su desglose de puntos (máximo 100).
    Veto: si la emoción no es la misma ni vecina (0 pts), no puede ganar sume lo que sume."""
    perfil = perfiles()["escenas"][escena]
    energia = energia or perfil["energia"]
    filas = []
    for x in catalogo()["canciones"]:
        p = puntos_cancion(x, perfil, energia)
        filas.append((p["Emoción"] > 0, sum(p.values()), p, x))
    filas.sort(key=lambda f: (f[0], f[1]), reverse=True)
    print(f"\nMomento: {escena} {NOMBRES[escena]} · pide emoción {perfil['emocion']}, energía {energia}/5, "
          f"{perfil['bpm'][0]}–{perfil['bpm'][1]} BPM, carácter {perfil['caracter']}, arco {perfil['arco']}")
    crit = ["Emoción", "Energía", "Pulso", "Carácter", "Timbre", "Arco", "Voz", "Golpes"]
    maximos = [20, 15, 10, 15, 10, 10, 15, 5]
    print("Total | " + " | ".join(f"{c} ({m})" for c, m in zip(crit, maximos)) + " | Canción")
    for ok, t, p, x in filas[:n]:
        avisos = []
        o = x.get("oido")
        if o and not x.get("confirmada") and (o["emocion"][0][0] != x.get("emocion") or o["caracter"][0][0] != x.get("caracter")):
            avisos.append(f"la IA oyó {o['emocion'][0][0]}/{o['caracter'][0][0]}, yo anoté {x.get('emocion')}/{x.get('caracter')}")
        if not ok:
            avisos.append("VETO: la emoción no cuadra")
        if x.get("content_id"):
            avisos.append("Content ID")
        if x.get("usado_en"):
            avisos.append(f"ya usada en {len(x['usado_en'])} reel(s)")
        print(f"{t:>5.0f} | " + " | ".join(f"{p[c]:g}" for c in crit) + f" | {os.path.basename(x['archivo'])}"
              + (f"  [{', '.join(avisos)}]" if avisos else ""))
    return filas


def remedir():
    c = catalogo()
    for x in c["canciones"]:
        m = medir(os.path.join(MUSICA, x["archivo"]))
        for k in ("duracion_s", "lufs", "ganancia_db", "bpm", "energia", "arco", "golpes_s", "medios"):
            x[k] = m[k]
        print(f"{os.path.basename(x['archivo'])[:40]:40} energía {m['energia']} · {m['bpm']} BPM · {m['arco']} · medios {m['medios']}")
    guardar_catalogo(c)


def prueba():
    aciertos = 0
    canciones = catalogo()["canciones"]
    for x in canciones:
        m = medir(os.path.join(MUSICA, x["archivo"]))
        top, claro, p = sugerir(m, x.get("etiquetas_pixabay", ""), os.path.basename(x["archivo"]))
        ok = bool(top) and top[0] == x["escena"]
        aciertos += ok
        print(f"{'OK ' if ok else 'MAL'} {os.path.basename(x['archivo'])}: esperaba {x['escena']}, sugirió {top} "
              f"(energía {m['energia']}, {m['bpm']} BPM, {m['arco']}, brillo {m['brillo_hz']})")
    print(f"\n{aciertos}/{len(canciones)} acomodadas igual que tú.")


def main():
    sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivos", nargs="*", help="mp3 a clasificar (por defecto, todo musica/entrada/)")
    ap.add_argument("--etiquetas", default="", help="título, ánimo y género de Pixabay, separados por comas")
    ap.add_argument("--escena", help="escena decidida por el creador (ej. 2.1); se salta la sugerencia")
    ap.add_argument("--otras", default="", help="otras escenas donde sirve, ej. '3.3,7.1'")
    ap.add_argument("--aplicar", action="store_true", help="mover a la carpeta de su escena y anotar en el catálogo")
    ap.add_argument("--prueba", action="store_true", help="comparar contra las canciones ya clasificadas")
    ap.add_argument("--elegir", metavar="ESCENA", help="qué canción va en un momento del reel (ej. 4.1), con sus puntos (máx. 100)")
    ap.add_argument("--energia", type=int, help="energía que pide el momento, 1–5 (si no, la del perfil de la escena)")
    ap.add_argument("--remedir", action="store_true", help="vuelve a medir el audio de todo el catálogo (no toca lo anotado a mano)")
    ap.add_argument("--ficha", default="{}", help="JSON extra para la ficha: titulo, autor, fuente, content_id, ia")
    a = ap.parse_args()
    if a.prueba:
        return prueba()
    if a.elegir:
        return elegir(a.elegir, a.energia)
    if a.remedir:
        return remedir()
    os.makedirs(os.path.join(MUSICA, "entrada"), exist_ok=True)
    catalogo()  # crea musica/catalogo.json vacío si no existe
    archivos = a.archivos or [os.path.join(MUSICA, "entrada", f) for f in sorted(os.listdir(os.path.join(MUSICA, "entrada")))
                              if f.lower().endswith((".mp3", ".wav", ".m4a"))]
    if not archivos:
        print("No hay canciones en musica/entrada/.")
    otras = [x.strip() for x in a.otras.split(",") if x.strip()]
    for ruta in archivos:
        m = medir(ruta)
        if a.escena:
            if a.escena not in ESCENAS:
                sys.exit(f"Escena desconocida: {a.escena}")
            top, claro, p = [a.escena], True, {a.escena: 99}
        else:
            top, claro, p = sugerir(m, a.etiquetas, os.path.basename(ruta))
        informe(os.path.basename(ruta), m, top, claro, p)
        if a.aplicar and claro and top:
            print("  Guardada en", aplicar(ruta, top[0], m, a.etiquetas, otras, json.loads(a.ficha)))
        elif a.aplicar:
            print("  No la moví: falta que el creador elija la escena (--escena).")


if __name__ == "__main__":
    main()
