# Propuesta de diseño B: «el parte del incidente» (10/12/2026)

Segunda propuesta para la consola, hecha sin leer la primera. Parte de `auditoria.md` y `referencias.md`. La
comparación con la propuesta anterior está en `comparacion.md`.

**En dos frases**: la portada deja de ser un índice de aplicaciones y pasa a ser el parte de un incidente, con
sus cinco pasos, sus horas y sus pruebas, que se queda en pantalla cuando el incidente acaba. Todo lo normal va
en gris; el color solo aparece cuando algo va mal, siempre con una forma y un texto, y un dato viejo o sin
conexión se dice en lugar de pintarse como bueno.

## Maquetas

HTML autocontenido (sin red, sin dependencias, con la tipografía y la foto incrustadas). Se abren con doble
clic. Arriba llevan una barra para cambiar de estado y de tema.

| Maqueta | Qué enseña | Capturas (1280 px y 390 px, densidad 2) |
| --- | --- | --- |
| [`maquetas/portada.html`](maquetas/portada.html) | La historia en curso (`?estado=alarma`) y en reposo (`?estado=normal`) | `capturas/maqueta-portada-alarma-*.png`, `maqueta-portada-reposo-*.png`, `maqueta-portada-alarma-claro-*.png` |
| [`maquetas/vision.html`](maquetas/vision.html) | La foto, su lectura y la comparación con el PLC | `capturas/maqueta-vision-*.png`, `maqueta-vision-claro-1280.png` |
| [`maquetas/componentes.html`](maquetas/componentes.html) | Fichas, marcas de estado y cada componente en todos sus estados y en los dos temas | `capturas/maqueta-componentes-*.png` |

Las capturas `*-390-primera-pantalla.png` enseñan lo que se ve en un móvil sin desplazarse.

![Portada con la sobrepresión en curso](capturas/maqueta-portada-alarma-1280.png)

Los datos de las maquetas son de ejemplo, tomados de una sesión real de la demo (horas, valores y duraciones
de la captura del 10/12/2026), pero nada es en vivo.

## Principios

1. **La historia primero.** La portada responde en cinco segundos a tres preguntas: qué es esto, qué está
   pasando y qué puedo hacer. Las demás páginas son «por dentro».
2. **Gris por defecto.** Un valor normal es texto claro sobre gris. Nada de cian para decir «va bien».
3. **El color nunca va solo.** Cada estado anormal lleva forma, color y texto. Tiene que entenderse impreso
   en blanco y negro.
4. **Cada dato dice de dónde viene y de cuándo es.** Etiqueta del instrumento, origen (PLC o visión) y edad.
   Un dato viejo se marca como viejo.
5. **«No lo sé» no es «todo bien».** Sin dato, sin foto y sin conexión tienen su propio aspecto.
6. **Lo simulado se dice siempre.** En la cabecera de todas las páginas, con una trama, no con un color.
7. **Un solo color de acción.** Enlaces, foco y el botón principal. No coincide con ningún color de estado.
8. **El móvil no es una versión recortada.** Mismo contenido, reordenado; nada se desborda; todo lo que se
   pulsa mide al menos 32 px, y 40 o más lo principal.

## Fichas de diseño

### Paleta

Dos temas con los mismos papeles. El oscuro es el de por defecto (continuidad con andersein.com y con Grafana);
el claro sigue `prefers-color-scheme` o un conmutador. El fondo es grafito neutro, no azul: así el rojo y el
ámbar no compiten con ningún otro tono.

| Ficha | Papel | Oscuro | Claro |
| --- | --- | --- | --- |
| `--bg0` | Fondo de página | `#0f1113` | `#e3e5e8` |
| `--bg1` | Superficie (tarjeta) | `#17191c` | `#eff0f2` |
| `--bg2` | Superficie realzada | `#202328` | `#f8f9fa` |
| `--inset` | Hueco (pista, código) | `#0a0b0d` | `#d7dade` |
| `--line1` | Separador decorativo | `#2b2f35` | `#c9cdd3` |
| `--line2` | Borde de control | `#6e7681` | `#737b86` |
| `--ink1` | Texto y valores | `#eceef1` | `#15181c` |
| `--ink2` | Texto secundario | `#b6bcc4` | `#414850` |
| `--ink3` | Metadatos | `#8d95a0` | `#555d67` |
| `--accent` | Interacción | `#8fb4ff` | `#1d4fc4` |
| `--onaccent` | Texto sobre interacción | `#0b1326` | `#ffffff` |
| `--alarm` | Alarma | `#ff6b5f` | `#c3221c` |
| `--alarmbg` | Fondo de banda de alarma | `#3a1614` | `#f6d5d2` |
| `--onalarm` | Signo sobre alarma | `#1d0503` | `#ffffff` |
| `--warn` | Aviso | `#f0b429` | `#9a5800` |
| `--warnbg` | Fondo de banda de aviso | `#33270a` | `#f3e2b8` |
| `--onwarn` | Signo sobre aviso | `#1f1600` | `#ffffff` |
| `--nodata` | Sin dato / caducado | `#8d95a0` | `#555d67` |

No hay verde. «Correcto» no necesita color: es la ausencia de marca, o un visto en gris cuando hay que decir
«hecho» o «coincide».

### Contraste medido (WCAG 2.2)

Calculado con la fórmula de la norma sobre los valores de arriba. Texto: 4,5:1. Bordes de control y marcas de
estado: 3:1. Los 30 pares cumplen en los dos temas; el más justo es el texto de metadatos sobre un hueco en
tema claro (4,8:1).

| Par | Mínimo | Oscuro | Claro |
| --- | --- | --- | --- |
| `--ink1` sobre `--bg0` | 4,5:1 | 16,3:1 | 14,1:1 |
| `--ink1` sobre `--bg1` | 4,5:1 | 15,2:1 | 15,6:1 |
| `--ink1` sobre `--bg2` | 4,5:1 | 13,6:1 | 16,9:1 |
| `--ink2` sobre `--bg0` | 4,5:1 | 9,9:1 | 7,3:1 |
| `--ink2` sobre `--bg1` | 4,5:1 | 9,2:1 | 8,1:1 |
| `--ink2` sobre `--bg2` | 4,5:1 | 8,2:1 | 8,8:1 |
| `--ink3` sobre `--bg0` | 4,5:1 | 6,3:1 | 5,3:1 |
| `--ink3` sobre `--bg1` | 4,5:1 | 5,8:1 | 5,9:1 |
| `--ink3` sobre `--bg2` | 4,5:1 | 5,2:1 | 6,3:1 |
| `--ink3` sobre `--inset` | 4,5:1 | 6,5:1 | 4,8:1 |
| `--line2` sobre `--bg0` | 3:1 | 4,1:1 | 3,4:1 |
| `--line2` sobre `--bg1` | 3:1 | 3,8:1 | 3,8:1 |
| `--line2` sobre `--bg2` | 3:1 | 3,4:1 | 4,1:1 |
| `--accent` sobre `--bg0` | 4,5:1 | 9,1:1 | 5,6:1 |
| `--accent` sobre `--bg1` | 4,5:1 | 8,5:1 | 6,2:1 |
| `--accent` sobre `--bg2` | 4,5:1 | 7,6:1 | 6,7:1 |
| `--onaccent` sobre `--accent` | 4,5:1 | 8,9:1 | 7,1:1 |
| `--alarm` sobre `--bg0` | 3:1 | 6,8:1 | 4,7:1 |
| `--alarm` sobre `--bg1` | 3:1 | 6,3:1 | 5,2:1 |
| `--alarm` sobre `--bg2` | 3:1 | 5,6:1 | 5,6:1 |
| `--onalarm` sobre `--alarm` | 4,5:1 | 7,0:1 | 5,9:1 |
| `--ink1` sobre `--alarmbg` | 4,5:1 | 13,8:1 | 13,0:1 |
| `--alarm` sobre `--alarmbg` | 3:1 | 5,8:1 | 4,3:1 |
| `--warn` sobre `--bg0` | 3:1 | 10,2:1 | 4,4:1 |
| `--warn` sobre `--bg1` | 3:1 | 9,4:1 | 4,9:1 |
| `--warn` sobre `--bg2` | 3:1 | 8,5:1 | 5,3:1 |
| `--onwarn` sobre `--warn` | 4,5:1 | 9,6:1 | 5,6:1 |
| `--ink1` sobre `--warnbg` | 4,5:1 | 12,6:1 | 13,9:1 |
| `--warn` sobre `--warnbg` | 3:1 | 7,8:1 | 4,3:1 |
| `--nodata` sobre `--bg1` | 3:1 | 5,8:1 | 5,9:1 |

Regla de uso: el color de estado va en la **marca** y en el borde o el fondo de una banda. El texto que lo
acompaña va siempre en `--ink1`. Así el ámbar, que en tema claro no da contraste como texto, nunca tiene que
serlo (en claro se usa un ámbar oscuro, `#9a5800`, para la marca).

### Tipografía

- **Inter** 4.1 (SIL OFL 1.1), servida por la propia consola como subconjunto latino (78 kB en `woff2`, una
  sola fuente variable). Con la CSP actual basta `font-src 'self'`. Créditos: © The Inter Project Authors,
  <https://github.com/rsms/inter>.
- Cifras tabulares activadas (`font-feature-settings: "tnum"`): los valores no bailan al actualizarse.
- Monoespaciada **del sistema** (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`), solo para
  etiquetas de instrumento, temas MQTT y código. No hace falta servir una segunda fuente.

| Uso | Tamaño / peso | Ejemplo |
| --- | --- | --- |
| Valor destacado | 44 / 650 | 8,01 bar |
| Título de página | 28 / 650 (36 en el titular de la portada) | Visión |
| Título de sección | 20 / 600 | Qué está pasando |
| Entradilla | 16 / 400 | Un PLC y una cámara miden la misma tubería. |
| Texto | 14 / 400 | La regla ordenó cerrar la válvula. |
| Metadato | 12 / 400 | hace 9 s · confianza 95 % |

Seis tamaños en lugar de doce. Nada por debajo de 12 px, tampoco dentro de los SVG (hoy los rótulos del plano
bajan a 3 px en el móvil).

### Espaciado, radios, sombras y movimiento

- Espaciado en múltiplos de 4: 4, 8, 12, 16, 24, 32 y 48 px.
- Dos radios: 4 px (etiquetas, campos) y 8 px (tarjetas, botones).
- Sin sombras en las tarjetas: se separan con un filete. Una sola sombra, para ventanas superpuestas.
- Movimiento: solo el que informa (el puntero del indicador, la barra de avance del robot, el robot en el
  plano). Nada parpadea. Con `prefers-reduced-motion`, sin transiciones, como hoy.

## Estados

Seis marcas, cada una con su forma. Están en la maqueta de componentes, en los dos temas.

| Estado | Marca | Cuándo | Qué se ve |
| --- | --- | --- | --- |
| **Normal** | ninguna (o un aro gris en listas) | El valor está dentro de sus límites | Texto en `--ink1`, sin color |
| **Aviso** | triángulo ámbar con «!» | Algo que mirar, sin acción automática: extintor fuera de su soporte, nivel cerca del límite | Marca junto al valor y texto que dice por qué |
| **Alarma** | cuadrado rojo con «!» | Una regla con actuación se ha disparado, o el PLC marca alarma | Marca junto al valor, puntero del indicador en rojo y banda arriba en todas las páginas |
| **Lectura caducada** | reloj gris | El dato es más viejo que lo que la regla acepta (hoy, 45 s para visión y 30 s para el PLC) | Valor tachado y en gris, puntero discontinuo y el texto «Foto de hace 3 min: ya no cuenta» |
| **Sin dato** | rombo discontinuo con «?» | No hay lectura: foto ilegible, punto sin visitar | Raya en lugar de valor, pista discontinua y el motivo |
| **Hecho / coincide** | visto gris | Un paso de la historia terminado, dos medidas que coinciden | Sin color |

Y dos que no son del proceso:

- **Simulado**: etiqueta con borde discontinuo y trama diagonal. «Planta simulada» va fija en la cabecera;
  «Respuestas grabadas» en Visión cuando el modelo no se llama de verdad. No usa color de estado.
- **Sin conexión**: banda arriba («Sin conexión con la planta. Lo que ves es de las 17:16:52») y **todos** los
  valores pasan a «caducada». Mientras reconecta, banda gris con los segundos que lleva. Las insignias de «Sin
  alarmas» desaparecen: sin datos no se puede afirmar.

Cambio de criterio sobre hoy: el extintor fuera de su soporte baja de alarma a **aviso**. No dispara ninguna
actuación y no debe pesar lo mismo que la sobrepresión. Es una decisión de producto que toca la configuración
de reglas (zona de planta); la consola puede empezar distinguiendo «regla con orden» de «regla sin orden».

## Componentes

Todos están dibujados, en todos sus estados, en `maquetas/componentes.html`.

![Componentes](capturas/maqueta-componentes-1280.png)

- **Indicador de señal.** Etiqueta (`PT-104`), nombre, origen (PLC o Visión), valor con unidad, barra analógica
  con la banda normal, el límite de alarma y el de rearme, el motivo en una línea y la edad. Sustituye a las
  filas «Presión, PLC PT-104 … 4,22 bar» y a las cifras sueltas de la portada.
- **Estado de válvula.** Símbolo de válvula hueco si está abierta y relleno si está cerrada, discontinuo con
  una orden en curso o sin dato. Siempre con la palabra en mayúsculas («ABIERTA», «CERRADA») y con quién y
  cuándo: «por robot-01 a las 17:16:45». Hoy la válvula cerrada es un triángulo ámbar: parece un aviso.
- **Tarjeta de regla.** La frase actual se conserva, y cada condición pasa a ser una pastilla con el valor en
  vivo y su edad («PI-104 > 6,0 bar · visión · 8,0 · hace 9 s») y un visto cuando se cumple. Se ve por qué ha
  saltado, o qué falta para que salte. Activa: filete rojo a la izquierda y marca de alarma con su tiempo.
- **Línea de tiempo de la historia.** Cinco pasos numerados. Cada uno: título, el dato que lo prueba en grande,
  una frase y la hora. Tres estados: hecho (número relleno), en curso (resaltado, con barra de avance) y
  pendiente (en gris, diciendo qué se espera).
- **Foto con su lectura.** Caja blanca con filete negro (se ve sobre cualquier foto y no usa colores de
  estado); la caja de «otro instrumento» en discontinuo; debajo, el valor, la confianza y siempre el crédito
  con la licencia y la frase «Foto del catálogo de la demo, no de una cámara real». Si no hay foto: un
  recuadro discontinuo que lo dice, no un rectángulo negro.
- **Gráfica.** La serie del PLC es una **línea** (medida continua) y la de visión son **puntos con su margen
  de ±0,2 bar** (una lectura por foto). Se distinguen por la forma, no por el color. Los pasos de la historia
  van como marcas numeradas sobre el eje del tiempo, con los mismos números que la línea de tiempo.
- **Banda de estado.** Bajo la cabecera, en todas las páginas, solo cuando hay algo anormal: «Alarma ·
  Sobrepresión en la línea 104 · Paso 4 de 5: el robot va a cerrar la XV-104». Quien está en UNS o en MQTT se
  entera de que la historia ha empezado.
- **Botones.** Principal (color de acción), secundario (borde), compacto (32 px) y deshabilitado. Uno solo
  principal por pantalla.

## La portada

Orden, de arriba abajo:

1. **Cabecera.** Planta 1 · Línea 104; las cuatro secciones de la historia (Historia, Planta, Visión, Reglas)
   y, separadas y más discretas, las cinco de «por dentro» (PLC, UNS, MQTT, Histórico, Arquitectura). A la
   derecha, «Planta simulada» y el estado de la conexión.
2. **Banda de alarma**, si la hay.
3. **Titular y acción.** «De una foto a una válvula cerrada, sin intervención humana», tres líneas que
   explican el mecanismo y **un** botón: «Provocar una sobrepresión», con lo que va a pasar («Dura unos 3
   minutos… Es una perturbación simulada»). Durante el episodio el botón se desactiva y dice cuánto lleva. Al
   lado, la presión de la línea como indicador grande.
4. **La historia.** En curso: «Qué está pasando · Paso 4 de 5». En reposo: «La última vez · Hoy a las 17:14 ·
   duró 2 min 42 s», con los cinco pasos y sus horas. La historia real dura segundos (de la regla a la válvula
   cerrada, 13 s en la sesión capturada): si no se queda escrita, casi nadie la ve.
5. **La prueba.** A la izquierda, la presión de los últimos cinco minutos con los pasos marcados y, debajo, un
   esquema de la línea (PT-104, PI-104 con su cámara, XV-104 y el robot). A la derecha, la foto que leyó el
   robot, su lectura y si coincide con el PLC.
6. **Por dentro.** Cinco puertas, cada una con una frase que dice qué es y un dato en vivo.
7. **Pie.** Qué es simulado y qué es real, y de dónde son las fotos.

![Portada en reposo](capturas/maqueta-portada-reposo-1280.png)

Qué sale de la portada: el diagrama de arquitectura (se queda en su página, enlazado desde «Por dentro») y el
plano completo de la planta (se queda en «Planta», donde cabe a un tamaño legible). En su lugar va un esquema
de la línea 104 con solo los tres instrumentos de la historia. El plano es lo mejor de la consola, pero a
580 px no se lee; la portada necesita que se entienda la historia, no toda la planta.

## Visión

![Visión](capturas/maqueta-vision-1280.png)

- Abre en **PI-104**, el manómetro de la historia, no en el primero por orden alfabético.
- Tres columnas: los siete puntos con su última lectura, su marca y su edad; la foto grande con sus casos del
  catálogo; y la lectura.
- La lectura contesta, en este orden, a lo que un visitante se pregunta:
  1. **¿Qué ha leído?** «8,0 bar», con su marca de alarma.
  2. **¿Es de fiar?** La confianza en una barra con el mínimo exigido marcado.
  3. **¿Coincide con el PLC?** Los dos valores sobre la misma escala, la diferencia y la tolerancia. Es la
     pieza que hoy falta y la que sostiene la historia.
  4. **¿Qué vio el modelo?** Su explicación, en castellano.
  5. **¿Qué pasa después?** El tema del UNS donde se publica, la regla que lo usa y la orden que puede salir.
  6. El detalle técnico (instrucción, esquema, JSON), plegado.
- Bajo la foto, las lecturas de ese punto frente al PLC en el tiempo.
- **«Respuestas grabadas»** se dice arriba con la etiqueta de simulación. Con ellas no se enseña la latencia
  (serían «0 ms»).
- **Prueba con tu foto** pasa a ser una zona para soltar la imagen, con el aviso de privacidad visible y en
  marca de aviso: «Tu foto se envía a Gemini (Google), que puede usarla. Aquí no se guarda».
- **Cómo va la sesión**: cuatro cifras en lenguaje llano («17 de 19 lecturas fiables», «0 lecturas erróneas
  dadas por buenas») y la tabla por punto.

## Móvil

![Primera pantalla en móvil](capturas/maqueta-portada-alarma-390-primera-pantalla.png)

- La navegación principal baja a una barra de cinco pestañas (Historia, Planta, Visión, Reglas, Más), con
  objetivos de 56 px. «Más» abre las cinco de «por dentro».
- La cabecera se queda en una línea: planta, «Planta simulada» y conexión.
- La banda de alarma se queda pegada arriba al desplazarse.
- La historia pasa a vertical, con el paso en curso resaltado.
- Las gráficas tienen una versión estrecha con el texto al mismo tamaño (no se encoge el SVG).
- El esquema de la línea se sustituye por dos indicadores (manómetro y válvula).
- En Visión, los puntos son una fila deslizable de pastillas y el orden es foto, lectura, gráfica.
- Comprobado en las maquetas a 390 px: ninguna página se desborda en horizontal.

## Lo que no cambia

- El plano de la planta, las frases de las reglas, el árbol UNS, el terminal MQTT y las gráficas del PLC se
  conservan. Solo cambian de fichas (color, tipografía, estados) y ganan edad y marcas de estado.
- La arquitectura de la web: sigue siendo React con una hoja de estilos y sin dependencias nuevas.
- Los contratos MQTT. Lo único nuevo que hace falta del servidor está en «Dependencias».

## Plan para la consola

Pasos pequeños, cada uno un PR de `plant-console` con su criterio de aceptación. Los cinco primeros no cambian
la estructura de ninguna página: son los que arreglan lo medible.

| # | PR | Criterio de aceptación |
| --- | --- | --- |
| 1 | **Fichas y tipografía.** Variables nuevas en `styles.css`, Inter servida por la consola, seis tamaños | Ningún color literal fuera de `:root`; la prueba de contraste (los 30 pares) pasa; la fuente se carga desde el propio origen con la CSP actual |
| 2 | **Marcas de estado y edad del dato.** Componente de marca y utilidad de «caducada» (umbral por origen). Se aplica a las filas de «Línea 104», al manómetro del plano y a las cifras de la portada | Prueba: una lectura de visión de más de 45 s se pinta como caducada y nunca en rojo; el valor lleva su edad |
| 3 | **Sin conexión.** Banda arriba y todos los valores caducados; fuera «Sin alarmas» sin datos | Prueba con el WebSocket cortado: no aparece ninguna insignia de estado correcto y sí la banda |
| 4 | **Móvil sin desbordes.** Barra de pestañas inferior, tablas con desplazamiento propio, objetivos de 40 px | Prueba a 390 px en las 9 páginas: `scrollWidth` igual a `innerWidth`; ningún control por debajo de 24 px |
| 5 | **Idioma.** Castellano en todos los textos propios, nombres legibles («Fuera de soporte»), decimales con coma en toda la consola | Prueba que busca la lista de textos en inglés de la auditoría y no encuentra ninguno |
| 6 | **Indicador de señal y válvula** como componentes, usados en Planta y PLC | Los seis estados dibujados coinciden con la maqueta de componentes |
| 7 | **Portada nueva**: titular, botón, historia en curso, gráfica con pasos y foto | A los 5 s de provocar la sobrepresión, la portada dice en texto qué paso va; con la historia acabada, la línea de tiempo sigue visible |
| 8 | **«La última vez».** La portada enseña el último episodio a quien llega después (necesita la dependencia 1) | Recargar la página después de un episodio lo sigue enseñando, con sus horas |
| 9 | **Banda de alarma** en todas las páginas | Con una regla con orden activa, la banda aparece en las 9 páginas y enlaza a la portada |
| 10 | **Visión nueva**: abre en PI-104, comparación con el PLC, respuestas grabadas, zona de subida | La página enseña la diferencia entre visión y PLC y si entra en tolerancia; el aviso de Gemini se ve sin desplazarse dentro de su tarjeta |
| 11 | **Tarjeta de regla** con las condiciones en vivo | Con la regla en reposo se ve qué valor tiene cada condición y cuál no se cumple |
| 12 | **Tema claro** | Las mismas pruebas de contraste pasan con `data-tema="claro"` |

Cada PR lleva capturas de antes y después a 1280 y 390 px.

## Dependencias con otras zonas

1. **El último episodio** (PR 8). La consola necesita saber cuándo empezó y acabó el último episodio y las
   horas de sus pasos aunque el navegador no estuviera abierto. Dos caminos: que el servidor de la consola lo
   reconstruya de los mensajes retenidos y de su propio registro, o que lo lea del historian. Lo decide el
   maestro con consola y planta; si toca la API, es un contrato.
2. **Explicación del modelo en castellano** (zona de visión): pedirla en castellano en la instrucción y regrabar
   las respuestas. Mientras tanto, la consola no debe traducir por su cuenta.
3. **Extintores como aviso** (zona de planta): distinguir en las reglas las que ordenan algo de las que solo
   avisan.
4. **Grafana** (zona de operación): mismo fondo, idioma y decimales que la consola en el panel incrustado.
5. **Miniaturas en negro** en «Últimas lecturas»: la consola debe mirar la causa antes del PR 10.

## Qué es gusto y qué no

- **No es gusto** (se mide): la edad del dato, el estado sin conexión, los desbordes en móvil, los contrastes
  de borde, los objetivos táctiles, el idioma y que la portada diga en texto qué pasa. Son los PR 1 a 5 y 7.
- **Es gusto** (decide el director): grafito en vez de azul noche; azul claro como color de acción; el titular
  de la portada; quitar el plano y la arquitectura de la portada; no usar verde. Todo ello está en fichas: si
  se prefiere mantener el azul noche de andersein.com, se cambian cuatro valores de fondo y se vuelve a pasar
  la prueba de contraste.

## Créditos y licencias

- Tipografía: Inter 4.1, © The Inter Project Authors, SIL Open Font License 1.1.
- Foto de las maquetas: adaptación de *Manometers at a pressure control station.JPG*, de Holmium, CC BY-SA 3.0,
  Wikimedia Commons; es la misma `pi-104_8.0.jpg` del catálogo de la demo (`dataset/fotos/CREDITOS.md`),
  reducida de tamaño. Las maquetas que la incluyen se distribuyen bajo esa misma licencia en lo que toca a la
  foto.
- Iconos y símbolos: dibujados para estas maquetas, sin origen externo.
- Las maquetas no cargan nada de internet.
