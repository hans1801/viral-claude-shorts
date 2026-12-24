# Animación

Producción paso a paso en `prompts/production.md`: primero se diseña y se prueba el mundo (`plan.md`, archivo del mundo, `node core/world.ts`); después las escenas, que solo arman ese mundo. La música sale de `mood`, `ambience` y `sfx` en `scenes.json`.

## Estilo

- Historias en primera persona: `roblox-style` (reglas en `styles/roblox-style/`).
- Bichos, objetos, cocina, física y el cuerpo por dentro: 3D.
- Personas que actúan una situación (pareja, familia, trabajo, un caso real): 2.5D (`styles/2.5d_cartoon/USAGE.md` y `CAMERA.md`; archivos `world-cartoon.ts` y `visuals-cartoon.ts`, `"style": "2.5d_cartoon"`).
- Si la escena no se entiende sin letreros por lo que hacen los personajes, no es un 2.5D.
- Todo se anima con código. Nunca uses imágenes generadas con IA como escenas ni como fondos.
- Si algo se ve sin forma, mejora el modelo; no cambies de técnica.
- Sin sangre, heridas ni fotos realistas de cosas desagradables.

## Primeros 2 segundos

- En el fotograma 0 ya pasa lo que dice el gancho: el protagonista y lo que lo amenaza, sin pantalla vacía ni animación de entrada.
- Como máximo 3 elementos en el primer cuadro.
- Prueba: describe el cuadro en 5 palabras sin sonido; tiene que coincidir con el gancho.
- Si el gancho habla de algo que te pasa a ti, el objeto va en primer plano (la vacuna, el diente, la llave), no la cara de TÚ.
- Antes de 2 s el protagonista hace algo visible (muerde, vuela, se infla); añade onomatopeya escrita si ayuda.
- Ninguna toma del gancho dura más de 3 s.
- En temas de tiempo o cantidad, pon un medidor o contador visible.
- Nada vacío ocupa más del 25 % del alto en el gancho.

## Qué se ve

- Cada frase tiene una imagen clara de lo que se dice en ese momento. Si no se puede dibujar, reescribe la frase.
- Saca del guion la lista de entidades que nombra la voz; cada una tiene modelo propio, reconocible y visible en el móvil.
- Cuando la voz nombra algo, está dentro del cuadro, sin tapar y en movimiento. Las acciones duran al menos 1,5 s.
- Haz una lista de estados por entidad (sale con cera, se hincha, se duerme…); cada cambio de estado se entiende sin la voz.
- Un objeto en la mano se orienta según la pose: el extremo que actúa apunta a donde actúa.
- Cada mecanismo se dibuja con la metáfora del guion (el ejército, el acordeón), no con esferas ni líneas sueltas.
- El humor de situación se anima como escena con gestos y tiempos de comedia, no como diagrama.
- La historia se sigue sin sonido.

## Protagonista reconocible

- Se reconoce en 1 segundo sin etiqueta. Si no, rehaz el modelo con los rasgos que todos conocen (cucaracha: escudo claro con mancha oscura, alas brillantes, antenas larguísimas, patas con espinas).
- En la hoja a 216 px de ancho, cada objeto se nombra en un segundo; si no, dale su forma típica.
- Bichos: enteros, centrados, vistos desde arriba o de tres cuartos, en un lugar real de la casa (baño con coladera, pared, cocina, patio), nunca sobre fondo liso.
- Bicho con aviso: TÚ en escena cuando la voz habla de lo que harías (levantar la chancla, acercar la mano); el bicho sigue siendo el protagonista.
- Detalle de un bicho (veneno, colmillo): círculo de lupa con una sola palabra encima.
- Figura pública: reconocible por sus rasgos típicos, estudiados en fotos reales antes de modelar.
- Logos y fotos reales solo de uso libre (Wikimedia Commons con licencia, dominio público). Nunca de agencias (Reuters, AP, Getty). Créditos en la descripción.
- 3D: sin caras de personas reales; maniquíes con cabeza lisa, sin facetas.

## Detalle y profundidad

- Nada plano: personas con orejas, cejas, mejillas, cuello y ropa con pliegues; objetos con sombra, brillo y sus partes reales.
- Cada toma tiene profundidad: algo delante (desenfocado), el protagonista y un fondo con detalle.
- Escenarios con objetos que cuentan el lugar (cortinas, cuadro, alfombra, toalla, repisa).
- Cada escena empieza en un lugar reconocible. El fondo de estudio liso solo para el corte por dentro, con otro color en cada escena y nunca más de 3 planos seguidos.
- Flat2d: sombra desplazada bajo cada pieza, brillo en lo redondo, polvo que se mueve con el tiempo absoluto y acercamiento lento en escenas que no continúan.
- Cada escena puede cambiar el color de fondo según la emoción; usa efectos que subrayen la emoción (rayos, signos de interrogación, globos de cómic, flechas).
- Un momento de gracia por video: gesto exagerado, reacción cómica o detalle de fondo.

## Personajes

- Personajes apoyados en el piso o el asiento, sin hundirse, flotar ni atravesarse; las manos tocan de verdad lo que agarran.
- Antes de animar, tabla frase → qué se ve → segundo → tamaño; al revisar, cada frase se marca visible, cortada, atravesada o tapada.

- Personajes principales bien articulados en cualquier estilo: cuello, hombros, codos, manos con pulgar, cadera y rodillas. Nada hecho solo con esferas.
- Las articulaciones solo se doblan hacia el lado natural.
- 2D y 2.5D: contornos finos en un tono oscuro del propio color, paleta suave, y brazos de una sola manga continua con el hombro unido a la ropa. Revisa las poses de brazos ampliadas, a tamaño real, antes de animar.
- Un dedo levantado se lee sin duda como índice (de lado, junto al pulgar o señalando).

## Acción

- En cada escena con personaje hay al menos una acción: caminar, agarrar, soltar, señalar, reaccionar con el cuerpo, sentarse o caer. Cambiar solo la cara no basta.
- Quien habla gesticula; quien escucha reacciona; lo que se nombra actúa.
- Los objetos se mueven por algo: ruedan, caen, se llenan, se rompen, vuelan de una mano a otra, crecen por pasos.
- Muestra causa y efecto en la misma toma.
- Como máximo un tercio de las tomas son objetos que solo "aparecen".
- Un tramo de más de 3 s casi quieto se rompe con un movimiento, salvo que la quietud sea a propósito.

## Cámara y ritmo

- Ningún plano dura más de 3 s. Cambia de plano en cada palabra clave (en unos 0,6 s); si no hay palabra clave, mete un cambio intermedio.
- El cambio de plano gira como máximo ±0,12 rad y nunca acerca más del 5 %.
- Prohibidos el temblor de cámara y los golpes de zoom.
- Al menos una toma cada 10 s con movimiento con intención: seguir algo que cae, girar alrededor, ver desde arriba o desde abajo.
- Si cambia el encuadre dentro de la misma acción, muévelo como una cámara desde el último estado.

## Encuadre y tamaño

- Lo que nombra la voz ocupa entre el 30 y el 60 % del ancho, entero y con aire a los lados.
- Nunca pase del 60 % del ancho.
- Plano medio-abierto por defecto: se ve dónde está el personaje.
- Un detalle más cercano dura 1,5 s como máximo y va justo después de un plano que muestra dónde está.
- Personas en 2.5D: de la mitad a dos tercios del alto; plano medio o primer plano con la cara expresiva. Planos abiertos solo para ubicar, y cortos.
- Con muchos personajes: completos y separados, nunca amontonados contra la cámara.
- Nada se corta por el borde, ni un dibujo por el borde de su tarjeta.

## El espectador en el cuadro

- **TÚ** es un personaje que representa al espectador.
- Al menos una toma por cada tercio del video desde donde estaría el espectador: plano subjetivo, sus manos, su cocina, su cama, su celular.
- Cuando la voz dice "tú", se ve a TÚ o un plano subjetivo.
- Las preguntas al espectador se ven con TÚ dudando o con un plano subjetivo frente a la decisión.

## Contraste y color

- Claridad opuesta: protagonista claro sobre fondo medio u oscuro y saturado; oscuro sobre fondo claro.
- Color opuesto: piel y amarillos sobre azul o verde azulado; verdes sobre morado o vino; rosas sobre azul marino; café o naranja sobre azul o gris azulado.
- Transparente: fondo oscuro y borde marcado.
- En gris, al menos 40 niveles de diferencia entre protagonista y fondo; claridad media del fondo ≤ 170 en el gancho.
- Suelos, mesas y lavaderos de tono medio u oscuro, nunca blancos.
- Fondo calmado: degradado con el centro algo más claro; decorados muy suaves.
- 3D: luz de contorno fuerte por detrás y arriba del protagonista.
- Si en gris el protagonista no se distingue, cambia el fondo.

## Zonas seguras (1080 × 1920)

- Nada de texto ni nada importante en los 330 px de arriba (Facebook los tapa).
- Nada importante debajo de y 1400 (subtítulos y botones).
- Lo importante y cada cartel entre x 120 y x 880 (Facebook tapa la derecha desde x 900), junto al personaje del que habla.
- 2.5D, en metros: con hw = 0,297 · d y hh = 0,528 · d, todo entre −0,85 · hw y +0,6 · hw, y entre −0,5 · hh y +0,6 · hh.
- Etiquetas en el mundo 3D: ancho visible ≈ 0,41 × distancia (fov 40); en 2.5D ≈ 0,205 × d a cada lado. Si una etiqueta ocupa más del 60 % de ese ancho, acorta el texto o aleja la cámara.

## Texto en pantalla

- Subtítulos de la narración palabra por palabra: `"captions": true` en `scenes.json`. 2 a 3 palabras a la vez, en y 1520, la palabra dicha en amarillo. Sustituyen a los títulos de escena.
- Sin etiquetas apiladas arriba.
- Cifras en la tarjeta (`stat`) o en etiquetas pegadas al objeto.
- Etiquetas: altura de 90 a 106 px, letra en negrita, ancho según el texto (máx. 90 % del ancho; si no cabe, baja la letra, nunca crece la altura). Si no caben a 90 px, no van.
- Textos de etiqueta de 2 a 5 palabras; acorta los largos.
- Burbujas de diálogo: unos 160 px de alto con el pico, letra de 58 px, pegadas a la cabeza de quien habla con la punta señalándolo, nunca encima de la cara. Una se va antes de que entre la siguiente.
- 2.5D: globos de 1,3 a 1,7 m de ancho; nada delante de quien habla.
- Etiquetas de grupo debajo de los pies; signos (?, ✕) a un lado, sobre el fondo.
- Etiqueta "TÚ" sobre la cabeza: unos 45 px, sin tapar pelo ni cara.
- Ninguna etiqueta, burbuja, signo o ícono toca una cara ni la entidad que nombra la voz.
- Antes de animar, lee `words.json` completo y corrige las palabras mal oídas. Si unes dos palabras, vuelve a correr `mkscenes`.

## Continuidad

- Si dos escenas seguidas comparten personaje, objeto o fondo: mismo sitio y tamaño, sin animación de entrada, continuando lo que hacía. Solo entra con animación lo nuevo.
- Un personaje que vuelve regresa sin animación de entrada.
- Si el final retoma el inicio, usa el mismo encuadre.
- Deja una micro pausa de 1 s tras la última palabra: los personajes siguen moviéndose, el acorde final suena y se apaga suave. El video nunca termina pegado a la voz.
- Comprueba con fotogramas justo antes y después de cada corte.

## Revisión antes de renderizar

No se renderiza ni se entrega si falla algo.

1. Storyboard cada 2,4 s (`--times`) junto a las palabras: en cada cuadro se ve lo que dice la voz.
2. Cuadros a 0, 1 y 2 s: cumplen "Primeros 2 segundos".
3. Hoja en cada palabra clave + 0,5 s (`node core/storyboard.ts videos/<v> --times …`): etiquetas y estados correctos.
4. 3 fotogramas por escena (inicio, mitad, final) mirando los bordes.
5. Cada toma marcada "acción" o "aparece".
6. Los cinco puntos: reconocible en 1 s, entero y a buen tamaño, contraste en gris, voz visible cada 2,4 s, lo vería entero un desconocido.
7. El informe da FAIL en "visible scene changes" en cortes de continuidad: revísalos a ojo y no añadas saltos solo para aprobarlo.

## Revisión del video final

- Cada color se ve como se pidió.
- En la entrega, di qué revisaste y qué queda débil.
- El usuario revisa el borrador en calidad baja; el render en calidad alta se hace solo después de su aprobación.

La portada tiene sus reglas en `portada.md`.
