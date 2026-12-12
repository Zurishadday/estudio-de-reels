# Errores que ya pasaron (y qué hacer)

| Síntoma | Causa | Qué hacer |
|---|---|---|
| «El texto me está tapando la cara» | Los subtítulos quedaron a la altura de la cara cuando esta ocupa toda la pantalla | Marca esos ratos como `pantalla_completa` y revisa cuadros reales antes de entregar |
| «Se te olvidaron los B-rolls» | 20 s o más solo de cara | Un B-roll o texto grande cada ~5 s; B-roll nuevo por reel |
| «No uses los mismos B-rolls» | Se reusaron clips de otro reel | Busca clips nuevos para cada frase |
| La música «casi no se oye» | La mezcla quedó tímida | Sube de 3 en 3 dB, con el hueco de 2.5 kHz para la voz |
| El golpe suena antes o después de la palabra | No se restó el pico del golpe | `mezclar_musica.py` usa `pico_s`; pon en `"en"` el segundo de la palabra |
| Se oye un «disco rayado» al inicio que no tiene sentido | Un efecto que no va con el gancho | Cada efecto tiene que significar algo en ese momento; si no, quítalo |
| Golpecitos al final de la toma | El micrófono se movió o lo tocaron | `highpass=f=100:poles=2` dos veces y un `afade` antes del ruido |
| Whisper escribe «¡Gracias!» al final | Alucina en el silencio del final | Bórralo de `palabras.json` |
| Una palabra quedó cortada | El segmento empieza tarde | Empieza el corte antes de la palabra |
| El post salió un día tarde | Se leyó la hora en UTC | Hora del sistema del creador; confirma el día si pide «mañana» en la madrugada |
| Todas las canciones «suenan igual» para la IA | transformers 5, o el modelo `larger_clap_music` (viene roto) | transformers 4.x y `larger_clap_music_and_speech` |
| `CERTIFICATE_VERIFY_FAILED` al instalar o bajar modelos | Antivirus o proxy que revisa HTTPS | `pip install --use-feature=truststore …`; en Python, `truststore.inject_into_ssl()` |
| Las descargas automáticas de Pixabay dan 403 | Pixabay las bloquea a propósito | Descarga con el botón de la página; nunca falsifiques encabezados |
| Remotion se cae por `delayRender` (si usas animaciones) | Otros procesos pesados ocupan la máquina | Sube el `--timeout` del render y cierra solo los procesos que abriste tú |
