# Comparación de las dos propuestas (10/12/2026)

> **Decidido el 10/12/2026.** El director eligió el fondo azul noche de A y la portada de B con el esquema, las
> alarmas y el aviso de ciclo de A. Después fijó el titular («Sobrepresión en la línea 104, paso a paso») y el
> cian de andersein.com como color de acción. Está en [`propuesta.md`](propuesta.md), «Decisión del director». Lo de abajo
> es la comparación tal como se escribió antes de decidir, y sus capturas de B ya son las de la versión final.

- **A**: la propuesta anterior, [`../2026-12-10-propuesta.md`](../2026-12-10-propuesta.md), con sus maquetas en
  `../maquetas/`.
- **B**: esta, [`propuesta.md`](propuesta.md), con sus maquetas en `maquetas/`.

B se hizo entera (referencias, auditoría, propuesta y maquetas) antes de abrir ningún fichero de A. A se ha
leído al final, solo para escribir esto. No se ha tocado ningún fichero de A.

| | A | B |
| --- | --- | --- |
| Portada | ![A](../capturas/propuesta/escritorio-inicio.png) | ![B](capturas/maqueta-portada-alarma-1280.png) |
| Visión | ![A](../capturas/propuesta/escritorio-vision.png) | ![B](capturas/maqueta-vision-1280.png) |

## Resumen

Las dos llegan **al mismo diagnóstico y al mismo esqueleto de solución**. Difieren en cuatro decisiones, dos
de ellas de gusto. Ninguna de las dos es mejor en todo: B es más estricta con el color y con los estados y está
más comprobada (foto real, dos temas, hoja de componentes); A es más compacta, más fiel a la marca y tiene
detalles de producto que a B se le escaparon.

## En qué coinciden

Sin haberse visto, las dos:

1. Ponen de primer problema que **la portada no cuenta la historia** y que el momento clave dura segundos sin
   dejar rastro (A midió 16 s en su sesión; B, 13 s en la suya).
2. Señalan las **lecturas viejas pintadas en rojo** como el estado que más miente, y proponen la misma regla:
   un dato es viejo cuando supera el plazo que ya usa el motor de reglas (45 s para visión, 30 s para el PLC).
3. Miden lo mismo: los desbordes en móvil (434, 463, 696 y 831 px), el texto del plano (2–4 px en móvil), el
   contraste del texto tenue (4,39:1) y el de los bordes (2,06:1 y 1,35:1). Los números coinciden.
4. Sustituyen la portada por una **línea de tiempo de la historia** que conserva el último episodio.
5. Sacan la arquitectura de la portada y cambian el plano completo por un **esquema simplificado de la línea
   104**, dejando el plano en su página.
6. Proponen el **indicador analógico** con banda normal y límite, y una pieza que compara **visión y PLC en la
   misma escala** con su veredicto. Las dos dicen que es el corazón de la demo y que hoy no existe.
7. Aplican **gris por defecto y color solo para lo anormal**, con forma, color y texto.
8. Bajan los **extintores de alarma a aviso**.
9. Marcan **lo simulado** en la cabecera de todas las páginas con una trama, y lo repiten en el pie.
10. Eligen **Inter servida por la propia consola** (SIL OFL), cifras tabulares, monoespaciada solo para
    identificadores, espaciado en múltiplos de 4 y nada de sombras.
11. Abren Visión por el **PI-104**, con la foto como protagonista, y mandan «Prueba con tu foto» al final.
12. Agrupan la navegación separando la historia de lo técnico, y ponen unas «puertas» a cada pieza al pie de
    la portada.

Que dos trabajos independientes coincidan en doce puntos es el resultado más útil: esa parte se puede dar por
decidida.

## En qué difieren y por qué

### 1. El fondo: azul noche (A) o grafito neutro con tema claro (B). *Gusto.*

- A mantiene el azul noche de andersein.com y deja el tema claro como opción descrita, sin maqueta.
- B usa un grafito sin tinte y maqueta los dos temas con las mismas fichas.
- Por qué B: sobre un fondo neutro el rojo y el ámbar no compiten con ningún otro tono; y maquetar el tema
  claro demuestra que las reglas de color funcionan en los dos (obligó, por ejemplo, a usar un ámbar oscuro en
  claro, porque el ámbar normal no llega a 3:1).
- A favor de A: la continuidad con la marca es un argumento real para un escaparate. Es la decisión más
  personal de las cuatro y es del director. En B son cuatro variables.

### 2. Cuántos colores con significado: cinco (A) o tres (B). *Criterio de diseño.*

- A: rojo (alarma), ámbar (aviso), **cian** («la automatización actuando», y también enlaces y foco) y
  **violeta** (solo la marca de simulación). En su maqueta, además, el valor en alarma se escribe en rojo.
- B: rojo, ámbar y un azul que **solo** significa «se puede pulsar». La acción automática en curso se enseña
  sin color (paso resaltado, barra de avance, válvula discontinua) y lo simulado solo con trama. El valor nunca
  cambia de color: la alarma es una marca a su lado.
- Por qué B: en A el cian hace dos trabajos (un estado del sistema y la interacción), que es el mismo defecto
  que la auditoría le encuentra a la consola actual, aunque mucho más acotado. Y las guías de alto rendimiento
  leídas piden no colorear el valor.
- A favor de A: «el robot está actuando» en cian se ve muy bien en su esquema y es el momento estrella de la
  demo. Es una licencia defendible.
- Un detalle: en la captura PNG de la portada de A los rombos de aviso se ven de un rojo parecido al de la
  alarma. En su HTML están en ámbar (`#f5b83d`), así que es cosa de la captura y no de la propuesta; conviene
  rehacerla para que no confunda.

### 3. La portada: compacta (A) o explicada (B). *Criterio de producto.*

- A cabe casi entera en una pantalla de 1440 × 900: titular corto, línea de tiempo, esquema, «Dos fuentes» y
  lista de alarmas. No lleva gráfica ni botón de provocar la sobrepresión (su maqueta de portada no lo tiene).
- B ocupa casi dos pantallas a 1280: titular grande con una explicación y **un botón principal**, la presión
  como indicador grande, la línea de tiempo, una **gráfica con los pasos marcados**, la foto real y el esquema.
- Por qué B: el visitante no sabe qué es un UNS ni qué va a ver. Un titular, tres líneas y un botón que dice
  qué pasará le dan algo que hacer en cinco segundos. La gráfica es la prueba de que «baja la presión».
- A favor de A: verlo todo sin desplazarse vale mucho, y su esquema de la línea (con el depósito, la bomba, el
  caudal y el robot unido a la válvula por una línea discontinua) es bastante mejor que la tira de B.

### 4. Seis pasos (A) o cinco (B). *Menor.*

- A separa «la visión la ve» y «el PLC coincide». B los junta en «visión y PLC coinciden», que es como el
  director cuenta la historia.
- Seis explica mejor que son dos fuentes; cinco es más corto y coincide con el README. Cualquiera vale.

### 5. Móvil: menú de hamburguesa (A) o barra de pestañas abajo (B). *Criterio de diseño.*

- B deja las cuatro secciones de la historia a un toque y con el pulgar; A las esconde tras un botón.
- A es menos trabajo y no añade un componente fijo que quita 56 px de pantalla.

### 6. Estados sin dato y sin conexión. *Medible.*

- B define qué pasa al perder la conexión (banda arriba, todos los valores caducados, fuera las insignias de
  «todo bien») y dibuja el estado «reconectando». A lo resuelve con un guion y el punto de conexión.
- A, en cambio, define una regla que a B le falta: si una señal no tiene regla, es vieja cuando pasa de tres
  veces su periodo de publicación.

### 7. Cómo de comprobadas están las maquetas. *Medible.*

| | A | B |
| --- | --- | --- |
| Foto | Ilustración dibujada (lo dice) | La foto real del catálogo, con su crédito y la caja en su sitio |
| Tipografía en las capturas | Liberation Sans (Inter no estaba instalada) | Inter incrustada: se ve igual en cualquier equipo |
| Temas | Uno | Dos |
| Estados dibujados | Los del momento capturado | Portada en curso y en reposo; hoja con todos los estados de cada componente |
| Contrastes medidos | Los de sus 13 fichas | 30 pares por tema |
| Capturas | 1440 y 390 px | 1280 y 390 px a doble densidad, más la primera pantalla del móvil |
| Peso de cada maqueta | 20–25 kB | 220–235 kB (por la fuente y la foto) |

La caja sobre la foto es un buen ejemplo de por qué importa la foto real: el cian de A funciona sobre una
ilustración gris; sobre una foto con azules y reflejos, B tuvo que ir a blanco con filete negro.

### 8. El plan

- A: 8 PR de consola y 1 de operación, más grandes. B: 12 más pequeños, con los cinco primeros dedicados solo
  a lo medible.
- Los tres primeros son casi los mismos en las dos: fichas y tipografía; estados honestos y edad del dato;
  cabecera, simulación y castellano.
- A cuida detalles que B no escribió: alias de los nombres viejos de las variables para no romper nada, el
  límite del indicador leído de la regla y no escrito a mano, y una única función de formato numérico.

## Qué cogería de A

1. **El esquema de la línea 104.** Más completo y más bonito que la tira de B, con el robot unido a la válvula.
2. **La lista de «Alarmas activas» en la portada.** B solo tiene la banda de la alarma principal: los avisos
   de los extintores no aparecen en su portada. Es un hueco de B.
3. **«Ciclo n.º 37 · empezó hace 48 s» y el aviso de cuándo empieza el siguiente.** La demo se dispara sola
   cada pocos minutos; decirlo es mejor que depender solo del botón.
4. **La advertencia de que los textos de la portada hablan con la voz del director y debe aprobarlos.** B
   propone un titular («De una foto a una válvula cerrada, sin intervención humana») y no lo avisó. Vale lo
   mismo para B: ese titular no se publica sin su visto bueno.
5. **La tira de «Lecturas recientes» del punto** en Visión, junto a la gráfica de B.
6. **La regla de frescura de reserva** (tres periodos de publicación).
7. **La compacidad.** El titular de B puede ocupar la mitad.
8. **Los detalles del plan** (alias, límite leído de la regla, una sola función de formato).
9. **El recorrido de bienvenida**, que A conserva como tarjeta discreta y B no trató.

## Qué mantendría de B

1. **Un solo color de interacción** y ningún color para «el sistema actúa» ni para «simulado».
2. **La alarma como marca junto al valor**, sin colorear el número ni la tubería.
3. **El modelo de estados completo**: caducada, sin dato, reconectando y sin conexión, con la hoja de
   componentes como referencia para quien implemente.
4. **La gráfica** con el PLC como línea, la visión como puntos con su margen y los pasos numerados.
5. **La foto real** y la caja blanca con filete negro.
6. **La banda de alarma en todas las páginas**, para que la historia no dependa de estar en la portada.
7. **El botón principal** con su explicación de lo que va a pasar.
8. **El tema claro** ya resuelto en fichas.
9. **La lectura de Visión como cinco preguntas** (qué ha leído, si es de fiar, si coincide, qué vio y qué pasa
   después) y las cifras de sesión en lenguaje llano.

## Recomendación

**No elegir una de las dos: hacer una con las reglas de B y la compacidad de A.** En concreto:

1. **Empezar ya por lo que las dos comparten**, que no depende de ninguna decisión: fichas y tipografía,
   estados honestos con la edad del dato, cabecera con «simulación», castellano y móvil sin desbordes. Son los
   PR C1 a C3 de A (o 1 a 5 de B). Como los colores van en variables, elegir después azul o grafito no obliga a
   rehacer nada.
2. **Pedir al director dos decisiones de gusto**, que son las únicas que de verdad separan las propuestas:
   - fondo **azul noche** (marca) o **grafito neutro**;
   - **cian para «la automatización actuando»** (más vistoso) o **ningún color fuera de alarma y aviso** (más
     estricto).
   Y una de texto: el **titular de la portada**.
3. **Portada**: la estructura de B (titular, un botón, historia, prueba) con el titular a la mitad de alto, el
   esquema de la línea de A en lugar de la tira de B, la lista de alarmas de A junto a la foto, y el aviso de
   cuándo empieza el siguiente ciclo.
4. **Estados y componentes**: los de B, añadiendo la regla de frescura de reserva de A.
5. **Visión**: la de B, añadiendo la tira de lecturas recientes de A.
6. **Plan**: el orden de B (lo medible primero, en pasos pequeños) con los criterios de aceptación de A donde
   son más precisos.

Si hubiera que quedarse con una sola tal cual está: **A para enseñar mañana** (más compacta y con la marca) y
**B como especificación para implementar** (más estados resueltos y más comprobada). Pero la mezcla es mejor
que cualquiera de las dos.

## Lo que ninguna de las dos resuelve

- **De dónde sale el último episodio** para quien llega con la historia ya terminada: hace falta que el
  servidor lo guarde o lo lea del histórico. Es trabajo de consola y quizá de planta, y puede ser un contrato.
- **La explicación del modelo está en inglés** en las respuestas grabadas; depende de la zona de visión.
- **Las miniaturas en negro** de «Últimas lecturas»: hay que encontrar la causa antes de rediseñar la tira.
- **Grafana incrustado** sigue teniendo otro aspecto y otro idioma hasta que operación lo ajuste.
- Ninguna de las dos se ha probado con visitantes reales. La prueba de los cinco segundos (enseñar la portada
  a alguien que no conoce el proyecto y preguntarle qué está pasando) no cuesta nada y decidiría mejor que
  este documento entre la portada compacta y la explicada.
