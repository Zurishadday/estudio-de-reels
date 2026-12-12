# Publicar

## 1. Checklist final
- El gancho aparece en el segundo 0, sin silencio ni logo antes.
- 1080×1920, nítido, audio claro alrededor de −14 LUFS.
- Subtítulos sin errores, fuera de la cara y dentro de la zona segura.
- La portada está al final y se lee en tamaño de cuadrícula.
- Una sola idea y un solo CTA.

## 2. Caption (se guarda en `publicacion.md`)
- **Tiene que decir lo que el video dice de verdad.** Si el creador improvisó, reescríbelo con su historia y cambia los hashtags que ya no apliquen.
- La primera línea refuerza el gancho; luego 1 a 3 líneas de valor y una pregunta para comentarios («¿A ti qué concepto te costó más entender? Te leo 👇»).
- 3 a 5 hashtags específicos del tema, no 30 genéricos. Usa palabras que la gente buscaría: TikTok e Instagram funcionan como buscadores.
- Uno o dos emojis como señal, nunca en lugar de palabras. Revisa `marca.json` → `reglas`.
- **Título** (TikTok y YouTube): la pregunta del gancho.

## 3. La hora
- **Lee la hora local real del creador** del reloj de su sistema (en Windows, `Get-Date` en PowerShell). Algunas terminales (Git Bash) no reconocen nombres de zona como `America/Mexico_City` y te dan la hora UTC sin avisar: un post programado «para mañana» sale un día tarde.
- Las herramientas de programación a veces contestan en la zona de su servidor (Metricool, en hora de Madrid): convierte antes de decirle la hora.
- **Si te pide programar en la madrugada «para mañana»**, confirma el día y el día de la semana («¿sábado 12 a las 10:00?»). Si te da un calendario («todos los días a las 10»), aplícalo sin preguntar.
- Para elegir la hora, usa las estadísticas de su cuenta (Metricool tiene «mejor hora para publicar»); si no hay, empieza a las 10:00 o a las 19:00 de su zona y ajusta con los datos.

## 4. Programar
- Los videos pesan decenas de MB: lo más fácil es que el creador los suba a Google Drive y que tú compartas el archivo con «cualquier persona con el vínculo», porque las herramientas de programación lo toman de ahí.
- Al programar: el título, el caption, la portada (el cuadro del último medio segundo; en TikTok solo funciona si la cuenta es de empresa; si no, que la escoja a mano en la app) y si el video promociona su propia marca (la etiqueta de contenido de marca que piden las plataformas). Esa etiqueta **pregúntasela** la primera vez y guarda su respuesta.
- **Comprueba** que el archivo que tomó la herramienta dure lo mismo que el final (`ffprobe` a su URL) y anota en `publicacion.md` la fecha, la hora y el id del post.
- Si no tienes acceso a la herramienta, dale los pasos exactos para hacerlo él.

## 5. A las 48 horas
Pídele los números y anótalos en `publicacion.md`: vistas, % que lo ve completo, **el segundo donde más gente se va** (si es antes del 3, el problema es el gancho), guardados, compartidos y seguidores ganados. Compara con los reels anteriores y di qué repetir y qué cambiar. Un reel no define nada: busca tendencias en 10 o más.

## 6. Otras redes
La misma pieza sirve para Instagram Reels y YouTube Shorts. Súbela con su caption adaptado, y el `.srt` en YouTube.
