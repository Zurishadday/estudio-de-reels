# La biblioteca de música

La música cambia muchísimo el resultado. En lugar de una sola canción de fondo, el estudio tiene una **biblioteca clasificada como en el cine**: 30 escenas de música de fondo y 5 tipos de golpes (`plantillas/escenas.md`), y cada canción tiene una ficha con su emoción. Así, para cada momento del reel se elige la canción que mejor encaja (`mezcla.md`).

## 1. Armarla la primera vez
Explícale al creador por qué conviene, cuánto pesa (≈ 150 MB para unas 30 canciones) y de dónde sale. Luego:
1. Por cada escena, busca en **Pixabay Music** con las palabras de `escenas.md` y escoge 1 o 2 canciones. En la página de cada canción vienen tres datos; prefiere:
   - **Sin Content ID** (`"hasYoutubeContentId": false`): con Content ID, YouTube puede reclamar el video y el reclamo se disputa con la licencia de Pixabay. En TikTok no pasa nada.
   - **No hecha con IA** (`"isAiGenerated": false`).
   - **De 40 s o más** (`"duration"`).
2. Descárgala con el botón normal **«Free download»** de la página. No falsifiques encabezados ni saltes protecciones: Pixabay bloquea las descargas automáticas a propósito.
3. Para los **golpes**, busca en la sección de efectos de sonido de Pixabay: 2 por tipo, de 4 s o menos. Prepara cada uno con `python $SKILL/scripts/golpes.py <archivo> --tipo B.1 --titulo "…" --fuente <url>`: lo recorta, mide en qué instante pega (`pico_s`) y le hace su ficha.

## 2. Clasificar cada canción
```
python $SKILL/scripts/clasificar_musica.py musica/entrada/<archivo>.mp3 --etiquetas "genre: … | mood: …" --ficha '{"titulo": "…", "autor": "…", "fuente": "<url>", "content_id": false, "ia": false}' --aplicar
```
- Mide del audio el volumen, el ritmo (BPM), si crece o tiene golpes, y cuánto deja libres las frecuencias de la voz. Con las etiquetas de Pixabay y el título sugiere la escena. Si no es claro, muestra 2 o 3 opciones: elige con `--escena X`.
- Después anota a mano en la ficha (`musica/catalogo.json`): `emocion` (una de las 31), `otras_emocion`, `caracter`, `instrumentos` (el principal primero), `melodia_solista`, `letra` y `energia_manual` (1–5). La energía que mide el audio es aproximada; la anotada manda.

## 3. Que una IA la escuche (opcional, recomendado)
`python $SKILL/scripts/oir_musica.py` escucha cada canción con el modelo CLAP: 5 trozos de 10 s comparados con descripciones en texto de cada emoción, carácter e instrumento. Además mide si el tono es mayor o menor. Lo guarda en `oido` de cada ficha, sin tocar lo anotado.
- Al elegir canción, emoción, carácter y energía valen **mitad lo anotado y mitad lo que oyó la IA**. Si no coinciden, la tabla lo avisa al lado de la canción.
- En la prueba original reconoció la emoción del creador, o una vecina, en 11 de 12 canciones. Lo que menos le sale son los instrumentos y el tono.

## 4. El oído del creador manda
- **Pídele que escuche las canciones donde la IA y la ficha no coinciden**; no hace falta que oiga todas.
- **Cuando describe una canción con una imagen** («me recuerda ir en carretera pensando en mi vida», «un hombre cerrando tratos, serio, es su momento»), te está diciendo **la emoción que siente**, no una escena que vaya a salir en el video. Tradúcela: carretera → *introspección*; cerrar tratos → *determinación*; escritorio en el *flow* → *concentración*. Su imagen queda como nota en `emocion_creador`.
- Muchas veces oye **dos emociones a la vez** («vergüenza, pero cómica»): para eso está `otras_emocion`.
- Si ninguna emoción alcanza, agrega una nueva en `perfiles.json`, con sus vecinas, y en las descripciones de `oir_musica.py`. Si ninguna escena alcanza, crea una escena nueva (así nació «7.5 En la zona»).
- Lo que él confirma lleva `"confirmada": true`. Desde ahí cuenta solo lo anotado.
- **Calibración:** si una canción que el creador eligió saca menos de 70 en su escena, **se corrige el perfil de la escena, no la canción**.
- Comprobación: `clasificar_musica.py --prueba` revisa que el clasificador siga acomodando las canciones igual que el creador.

## 5. Mantenerla viva
- Cada canción y cada golpe usado en un reel queda anotado en `usado_en` (`mezclar_musica.py --registrar`). La tabla avisa «ya usada en N reels», para no repetir.
- Si en una escena ninguna canción convence, baja 2 o 3 candidatas nuevas, clasifícalas y deja que el creador escoja con el oído.
