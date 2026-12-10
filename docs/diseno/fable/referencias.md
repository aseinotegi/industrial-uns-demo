# Referencias (propuesta B, 10/12/2026)

Segunda investigación de diseño de la consola, hecha sin leer la propuesta anterior. Aquí está lo que se ha
mirado fuera, qué se toma de cada sitio y qué no encaja. No se copia ninguna imagen de terceros: solo enlaces.

Cómo leer esto: de cada fuente se dice **qué dice** (comprobado en la página enlazada el 10/12/2026), **qué se
toma** y **qué no aplica** a una demo pública que no es una sala de control. Donde solo se ha visto un resumen
o una página de marketing, se avisa.

## 1. Normas y guías de HMI

### ISA-101 y el «HMI de alto rendimiento»

- Documentación de Ignition, [High Performance HMI Techniques](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/vision/common-tasks-in-vision/high-performance-hmitechniques):
  base en escala de grises; rojo, amarillo y naranja reservados para problemas; el equipo en fallo **no se
  colorea**, el fallo lo enseña un indicador de alarma al lado; cada nivel de alarma con su forma, su color y su
  texto o número; evitar parejas rojo/verde; indicadores analógicos móviles y minigráficas de tendencia en lugar
  de dibujos vistosos.
- Artículo de ISA sobre el tema, [The High Performance HMI](https://www.automation.com/article/the-high-performance-hmi)
  (la página no dejó leerse entera desde aquí; se cita por los extractos del buscador): las alarmas se enseñan
  con un elemento de codificación redundante (forma, color y texto); cambiar el color del valor o de su fondo es
  mala práctica; los colores de alarma no se usan para nada más.
- [Going Gray: A New HMI Standard](https://control.com/technical-articles/going-gray/) y
  [guía de Tatsoft sobre ISA-101](https://docs.tatsoft.com/display/FX/ISA-101+HMI+Compliance+How-to): mismo
  enfoque (solo se han visto sus extractos).
- La jerarquía de pantallas en cuatro niveles (visión general, unidad, detalle, diagnóstico) es contenido
  conocido de ISA-101; se cita de memoria, no de una página leída hoy.
- El texto normativo (ANSI/ISA-101.01-2015) es de pago y **no se ha leído**. Todo lo anterior son guías que lo
  interpretan; cuando difieren, se dice.

**Se toma**
- Gris por defecto; color solo para lo anormal; el color nunca va solo (forma + texto).
- La alarma es una marca junto al valor, no un cambio de color de la tubería o del número.
- Indicador analógico con banda normal y límite: se ve de un vistazo cuánto falta o cuánto sobra.
- La jerarquía de cuatro niveles como mapa de navegación: portada (nivel 1), planta (2), PLC, visión y reglas
  (3), UNS, MQTT, histórico y arquitectura (4).

**No aplica**
- El fondo gris claro obligatorio: nace de salas de control iluminadas 24 horas. Aquí el visitante llega desde
  un enlace, a menudo en el móvil. Se proponen los dos temas con las mismas reglas.
- La sobriedad total: un operario ya sabe qué mira; un visitante no. La portada necesita un titular, una
  explicación y un botón, que en un HMI de planta sobrarían.

### ISA-18.2 (gestión de alarmas)

- No se ha podido leer la norma. Lo que se usa viene de guías: la
  [guía de alarmas de Siemens](https://assets.new.siemens.com/siemens/assets/api/uuid:234f1026-298f-49dc-8961-0c5223c38588/white-paper-alarm-management-2021-final.pdf)
  y un [hilo del foro de Inductive Automation](https://forum.inductiveautomation.com/t/high-performance-scada-alarming/71169).
- Los colores por prioridad **no están normalizados**: cada fabricante publica los suyos. Se fijan en la
  «filosofía de alarmas» de cada planta.

**Se toma**
- Pocas alarmas y que cada una pida una acción. En la demo, el extintor fuera de su soporte es un **aviso**, no
  una alarma del mismo rango que la sobrepresión: hoy los dos salen igual de rojos.
- Una alarma tiene ciclo de vida (se activa, alguien actúa, vuelve a normal). La portada lo enseña como cinco
  pasos con su hora.

**No aplica**
- Reconocimiento, aparcado y supresión de alarmas: no hay operario que reconozca nada. Añadirlo sería teatro.

## 2. SCADA y plataformas industriales

| Producto | Qué funciona | Qué no aplica | Fuente |
| --- | --- | --- | --- |
| **Ignition Perspective** (Inductive Automation) | Temas con variables CSS: cambiar de tema no toca los componentes. Su guía de alto rendimiento es la más concreta de las leídas | Opinión propia: sus demos públicas, con mucha tarjeta e icono de color, no siempre siguen esa guía | [Guía](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/vision/common-tasks-in-vision/high-performance-hmitechniques), [4 consejos de diseño gráfico](https://inductiveautomation.com/resources/article/4-graphic-design-tips-to-optimize-hmis) |
| **Siemens iX** (sistema de diseño industrial, base de sus aplicaciones web) | Seis estados con nombre (alarma, crítico, aviso, correcto, información, neutro). El color se elige por su papel, no por su aspecto, y hay que comprobar el contraste en su contexto. Su blog cuenta que cambian el aviso de amarillo a naranja para cumplir contraste en tema claro | Seis estados son demasiados para esta demo: bastan alarma, aviso, sin dato y caducado | [Colores de iX](https://ix.siemens.io/docs/styles/colors), [cambio de color](https://ix.siemens.io/blog/2026/09/08/colorchange) |
| **Siemens WinCC Unified** (HMI Template Suite) | Una plantilla común, con su concepto de color y de diseño documentado, para que todas las pantallas de una máquina se parezcan. Solo se ha visto el índice de los PDF, no su contenido | Pensado para paneles de máquina de tamaño fijo, no para una web adaptable | [HMI Template Suite](https://www.siemens.com/en-us/products/simatic-hmi/hmi-template-suite/), [guía de estilo (PDF)](https://support.industry.siemens.com/cs/attachments/81318674/81318674_HMI_Styleguide_DOC_v10_en.pdf) |
| **AVEVA OMI** (biblioteca Situational Awareness) | Un indicador de **calidad del dato** aparte del de alarma: error de comunicación, dato malo, incierto, inicializando. Un valor del que no te puedes fiar se marca, no se queda en pantalla como bueno | La variedad de iconos de calidad (más de ocho) | [Indicador de calidad](https://docs.aveva.com/bundle/sp-omi/page/258060.html), [dato malo](https://docs.aveva.com/bundle/sp-omi/page/248620.html) |
| **Grafana** (panel Canvas) | Sinópticos con SVG propios y datos encima. Las anotaciones verticales sobre una serie temporal para marcar eventos son una función conocida de Grafana (no sale de las páginas enlazadas) | Su aspecto por defecto dentro de un `iframe` rompe con el resto de la consola (pasa hoy en «Histórico») | [Canvas](https://grafana.com/blog/2023/05/11/use-canvas-panels-to-customize-visualizations-in-grafana), [ejemplo de UMH](https://learn.umh.app/course/real-time-manufacturing-insights-custom-svgs-and-grafana-canvas-in-action) |
| **Cognite Data Fusion** (Industrial Canvas) | Poner en la misma superficie el diagrama, la foto y la serie temporal del mismo equipo, enlazados | Es una herramienta de investigación para ingenieros, de lienzo libre | [Industrial Canvas](https://www.cognite.com/en/industrial-canvas) (página comercial) |
| **Tulip** | El botón principal es el elemento de color más fuerte de la pantalla; plantillas y componentes iguales en todas las pantallas para que el operario no piense en la interfaz | Pantallas de un paso para puestos de trabajo | [Buenas prácticas](https://support.tulip.co/docs/app-design-best-practices) |
| **HiveMQ Edge** | El espacio de trabajo dibuja la topología y propaga el estado por las conexiones en el sentido del dato | Es una herramienta de configuración | [Novedades 2025.19](https://www.hivemq.com/changelog/hivemq-edge-2025-19-released/), [Workspace](https://docs.hivemq.com/hivemq-edge/workspace.html) |
| **EMQX Dashboard** | Portada con pocas cifras grandes (conexiones, mensajes) y la topología del clúster en el centro | Es una portada para quien administra el broker; al visitante de la demo esas cifras no le cuentan la historia | [Dashboard](https://docs.emqx.com/en/emqx/latest/dashboard/dashboard.html) |
| **HighByte**, **Litmus** | No se encontró documentación pública de su interfaz que se pudiera verificar. No se usan como referencia | | |

**Lo más útil de este bloque**: el indicador de calidad de AVEVA. La consola actual no distingue un valor de
ahora de uno de hace tres minutos, y es su fallo más serio (ver la auditoría).

## 3. Consolas de producto y observabilidad

| Producto | Qué funciona | Qué no aplica | Fuente |
| --- | --- | --- | --- |
| **Vercel (Geist)** | Escala de color por **papel**: fondo, borde, texto secundario, texto principal. Poco color, mucho contraste, una sola familia tipográfica más su monoespaciada | El negro puro con blanco puro cansa en textos largos | [Colores de Geist](https://vercel.com/geist/colors) |
| **Linear** | Tema generado a partir de tres valores (base, acento, contraste) en un espacio de color uniforme; menos acento en los neutros; todo alineado; cabeceras y pestañas reducidas al mínimo | La densidad de una herramienta que se usa ocho horas al día | [Cómo rediseñaron la interfaz](https://linear.app/now/how-we-redesigned-the-linear-ui) |
| **IBM Carbon** | Regla de accesibilidad para estados: el color se acompaña de forma o icono y de texto; contraste mínimo de 3:1; deben distinguirse en gris | Nada: es la regla más clara encontrada | [Patrón de indicador de estado](https://carbondesignsystem.com/patterns/status-indicator-pattern/) |
| **Datadog (DRUIDS)** | Un sistema de diseño único para decenas de productos, con componentes documentados | La densidad de sus paneles | [DRUIDS](https://www.datadoghq.com/blog/engineering/druids-the-design-system-that-powers-datadog/) |
| **Honeycomb** | La traza en cascada: una secuencia de pasos con su duración, y arriba un resumen que cabe en una línea. Los huecos se enseñan como «(missing)», no se esconden | La herramienta de consulta | [Trace waterfall](https://docs.honeycomb.io/reference/honeycomb-ui/query/trace-waterfall) |

**Lo más útil de este bloque**: la traza de Honeycomb y las páginas de incidente. La historia de la demo es,
en el fondo, la traza de un incidente: causa, confirmación, decisión, actuación y recuperación, con su hora y su
duración. Ese es el modelo de la portada.

## 4. Accesibilidad

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/): contraste de texto 4,5:1 (1.4.3); contraste de componentes y
  gráficos 3:1 (1.4.11); no depender solo del color (1.4.1); tamaño mínimo de los objetivos táctiles 24 × 24 px
  (2.5.8); que el contenido se reacomode a 320 px sin desplazamiento horizontal (1.4.10).
- Todos los pares de color de la propuesta están medidos con la fórmula de la norma (tabla en `propuesta.md` y
  en la maqueta de componentes).

## 5. Tipografía

- [Inter](https://github.com/rsms/inter) 4.1, © The Inter Project Authors, licencia
  [SIL Open Font License 1.1](https://openfontlicense.org/). Permite incluirla y servirla desde la propia
  consola. Tiene cifras tabulares (los números no bailan al cambiar) y está dibujada para pantalla.
- Las maquetas la llevan incrustada como subconjunto latino de 78 kB. No se carga nada de terceros.

## 6. Qué queda de todo esto

1. **De ISA-101**: gris por defecto, color solo para lo anormal y nunca solo; indicador analógico; cuatro
   niveles de pantalla.
2. **De AVEVA**: la calidad y la edad del dato son un estado propio, distinto de la alarma.
3. **De Carbon y Siemens iX**: cada estado con forma, color y texto; contraste medido.
4. **De Honeycomb y las páginas de incidente**: la historia como una secuencia con horas y duraciones.
5. **De Vercel y Linear**: pocos neutros con papel fijo, una sola tipografía, alineación estricta, poco borde.
6. **De Tulip**: un único botón principal por pantalla, del único color de acción.
