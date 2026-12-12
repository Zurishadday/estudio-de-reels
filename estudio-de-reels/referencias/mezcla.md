# Música por escenas, golpes y portada

La música **sigue la emoción o el argumento** del reel. No es un fondo que suena igual todo el video. Este método fue el que hizo decir al creador «wow, qué mejora».

## 1. Divide el reel en escenas
Lee la transcripción con sus tiempos y marca qué se siente en cada momento.
- **Historia:** la música sigue las emociones. Ejemplo: «sentía que no era para mí» (4.1 tocar fondo) → «mi amigo me dijo: es como la receta de un sándwich» (3.1 graciosa) → «la computadora ejecuta los pasos» (explicación).
- **Opinión, explicación o venta:** sigue el argumento. Ejemplo: las tres razones (7.2, neutral) → «¿es el más usado? Pues no» (giro) → «empieza por aquí» (6.5, el empujón).
- **Máximo 3 canciones.** Cambian **al terminar una frase**, mejor donde cae un golpe. Si hay 4 momentos, une dos.

## 2. Elige la canción de cada escena
`python $SKILL/scripts/clasificar_musica.py --elegir <escena> --energia <1-5>`

Puntúa 8 criterios musicales, máximo 100: emoción (20), energía (15), pulso (10), carácter (15), timbre (10), arco (10), espacio para la voz (15) y golpes (5). Tiene **veto**: si la emoción no cuadra, la canción no puede ganar.
- Si hay **menos de 10 puntos** de diferencia, decide el oído:
  - Que el carácter le quede a la escena: una canción que el creador sintió como «introspección» no va en una demostración de producto rápida, aunque sume.
  - **Que no se repita** la canción de un reel cercano (aviso «ya usada»).
- Si ninguna convence, baja candidatas nuevas (`musica.md` §5).
- **Muéstrale al creador una tabla** con el momento, lo que dice, la escena y la energía, más la canción ganadora con sus puntos y la segunda opción. Le gusta ver cómo llegaste a la decisión.

## 3. Volúmenes que funcionaron
- Cada canción se ajusta con `ganancia_db` del catálogo, que la deja en ≈ −17.5 LUFS.
- Se abre un hueco de −5 dB en 2.5 kHz para la voz, con un ducking mínimo.
- **Cuando lo importante es lo que se dice** (una explicación, un precio, una instrucción), **la música va 8 dB abajo** (`"db": -8`): que se entienda cada palabra.
- **En el cierre, la canción sube** +4 dB en la frase que invita a actuar (`"sube_en"`).
- Todo junto queda en ≈ −14 LUFS. Si el creador pide «más fuerte», sube de 3 en 3 dB.

## 4. Golpes
- Solo en **momentos clave**, 3 o 4 por reel: la palabra del gancho (B.1), el giro (B.2, «pues no»), la revelación (B.3, el dato fuerte) y el logo (B.5). Si todo golpea, nada golpea.
- **Caen exacto en la palabra:** `"en"` = el segundo de esa palabra en `palabras.json`. El script resta solo el `pico_s` de cada golpe (en qué instante del sonido pega).
- Si en ese momento ya había un efecto (un scratch, un pop), quítalo del plan de efectos, rehaz el montaje y pasa ese audio como `"voz"`.
- Alterna los dos golpes de cada tipo entre reels.

## 5. Mezclar
Copia `plantillas/musica_plan.json` al reel, llénalo y corre:
```
python $SKILL/scripts/mezclar_musica.py proyectos/<reel>/musica_plan.json --registrar
```
Imprime el volumen total y el de cada bloque. `--registrar` anota el reel en `usado_en`.

## 6. Portada
- **Sin la cara:** el título del tema en grande, una etiqueta corta, los colores y el logo de la marca (`imagenes.py portada` o un diseño propio). En el perfil se ve como un catálogo ordenado.
- `"portada"` en el plan la pega como el **último medio segundo** del video. Así se puede escoger como portada aunque la app no deje subir una imagen. El script dice qué cuadro escoger.
- Antes de usarla, revisa que se lea recortada a 3:4 y en tamaño de cuadrícula (unos 180 px de ancho).

## 7. Entregar
Manda el video con un resumen corto: las escenas, la canción de cada una con sus puntos, los golpes, el volumen y lo que **no** se ha verificado (por ejemplo, una canción que el creador no ha escuchado). Cuando la apruebe, marca sus canciones como `"confirmada": true`.
