"""La IA «escucha» cada canción con CLAP (laion/larger_clap_music_and_speech, local y gratis; el de solo música viene roto en Hugging Face: su parte de texto no está entrenada) y califica
emoción, carácter, instrumentos y energía comparando el audio con descripciones en texto.
Además mide si está en tono mayor o menor. No sobrescribe lo anotado a mano: guarda todo en `oido` de cada ficha.

Necesita:  pip install -r requirements-musica-ia.txt   (torch + transformers 4.x; transformers 5 no sirve con CLAP)

Se corre desde la carpeta del estudio (o con REELS_ESTUDIO apuntando a ella):
  python <skill>/scripts/oir_musica.py            # escucha el catálogo y lo guarda en musica/catalogo.json → oido
  python <skill>/scripts/oir_musica.py archivo.mp3  # solo muestra lo que oye de una canción
"""
import json, os, subprocess, sys
import numpy as np

import estudio

MUSICA = estudio.ruta("musica")
SR = 48000

# Descripciones en inglés: el modelo se entrenó en inglés.
EMOCION = {  # 31 emociones 
    "calma": "calm relaxed easygoing background music, soft and unobtrusive",
    "concentracion": "focused deep work music, steady hypnotic pulse, minimal repetitive electronic",
    "introspeccion": "reflective introspective music, thinking about your life and purpose on a road trip",
    "nostalgia": "nostalgic bittersweet music, remembering childhood and old times, wistful vintage warmth",
    "ternura": "tender gentle heartwarming music, lullaby-like, a loving family moment",
    "tristeza": "sad sorrowful slow music, grief and loneliness, heavy heart",
    "frustracion": "defeated discouraged music, hitting rock bottom, struggling and wanting to give up",
    "bienestar": "easygoing feel-good music, strolling through the city on a sunny day, smiling",
    "alegria": "happy cheerful bright upbeat music, clapping, festive joyful mood",
    "satisfaccion": "content satisfied music, job well done, leaning back, warm mellow groove",
    "alivio": "relieved music, tension releasing, exhaling after the storm, soft warm resolution",
    "esperanza": "hopeful uplifting music, a new beginning, sunrise, gentle optimism slowly rising",
    "curiosidad": "curious inquisitive music, investigating clues, light pizzicato, wondering what is going on",
    "complicidad": "sneaky gossipy playful music, whispering a juicy secret, tongue-in-cheek lounge suspense",
    "misterio": "mysterious eerie music, something is off, unanswered question, dark subtle ambience",
    "anticipacion": "anticipation build-up music, heist plan coming together, cool groove, something about to happen",
    "asombro": "wonder and awe music, magical sparkling reveal, mind-blowing discovery",
    "tension": "tense suspenseful thriller music, danger approaching, rising dread before the climax",
    "urgencia": "urgent racing against the clock music, fast ticking pulse, deadline pressure",
    "miedo": "scary horror music, fear and terror, creepy dissonant strings, nightmare",
    "enojo": "angry defiant aggressive music, outrage, distorted guitars, fed up, calling it out",
    "comica": "funny comedic lighthearted music, goofy quirky cartoon mood, silly bouncing tune",
    "travesura": "mischievous prankster music, tiptoeing troublemaker, cheeky sneaky staccato",
    "ironia": "ironic deadpan sarcastic music, overly polite elevator muzak, what could possibly go wrong",
    "verguenza": "awkward embarrassing cringe music, uncomfortable silence, sparse clumsy notes, comic fail",
    "caos": "chaotic frantic comedy chase music, everything out of control, fast wild circus",
    "euforia": "euphoric ecstatic celebration music, dancing in the street, pure victory joy",
    "poder": "confident swagger badass music, sunglasses on, cool unstoppable boss attitude",
    "determinacion": "determined driven motivational music, training montage, hard work and grit toward a goal",
    "orgullo": "proud triumphant accomplished music, look how far I have come, noble warm fanfare",
    "epica": "epic cinematic inspirational music, soaring orchestra, you can do it too, heroic rise",
}
CARACTER = {
    "jugueton": "playful mischievous music", "ligero": "light breezy carefree music", "torpe": "clumsy goofy bumbling music",
    "magico": "magical whimsical fairy tale music", "intimo": "intimate soft solo music", "calido": "warm cozy music",
    "tierno": "tender delicate music", "relajado": "laid back chill music", "cool": "cool stylish music with attitude",
    "festivo": "festive party music", "futurista": "futuristic electronic technology music", "agresivo": "aggressive hard music",
    "solemne": "solemn serious music", "epico": "epic cinematic orchestral music", "misterioso": "mysterious music",
    "oscuro": "dark ominous music", "seco": "sparse minimal deadpan music", "neutro": "neutral corporate background music",
    "urgente": "urgent driving fast-paced music", "caotico": "chaotic frantic crazy music",
    "hipnotico": "hypnotic steady repetitive music",
}
INSTRUMENTO = {
    "piano": "piano", "guitarra": "acoustic guitar", "guitarra electrica": "distorted electric guitar", "ukulele": "ukulele",
    "bateria": "drum kit", "bajo": "bass guitar", "pizzicato": "pizzicato strings", "mallets": "xylophone and marimba",
    "cuerdas": "orchestral string section", "pads": "ambient synth pads", "synth": "synthesizer", "percusion": "cinematic percussion and timpani",
    "acordeon": "accordion", "maderas": "clarinet and bassoon", "metales": "brass section, trumpets", "campanas": "bells and glockenspiel",
    "palmas": "hand claps",
}
ENERGIA = ("very soft quiet low energy music", "very loud intense high energy music")

_modelo = None


def modelo():
    global _modelo
    if _modelo is None:
        try:
            import truststore; truststore.inject_into_ssl()
        except ImportError:
            pass
        try:
            import torch
            from transformers import ClapModel, ClapProcessor
        except ImportError as e:
            sys.exit(f"Falta una librería para que la IA escuche ({e.name}). Instala con:\n"
                     "  pip install -r requirements-musica-ia.txt\n"
                     "(o: pip install torch \"transformers>=4.45,<5\" truststore)")
        if not transformers_4():
            sys.exit("transformers 5 no sirve con CLAP. Instala la 4.x:  pip install \"transformers>=4.45,<5\"")
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        m = ClapModel.from_pretrained("laion/larger_clap_music_and_speech").to(dev).eval()
        _modelo = (m, ClapProcessor.from_pretrained("laion/larger_clap_music_and_speech"), dev)
    return _modelo


def cargar(ruta, sr=SR):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32)


def transformers_4():
    import transformers
    return transformers.__version__.startswith("4.")


def _embeds(y, frases):
    """Un solo paso por el modelo: audio (5 ventanas de 10 s repartidas por la canción) y frases.
    Se usan audio_embeds y text_embeds del modelo completo: ya vienen proyectados al mismo espacio y normalizados."""
    import torch
    m, p, dev = modelo()
    n = 10 * SR
    inicios = np.linspace(0, max(0, len(y) - n), 5).astype(int)
    trozos = [y[i:i + n] for i in inicios]
    clave = "audios" if transformers_4() else "audio"  # transformers 4.x lo llama audios; 5.x, audio
    ent = p(text=list(frases), **{clave: trozos}, sampling_rate=SR, return_tensors="pt", padding=True).to(dev)
    with torch.no_grad():
        out = m(**ent)
    a = torch.nn.functional.normalize(out.audio_embeds.mean(0, keepdim=True), dim=-1)
    return a, out.text_embeds


def modo(y, sr=SR):
    """Mayor o menor con perfiles de Krumhansl sobre el croma (qué notas suenan más)."""
    y = y[:: sr // 12000]; sr = 12000
    n = 4096
    marcos = np.lib.stride_tricks.sliding_window_view(y, n)[::2048] * np.hanning(n)
    esp = np.abs(np.fft.rfft(marcos, axis=1)).mean(0)
    f = np.fft.rfftfreq(n, 1 / sr)
    ok = (f > 60) & (f < 2000)
    nota = np.round(12 * np.log2(f[ok] / 440)).astype(int) % 12
    croma = np.bincount(nota, esp[ok], 12)
    may = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    men = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    cor = lambda perfil: max(np.corrcoef(croma, np.roll(perfil, k))[0, 1] for k in range(12))
    a, b = cor(may), cor(men)
    return ("mayor" if a > b else "menor"), round(float(abs(a - b)), 3)


def oir(ruta):
    y = cargar(ruta)
    tablas = (("emocion", EMOCION), ("caracter", CARACTER), ("instrumentos", INSTRUMENTO))
    frases = [f for _, t in tablas for f in t.values()] + list(ENERGIA)
    a, t = _embeds(y, frases)
    sim = (a @ t.T)[0].cpu().numpy()
    res, k = {}, 0
    for nombre, tabla in tablas:
        s = sim[k:k + len(tabla)]; k += len(tabla)
        orden = np.argsort(-s)
        res[nombre] = [[list(tabla)[i], round(float(s[i]), 3)] for i in orden[:3]]
    res["energia_bruta"] = round(float(sim[k + 1] - sim[k]), 3)
    res["modo"], res["modo_seguridad"] = modo(y)
    return res


def escala_energia(brutas):
    """Pasa la energía bruta a 1–5 por quintiles dentro de la biblioteca."""
    cortes = np.quantile(list(brutas.values()), [0.2, 0.4, 0.6, 0.8])
    return {k: int(np.searchsorted(cortes, v) + 1) for k, v in brutas.items()}


def main():
    if len(sys.argv) > 1:
        print(json.dumps(oir(sys.argv[1]), ensure_ascii=False, indent=1)); return
    ruta = os.path.join(MUSICA, "catalogo.json")
    if not os.path.exists(ruta):
        sys.exit(f"No hay catálogo en {ruta}. Corre antes preparar_estudio.py y clasificar_musica.py.")
    cat = json.load(open(ruta, encoding="utf-8"))
    if not cat["canciones"]:
        sys.exit("El catálogo está vacío. Clasifica canciones con clasificar_musica.py --aplicar y vuelve a correr esto.")
    for x in cat["canciones"]:
        x["oido"] = oir(os.path.join(MUSICA, x["archivo"]))
        print(f"{os.path.basename(x['archivo'])[:40]:40} {x['oido']['emocion'][0][0]:11} {x['oido']['caracter'][0][0]:11} {x['oido']['modo']}")
    ene = escala_energia({x["archivo"]: x["oido"]["energia_bruta"] for x in cat["canciones"]})
    for x in cat["canciones"]:
        x["oido"]["energia"] = ene[x["archivo"]]
    json.dump(cat, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
