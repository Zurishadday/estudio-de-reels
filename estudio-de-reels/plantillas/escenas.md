# Escenas de la música (como en el cine)

A cada momento de un reel le va la música de su escena. Las escenas se agrupan en 7 familias de **camas** (música de fondo de más de 20 s) y 5 tipos de **golpes** (sonidos de menos de 3 s). La columna «Buscar en Pixabay» trae palabras que dieron buenos resultados; cada escena pide una **emoción** principal (`perfiles.json`).

## A. Camas

### 1. Contar: la historia avanza sin tensión
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 1.1 Anécdota casual | «Oye, me pasó esto», plática relajada | calma | acoustic vlog, laid back |
| 1.2 Flashback | «Hace muchos años…», recuerdo | nostalgia | nostalgic piano |
| 1.3 Explicación tranquila | Explicas o muestras algo con calma | calma | lofi study |

### 2. Intriga: algo se está cocinando
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 2.1 El chisme | «Siéntate que te cuento…», suspenso juguetón | complicidad | elevator music, bossa nova |
| 2.2 Detective | «Me puse a investigar…», pistas | curiosidad | detective investigation |
| 2.3 Algo no cuadra | «Y ahí noté algo raro» | misterio | mystery suspense ambient |
| 2.4 Sube al clímax | La tensión crece hasta el golpe | tensión | horror build up, tension rising |
| 2.5 El plan en marcha | «Entonces se me ocurrió…», tipo atraco | anticipación | heist, crime scene |
| 2.6 Contra el reloj | Prisa, fecha límite | urgencia | ticking clock suspense |

### 3. Humor
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 3.1 Graciosa ligera | Sonrisa, ligereza | cómica | french cafe, accordion comedy |
| 3.2 El oso | «Y obvio la regué», torpeza | cómica | funny cartoon clumsy |
| 3.3 Ironía | «¿Qué podría salir mal?» | ironía | sneaky quirky comedy |
| 3.4 Momento incómodo | Silencio incómodo, cringe | vergüenza | awkward silence cringe |
| 3.5 Todo se descontrola | Caos, persecución cómica | caos | cartoon chaos, circus |

### 4. Emoción: momentos vulnerables
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 4.1 Tocar fondo | «Sentía que no era para mí» | frustración | sad piano struggle |
| 4.2 La mano que te ayuda | «Un amigo me dijo…», se abre una puerta | esperanza | hopeful |
| 4.3 La lección | «Lo que aprendí es…», paz contigo mismo y propósito | introspección | acoustic guitar reflective |
| 4.4 Ternura | Familia, clientes, amigos, un gesto bonito | ternura | tender piano |

### 5. Opinión: cuando tomas postura
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 5.1 Lo que nadie te dice | «Esto me choca», indignación con ritmo | enojo | rock action |
| 5.2 Dato que sorprende | «No vas a creer…», asombro | asombro | magical wonder |

### 6. Triunfo
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 6.1 ¡Lo logré! | Euforia, bailar en la calle | euforia | upbeat happy fun |
| 6.2 Aquí todas las puedo | Lentes de sol, poder | poder | 80s synthwave |
| 6.3 Montaje de entrenamiento | Determinación: esfuerzo serio por tu meta (tipo *Rocky*) | determinación | epic adventure, motivational |
| 6.4 Antes y después | La transformación, el «mira ahora» | orgullo | transformation orchestral |
| 6.5 Tú también puedes | Inspiración épica, el empujón final | épica | inspiring epic |

### 7. Fondo neutro: cuando lo importante es lo que se dice o se muestra
| Escena | Cómo se siente | Emoción | Buscar en Pixabay |
|---|---|---|---|
| 7.1 Tutorial paso a paso | Pasos, pantalla, producto, sin distraer | calma | tutorial background, lofi |
| 7.2 Tecnología y futuro | IA, innovación | curiosidad | technology |
| 7.3 Datos y negocios | Optimista, profesional | bienestar | corporate |
| 7.4 Temporada | Navidad, fin de año, regreso a clases | alegría | christmas (según la fecha) |
| 7.5 En la zona | Concentración, el *flow*: metido en lo tuyo (no es el esfuerzo de 6.3) | concentración | focus, deep work electronic |

## B. Golpes (2 por tipo)
| Golpe | Para qué | Buscar en Pixabay (sección efectos de sonido) |
|---|---|---|
| B.1 Apertura | La palabra del gancho | cinematic impact |
| B.2 Giro de trama | «Pero…», «pues no» | dramatic sting |
| B.3 Revelación | «¡Ahí estaba!», el dato fuerte | magic reveal, treasure reveal |
| B.4 Transición | El paso de una escena a otra | whoosh transition |
| B.5 Cierre | El logo y el «sígueme» | logo sting |

## Emociones (31, en 7 familias; las vecinas valen la mitad)
- **Quietud:** calma, concentración, introspección.
- **Vulnerable:** nostalgia, ternura, tristeza, frustración.
- **Bienestar:** bienestar, alegría, satisfacción, alivio, esperanza.
- **Intriga:** curiosidad, complicidad, misterio, anticipación, asombro.
- **Tensión:** tensión, urgencia, miedo, enojo.
- **Humor:** cómica, travesura, ironía, vergüenza, caos.
- **Triunfo:** euforia, poder, determinación, orgullo, épica.

Si el creador describe algo que ninguna emoción alcanza, agrega una nueva en `perfiles.json` (con sus vecinas) y en las descripciones de `scripts/oir_musica.py`.
