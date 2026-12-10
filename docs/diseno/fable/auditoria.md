# Auditoría de la consola (propuesta B, 10/12/2026)

Hecha sin leer la auditoría anterior. Todo lo que aquí se afirma se ha visto en pantalla o se ha medido.

## Cómo se ha mirado

- **Código**: `plant-console/web/src` en `main` (`9cc76d7`): las 10 páginas, los 8 componentes y `styles.css`
  (652 líneas).
- **Compilación**: copia de `web/` fuera del repositorio, `npm ci` y `npm run build` (`tsc -b` y `vite build`)
  sin errores: 49 módulos, 34,8 kB de CSS y 237 kB de JS.
- **En vivo**: la demo entera levantada en local con un proyecto de Compose propio (`diseno-fable`, consola en
  el puerto 18080, sin reconstruir imágenes) y apagada al acabar con `docker compose down -v`. La historia se
  capturó cada 25 s durante 6 minutos.
- **Capturas**: Chromium con Playwright a 1280 × 800 y a 390 × 844. Están en `capturas/actual-*.png`.
- **Demo pública**: solo lectura (`GET`), sin subir fotos ni provocar nada. Se comporta igual; lo que cambia es
  el modo escaparate (sin botones de editar reglas).
- **Estados forzados**: primera visita (recorrido) y sin conexión (API y WebSocket cortados en el navegador).

Aviso sobre las capturas: esta máquina no tiene instalada la tipografía Inter, así que salen en DejaVu Sans.
No es un defecto de la captura, es el hallazgo 7: la consola nombra una fuente que no sirve.

## Lo que funciona y hay que conservar

- **El plano de la planta** es una pieza con oficio: símbolos de instrumentación, tuberías, el robot con su
  ruta y su siguiente parada. Es lo más memorable de la consola.
- **Las reglas se leen como frases** («Si… entonces… se rearma cuando…»).
- **El árbol UNS** con el nivel de cada rama (Planta, Área, Equipo, Señal).
- **Las gráficas del PLC** con sus umbrales rotulados («dispara 6,0», «rearma 5,5»).
- Respeta `prefers-reduced-motion`, tiene foco visible, el recorrido se maneja con teclado, las fotos llevan
  autor y licencia, y no carga nada de terceros.

## Los problemas, por orden de daño a la historia

Cada uno indica si es **medible** (se puede comprobar con un número o una captura) o **de criterio**.

### 1. La portada no cuenta la historia (medible)

![Portada en plena sobrepresión](capturas/actual-inicio-en-alarma-1280.png)

Esta es la portada en el momento más importante de la demo: presión a 8 bar, regla disparada y robot yendo a la
válvula. Lo que ha cambiado respecto al reposo:

- el color de una tubería en un plano de 580 px de ancho, cuyos rótulos miden entre 4 y 5 px;
- tres cifras sueltas: «8,0 bar», «8 · 95 %» (sin unidad ni instrumento) y «3 alarmas».

No hay una sola frase que diga qué pasa. La mitad izquierda la ocupa el diagrama de arquitectura, que no cambia
durante la historia.

Además, la historia es **muy corta**: en la sesión capturada, de la regla (17:16:40) a la válvula cerrada
(17:16:53) pasaron 13 segundos, y a las 17:16:59 todo había vuelto a normal. Quien llega un minuto tarde no ve
nada, y la portada no guarda rastro de que haya ocurrido.

### 2. Lecturas viejas que parecen de ahora (medible)

![Lectura de visión caducada](capturas/actual-planta-lectura-vieja-1280.png)

44 segundos después de cerrar la válvula, el PLC mide 4,20 bar y la consola sigue enseñando «Presión, visión
PI-104: 8,00 bar», con el manómetro del plano a «8,0 bar» **en rojo**. No hay edad junto al valor.

Pasa también al revés: al empezar la sobrepresión el PLC marcaba 8,01 bar y la visión seguía en 5,30 durante
casi un minuto. En la demo pública se vio lo mismo (PI-104 a 8,0 bar en rojo con el PLC a 4,7).

Para una demo cuyo argumento es «visión y PLC coinciden», enseñar dos valores que no coinciden sin decir que
uno es viejo es el fallo más grave. El motor de reglas sí lo sabe (descarta lecturas de más de 45 s); la
pantalla no lo dice.

### 3. Sin conexión, la consola dice «Sin alarmas» (medible)

![Sin conexión](capturas/actual-sin-conexion-1280.png)

Con la API y el WebSocket cortados: insignia «Sin alarmas», «Última misión: ninguna», «Sin eventos» y
«Batería — %». Lo único que avisa son dos puntos de 8 px que pasan de cian a rojo en la esquina. «No lo sé» se
está pintando como «todo bien».

### 4. El color no significa siempre lo mismo (medible en el código)

| Color | Para qué se usa hoy |
| --- | --- |
| Cian | valor en vivo, estado correcto, «Healthy», enlace, botón principal, pestaña activa, selección, el robot, la caja sobre la foto |
| Ámbar | aviso, el botón «Provocar sobrepresión», la orden de la regla, el cortafuegos, el robot en misión, la válvula cerrada |
| Verde | «servicio correcto», pero solo en el diagrama de arquitectura; en el resto de la consola eso es cian |
| Rojo | alarma, y también toda la tubería en sobrepresión |

Como el cian está en todas partes, nada destaca cuando algo va mal. Y hay un caso que confunde: la tarjeta
«Línea 104» marcaba «2 alarmas» en rojo con la línea en perfecto estado; eran los dos extintores, que no están
en la línea 104 y que pesan lo mismo que la sobrepresión.

### 5. En el móvil se rompe (medible)

![Portada en móvil](capturas/actual-inicio-390.png)

| Página (ancho de pantalla 390 px) | Ancho real del contenido |
| --- | --- |
| Inicio | 434 px |
| PLC | 423 px |
| UNS | 463 px |
| Visión | 696 px |
| Arquitectura | 831 px |

- Cinco de nueve páginas obligan a desplazarse en horizontal.
- El menú ocupa tres filas más la de estado: unos 145 px antes de ver nada.
- Las cifras de la portada salen cortadas: «4,4 b…», «1 ala…», «37 to…».
- Los rótulos del plano miden 3–4 px: no se leen.
- Objetivos táctiles por debajo de los 24 px de WCAG 2.5.8: el logotipo y la ayuda (22 × 22), casi 90
  controles del árbol UNS (16 × 22 los de plegar, 20 px de alto los nombres), las líneas del terminal MQTT (21 px) y la casilla de filtro (13 × 13).

### 6. Contraste (medible)

Medido con la fórmula de WCAG sobre los colores de `styles.css`.

| Par | Contraste | Mínimo | |
| --- | --- | --- | --- |
| Texto principal sobre tarjeta | 15,2:1 | 4,5 | bien |
| Texto secundario (`--soft`) sobre tarjeta | 8,4:1 | 4,5 | bien |
| Texto tenue (`--faint`) sobre tarjeta, a 11–12 px | **4,4:1** | 4,5 | no llega |
| Borde de botones (`--steel`) | **2,1:1** | 3 | no llega |
| Borde de campos y desplegables (`--line`) | **1,2:1** | 3 | no llega |
| Borde de la insignia «normal» | **2,3:1** | 3 | no llega |
| Cian, ámbar y rojo como texto | 9,9 · 8,8 · 6,5:1 | 4,5 | bien |

El texto se lee; lo que no se ve son los límites de los controles.

### 7. Tipografía (medible)

- La hoja de estilos pide «Inter» y «JetBrains Mono», pero la consola no las sirve. Cada visitante ve una
  fuente distinta según su sistema.
- Hay **12 tamaños** de letra en uso: 11, 11,5, 12, 12,5, 13, 13,5, 14, 15, 18, 20, 22 y 28 px. Diferencias de
  medio píxel no crean jerarquía, crean ruido.
- Inicio, PLC, UNS e Histórico no tienen título de página; el resto sí.

### 8. Idioma e identificadores en crudo (medible)

- Inglés mezclado: «Healthy», «online», «replay», «topics», «msg/s», «reads 201 · read_errors 0 · published
  172», «gateway online», «state connected», «Choose file / No file chosen», la explicación del modelo («The
  fire extinguisher hangs securely…») y Grafana («No data», «Last 30 minutes»).
- Nombres internos como texto: «Fuera_de_soporte», «manometro», «termomanometro», «extintor-ext-14».
- Decimales de tres maneras: «4,2 bar» en la portada, «4.194 bar» en el UNS y «4.2 bar» en Grafana.

### 9. La página de Visión no empieza por la historia (parte medible, parte criterio)

![Visión](capturas/actual-vision-1280.png)

- Abre en EXT-12, un extintor (orden alfabético), no en el manómetro PI-104 de la historia.
- La columna «Resultado» dice «Sin analizar» y queda vacía aunque el robot lea ese punto cada ronda.
- No hay ninguna comparación con el PLC, que es justo lo que la historia promete.
- Con respuestas grabadas enseña «replay» como modelo y «0 ms» de latencia media: cifras que no dicen nada.
- En «Últimas lecturas» hay miniaturas en negro, sin texto visible, siempre de los mismos puntos (visto en
  local y en público). La consola debe mirar la causa.
- El aviso de que la foto va a Gemini (Google) está en gris a 12 px, debajo del botón.
- La caja sobre la foto usa cian o ámbar: colores de estado encima de una imagen que ya tiene los suyos.

### 10. Lo simulado casi no se dice (medible)

- La palabra «simulado» aparece una vez, en el título de una tarjeta de la página PLC.
- El recorrido de bienvenida dice «Todo lo que ves está funcionando ahora mismo» y «No es una animación». Es
  cierto para el software y confuso para la planta, que no existe.

### 11. Detalles de acabado (medible)

- PLC: el rótulo «s7comm» queda tapado por la caja del cortafuegos (se lee «7comm»).
- Histórico: «Abrir en Grafana» se monta sobre los controles de Grafana; el panel va en gris sobre el azul de
  la consola y en inglés.
- «Provocar sobrepresión» está en tres páginas con aspecto de botón secundario y del color de los avisos.
- MQTT: la página abre con una caja negra vacía («Esperando mensajes que pasen el filtro…»).
- Portada: insignia «11/11» sin decir de qué; el diagrama enseña direcciones IP internas de contenedores.

## Qué es criterio y no defecto

Para no mezclarlo con lo anterior:

- El azul noche de fondo. Es coherente con andersein.com; no es un error. La propuesta lo cambia por un gris
  neutro por una razón (que el color de estado destaque más), pero es una decisión de gusto.
- La densidad de las páginas técnicas (UNS, MQTT, arquitectura). Para quien las busca, está bien.
- Las tarjetas redondeadas con borde en todo. Funciona; solo uniforma demasiado.

## Resumen: los cinco que más pesan

1. La portada no cuenta la historia ni guarda recuerdo de ella.
2. Una lectura vieja se enseña como si fuera de ahora, incluso en rojo.
3. Sin conexión, la consola dice «Sin alarmas».
4. El color no tiene un significado fijo: el cian lo es todo y la alarma no destaca.
5. En el móvil, cinco páginas se desbordan y el plano no se lee.
