# Cambios de industrial-uns-demo

Qué cambia en cada versión y por qué, para quien usa la demo. Formato: [semver](https://semver.org/lang/es/).

## 1.1.5 — 24/12/2026

### Arreglado
- Grafana ya no se queda sin memoria ni se reinicia. La versión que corría en la demo pública (13.2.5) vivía pegada a su tope de 384 MB sin ninguna visita, porque arrancaba 12 complementos que no se usan, y cada carga de página comprimía al vuelo el código de la web (unos 267 MB más). Ahora va en la 13.2.9, sin esa compresión (Cloudflare ya comprime hacia el visitante), solo con el complemento de PostgreSQL, con un límite interno de memoria y un tope de 512 MB sin swap. Medido en local: unos 180 MB en reposo y menos de 200 con tres navegadores.
- Las gráficas piden los datos resumidos según la ventana: ampliar a 24 h o a 7 días ya no trae cientos de miles de filas. Con la ventana de 10 minutos el detalle es el de antes. La tabla «Ronda del robot» mira el último día y el panel se refresca cada 10 s.
- La CI falla si una consulta del panel vuelve a leer las medidas sin resumir.
(#60, #63, PR #64)

## 1.1.4 — 11/12/2026

### Arreglado
- Cuando la planta simulada vuelve a abrir la XV-104, la consola y Grafana lo ven en un par de segundos. Antes nadie lo publicaba hasta que el robot volvía a pasar por la válvula, así que la siguiente sobrepresión empezaba con la válvula «cerrada» en pantalla. Ahora el robot pregunta por la válvula cada 2 s y publica solo si cambia. El topic, la carga y quien publica siguen igual.
- Si el simulador tarda en contestar, la consulta se rinde en 1 s y el robot sigue moviéndose.
(#55, PR #57)

## 1.1.3 — 11/12/2026

### Arreglado
- En Grafana, la franja «Alarma y válvula» ya dice lo mismo que el recuadro XV-104. Antes la franja se cortaba en el último evento y no llegaba a «ahora», y «abierta» tenía el color del fondo, así que parecía que la válvula seguía cerrada cuando el recuadro decía «Abierta». Ahora cada fila empieza con el estado de antes de la ventana y acaba en el actual, «Abierta» tiene su color y no se escribe texto dentro de las barras (ya no sale «ALAnormal»). Grafana sigue siendo de solo lectura.
- La prueba de humo comprueba que la franja cubre toda la ventana y acaba en lo mismo que el recuadro.
(#52, PR #54)

## 1.1.2 — 10/12/2026

### Arreglado
- En reposo, la foto del manómetro PI-104 y el PLC ya coinciden. La planta simulada descansaba a 4,2 bar y la única foto real del PI-104 por debajo de la alarma marca 5,3 bar, así que la consola decía «No coinciden». Ahora la presión normal simulada es 5,3 bar. El pico de 8 bar, el ciclo de 6 minutos y el rearme por debajo de 5,5 bar siguen igual.
- Las reglas tienen nombres cortos, que son los que se ven en la consola: «Sobrepresión en la línea 104», «Nivel alto en T-101», «EXT-12 fuera de su soporte» y «EXT-14 fuera de su soporte».
- Una prueba fija que los extintores solo avisan y no dan órdenes.
(#33, PR #35)

## 1.1.1 — 10/12/2026

### Arreglos
- El histórico ya no se para para siempre por un mensaje que la base no acepta: se limpia o se descarta solo, se
  cuenta, y el resto se sigue guardando. La cola en memoria tiene tope. (#19, PR #22)
- Si la base se cuelga, el historian no se bloquea: sigue recibiendo del broker sin que este lo eche, avisa con
  `sin-conexion` en su salud y, cuando la base vuelve, escribe lo acumulado y vuelve a `ok`. (#19, PR #22)

## 1.1.0 — 10/12/2026

### Novedades
- El Compose acepta `CONSOLE_PORT`, `GRAFANA_PORT` y `BROKER_PORT` (por defecto 8000, 3000 y 1883) para levantar
  la demo junto a otra sin chocar. Ver la cabecera de `docker-compose.yml` y `.env.example`. (#9, PR #25)

### Arreglos
- La prueba de humo (`scripts/smoke-test.sh`) sale en rojo y dice qué ha fallado si falla cualquier comprobación;
  antes daba verde con la consola, Grafana o la segmentación rotas. Exige además todas las etiquetas del PLC en el
  histórico, la inspección de PI-104 y el árbol UNS con `planta1/`, y pregunta a Compose en qué puertos están sus
  servicios. Un trabajo nuevo de la CI (`demo-rojo`) comprueba que de verdad sale en rojo. (#9, PR #25)

## 1.0.4 — 10/12/2026

### Seguridad
- Cada contenedor de la demo tiene tope de memoria, CPU y procesos: un servicio desbocado ya no puede tumbar la
  máquina. La demo local suma unos 2,5 GiB y 2 núcleos como máximo. (#3, PR #23)
- En la composición pública la consola ya no publica ningún puerto en el host: solo se llega a ella por el túnel.
  (#3, PR #23)
- Un trabajo nuevo de la CI (`compose`) falla si algún servicio pierde sus topes o si la composición pública
  publica un puerto.

## 1.0.3 — 10/12/2026

### Arreglos
- `docker compose run --rm tree` vuelve a enseñar el árbol UNS de la planta. Entraba en el broker sin usuario, el
  broker lo rechazaba y decía «el espacio de nombres está vacío». Ahora entra con su usuario de solo lectura y, si
  el broker lo rechaza, lo dice. (#16, PR #17)

## 1.0.2 — 10/12/2026

### Arreglos
- Una regla con un umbral que no es un número (texto, vacío, NaN, infinito) o con un topic vacío o con comodines
  (`+`, `#`) ya no deja al motor de reglas sin contestar: se rechaza con el motivo y la consola lo enseña (422) en
  lugar de quedarse esperando hasta dar «no ha contestado» (504). La lista blanca de órdenes del robot no cambia.
  (#10, PR #11)

## 1.0.1 — 10/12/2026

### Seguridad
- El usuario de solo lectura con el que Grafana consulta la base tiene ahora un tope de disco temporal (64 MB) y
  una memoria de trabajo por defecto más baja (16 MB). Una consulta pesada de un visitante falla antes y no llena
  el disco de la Raspberry. Es una mitigación parcial: no impide que una consulta se quede con toda la memoria de
  la base; eso lo resolverán el tope de memoria de cada contenedor y el cambio en lo que Grafana expone al
  público (#3, #5). (#4, PR #8)
