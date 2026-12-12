# La marca del creador (`marca.json`)

Se define **una vez** y se usa en todo: subtítulos, imágenes, portadas, guiones y captions. La consistencia es lo que hace que lo reconozcan en el feed.

## Qué preguntar (en un solo mensaje, con ejemplos)
1. **Nombre** de la marca o del canal, y su usuario en redes.
2. **Colores:** uno principal, uno de acento (es el que resalta la palabra que se dice en los subtítulos), un fondo y el color del texto. Si no tiene, propón 2 o 3 paletas con contraste suficiente y que elija.
3. **Fuentes:** una gruesa para títulos y otra para texto, de Google Fonts. Guarda los `.ttf` en `fuentes/`.
4. **Logo** en PNG con fondo transparente, en `fuentes/` o `marca/`.
5. **Público:** quién es, de qué países, qué nivel tiene. Esto cambia los ejemplos, la moneda y la hora de publicación (si el público es de varios países, no centres todo en uno).
6. **Tono:** cómo habla (cercano, técnico, con humor…) y si tutea.
7. **Reglas:** lo que su marca nunca dice. Por ejemplo: promesas que no puede cumplir («consigue empleo garantizado»), cifras sin fuente, nombres de competidores, palabras que la ley o la plataforma no le permiten, o cosas que dan a entender que el negocio es nuevo si no quiere que se note.
8. **CTA de siempre:** «sígueme para más…», «guárdalo», el enlace de la bio.
9. **Zona horaria** del creador (para programar publicaciones).

## Cómo se usa
- `subtitulos.py` toma de ahí la fuente y el color de resalte; `imagenes.py`, los colores y las fuentes.
- Las **portadas** se hacen con el título del tema en grande y el logo, **sin la cara**: en el perfil se ve como un catálogo de temas (ver `publicar.md`).
- Antes de escribir un guion o un caption, relee `reglas`. Si el creador te corrige algo de marca, agrégalo a `reglas` en ese momento.
