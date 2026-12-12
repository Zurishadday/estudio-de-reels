# Edición

Corre todo desde la carpeta del estudio. Crea el reel con `python $SKILL/scripts/nuevo_reel.py "tema"`: hace `proyectos/AAAA-MM-DD_tema/` con `crudo/`, `assets/`, `salida/`, `guion.md` y `publicacion.md`. Lee de `crudo/` y escribe en `salida/`.

## 1. Revisar la toma
`python $SKILL/scripts/editar.py info crudo/toma.mp4`: orientación, duración y audio. Si viene de WhatsApp (≈480×850), pide la original. Si el audio tiene eco, ruido o golpes, avísale y explícale cómo evitarlo la próxima vez.

## 2. Preparar
- Unir bloques: `editar.py unir salida/01_unido.mp4 crudo/b1.mp4 crudo/b2.mp4`.
- Vertical 1080×1920 y voz a −14 LUFS: `editar.py vertical crudo/toma.mp4 salida/02_vertical.mp4` (`--modo fondo` si viene horizontal; `--limpiar` si hay ruido).
- **Recortar** lo que no debe verse (las piernas, un fondo desordenado): `crop` y luego escalar a 1080×1920 con lanczos.
- **Golpes del micrófono:** `highpass=f=100:poles=2` aplicado dos veces, y un `afade` corto donde se corta.
- **Toma improvisada:** elige los mejores segmentos y únelos con el filtro `concat`; pon un fundido de audio de unos 30 ms en cada corte. Cuida no cortar una palabra a la mitad: empieza el segmento antes de la palabra.

## 3. Cortar silencios y transcribir
- `editar.py silencios salida/02_vertical.mp4 salida/03_cortado.mp4` (si se come palabras: `--minimo 0.5` o `--umbral -40`).
- `python $SKILL/scripts/subtitulos.py transcribir salida/03_cortado.mp4 --modelo small` → `salida/03_cortado.palabras.json`. Los tiempos de todo lo que sigue salen de aquí.
- Si hay guion o texto de lo que dijo: `subtitulos.py guion salida/03_cortado.palabras.json texto.txt` toma la ortografía del texto y conserva los tiempos.
- **Whisper se equivoca:** nombres propios, términos técnicos, números y, al final de la toma, a veces inventa palabras («¡Gracias!»). Bórralas o corrígelas en el JSON (solo el campo `palabra`). Si un tiempo no cuadra, compáralo con la energía del audio o prueba el modelo `medium`.
- Sin GPU (o con el error `cublas64_12.dll`): corre Whisper en CPU.

## 4. Montaje visual
Copia `plantillas/plan_montaje.json` al reel y llena `eventos`: una entrada por cada IMAGEN o B-ROLL del guion, con `"cuando"` = la frase clave tal como quedó en la transcripción.
- Revisa sin renderizar: `python $SKILL/scripts/montaje.py plan_montaje.json --vista`. Atiende los avisos de «sin cambio visual».
- Renderiza: `montaje.py plan_montaje.json`. Hace zoom alternado, imágenes con fundido, B-roll encima (conserva la voz) y un efecto sutil en cada entrada. Los efectos extra (`"sfx"`, en un segundo exacto) se buscan en `sonidos/`.
- Imágenes de apoyo: `python $SKILL/scripts/imagenes.py <titulo|lista|comparar|dato|pasos|portada> ...` con los colores de `marca.json`. Ábrelas y revísalas antes de usarlas.

## 5. Subtítulos
`subtitulos.py quemar salida/04_montaje.mp4 salida/03_cortado.palabras.json salida/final_sfx.mp4`
- **Nunca sobre la cara.** Donde la cara ocupa toda la pantalla, los subtítulos bajan al pecho: marca esos ratos como `pantalla_completa` en `salida/<video>.eventos.json`. Con pantalla dividida (contenido arriba, cara abajo), van en la línea divisoria (`--posicion` entre 990 y 1115).
- 3 o 4 palabras por bloque, con la palabra que se dice resaltada en el color de acento de la marca. Entrega también el `.srt` (YouTube lo usa).

## 6. Revisión antes de entregar (no se salta)
- Saca 4 a 6 cuadros (`ffmpeg -ss <t> -i final.mp4 -frames:v 1 cuadro.png`) o una hoja de cuadros, y **míralos**: subtítulos fuera de la cara, textos completos, nada tapado por la interfaz y nada encimado.
- Revisa que no haya un tramo de más de ~5 s solo de cara.
- Volumen: voz y efectos alrededor de −14 LUFS.
- Resume en 3 a 5 viñetas qué hiciste y qué podría mejorar en la próxima grabación.
