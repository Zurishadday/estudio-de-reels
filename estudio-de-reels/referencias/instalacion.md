# Instalación: qué se instala y para qué

Corre `python $SKILL/scripts/comprobar.py` y explícale al creador cada línea que falte **antes** de instalarla: qué es, para qué sirve en su reel y cuánto pesa. Nada se instala sin que él lo sepa.

## Obligatorio
| Herramienta | Para qué sirve | Cómo se instala |
|---|---|---|
| **ffmpeg** | Corta, voltea, mezcla y exporta todo el video y el audio | Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg` |
| **Python 3.10+** | Corre los scripts del estudio | python.org, o `winget install Python.Python.3.11` |
| **numpy, Pillow** | Mide el audio y dibuja las imágenes de apoyo | `pip install -r $SKILL/requirements.txt` |
| **faster-whisper** | Transcribe lo que dice el creador, palabra por palabra y con tiempos: de ahí salen los subtítulos y los cortes | Incluido en `requirements.txt`. La primera vez baja el modelo (`small` ≈ 500 MB; `large-v3-turbo` ≈ 1.6 GB, más preciso) |

## Opcional (y vale la pena)
| Herramienta | Para qué sirve | Cómo se instala |
|---|---|---|
| **torch + transformers 4.x + el modelo CLAP** | Una IA que **escucha** cada canción y dice qué emoción, carácter e instrumentos tiene. Así la biblioteca de música se clasifica sola y el creador solo confirma las dudosas | `pip install -r $SKILL/requirements-musica-ia.txt`; el modelo `laion/larger_clap_music_and_speech` (≈ 1.5 GB) baja la primera vez |
| **GPU NVIDIA (CUDA)** | Que Whisper y CLAP vayan 5 a 10 veces más rápido | Si falla con un error de `cublas64_12.dll`, usa la CPU: funciona igual, solo es más lenta |
| **truststore** | Que Python acepte los certificados de redes corporativas o de antivirus que revisan HTTPS | Si `pip` falla con `CERTIFICATE_VERIFY_FAILED`: `pip install --use-feature=truststore <paquete>` |
| **Una herramienta de programación de posts** (Metricool, Buffer, la app de cada red) | Programar las publicaciones a una hora fija | Cuenta del creador; él la conecta |

## Trampas conocidas
- **No uses transformers 5 con CLAP**: devuelve el mismo resultado para todas las canciones. Usa `transformers>=4.45,<5`.
- **El modelo `laion/larger_clap_music` viene roto** en Hugging Face (su parte de texto no está entrenada). Usa `laion/larger_clap_music_and_speech`.
- En Windows, Hugging Face avisa de que no puede crear accesos directos (*symlinks*) y duplica archivos en la caché. Es inofensivo; si molesta, activa el modo desarrollador.
- Si instalar un paquete instala otros por su cuenta (por ejemplo, transformers 5 trae `kernels`), revisa con `pip list` qué entró ese día y quita solo lo que no use nadie.
