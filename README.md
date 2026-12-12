# Estudio de reels

Una *skill* que convierte a tu asistente de IA en el productor y editor de tus videos cortos, del tipo que sean (enseñar, vender, anuncios, humor, marca personal, vlogs, producto…), para TikTok, Instagram Reels y YouTube Shorts: de la grabación al video listo para publicar, con subtítulos, B-roll, música elegida por emoción, golpes de sonido en las palabras clave y portada.

Está escrita en el formato abierto **Agent Skills** (un `SKILL.md` con sus referencias y scripts), así que no depende de un solo asistente.

## Qué hace
- **Monta tu estudio:** revisa qué tienes instalado, te explica qué falta y para qué sirve, y define contigo tu marca (colores, fuentes, logo, tono, reglas).
- **Te dice qué repertorio conseguir** (música por escena, golpes, efectos y B-roll propio), para qué sirve cada cosa y cuánto pesa, y lleva la cuenta de lo que falta.
- **Arma tu biblioteca de música** clasificada en 30 escenas de cine y 31 emociones. Una IA (CLAP) escucha cada canción, y tú confirmas lo dudoso.
- **Escribe guiones** con ganchos que funcionan y la estructura de cada tipo de video (educativo, venta, anuncio, historia, humor, testimonio…).
- **Edita:** vertical, audio limpio, cortes de silencios, transcripción con Whisper, subtítulos que nunca tapan tu cara, B-roll e imágenes de apoyo.
- **Pone la música por escenas** con una tabla de puntos que te muestra por qué eligió cada canción, golpes justo en la palabra y portada sin cara al final.
- **Prepara la publicación:** caption fiel a lo que dijiste, hora local correcta y revisión de métricas a las 48 h.

## Instalarla
1. Copia la carpeta `estudio-de-reels/` a la carpeta de skills de tu asistente:
   - **Claude Code:** `~/.claude/skills/` (para todos tus proyectos) o `.claude/skills/` (para uno solo).
   - **Otros asistentes compatibles con Agent Skills:** su carpeta de skills (revisa su documentación).
   - **Si tu asistente no maneja skills:** dile «lee `estudio-de-reels/SKILL.md` y síguelo».
2. Crea una carpeta para tu estudio (por ejemplo, `Documentos/MiEstudio`), ábrela con tu asistente y pídele: **«monta mi estudio de reels»**. Él corre `comprobar.py`, te explica qué instalar y crea la estructura.

## Requisitos
- Python 3.10 o más nuevo y ffmpeg.
- `pip install -r estudio-de-reels/requirements.txt` (obligatorio).
- `pip install -r estudio-de-reels/requirements-musica-ia.txt` (opcional, para que la IA escuche la música; el modelo pesa ≈ 1.5 GB).

## Dónde se descarga todo (gratis)
- **Música, golpes y efectos:** [Pixabay Music](https://pixabay.com/music/) y [Pixabay Sound Effects](https://pixabay.com/sound-effects/).
- **B-roll:** [Pexels](https://www.pexels.com/videos/) y [Pixabay Videos](https://pixabay.com/videos/).
- **Fuentes:** [Google Fonts](https://fonts.google.com).

No necesitas pagar suscripciones de música ni de video: la skill te dice qué buscar en cada sitio para cada momento.

## Licencias del contenido
Los scripts no traen música ni videos. La música y el B-roll los descargas tú de Pixabay y Pexels, que permiten usarlos en tus videos, pero **no redistribuir los archivos tal cual**. Por eso no van en este repositorio.

## Licencia
MIT: puedes usarla, copiarla y modificarla, incluso con fines comerciales, siempre que conserves el aviso de autoría (`LICENSE`).
