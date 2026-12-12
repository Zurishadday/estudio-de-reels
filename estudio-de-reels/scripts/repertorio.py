"""Cuánto repertorio tiene el estudio y qué falta conseguir: música por escena, golpes, efectos y B-roll propio.

Uso (desde la carpeta del estudio):
  python <skill>/scripts/repertorio.py

Solo cuenta lo que hay; no descarga nada. Qué buscar y dónde está en referencias/repertorio.md.
"""
import json
import os

import estudio
from clasificar_musica import ESCENAS

# Kit básico: las escenas que más se usan en casi cualquier tipo de video.
KIT_BASICO = ["1.3", "2.1", "2.4", "3.1", "4.1", "6.1", "6.5", "7.3"]
# Efecto → para qué sirve. Se busca un archivo en sonidos/ cuyo nombre contenga la clave.
EFECTOS = {
    "whoosh": "transición (se genera solo)", "pop": "aparece un texto (se genera solo)",
    "clic": "botón, selección", "teclado": "escribir, trabajar en la compu", "correcto": "acierto, «así sí»",
    "error": "fallo, «así no»", "logro": "meta cumplida", "revelar": "abrir, descubrir algo",
    "choque": "golpe cómico, algo sale mal", "glitch": "tecnología, falla", "pagina": "cambio de tema",
    "reloj": "tiempo, urgencia", "frenazo": "«espera, ¿qué?»", "notificacion": "llega un mensaje o una venta",
}
VIDEO = (".mp4", ".mov", ".m4v", ".webm")


def main():
    cat_ruta = estudio.ruta("musica", "catalogo.json")
    cat = json.load(open(cat_ruta, encoding="utf-8")) if os.path.exists(cat_ruta) else {}
    canciones = [c["archivo"] for c in cat.get("canciones", [])]
    golpes = [g.get("momento") for g in cat.get("golpes", [])]

    print("MÚSICA (1 o 2 canciones por escena)       * = kit básico")
    camas = {k: v for k, v in ESCENAS.items() if not k.startswith("B")}
    faltan_kit, con_musica = [], 0
    for clave, ruta in camas.items():
        n = sum(a.startswith(ruta + "/") for a in canciones)
        con_musica += n > 0
        marca = "*" if clave in KIT_BASICO else " "
        if clave in KIT_BASICO and not n:
            faltan_kit.append(clave)
        print(f"  {marca} {clave:4} {ruta.split('/')[-1][4:]:28} {'✔ ' + str(n) if n else '—'}")
    print(f"  {con_musica}/{len(camas)} escenas con música · kit básico: {len(KIT_BASICO) - len(faltan_kit)}/{len(KIT_BASICO)}")

    print("\nGOLPES (2 por tipo)")
    for clave in ("B.1", "B.2", "B.3", "B.4", "B.5"):
        n = golpes.count(clave)
        print(f"    {clave}  {ESCENAS[clave].split('/')[-1][4:]:28} {n}/2 {'✔' if n >= 2 else ''}")

    print("\nEFECTOS (sonidos/)")
    carpeta = estudio.ruta("sonidos")
    hay = [f.lower() for _, _, fs in os.walk(carpeta) for f in fs] if os.path.isdir(carpeta) else []
    tienen = 0
    for clave, uso in EFECTOS.items():
        ok = any(clave in f for f in hay)
        tienen += ok
        print(f"    {clave:13} {uso:36} {'✔' if ok else '—'}")
    print(f"  {tienen}/{len(EFECTOS)}")

    carpeta = estudio.ruta("broll")
    n = sum(f.lower().endswith(VIDEO) for _, _, fs in os.walk(carpeta) for f in fs) if os.path.isdir(carpeta) else 0
    print(f"\nB-ROLL PROPIO (broll/): {n} clips (meta: 10 tomas tuyas; el de stock se busca nuevo en cada video)")

    if faltan_kit:
        print(f"\nSiguiente paso: música para las escenas {', '.join(faltan_kit)} del kit básico.")


if __name__ == "__main__":
    main()
