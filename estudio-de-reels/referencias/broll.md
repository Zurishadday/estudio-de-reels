# B-roll

El B-roll es lo que se ve mientras el creador habla: el producto en uso, manos trabajando, la calle, alguien frustrado frente a la laptop. Evita que el reel sea solo una cara y **ilustra la frase que se está diciendo**.

## Reglas
- **Nuevo para cada reel.** Nunca reuses clips de otro reel: la audiencia lo nota y la cuenta se siente repetida.
- **Uno distinto por frase**, de 2.5 a 5 s. Pon un texto corto encima si ayuda («Mi amigo programador», «No entendía nada»).
- Que el clip muestre **lo que dice la frase**, no algo genérico del tema.
- Nunca más de ~5 s solo de cara: si no hay B-roll que sirva, pon un texto grande o una imagen de apoyo.

## Dónde conseguirlo
1. **Grabarlo**: manos, pantalla, objetos, el lugar. Es lo más auténtico; inclúyelo en la lista de tomas del guion.
2. **Pexels** (gratis, uso comercial, sin atribución obligatoria). Busca en inglés y en vertical. Se descarga directo con `https://www.pexels.com/download/video/<id>/`.
3. Pixabay también tiene videos; revisa la licencia igual que con la música.

## Prepararlo
Pásalo a 1080×1920, 30 fps y con un fotograma clave seguido (`-g 15`), para que entre en cualquier segundo sin saltos:
```
ffmpeg -i clip.mp4 -t 4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -r 30 -g 15 -an -c:v libx264 -crf 20 assets/broll_<nombre>.mp4
```
Guárdalo en `assets/` del reel y anota de dónde salió (id de Pexels) en `publicacion.md`.
