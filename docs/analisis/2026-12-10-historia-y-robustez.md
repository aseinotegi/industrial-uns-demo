# Análisis: la historia de la demo de principio a fin y su robustez (10/12/2026)

Analista: `analista` (historia y robustez). Es uno de los tres análisis en paralelo de hoy; no repite lo que
cubren [seguridad](2026-12-10-seguridad.md) y [mantenibilidad y contratos](2026-12-10-mantenibilidad-y-contratos.md),
salvo cuando al ejecutar la demo ha salido algo nuevo, y entonces lo enlaza.

## Cómo se ha hecho

- Worktree `~/plataforma/.trabajo/industrial-uns-demo/analista-historia` desde `origin/main` (`c76b214` al
  ejecutar; el informe está revisado contra `ce8edbd`, y las líneas citadas son las de `ce8edbd`). Los satélites,
  construidos desde GitHub `#main` en ese momento: consola `60c8825`, inspector `aee775d`, pasarela `ff9b454`.
- Raspberry Pi 5 (arm64, 4 núcleos, 16 GB), Docker 29.1.5 **sin root** con el almacén de imágenes de containerd,
  Compose v5.0.2.
- Un override local **no versionado** con topes por servicio (en total ≈2,3 GB y ≈4,5 CPU como techo, muy por
  debajo en uso real) y la consola y Grafana solo en `127.0.0.1:18000` y `127.0.0.1:13000` (el puerto 8000 de la
  Raspberry está ocupado, ver H9). Los topes en el Compose versionado ya están en curso en el PR #15 de operacion
  (hallazgo H3 de seguridad), así que aquí no se repiten.
- Historia rápida (`WORLD_TIME_SCALE=0.25` y el resto de variables del README) para las pruebas de robustez, y dos
  ciclos completos a la velocidad del README para medir los tiempos reales.
- Inspector en modo `replay` (respuestas grabadas); **ninguna llamada a Gemini**.
- Grabación continua del UNS con `mosquitto_sub -u explorer` (marca de tiempo del broker) y consultas a TimescaleDB.
- Consola recorrida con Chromium sin cabeza por CDP (las 10 páginas: errores de consola, excepciones, peticiones
  fallidas y capturas).
- Al terminar: `docker compose --profile tools down -v`.

## Respuestas a las cuatro preguntas del encargo

**1. ¿`docker compose up --build` desde cero funciona en la Raspberry?** No a la primera. Con la caché vacía falla
**siempre** (3 de 3 intentos) con `image "docker.io/library/industrial-uns-demo:local": already exists` (H1), y
con el puerto 8000 de esta Raspberry ocupado falla después al publicar la consola (H9). Reintentando y con los
puertos movidos: 224 s desde cero (con un reintento; unos 160 s sin él). Los tres satélites se construyen bien
desde GitHub `#main` en arm64. En marcha, los 11 contenedores usan ≈330 MiB en total y menos del 1 % de CPU
(Grafana sube a 158 MiB y 46 % de un núcleo durante su arranque).

**2. ¿Se cumple la historia del README?** Sí, en todos los ciclos que se completaron sin provocar fallos: 2 a
velocidad real y unos 12 en modo rápido. Tiempos medidos (marca de tiempo del broker):

| Paso | Velocidad del README | Modo rápido (×4) |
| --- | --- | --- |
| PT-104 pasa de 6 bar → la foto de PI-104 lee 8,0 bar y salta la regla | 116 s y 83 s (espera a la siguiente pasada del robot; la ronda dura ≈164 s) | ≈29 s |
| Regla activa → orden `cerrar` → misión `en-camino` | < 0,2 s | < 0,2 s |
| Misión → XV-104 `cerrada` | 13 s | 3 s |
| XV-104 cerrada → PT-104 < 5,5 bar → regla `normal` | 6–7 s | 1,5–2 s |
| La historia se repite | cada 360 s (ciclo de 6 min), sin atascarse | cada 90 s |

La ventana con la presión por encima de 6 bar dura ≈196 s y la ronda ≈164 s: hoy el robot siempre llega a
tiempo, con unos 30 s de margen. La prueba de humo **pasa** (77 s con las imágenes ya construidas), pero no
comprueba la historia entera (ver H10 y el H1 de mantenibilidad).

**3. Robustez.** Se recupera sola de: reinicio del PLC simulado (la pasarela reconecta en 1 s), parada y
reinicio del broker (todos reconectan en menos de 5 s y la historia sigue), corte de la base que **rechaza**
conexiones (el historian guarda las filas en memoria y las escribe al volver; 560 filas recuperadas tras 60 s),
reinicio del inspector y del motor de reglas. **No** se recupera, o lo hace mal, en: la base que se **cuelga**
(H3), un mensaje con un carácter NUL (H2), el estado retenido tras reiniciar el broker (H4) y el robot reiniciado
a mitad de misión (H5).

**4. Lo que ve un visitante.** Ningún error de JavaScript ni excepción en las 10 páginas. El único fallo de red
es el iframe de Histórico, porque la consola da por hecho que Grafana está en el puerto 3000 del mismo host (un
efecto de haber movido los puertos, ver H9). Sí hay estados que mienten: un robot caído aparece «En ruta a
6,0 m/s» (H7), la XV-104 aparece «cerrada» con la línea a 8 bar (H6), la página de Reglas se queda en «Esperando
al motor de reglas…» tras reiniciar el broker (H4), y visión y PLC muestran 5,3 y 4,2 bar en reposo (H11).

## Resumen de hallazgos

| ID | Severidad | Qué pasa | Estado | Dueño |
| --- | --- | --- | --- | --- |
| H1 | alta | `docker compose up --build` desde cero falla siempre en Docker 29 (almacén containerd): seis servicios exportan a la vez la misma etiqueta de imagen | comprobado | operacion |
| H2 | alta | Un solo mensaje con un carácter NUL para **todo** el histórico para siempre, y el historian sigue diciendo `ok` | comprobado | planta |
| H3 | alta | Si la base se cuelga (no rechaza), el historian se bloquea, el broker lo expulsa y se pierden datos; nunca dice `sin-conexion` | comprobado | planta |
| H4 | alta | Al reiniciar el broker se pierde el estado retenido: definición de reglas, estado de 3 de las 4 reglas y estado del PLC. Una consola que arranca después enseña «Esperando al motor de reglas…» para siempre | comprobado | planta (+ operacion) |
| H5 | media | Robot reiniciado a mitad de misión: la orden se pierde, la válvula no se cierra en ese ciclo y la misión queda «en-camino» retenida | comprobado | planta |
| H6 | media | Cuando el operador simulado reabre la XV-104 (o se reinicia el mundo), nadie lo publica: el UNS y la consola dicen «cerrada» con la línea a 8 bar | comprobado | planta (+ consola) |
| H7 | media | La consola pinta un robot caído como si anduviera («En ruta», 6,0 m/s) | comprobado | consola |
| H8 | media | `docker compose run --rm tree` sale siempre vacío: `tree.py` no usa su usuario MQTT | comprobado | planta (+ operacion) |
| H9 | media | En la Raspberry del equipo no se puede ejecutar la demo ni la prueba de humo tal cual: puerto 8000 ocupado y puertos fijos en la prueba y en la consola | comprobado | operacion (+ consola) |
| H10 | baja | La prueba de humo no comprueba el orden de la historia, que se repita, la salida de `tree` ni la consola en un navegador | comprobado | operacion |
| H11 | baja | En reposo, la visión (PI-104) dice 5,3 bar y el PLC (PT-104) 4,2 bar, uno al lado del otro | comprobado | vision (+ consola) |
| H12 | baja | Durante 1,5–2 min el PLC está en alarma y la consola dice «Sin alarmas» sin explicar que espera la confirmación visual | comprobado | consola |
| H13 | baja | Al reiniciar el motor de reglas, todas pasan a `normal` sin evaluarse, aunque la línea esté a 8 bar | comprobado | planta |
| H14 | baja | Tras un corte del broker llegan tarde los mensajes encolados y las reglas los toman por recientes | sospechado | planta |

## Hallazgos

### H1 · alta · `docker compose up --build` desde cero falla siempre en Docker 29

- **Dónde**: `industrial-uns-demo/docker-compose.yml:30-31` (`x-service`: `build: .` + `image: industrial-uns-demo:local`),
  heredado por `world`, `robot`, `simulador`, `rules`, `historian` y `tree`.
- **Qué pasa**: Compose construye en paralelo seis objetivos que exportan a la misma etiqueta. Con el almacén de
  imágenes de containerd (el que trae Docker 29 por defecto, y el de esta Raspberry) el segundo en exportar falla:
  `target rules: failed to solve: image "docker.io/library/industrial-uns-demo:local": already exists`. El
  primer `docker compose up --build` del README acaba con error. El segundo intento suele pasar, porque la caché
  acorta la carrera. En la CI de GitHub (ubuntu-latest) hoy no ocurre; ocurrirá cuando sus Docker cambien de
  almacén.
- **Reproducir** (comprobado 3 de 3 con la caché vacía):
  ```bash
  docker rmi industrial-uns-demo:local; docker builder prune -af
  docker compose build    # o: docker compose up --build -d
  # → ERROR: image "docker.io/library/industrial-uns-demo:local": already exists
  ```
- **Impacto**: quien sigue el README en un Docker reciente ve fallar la demo a la primera, y lo mismo cualquier
  reconstrucción de producción con la caché vacía.
- **Arreglo sugerido**: que construya un solo servicio (p. ej. `world` con `build: .`) y que los demás usen
  solo `image: industrial-uns-demo:local` con `pull_policy: build`/`depends_on`, o una etiqueta por servicio.
- **Prueba**: en la CI, un job con el almacén de containerd (`docker/setup-docker-action` con
  `daemon-config: {"features":{"containerd-snapshotter":true}}`) que ejecute `docker compose build` en frío.

### H2 · alta · Un mensaje con un carácter NUL para todo el histórico para siempre

- **Dónde**: `industrial-uns-demo/src/uns_demo/historian.py:174-180` (si el lote falla, se devuelve **entero** a
  la cola y se reintenta igual en cada vaciado) y `:61-71` (`to_row` no limpia el texto).
- **Qué pasa**: PostgreSQL no admite `\x00` en `text` ni `\u0000` en `jsonb`. Basta un mensaje así bajo
  `planta1/#` para que cada `INSERT` del lote falle; el lote vuelve a la cola con todo lo nuevo detrás, crece sin
  límite en memoria y no se guarda nada más. El `ping` sigue funcionando, así que
  `planta1/servicios/historian/db` dice `ok` y la consola enseña «Histórico online» mientras Grafana se queda plano.
  Solo se arregla reiniciando el historian, y se pierde lo que tenía en memoria.
- **Reproducir** (comprobado): publicar con un usuario de servicio con permiso de escritura, bajo `planta1/#`,
  un mensaje cuyo `value` de texto contenga un carácter NUL. Después:
  ```bash
  # filas de los últimos 20 s: 140 antes, 0 después de 30 s
  docker compose exec -T timescaledb psql -U uns -d uns -tAc \
    "SELECT count(*) FROM measurements WHERE time > now() - interval '20 s'"
  docker compose logs historian   # write failed (PostgreSQL text fields cannot contain NUL (0x00) bytes); 415 rows kept…
  ```
- **Impacto**: hace falta un usuario MQTT que pueda publicar (cualquiera de los servicios) o un texto con NUL que
  llegue por otro camino (la respuesta de un modelo, una regla editada en local). En público la consola valida
  los identificadores de los ensayos, así que no se ha encontrado un camino directo para un visitante; pero el
  efecto es que el histórico, la mitad de la historia que se ve en Grafana, se para sin avisar.
- **Arreglo sugerido**: limpiar los NUL en `to_row` (texto y JSON); si un lote falla con un error de datos
  (`psycopg.DataError`), reintentar fila a fila y descartar con un aviso las que fallen; tope de filas en memoria
  (descartar las más viejas, contándolas); que la salud diga `sin-conexion`/`atascado` si no se escribe nada en N s.
- **Prueba**: unitaria con una conexión falsa que rechaza la fila con NUL: las demás filas se escriben y la mala
  se descarta; otra que comprueba el tope de memoria.

### H3 · alta · Si la base se cuelga, el historian se bloquea y se pierden datos

- **Dónde**: `industrial-uns-demo/src/uns_demo/historian.py:206` (`psycopg.connect(dsn)` sin `connect_timeout`
  ni keepalives), `:143-151` (`add`, en el hilo de MQTT, llama a `flush()` cuando hay 500 filas) y `:134-141`
  (`ping` usa la misma conexión).
- **Qué pasa**: con la base que no rechaza sino que no contesta (`docker compose pause timescaledb`, un disco
  lleno, una red que pierde paquetes), el `INSERT` en curso se queda esperando para siempre. Las filas se acumulan,
  al llegar a 500 el hilo de MQTT entra también en `flush()` y se bloquea, el historian deja de responder al
  keepalive y el broker lo echa (`disconnected: exceeded timeout`). Mientras tanto no publica `sin-conexion`
  porque el `ping` también está bloqueado. Al volver la base, el historian reconecta, pero lo publicado durante el
  bloqueo se ha perdido (sesión limpia).
- **Reproducir** (comprobado):
  ```bash
  docker compose pause timescaledb; sleep 120
  docker compose logs broker | grep historian   # Client uns-historian … disconnected: exceeded timeout.
  docker compose unpause timescaledb; sleep 30
  docker compose exec -T timescaledb psql -U uns -d uns -tAc \
    "SELECT date_trunc('minute',time), count(*) FROM measurements GROUP BY 1 ORDER BY 1 DESC LIMIT 6"
  # ≈450 filas/min normales; 168 y 312 en los dos minutos del cuelgue
  ```
  En comparación, con `docker compose stop timescaledb` (rechaza conexiones) se recupera bien: 560 filas del
  minuto de corte escritas al volver.
- **Impacto**: huecos en Grafana y un historian marcado `offline` sin causa visible.
- **Arreglo sugerido**: `connect_timeout=5`, keepalives TCP y `statement_timeout` en la conexión del historian;
  que `add()` nunca escriba (solo encola, con tope) y que vacíe solo el hilo de `run`; que la salud dependa de
  la última escritura correcta, no solo del `ping`.
- **Prueba**: unitaria con un `connect` falso que se bloquea: `add()` vuelve en menos de 50 ms con 1000 filas
  encoladas, y la salud pasa a `sin-conexion`.

### H4 · alta · Al reiniciar el broker se pierde el estado retenido y la página de Reglas se queda esperando

- **Dónde**: `industrial-uns-demo/config/mosquitto/mosquitto.conf:9` (`persistence false`, y `/tmp` en memoria);
  `industrial-uns-demo/src/uns_demo/rules.py:401-404` (las reglas y sus estados solo se publican al arrancar y al
  cambiar); `industrial-uns-demo/src/uns_demo/bus.py:81-89` (al reconectar solo se republica `online`);
  `plc-mqtt-gateway/src/plc_gateway/gateway.py:142-149` (`status/plc` solo al cambiar);
  `plant-console/src/plant_console/app.py` (`leer_reglas`: 503 si no hay retenido).
- **Qué pasa**: tras `docker compose restart broker` quedan 42 temas retenidos; faltan
  `planta1/servicios/rules/config` (la definición de las reglas), `planta1/reglas/nivel-alto-t-101`,
  `…/extintor-ext-12`, `…/extintor-ext-14` y `planta1/servicios/plc-gateway/status/plc`. La consola que ya estaba
  arrancada los conserva en su memoria, pero una consola que arranca después (un despliegue, un reinicio, un
  fallo) devuelve `503 el motor de reglas todavía no ha publicado sus reglas` y la página de Reglas enseña
  «Esperando al motor de reglas…» **hasta que alguien reinicie el motor de reglas**. Las tarjetas de las tres
  reglas que no cambiaron desaparecen del panel «Línea 104». La historia en sí sigue funcionando.
- **Reproducir** (comprobado):
  ```bash
  docker compose restart broker; sleep 10; docker compose restart console; sleep 6
  curl -s localhost:8000/api/reglas      # {"detail":"el motor de reglas todavía no ha publicado sus reglas"} (503)
  docker compose exec -T broker mosquitto_sub -u explorer -P explorer -v -t 'planta1/#' -W 3 --retained-only \
    | grep -c 'rules/config'             # 0
  ```
- **Impacto**: en producción, un reinicio del broker (actualización de la imagen `eclipse-mosquitto:2`, fallo,
  reinicio de la Raspberry con orden distinto de arranque) deja la página de Reglas, la que enseña el corazón de
  la historia, vacía para todos los visitantes.
- **Arreglo sugerido**: lo robusto es que cada servicio republique su estado retenido al reconectar (un gancho
  `on_connect` en `Bus` que el motor use para `announce` + `publish_states`, y la pasarela su `status/plc`); así
  da igual qué se reinicie. Persistencia del broker en un volumen (operacion) es complementaria, no sustituta.
- **Prueba**: unitaria del `Bus`/`RulesService` (una reconexión simulada vuelve a publicar la configuración y los
  estados); en la prueba de humo, `restart broker` + `restart console` y `GET /api/reglas` = 200 con 4 reglas.

### H5 · media · Robot reiniciado a mitad de misión: la válvula no se cierra en ese ciclo

- **Dónde**: `industrial-uns-demo/src/uns_demo/robot.py:198-211` y `:286-289` (la misión vive solo en memoria y
  su estado se retiene); `industrial-uns-demo/src/uns_demo/rules.py:277-286` (una regla activa no vuelve a
  ordenar hasta que se rearma); la orden no es retenida, a propósito (`robot.py:9-11`).
- **Qué pasa**: si el robot se reinicia entre la orden y el cierre, la misión se pierde. El motor no vuelve a
  ordenar porque la regla sigue activa, así que la válvula no se cierra en ese ciclo y la presión solo baja cuando
  el perfil termina por sí mismo. `planta1/robots/robot-01/mision` queda retenido en `en-camino` hasta la
  siguiente misión, y la consola enseña «Última misión: en-camino».
- **Reproducir** (comprobado, modo rápido): esperar a `mision … en-camino` en el UNS y
  `docker compose kill robot && docker compose start robot`. Medido: orden en t=32,0 s; robot muerto en 32,4 s; de
  vuelta en 33,3 s; foto de PI-104 a 8,0 bar en 47,5 s sin nueva orden; XV-104 `abierta` en 50,3 s; regla
  `normal` en 61,8 s porque la presión bajó sola.
- **Impacto**: una ventana pequeña (13 s por ciclo a velocidad real), pero en un despliegue o un fallo del robot
  el visitante ve la alarma, la orden y un robot que no hace nada.
- **Arreglo sugerido**: que el robot, al arrancar, publique la misión anterior como `cancelada` (o la borre), y
  que el motor reintente una vez la orden si la regla sigue activa y no ve `xv-104/estado = cerrada` en N s (con
  tope de reintentos, para no crear una tormenta de órdenes).
- **Prueba**: unitaria del motor con reloj inyectado: regla activa sin `cerrada` en N s → exactamente una orden
  más; con `cerrada` → ninguna. Unitaria del robot: al construir `Robot` publica la misión `cancelada`.

### H6 · media · La reapertura de la XV-104 no se publica: el UNS dice «cerrada» con la línea a 8 bar

- **Dónde**: `industrial-uns-demo/src/uns_demo/world.py:162-170` (el operador reabre la válvula al final del
  ciclo) y `:148-158` (también al provocar una sobrepresión); solo el robot publica `xv-104/estado`, al pasar por
  la válvula (`robot.py:282-284`).
- **Qué pasa**: entre la reapertura y la siguiente pasada del robot, el UNS, la consola («XV-104 cerrada», el
  símbolo de la válvula en naranja) y Grafana dicen que está cerrada mientras la presión sube a 8 bar. En la
  grabación, la regla volvió a ordenar «cerrar» una válvula que la consola daba por cerrada. Lo mismo tras
  reiniciar el mundo, que arranca con la válvula abierta (comprobado: «cerrada» durante 37 s con la válvula abierta).
- **Reproducir** (comprobado): dejar correr dos ciclos y comparar `planta1/exterior/xv-104/estado` con
  `planta1/exterior/pt-104/presion`; o abrir la página Planta con el robot parado (captura en el PR).
- **Impacto**: el visitante ve una contradicción justo en el momento que cuenta la historia.
- **Arreglo sugerido**: es lo honesto de una válvula manual sin final de carrera, pero hay que contarlo: que el
  puente del simulador publique un evento `planta1/simulacion/operador` («el operador reabre la XV-104») y que la
  consola lo enseñe y marque el estado de la válvula como «sin confirmar desde hh:mm» hasta la siguiente pasada.
- **Prueba**: unitaria del mundo (la reapertura queda registrada con su hora en `/escenario`); del puente
  (publica el evento una vez); de la consola (la XV-104 pasa a «sin confirmar»).

### H7 · media · La consola pinta un robot caído como si anduviera

- **Dónde**: `plant-console/web/src/pages/RobotPage.tsx:81-101` (`RobotCard` solo lee la posición retenida) y el
  mapa de `components/PlantMap.tsx`.
- **Qué pasa**: con el robot parado, `planta1/servicios/robot-01` está en `offline` (Last Will), pero la consola
  enseña «En ruta», «Velocidad 6,0 m/s» y el robot quieto en el plano, sin ninguna marca.
- **Reproducir** (comprobado): `docker compose stop robot` y abrir `http://localhost:8000/#/planta`.
- **Impacto**: si el robot cae en producción, el visitante ve un robot «en ruta» que no se mueve.
- **Arreglo sugerido**: si el servicio está `offline` o la posición tiene más de 5 s, el robot en gris con
  «sin señal desde hh:mm» y velocidad «—».
- **Prueba**: unitaria de la web con `servicios/robot-01 = offline` y con una posición vieja.

### H8 · media · `docker compose run --rm tree` sale siempre vacío

- **Dónde**: `industrial-uns-demo/src/uns_demo/tree.py:69-72` (crea el cliente y conecta sin
  `username_pw_set`, aunque el Compose le da `MQTT_USERNAME`/`MQTT_PASSWORD`); `scripts/smoke-test.sh:52`
  (lo imprime sin comprobarlo).
- **Qué pasa**: el broker no admite anónimos, así que lo rechaza (`Client uns-tree-1 … disconnected: not
  authorised.`) y la herramienta imprime «(the namespace is empty: is the demo running?)». La prueba de humo lo
  ejecuta en cada CI y da verde.
- **Reproducir** (comprobado): `docker compose run --rm tree`.
- **Impacto**: el comando que el Compose ofrece para «ver todo el namespace» no funciona y sugiere que la demo
  está parada.
- **Arreglo sugerido**: usar `MQTT_USERNAME`/`MQTT_PASSWORD` como `Bus`, y salir con código ≠ 0 si el broker
  rechaza la conexión o el namespace está vacío.
- **Prueba**: unitaria de `tree.main` con un cliente falso (se llaman las credenciales); en la prueba de humo,
  `docker compose run --rm tree | grep -q pt-104`.

### H9 · media · En la Raspberry del equipo no se pueden ejecutar la demo ni la prueba de humo tal cual

- **Dónde**: `industrial-uns-demo/docker-compose.yml:200` y `:233` (puertos fijos 3000 y 8000);
  `scripts/smoke-test.sh:24-28` (`localhost:8000` y `localhost:3000` fijos); la consola construye la URL de
  Grafana como «mismo host, puerto 3000» si `GRAFANA_URL` está vacío.
- **Qué pasa**: en esta Raspberry el puerto 8000 lo ocupa otro servicio (un contenedor de root), así que
  `docker compose up --build` termina con `bind: address already in use`. Para ejecutar aquí hay que mover los
  puertos con un override, y entonces la prueba de humo consulta el 8000 equivocado (otro programa) y Histórico
  no carga (`ERR_CONNECTION_REFUSED`). El equipo no puede cumplir la regla de AGENTS.md («`scripts/smoke-test.sh`
  en verde antes de fusionar») en su propia máquina sin editar el script.
- **Reproducir** (comprobado): `docker compose up --build -d` en `~/plataforma/...` → `listen tcp4 0.0.0.0:8000:
  bind: address already in use`.
- **Arreglo sugerido**: puertos por variable (`${CONSOLE_PORT:-8000}`, `${GRAFANA_PORT:-3000}`, en
  `127.0.0.1` en local, que también cierra el H10 de seguridad), la prueba de humo leyéndolos y la consola
  usando `GRAFANA_PORT` si no hay `GRAFANA_URL`. Documentar en CLAUDE.md los puertos que usa el equipo.
- **Prueba**: la prueba de humo en la CI con `CONSOLE_PORT=18000 GRAFANA_PORT=13000`.

### H10 · baja · La prueba de humo no comprueba la historia entera

Complementa los H1, H4 y H14 de [mantenibilidad](2026-12-10-mantenibilidad-y-contratos.md) (comprobaciones que no
hacen fallar el script, contraseñas fijas): aquí solo lo que sale de ejecutarla.

- **Dónde**: `industrial-uns-demo/scripts/smoke-test.sh:12-20` y `:52`.
- **Qué pasa**: `seen()` solo mira que cada evento exista, no su **orden**: `normal` lo publica también el motor al
  arrancar (`rules.py:404`), así que si el historian conecta antes que el motor, el «alarm cleared» se cumple
  sin que la alarma se haya rearmado (en esta ejecución el historian conectó después y no pasó, pero depende de
  una carrera). No comprueba que la historia **se repita** (un segundo ciclo), ni que el valor de PI-104 que
  disparó la regla viniera de la visión, ni la salida de `tree` (H8), ni la consola en un navegador. Tampoco hace
  `down -v` al terminar (lo hace la CI, no quien la lanza a mano).
- **Arreglo sugerido**: comprobar con una sola consulta ordenada por `time` la secuencia `activa → orden cerrar →
  cerrada → normal` posterior a un PI-104 > 6 con `source = inspector`; esperar a un segundo `activa`;
  `trap 'docker compose down -v' EXIT` opcional; una pasada por la consola con Chromium sin cabeza que falle con
  errores de consola (el guion usado aquí está descrito en «Cómo se ha hecho»).
- **Prueba**: provocar a mano cada fallo (parar el robot, parar el inspector) y ver que la prueba falla.

### H11 · baja · En reposo, visión y PLC no coinciden en la pantalla

- **Dónde**: `industrial-uns-demo/dataset/fotos.csv` (PI-104 solo tiene una foto a ≈5 bar y otra a 8 bar) y
  `world.py:325-330` (la cámara elige la foto del mismo lado de 6 bar).
- **Qué pasa**: con la línea a 4,2 bar, la consola enseña «Presión, visión PI-104 5,30 bar» junto a «Presión, PLC
  PT-104 4,20 bar». El README dice que «la visión y el PLC coinciden»; en reposo discrepan en 1,1 bar a la vista.
  Es honesto (la foto es real y la lectura también), pero el visitante no tiene cómo saberlo.
- **Arreglo sugerido**: una foto real del manómetro cerca de 4,2 bar (con su licencia), o que la consola explique
  «la cámara elige la foto real más parecida; coinciden en el lado de la alarma».
- **Prueba**: la de la cámara: con el dial a 4,2 bar elige una foto a menos de 0,5 bar.

### H12 · baja · El PLC está en alarma y la consola dice «Sin alarmas»

- **Dónde**: `plant-console/web/src/pages/RobotPage.tsx:103-110` (la insignia solo cuenta reglas activas).
- **Qué pasa**: a velocidad real, PT-104 pasa de 6 bar y el bit de alarma del PLC se enciende, pero la regla
  espera a la foto: 116 s y 83 s medidos, hasta ≈164 s (una ronda) en el peor caso. Durante ese tiempo la página
  Planta dice «Sin alarmas» con la tubería en rojo. Es justo lo que la historia quiere enseñar (dos fuentes
  independientes), pero no se cuenta.
- **Arreglo sugerido (enseña más)**: «PLC en alarma · esperando confirmación visual: el robot pasa por PI-104 en
  ~N s» (la distancia por la ruta está en el mapa y la velocidad en la posición).
- **Prueba**: unitaria de la web con `pt-104/alarma-alta = true` y la regla en `normal`.

### H13 · baja · Al reiniciar el motor, todas las reglas pasan a `normal` sin evaluarse

- **Dónde**: `industrial-uns-demo/src/uns_demo/rules.py:259-262` y `:404`.
- **Qué pasa**: reiniciado con la regla activa y la línea a 8 bar, el motor publica `normal` al instante
  (comprobado: activa en 16,7 s, reinicio, `normal` en 17,6 s). Si la sobrepresión sigue, volverá a saltar en la
  siguiente foto y mandará otra orden.
- **Arreglo sugerido**: publicar `desconocido` hasta la primera evaluación con valores en vivo, o no publicar
  estado al arrancar.
- **Prueba**: unitaria de `states()` recién arrancado.

### H14 · baja (sospechado) · Tras un corte del broker, lo encolado llega tarde y cuenta como reciente

- **Dónde**: `industrial-uns-demo/src/uns_demo/bus.py:64-67` (QoS 1: paho guarda lo publicado sin conexión y lo
  envía al volver); `rules.py` mide la frescura al llegar el mensaje.
- **Qué se ha visto**: tras 40 s de broker parado llegaron de golpe 7 fotos del robot y 9 estados del historian
  hechos durante el corte. El inspector descarta las fotos de más de 45 s (`MAX_PHOTO_AGE_S`), así que el riesgo
  es acotado: una lectura de hasta 45 s de antigüedad cuenta como fresca durante otros 45 s.
- **Qué falta para darlo por comprobado**: provocar el corte durante la sobrepresión y ver si la regla salta con
  una lectura vieja.
- **Arreglo sugerido**: que el motor descarte valores cuyo `ts` sea más viejo que `max_age_s` además de medir la
  llegada (el reloj del emisor solo para rechazar, nunca para dar por fresco).

## Lo que funciona (comprobado)

- La historia completa, ciclo tras ciclo, a velocidad real y rápida; el botón «Provocar sobrepresión» responde
  `ya-hay-una` mientras la presión sigue alta.
- Reinicio del PLC simulado: la pasarela pasa a `disconnected` y reconecta en 1 s.
- Broker parado 40 s y reiniciado: todos reconectan solos en menos de 5 s y la historia sigue.
- Base parada (rechaza conexiones) 60 s: el historian publica `sin-conexion`, guarda en memoria y escribe todo al
  volver.
- Inspector y motor de reglas reiniciados: reanudan en el siguiente mensaje.
- Las 10 páginas de la consola sin errores de JavaScript; la segmentación vista desde la consola (`world` y
  `timescaledb` «aislada»).

## Orden de trabajo propuesto

1. **H1** (operacion): que `up --build` funcione a la primera. Es pequeño y es la primera impresión.
2. **H2 + H3** (planta): el historian que no se atasca, en un solo PR con sus dos pruebas.
3. **H4** (planta, después pasarela): republicar el estado al reconectar; después la comprobación en la prueba de
   humo (operacion).
4. **H9 + H10 + H8** (operacion, con el arreglo de `tree.py` de planta antes): puertos por variable y una prueba
   de humo que compruebe la historia en orden, dos ciclos, `tree` y la consola. Junto con el H1 de
   mantenibilidad.
5. **H5 + H6** (planta, después consola): misión cancelada al arrancar, una orden de reintento acotada y el
   evento de reapertura de la válvula.
6. **H7, H12** (consola) y **H11** (vision): lo que ve el visitante.
7. **H13, H14** cuando haya hueco.

## Límites de este análisis

- Todo es local, en la Raspberry, con el inspector en `replay`; no se ha probado la demo pública ni Gemini.
- Las caídas se han provocado con `docker compose stop/kill/pause/restart`; no se han probado un reinicio de la
  Raspberry ni la falta de disco.
- La comparación de tiempos a velocidad real son dos ciclos; el margen ronda/ventana (≈30 s) es un cálculo con
  la ruta de `config/planta.yaml` y los tiempos medidos, no una medida de muchos ciclos.
