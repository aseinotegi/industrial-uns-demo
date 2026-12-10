# Análisis de seguridad de la plataforma UNS (10/12/2026)

Analista: agente `analista` (IA). Encargo del maestro: seguridad de los cuatro repositorios
(`industrial-uns-demo`, `plc-mqtt-gateway`, `poi-vision-inspector`, `plant-console`) en `main`
(`industrial-uns-demo` c76b214, `plc-mqtt-gateway` ff9b454, `poi-vision-inspector` aee775d,
`plant-console` 60c8825).

## Cómo se ha hecho

- Lectura del código y la configuración de los cuatro repositorios.
- `docker compose -f docker-compose.yml -f docker-compose.publico.yml config` con valores ficticios en el
  entorno, para ver lo que de verdad monta la composición pública (no se ha levantado el Compose completo: lo
  hace otro analista).
- Un Mosquitto aislado (imagen `eclipse-mosquitto:2`, la configuración y `acl.showroom` del repositorio, 64 MB de
  tope) y `mosquitto_pub/sub` con cada usuario, para probar la ACL.
- Un Postgres 16 y un Grafana 13.2.5 aislados (topes de 256 y 384 MB), con el rol `grafana` creado igual que
  `historian.py` y las variables de Grafana de `docker-compose.publico.yml`, para probar qué puede hacer un
  visitante anónimo.
- La consola en local (`create_app` con `SHOWROOM=true`, `UPLOADS=true`, sin broker) para medir memoria y
  límites.
- Las pruebas de los cuatro repositorios (consola 43, pasarela 46, demo 124 en verde; inspector 76 en verde y 2
  que necesitan el extra `gemini`, que la CI sí instala), `pip-audit` de cada uno (con el extra `gemini` en el
  inspector), `npm audit --package-lock-only` de la web, y una búsqueda de claves en `git log -p --all` de los
  cuatro.
- **Nada se ha probado contra demo.andersein.com.** Todo lo que se dice de producción sale de su configuración
  en el repositorio; el `.env` real de producción no se ha visto.
- Todo lo levantado se ha retirado (`docker rm -f`, `docker network rm`).

Leyenda: **comprobado** = ejecutado y visto; **leído** = comprobado leyendo el código, sin ejecutarlo;
**sospechado** = deducido, falta confirmarlo.

## Resumen

| ID | Severidad | Qué | Estado | Dueño |
| --- | --- | --- | --- | --- |
| H1 | alta (casi crítica) | Grafana anónimo ejecuta SQL arbitrario; una sola petición hace que el sistema mate Postgres por falta de memoria | comprobado | operacion (+ planta) |
| H2 | alta | La composición pública publica la consola en `0.0.0.0:8000` y la consola se fía de `CF-Connecting-IP` | comprobado | operacion (+ consola) |
| H3 | alta | Ningún contenedor tiene tope de memoria, CPU ni procesos | comprobado | operacion |
| H4 | media | Las subidas de fotos se leen y decodifican enteras antes de comprobar el racionamiento: 30 subidas simultáneas = +500 MB | comprobado | consola |
| H5 | media | El límite de WebSockets es global (200): un solo visitante deja sin vista en vivo a los demás | leído | consola |
| H6 | media | El proveedor Gemini ignora `timeout_s`: un ensayo colgado bloquea la única cola del inspector y las rondas del robot | leído / sospechado | vision |
| H7 | media | `main` sin protección de rama en los cuatro repositorios; producción construye los satélites desde `#main` sin fijar versión | comprobado | operacion (+ maestro) |
| H8 | media | Cualquier usuario MQTT puede echar a otro servicio reutilizando su identificador de cliente | comprobado | operacion |
| H9 | media | La ACL pública (`acl.showroom`) no tiene ninguna prueba y es una copia a mano de `acl` | comprobado | operacion |
| H10 | media | En local, consola y Grafana escuchan en todas las interfaces, con contraseñas de demo y Grafana 11.3.0 (CVE-2025-4123) | comprobado | operacion |
| H11 | baja | El historian escribe con el superusuario de Postgres | comprobado | operacion + planta |
| H12 | baja | La pasarela no escribe en el PLC, pero no hay prueba negativa; el PLC simulado y el mundo aceptan escrituras sin autenticar desde `campo` | leído | planta |
| H13 | baja | El inspector acepta `image_url` también en los ensayos (SSRF en potencia) | leído | vision |
| H14 | baja | El texto que el modelo escribe sobre la foto de un visitante se difunde a todos y se guarda en el histórico | leído | consola + planta |
| H15 | baja | Higiene: `build/` versionado con código viejo, imágenes y dependencias sin fijar, versión de Grafana distinta en la página de arquitectura | comprobado | operacion + planta |

## Hallazgos

### H1 · Grafana anónimo ejecuta SQL arbitrario; una petición tumba Postgres (alta, casi crítica)

- **Dónde**: `industrial-uns-demo/docker-compose.yml:202-203` (`GF_AUTH_ANONYMOUS_ENABLED`, rol `Viewer`),
  `docker-compose.publico.yml:73-87` (lo endurece, pero mantiene el anónimo),
  `grafana/provisioning/datasources/timescale.yaml`, `src/uns_demo/historian.py:103-118` (rol `grafana`: solo
  `SELECT`, `statement_timeout = 5s`, 10 conexiones).
- **Qué pasa**: en Grafana OSS un `Viewer` puede consultar cualquier fuente de datos con `POST /api/ds/query`, y
  esa petición lleva el SQL que quiera el cliente. En la demo pública cualquiera en internet es `Viewer`
  anónimo de `demo-grafana.andersein.com`. Los controles que hay (solo lectura, 5 s, 10 conexiones) impiden
  escribir y las consultas largas, pero **no la memoria**: una agregación grande en 5 s consume cientos de MB.
- **Comprobado** (Grafana 13.2.5 y Postgres 16 aislados, configuración de producción):
  - `select current_user, version()` → `grafana`, versión de Postgres: SQL libre de un anónimo.
  - `insert into events ...` → `permission denied` (la prueba negativa de escritura se cumple).
  - `select pg_sleep(10)` → cortada a los 5 s (el tope de tiempo se cumple).
  - `select length(string_agg(repeat('x',1000), '')) from generate_series(1,400000)` → el contenedor de Postgres
    (con 256 MB de tope) **muere por falta de memoria** (`OOMKilled=true`), el postmaster reinicia en modo
    recuperación y cierra todas las conexiones (también la del historian).
  - `GET /api/datasources/uid/timescale`, `/api/datasources`, `/api/plugins`, `/api/search` → 200 a un anónimo
    (servidor, usuario y base de la fuente de datos; sin la contraseña).
- **Reproducción** (en local, nunca contra la demo pública):

  ```sh
  curl -s -X POST -H 'Content-Type: application/json' http://localhost:3000/api/ds/query -d \
   '{"queries":[{"refId":"A","datasource":{"uid":"timescale"},"format":"table",
     "rawSql":"select length(string_agg(repeat('"'"'x'"'"',1000), '"'"''"'"')) from generate_series(1,400000)"}],
     "from":"now-1h","to":"now"}'
  docker inspect <contenedor timescaledb> --format '{{.State.OOMKilled}}'
  ```

- **Impacto para quien visita**: en producción `timescaledb` **no tiene tope de memoria** (H3). Diez peticiones
  simultáneas (el límite de conexiones del rol) de hasta ~1 GB cada una (`repeat` llega a 1 GB) pueden agotar la
  memoria de la Raspberry: cae el histórico y Grafana, y el killer de memoria del sistema puede llevarse
  cualquier proceso, incluida la demo entera o gipuzkoa mugituz. Es explotable desde internet sin cuenta y con
  una herramienta tan simple como `curl`. **Sospechado**: el efecto exacto en la Raspberry de producción
  (memoria libre, swap, qué mata primero el kernel) no se ha medido.
- **Arreglo sugerido** (por orden de efecto):
  1. Inmediato (operacion): topes de memoria y CPU a `timescaledb` y `grafana` (H3), para que lo peor sea que se
     reinicie la base, no la máquina. En el rol: `ALTER ROLE grafana SET work_mem = '4MB'`,
     `SET temp_file_limit = '64MB'` (planta, en `historian.py`).
  2. Cortar la consulta libre (operacion; **cambia la exposición pública → espera-director**): servir el panel
     público como *panel compartido / public dashboard* de Grafana, que solo ejecuta las consultas guardadas en
     el servidor, y quitar el `Viewer` anónimo; o un proxy delante de Grafana que solo deje pasar a
     `/api/ds/query` las consultas del panel `linea-104` (lista blanca por huella del SQL); o, mínimo, una regla
     de Cloudflare que limite la frecuencia de `/api/ds/query` por IP.
- **Prueba sugerida**: en la prueba de humo de la composición pública, `POST /api/ds/query` con un `rawSql`
  que no está en el panel debe dar 401/403 (o, con solo el paso 1, la consulta de memoria debe acabar en error
  sin reiniciar el contenedor: `RestartCount` y `OOMKilled` sin cambios).

### H2 · La consola queda publicada en el puerto 8000 en la composición pública (alta)

- **Dónde**: `industrial-uns-demo/docker-compose.yml:233` (`ports: ["8000:8000"]`),
  `docker-compose.publico.yml:55-62` (el servicio `console` no lleva `ports: !reset []`, a diferencia de
  `broker`, `inspector` y `grafana`), el comentario de `docker-compose.publico.yml:13-15` («no port is published
  on the host, so the console's CF-Connecting-IP can be trusted») y `plant-console/src/plant_console/showroom.py:109-117`
  (`visitor()` usa `CF-Connecting-IP` sin comprobar de dónde viene la conexión).
- **Comprobado**:
  - `docker compose -f docker-compose.yml -f docker-compose.publico.yml config` (con valores ficticios) →
    `console ports=[{'target': 8000, 'published': '8000'}]`, sin `host_ip`: **todas las interfaces**. Es el único
    servicio con puerto publicado.
  - Con `create_app(Settings({"SHOWROOM": "true", "DISTURB_COOLDOWN_S": "0", "DISTURB_PER_VISITOR_HOUR": "1"}))`
    y `TestClient`: dos peticiones con `CF-Connecting-IP: 1.1.1.1` → la segunda da 429; con `2.2.2.2` y
    `3.3.3.3` vuelven a pasar. El límite por visitante es el valor de una cabecera que pone el cliente.
- **Impacto**: quien llegue al puerto 8000 de la Raspberry (la red de casa seguro; internet si el router lo
  reenvía, **sospechado**, no se ha comprobado) entra sin pasar por Cloudflare y elige su «IP» en cada petición:
  se salta los límites por visitante de ensayos y perturbación y puede gastar él solo los presupuestos globales
  (30 ensayos de Gemini por hora, 200 al día), dejando la visión sin ensayos al resto. El presupuesto de Gemini
  en sí sigue acotado por los límites globales. Además, lo que la documentación dice que garantiza el modo
  escaparate deja de ser cierto.
- **Arreglo sugerido**: operacion, `ports: !reset []` en `console` dentro de `docker-compose.publico.yml`.
  Consola, defensa en profundidad: aceptar `CF-Connecting-IP` solo si la conexión viene de la red de
  `cloudflared` (p. ej. `TRUSTED_PROXIES` con su subred) y, si no, usar la IP del socket.
- **Prueba sugerida**: en la CI de la demo, `docker compose -f docker-compose.yml -f docker-compose.publico.yml
  config --format json` y fallar si algún servicio tiene `ports`. En la consola, una prueba que con
  `SHOWROOM=true` y un cliente fuera de los proxies de confianza la cabecera no cambie el visitante.

### H3 · Ningún contenedor tiene topes de memoria, CPU ni procesos (alta)

- **Dónde**: `industrial-uns-demo/docker-compose.yml` y `docker-compose.publico.yml` enteros: ningún
  `mem_limit`, `cpus` ni `pids_limit` (comprobado con `docker compose config`). `timescaledb` tampoco lleva
  `cap_drop` (necesita algunas capacidades, pero se pueden listar).
- **Impacto**: CLAUDE.md exige topes («los dos equipos juntos no pasan de 8 GB y 3 núcleos») y la Raspberry es
  compartida con gipuzkoa mugituz. Sin topes, H1 y H4 pasan de «se reinicia un contenedor» a «se queda sin
  memoria la máquina». También afecta a las pruebas locales del equipo.
- **Arreglo sugerido** (operacion): un ancla `x-limits` con `mem_limit`, `cpus` y `pids_limit` por servicio,
  medidos en una ejecución normal (el otro analista tiene el Compose levantado: es buen momento para medirlo).
- **Prueba sugerida**: un test de la demo que lea `docker compose config --format json` y exija `mem_limit` y
  `cpus` en todos los servicios, y que la suma no pase del presupuesto acordado.

### H4 · Las subidas se procesan enteras antes de racionarlas (media)

- **Dónde**: `plant-console/src/plant_console/app.py:56-57` (cuerpo de hasta ~11 MB con subidas activas),
  `app.py:282-342` (FastAPI lee y valida el JSON entero; luego `base64.b64decode`; solo después
  `trials_at_once` y `ration`).
- **Comprobado**: consola local con `SHOWROOM=true`, `UPLOADS=true`; 30 peticiones simultáneas de 8 MB a
  `POST /api/vision/ensayos` → todas acaban en 429, pero la memoria del proceso sube de 58 MB a **556 MB** de
  pico (~16 MB por petición).
- **Reproducción**: el script está descrito arriba; en resumen, `uvicorn` con `create_app(Settings({"SHOWROOM":
  "true", "UPLOADS": "true"}), mqtt=False)` y 30 `curl --data-binary @big.json` en paralelo; mirar `VmHWM` en
  `/proc/<pid>/status`.
- **Impacto**: unos cientos de subidas a la vez (fáciles desde unas pocas máquinas, incluso a través de
  Cloudflare) se acercan a varios GB en la consola, que no tiene tope (H3). Cae la consola o la Raspberry.
- **Arreglo sugerido** (consola): rechazar antes de leer el cuerpo: en el middleware, si el `Content-Length`
  supera `SMALL_BODY_BYTES` y ya hay una subida en curso (semáforo de 1–2) o el visitante está racionado, 429 sin
  leer el cuerpo; bajar el límite (reducir la foto en el navegador a 2–3 MB es suficiente para el modelo).
- **Prueba sugerida**: con un ensayo en curso, una segunda subida grande recibe 429 sin que el manejador llegue a
  decodificarla (contar llamadas a `b64decode` o medir que el cuerpo no se ha leído).

### H5 · El tope de WebSockets es global (media)

- **Dónde**: `plant-console/src/plant_console/app.py:477-481` (`running["sockets"] >= settings.max_sockets`,
  200 por defecto, sin límite por visitante).
- **Leído**: un solo cliente que abra 200 WebSockets a `/api/ws` hace que el resto reciba el cierre 1013: la
  consola pública queda sin datos en vivo para todos mientras los mantenga abiertos. No ejecutado.
- **Arreglo sugerido** (consola): tope por visitante (p. ej. 5) además del global, con el mismo `visitor()`
  (corregido según H2).
- **Prueba sugerida**: con `MAX_SOCKETS=10` y tope por visitante 2, el tercer socket del mismo visitante se
  cierra y el de otro visitante entra.

### H6 · Un ensayo de Gemini colgado puede parar las rondas del robot (media)

- **Dónde**: `poi-vision-inspector/src/poi_inspector/providers/gemini.py:83-105` (`genai.Client` sin
  `http_options`: `timeout_s` de la configuración no se usa; en `google-genai` 3.9.0 el tiempo por defecto es
  `None`, sin límite), `src/poi_inspector/service.py:123` y `297-303` (una única cola y un único hilo para fotos
  del robot y ensayos de visitantes).
- **Leído / sospechado**: si Gemini tarda o no contesta (el propio `config/inspector.gemini.yaml` cuenta que
  algunos modelos tardaban minutos o daban 503), el ensayo de un visitante retiene el único hilo; las fotos del
  robot esperan en cola, llegan con más de `MAX_PHOTO_AGE_S` (45 s) y se descartan; PI-104 deja de publicarse y
  la regla de sobrepresión no se cumple. No reproducido (no se llama a Gemini real).
- **Impacto**: la historia del README deja de funcionar en público mientras dure el bloqueo, provocado por algo
  tan normal como un visitante subiendo una foto.
- **Arreglo sugerido** (vision): pasar `types.HttpOptions(timeout=int(timeout_s * 1000))` al cliente; cola e
  hilo separados para ensayos (o prioridad para las fotos del robot), de forma que un ensayo nunca retrase una
  ronda.
- **Prueba sugerida**: un proveedor falso que se bloquea en los ensayos; con un ensayo en curso, una foto del
  robot se procesa y publica su valor dentro de plazo.

### H7 · `main` sin protección de rama, y producción construye desde `#main` (media)

- **Comprobado**: `gh api repos/aseinotegi/<repo>/branches/main/protection` → «Branch not protected» en los cuatro
  repositorios (todos públicos). `docker-compose.yml:87`, `137`, `219` construyen los satélites desde
  `https://github.com/...#main`, sin etiqueta ni commit. Los flujos de CI no declaran `permissions:`.
- **Impacto**: un push directo a `main` de un satélite (por error de un agente o con la credencial comprometida)
  llega a la demo pública en la siguiente reconstrucción, sin CI ni revisión. CLAUDE.md pide CI con protección de
  rama.
- **Arreglo sugerido**: protección de `main` en los cuatro (PR obligatorio, CI en verde obligatoria, sin push
  forzado); `permissions: contents: read` en los flujos; fijar en la composición pública cada satélite a una
  etiqueta o commit (`#v1.2.3`) y subirla en un PR de la demo. Configurar la protección es de operacion/maestro;
  si afecta a la sesión del director con `gh`, avisarle.
- **Prueba sugerida**: un paso de CI (o `/estado`) que consulte la protección con `gh api` y falle si falta.

### H8 · Robo de sesión MQTT por identificador de cliente (media)

- **Dónde**: `industrial-uns-demo/config/mosquitto/mosquitto.conf` (no hay `use_username_as_clientid`).
- **Comprobado** (broker aislado): `rules` conectado como `uns-rules`; `console` se conecta con `-i uns-rules` → el
  broker registra «Client uns-rules disconnected: session taken over» y desconecta al motor de reglas.
- **Impacto**: si cualquier servicio queda comprometido (la consola es el que da a internet), puede echar en
  bucle al motor de reglas o al robot y parar la historia, sin tocar la ACL. Hoy requiere comprometer antes un
  servicio: defensa en profundidad.
- **Arreglo sugerido** (operacion): `use_username_as_clientid true` en `mosquitto.conf` (cada servicio tiene su
  usuario y una sola conexión; comprobar `tree` y la consola).
- **Prueba sugerida**: en la prueba de ACL (H9), conectar como `console` con el id de `rules` y comprobar que
  `rules` sigue conectado.

### H9 · La ACL pública no se prueba nunca (media)

- **Dónde**: `config/mosquitto/acl` y `acl.showroom` (copias a mano, difieren en una línea de permisos y en los
  comentarios), `scripts/smoke-test.sh:43-45` (una única prueba negativa, con la ACL local).
- **Comprobado**: ninguna prueba ni paso de CI usa `acl.showroom`. Con el broker aislado y `acl.showroom` sí se
  cumple todo lo esperado: anónimo rechazado; `console`, `inspector`, `robot-01`, `simulador`, `explorer` y
  `plc-gateway` no pueden publicar en `planta1/exterior/xv-104/orden` (solo `rules`); `console` no puede publicar
  en `planta1/servicios/rules/config/set` ni en `pi-104/presion`; `robot-01` solo lee su orden y `plc-gateway`
  no lee nada.
- **Impacto**: hoy está bien, pero un cambio en `acl` que no se copie a `acl.showroom` (o al revés) llega a
  producción sin que nada lo note.
- **Arreglo sugerido** (operacion): una prueba de matriz de ACL (usuario × topic × leer/escribir → permitido o
  no) que levante un Mosquitto con cada fichero, como la de este análisis; y generar `acl.showroom` a partir de
  `acl` (o comprobar en un test que solo difieren en la línea de `rules/config/set`).
- **Prueba sugerida**: la propia matriz, en CI, con las dos ACL.

### H10 · La composición local expone consola y Grafana a toda la red (media)

- **Dónde**: `docker-compose.yml:200` (`3000:3000`) y `233` (`8000:8000`) en todas las interfaces;
  `docker-compose.yml:205` (`demo-admin`) y `:198` (`grafana/grafana-oss:11.3.0`); `.env.example:5-6`
  (propone `INSPECTOR_CONFIG=inspector.gemini.yaml` con la clave).
- **Comprobado** (configuración): en local la consola no está en escaparate: `PUT /api/reglas`, sondas
  `/api/ciber/*` y subidas sin límites (`UPLOADS` por defecto `true`, límites a 0). Grafana 11.3.0 está afectada
  por CVE-2025-4123 (XSS por redirección abierta, corregida en 11.3.6+security-01) y su administrador tiene la
  contraseña de demo.
- **Impacto**: quien ejecute la demo en la Raspberry o en un portátil en una red compartida deja a cualquiera de
  esa red editar reglas (solo con órdenes de la lista blanca), entrar en Grafana como administrador y, si sigue
  `.env.example`, gastar su clave de Gemini sin límite. No afecta a la demo pública.
- **Arreglo sugerido** (operacion): publicar en `127.0.0.1` por defecto (`127.0.0.1:8000:8000`,
  `127.0.0.1:3000:3000`) y explicar cómo abrirlo; usar en local la misma imagen de Grafana que en producción.
- **Prueba sugerida**: el test de H2/H3 sobre `docker compose config` exige `host_ip: 127.0.0.1` en la local.

### H11 · El historian escribe como superusuario de Postgres (baja)

- **Dónde**: `docker-compose.yml:181` (`postgresql://uns:...`) y `:191` (`POSTGRES_USER: uns`, que la imagen crea
  como superusuario; comprobado en `pg_roles`: `uns rolsuper=true`).
- **Impacto**: el historian procesa todo lo que llega al UNS; usa consultas parametrizadas (leído,
  `historian.py:159-168`), así que hoy no hay inyección, pero si se comprometiera tendría la base entera (y
  `COPY ... PROGRAM`, es decir, ejecución en el contenedor de la base).
- **Arreglo sugerido** (operacion + planta): un rol propietario sin `SUPERUSER` para el historian, creado en un
  script de inicio de la base; el superusuario solo para crear la extensión.

### H12 · Solo lectura de la pasarela sin prueba negativa; el PLC simulado acepta escrituras (baja)

- **Leído**: `plc-mqtt-gateway/src/plc_gateway/plc.py:57-65` solo usa `db_read`; no hay ninguna suscripción MQTT ni
  llamada de escritura en `src/` (buscado `write`, `subscribe`, `on_message`). **No hay ninguna prueba** que lo
  asegure. En la demo, `src/uns_demo/world.py:394-407` registra el DB en un servidor Snap7 que acepta escrituras
  de cualquiera en `campo` (aunque `pack_db` lo sobrescribe cada 0,1 s), y `world.py:473` acepta `POST
  /valves/xv-104/close` sin autenticar. En `campo` están `plc-gateway` (código de otro repositorio construido
  desde `main`), `robot` y `simulador`.
- **Impacto**: hoy nada escribe. Pero una regresión en la pasarela que escribiera no la pararía ninguna prueba,
  y un servicio de `campo` comprometido podría cerrar la válvula sin pasar por las reglas. Es simulación: se
  anota para que la historia de seguridad sea coherente.
- **Arreglo sugerido** (planta): en la pasarela, una prueba con un cliente Snap7 falso cuyos métodos de escritura
  (`db_write`, `write_area`, `as_db_write`…) fallan, recorriendo conexión, lecturas y reconexión; y una prueba que
  busque esas llamadas en `src/`. Opcional: que el mundo solo acepte el cierre de válvula desde el robot.

### H13 · El inspector acepta `image_url` en los ensayos (baja)

- **Dónde**: `poi-vision-inspector/src/poi_inspector/service.py:98-105` (`load_image` usa `image_url` si viene) y
  `:213-271` (también para ensayos). El cliente `httpx` no limita el tamaño de la respuesta.
- **Leído**: la consola solo envía `image_b64` (`plant-console/src/plant_console/app.py:345-357`) y solo la
  consola puede publicar en `planta1/ensayos/vision/foto` (ACL), así que hoy no es explotable. Si algún día
  otro productor pudiera publicar ensayos, el inspector pediría cualquier URL desde la red `uns` (o
  `host.docker.internal`).
- **Arreglo sugerido** (vision): los ensayos solo con `image_b64`; tamaño máximo también en `image_url`.
- **Prueba sugerida**: un ensayo con `image_url` acaba en error sin llamar al cliente HTTP.

### H14 · La lectura de la foto de un visitante la ven todos (baja)

- **Leído**: la imagen no se guarda ni se difunde (`live.py:56-60` la quita; `historian.py` no guarda
  `ensayos/vision/foto`, con prueba). Pero el resultado (`planta1/ensayos/vision/resultado`: valor, motivo,
  evidencia en texto, cajas) llega por WebSocket a todos los visitantes conectados y queda en la tabla `events`,
  que cualquiera puede leer por H1. El README dice «la foto no se guarda ni la ve nadie más»: es cierto para la
  imagen, no para lo que el modelo dice de ella.
- **Arreglo sugerido** (consola + planta): enviar el resultado del ensayo solo a quien lo pidió (la respuesta
  HTTP ya lo lleva) y no difundir ni guardar los de imágenes nuevas, o ajustar el texto del README.

### H15 · Higiene (baja)

- `build/lib/...` versionado en `industrial-uns-demo` y `poi-vision-inspector`, con código viejo (p. ej.
  `build/lib/poi_inspector/providers/gemini.py` de 76 líneas frente a 114 en `src/`). No entra en las imágenes
  (copian `src`), pero confunde a quien busca.
- Imágenes base sin fijar por digest (`python:3.12-slim`, `node:22-alpine`, `eclipse-mosquitto:2`) y
  dependencias Python con `>=`: cada reconstrucción puede traer otra versión.
- `config/servicios.yaml` anuncia `grafana/grafana-oss:11.3.0` en la página de arquitectura; producción usa
  `grafana/grafana:13.2.5`.
- `pip-audit` y `npm audit`: **sin vulnerabilidades** en las dependencias de ejecución resueltas hoy (solo
  `pip`/`setuptools` del entorno de pruebas). Sin claves en la historia de Git de los cuatro repositorios
  (buscados patrones de Google, OpenAI, GitHub, JWT, tokens del túnel y contraseñas); `.env` está en
  `.gitignore` y `.env.example` no tiene valores reales.

## Controles que se cumplen (comprobados)

| Control | Prueba negativa |
| --- | --- |
| Broker sin anónimos | Comprobado aquí; no hay prueba automática (H9) |
| Solo `rules` publica órdenes a XV-104 (con `acl.showroom`) | Comprobado aquí con seis usuarios; en CI solo con `acl` y la consola |
| El robot solo lee su orden; la pasarela no lee nada | Comprobado aquí |
| Lista blanca de órdenes del motor de reglas | `tests/test_rules.py::test_orders_outside_the_whitelist_are_refused` |
| El robot ignora órdenes desconocidas | `tests/test_robot.py::test_unknown_orders_are_ignored` |
| Reglas de solo lectura en escaparate (consola y broker) | `plant-console/tests/test_showroom.py::test_rules_and_probes_are_read_only` y la ACL |
| Los ensayos de visión no escriben valores de planta | Leído (`service.py:278-285`); sin prueba que lo exija con la ACL |
| Rol de Grafana sin escritura y con tope de 5 s | Comprobado aquí; sin prueba automática |
| Fotos de visitantes ni guardadas ni difundidas | `tests/test_historian.py` y `test_showroom.py::test_uploads_when_enabled_are_rationed_too_and_never_kept` |
| Contenedores propios sin root, sin capacidades, sistema de ficheros de solo lectura | Configuración; `inspector`, `plc-gateway`, `grafana` y `timescaledb` sin `read_only` |
| Presupuesto de Gemini acotado (5/visitante/h, 30/h, 200/día; reintentos 1) | `test_trials_are_rationed_per_visitor_and_overall`; se puede repartir entre IP falsas si se llega al 8000 (H2) y el contador vuelve a cero si la consola se reinicia |

## Orden de trabajo propuesto

1. **H3 + H1 (paso 1) + H2** — operacion, un PR en `industrial-uns-demo`: topes de recursos, `ports: !reset []`
   de la consola en la composición pública y la prueba sobre `docker compose config`. Planta, otro PR: `work_mem` y
   `temp_file_limit` del rol `grafana`. Es lo que hoy deja a un anónimo tumbar la base o la máquina.
2. **H1 (paso 2)** — issue `espera-director`: quitar la consulta libre de Grafana público (panel compartido,
   proxy con lista blanca o regla de Cloudflare). Cambia la exposición pública.
3. **H4 + H5 + H2 (consola)** — consola: rechazar subidas antes de leerlas, tope de sockets por visitante, fiarse
   de `CF-Connecting-IP` solo desde el túnel.
4. **H6** — vision: tiempo límite real para Gemini y cola separada para ensayos.
5. **H7** — protección de rama en los cuatro y satélites fijados a etiqueta en la composición pública.
6. **H9 + H8** — operacion: prueba de matriz de ACL con las dos ACL y `use_username_as_clientid`.
7. **H10, H11, H12, H13, H14, H15** — cuando haya hueco, en este orden.
