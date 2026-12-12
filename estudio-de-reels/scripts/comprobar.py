#!/usr/bin/env python3
"""Revisa qué tienes instalado y qué falta para usar la skill. No instala nada.

  python <skill>/scripts/comprobar.py

Imprime una tabla: qué es · para qué sirve · ¿está? · cómo instalarlo.
Código de salida 1 si falta algo obligatorio (ffmpeg, numpy, Pillow, faster-whisper).
"""
import importlib.metadata as md
import os
import shutil
import subprocess
import sys

WIN, MAC = "winget/pip", "brew/pip"


def version(paquete):
    try:
        return md.version(paquete)
    except md.PackageNotFoundError:
        return None


def pip(p):
    return f"pip install {p}"


def cuda():
    try:
        import torch
        return torch.cuda.is_available(), "torch ve la GPU" if torch.cuda.is_available() else "torch sin CUDA"
    except ImportError:
        pass
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return True, r.stdout.strip().splitlines()[0][:40]
    return False, "no detectada"


def clap_en_cache():
    base = os.environ.get("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface")
    if os.environ.get("HF_HUB_CACHE"):
        base = os.path.dirname(os.environ["HF_HUB_CACHE"])
    carpeta = os.path.join(base, "hub", "models--laion--larger_clap_music_and_speech")
    return os.path.isdir(os.path.join(carpeta, "snapshots")) and bool(os.listdir(os.path.join(carpeta, "snapshots")))


def filas():
    f = []  # (qué, para qué, ok, detalle, cómo instalar, obligatorio)
    for exe in ("ffmpeg", "ffprobe"):
        ruta = shutil.which(exe)
        f.append((exe, "cortar, unir y exportar video/audio", bool(ruta), "en el PATH" if ruta else "no está en el PATH",
                  "Windows: winget install Gyan.FFmpeg · macOS: brew install ffmpeg", True))
    v = sys.version_info
    f.append(("Python >= 3.10", "correr los scripts", v >= (3, 10), f"{v.major}.{v.minor}.{v.micro}",
              "Windows: winget install Python.Python.3.12 · macOS: brew install python", True))
    for nombre, para in (("numpy", "medir audio y música"), ("Pillow", "dibujar imágenes de apoyo"),
                         ("faster-whisper", "transcribir lo que dices (subtítulos)")):
        ver = version(nombre)
        f.append((nombre, para, bool(ver), ver or "no instalado", pip(nombre), True))
    tv = version("torch")
    f.append(("torch", "base de la IA que escucha la música (opcional)", bool(tv), tv or "no instalado",
              pip("torch") + "  (Windows y macOS)", False))
    trv = version("transformers")
    ok4 = bool(trv) and trv.startswith("4.")
    det = (trv or "no instalado") + ("" if not trv or ok4 else "  <- la versión 5 NO sirve con CLAP")
    f.append(("transformers 4.x", "modelo CLAP que escucha la música (opcional)", ok4, det,
              'pip install "transformers>=4.45,<5"', False))
    tsv = version("truststore")
    f.append(("truststore", "descargar modelos en redes con certificados corporativos (opcional)", bool(tsv),
              tsv or "no instalado", pip("truststore"), False))
    ok, det = cuda()
    f.append(("GPU CUDA", "transcribir y escuchar música más rápido (opcional)", ok, det,
              "Windows: driver NVIDIA + pip install torch (build CUDA) · macOS: no aplica, usa CPU", False))
    f.append(("Modelo CLAP descargado", "evitar la descarga (~1.5 GB) la primera vez que la IA escucha", clap_en_cache(),
              "en la caché de Hugging Face" if clap_en_cache() else "aún no (se baja solo al usar oir_musica.py)",
              "python <skill>/scripts/oir_musica.py una_cancion.mp3", False))
    return f


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    f = filas()
    ancho = [max(len(x[i]) for x in f) for i in (0, 1)]
    print(f"{'Qué es':<{ancho[0]}} | {'Para qué sirve':<{ancho[1]}} | ¿Está? | Cómo instalarlo")
    print("-" * (ancho[0] + ancho[1] + 40))
    faltan = []
    for qué, para, ok, det, como, obl in f:
        marca = "SÍ" if ok else ("NO" if obl else "no")
        print(f"{qué:<{ancho[0]}} | {para:<{ancho[1]}} | {marca:<5}  | {det} · instalar: {como}")
        if not ok and obl:
            faltan.append(qué)
    print()
    if faltan:
        print("Falta lo obligatorio:", ", ".join(faltan))
        print("Python: pip install -r requirements.txt   ·   IA de música: pip install -r requirements-musica-ia.txt")
        sys.exit(1)
    print("Todo lo obligatorio está. Lo opcional solo hace falta para la música con IA.")


if __name__ == "__main__":
    main()
