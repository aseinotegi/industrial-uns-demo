# Reglas de desarrollo de la plataforma UNS

Valen para los cuatro repositorios (`industrial-uns-demo`, `plc-mqtt-gateway`, `poi-vision-inspector`,
`plant-console`). La demo es pública: tratar cada cambio en `main` como candidato a producción. No presentar una
comprobación local como garantía de producción; lo pendiente sigue pendiente y se documenta en `docs/calidad/`.

- **La demo funciona siempre.** `docker compose up --build` desde cero y `scripts/smoke-test.sh` en verde antes de
  fusionar todo lo que cambie el comportamiento de la demo. Un PR que rompe la historia del README no se fusiona.
- **Seguridad OT.** Mínimo privilegio: cada servicio con su usuario MQTT y su ACL, la pasarela nunca escribe en el
  PLC, las órdenes del robot solo en lista blanca, Grafana y la base con usuarios de solo lectura, la consola en
  modo escaparate para internet. Cada control lleva su **prueba negativa** (lo prohibido falla). No relajar un
  control para que algo funcione: se pide al maestro.
- **Pruebas deterministas.** Sin red, sin Gemini ni otros modelos reales, sin reloj real ni caché del
  desarrollador: respuestas grabadas, tiempo inyectado. Cada arreglo con una prueba de regresión que falle antes.
  Probar comportamiento y límites, no reproducir la implementación. Ninguna prueba omitida para ponerse en verde.
- **Datos honestos.** Las fotos y datos del dataset llevan su licencia y créditos; no inventar lecturas ni
  presentar simulación como planta real. Lo simulado se dice.
- **Secretos fuera de Git y de las imágenes** (`.env`, tokens del túnel, claves de Gemini, contraseñas MQTT y de
  base). `.env.example` sin valores reales.
- **Contratos versionados** entre repositorios (topics y cargas MQTT, ACL, JSON del inspector, API de la consola):
  productor antes que consumidor, compatibles hacia atrás mientras haya consumidores del formato viejo.
- **Entradas acotadas** en todo lo que llega de internet (fotos, cuerpos, reglas, frecuencia): límites de tamaño,
  presupuesto y errores HTTP definidos.
- **Arquitectura que grita (Screaming Architecture).** Las carpetas cuentan de qué va cada repositorio, no con
  qué está hecho: se organizan por dominio (historia, planta, visión, reglas, robot, PLC, UNS, histórico…), no por
  tipo técnico (`components/`, `hooks/`, `utils/`, `routes/`). Las carpetas nuevas de dominio van en castellano, sin
  tildes y en minúscula (`vision/`, `reglas/`, `compartido/`). Un dominio no entra en las tripas de otro: usa lo que
  ese expone (`index.ts`, `__init__.py`). Lo que usan dos o más dominios va a `compartido/`.
  - **Adaptadores y lógica.** Dentro de cada dominio, el código que habla con un marco o con E/S va en ficheros con
    el nombre de lo que adapta: `api.ts`, `http.py`, `mqtt.py`, `db.py`, `s7.py`, y los componentes de React en
    `.tsx`. El resto es lógica de dominio y no importa React, FastAPI, paho, psycopg, snap7 ni red. Cada repositorio
    lo comprueba con una prueba de arquitectura que lee los imports.
  - **Pruebas.** En la web van junto al código (`*.test.ts`). En Python van en `tests/<dominio>/`, para que
    `testpaths` las siga recogiendo. Un commit de movimientos recoge las mismas pruebas antes y después: se compara
    `pytest --collect-only -q` y el recuento de `npm test`, y se pone la cifra en el PR. Un PR de movimientos pasa
    también la prueba de humo, porque puede cambiar los puntos de entrada de los Dockerfile y del Compose. Antes de
    mover nada se ajusta `zonas.json`.
  - **Movimientos aparte.** Las reorganizaciones van en commits que solo mueven ficheros (`git mv` e imports),
    separados de los cambios de comportamiento.
- **Entorno de referencia**: Python 3.10–3.13 (matriz de CI), `ruff check` y `ruff format --check` con la
  configuración de cada `pyproject.toml`; en la consola, además, la compilación y las pruebas de la web.
- **Cada PR** explica el problema, el comportamiento resultante, las pruebas ejecutadas y las limitaciones, y
  actualiza `docs/calidad/` si cierra o abre un hallazgo.
- **Desplegar** solo una revisión identificable, con imagen de reversión y la demo pública comprobada después.

Estas reglas no añaden solicitudes de autorización a acciones ya autorizadas por el director.
