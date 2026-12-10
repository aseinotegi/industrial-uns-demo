# Propuesta de aspecto para la consola — 10/12/2026

Agente **diseno**. Parte de la [auditoría](2026-12-10-auditoria.md) y de las [referencias](2026-12-10-referencias.md).
Maquetas en [maquetas/](maquetas/) (HTML estático, sin dependencias: se abren con doble clic) y sus capturas en
[capturas/propuesta/](capturas/propuesta/).

## La idea en dos frases

**La portada cuenta la historia y no la infraestructura**: una línea de tiempo de seis pasos dice en qué punto del
ciclo está la planta, qué pasó en el último y que todo es simulado. **El resto se calla salvo lo anormal**: equipos
y valores en gris al estilo ISA-101, y el color reservado para la alarma, el aviso y la acción automática, siempre con
forma y texto.

## Dirección visual

### Opción A — «Sala de control nocturna» (recomendada)

Mantiene el azul noche de andersein.com, pero con los neutros menos saturados y sin cian en los datos. El cian pasa a
significar una sola cosa: **la automatización actuando** (el robot, la regla en curso, los enlaces y el foco). Es la
que se ha maquetado.

- A favor: sigue la marca de andersein.com; es un escaparate que se ve bien en LinkedIn y en una pantalla de
  portátil; respeta lo esencial de ISA-101 (gris por defecto, color solo para lo anormal).
- En contra: ISA-101 recomienda fondos claros de gris medio para salas iluminadas; un oscuro bien hecho es una
  licencia aceptada en salas de control con poca luz, pero es una licencia.

### Opción B — «Gris de alto rendimiento» (la ortodoxa)

Fondo gris claro (#d3d6da), tarjetas #e6e8eb, texto casi negro, alarma #b3121a, aviso con texto #8a5300 sobre
relleno ámbar, acción #00657e. Contrastes medidos: texto 11,6:1, texto suave 6,0:1, alarma 5,7:1, aviso 5,2:1,
acción 5,4:1, borde de control 3,7:1.

- A favor: es lo que un ingeniero de control reconoce como «HMI de alto rendimiento» al primer vistazo.
- En contra: rompe con la identidad oscura de andersein.com y con lo que hoy tiene la consola, y obliga a rehacer el
  plano y Grafana en claro.

**Recomendación: A.** La duda es real (la norma tira hacia B y la marca hacia A), pero el público de la demo es el de
andersein.com, y lo que da credibilidad industrial no es el gris del fondo, sino el comportamiento de los colores, que
A cumple. Si se quiere, B puede ser un tema alternativo en un PR posterior; las fichas de abajo están pensadas para
que el cambio de tema sea solo cambiar variables.

## Fichas de diseño (opción A)

Todas son variables CSS en `:root`. Ningún color fuera de esta tabla (hoy hay 33 colores hexadecimales distintos en
`styles.css`). Están aplicadas en [maquetas/inicio.html](maquetas/inicio.html).

### Color, por papel

| Ficha | Valor | Papel | Contraste medido (WCAG 2.2) |
| --- | --- | --- | --- |
| `--bg` | #0b1119 | Fondo de página | — |
| `--s1` | #121a25 | Tarjeta | — |
| `--s2` | #1a2431 | Elemento dentro de tarjeta, pestaña activa, pista de barra | — |
| `--divider` | #2a3545 | Separadores decorativos (no delimitan controles) | 1,4:1 sobre `--s1` (decorativo, sin requisito) |
| `--control` | #5d6b7e | Borde de botones, entradas y tarjetas enlace | **3,2:1** sobre `--s1`, 3,5:1 sobre `--bg` (≥ 3) |
| `--ink` | #e8edf3 | Texto principal y **valores normales** | 14,9:1 sobre `--s1` |
| `--soft` | #a9b4c3 | Texto secundario, equipo normal | 8,3:1 sobre `--s1`; 7,5:1 sobre `--s2` |
| `--faint` | #8a97a8 | Fechas, unidades, notas, **dato viejo** | **5,9:1** sobre `--s1`; 5,3:1 sobre `--s2` (antes 4,39) |
| `--equipo` | #7a8696 | Tuberías y equipos en el esquema | 4,7:1 sobre `--s1` |
| `--alarma` | #ff6b6b | Solo alarmas | 6,3:1 sobre `--s1`; texto `--bg` sobre relleno 6,8:1 |
| `--aviso` | #f5b83d | Solo avisos | 9,8:1 sobre `--s1`; texto `--bg` sobre relleno 10,7:1 |
| `--accion` | #3fd4f0 | Automatización actuando, robot, enlaces y foco | 9,9:1 sobre `--s1` |
| `--simulado` | #c9a7ff | Solo la marca «SIMULACIÓN» | 8,7:1 sobre `--s1` |

Reglas de uso:
1. **Un valor normal no tiene color**: `--ink`. Un equipo normal tampoco: `--equipo` o `--soft`.
2. **`--alarma` y `--aviso` no se usan para nada más**: ni botones, ni decoraciones, ni la orden del robot.
   «Provocar sobrepresión» es un botón normal con borde `--control`.
3. **`--accion`** no es un estado de proceso: significa «el sistema está haciendo algo por su cuenta» (el robot va,
   la regla ha mandado una orden). Se usa con trazo discontinuo o anillo, no como relleno de alarma.
4. Ningún estado se distingue solo por el color: siempre **forma + color + texto** (tabla siguiente).

### Estados de proceso (ISA-101 + ISA-18.2)

| Estado | Forma | Color | Texto | Ejemplo |
| --- | --- | --- | --- | --- |
| Normal | ninguna | `--ink` / gris | el valor | «4,2 bar» |
| Aviso (prioridad media) | rombo | `--aviso` | qué pasa | ◆ «EXT-12 fuera de su soporte» |
| Alarma (prioridad alta) | triángulo con «!» | `--alarma` | qué pasa y el límite | ▲ «PT-104 8,0 bar (límite 6)» |
| Acción automática en curso | círculo discontinuo | `--accion` | quién y qué | ◌ «robot-01 cierra XV-104» |
| Dato viejo | borde discontinuo, valor en `--faint` | gris | «hace 1 min 20 s» | nunca en rojo, aunque el último valor estuviera en alarma |
| Sin dato / sin conexión | guion largo | gris | «sin dato» o «sin conexión» | «— sin dato» |

Prioridades propuestas (a confirmar con planta, porque hoy las reglas no llevan prioridad): sobrepresión de la línea
104 y nivel alto de T-101 = **alarma**; extintor fuera de soporte = **aviso**. Así la alarma de la historia no compite
con dos extintores que llevan activos toda la tarde.

**Frescura**: un valor es viejo cuando su edad supera el plazo que la regla ya usa para él (45 s para visión, 30 s
para PLC; los mismos números del motor de reglas), o 3 veces su periodo de publicación si no hay regla.

### Tipografía

- **Inter** alojada en la propia consola (`web/public/fonts/`, fichero variable woff2 con subconjunto latino,
  ~100 kB, licencia SIL OFL 1.1 con su `LICENSE` al lado). Cumple la CSP del escaparate (`font-src 'self' data:`).
  Reserva: `ui-sans-serif, "Segoe UI", Roboto, "Helvetica Neue", "Liberation Sans", Arial`.
- **Mono** (JetBrains Mono o la del sistema) **solo** para tags (`PT-104`), topics y JSON.
- Cifras tabulares en todo (`font-variant-numeric: tabular-nums`).
- Escala: 12 · 13 · 14 (texto base) · 16 · 20 · 28 · 40 px. Nada por debajo de 12 px en HTML ni por debajo de
  **11 px renderizados** en SVG (hoy el plano baja a 4 px).
- Pesos: 400 texto, 600 etiquetas, 650–700 títulos y valores.
- **Formato numérico único** (`format.ts`): coma decimal, espacio fino antes de la unidad, «m³/h», «°C», «%».
  Una sola función para todas las páginas.

Las capturas de las maquetas se han hecho en la Raspberry, sin Inter instalada: se ven con Liberation Sans.

### Espaciado, radios y bordes

- Escala de 4 px: 4 · 8 · 12 · 16 · 24 · 32 · 48. Entre tarjetas, 24 px en escritorio y 16 px en móvil; dentro de
  la tarjeta, 16/24 px.
- Radios: 6 px (controles, insignias), 10 px (tarjetas). Sin sombras: la profundidad la dan `--bg` → `--s1` → `--s2`.
- Bordes de 1 px. Las tarjetas que son enlaces llevan borde `--control` (3,2:1); las que no, `--divider`.
- Altura mínima de controles: 36 px en escritorio y **44 px en móvil**.

### Movimiento

- Solo se anima lo que está pasando ahora: el anillo de la acción en curso y el robot. Nada de flujo animado en
  tuberías normales (hoy `.pipe .flow` corre siempre).
- Transiciones de 150–250 ms. Se mantiene el respeto a `prefers-reduced-motion`.

## Componentes clave rediseñados

Todos están en las maquetas.

1. **Línea de tiempo de la historia** ([inicio](maquetas/inicio.html)). Seis pasos con su dato y su hora:
   sobrepresión → la visión la ve → el PLC coincide → salta la regla → el robot cierra XV-104 → baja la presión.
   Paso hecho: círculo gris con ✓; paso en curso: anillo `--accion`; pendiente: gris tenue; el disparador, rojo.
   Debajo, **el último ciclo completo** («de la sobrepresión a la válvula cerrada en 33 s»), para que quien llega a
   mitad del ciclo vea la historia aunque la planta esté en calma, y el aviso de cuándo empieza la siguiente. En móvil
   se vuelve vertical.
2. **Indicador analógico** (`.ai`). Barra con la banda normal sombreada, el límite de la regla en rojo y un puntero;
   valor grande a la derecha, fuente y edad debajo. Sustituye a los números sueltos de Inicio, PLC y Visión.
3. **«Dos fuentes, un dato»**. La foto de PI-104 (miniatura con el recuadro) y el PT-104 del PLC en la **misma
   escala**, con el veredicto «Coinciden: diferencia 0,0 bar» y la frase de la regla. Es el corazón de la demo (la IA
   no decide sola: la confirma el PLC) y hoy no se ve en ningún sitio.
4. **Estado de válvula**. Símbolo ISA de válvula en gris; durante la orden, anillo discontinuo `--accion` y texto
   «abierta → cerrando»; cerrada por la regla: gris con «cerrada (regla)», no ámbar. Una sola fuente: el UNS.
5. **Tarjeta de alarma**. Forma de prioridad, título en lenguaje llano, causa en una línea y antigüedad. Sustituye a
   las insignias «activa / normal» de la página Planta.
6. **Foto con su lectura** ([visión](maquetas/vision.html)). La foto manda (60 % del ancho), con el recuadro y la
   etiqueta «PI-104 · 8,0 bar · 95 %»; a su lado la lectura grande, la confianza como barra, el modelo en llano
   («Gemini · respuesta grabada en la ronda») y la comparación con el PLC. Debajo, la tira de las últimas lecturas.
   «Prueba con tu foto» pasa al final, con botón propio en castellano y el presupuesto dicho claro.
7. **Cabecera**. Marca + «Consola de planta» + insignia **SIMULACIÓN** (con trama, en `--simulado`, con una
   explicación al pasar el ratón) + navegación agrupada (Historia · Planta · PLC · Visión · Reglas | Datos ▾ ·
   Arquitectura) + estado de conexión en gris (solo se colorea si se pierde). En móvil, botón de menú de 44 px.
8. **Pie**: «Planta, PLC, robot y escenario simulados: ninguna planta real…» en todas las páginas.

## Maquetas

| Maqueta | Escritorio 1440 | Móvil 390 |
| --- | --- | --- |
| [Inicio / Historia](maquetas/inicio.html) | ![](capturas/propuesta/escritorio-inicio.png) | ![](capturas/propuesta/movil-inicio.png) |
| [Visión](maquetas/vision.html) | ![](capturas/propuesta/escritorio-vision.png) | ![](capturas/propuesta/movil-vision.png) |

Datos de ejemplo verosímiles (el momento del paso 5 de un ciclo, con los valores vistos en la demo pública el
10/12/2026) y marcados como simulados. El manómetro de Visión es una **ilustración** dibujada para la maqueta y lo
dice; en la consola irá la foto real con sus créditos. Ninguna maqueta carga nada de fuera (comprobado abriéndolas
sin red).

Los textos de la portada («Del sensor a la decisión, en directo») usan la frase de andersein.com: como hablan en la
voz de Ander, **el director debe aprobarlos** antes de que la consola los publique.

## Plan de PR para la consola (por orden)

Cada paso es un PR pequeño de **consola** en `plant-console`, salvo donde se indica. Todos llevan captura
antes/después en escritorio y móvil, y pasan la compilación y las pruebas de la web.

| # | PR | Qué hace | Criterio de aceptación | Depende de |
| --- | --- | --- | --- | --- |
| C1 | **Fichas, letra y números** | Cambia `:root` por las fichas de arriba (con alias de los nombres viejos para no romper nada); aloja Inter (woff2 + licencia OFL); una sola función de formato numérico | Ningún color hexadecimal fuera de `:root`; una prueba que calcula el contraste de las parejas de la tabla y falla si alguna baja del mínimo; «4,20 bar» y «35,9 m³/h» iguales en PLC, UNS y Planta; la fuente sale del mismo origen con la CSP del escaparate | — |
| C2 | **Estados honestos** | Componente único de valor con frescura (viejo → gris, discontinuo, «hace…»); quitar el cian de los valores normales; tubería sin color; válvula cerrada por regla en gris; formas por estado | Prueba: un valor en alarma pero viejo se pinta «viejo», no rojo; tras el cierre de XV-104, PI-104 ya no aparece en rojo (captura de la serie); XV-104 con una sola fuente (UNS) en todas las páginas | C1 |
| C3 | **Cabecera, SIMULACIÓN y castellano** | Cabecera nueva con «SIMULACIÓN» y pie en todas las páginas; navegación agrupada y menú en móvil; botón propio para elegir foto; traducir «healthy», filas del PLC, «replay», «topics» | «SIMULACIÓN» visible en todas las páginas y en el móvil sin abrir el menú; ninguna cadena en inglés en la consola (lista revisada); cabecera móvil ≤ 64 px de alto | C1 |
| C4 | **Indicador analógico y «Dos fuentes, un dato»** | Componente `.ai` con banda y límite; tarjeta de comparación PI-104 / PT-104 con el umbral leído de la regla | El límite dibujado sale de la regla, no está escrito a mano; la diferencia se calcula y se muestra; prueba con datos grabados de coincidencia, discrepancia y dato viejo | C2 |
| C5 | **Portada con la historia** | Inicio nuevo: título, línea de tiempo de 6 pasos con el último ciclo guardado, esquema simplificado de la línea 104, «Dos fuentes», alarmas, «Cada pieza, por dentro». La arquitectura sale de la portada | Con la serie de eventos grabada de un ciclo, cada paso se marca en orden y con su hora; a mitad del ciclo siguiente se sigue viendo el ciclo anterior completo; 1440×900 sin hueco vacío; textos aprobados por el director | C4; **planta** si hace falta publicar la fase del escenario (contrato: productor antes) |
| C6 | **Visión** | Foto primero, lectura y comparación al lado, tira de lecturas, «Prueba con tu foto» al final con el presupuesto en llano | La primera cifra de la página es la lectura, no «replay»; «respuesta grabada» explicada; sin desbordamiento a 390 px | C4 |
| C7 | **Móvil** | En móvil, el plano se sustituye por la lista de señales con indicador analógico; tablas como tarjetas; controles de 44 px | `scrollWidth` ≤ 390 en las nueve páginas a 390×844 (script de Playwright en la prueba de la web o en la de humo); ningún texto por debajo de 11 px | C2, C3 |
| C8 | **Resto de páginas** | PLC, Reglas, UNS, MQTT y Arquitectura con las fichas: arquitectura sin verde (solo se colorea lo caído), reglas con su última activación, «7comm» y solapes arreglados | Arquitectura con todo en marcha no tiene ningún color de estado; ninguna etiqueta cortada ni montada en las capturas | C2 |
| O1 | **Histórico (operacion)** | Grafana en castellano y con el gris de fondo de la consola; arreglar «No data» si es un fallo; botón «Abrir en Grafana» fuera del panel | Los paneles muestran datos en la demo local tras un ciclo; ninguna cadena en inglés visible en el panel incrustado | En paralelo; zona de operacion |

Fuera de la consola y antes de C5: **planta** decide si las reglas llevan prioridad (alarma/aviso) en su definición;
si no, la consola la deriva de una lista fija.

## Lo que no cambia

El plano de la página Planta (se recolorea con las fichas y se le sube el texto mínimo, pero se queda), las reglas en
lenguaje natural, el recorrido de bienvenida (que pasa a abrirse con una tarjeta discreta en lugar de un velo, dentro
de C5) y la estructura de páginas.
