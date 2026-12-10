# Auditoría de diseño de la consola — 10/12/2026

Agente **diseno**. Encargo del director: «la consola da la sensación de que se ha diseñado sin esforzarnos mucho,
todo hecho demasiado rápido sin tener en cuenta muchos detalles».

**Cómo se ha mirado.** Demo pública https://demo.andersein.com, solo con peticiones GET (el navegador de captura
bloqueaba cualquier otro método: ni fotos subidas, ni ensayos, ni perturbaciones). Chromium 144 con Playwright,
escritorio 1440×900 y móvil 390×844, las nueve páginas del menú y `#/ciber` (oculta en escaparate: cae en Inicio).
Para ver la historia, una serie de 30 capturas de Inicio y Planta cada 15 s (15:28–15:36 UTC). Además, el código de
`plant-console/web/src` (`App.tsx`, `pages/`, `components/`, `styles.css`) en `main` a 10/12/2026.
Las medidas (contraste, tamaño de texto, desbordamiento) salen de scripts sobre la página real, no a ojo.

Solo hay tema oscuro (`color-scheme: dark`); no hay tema claro que auditar.

Capturas en [capturas/antes/](capturas/antes/).

## Resumen: los cinco problemas que más estorban a la historia

| # | Problema | Tipo | Dónde |
| --- | --- | --- | --- |
| 1 | **La portada no cuenta la historia.** No hay línea de tiempo ni se dice que es simulado, y el momento clave dura unos 16 s sin dejar rastro | Medible | Inicio |
| 2 | **Estados que mienten o confunden**: lecturas viejas en rojo como si fueran actuales, tarjeta «Visión» sin equipo ni unidad, «Sin alarmas» con alarmas activas, Grafana con «No data» | Medible | Planta, Inicio, PLC, Histórico |
| 3 | **El color no significa nada**: cian en todos los valores normales, verde en todas las cajas, rojo en la tubería y ámbar en el botón. La alarma no destaca | Medible (ISA-101) | Todas |
| 4 | **El plano no se lee y el móvil se desborda**: texto del plano de 6 px de mediana en Inicio (2–4 px en móvil) y cinco páginas más anchas que la pantalla del móvil | Medible | Inicio, Planta, Visión, UNS, Arquitectura, PLC |
| 5 | **Acabado descuidado**: mezcla de inglés y castellano, números con formatos distintos, la fuente declarada que no se carga, etiquetas cortadas o montadas, bordes casi invisibles | Medible + gusto | Todas |

## 1. Problemas medibles

### 1.1 La historia no se ve (Inicio)

![Inicio, escritorio, en estado normal](capturas/antes/escritorio-inicio.png)

- **El momento clave dura unos 16 s.** En la serie de 30 capturas, la sobrepresión con la alarma de la regla se ve
  en **una** (15:29:18: «8,0 bar», «3 alarmas»). En la siguiente (15:29:35) la XV-104 ya está cerrada y la presión
  ha bajado a 4,6 bar. Quien llega a la portada en cualquier otro momento de los seis minutos del ciclo ve una planta
  tranquila y no sabe qué tiene que mirar ni cuándo.
- **No hay línea de tiempo.** Los pasos (sobrepresión → visión → PLC → regla → robot → presión baja) existen como
  líneas sueltas en «Eventos» de la página Planta, mezclados con las fotos de la ronda. En la portada no hay nada.
- **No dice que es simulado.** Ni la cabecera, ni la portada ni el pie dicen «simulación». Solo lo dice el título de
  la tarjeta del PLC («Siemens S7 simulado») dentro de la página PLC. AGENTS.md: «Lo simulado se dice».
- **Lo primero que se ve es infraestructura.** La mitad izquierda de la portada es el diagrama de red con IP
  internas (`172.19.0.9`…). Es valioso para un perfil OT/IT, pero no es la historia. La otra mitad es el plano
  entero de la planta, a un tamaño en el que no se lee (ver 1.4).
- **Seis números sin contexto.** «4,2 bar», «NOK · 99 %», «50 topics», «7 msg/s», «online»: no dicen de qué equipo
  son, si están bien o mal, ni hace cuánto se midieron.
- Con 1440×900 quedan unos 240 px vacíos bajo las tarjetas, y el diagrama no llega a la altura del plano.

![Inicio durante la sobrepresión (15:29:18)](capturas/antes/escritorio-inicio-sobrepresion.png)

### 1.2 Estados que mienten o confunden

- **Lectura vieja en rojo como si fuera actual.** Tras cerrar la válvula (15:29:35), el plano y la tarjeta
  «Línea 104» siguen mostrando **PI-104 8,0 bar** en rojo, mientras el PLC dice 4,5 bar. Es la última foto, de hace
  más de un minuto, y nada indica que sea vieja. El visitante lee «sigue en sobrepresión» justo cuando la historia
  dice lo contrario. En el código (`PlantMap.tsx`) la aguja vieja se pinta gris (`.needle.stale`), pero el valor
  de texto no cambia.
  ![Planta tras el cierre: PI-104 sigue en rojo a 8,0 bar](capturas/antes/escritorio-planta-tras-cierre.png)
- **XV-104 «Cerrada» en ámbar.** Tras la historia, la válvula queda cerrada en ámbar (color de aviso) aunque es el
  estado al que la regla la ha llevado a propósito. El aviso se queda puesto sin que haya nada anormal que atender.
- **La tarjeta «Visión» de la portada salta de un equipo a otro.** Muestra la última inspección de **cualquier**
  punto, sin decir cuál ni con qué unidad. En la serie aparecen «NOK · 99 %», «8 · 95 %», «1,70 · 95 %», «— · 85 %»
  y «21 · 95 %» en dos minutos.
- **«Sin alarmas» con alarmas activas.** La tarjeta del PLC dice «Sin alarmas» (sus bits de alarma) mientras la
  barra de reglas lleva «2 alarmas» activas (extintores). Las dos cosas son ciertas, pero juntas parecen una
  contradicción.
- **Dos fuentes para la misma válvula.** La página PLC muestra «Válvula XV-104» desde el escenario
  (`scenario.valvula_cerrada`); el plano y la página Planta, desde el topic `xv-104/estado` del UNS. En las capturas
  (tomadas con un minuto de diferencia) una decía «abierta» y la otra «Cerrada». No se ha podido comprobar que
  discrepen en el mismo instante, pero la consola no debería tener dos verdades para un mismo dato.
- **Histórico vacío.** Grafana incrustado muestra «No data» en todos los paneles en la captura (16:2x hora local).
  Es probablemente un fallo de datos o de consulta, no de diseño: **pasarlo a operacion** para que lo confirme.
- **Visión muestra «replay» y «0 ms».** El primer indicador de la página dice «replay» (modelo) y «0 ms» (latencia
  media). Es honesto, porque la ronda usa respuestas grabadas, pero dicho en jerga y sin explicarlo: el visitante no
  sabe si la IA está leyendo de verdad.

### 1.3 Color: lo contrario de ISA-101

ISA-101 (HMI de alto rendimiento) pide gris para lo normal y color solo para lo anormal. Además, los colores de
alarma no se usan para nada más. La consola hace lo contrario:

- **Cian para todo lo vivo**: los valores normales del plano, el árbol UNS, los indicadores «ok», los puntos de
  conexión, la batería, los bordes de las pestañas, el robot y el botón principal (`--accent` en
  `styles.css`). Al ser todo cian, nada destaca.
- **Verde en todas las cajas de la arquitectura** (`.st-ok`, `--ok`): once cajas verdes que no piden atención.
- **«Normal» como insignia coloreada** en Reglas y Planta (borde cian).
- **La tubería se pone roja** en la sobrepresión (`.pipe.hot`). El equipo no se colorea: se colorea el indicador.
- **El ámbar de aviso** también se usa en el botón «Provocar sobrepresión», en la orden del robot dentro de la regla
  («El robot cierra XV-104») y en el cortafuegos de la arquitectura. Con el mismo color, el visitante no distingue
  un aviso de un botón.
- **Solo color**: los estados de alarma y aviso en el plano y en los puntos de Visión se distinguen solo por el
  color (puntos de 8 px). Si no se ve bien el rojo y el ámbar, no hay forma ni texto que los distinga (WCAG 1.4.1).

### 1.4 Legibilidad y móvil

Medido sobre la página real (alto de las cajas de texto del SVG del plano y `scrollWidth` del documento):

| Página | Texto del plano, mínimo / mediana | Ancho del documento en móvil (pantalla 390 px) |
| --- | --- | --- |
| Inicio, escritorio | **4 px / 6 px** | — |
| Planta, escritorio | 6 px / 10 px | — |
| Inicio, móvil | **2 px / 3 px** | **434 px** |
| Planta, móvil | 2 px / 4 px | 390 px |
| PLC, móvil | — | 414 px |
| UNS, móvil | — | 463 px |
| Visión, móvil | — | **696 px** |
| Arquitectura, móvil | — | **831 px** |

- Un texto de 6 px no se lee en ninguna pantalla. El plano escala todo el dibujo (`font-size: 0.7px` en metros) y
  el texto encoge con él.
- En móvil, las tarjetas de la portada se cortan («4,2 b…», «2 ala…», «50 to…»).
- La navegación ocupa 140 px de alto en móvil (nueve enlaces en dos filas más el estado).
- **Tamaño de toque**: en móvil, 106 de los 107 controles de UNS y 45 de los 47 de Visión miden menos de 44 px de
  alto; el botón de ayuda «?» mide 22×22 px (por debajo de los 24 px de WCAG 2.2, criterio 2.5.8).

![Inicio en móvil](capturas/antes/movil-inicio.png) ![Planta en móvil](capturas/antes/movil-planta.png)

### 1.5 Contraste (WCAG 2.2 AA)

| Par | Contraste | Requisito | Resultado |
| --- | --- | --- | --- |
| Texto `--ink` sobre tarjeta | 15,2 : 1 | 4,5 | Pasa |
| Texto `--soft` sobre tarjeta | 8,4 : 1 | 4,5 | Pasa |
| Texto `--faint` (#6c7f9a) sobre tarjeta | 4,39 : 1 | 4,5 | **No pasa** (fechas, IP, unidades pequeñas) |
| Borde de tarjeta `--line` sobre fondo | 1,35 : 1 | 3 (si delimita un control) | **No pasa**: las tarjetas de la portada son enlaces |
| Borde `--steel` de botones sobre tarjeta | 2,06 : 1 | 3 | **No pasa** |
| Rojo `--bad` sobre tarjeta | 6,5 : 1 | 4,5 | Pasa |

### 1.6 Idioma, formato y acabado

- **Inglés en una interfaz en castellano**: «Choose file / No file chosen» (entrada de archivo nativa en Visión),
  «11/11 healthy» (Arquitectura), «Last 30 minutes», «Refresh», «No data», «Powered by Grafana» (Histórico),
  «reads · read_errors · published», «gateway online», «state connected» (PLC), «replay», «topics».
- **Números con formatos distintos**: «4,21 bar» y «35,90 m3/h» en PLC; «4.203 bar» y «35.85 m3/h» en UNS;
  «m³/h» en Planta. Coma o punto decimal, y «m3» o «m³», según la página.
- **La fuente no se carga.** `--body` pide «Inter» pero no hay `@font-face` ni fichero. Cada equipo ve una letra
  distinta (en esta Raspberry, DejaVu Sans). Las capturas de «antes» están hechas así.
- **Etiquetas cortadas o montadas**: «7comm» (S7comm cortado por la caja) en el esquema de PLC; «Abrir en Grafana»
  encima del «Refresh» de Grafana; «Fuera de soporte» encima de la etiqueta de EXT-14 en el plano.
- **Títulos sin jerarquía**: unas páginas abren con `h1` («Visión», «Reglas»), otras con una tarjeta (UNS, PLC) y
  la portada con ninguno.

## 2. Problemas de gusto (opinión de diseño, no defectos)

- **Todo pesa lo mismo**: tarjetas con el mismo borde, el mismo radio y el mismo fondo, ya sea un dato vital o una
  estadística del broker. No hay un primer plano.
- **La arquitectura en la portada** ocupa la mitad de la pantalla con detalles (IP, subredes) que interesan al
  perfil técnico y que ya tienen su página.
- **Cajas gruesas y luminosas** en Arquitectura y el esquema de PLC (borde de 2 px verde o ámbar con texto grande):
  parecen de otro producto que el plano, que es fino y apagado.
- **Grafana incrustado con su gris propio** (#181b1f) y su tipografía: se nota el salto entre la consola y Grafana.
- **El recorrido de bienvenida tapa la portada** al entrar por primera vez con un modal oscuro. Es útil, pero lo
  primero que ve un visitante de LinkedIn es un velo, no la planta.
- **Nueve pestañas planas** sin grupos: «UNS», «MQTT en vivo» e «Histórico» son la misma familia (los datos).

## 3. Página a página

| Página | Lo que más estorba | Captura |
| --- | --- | --- |
| **Inicio** | Sin historia ni «simulado»; arquitectura con IP como primer plano; plano ilegible; tarjeta Visión sin equipo; 240 px vacíos | [escritorio](capturas/antes/escritorio-inicio.png) · [móvil](capturas/antes/movil-inicio.png) |
| **Planta** | Lectura vieja en rojo; texto del plano de 6–10 px; leyenda de colores que mezcla tuberías y estados; eventos mezclados con la ronda | [escritorio](capturas/antes/escritorio-planta-tras-cierre.png) · [móvil](capturas/antes/movil-planta.png) |
| **PLC** | «7comm» cortado; «Sin alarmas» junto a dos alarmas de reglas; filas en inglés; el estado de la válvula sale de otra fuente | [escritorio](capturas/antes/escritorio-plc.png) |
| **Visión** | «Choose file»; «replay» y «0 ms» como primeras cifras; ocho indicadores iguales antes de la foto; 696 px de ancho en móvil | [escritorio](capturas/antes/escritorio-vision.png) · [móvil](capturas/antes/movil-vision.png) |
| **Reglas** | Bien redactadas; «Normal» coloreado; el nombre técnico (`sobrepresion-linea-104`) suelto al pie; no dice cuándo saltó por última vez | [escritorio](capturas/antes/escritorio-reglas.png) |
| **UNS** | Todos los valores en cian; formato con punto decimal; controles de 20 px de alto | [escritorio](capturas/antes/escritorio-uns.png) |
| **MQTT** | Seis cifras del broker como primer plano; terminal con 80 % vacío al filtrar | [escritorio](capturas/antes/escritorio-mqtt.png) |
| **Histórico** | «No data» en todos los paneles; inglés de Grafana; botón montado encima de Grafana | [escritorio](capturas/antes/escritorio-historico.png) |
| **Arquitectura** | Todo verde; «healthy»; 831 px de ancho en móvil | [escritorio](capturas/antes/escritorio-arquitectura.png) · [móvil](capturas/antes/movil-arquitectura.png) |
| **Recorrido** | Velo oscuro sobre la portada en la primera visita | [escritorio](capturas/antes/escritorio-recorrido.png) |

## 4. Lo que está bien y hay que conservar

- La **regla en lenguaje natural** («Si PI-104 presión (visión, fiable, de menos de 45 s) > 6 bar y…»): es lo mejor
  de la consola y cuenta la historia por sí sola.
- El **plano dibujado con cuidado** (P&ID con burbujas ISA, pasillo del robot, cubeto, escala): tiene mucho
  trabajo y vale para la página Planta, a un tamaño legible.
- El **respeto a `prefers-reduced-motion`**, el foco visible y los `aria-label`.
- La **barra de ronda** del robot (parada anterior, siguiente) y el recuadro sobre la foto en Visión.
- El tono de los textos («Pruébalo tú», «Cada pieza, por dentro»), cercano como el de andersein.com.

## 5. Para otras zonas (no es diseño)

- **operacion**: Grafana sin datos en la demo pública a las 16:2x del 10/12 (confirmar si es un fallo o una
  ventana vacía).
- **consola/planta**: un solo origen para el estado de XV-104 (UNS) en todas las páginas.
- **consola/planta**: para dibujar la línea de tiempo (propuesta, PR 3), la consola necesita saber el paso del
  ciclo. Hoy lo puede deducir de los eventos que ya recibe (regla activa, orden, estado de la válvula, PT-104); si no
  basta, haría falta un topic del escenario con la fase (contrato: productor antes que consumidor).
