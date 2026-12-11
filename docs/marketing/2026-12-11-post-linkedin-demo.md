# Post de LinkedIn sobre la demo pública (11/12/2026)

Segundo post de Ander, después del de andersein.com. Lo publica él; aquí no se publica nada. Arriba está la versión
que eligió. Debajo quedan el estudio y los borradores de partida, que ya no se usan.

## Versión final (elegida por el director el 11/12/2026)

```text
Conectar un PLC es fácil. Lo difícil viene después: que el dato del PLC, el del robot y el de una cámara acaben en el mismo sitio, ordenados, y que cada sistema solo toque lo que le corresponde.

En casi todas las plantas que he conocido los datos ya existen, pero cada uno vive en un sitio distinto. El PLC por un lado, el robot por otro, la cámara en su propio PC y el histórico en un Excel.

Para enseñar cómo lo resolvería he montado una demo. Leo datos de un PLC, y si hiciera falta también podría escribir en él. Hablo con un robot y saco la lectura de un manómetro con computer vision. Todo llega a un Unified Namespace, ordenado por planta, línea y equipo.

Aun así, tener los datos ordenados no aporta nada por sí solo. El valor llega cuando se explotan.

Por eso todo lo que pasa por el Unified Namespace se guarda en un histórico y se ve en Grafana: la presión, el caudal, la corriente del motor, cuándo saltó una alarma, qué leyó la cámara y qué hizo el robot. Y encima van las reglas. Si la cámara y el PLC ven a la vez una sobrepresión, el robot va a cerrar la válvula.

La planta es simulada. La arquitectura es la que montaría en una real.

👉 https://demo.andersein.com/

PD. Si pulsáis el botón de sobrepresión, que sepáis que la planta es la misma para todos :)
```

**Imagen elegida**: captura del Grafana público durante una sobrepresión, con la presión del PLC y la de la cámara,
la alarma, la válvula y los eventos del UNS. Hay que repetirla cuando se arregle #52.

**Por qué cambió respecto a los borradores**: el director quería menos proceso y más idea. Los borradores contaban
la historia paso a paso; la versión final habla de los datos desperdigados por la planta, del Unified Namespace y,
sobre todo, de explotar los datos. Además:

- «computer vision» en lugar de «IA»;
- no se dice que el PLC nunca se escribe, porque se puede escribir si hace falta;
- no se menciona GitHub.

## 1. Estudio breve

### La voz del primer post

- Frases cortas, en primera persona. Cada párrafo dice una cosa.
- Explica el porqué antes que el qué: «Quería enseñar lo que hago de una forma más visual que un CV».
- Modestia concreta: «es un caso sencillo», «lo iré ampliando poco a poco», «hecho desde cero».
- Un solo emoji (👉), como señal del enlace. Ningún hashtag. Ningún superlativo.
- Una PD con humor práctico, que además sirve de instrucción («haced scroll hasta el final»).
- Trata al lector de vosotros en la PD y de forma impersonal en el resto.

### andersein.com y cómo lleva a la demo

- Es una pizarra con una planta. Al bajar, el robot hace la ronda y se cuentan ocho pasos: foto al manómetro PI-104,
  edge, visión, UNS, PLC (PT-104), regla con dos lecturas, el robot cierra la XV-104 y el dashboard.
- Enlaza a la demo desde la portada («o mira la planta funcionando en directo ↗»), desde el botón «Demo en
  directo» y desde cada paso («Verlo en directo ↗», que abre la página de la consola que toca: `#/vision`,
  `#/uns`, `#/plc`, `#/reglas`…).
- El primer post ya prometía «cada paso de la historia es un proyecto real». La demo es la prueba de eso: la misma
  historia, funcionando.

### La demo pública hoy (visitada el 11/12/2026, solo GET)

**El rediseño ya está desplegado.** La demo muestra la portada nueva de plant-console 1.2.x (la de
`docs/diseno/fable/propuesta.md`): fondo azul noche, titular «Sobrepresión en la línea 104, paso a paso», cinco
pasos con su dato y su hora, sin pie de página y con la visita guiada. Si al publicar hay otra versión, mirar el
apartado 5.

Lo que ve un visitante en los primeros 10 segundos (escritorio, 1280 px):

1. Una ventana: «Bienvenido a la planta 1. La planta, el PLC y el robot son simulados. El broker MQTT, las reglas
   y esta consola son reales. ¿Te lo enseño en un minuto?», con «Saltar» y «Empezar el recorrido».
2. Detrás, el titular y la entradilla: «Cada 6 minutos sube la presión. Si la foto del manómetro y el PLC pasan de
   6 bar, el robot cierra la XV-104.»
3. A la derecha, la presión del PT-104 en grande. Debajo, «Ahora» con los cinco pasos: sube la presión, visión y
   PLC coinciden, salta la regla, el robot cierra la XV-104, baja la presión.
4. El botón «Provocar una sobrepresión» o, si ya hay una, «Sobrepresión en curso. Empezó hace 47 s. La siguiente,
   en 5 min 13 s».

Se entiende rápido qué va a pasar y que se puede esperar o provocarlo. Lo que no se ve en 10 segundos es la foto
del manómetro y el robot moviéndose: están más abajo (foto) o en la pestaña Planta (plano con el robot).

La historia completa tarda unos 3–4 minutos desde que empieza a subir la presión hasta que vuelve a 5,3 bar
(perfil de `/api/escenario`: sube a los 80 s del ciclo, llega a 8 bar a los 140 s, baja desde los 260 s). En la
prueba de hoy, contando desde que la presión pasó de 6 bar (08:36:50): visión y PLC coinciden y salta la regla a
los 1 min 27 s (8,0 ≈ 7,98 bar), el robot va a la XV-104 hacia 1 min 50 s, baja la presión hacia 2 min 5 s y la
portada queda en «Último ciclo» hacia 2 min 20 s. Quien entre en reposo espera como mucho 5 min, o pulsa el botón.

### Real y simulado (para no pasarse en el texto)

| Pieza | En la demo pública |
| --- | --- |
| Planta, PLC S7, cámara, brazo, robot | **Simulados**. El PLC es un servidor S7 de verdad (protocolo real) que simula el proceso |
| Broker MQTT con usuarios y ACL, UNS, motor de reglas, historian, Grafana, consola | **Reales** |
| Pasarela S7 → MQTT | **Real**, de solo lectura (`plc-mqtt-gateway`) |
| Fotos de la ronda del robot | Fotos de archivo de Wikimedia Commons con su licencia. La consola lo dice: «Foto de archivo, la demo no tiene cámara» |
| Lectura de las fotos de la ronda | **Respuestas grabadas** de Gemini, revisadas a mano (no gastan cupo) |
| Foto que sube el visitante | **La lee Gemini en ese momento** (`gemini-3.5-flash-lite`), con la misma pregunta que usa el robot. No se guarda. La página avisa de que Google puede usarla |

Ojo con la frase «la foto la lee la IA» aplicada a la ronda del robot: en la demo pública esas lecturas son
grabadas. Lo que lee la IA en directo es la foto del visitante. Los borradores están escritos con ese cuidado.

### Qué puede hacer el visitante

- **Provocar una sobrepresión** con el botón. Es la misma planta para todos: si alguien la provoca, la ve todo el
  que esté dentro. Va racionado (180 s entre pulsaciones para todos, 3 por visitante y hora) y no se puede pulsar
  mientras hay una en curso.
- **Subir la foto de un manómetro o de un extintor** en Visión → «Tu foto» (JPEG o PNG, hasta 8 MB). Hasta 5 por
  visitante y hora, 30 por hora y 200 al día entre todos.
- Mirar por dentro: la pregunta exacta y el esquema JSON que recibe el modelo y su respuesta en bruto (Visión), las
  9 señales del PLC, el árbol UNS, los mensajes MQTT en vivo, las reglas (solo lectura), el histórico en Grafana y
  la arquitectura con los 11 servicios.
- Arrancarlo en su portátil: `docker compose up --build`, sin hardware. Código en
  [github.com/aseinotegi](https://github.com/aseinotegi) (`industrial-uns-demo`, `plc-mqtt-gateway`,
  `poi-vision-inspector`, `plant-console`, licencia MIT).

## 2. Tres versiones (borradores descartados)

> **Descartados.** El director eligió la versión final de arriba. Estos borradores se guardan como referencia.

Las tres en castellano de España, con un emoji (👉) y sin hashtags. No recomiendo hashtags: el primer post no los
llevaba y el post funciona por la red de Ander, no por búsqueda. Si los quiere, como mucho dos al final:
`#UnifiedNamespace` y `#IIoT`, que son los temas por los que le pueden encontrar.

### Versión A, media (descartada; era la recomendada)

Sigue el orden del primer post (qué he hecho, por qué, qué hay, modestia, enlace, PD) sin copiar frases. Cuenta la
historia una vez, dice claro qué es simulado y da dos cosas que hacer.

```text
Hace unas semanas os enseñé mi web, la de la planta con el robot. Hoy os traigo esa misma planta funcionando.

En demo.andersein.com cada 6 minutos sube la presión en la línea 104. El robot pasa por delante del manómetro, la lectura de la foto y la del PLC coinciden, salta una regla y el robot va a cerrar la válvula XV-104. Después baja la presión. La portada lo va contando paso a paso, con la hora de cada uno.

La planta, el PLC y el robot son simulados. El broker MQTT, las reglas y la consola son reales, y todo pasa por un Unified Namespace, como lo montaría en una planta.

Si entráis podéis provocar la sobrepresión con un botón, sin esperar. También podéis subir la foto de un manómetro que tengáis a mano y ver qué lee la IA. Y si os gusta mirar por dentro, están el PLC, los mensajes MQTT en vivo, las reglas y el histórico.

El código está en GitHub y se arranca en un portátil con un solo comando, sin hardware.

Es un caso sencillo, pero me sirve para enseñar cómo encajan las piezas. Lo seguiré mejorando.

👉 https://demo.andersein.com/

PD. La planta es la misma para todos. Si alguien pulsa el botón, la sobrepresión nos toca a todos :)
```

### Versión B, corta (descartada)

Para quien solo lee tres líneas en el móvil. Lo mínimo: es la continuación, qué pasa, qué puedes hacer.

```text
Hace unas semanas os enseñé mi web. La planta que dibujaba ahí ahora se puede ver funcionando.

Sube la presión en la línea 104, la foto del manómetro y el PLC coinciden, salta una regla y el robot cierra la válvula. Pasa cada 6 minutos, o cuando le deis al botón.

La planta y el robot son simulados. El MQTT, las reglas y la consola son reales. Si subís la foto de un manómetro, la lee la IA en ese momento.

👉 https://demo.andersein.com/

PD. Si el botón no os deja, es que alguien ha provocado la sobrepresión antes que vosotros :)
```

### Versión C, con otro gancho (las dos lecturas) (descartada)

Empieza por la decisión de diseño que más le interesa a un ingeniero de planta: el robot no actúa por un solo dato.
Es la regla de la demo (README, «Dos fuentes antes de actuar») y la idea del paso 06 de la web.

```text
Una foto borrosa o un transmisor con ruido no deberían mover un robot.

Por eso en la demo que he montado el robot solo cierra la válvula XV-104 cuando la foto del manómetro y el PLC pasan los dos de 6 bar. Si uno de los dos no lo ve, la regla no salta.

Es la planta que os enseñé hace unas semanas en mi web, ahora funcionando en directo. La planta, el PLC y el robot son simulados. El broker MQTT, las reglas y la consola son reales.

Podéis provocar la sobrepresión con un botón y seguirla paso a paso: la presión que sube, la lectura de la foto al lado de la del PLC, la regla que salta y el robot yendo a la válvula. En la pestaña Visión se ve la pregunta exacta que se le hace al modelo y lo que contesta, y podéis probar con vuestra propia foto.

Todo el código está en GitHub, por si alguien quiere arrancarlo en su portátil.

👉 https://demo.andersein.com/

PD. Si le subís la foto del manómetro de la caldera de casa, contadme qué tal la lee :)
```

## 3. Imagen o vídeo para cada versión (descartado)

> **Descartado** junto con los borradores. La imagen elegida es la captura de Grafana de la versión final.

Capturas hechas el 11/12/2026 con Playwright (Chromium, `deviceScaleFactor` 2) sobre la demo pública, sin pulsar
el botón: la sobrepresión llegó sola. Están fuera del repositorio, en la carpeta de trabajo del agente
(`.../scratchpad/marketing/`; la ruta completa va en el resumen al maestro). Se cerró la ventana de bienvenida con
«Saltar» para que no tape la portada.

Nota práctica: si el post lleva imagen, LinkedIn no muestra la tarjeta del enlace. Hoy la demo no tiene `og:title`
ni `og:image` (solo `<title>Consola de planta · Planta 1</title>`), así que la tarjeta saldría pobre de todos modos.
Mejor imagen propia y el enlace en el texto.

| Versión | Qué acompaña | Por qué |
| --- | --- | --- |
| A | **Portada en el paso 4 de 5** («El robot cierra la XV-104»), escritorio 1280 px | Se ven a la vez la presión alta, los pasos con su hora y la foto del manómetro con su lectura. Es la frase del post en una imagen |
| B | **La misma portada en el móvil** (390 px, paso 4) | El post corto se lee en el móvil; una captura vertical ocupa más pantalla en el feed |
| C | **Carrusel o dos imágenes**: la portada en el paso 2–3 (foto y PLC lado a lado) y la página Visión con la pregunta y la respuesta del modelo | El gancho es «dos lecturas»; la imagen tiene que enseñar las dos |
| Cualquiera | **Vídeo de 20–30 s** (opcional): grabación de pantalla de un ciclo acelerado, de «sube la presión» a «baja la presión» | Lo que más llama es ver el robot moverse. Grabarlo en local con el arranque rápido del README (`WORLD_TIME_SCALE=0.25 …`), no en la pública, y decir en el texto o en la imagen que va acelerado |

## 4. Antes de publicar (para Ander)

- [ ] **El rediseño está desplegado.** A 11/12 la demo ya enseña la portada nueva (titular «Sobrepresión en la línea
      104, paso a paso», azul noche, visita guiada). Si se despliega otra versión antes de publicar, repetir las
      capturas.
- [ ] **Recorrer la historia entera en la pública** una vez: esperar a una sobrepresión y ver los cinco pasos hasta
      «Último ciclo». Mejor publicar con la prueba de humo de la demo pública en verde.
- [ ] **El botón «Provocar una sobrepresión»** funciona y contesta «La presión empieza a subir». Con varios
      visitantes, la mayoría verá «Ya hay una sobrepresión en curso»: es lo esperado (el PD de A y de B juega con eso).
- [ ] **«Tu foto» en Visión** lee una foto de prueba propia (gasta una lectura de Gemini, decisión de Ander).
- [ ] **Cupo de Gemini**: hoy 5 fotos por visitante y hora, 30 por hora y 200 al día entre todos. Un post con
      algo de alcance puede llegar a las 30 por hora en la primera hora. Decidir si se sube el cupo (es gasto, lo
      decide Ander) o se acepta que algunos vean el aviso de límite. Comprobar qué ve un visitante cuando se acaba.
- [ ] **El móvil.** La mayoría abrirá el enlace desde la app de LinkedIn. Abrir la demo desde ahí y ver que la
      ventana de bienvenida, la barra de pestañas de abajo y la subida de fotos (cámara del móvil) funcionan.
- [ ] **Tarjeta del enlace**: la demo no tiene `og:title` ni `og:image`. Si se publica sin imagen propia, pedir
      antes al equipo (zona de consola) que las añada.
- [ ] **El texto «la lee la IA»** se refiere a la foto del visitante. Las lecturas de la ronda del robot son
      respuestas grabadas. Las tres versiones están escritas así; si se edita, mantenerlo.
- [ ] **Hora de publicación**: que no coincida con un despliegue ni con una ventana de mantenimiento de la
      Raspberry.
- [ ] **Grafana** (`demo-grafana.andersein.com`) responde, porque el post menciona el histórico.
