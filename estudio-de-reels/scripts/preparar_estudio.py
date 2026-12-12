#!/usr/bin/env python3
"""Crea la estructura del «estudio» (tu carpeta de trabajo de reels).

Uso:
  python <skill>/scripts/preparar_estudio.py            # en la carpeta actual
  python <skill>/scripts/preparar_estudio.py ruta/al/estudio

Nunca sobrescribe lo que ya existe (marca.json, perfiles.json, catalogo.json).
"""
import json
import os
import shutil
import sys

import estudio
from clasificar_musica import ESCENAS

FAMILIAS_VACIAS = {"nota": "Catálogo de música del estudio: lo llena clasificar_musica.py --aplicar",
                   "canciones": [], "golpes": []}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    destino = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
    os.makedirs(destino, exist_ok=True)
    os.environ["REELS_ESTUDIO"] = destino
    creado, existente = [], []

    def carpeta(*partes):
        r = os.path.join(destino, *partes)
        (existente if os.path.isdir(r) else creado).append(os.path.relpath(r, destino))
        os.makedirs(r, exist_ok=True)

    def archivo(rel, copiar_de=None, contenido=None):
        r = os.path.join(destino, rel)
        if os.path.exists(r):
            existente.append(rel)
            return
        os.makedirs(os.path.dirname(r), exist_ok=True)
        if copiar_de:
            shutil.copy(copiar_de, r)
        else:
            with open(r, "w", encoding="utf-8") as fh:
                json.dump(contenido, fh, ensure_ascii=False, indent=1)
        creado.append(rel)

    archivo("marca.json", copiar_de=estudio.plantilla("marca.json"))
    for c in ("fuentes", "sonidos", "proyectos", "broll"):
        carpeta(c)
    carpeta("musica", "entrada")
    for ruta in ESCENAS.values():  # camas/<familia>/<escena> y golpes/B-x_nombre
        carpeta("musica", *ruta.split("/"))
    archivo("musica/perfiles.json", copiar_de=estudio.plantilla("perfiles.json"))
    archivo("musica/catalogo.json", contenido=FAMILIAS_VACIAS)

    print(f"Estudio en: {destino}")
    print(f"  creado: {len(creado)} elementos · ya existían: {len(existente)}")
    if destino != os.path.abspath(os.getcwd()):
        print(f"  Para usarlo desde cualquier carpeta:  REELS_ESTUDIO={destino}")
    print("\nQué falta llenar:")
    print("  1. marca.json: nombre, usuario, colores, fuentes, tono de voz, público, reglas y cta (trae valores de ejemplo).")
    print("  2. fuentes/: pon un .ttf grueso (ej. de Google Fonts) para subtítulos e imágenes; si no, se usa Arial.")
    print("  3. El repertorio: música por escena, golpes, efectos (sonidos/) y B-roll propio (broll/).")
    print("     Para ver qué falta:  python <skill>/scripts/repertorio.py  (qué buscar: referencias/repertorio.md)")
    print("  Para revisar que tengas todo instalado:  python <skill>/scripts/comprobar.py")


if __name__ == "__main__":
    main()
