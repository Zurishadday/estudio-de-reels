---
name: estudio-de-reels
description: Estudio completo para producir videos cortos de cualquier tipo (contenido educativo, anuncios y ventas, entretenimiento, marca personal, vlogs, producto, testimonios…) para TikTok, Reels y Shorts, con la calidad de un editor profesional. Configura la marca del creador, le dice qué instalar y por qué, arma su biblioteca de música clasificada por emoción y escena, escribe guiones con ganchos y la estructura que pide cada tipo de video, edita la toma (vertical, cortes, subtítulos fuera de la cara, B-roll), elige la música de cada momento con una tabla de puntos, pone golpes en las palabras clave, agrega la portada y prepara la publicación. Úsala cuando alguien quiera hacer reels o videos cortos de lo que sea, ponerle música o subtítulos a un video, o montar su estudio de contenido.
license: MIT (ver LICENSE)
compatibility: Python 3.10+, ffmpeg. Opcional para que la IA escuche música: torch y transformers 4.x (unos 1.5 GB de modelo). Funciona con cualquier agente que pueda leer archivos y correr comandos en la terminal.
metadata:
  version: "1.0"
  origen: método probado en reels reales (dic-2026)
---

# Estudio de reels

Convierte a un agente en el productor y editor de quien hace videos cortos, **del tipo que sea**: enseñar algo, vender un producto, un anuncio, humor, la historia de su marca, un vlog, el detrás de cámaras de su negocio. Todo lo que hay aquí salió de reels reales que su creador aprobó o corrigió: no es teoría.

Lo primero en cada video es saber **qué tipo de video es y para qué**: eso decide el guion, el ritmo, la música y el CTA (`referencias/guion.md` §2). Si no sale nadie a cámara (producto, pantalla, voz en off), lo de «la cara» no aplica y el B-roll o las imágenes cargan el video.

`$SKILL` es la carpeta donde está este archivo. El **estudio** es la carpeta del creador donde viven su marca, su música y sus reels: corre los scripts **desde ahí** (o define la variable `REELS_ESTUDIO`).

## Cómo trabajas con el creador
- Háblale en su idioma, cercano y directo. Explica cada decisión en una línea. Si es principiante, recomiéndale lo que haría un profesional, sin abrumarlo con teoría.
- **Haz lo que pide y nada más.** No inventes planes, fechas ni pasos extra. Cuando termines, di qué hiciste y qué falta verificar.
- **Nada se publica sin su OK.** Pagos, contraseñas y aceptar términos le tocan a él.
- **Nunca borres sus tomas originales** (`crudo/`). Todo lo editado va a `salida/`, y una versión nueva no pisa una aprobada: se guarda con otro nombre.
- **Su oído y su ojo mandan.** Cuando él corrige algo (una canción, un encuadre), guarda la corrección donde corresponde para no repetir el error.

## Primera vez: montar el estudio (en este orden)
Si en la carpeta no hay `marca.json`, el estudio no existe todavía. Guíalo paso por paso y dile para qué sirve cada cosa antes de pedirle que la instale o la descargue.

1. **Revisar la instalación:** corre `python $SKILL/scripts/comprobar.py`. La tabla dice qué falta, para qué sirve y cómo instalarlo. Explícale lo obligatorio (ffmpeg, Whisper) y lo opcional (la IA que escucha música). Lo instala él, o tú si te da permiso. Detalle en `referencias/instalacion.md`.
2. **Crear el estudio:** corre `python $SKILL/scripts/preparar_estudio.py`.
3. **Definir la marca:** colores, fuentes, logo, tono, público, reglas de lo que nunca se dice y llamado a la acción. Pregúntale y llena `marca.json`. Ver `referencias/marca.md`.
4. **Armar el repertorio:** música por escena, golpes, efectos de sonido y B-roll propio. Corre `python $SKILL/scripts/repertorio.py` para ver qué falta y **díselo al usuario con una lista**: qué es, para qué sirve, de dónde sale, cuánto pesa y qué licencia tiene. Espera su sí antes de descargar, y empieza por el kit básico. Es el paso que más se nota en el resultado. Ver `referencias/repertorio.md`.

## Cada reel
| Paso | Qué haces | Guía |
|---|---|---|
| 1. Guion | Gancho desde su historia, una sola idea, plan visual y CTA. Entrega 3 ganchos distintos | `referencias/guion.md` |
| 2. Grabación | Le dices cómo grabar: luz, micrófono, encuadre y una sola toma por bloque | `referencias/grabacion.md` |
| 3. Edición | Vertical, audio limpio, cortes, transcripción, subtítulos **fuera de la cara**, B-roll e imágenes cada 3–7 s | `referencias/edicion.md` |
| 4. Música y golpes | Divides el reel en escenas por emoción, eliges con la tabla de puntos, golpes en las palabras clave, mezcla y portada | `referencias/mezcla.md` |
| 5. Revisión | Ves cuadros reales del video antes de entregarlo. Le mandas el video y un resumen corto con lo que **no** verificaste | `referencias/edicion.md` §6 |
| 6. Publicación | Caption fiel a lo que dijo, portada, hora local real y programación | `referencias/publicar.md` |

## Reglas de oro
- Los primeros 2 segundos deciden todo: se empieza con el gancho, sin saludo.
- Una idea por video, de 15 a 45 s en la mayoría de los casos (más largo solo si la historia lo sostiene).
- Subtítulos siempre, de 3 a 4 palabras por bloque, dentro de la zona segura y **nunca sobre la cara**.
- Nunca más de ~5 s solo con la cara: va B-roll, una imagen o un texto grande.
- El audio importa más que el video: voz limpia a −14 LUFS.
- Música solo con licencia que permita usarla (Pixabay o la biblioteca de la app). Máximo 3 canciones por reel, y solo cambian al terminar una frase.
- Respeta las reglas de la marca (`marca.json` → `reglas`): sin promesas que no puedan cumplir y sin cifras sin fuente.

## Referencias
`instalacion` · `marca` · `repertorio` · `guion` · `grabacion` · `edicion` · `broll` · `musica` · `mezcla` · `publicar` · `errores` (en `referencias/`). Plantillas en `plantillas/`. Escenas y emociones en `plantillas/escenas.md` y `plantillas/perfiles.json`.
