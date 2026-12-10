# Propuesta de diseño de la consola (B, versión final del 10/12/2026)

Parte de `auditoria.md` y `referencias.md`. La comparación con la propuesta A está en `comparacion.md`.

En dos frases: la portada cuenta la sobrepresión en cinco pasos con sus horas y la deja en pantalla cuando el
ciclo acaba. Lo normal va en gris, el rojo y el ámbar solo salen cuando algo va mal, y un dato viejo o sin
conexión se marca como tal.

## Decisión del director (10/12/2026)

El director vio las dos propuestas y decidió:

1. **Fondo azul noche**, el de la propuesta A, que se parece al de andersein.com.
2. **La portada de B**, con sus reglas de color (alarma, aviso e interacción), sus estados y la barra de pestañas
   del móvil. De A se cogen el esquema de la línea 104, la lista de alarmas activas y el aviso de cuándo empieza
   el siguiente ciclo. Más compacta, sin quitar la gráfica ni la foto.
3. **Los textos**, que sonaban a escritos por una IA. Se han reescrito todos: frases cortas, datos y verbos,
   rótulos normales.
4. **Titular de la portada**: «Sobrepresión en la línea 104, paso a paso».
5. **Color de acción**: el cian de andersein.com, `#22d3ee`.

Qué se ha hecho con cada punto:

| Decisión | Cambio en las maquetas |
| --- | --- |
| Fondo azul noche | Seis fichas de fondo y de texto pasan a los valores de A (`#0b1119`, `#121a25`, `#1a2431`…). El borde de control sube a `#6b7a8f`, porque el `#5d6b7e` de A da 2,9:1 sobre la superficie realzada y el mínimo es 3:1. Los 30 pares vuelven a pasar (tabla abajo). El tema claro queda como opcional |
| Reglas de color de B | Sin cambios. El esquema de A usaba cian para «el robot actúa» y pintaba el valor en rojo. Aquí va en gris, con la marca de alarma al lado del valor y la ruta del robot a trazos |
| Esquema de la línea 104 | Rehecho con el depósito, la bomba, el caudal y el robot unido a la válvula. Sigue el orden real del mundo simulado (`world.py`): colector, XV-104, PI-104, PT-104, FT-104, T-101, P-104, unidad 2. En las dos propuestas la válvula estaba mal puesta, aguas abajo de los instrumentos |
| Alarmas activas | Tarjeta nueva bajo la foto. La sobrepresión como alarma y el extintor EXT-14 como aviso |
| Siguiente ciclo | Junto al botón: «La siguiente empieza sola en 1 min 40 s». La consola ya recibe la fase y la duración del ciclo (`/api/escenario`), no hace falta nada nuevo del servidor |
| Más compacta | A 1280 px la portada pasa de 1588 a 1459 px de alto con la alarma en curso (de 1529 a 1400 en reposo), con dos bloques más. En el móvil, de 3386 a 2960 px. Titular a 28 px, pasos más cortos, columna de la foto más estrecha y «Por dentro» en una fila sin título |
| Textos | Tabla completa en «Textos» |
| Titular | «Sobrepresión en la línea 104, paso a paso» en el `<h1>` de `maquetas/portada.html` y en todas las capturas de la portada |
| Color de acción | `--accent` pasa a `#22d3ee` en azul noche, con texto `#06202a` sobre el botón. En el tema claro, un cian oscuro, `#0b647c`, porque `#22d3ee` sobre fondo claro no llega a 4,5:1. Medidos de nuevo `--accent`, `--onaccent` y el foco (abajo). El cian solo significa «se puede pulsar» |

Dos cosas que salieron al repasar y que no estaban pedidas:

- **La hoja de componentes se desbordaba a 390 px** en la entrega anterior (516 px de ancho). La comprobación de
  entonces no lo vio. Ahora se mide elemento por elemento, con y sin emulación de móvil, y las tres maquetas dan
  390 px.
- **Había textos a 11 px** (escalas de las barras, ejes de las gráficas, pestañas del móvil). Ahora el mínimo
  es 12 px. La única excepción son las letras de dentro de los círculos del esquema («PT 104»), a 10 y 11 px,
  que se repiten debajo a 12.

## Titular de la portada

**Decidido por el director (10/12/2026): «Sobrepresión en la línea 104, paso a paso».**

La entradilla que lo acompaña: «Cada 6 minutos sube la presión. Si la foto del manómetro y el PLC pasan de 6 bar,
el robot cierra la XV-104.»

Historial, por si hace falta volver: se propusieron tres opciones. Las otras dos eran «Qué pasa cuando sube la
presión en la línea 104» y «El robot lee el manómetro y cierra la válvula».

## Textos

Criterio: frases cortas, con el dato y el verbo. Sin titulares de folleto, sin «no es X, es Y», sin listas de
tres para que suene bien, sin dos puntos de eslogan y sin frases que expliquen lo que ya se ve. Los rótulos, de
una o dos palabras. Se ha leído andersein.com para coger el tono, sin copiar frases.

Donde la consola decía «visión» como origen de un valor ahora dice «foto», que es lo que es. «Visión» se queda
como nombre de la página y de la regla.

### Portada

| Dónde | Antes | Después |
| --- | --- | --- |
| Antetítulo | Demostración en directo | (se quita) |
| Titular | De una foto a una válvula cerrada, sin intervención humana | Sobrepresión en la línea 104, paso a paso |
| Entradilla | Un PLC y una cámara miden la misma tubería. Si los dos coinciden en que la presión se ha disparado, una regla ordena al robot cerrar la válvula. Todo viaja por un único bus de datos. | Cada 6 minutos sube la presión. Si la foto del manómetro y el PLC pasan de 6 bar, el robot cierra la XV-104. |
| Junto al botón, en reposo | Dura unos 3 minutos y se ve en esta página. Es una perturbación simulada: detrás no hay una planta real. | La siguiente empieza sola en 1 min 40 s. |
| Botón, en curso | Sobrepresión en curso… | Sobrepresión en curso |
| Junto al botón, en curso | Empezó hace 2 min 30 s. Cuando termine podrás provocar otra. | Empezó hace 2 min 30 s. La siguiente, en 3 min 30 s. |
| Indicador PT-104 | Presión de la línea 104 | Presión de la línea |
| Indicador, en alarma | Alarma alta: más de 6,0 bar | Alarma alta, límite 6,0 bar |
| Indicador, normal | Normal · alarma a 6,0 bar | Normal, alarma a 6,0 bar |
| Banda de alarma | Alarma · Sobrepresión en la línea 104, confirmada por visión y PLC | Alarma · Sobrepresión en la línea 104 |
| Banda, paso | Paso 4 de 5: el robot va a cerrar la XV-104 | Paso 4 de 5 · robot-01 va a cerrar la XV-104 |
| Banda, enlace | Ver la historia | Historia |
| Título de la historia, en curso | Qué está pasando | Ahora |
| Al lado | Paso 4 de 5 · se actualiza sola | Paso 4 de 5 |
| Título de la historia, en reposo | La última vez | Último ciclo |
| Al lado | Hoy a las 17:14 · duró 2 min 42 s · 5 de 5 pasos | Hoy, 17:14 · duró 2 min 42 s |
| Paso 1, en curso | Pasó de 6,0 bar hace 2 min 30 s. El PLC lo mide cada segundo. | Lleva 2 min 30 s por encima de 6,0 bar. |
| Paso 1, en reposo | Pasó de 6,0 bar y siguió subiendo durante un minuto. | Tardó 1 min en pasar de 6 a 8 bar. |
| Paso 2, en curso | El robot fotografió el manómetro PI-104 y la IA leyó 8,0 bar. Diferencia: 0,01 bar. | La foto del PI-104 marca 8,0 bar. El PLC, 8,01. |
| Paso 2, en reposo | La IA leyó 8,0 bar en la foto del PI-104; el PLC medía 8,01. | La foto del PI-104 marcaba 8,0 bar. El PLC, 8,01. |
| Paso 3 | «Sobrepresión confirmada por visión y PLC». Una sola medida no habría bastado. | Foto y PLC por encima de 6,0 bar. |
| Paso 4, en curso | En camino · faltan 9 m. La regla ordenó cerrar la válvula. robot-01 va hacia ella. | En camino · a 9 m (sin frase, basta la barra de avance) |
| Paso 4, en reposo | robot-01 llegó a la válvula, la cerró y lo comprobó. | robot-01 llegó y la cerró. |
| Paso 5, pendiente | La alarma se rearma cuando el PLC mida menos de 5,5 bar. | La alarma se rearma por debajo de 5,5 bar. |
| Paso 5, hecho | Por debajo de 5,5 bar la regla se rearmó sola. | La alarma se rearmó a 5,5 bar. |
| Gráfica, título | Presión en la línea 104 · últimos 5 minutos | Presión, últimos 5 min |
| Gráfica, enlace | Ver en Histórico | Histórico |
| Gráfica, límites | dispara a 6,0 / se rearma a 5,5 | alarma 6,0 / rearme 5,5 |
| Leyenda | PT-104, PLC (continuo) | PT-104 (PLC) |
| Leyenda | PI-104, visión (una lectura por foto, ±0,2 bar) | PI-104 (foto, ±0,2 bar) |
| Leyenda | pasos de la historia | Pasos |
| Esquema, título | La línea 104, ahora | Línea 104 |
| Esquema, enlace | Ver el plano de la planta | Plano de la planta |
| Esquema, válvula | orden de cerrar enviada | orden de cerrar |
| Esquema, válvula cerrada | por robot-01, 17:16:45 | robot-01, 17:16:45 |
| Esquema, manómetro | PI-104 · visión · foto de hace 9 s | PI-104 · foto · hace 9 s |
| Foto, título | Lo que vio el robot | Foto del PI-104 |
| Foto, comparación | Coincide con el PLC, que medía 8,01 bar en ese momento. | El PLC marcaba 8,01 bar. Coinciden. |
| Foto, crédito | Foto del catálogo de la demo, no de una cámara real · adaptación de Holmium, Wikimedia Commons · CC BY-SA 3.0 | Foto de archivo, la demo no tiene cámara. Holmium, Wikimedia Commons, CC BY-SA 3.0, adaptada. |
| Foto, enlace | Cómo lee la IA un manómetro | Ver la lectura en Visión |
| Alarmas (nuevo) | | Sobrepresión en la línea 104. PI-104 8,0 bar, PT-104 8,01 bar. Límite 6,0. |
| Alarmas (nuevo) | | EXT-14 fuera de su soporte. Foto de la ronda, confianza 95 %. |
| Por dentro, subtítulo | Las mismas señales, vistas desde cada pieza | (se quita, con el título) |
| PLC | El autómata y sus 9 señales · S7 simulado · leyendo | S7 simulado, 9 señales |
| UNS | El árbol con todos los datos · 50 temas | 50 temas |
| MQTT | Los mensajes, según llegan · 46 mensajes/s | 46 mensajes/s |
| Histórico | Las series guardadas · guardando | Último dato hace 2 s |
| Arquitectura | Redes, servicios y permisos · 11 de 11 servicios | 11 de 11 servicios en marcha |
| Pie | Demo de andersein.com. La planta, el PLC, el robot y la cámara son simulados; el bus de datos, las reglas y la consola son reales. Fotos de Wikimedia Commons, cada una con su licencia. | Demo de andersein.com. La planta, el PLC y el robot son simulados y las fotos son de archivo. El broker MQTT, las reglas y esta consola funcionan de verdad. Fotos de Wikimedia Commons, con sus créditos en el repositorio. |
| Ayuda de «Planta simulada» | Todo lo que ves es una planta simulada | La planta, el PLC y el robot son simulados |
| Móvil, válvula | XV-104 · orden de cerrar, robot en camino | XV-104 · orden de cerrar, robot a 9 m |

### Visión

| Dónde | Antes | Después |
| --- | --- | --- |
| Entradilla | En cada ronda el robot fotografía siete puntos de la planta. Un modelo de IA lee cada foto y publica el valor en el bus de datos, junto a su confianza. | El robot hace una foto en cada uno de los 7 puntos de la ronda. Un modelo multimodal la lee y la lectura se publica por MQTT con su confianza. |
| Respuestas grabadas | La ronda del robot reproduce lecturas guardadas, sin llamar al modelo. Tu foto sí la lee Gemini en directo. | En la ronda no se llama al modelo, se usan lecturas guardadas. Si subes una foto, esa sí la lee Gemini. |
| Botón | Probar con mi foto | Subir una foto |
| Lista | Puntos de inspección | Puntos |
| Bajo la foto | Línea discontinua: otro instrumento, no se lee | A trazos, el otro manómetro. No se lee. |
| Foto de ejemplo | 5,3 bar · presión normal | 5,3 bar · normal |
| Gráfica | Las lecturas de este punto, frente al PLC · últimos 5 minutos | PI-104 y PT-104 · últimos 5 min |
| Lectura | Presión de la línea 104 | Manómetro de la línea 104 |
| Bloque | ¿Es de fiar? · Fiable · confianza del modelo | Confianza · La que da el modelo |
| Bloque | ¿Coincide con el PLC? | Foto y PLC |
| Filas | Visión · PI-104 | Foto · PI-104 |
| Veredicto | Coinciden. Diferencia de 0,01 bar, dentro de los ±0,2 bar que se le piden a una lectura de foto. Las dos superan el límite de 6,0. | Coinciden. Diferencia de 0,01 bar, tolerancia ±0,2. Las dos pasan de 6,0 bar. |
| Bloque | Qué vio el modelo | Respuesta del modelo |
| Cita | «La aguja del manómetro grande, a la derecha, señala 8 bar. El pequeño de su izquierda es otro instrumento.» | «El manómetro grande marca 8 bar. El pequeño de la izquierda es otro instrumento.» |
| Bajo la cita | Referencia del catálogo: 8,0 bar | Valor real de la foto: 8,0 bar |
| Bloque | Qué pasa después | Después |
| Paso 3 | Si las dos pasan de 6,0 bar, el robot recibe la orden de cerrar la XV-104 | Con las dos por encima de 6,0 bar, el robot recibe la orden de cerrar la XV-104 |
| Plegables | Instrucción y esquema enviados al modelo · Respuesta completa (JSON) | Instrucción y esquema · JSON de la respuesta |
| Sección | Prueba con tu foto · Te quedan 5 de 5 esta hora | Tu foto · Quedan 5 de 5 esta hora |
| Texto | Haz una foto a un manómetro o a un extintor y mira qué lee el modelo, con la misma instrucción que usa el robot. | Sube la foto de un manómetro o de un extintor. Se lee con la misma instrucción que usa el robot. |
| Aviso de privacidad | Tu foto se envía a Gemini (Google), que puede usarla. Aquí no se guarda. No subas caras, matrículas ni nada confidencial. | La foto se envía a Gemini (Google) y Google puede usarla. Aquí no se guarda. No subas fotos con personas ni con datos privados. |
| Zona de subida | Arrastra una foto aquí · Elegir una foto | Arrastra aquí la foto · Elegir foto |
| Sección | Cómo va la sesión · Desde que abriste la página · no es una evaluación del modelo | Esta sesión · Desde que abriste la página |
| Cifras | lecturas fiables · coinciden con la referencia · lecturas erróneas dadas por buenas | lecturas válidas · aciertan el valor real · fallos con confianza alta |
| Nota | La latencia no se muestra con respuestas grabadas: sería 0 ms y no diría nada del modelo. | Son 19 fotos, no vale como evaluación del modelo. Con respuestas grabadas tampoco hay latencia que medir. |

### Componentes

| Dónde | Antes | Después |
| --- | --- | --- |
| Título | Componentes y fichas de diseño | Componentes |
| Entradilla | Cada pieza en todos sus estados y en los dos temas. Lo normal es gris; el color solo aparece cuando algo no va bien, y siempre acompañado de una forma y un texto. | Todas las piezas, en cada estado. Lo normal va en gris. El rojo es alarma y el ámbar es aviso. El cian marca lo que se puede pulsar. |
| Paleta | Los contrastes están calculados con la fórmula de WCAG 2.2 sobre los valores hexadecimales, no a ojo. Texto: 4,5:1 como mínimo. Bordes de control y marcas de estado: 3:1. | Contraste calculado con la fórmula de WCAG 2.2. Mínimo 4,5:1 en texto y 3:1 en bordes y marcas. |
| Temas | Tema oscuro (por defecto) · Tema claro | Azul noche · Claro (opcional) |
| Ficha | Interacción: enlace, foco, acción | Lo que se pulsa |
| Marcas | Seis marcas, cada una con su forma. Se distinguen en escala de grises y por quien no percibe el rojo. La normalidad no lleva color. | Cada estado tiene su forma, así se distinguen también en gris. El estado normal no lleva color. |
| Simulado | Lo simulado se marca con trama y borde discontinuo, nunca con un color de estado. | Lo simulado lleva trama y borde a trazos, sin color de estado. |
| Tipografía | Inter (SIL OFL 1.1), servida desde la propia consola, con cifras tabulares. Seis tamaños en lugar de los doce actuales. Los identificadores de planta y los temas MQTT, en la monoespaciada del sistema. | Inter (SIL OFL 1.1) servida por la consola, con cifras tabulares. Seis tamaños, hoy hay doce. Las etiquetas de instrumento y los temas MQTT van en la monoespaciada del sistema. |
| Muestras de texto | Qué está pasando · Un PLC y una cámara miden la misma tubería. · La regla ordenó cerrar la válvula. robot-01 va hacia ella. | Último ciclo · Cada 6 minutos sube la presión. · La foto del PI-104 marca 8,0 bar. El PLC, 8,01. |
| Indicador | El valor siempre va con su etiqueta, su origen (PLC o visión), su edad y una barra analógica con la banda normal y el límite. Una lectura vieja se tacha y lo dice; nunca se queda en pantalla como si fuera de ahora. | Cada valor lleva etiqueta, origen (PLC o foto), edad y una barra con la banda normal y el límite. Una lectura vieja se tacha y pone de cuándo es. |
| Aviso de nivel | Cerca del límite de 90 % | A 6 puntos del límite, 90 % |
| Lectura caducada | Foto de hace 3 min: ya no cuenta | Foto vieja, caduca a los 45 s |
| Sin dato | No legible en la última foto | Foto no legible |
| Válvula sin dato | XV-104 · nadie la ha comprobado todavía | XV-104 · sin comprobar |
| Regla, pie | se disparó por última vez hoy a las 17:16 | última vez hoy, 17:16 |
| Foto | La caja es blanca con filete negro: se ve sobre cualquier foto y no usa un color de estado. El crédito y la licencia van siempre debajo. | Recuadro blanco con filete negro, para que se vea sobre cualquier foto. Debajo van el crédito y la licencia. |
| Sin foto | El robot aún no ha pasado por aquí. Próxima foto en unos 40 s | Sin foto todavía. El robot pasa en unos 40 s |
| Conexión | Si se corta la conexión, la consola lo dice arriba y todos los valores pasan a «caducada». Hoy solo cambia de color un punto de 8 px y la tarjeta sigue diciendo «Sin alarmas». | Si se corta la conexión sale una banda arriba y todos los valores pasan a caducados. Hoy solo cambia de color un punto de 8 px. |
| Reconectando | Reconectando… Los datos son de hace 12 s. | Reconectando. Datos de hace 12 s. |
| Sin conexión | Sin conexión con la planta. Lo que ves es de las 17:16:52. | Sin conexión. Datos de las 17:16:52. |
| Botones | Un solo color de acción, distinto de los de estado. Altura mínima de 40 px (32 px en la variante compacta, que cumple los 24 px de WCAG 2.5.8). Espaciado en múltiplos de 4; dos radios. | Un color para la acción, distinto de los de estado. Botones de 40 px de alto y 32 px el compacto (WCAG 2.5.8 pide 24). Espaciado en múltiplos de 4 y dos radios. |
| Barra de la maqueta | Maqueta de diseño · propuesta B · Datos de ejemplo, nada es en vivo. | Maqueta · Datos de ejemplo. |

Dos textos no dependen de la consola y siguen pendientes: la explicación del modelo, que en las respuestas
grabadas está en inglés (zona de visión), y el nombre de la regla, que sale de `config/rules.yaml` («Sobrepresión en la línea 104 confirmada por
visión y PLC») y en la maqueta va acortado.

## Maquetas

HTML autocontenido, sin red y sin dependencias, con la tipografía y la foto dentro. Se abren con doble clic.
Arriba llevan una barra para cambiar de estado y de tema.

| Maqueta | Qué enseña | Capturas (1280 y 390 px, densidad 2) |
| --- | --- | --- |
| [`maquetas/portada.html`](maquetas/portada.html) | La sobrepresión en curso (`?estado=alarma`) y en reposo (`?estado=normal`) | `capturas/maqueta-portada-alarma-*.png`, `maqueta-portada-reposo-*.png`, `maqueta-portada-alarma-claro-*.png` |
| [`maquetas/vision.html`](maquetas/vision.html) | La foto, su lectura y la comparación con el PLC | `capturas/maqueta-vision-*.png`, `maqueta-vision-claro-1280.png` |
| [`maquetas/componentes.html`](maquetas/componentes.html) | Fichas, marcas y cada componente en todos sus estados | `capturas/maqueta-componentes-*.png` |

Las capturas `*-390-primera-pantalla.png` son lo que se ve en un móvil sin desplazarse. Van comprimidas con
paleta para que ninguna pase de 400 kB. Las dos de componentes, además, van a densidad 1.

![Portada con la sobrepresión en curso](capturas/maqueta-portada-alarma-1280.png)

Los datos son de ejemplo. Las horas, los valores y las duraciones salen de una sesión de la demo del
10/12/2026, pero nada es en vivo.

## Principios

1. **La historia primero.** La portada dice en cinco segundos qué es esto, qué está pasando y qué se puede
   hacer. Las demás páginas son «por dentro».
2. **Gris por defecto.** Un valor normal es texto claro sobre el fondo. No hay color para «va bien».
3. **El color nunca va solo.** Cada estado anormal lleva forma, color y texto.
4. **Cada dato dice de dónde viene y de cuándo es.** Etiqueta del instrumento, origen (PLC o foto) y edad.
5. **Sin dato, sin foto y sin conexión tienen su propio aspecto.** Ninguno se pinta como normal.
6. **Lo simulado se dice.** En la cabecera de todas las páginas, con una trama.
7. **Un color de acción.** Enlaces, foco y el botón principal. No coincide con ningún color de estado.
8. **El móvil lleva el mismo contenido**, reordenado. Nada se desborda y todo lo que se pulsa mide al menos
   32 px, 40 o más lo principal.

## Fichas de diseño

### Paleta

El tema por defecto es azul noche, como en andersein.com. El claro es opcional y usa los mismos papeles.

| Ficha | Papel | Azul noche | Claro (opcional) |
| --- | --- | --- | --- |
| `--bg0` | Fondo de página | `#0b1119` | `#e3e5e8` |
| `--bg1` | Superficie (tarjeta) | `#121a25` | `#eff0f2` |
| `--bg2` | Superficie realzada | `#1a2431` | `#f8f9fa` |
| `--inset` | Hueco (pista, código) | `#070c13` | `#d7dade` |
| `--line1` | Separador | `#2a3545` | `#c9cdd3` |
| `--line2` | Borde de control | `#6b7a8f` | `#737b86` |
| `--ink1` | Texto y valores | `#e8edf3` | `#15181c` |
| `--ink2` | Texto secundario | `#a9b4c3` | `#414850` |
| `--ink3` | Metadatos | `#8a97a8` | `#555d67` |
| `--accent` | Lo que se pulsa | `#22d3ee` | `#0b647c` |
| `--onaccent` | Texto sobre el botón principal | `#06202a` | `#ffffff` |
| `--alarm` | Alarma | `#ff6b5f` | `#c3221c` |
| `--alarmbg` | Fondo de banda de alarma | `#3a1719` | `#f6d5d2` |
| `--onalarm` | Signo sobre alarma | `#1d0503` | `#ffffff` |
| `--warn` | Aviso | `#f0b429` | `#9a5800` |
| `--warnbg` | Fondo de banda de aviso | `#33290f` | `#f3e2b8` |
| `--onwarn` | Signo sobre aviso | `#1f1600` | `#ffffff` |
| `--nodata` | Sin dato / caducado | `#8a97a8` | `#555d67` |

No hay verde. Lo correcto no lleva marca, o lleva un visto gris cuando hay que decir «hecho» o «coincide».

El color de acción es el cian de andersein.com (`#22d3ee`), decidido por el director el 10/12/2026. Solo
significa «se puede pulsar»: enlaces, foco y el botón principal. El robot actuando sigue sin color. En el tema
claro va un cian oscuro (`#0b647c`), porque el de la web no da contraste sobre fondo claro.

### Contraste medido (WCAG 2.2)

Calculado con la fórmula de la norma sobre los valores de arriba. Texto, 4,5:1. Bordes de control y marcas de
estado, 3:1. **Los 30 pares pasan en los dos temas.** En azul noche el más justo es el texto de metadatos
sobre la superficie realzada (5,3:1).

| Par | Mínimo | Azul noche | Claro |
| --- | --- | --- | --- |
| `--ink1` sobre `--bg0` | 4,5:1 | 16,1:1 | 14,1:1 |
| `--ink1` sobre `--bg1` | 4,5:1 | 14,9:1 | 15,6:1 |
| `--ink1` sobre `--bg2` | 4,5:1 | 13,3:1 | 16,9:1 |
| `--ink2` sobre `--bg0` | 4,5:1 | 9,0:1 | 7,3:1 |
| `--ink2` sobre `--bg1` | 4,5:1 | 8,3:1 | 8,1:1 |
| `--ink2` sobre `--bg2` | 4,5:1 | 7,5:1 | 8,8:1 |
| `--ink3` sobre `--bg0` | 4,5:1 | 6,4:1 | 5,3:1 |
| `--ink3` sobre `--bg1` | 4,5:1 | 5,9:1 | 5,9:1 |
| `--ink3` sobre `--bg2` | 4,5:1 | 5,3:1 | 6,3:1 |
| `--ink3` sobre `--inset` | 4,5:1 | 6,6:1 | 4,8:1 |
| `--line2` sobre `--bg0` | 3:1 | 4,3:1 | 3,4:1 |
| `--line2` sobre `--bg1` | 3:1 | 4,0:1 | 3,8:1 |
| `--line2` sobre `--bg2` | 3:1 | 3,6:1 | 4,1:1 |
| `--accent` sobre `--bg0` | 4,5:1 | 10,5:1 | 5,3:1 |
| `--accent` sobre `--bg1` | 4,5:1 | 9,7:1 | 5,9:1 |
| `--accent` sobre `--bg2` | 4,5:1 | 8,7:1 | 6,4:1 |
| `--onaccent` sobre `--accent` | 4,5:1 | 9,3:1 | 6,7:1 |
| `--alarm` sobre `--bg0` | 3:1 | 6,8:1 | 4,7:1 |
| `--alarm` sobre `--bg1` | 3:1 | 6,3:1 | 5,2:1 |
| `--alarm` sobre `--bg2` | 3:1 | 5,6:1 | 5,6:1 |
| `--onalarm` sobre `--alarm` | 4,5:1 | 7,0:1 | 5,9:1 |
| `--ink1` sobre `--alarmbg` | 4,5:1 | 13,6:1 | 13,0:1 |
| `--alarm` sobre `--alarmbg` | 3:1 | 5,7:1 | 4,3:1 |
| `--warn` sobre `--bg0` | 3:1 | 10,2:1 | 4,4:1 |
| `--warn` sobre `--bg1` | 3:1 | 9,4:1 | 4,9:1 |
| `--warn` sobre `--bg2` | 3:1 | 8,4:1 | 5,3:1 |
| `--onwarn` sobre `--warn` | 4,5:1 | 9,6:1 | 5,6:1 |
| `--ink1` sobre `--warnbg` | 4,5:1 | 12,2:1 | 13,9:1 |
| `--warn` sobre `--warnbg` | 3:1 | 7,7:1 | 4,3:1 |
| `--nodata` sobre `--bg1` | 3:1 | 5,9:1 | 5,9:1 |

El color de estado va en la marca y en el borde o el fondo de una banda. El texto de al lado va siempre en
`--ink1`.

El foco es un contorno de 2 px en `--accent`. Necesita 3:1 contra lo que tiene detrás (WCAG 2.4.13 y 1.4.11).
Además de los tres fondos de la tabla, se ha medido sobre los otros sitios donde puede caer:

| Foco (`--accent`) sobre | Mínimo | Azul noche | Claro |
| --- | --- | --- | --- |
| `--inset` | 3:1 | 10,8:1 | 4,8:1 |
| `--alarmbg` (enlace de la banda de alarma) | 3:1 | 8,8:1 | 4,9:1 |
| `--warnbg` | 3:1 | 7,9:1 | 5,2:1 |

### Tipografía

- **Inter** 4.1 (SIL OFL 1.1), servida por la consola como subconjunto latino (78 kB en `woff2`, una fuente
  variable). Con la CSP actual basta `font-src 'self'`. Créditos: © The Inter Project Authors,
  <https://github.com/rsms/inter>.
- Cifras tabulares (`font-feature-settings: "tnum"`), para que los valores no bailen al actualizarse.
- Monoespaciada del sistema (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`) para etiquetas de
  instrumento, temas MQTT y código.

| Uso | Tamaño / peso | Ejemplo |
| --- | --- | --- |
| Valor destacado | 44 / 650 | 8,01 bar |
| Título de página | 28 / 650 | Visión |
| Título de sección | 20 / 600 | Último ciclo |
| Entradilla | 16 / 400 | Cada 6 minutos sube la presión. |
| Texto | 14 / 400 | La foto del PI-104 marca 8,0 bar. El PLC, 8,01. |
| Metadato | 12 / 400 | hace 9 s · confianza 95 % |

Seis tamaños, hoy hay doce. Nada por debajo de 12 px, tampoco dentro de las gráficas (hoy los rótulos del
plano bajan a 3 px en el móvil).

### Espaciado, radios, sombras y movimiento

- Espaciado en múltiplos de 4: 4, 8, 12, 16, 24, 32 y 48 px.
- Dos radios: 4 px (etiquetas, campos) y 8 px (tarjetas, botones).
- Las tarjetas se separan con un filete, sin sombra.
- Se mueve lo que informa: el puntero del indicador, la barra de avance del robot y el robot en el plano. Nada
  parpadea. Con `prefers-reduced-motion`, sin transiciones, como hoy.

## Estados

Seis marcas, cada una con su forma. Están en la maqueta de componentes.

| Estado | Marca | Cuándo | Qué se ve |
| --- | --- | --- | --- |
| **Normal** | ninguna (un aro gris en listas) | El valor está dentro de sus límites | Texto en `--ink1` |
| **Aviso** | triángulo ámbar con «!» | Algo que mirar, sin acción automática: un extintor fuera de su soporte, el nivel cerca del límite | Marca junto al valor y el motivo |
| **Alarma** | cuadrado rojo con «!» | Una regla con orden se ha disparado, o el PLC marca alarma | Marca junto al valor, puntero del indicador en rojo y banda arriba en todas las páginas |
| **Lectura caducada** | reloj gris | El dato es más viejo que lo que acepta la regla (hoy, 45 s para la foto y 30 s para el PLC). Si la señal no tiene regla, tres veces su periodo de publicación | Valor tachado y en gris, puntero a trazos y el texto «Foto vieja, caduca a los 45 s» |
| **Sin dato** | rombo a trazos con «?» | No hay lectura: foto ilegible, punto sin visitar | Raya en lugar de valor, pista a trazos y el motivo |
| **Hecho / coincide** | visto gris | Un paso terminado, dos medidas que coinciden | Sin color |

Y dos que no son del proceso:

- **Simulado**: etiqueta con borde a trazos y trama diagonal. «Planta simulada» va fija en la cabecera y
  «Respuestas grabadas» en Visión cuando no se llama al modelo.
- **Sin conexión**: banda arriba («Sin conexión. Datos de las 17:16:52.») y todos los valores pasan a
  caducados. Mientras reconecta, banda gris con los segundos que lleva. La lista de alarmas deja de decir «Sin
  alarmas» y pone «No se sabe».

El extintor fuera de su soporte baja de alarma a **aviso**. No ordena nada y no debe pesar lo mismo que la
sobrepresión. Toca la configuración de reglas (zona de planta). Mientras tanto la consola puede distinguir las
reglas con orden de las que no la tienen.

## Componentes

Todos están en `maquetas/componentes.html`, en cada estado.

![Componentes](capturas/maqueta-componentes-1280.png)

- **Indicador de señal.** Etiqueta (`PT-104`), nombre, origen, valor con unidad, barra con la banda normal, el
  límite de alarma y el de rearme, el motivo y la edad.
- **Estado de válvula.** Símbolo hueco si está abierta y relleno si está cerrada, a trazos con una orden en
  curso o sin dato. Siempre con la palabra («ABIERTA», «CERRADA») y con quién y cuándo. Hoy la válvula cerrada
  es un triángulo ámbar y parece un aviso.
- **Tarjeta de regla.** Se conserva la frase actual. Cada condición es una pastilla con el valor en vivo y su
  edad («PI-104 > 6,0 bar · foto · 8,0 · hace 9 s») y un visto cuando se cumple. Activa, filete rojo a la
  izquierda y marca de alarma con su tiempo.
- **Línea de tiempo.** Cinco pasos numerados. Cada uno con título, dato en grande, una frase corta y la hora.
  Tres estados: hecho, en curso (resaltado, con barra de avance) y pendiente.
- **Foto con su lectura.** Recuadro blanco con filete negro y, a trazos, el instrumento que no se lee. Debajo,
  el valor, la confianza y el crédito con la licencia y «Foto de archivo, la demo no tiene cámara». Sin foto,
  un recuadro a trazos que lo dice.
- **Gráfica.** El PLC es una línea y las fotos son puntos con su margen de ±0,2 bar. Los pasos van numerados
  sobre el eje del tiempo, con los mismos números que la línea de tiempo.
- **Esquema de la línea 104.** Tubería en gris del colector a la unidad 2, con la válvula, los tres
  instrumentos, el depósito y la bomba en su orden real. Debajo, el pasillo con el robot. Con una orden en
  curso, una línea a trazos lleva del robot a la válvula. La alarma es una marca junto al valor.
- **Alarmas activas.** Marca, qué pasa, el dato y hace cuánto. Primero las alarmas y luego los avisos.
- **Aviso de ciclo.** Junto al botón de provocar la sobrepresión: cuándo empieza la siguiente o cuánto lleva
  la que está en curso.
- **Banda de estado.** Bajo la cabecera, en todas las páginas, solo con algo anormal: «Alarma · Sobrepresión en
  la línea 104 · Paso 4 de 5 · robot-01 va a cerrar la XV-104».
- **Botones.** Principal (color de acción), secundario (borde), compacto (32 px) y deshabilitado. Uno
  principal por pantalla.

## La portada

De arriba abajo:

1. **Cabecera.** Planta 1 · Línea 104, las cuatro secciones de la historia (Historia, Planta, Visión, Reglas)
   y, aparte y más discretas, las cinco de «por dentro». A la derecha, «Planta simulada» y la conexión.
2. **Banda de alarma**, si la hay.
3. **Titular, entradilla y botón** («Provocar una sobrepresión») con el aviso del siguiente ciclo. Durante el
   ciclo el botón se desactiva y dice cuánto lleva. Al lado, la presión de la línea como indicador grande.
4. **Los cinco pasos.** En curso, «Ahora · Paso 4 de 5». En reposo, «Último ciclo · Hoy, 17:14 · duró
   2 min 42 s». De la regla a la válvula cerrada pasan 13 s en la sesión capturada. Si no se queda escrito,
   casi nadie lo ve.
5. **Gráfica y esquema** a la izquierda, **foto y alarmas** a la derecha.
6. **Por dentro.** Cinco accesos en una fila, cada uno con un dato en vivo.
7. **Pie.** Qué es simulado, qué funciona de verdad y de dónde son las fotos.

![Portada en reposo](capturas/maqueta-portada-reposo-1280.png)

Salen de la portada el diagrama de arquitectura y el plano completo de la planta. Se quedan en sus páginas. A
580 px el plano no se lee.

## Visión

![Visión](capturas/maqueta-vision-1280.png)

- Abre en **PI-104**, el manómetro de la historia.
- Tres columnas: los siete puntos con su última lectura, la foto con sus casos y la lectura.
- La lectura, por orden: el valor con su marca, la confianza con el mínimo marcado, la foto y el PLC sobre la
  misma escala con su diferencia y la tolerancia, la respuesta del modelo, qué pasa después (tema del UNS,
  regla y orden) y el detalle técnico plegado.
- Bajo la foto, las lecturas de ese punto y el PLC en el tiempo.
- «Respuestas grabadas» se dice arriba con la etiqueta de simulación. Con ellas no se enseña la latencia.
- «Tu foto» es una zona para soltar la imagen, con el aviso de privacidad a la vista.
- «Esta sesión»: cuatro cifras y la tabla por punto.

## Móvil

![Primera pantalla en móvil](capturas/maqueta-portada-alarma-390-primera-pantalla.png)

- Barra de cinco pestañas abajo (Historia, Planta, Visión, Reglas, Más), de 56 px de alto. «Más» abre las
  cinco de «por dentro».
- La cabecera se queda en una línea: planta, «Planta simulada» y conexión.
- La banda de alarma se queda pegada arriba al desplazarse.
- Los pasos van en vertical, con la hora arriba a la derecha.
- Las gráficas tienen una versión estrecha con el texto a 12 px.
- En lugar del esquema van dos indicadores, el manómetro y la válvula.
- En Visión, los puntos son una fila deslizable y el orden es foto, lectura y gráfica.
- Medido a 390 px en las tres maquetas, en los dos temas y en los dos estados de la portada: `scrollWidth` de
  390 px y ningún elemento fuera, con y sin emulación de móvil.

## Lo que no cambia

- El plano de la planta, las frases de las reglas, el árbol UNS, el terminal MQTT y las gráficas del PLC. Solo
  cambian de fichas y ganan edad y marcas de estado.
- La web sigue siendo React con una hoja de estilos, sin dependencias nuevas.
- Los contratos MQTT.

## Plan para la consola

Pasos pequeños, cada uno un PR de `plant-console` con su criterio de aceptación. Los cinco primeros no cambian
la estructura de ninguna página y arreglan lo que se mide.

| # | PR | Criterio de aceptación |
| --- | --- | --- |
| 1 | **Fichas y tipografía.** Variables nuevas en `styles.css` (con alias de los nombres viejos), Inter servida por la consola, seis tamaños | Ningún color literal fuera de `:root`. La prueba de contraste de los 30 pares pasa. La fuente se carga desde el propio origen con la CSP actual |
| 2 | **Marcas de estado y edad del dato.** Componente de marca y función de «caducada» (plazo de la regla o tres periodos). En las filas de «Línea 104», el manómetro del plano y las cifras de la portada | Una lectura de foto de más de 45 s se pinta como caducada y nunca en rojo. El valor lleva su edad |
| 3 | **Sin conexión.** Banda arriba y todos los valores caducados. Fuera «Sin alarmas» sin datos | Con el WebSocket cortado no sale ninguna insignia de estado correcto y sí la banda |
| 4 | **Móvil sin desbordes.** Barra de pestañas, tablas con desplazamiento propio, objetivos de 40 px | A 390 px, en las 9 páginas, `scrollWidth` igual a `innerWidth` y ningún elemento fuera. Ningún control por debajo de 24 px |
| 5 | **Idioma y textos.** Los textos de la tabla de «Textos», nombres legibles («Fuera de soporte»), decimales con coma con una sola función de formato | La prueba busca la lista de textos en inglés de la auditoría y no encuentra ninguno |
| 6 | **Indicador de señal y válvula** como componentes, en Planta y PLC. El límite se lee de la regla | Los estados coinciden con la maqueta de componentes |
| 7 | **Portada nueva**: el titular decidido, botón con el aviso de ciclo, pasos en curso, gráfica, foto, esquema de la línea y alarmas activas | A los 5 s de provocar la sobrepresión la portada dice en texto qué paso va. Con el ciclo acabado, los pasos siguen visibles. El aviso de ciclo sale de `/api/escenario` |
| 8 | **Último ciclo.** La portada lo enseña a quien llega después (dependencia 1) | Recargar la página después de un ciclo lo sigue enseñando, con sus horas |
| 9 | **Banda de alarma** en todas las páginas | Con una regla con orden activa, la banda sale en las 9 páginas y enlaza a la portada |
| 10 | **Visión nueva**: abre en PI-104, foto y PLC, respuestas grabadas, zona de subida | La página enseña la diferencia entre foto y PLC y si entra en tolerancia. El aviso de Gemini se ve sin desplazarse dentro de su tarjeta |
| 11 | **Tarjeta de regla** con las condiciones en vivo | Con la regla en reposo se ve el valor de cada condición y cuál no se cumple |
| 12 | **Tema claro** (opcional) | Las mismas pruebas de contraste pasan con `data-tema="claro"` |

Cada PR lleva capturas de antes y después a 1280 y 390 px.

## Dependencias con otras zonas

1. **El último ciclo** (PR 8). La consola necesita saber cuándo empezó y acabó el último ciclo y las horas de
   sus pasos aunque el navegador no estuviera abierto. O lo reconstruye su servidor de los mensajes retenidos,
   o lo lee del historian. Lo decide el maestro con consola y planta. Si toca la API, es un contrato.
2. **Explicación del modelo en castellano** (zona de visión): pedirla en castellano en la instrucción y
   regrabar las respuestas. Mientras tanto la consola no la traduce.
3. **Extintores como aviso** (zona de planta): distinguir en las reglas las que ordenan algo de las que no.
4. **Grafana** (zona de operación): mismo fondo, idioma y decimales que la consola en el panel incrustado.
5. **Miniaturas en negro** en «Últimas lecturas»: la consola tiene que mirar la causa antes del PR 10.

El aviso del siguiente ciclo no depende de nadie. La consola ya tiene `fase_s`, `ciclo_s` y `perturbacion_s`.

## Qué es gusto y qué se mide

- **Se mide**: la edad del dato, el estado sin conexión, los desbordes en móvil, los contrastes, los objetivos
  táctiles, el idioma y que la portada diga en texto qué pasa. Son los PR 1 a 5 y el 7.
- **Decidido por el director (10/12/2026)**: fondo azul noche, portada de B con el esquema, las alarmas y el
  aviso de ciclo de A, reglas de color de B, el titular «Sobrepresión en la línea 104, paso a paso» y el cian
  `#22d3ee` como color de acción.
- **Sigue siendo gusto**: no usar verde.

## Créditos y licencias

- Tipografía: Inter 4.1, © The Inter Project Authors, SIL Open Font License 1.1.
- Foto de las maquetas: adaptación de *Manometers at a pressure control station.JPG*, de Holmium, CC BY-SA 3.0,
  Wikimedia Commons. Es la misma `pi-104_8.0.jpg` del catálogo de la demo (`dataset/fotos/CREDITOS.md`),
  reducida de tamaño. Las maquetas que la incluyen se distribuyen bajo esa misma licencia en lo que toca a la
  foto.
- Iconos y símbolos: dibujados para estas maquetas.
- Las maquetas no cargan nada de internet.
