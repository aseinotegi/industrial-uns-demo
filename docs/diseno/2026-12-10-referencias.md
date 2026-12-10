# Referencias de diseño para la consola — 10/12/2026

Productos, normas y sistemas de diseño que resuelven problemas parecidos a los nuestros. De cada uno se toma una
**idea**, no su aspecto: nada de logotipos, nombres ni estilos propietarios reconocibles. Enlaces comprobados el
10/12/2026.

La consola tiene dos públicos a la vez, y por eso las referencias son de dos familias:
- **la sala de control** (ISA-101, SCADA): para que lo que se ve sea creíble para un responsable de planta o un
  integrador;
- **los productos con buen acabado** (observabilidad, sistemas de diseño): para que la demo no parezca hecha deprisa
  ante quien llega desde LinkedIn o andersein.com.

## Sala de control y HMI

### 1. ISA-101.01, HMI para sistemas de automatización de procesos
https://www.isa.org/standards-and-publications/isa-standards/isa-101-standards

- **Qué tomar**: la jerarquía de pantallas en cuatro niveles (1: visión de conjunto, 2: unidad de proceso, 3: detalle
  de equipo, 4: diagnóstico) y la regla de oro: el estado normal es gris y el color se reserva para lo anormal.
- **Por qué encaja**: nuestra portada mezcla los cuatro niveles (red, plano entero, cifras del broker). Con esta
  jerarquía, Inicio es el nivel 1 (la historia), Planta y Línea 104 el nivel 2, PLC y Visión el 3, y UNS, MQTT y
  Arquitectura el 4. Además, es la norma que un responsable de planta reconoce.

### 2. «Going Gray: A New HMI Standard» (Control.com)
https://control.com/technical-articles/going-gray/

- **Qué tomar**: el porqué del gris contado para no especialistas: si todo tiene color, la alarma no destaca;
  la tubería y el equipo no cambian de color, cambia el indicador.
- **Por qué encaja**: es justo el fallo 3 de la auditoría (cian en todo y tubería roja). Sirve también para
  explicar en el PR por qué la consola «pierde color».

### 3. Técnicas de HMI de alto rendimiento (documentación de Inductive Automation)
https://docs.inductiveautomation.com/docs/8.1/ignition-modules/vision/common-tasks-in-vision/high-performance-hmitechniques

- **Qué tomar**: el **indicador analógico móvil** (una barra con la banda normal sombreada, los límites marcados y un
  puntero) en lugar de un número suelto, y el indicador de alarma con **forma propia por prioridad** además de color
  y texto.
- **Por qué encaja**: «8,0 bar» no dice nada si no se sabe que el límite es 6. Con la barra, quien no es del sector
  ve en un segundo que el valor está fuera. Es el componente que más cambia la lectura de Inicio, PLC y Visión.

### 4. «The Art of Displaying Industrial Data» (seminario de Inductive Automation)
https://inductiveautomation.com/resources/webinar/the-art-of-displaying-industrial-data

- **Qué tomar**: pantallas industriales que se adaptan al móvil cambiando de forma, no encogiendo: en el teléfono,
  listas de señales y tarjetas en lugar del plano a escala.
- **Por qué encaja**: nuestro plano baja a 2–4 px de texto en móvil. La solución no es hacer zoom al SVG, sino
  enseñar otra cosa en el teléfono.

### 5. Pantalla de operador HMI en la web (ejemplo de GoJS)
https://gojs.net/latest/samples/hmiOperatorScreen.html

- **Qué tomar**: un esquema de proceso web con estética de alto rendimiento: tuberías y equipos en gris de un solo
  trazo, valores con su etiqueta al lado y el color reservado al estado.
- **Por qué encaja**: demuestra que el estilo ISA-101 funciona en un navegador con SVG, que es lo que ya usa la
  consola. Referencia para el esquema simplificado de la línea 104 en Inicio.

## Estados y alarmas

### 6. Astro UX Design System: sistema de estados
https://www.astrouxds.com/patterns/status-system/

- **Qué tomar**: una escala de severidad cerrada (apagado, en espera, normal, precaución, grave, crítico), cada nivel
  con **color y símbolo propios**, y la norma de usar solo esos. También el «icono de monitorización»: un equipo con
  su etiqueta y su estado siempre juntos.
- **Por qué encaja**: es un sistema de diseño para centros de control de satélites, oscuro y pensado para leer de un
  vistazo, que es lo que queremos. Nos da la idea de «una forma por estado» (triángulo para alarma, rombo para aviso,
  círculo discontinuo para acción automática) sin copiar sus iconos.

### 7. Dynatrace: estado y salud
https://developer.dynatrace.com/design/patterns/status-and-health/

- **Qué tomar**: separar el **estado** de una cosa (sano, degradado, caído) de su **salud reciente** (la tendencia),
  y no colorear lo sano.
- **Por qué encaja**: la arquitectura tiene once cajas verdes. Con este patrón, «11 de 11 en marcha» se dice una vez
  en texto gris y solo se colorea la caja que falla.

### 8. Carbon Design System (IBM): indicadores de estado
https://carbondesignsystem.com/patterns/status-indicator-pattern/

- **Qué tomar**: la regla de **tres pistas** (forma, color y texto) para que un estado se entienda sin ver los
  colores, y los tamaños mínimos de los iconos de estado.
- **Por qué encaja**: hoy distinguimos alarma de aviso solo por el color de un punto de 8 px (WCAG 1.4.1).

## Acabado (productos con buen oficio)

### 9. Grafana Saga (sistema de diseño de Grafana)
https://grafana.com/developers/saga/

- **Qué tomar**: las fichas (*tokens*) de color y de espaciado como contrato, y el tema oscuro de Grafana como punto
  de partida para **igualar** la consola y el histórico incrustado.
- **Por qué encaja**: ya usamos Grafana. Con el mismo gris de fondo y la misma escala de espaciado en la consola y
  en el panel, el salto que hoy se nota al abrir «Histórico» desaparece.

### 10. Geist, el sistema de diseño de Vercel: color
https://vercel.com/geist/colors

- **Qué tomar**: escalas de color con **papeles fijos** (fondo, componente, borde, texto suave, texto) en lugar de
  colores sueltos, y pocos colores de marca.
- **Por qué encaja**: nuestro `styles.css` usa 33 colores hexadecimales distintos, de los que solo 20 tienen nombre (`#1c2a40`, `#9ad8e6`… van sueltos).
  Con papeles fijos, cada color tiene un uso y el contraste se mide una vez.

### 11. Linear: cómo rediseñaron su interfaz
https://linear.app/now/how-we-redesigned-the-linear-ui

- **Qué tomar**: quitar ruido de color y de bordes para que el contenido mande; neutros calibrados con un toque del
  color de marca; jerarquía con peso tipográfico y espacio, no con cajas.
- **Por qué encaja**: es el «todo pesa lo mismo» de la auditoría. Es la referencia de acabado que más se parece a
  lo que puede esperar el público de andersein.com.

### 12. Inter, tipografía de interfaz
https://rsms.me/inter/

- **Qué tomar**: la letra que ya pide la consola, pero **alojada en la propia consola** (licencia SIL Open Font
  License 1.1), con cifras tabulares y en un único fichero variable.
- **Por qué encaja**: hoy se declara pero no se carga, y cada equipo ve una letra distinta. Alojarla en el mismo
  origen respeta la CSP del modo escaparate (`font-src 'self' data:`), sin CDN ni terceros.

## Norma de accesibilidad

**WCAG 2.2** (https://www.w3.org/TR/WCAG22/): 1.4.3 (contraste de texto 4,5:1), 1.4.11 (contraste de componentes
3:1), 1.4.1 (no usar solo el color), 2.5.8 (objetivos de al menos 24×24 px; en la propuesta apuntamos a 40–44 px en
móvil) y 1.4.10 (sin desplazamiento horizontal a 320 px de ancho).

## Lo que no tomamos

- El fondo **gris claro** clásico de ISA-101 (en torno a #D0D0D0): se estudia como opción B en la propuesta, pero
  rompe con el azul noche de andersein.com y con la demo como escaparate.
- Iconos, nombres o paletas reconocibles de productos comerciales de SCADA: la demo es de Ander, no de un fabricante.
