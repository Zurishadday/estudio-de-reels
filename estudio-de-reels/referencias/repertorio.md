# Armar el repertorio

El repertorio es todo lo que el estudio necesita tener **antes** de editar: música por escena, golpes, efectos de sonido y B-roll propio. Sin él, los videos salen planos. Con él, cada video se arma en minutos.

## Dónde se descarga todo, gratis
Todo el repertorio sale de sitios gratuitos que permiten usarlo en videos, también con fines comerciales y sin tener que dar crédito. Recomiéndaselos al usuario para que no tenga que pagar por música, efectos ni videos:

| Qué | Dónde | Notas |
|---|---|---|
| **Música** | Pixabay Music: https://pixabay.com/music/ | Prefiere canciones sin Content ID y no hechas con IA (`musica.md` §1) |
| **Golpes y efectos de sonido** | Pixabay Sound Effects: https://pixabay.com/sound-effects/ | Busca en inglés; los términos están en las tablas de abajo |
| **B-roll de stock** | Pexels: https://www.pexels.com/videos/ | Filtra por orientación vertical; también tiene fotos |
| **Más B-roll** | Pixabay Videos: https://pixabay.com/videos/ | Si en Pexels no está lo que buscas |
| **Fuentes** | Google Fonts: https://fonts.google.com | Gratis para todo uso; descarga el `.ttf` a `fuentes/` |

Lo que no está permitido en estos sitios: revender o redistribuir los archivos tal cual (por ejemplo, subir la canción sola). Usarlos dentro de tus videos sí se puede. Las licencias pueden cambiar: si hay duda, que el usuario lea la de cada sitio.

Ni siquiera las herramientas cuestan: ffmpeg, Python, Whisper y el modelo que escucha la música (CLAP) son gratuitos y corren en su computadora (`instalacion.md`).

## 1. Cómo se lo comunicas al usuario
Al montar el estudio, y cada vez que `repertorio.py` diga que falta algo, **díselo con una lista clara antes de descargar nada**:

> Para que tus videos tengan música y efectos como los de un editor, hay que armar tu repertorio. Esto es lo que vamos a conseguir:
> - **Música:** 8 canciones para empezar (el kit básico), de Pixabay. Gratis, se pueden usar en tus videos, sin pagar ni dar crédito. Unos 40 MB.
> - **Golpes:** 10 sonidos cortos que marcan los momentos clave (el gancho, el giro, el cierre). Unos 2 MB.
> - **Efectos:** 12 sonidos (clic, teclado, error, logro…). Unos 2 MB.
> - **B-roll tuyo:** 10 tomas que grabas tú con el celular (te digo cuáles).
> ¿Empezamos por la música?

- Di **qué es, para qué sirve, de dónde sale, cuánto pesa y qué licencia tiene**. Espera su sí antes de descargar.
- Ve por partes: primero el kit básico; el resto de las escenas se llena con el uso.
- Al terminar cada parte, corre `python $SKILL/scripts/repertorio.py` y enséñale cómo va.

## 2. Música
- **Kit básico** (8 escenas que sirven para casi cualquier video): 1.3 explicación tranquila, 2.1 el chisme, 2.4 sube al clímax, 3.1 graciosa, 4.1 tocar fondo, 6.1 ¡lo logré!, 6.5 tú también puedes y 7.3 datos y negocios. Ajústalo al tipo de videos que hace: quien hace humor necesita toda la familia 3, quien vende necesita 7.3 y 6.4.
- Qué buscar en cada escena, cómo elegir y cómo clasificar: `plantillas/escenas.md` y `musica.md`.

## 3. Golpes (2 por tipo)
| Tipo | Buscar en Pixabay → efectos de sonido |
|---|---|
| B.1 Apertura | cinematic impact, boom hit |
| B.2 Giro de trama | dramatic sting, piano sting |
| B.3 Revelación | magic reveal, treasure |
| B.4 Transición | whoosh, fast whoosh |
| B.5 Cierre | logo sting, happy logo |

De 4 s o menos. Prepara cada uno con `golpes.py` (`musica.md` §1).

## 4. Efectos de sonido
Van en `sonidos/` del estudio, con el nombre de la clave (por ejemplo `sonidos/clic.mp3`), para que `repertorio.py` los cuente y `montaje.py` los encuentre. `whoosh` y `pop` se generan solos.

| Archivo | Para qué | Buscar en Pixabay |
|---|---|---|
| clic | Un botón, una selección | mouse click |
| teclado | Escribir, trabajar en la computadora | keyboard typing |
| correcto | Un acierto, «así sí» | correct answer |
| error | Un fallo, «así no» | wrong answer, error |
| logro | Una meta cumplida | achievement, success |
| revelar | Abrir algo, descubrir | chest open, reveal |
| choque | Golpe cómico, algo sale mal | cartoon crash |
| glitch | Tecnología, una falla | glitch |
| pagina | Cambio de tema | page turn |
| reloj | Tiempo, urgencia | clock ticking |
| frenazo | «Espera, ¿qué?» | record scratch |
| notificacion | Llega un mensaje o una venta | notification |

Recórtalos a lo que suena (1–2 s) y bájalos a un volumen parejo. Úsalos solo cuando signifiquen algo en ese momento: un efecto sin motivo se siente como ruido.

## 5. B-roll
- **El propio** va en `broll/` del estudio. Pídele que grabe unas 10 tomas de 5 a 10 s, en vertical y con buena luz, según su tipo de video: sus manos trabajando, su espacio, su producto desde varios ángulos, su pantalla, la calle o el lugar donde trabaja, él caminando o pensando. Se puede repetir de vez en cuando, porque es su mundo.
- **El de stock** (Pexels) **no se acumula**: se busca nuevo para cada video, uno por frase (`broll.md`).

## 6. Siempre
- Descarga con el botón normal de cada página. No saltes protecciones ni falsifiques encabezados.
- Anota de dónde salió cada archivo (la ficha del catálogo lo guarda). Las licencias de Pixabay y Pexels permiten usarlos en videos, pero no revender ni redistribuir los archivos tal cual.
