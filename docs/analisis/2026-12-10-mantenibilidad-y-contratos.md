# Análisis: pruebas, CI, contratos y documentación (10/12/2026)

Analista: `analista` · Encargo del maestro: primer análisis a fondo, área de **mantenibilidad**
(pruebas, CI, contratos entre repositorios, versiones, documentación y zonas). Sin Compose levantado
(lo cubre otro analista); sí pruebas, ruff, mypy y compilación web en worktrees propios.

Revisiones analizadas (`origin/main` el 10/12/2026):

| Repositorio | Commit | Versión |
| --- | --- | --- |
| industrial-uns-demo | `c76b214` | 1.0.0 |
| plc-mqtt-gateway | `ff9b454` | 1.0.0 |
| poi-vision-inspector | `aee775d` | 1.0.0 |
| plant-console | `60c8825` | 1.0.0 |

## Resumen

Las pruebas de los cuatro repositorios **pasan y son deterministas** (sin red, en orden aleatorio, sin
Gemini), y hoy **no hay desajustes reales** entre productores y consumidores: lo he comprobado cruzando el
código de los repositorios, no solo leyéndolo. El problema está en lo que **protege** esa coherencia:

1. La prueba de humo da verde aunque fallen 7 de sus comprobaciones (H1).
2. `main` no está protegida en ningún repositorio y nada prueba los satélites contra la demo antes de que
   lleguen a producción (H2, H3).
3. La composición pública (ACL del escaparate, consola en `SHOWROOM`, Grafana 13) no se prueba nunca (H4).
4. Los contratos solo existen como copias sincronizadas a mano en 3–4 sitios, sin pruebas de contrato (H7).

## Lo comprobado sin hallazgo

| Comprobación | Resultado |
| --- | --- |
| `pytest -q` (Python 3.11 local) | demo 124 · pasarela 46 · inspector 78 · consola 43: **todas pasan** |
| `ruff check` y `ruff format --check` con la ruta de la CI | limpio en los cuatro (ruff 0.17.6). También `scripts/` y `.claude/equipo` de la demo |
| `mypy` (inspector) y `poi-inspect check` | sin errores |
| Web de la consola: `npm ci && npm run build` (Node 22 en local) | compila (`tsc -b` + vite, 237 kB) |
| Sin red: `unshare -rn` con solo `lo` arriba, `HOME` inexistente | las cuatro suites pasan. Sin `lo` fallan 1 prueba de la pasarela y 2 de la consola: usan sockets locales (servidor Snap7, TCP), no internet |
| Orden aleatorio (`pytest-randomly`, semillas 11, 22, 33) | todas pasan |
| Omitidas / xfail | ninguna xfail; un único `skipif(win32)` en `test_equipo_zonas.py:191` (enlaces en Windows), aceptable |
| Gemini en pruebas | no se llama: proveedor `replay` y clientes falsos |
| DB1 del mundo frente a la pasarela | `pack_db` (world.py:383) decodificado con `plan_reads`/`Tag.decode` de la pasarela y `config/plc-gateway.yaml`: los 9 tags salen con su valor, topic y unidad |
| Respuestas grabadas frente al inspector real | el `Inspector` del satélite con `config/inspector.yaml` de la demo y `dataset/respuestas-de-prueba.json` da en las 10 fotos el valor de `fotos.csv` (PI-402 `uncertain`, `no_legible`, como debe) |
| Inspector frente a ACL | los 7 `uns_topic` de los tres `config/inspector*.yaml` (y su `/inspeccion`) están en la ACL de `inspector`; perfiles y POI idénticos en los tres ficheros |
| Estado de servicios frente a ACL | `Bus(name)` coincide con `MQTT_USERNAME` en cada servicio, así que `pattern write planta1/servicios/%u` vale |
| Consola web frente a cargas | los campos que lee la web (`bbox_2d`, `other_boxes`, `checks`, `status_reason`, `inspection_id`, `image_file`, `rumbo`, `bateria`, `destino`, `orders`…) existen en los productores |
| Grafana frente al historian | consultas a `measurements`/`events` con las columnas del esquema de `historian.py:31-44` |
| `acl` frente a `acl.showroom` | hoy solo difieren en `topic write planta1/servicios/rules/config/set` (correcto) |
| Último CI de la demo (run 48536868755) | todos los «✓» de la prueba de humo aparecen; construyó consola `60c8825`, inspector `aee775d` |
| Zonas | los 210 ficheros versionados de los cuatro repositorios tienen dueño con `zonas.py dueno` |

Cobertura de líneas (`pytest-cov`, orientativa): demo 64 % (`bus.py` 0 %, `sim.py` 0 %, `rules.py` 65 %),
pasarela 78 % (`publisher.py` 37 %), inspector 82 % (`service.py` 69 %), consola 89 %. Lo crítico sin
cubrir está en H5 y H8.

## Hallazgos

Severidad: **crítica** (rompe la demo pública o un control de seguridad ya), **alta** (lo romperá sin
avisar), **media** (coste o riesgo claro), **baja** (orden y claridad).

### H1 · alta · La prueba de humo da verde aunque fallen 7 de sus comprobaciones

- **Dónde**: `industrial-uns-demo/scripts/smoke-test.sh:22-35` y `:46-47`.
- **Qué pasa**: el script usa `set -euo pipefail`, pero las comprobaciones van como `cmd && echo "✓ …"`.
  En bash, un fallo en una lista `&&` no dispara `set -e`: si falla, simplemente no se imprime el «✓» y el
  script sigue hasta `exit 0`. Afecta a: Grafana con su panel, la consola ve el robot, la web servida, el
  mapa del robot, **la segmentación** (el `assert` de Python de las líneas 28-35) y la lectura de Grafana
  en la base. Solo fallan de verdad: el anónimo rechazado (38-41), la orden desde la consola (42-45) y el
  `DELETE` de Grafana (48-51).
- **Reproducción** (comprobado):
  ```bash
  bash -c 'set -euo pipefail; if true; then false | grep -q x && echo "✓ check"; [ 1 = 2 ] && echo "✓ other"; echo "LLEGA AL FINAL"; exit 0; fi'; echo "rc=$?"
  # LLEGA AL FINAL / rc=0
  ```
  En la demo: con la consola caída (`docker compose stop console` tras la historia) el script sale con 0.
- **Impacto**: la CI y el despliegue dan por buena una demo sin consola, sin Grafana o con la
  segmentación rota. Es la red de seguridad de todo lo demás.
- **Dueño**: operacion (`industrial-uns-demo/scripts/smoke-test.sh`).
- **Arreglo**: una función `check "descripción" cmd…` que imprima ✓ o ✗ y haga `exit 1` en el fallo; todas
  las comprobaciones con ella. **Prueba**: ejecutar el script con un servicio parado (`console`) y exigir
  código ≠ 0; dejarlo como paso de la CI (`docker compose stop console && ! ./scripts/smoke-test.sh --solo-comprobar`).

### H2 · alta · `main` sin protección en los cuatro repositorios

- **Dónde**: configuración de GitHub de `aseinotegi/{industrial-uns-demo,plc-mqtt-gateway,poi-vision-inspector,plant-console}`.
- **Qué pasa** (comprobado): `gh api repos/aseinotegi/<repo>/branches/main/protection` → `404 Branch not protected`
  en los cuatro; 0 rulesets. Se puede fusionar con la CI en rojo, o empujar directamente a `main`.
- **Impacto**: la producción compone los satélites desde `main`; un push o una fusión con la CI roja llega
  a demo.andersein.com en la siguiente reconstrucción.
- **Dueño**: operacion (CI y protección); requiere sesión del director en `gh` (no cambia exposición
  pública, es reversible, pero conviene avisarle).
- **Arreglo**: protección de rama (o ruleset) en `main`: PR obligatorio, comprobaciones requeridas
  (`test (3.10…3.13)`, `demo`/`web`/`image`/`docker` según repo), sin force-push ni borrado.
  **Prueba negativa**: `git push origin HEAD:main` desde una rama de prueba debe fallar;
  `gh api …/branches/main/protection` debe devolver 200.

### H3 · alta · Nada prueba un satélite contra la demo antes de que llegue a producción

- **Dónde**: `industrial-uns-demo/docker-compose.yml:87`, `:137`, `:219` (`build: https://github.com/aseinotegi/<satélite>.git#main`);
  `industrial-uns-demo/.github/workflows/ci.yml:3-5` (solo `push` y `pull_request` de la demo); CI de los
  satélites (no levantan la demo).
- **Qué pasa** (comprobado en código):
  - La CI de la demo solo corre cuando cambia la demo. Un cambio en `main` de un satélite no dispara nada:
    la demo pública lo coge en su siguiente reconstrucción sin haber pasado la prueba de humo (no hay
    `schedule`, `workflow_dispatch` ni `repository_dispatch`).
  - Las URL de `build` están fijas a `#main`: no hay forma de ejecutar la prueba de humo de la demo contra
    la **rama de un PR** de un satélite sin editar el Compose. La regla de CLAUDE.md («la prueba de humo de
    la demo contra las ramas de los PR antes de fusionar el segundo») hoy no se puede cumplir.
  - Sin fijar commit, no hay imagen de reversión identificable de cada satélite (la CI solo deja el SHA en
    el log de BuildKit).
- **Impacto**: el orden «productor antes que consumidor» depende de la memoria del equipo; una fusión en un
  satélite puede romper la historia pública sin que ninguna CI lo haya visto.
- **Dueño**: operacion (`docker-compose.yml`, workflows de los cuatro).
- **Arreglo**: (a) `build: ${PLC_GATEWAY_GIT:-https://github.com/aseinotegi/plc-mqtt-gateway.git#main}` (y
  lo mismo para inspector y consola) para poder apuntar a una rama o a un SHA; (b) en la demo, `schedule`
  diario y `workflow_dispatch` con entradas de ref por satélite; (c) en cada satélite, un job que haga
  checkout de la demo y ejecute la prueba de humo con su propio commit (`PLC_GATEWAY_GIT=…#${{ github.sha }}`).
  **Prueba**: un PR de satélite con un cambio que rompa el contrato (p. ej. renombrar `value`) debe poner
  en rojo ese job.

### H4 · alta · La composición pública no se prueba nunca, y la prueba de humo no vale contra ella

- **Dónde**: `industrial-uns-demo/docker-compose.publico.yml` (entero), `config/mosquitto/acl.showroom`,
  `scripts/smoke-test.sh:42-48`.
- **Qué pasa**:
  - (comprobado) Ninguna CI usa `docker-compose.publico.yml`. Lo que solo existe en producción no tiene
    prueba: la ACL `acl.showroom`, la consola con `SHOWROOM=true` y `UPLOADS=true` integrada con el resto,
    el inspector con `POI_TRIAL_PROVIDER=gemini`, `RETENTION_DAYS=7` y **Grafana `grafana/grafana:13.2.5`**
    (`publico.yml:74`) cuando la CI prueba `grafana/grafana-oss:11.3.0` (`docker-compose.yml:198`): el panel
    provisionado y el anónimo de solo lectura se prueban en una versión dos mayores por detrás de la que
    sirve la demo pública. Una errata en `acl.showroom` impide arrancar el broker **solo** en producción.
  - (deducido del código) La prueba de humo usa contraseñas de demostración fijas (`-u console -P demo-console`,
    `-u explorer -P explorer`, líneas 42-43). Con las contraseñas reales de `.env` (obligatorias en
    `publico.yml`) la publicación y la suscripción fallan por autenticación, `grep` no encuentra nada y la
    comprobación «la consola no puede mandar órdenes» **pasa sin haber probado nada**. Además el script hace
    `docker compose up -d --build`: no sirve para «verificar la demo pública» sin reconstruirla.
  - (comprobado) `docker compose -f docker-compose.yml -f docker-compose.publico.yml config --quiet` con
    variables ficticias renderiza bien: el fichero es válido, lo que falta es ejecutarlo.
- **Impacto**: los controles que más importan a un visitante de internet (escaparate, ACL pública, Grafana
  público) no tienen prueba negativa automática.
- **Dueño**: operacion.
- **Arreglo**: un job de CI «publico» que arranque con `docker-compose.publico.yml` (secretos ficticios
  generados en el job, `cloudflared` y `GEMINI_API_KEY` neutralizados con un `docker-compose.ci.yml`) y
  compruebe: `PUT /api/reglas` → 403; publicar en `planta1/servicios/rules/config/set` con el usuario
  `console` → descartado; Grafana 13 sirve el panel `linea-104` como anónimo y rechaza `/login`. La prueba
  de humo debe leer las contraseñas de las mismas variables que el Compose (`${MQTT_PASSWORD_CONSOLE:-demo-console}`)
  y separar «arrancar» de «comprobar» (`--solo-comprobar`) para poder verificar sin reconstruir.

### H5 · media · El motor de reglas no contesta si una regla trae un número no numérico, y su parte MQTT no tiene pruebas

- **Dónde**: `industrial-uns-demo/src/uns_demo/rules.py:96` (`float(threshold)`), `:101` (`float(max_age_s)`),
  `:328-333` (`on_set` solo captura `RuleError`); consumidor: `plant-console/src/plant_console/app.py:416-419`.
- **Qué pasa**: `parse_rules` deja escapar `ValueError`/`TypeError` en vez de `RuleError` cuando un umbral
  o `max_age_s` no es un número. En `on_set` no se captura, la excepción la absorbe `Bus._on_message`
  (`bus.py`, `except Exception`) y el motor **no publica respuesta**: la consola espera 6 s y devuelve
  `504 «el motor de reglas no ha contestado»` en vez de `422` con el motivo.
  - Reproducción (comprobado):
    ```bash
    cd industrial-uns-demo && python -c "
    from uns_demo.rules import parse_rules
    for v in ('abc', None):
        try: parse_rules({'rules':[{'id':'a','when':[{'topic':'t','above':v}],'clear_when':[{'topic':'t','below':1}]}]})
        except Exception as e: print(type(e).__name__, e)"
    # ValueError could not convert string to float: 'abc'
    # TypeError float() argument must be a string or a real number, not 'NoneType'
    ```
    De extremo a extremo (deducido): `curl -X PUT localhost:8000/api/reglas -H 'Content-Type: application/json' -d '{"rules":[{"id":"a","when":[{"topic":"t","above":"x"}],"clear_when":[{"topic":"t","below":1}]}]}'` → 504.
    Desde la web basta un `NaN` (que `JSON.stringify` convierte en `null`).
  - También se aceptan condiciones con `topic` vacío o con comodines (`planta1/#`), que nunca se cumplen
    porque la comparación es exacta (`rules.py:243`): una regla «válida» que jamás salta.
  - `main()` del motor (líneas 273-379: `on_set`, recarga del fichero, `publish_states`, borrado de reglas
    retiradas) no tiene ninguna prueba; es el camino por el que la consola cambia la lógica de la planta.
- **Impacto**: en local (o con el escaparate desactivado) el editor de reglas parece colgado; el error no
  llega al usuario. En la demo pública el PUT está cerrado (403), así que no afecta a visitantes.
- **Dueño**: planta (`src/uns_demo/rules.py`, `tests/`).
- **Arreglo**: en `Condition.parse`, convertir con `try/except (TypeError, ValueError)` → `RuleError`; exigir
  `topic` válido sin comodines (`uns.path` por niveles o regex); extraer `on_set` a una función pura
  (`apply_set(engine, message, allowed) -> outputs`) y probarla. **Pruebas de regresión**: `above: "abc"`,
  `above: null`, `max_age_s: "x"`, `topic: ""`, `topic: "planta1/#"` → `RuleError`; `apply_set` con una
  regla inválida devuelve un `announce("error", …)` con el `request` del mensaje.

### H6 · media · Dependencias e imágenes sin fijar: la CI y la demo pueden romperse sin cambiar código

- **Dónde**: `pyproject.toml` de los cuatro (`dependencies` y `dev` solo con `>=`), Dockerfiles
  (`python:3.12-slim`, `node:22-alpine`), `docker-compose.yml:41` (`eclipse-mosquitto:2`), workflows
  (`actions/*@v4/v5`).
- **Qué pasa** (comprobado): no hay fichero de bloqueo ni de restricciones en Python. Cada `pip install`
  de la CI y cada `docker compose up --build` resuelve lo último: hoy fastapi 0.166, starlette 1.10,
  pydantic 2.14, google-genai 3.9, python-snap7 3.8, ruff 0.17.6, pytest 9.2. Señales ya visibles:
  - la consola avisa `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated; install httpx2`
    (las pruebas dejarán de funcionar cuando se retire);
  - `ruff>=0.5` sin techo: un cambio de estilo de `ruff format` pone la CI en rojo en los cuatro a la vez;
  - el log de la CI avisa de que `actions/checkout@v4` usa Node 20, ya obsoleto.
  (El mínimo `python-snap7>=2.0` sí funciona: comprobado que `snap7.type.SrvArea` existe en 2.0.0.)
- **Impacto**: la demo pública se reconstruye con versiones que nunca pasaron la CI; un fallo así no tiene
  revisión a la que volver.
- **Dueño**: operacion (`pyproject.toml`, Dockerfiles, workflows).
- **Arreglo**: un `constraints.txt` (o `uv.lock`) por repositorio, usado en Dockerfile y CI
  (`pip install -c constraints.txt …`); fijar `ruff==…` en `dev`; imágenes base por versión menor (o
  digest); Dependabot/Renovate semanal para subirlas con PR. **Prueba**: la CI instala con las
  restricciones; un job semanal sin restricciones avisa (sin bloquear) de lo que se romperá.

### H7 · media · Los contratos no están escritos en un sitio ni tienen pruebas de contrato

Hoy coinciden (ver «comprobado sin hallazgo»), pero cada contrato vive en varias copias mantenidas a mano:

| Contrato | Productor | Copias en consumidores | Prueba que las une |
| --- | --- | --- | --- |
| Mensaje UNS (`value`, `unit`, `ts`, `source`, `quality`) | `uns_demo/uns.py:11-16` | inspector `service.py:65-95`, consola `live.py`, web | ninguna entre repos |
| DB1 (offset, tipo, topic) | `world.py:371-391` | `config/plc-gateway.yaml:22-41`, `plant-console/web/src/topics.ts:32-42` | ninguna (`test_world.py:89` fija offsets a mano) |
| Esquema de respuesta del inspector | `poi_inspector/prompt.py` | `industrial-uns-demo/tests/test_world.py:164` (copia el conjunto `common`) | copia, no import |
| Topics de la demo | `uns_demo/uns.py:42-61` | `topics.ts:8-29`, `app.py:88-111`, `config/servicios.yaml`, `rules.yaml`, Grafana | ninguna |
| ACL por usuario | `config/mosquitto/acl` | `acl.showroom` (copia íntegra menos una línea) | ninguna |
| Estado de servicio | `bus.py` `{"value":"online"}` | pasarela `publisher.py` `{"gateway":"online"}` en `…/status`, `ts` con `+00:00` en vez de `Z`, sin `source`/`quality` | caso especial en `plant-console/src/plant_console/services.py:87` |

- La única descripción del UNS es la tabla del README de la demo (`README.md:101-116`), y está incompleta:
  faltan `planta1/ensayos/vision/{foto,estado,resultado}`, `planta1/robots/robot-01/ultima-foto/<poi>`,
  `planta1/servicios/inspector/config`, `planta1/servicios/historian/db`,
  `planta1/servicios/plc-gateway/{status,status/plc,stats}` y `planta1/simulacion/perturbacion/resultado`.
  La API de la consola solo está en el docstring de `app.py:1-25`. El contrato S7 → MQTT sí está bien
  documentado en el README de la pasarela.
- Nada versiona estos contratos (no hay `contract_version` en cargas ni documento con versión).
- **Impacto**: un cambio en un lado (renombrar un campo, mover un offset, añadir un POI con un topic nuevo)
  pasa todas las pruebas unitarias y solo se ve en la prueba de humo, que además es blanda (H1). Un topic
  de un POI nuevo que no esté en la ACL se descarta en silencio en el broker.
- **Dueño**: el documento, **sin dueño hoy** (`zonas.py dueno industrial-uns-demo/docs/contratos.md` →
  `SIN DUEÑO`, ver H13); las pruebas, cada dueño de consumidor: planta (demo y pasarela), vision,
  consola, operacion (ACL).
- **Arreglo**: `docs/contratos.md` en la demo con topics, cargas, retención, quién publica/consume, ACL y API
  de la consola, con versión; y pruebas de contrato **en el consumidor**, sin red, contra el fichero del
  productor de la otra rama (`git show`/checkout en CI):
  1. demo: `pack_db` + `config/plc-gateway.yaml` leídos con el `Tag.decode` de la pasarela (lo que hice a mano);
  2. demo: cada `uns_topic` de `config/inspector*.yaml` está permitido para `inspector` en `acl` y `acl.showroom`;
  3. demo: `acl.showroom` = `acl` − `…/rules/config/set` (test sobre los dos ficheros);
  4. demo: el `Inspector` real (extra `test`) con `config/inspector.yaml` + respuestas da los valores de `fotos.csv` (lo que hice a mano);
  5. consola: `DB1` de `topics.ts` igual a `config/plc-gateway.yaml` de la demo.

### H8 · media · Faltan pruebas negativas de controles críticos

- **Dónde**: `plc-mqtt-gateway/src/plc_gateway/plc.py` y `tests/`; `scripts/smoke-test.sh`; `robot.py:72-104`.
- **Qué pasa** (comprobado por lectura y cobertura):
  - «La pasarela nunca escribe en el PLC»: cierto en el código (solo `db_read`), pero **ninguna prueba** lo
    exige; un `db_write` futuro no rompería nada.
  - ACL: solo hay prueba negativa de «consola → orden» (y es vacua con contraseñas reales, H4). Sin prueba:
    inspector, pasarela, robot o historian publicando `…/xv-104/orden`; la pasarela escribiendo
    `planta1/exterior/pi-104/presion`; la consola publicando reglas con `acl.showroom`.
  - `serve_photos` del robot (filtro `PHOTO_NAME`, `robot.py:77-104`) y el servidor HTTP del mundo
    (`world.py:414-483`) no tienen pruebas: son los que impiden leer ficheros fuera del dataset por HTTP.
  - `bus.py` y `sim.py`: 0 % de cobertura.
- **Impacto**: los controles que la demo enseña como argumento (solo lectura, mínimo privilegio) pueden
  romperse sin que ninguna prueba se ponga roja.
- **Dueño**: planta (pasarela, robot, mundo); operacion (prueba de humo/ACL).
- **Arreglo**: pasarela: un cliente Snap7 falso que falla en cualquier método distinto de `connect`,
  `db_read`, `get_connected`, `disconnect`, y la prueba de integración con el simulador comprobando que el
  DB no cambia. ACL: tabla de casos (usuario, topic, debe-pasar) en la prueba de humo con contraseñas leídas
  del entorno, o una prueba con `mosquitto` en un contenedor de la CI. Robot: `GET /fotos/../pyproject.toml`
  y `/fotos/%2e%2e/…` → 404.

### H9 · media · Versiones y CHANGELOG: todo en 1.0.0, sin CHANGELOG y con la versión duplicada

- **Dónde**: `pyproject.toml` (los cuatro, `version = "1.0.0"`); `src/uns_demo/__init__.py:3`,
  `src/plc_gateway/__init__.py:3`, `src/poi_inspector/__init__.py:3` (`__version__ = "1.0.0"`);
  `plant-console/web/package.json:4`.
- **Qué pasa** (comprobado): no existe ningún `CHANGELOG.md` en los cuatro repositorios (CLAUDE.md los
  exige y los asigna al maestro); no hay etiquetas git. La versión está duplicada en `__init__.py`, que es
  zona de planta/vision, mientras el maestro solo puede escribir `pyproject.toml` (`compartidos` en
  `zonas.json`): al subir versión, `plc-gateway --version` seguirá diciendo 1.0.0. La revisión que corre
  no es visible desde fuera (ni `/api/estado` de la consola ni etiqueta de imagen), así que «desplegar
  solo una revisión identificable» no se puede verificar.
- **Dueño**: maestro (CHANGELOG, versión); planta y vision (`__init__.py`); consola (`/api/estado`);
  operacion (etiquetas `org.opencontainers.image.revision` en imágenes).
- **Arreglo**: `__version__ = importlib.metadata.version("<paquete>")` (una sola fuente); CHANGELOG inicial
  «1.0.0 — estado de partida» en cada repo; etiquetas `vX.Y.Z` al fusionar; la consola expone versiones y
  commits de los servicios que conozca. **Prueba**: `plc-gateway --version` coincide con `pyproject.toml`.

### H10 · media · Huecos de la CI respecto a AGENTS.md

- **Dónde**: `plant-console/.github/workflows/ci.yml:12`, `:23-36`; `industrial-uns-demo/.github/workflows/ci.yml:19-20`;
  `poi-vision-inspector/.github/workflows/ci.yml:23`.
- **Qué pasa** (comprobado):
  - La consola prueba Python `3.10, 3.12, 3.13`: **falta 3.11** (AGENTS.md pide 3.10–3.13). Su insignia del
    README lo refleja. (En local con 3.11 pasa: es solo hueco de CI.)
  - La web de la consola no tiene ninguna prueba ni lint (`package.json` solo `dev`, `build`, `typecheck`);
    AGENTS.md habla de «las pruebas de la web». La lógica de `live.ts`, `format.ts` y el constructor de
    reglas (`RulesPage.tsx`, 477 líneas) no tiene red.
  - El inspector valida en CI solo su propio `config/inspector.yaml` (`poi-inspect check`); los tres
    `config/inspector*.yaml` de la demo se validan solo al arrancar el contenedor.
  - La CI de la demo pasa ruff solo por `src tests` (hoy `scripts/` y `.claude/equipo` están limpios, pero
    nada lo asegura).
  - Sin `concurrency` (dos ejecuciones completas por cada push a una rama con PR: `push` + `pull_request`).
- **Dueño**: operacion (workflows, `package.json`); consola (pruebas web).
- **Arreglo**: añadir 3.11 a la matriz; `vitest` con pruebas de `format.ts` y del modelo de reglas; en la
  demo, `ruff check .` y un paso que valide `config/inspector*.yaml` con el `poi-inspect check` del satélite;
  `concurrency: ${{ github.workflow }}-${{ github.ref }}`.

### H11 · baja · Copias viejas del código versionadas en `build/lib/`

- **Dónde**: `industrial-uns-demo/build/lib/uns_demo/*.py` (8 ficheros), `poi-vision-inspector/build/lib/poi_inspector/**` (15).
- **Qué pasa** (comprobado): `diff -rq build/lib/uns_demo src/uns_demo` → 7 ficheros distintos y falta
  `sim.py`; en el inspector difieren 4. Son restos de `pip install .`. No entran en las imágenes
  (`COPY src`), pero cualquier búsqueda (`grep -r`) o agente encuentra dos versiones de cada función.
- **Dueño**: operacion (`*/build/**`, `.gitignore`).
- **Arreglo**: `git rm -r build` y `build/` en `.gitignore` de la demo y del inspector (la pasarela ya lo tiene).

### H12 · baja · Documentación desalineada con el código

Comprobado, fichero a fichero:

| Dónde | Dice | Realidad | Dueño |
| --- | --- | --- | --- |
| `industrial-uns-demo/README.md:199` (y `.es.md`) | 91 pruebas | 124 (109 sin las del equipo) | planta |
| `poi-vision-inspector/README.md:183` (y `.es.md:185`) | 54 pruebas | 78 | vision |
| `plant-console/README.md:94` | 25 pruebas | 43 | consola |
| `plant-console/README.md:50`, `README.es.md:41`, `industrial-uns-demo/README.md:149` (y `.es.md`) | la consola escribe «dos peticiones» (reglas y perturbación) | tres: también `planta1/ensayos/vision/foto` (ACL líneas 68-70) | consola, planta |
| `poi-vision-inspector/README.md` | — | no documenta `PHOTO_TOPIC`, `STATUS_TOPIC`, `TRIAL_TOPIC`, `MAX_PHOTO_AGE_S`, `POI_TRIAL_URL`, `POI_TRIAL_RETRIES` | vision |
| `industrial-uns-demo/.env.example` | — | faltan `RETENTION_DAYS`, `POI_TRIAL_MODEL`, `GRAFANA_IMAGE`, `ACL_FILE` | operacion |
| `industrial-uns-demo/.env.example:5` | `INSPECTOR_CONFIG=inspector.gemini.yaml` activo | quien copia el fichero solo para poner contraseñas pasa a Gemini (gasta cuota, o falla sin clave) | operacion |
| `industrial-uns-demo/README.md:114` | `planta1/servicios/<service>` = `online`/`offline` | la pasarela publica en `…/plc-gateway/status` con `{"gateway":"online"}` | planta |
| `plant-console/README.md:108` | páginas sin «Robot» | existe `RobotPage.tsx` | consola |

El README de la pasarela coincide con el código (comandos, variables, contrato de topics).

### H13 · baja · Zonas: todo tiene dueño hoy, pero no lo nuevo que hace falta

- **Qué pasa** (comprobado): los 210 ficheros versionados de los cuatro repositorios tienen dueño.
  Pero `tests/test_equipo_zonas.py:51` solo recorre la demo; los satélites no tienen esa prueba.
  Y ficheros que este análisis propone crear no tendrían dueño: `industrial-uns-demo/docs/contratos.md`
  → `SIN DUEÑO` (cualquier `docs/*.md` nuevo fuera de los listados), con lo que la prueba de zonas lo
  bloquearía. `docs/calidad/` (revisor) aún no existe.
- **Dueño**: maestro (`zonas.json`).
- **Arreglo**: dar dueño a `industrial-uns-demo/docs/contratos.md` (propuesta: operacion, que custodia la
  ACL, con revisión obligatoria de los dueños afectados) y un patrón por defecto para `docs/**`; ampliar la
  prueba de zonas a los satélites cuando estén al lado (`~/plataforma/<repo>`), saltándola con motivo si no.

### H14 · baja (sospechado) · La comprobación de ACL de la prueba de humo puede fallar sin motivo

- **Dónde**: `scripts/smoke-test.sh:42-44`.
- **Qué pasa**: se escucha `planta1/exterior/xv-104/orden` 4 s y se busca la palabra `cerrar`. Si en esa
  ventana el motor de reglas manda la orden real (la historia se repite cada ~90 s con `WORLD_TIME_SCALE=0.25`),
  la prueba dice «✗ the console could send an order» sin que la consola haya hecho nada.
- **Arreglo** (operacion): publicar un valor único (`prueba-acl-$RANDOM`) y buscar ese valor.

### H15 · baja · La web fija el sitio y los perfiles del inspector

- **Dónde**: `plant-console/web/src/topics.ts:5` (`SITE = "planta1"`), `web/src/pages/VisionPage.tsx:44`
  (`"manometro" | "extintor"`) y `:55` (`"planta1/ensayos/vision"`).
- **Qué pasa**: el servidor admite `SITE` por entorno y los perfiles vienen de la configuración del
  inspector, pero la web los tiene escritos. Con otro `SITE` o un perfil nuevo, la web no lo ve.
- **Dueño**: consola. **Arreglo**: tomar `site` de `/api/estado` y los perfiles de `servicios/inspector/config`.

## Orden de trabajo propuesto

1. **H1** (operacion): endurecer la prueba de humo. Es pequeño y es la red de todo lo demás.
2. **H2** (operacion, con el director al tanto): protección de rama en los cuatro `main` con las comprobaciones
   requeridas. Sin esto, el resto se puede saltar.
3. **H3** (operacion): satélites parametrizables en el Compose + CI programada en la demo + job de humo en
   los satélites. Hace posible la regla «productor antes que consumidor».
4. **H5** (planta): `RuleError` en todas las conversiones y pruebas de `on_set`. Arreglo acotado con prueba
   de regresión clara.
5. **H4** (operacion): job de CI con la composición pública y la prueba de humo con contraseñas del entorno.
6. **H7 + H13** (maestro da dueño a `docs/contratos.md`; luego planta, vision, consola y operacion, cada uno
   sus pruebas de contrato).
7. **H6** (operacion): restricciones de dependencias y Dependabot.
8. **H8** (planta, operacion): pruebas negativas de solo lectura, ACL por usuario y rutas del robot.
9. **H9, H10** (maestro, operacion, consola): CHANGELOG y versión única; 3.11 y pruebas web.
10. **H11, H12, H14, H15**: limpieza y documentación, en PR pequeños de cada dueño.

## Cómo se ejecutó

Worktrees en `~/plataforma/.trabajo/<repo>/analista-mantenibilidad` desde `origin/main`, entornos virtuales
dentro de cada uno (Python 3.11.2, Node 22, ruff 0.17.6). Comandos:

```bash
.venv/bin/pip install -e ".[dev]"            # inspector: ".[dev,gemini]"
.venv/bin/ruff check <rutas de la CI> && .venv/bin/ruff format --check <rutas de la CI>
.venv/bin/pytest -q -rsxX
unshare -rn sh -c 'ip link set lo up && HOME=/nonexistent .venv/bin/pytest -q'   # sin red
.venv/bin/pytest -q --randomly-seed=11      # y 22, 33
.venv/bin/pytest -q --cov=<paquete> --cov-report=term-missing
cd web && npm ci && npm run build            # consola
gh api repos/aseinotegi/<repo>/branches/main/protection
python3 ~/plataforma/.claude/equipo/zonas.py dueno $(git ls-files | sed 's#^#<repo>/#')
```

Las comprobaciones cruzadas (DB1, inspector con respuestas grabadas, ACL frente a POI) se hicieron con
guiones de un solo uso que importan el código de los dos repositorios; H7 propone convertirlas en pruebas.
No se levantó Compose ni se llamó a Gemini.
