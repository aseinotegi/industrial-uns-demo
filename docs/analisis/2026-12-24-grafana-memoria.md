# Grafana se queda sin memoria en producción (24/12/2026)

Analista: agente `analista` (IA). Encargo del maestro para la orden de la dirección #60: averiguar por qué el
Grafana de la demo pública muere por memoria y proponer el arreglo. **Solo diagnóstico**: no se ha cambiado nada
en `main` ni en producción. `main` de esta demo en `38ac6a4`.

Leyenda: **comprobado** = ejecutado y visto; **leído** = visto en el código o en documentación, sin ejecutarlo;
**sospechado** = deducido, falta confirmarlo.

## Lo primero: producción no lleva Grafana 11.3.0, lleva 13.2.5

El encargo hablaba de `grafana/grafana-oss:11.3.0`, que es la imagen de `docker-compose.yml`. Pero la demo
pública se compone con `docker-compose.publico.yml`, que la sustituye por `${GRAFANA_IMAGE:-grafana/grafana:13.2.5}`
(`docker-compose.publico.yml:80`). Lo confirma el propio Grafana público: su versión, vista desde fuera, es
**13.2.5** (Go 1.26.10), con unos 227 MB de memoria residente, 117 MB de montón de Go en uso y sin `GOMEMLIMIT`.
Arrancó por última vez el 23/12 a las 06:56 UTC (07:56 en España), que cuadra con «unas 27 h antes» y con la última
caída hacia las 08:00 del 23/12 que cuenta la dirección.

Consecuencia práctica: **medir el Compose local mide otra versión**. Las cifras de 11.3.0 no valen para
producción (abajo se ve que 13.2.5 gasta entre 3 y 5 veces más).

Cómo se ha visto: dos peticiones de lectura, como las de cualquier visitante, al Grafana público (comprobado). El
detalle de qué deja ver Grafana a cualquiera va al director por la sesión, no aquí.

## Cómo se ha medido

- Un Postgres 16 y un Grafana aislados en la Raspberry, en un proyecto de Compose propio (`analista-grafana`),
  Grafana con el mismo tope (384 MB, 0,25 CPU, 128 procesos), la misma fuente de datos y el mismo panel
  `linea-104.json` de `main`, y las variables de Grafana de `docker-compose.publico.yml`. Puerto solo en
  `127.0.0.1`. Retirado al acabar (`docker compose down -v`).
- Datos sintéticos: 6 series de `measurements` a 1 fila por segundo durante 2 y 7 días (la densidad estimada de
  la pasarela, ver «Densidad del historian»), y 3.000–10.000 eventos de la XV-104.
- Las peticiones que hace el navegador al pintar el panel (`POST /api/ds/query`, una por panel, con las mismas
  consultas SQL) lanzadas con `curl`, en paralelo, como uno o varios visitantes.
- Memoria: `docker stats` cada 0,5 s y, dentro del contenedor, `memory.current`, `memory.swap.current`,
  `memory.peak`, `memory.events` y `memory.stat` del cgroup, más `/metrics` de Go.
- **Importante sobre la swap**: con solo `mem_limit`, Docker deja al contenedor otro tanto de swap
  (`MemorySwap` = 2 × `Memory`; comprobado en el contenedor de operacion: `memory.swap.max` = 384 MB). Producción
  tiene la misma composición, así que su Grafana tiene **384 MB de RAM + 384 MB de swap en `/var/swap`**. Las
  pruebas finales se hicieron igual.
- No se ha repetido lo que mide operacion (reposo y visores con el Compose local, que usa 11.3.0).

## Resultados (comprobado)

| Configuración | Reposo | Un visitante con «últimas 24 h» | Otros dos más | Notas |
| --- | --- | --- | --- | --- |
| 11.3.0, 384 MB, sin swap | 55–120 MB | +75 MB, bien | 3 a la vez: 304 MB, bien | La memoria sube y no baja |
| 11.3.0, 384 MB, `GOMEMLIMIT=256MiB` | 60 MB | +75 MB | 5 a la vez: pico 262 MB, luego baja a 162 MB | |
| **13.2.5, 384 MB + 384 MB swap (= producción)** | **309–341 MB, toca el tope 767 veces en 2 min**, 50 MB en swap | 254 MB en swap, sobrevive | **muere por memoria** (`OOMKilled`) | Reproduce lo de producción |
| 13.2.5, 384 MB sin swap | igual | Grafana se cuelga 1–2 min al tope y **muere** | | |
| 13.2.5, 768 MB, `GOMEMLIMIT=512MiB`, sin plugins sobrantes | 340 MB | +320 MB (pico 662 MB) | 3 a la vez: se cuelga 2,5 min al tope y se recupera | Subir el tope solo no basta |
| **13.2.5, 384 MB, `GOMEMLIMIT=256MiB`, sin plugins sobrantes, consultas agregadas** | 285 MB | 3 a la vez: pico 294 MB | **10 a la vez con 24 h: pico 307 MB**; 7 días también | 50 respuestas 200 |

Lo de cada fila:

- **Reposo de 13.2.5**: el proceso de Grafana ocupa ~190–200 MB y, además, arranca **un proceso por cada fuente de
  datos que trae dentro** (13 en la imagen: elasticsearch, loki, prometheus, mysql, mssql, tempo, jaeger, zipkin…)
  y **descarga e instala otros plugins de grafana.com en cada arranque** (17 en `/var/lib/grafana/plugins`, sin
  volumen: se repite tras cada reinicio). El cgroup se queda en 310–380 MB: ~210–240 MB anónimos y ~140 MB de
  ficheros mapeados (el binario de Grafana y los de los plugins). Vive pegado al tope y empieza a usar swap a los
  20 s de arrancar, sin ninguna visita.
- **Sin plugins sobrantes** (`GF_PLUGINS_PREINSTALL_DISABLED=true` y `GF_PLUGINS_DISABLE_PLUGINS` con las 12 fuentes
  que no usamos): queda 1 proceso de plugin (Postgres), la memoria anónima baja a ~170 MB y deja de tocar el tope
  en reposo (0 veces en 3 min). `PREINSTALL_DISABLED` solo no basta: los 13 de la imagen siguen arrancando.
- **Consultas sin agregar**: con «últimas 24 h», cada serie trae ~86.000 filas (5 paneles, 6 series, ~430.000
  filas, 3,4 MB de JSON por serie). En 13.2.5 eso son ~750 bytes de memoria por fila; en 11.3.0, ~175. Con 7 días,
  la base corta a los 5 s (`statement_timeout` del rol `grafana`), pero Grafana ya ha ido acumulando lo recibido.
- **Consultas agregadas** con `$__timeGroupAlias(time, $__interval)` y `avg(value)`: con 24 h devuelven ~1.200–1.400
  puntos por serie (lo que cabe en el ancho del panel), con 10 minutos lo mismo que ahora (el intervalo baja a 1 s).
  Es lo que hace que la memoria deje de depender de la ventana que elija el visitante.
- **`GOMEMLIMIT` no protege de una petición enorme**: una sola petición anónima que pide unas decenas de MB a la base
  tumba Grafana en 2 s, con 11.3.0 y con 13.2.5, con o sin `GOMEMLIMIT` (es el H1 del análisis de seguridad del
  10/12, que sigue abierto).

## Lo que dice el `/metrics` de producción desde el último arranque (comprobado, 24/12 11:24 UTC)

En 28 horas: **ninguna petición de consulta al panel** (`/api/ds/query`) ni carga del panel; solo unas 200
peticiones de escáneres (ficheros que no existen, `notfound`, rutas de administración con 403, el proxy de fuentes
de datos con 502). Live: 0 conexiones. Aun así la dirección lo vio con 341 MB y 229 toques del tope. Es decir:
**en producción toca el tope sin visitas**, igual que en local.

Lo que no se puede ver desde fuera: qué pasó la noche del 23/12 (los contadores se ponen a cero en cada arranque).

## Hipótesis, de más a menos probable

### H1 · Grafana 13.2.5 no cabe en 384 MB con esta configuración (muy probable; mecanismo comprobado)

- **Dónde**: `docker-compose.yml:230` (`mem_limit: 384m`, puesto el 10/12 en 8fe0fb9) y
  `docker-compose.publico.yml:80` (imagen 13.2.5). El tope se dimensionó pensando en 11.3.0.
- **Qué pasa**: en reposo ya ocupa 310–380 MB (13 procesos de plugins que no usamos, 17 plugins descargados en cada
  arranque, los servicios nuevos de la 13). Vive en el tope, el núcleo le quita caché y lo manda a swap en disco;
  cualquier carga extra llena los 384 MB de swap y muere.
- **Cifras**: producción 341 MB y 229 toques en 27 h (dirección); local 309–341 MB y 767 toques en 2 min sin visitas.
- **Lo confirma o lo descarta**: en producción, `memory.events`, `memory.swap.current` y `memory.stat` del
  contenedor, y el número de procesos `gpx_` (comandos para el director, abajo). Si la swap del contenedor está
  por encima de 0 y hay ~14 procesos `gpx_`, confirmado.

### H2 · Un visitante que amplía la ventana de tiempo (probable como detonante; mecanismo comprobado)

- **Dónde**: `grafana/dashboards/linea-104.json`, paneles 1, 6, 7, 8 y 9: `SELECT time, value … WHERE topic = … AND
  $__timeFilter(time) ORDER BY time`, sin agregar ni `LIMIT`. La retención en público es de 7 días
  (`docker-compose.publico.yml`, `RETENTION_DAYS: "7"`).
- **Qué pasa**: el panel abre con 10 minutos (la consola lo incrusta con 30 minutos), pero el enlace «Abrir en
  Grafana» de la consola lleva al Grafana completo, con selector de tiempo, y la ventana también se cambia en la
  URL. Con 24 h, un visitante suma ~320 MB en 13.2.5; con la configuración de producción, dos o tres visitas así
  bastan para matarlo.
- **Lo confirma o lo descarta**: los registros de la base en la franja de las caídas: cada consulta que corta el
  `statement_timeout` deja su SQL en el registro (`canceling statement due to statement timeout`). Si salen las
  consultas del panel con ventanas largas, confirmado. En las 28 h posteriores no hubo ninguna consulta, así que
  no es lo que pasa a diario.

### H3 · Peticiones automáticas que consultan la base a través de Grafana (posible; vulnerabilidad comprobada)

- **Dónde**: el `Viewer` anónimo (`GF_AUTH_ANONYMOUS_ORG_ROLE: Viewer`) puede mandar a la fuente de datos el SQL de
  lectura que quiera. Es el H1 del análisis de seguridad del 10/12; sigue abierto.
- **Qué pasa**: una sola petición bien elegida tumba Grafana en 2 s en cualquier versión y con cualquier tope
  razonable. Hay escáneres tocando el Grafana público (visto en `/metrics`); las 13 caídas fueron de madrugada
  (01:00–08:00), cuando apenas hay visitas humanas.
- **Lo confirma o lo descarta**: los mismos registros de la base (SQL que no es el del panel) y los de Grafana en
  la franja; en Cloudflare, las peticiones por hora y rutas de `demo-grafana` el 23/12.

### H4 · Bucle de reinicios: cada arranque vuelve a descargar los plugins (sospechado)

- 13 caídas en 7 horas y luego 27 horas estable. Cada reinicio parte de cero (sin volumen), descarga e instala 17
  plugins y llega al tope en 10 s. En local el arranque solo no lo mató (con swap libre), pero con la swap ya
  llena de antes o con una visita a la vez, sí puede. **Lo confirma**: en los registros de Grafana de la franja,
  si entre una caída y la siguiente solo hay líneas de arranque e instalación de plugins.

### H5 · Una fuga conocida de 11.3 o de Grafana Live (descartada para producción)

- Producción no lleva 11.3. No se ha encontrado ninguna fuga del servidor documentada para 11.3.x; lo que hay de
  memoria en 2026 son vulnerabilidades de denegación de servicio por memoria (macro `$__timeGroup` en las fuentes
  SQL, CVE-2026-19475; remuestreo de expresiones, CVE-2026-27879; empuje de Live, CVE-2026-28376), todas
  corregidas en 13.2.5. Live tiene 0 conexiones en producción. El refresco de 5 s con 10 minutos es barato: ~600
  filas y 21 KB por serie y panel, +2–4 MB con 3 visores (comprobado).

## Densidad del historian (leído)

- `config/plc-gateway.yaml`: la pasarela lee el PLC cada 200 ms y publica por excepción con banda muerta, más un
  latido cada 10 s. El ruido del mundo simulado (`src/uns_demo/mundo/world.py:184-260`) frente a la banda muerta:
  PT-104 σ 0,01 / banda 0,02, FT-104 σ 0,15 / 0,3, TT-104 σ 0,05 / 0,1, corriente σ 0,2 / 0,3 → del orden de
  **1 fila por segundo** por serie (hasta 5 en el peor caso); LT-101 σ 0,05 / 0,2, mucho menos. PI-104 (visión)
  solo cuando el robot pasa.
- `src/uns_demo/historico/historian.py`: guarda cada mensaje tal cual, en lotes cada segundo, con índice
  `(topic, time DESC)`.
- Ventana de 10 min: ~600 filas por serie. 30 min (consola): ~1.800. 24 h: ~86.000. 7 días: ~600.000.
- Coste del refresco por visor: 10 peticiones (una por panel, más anotaciones) cada 5 s ≈ 2 peticiones/s y
  ~130 KB. Con 20 visores, ~40 peticiones/s contra un Grafana de 0,25 CPU y 5 conexiones a la base: antes que la
  memoria se acaba la CPU.
- Panel 10 («Ronda del robot»): `DISTINCT ON (topic) … WHERE topic LIKE '%/inspeccion'` sin filtro de tiempo:
  recorre todos los eventos de 7 días en cada refresco. Pocas filas de vuelta (no es memoria de Grafana), pero
  carga la base.
- Paneles 2, 3, 5 y anotaciones: con `LIMIT` o acotados por la ventana. Bien.

## GOMEMLIMIT y GOGC (leído y comprobado)

- Grafana 11.3.0 y 13.2.5 no fijan solos el límite de Go: ni `automemlimit` en su `go.mod` ni nada en
  `defaults.ini`; producción muestra `go_gc_gomemlimit_bytes` = sin límite. El runtime de Go (≥ 1.19) sí respeta
  la variable `GOMEMLIMIT` (comprobado: con `GOMEMLIMIT=256MiB`, `/metrics` lo muestra).
- Es un objetivo blando para el **montón de Go del proceso principal**: no cuenta los procesos de plugins (cada uno
  su propio Go), ni el binario mapeado, ni la caché. Por eso hay que dejar margen: tope − (plugins + ficheros
  mapeados + margen) ≈ tope − 200–250 MB con los plugins recortados.
- Con 11.3.0 (384 MB): bajó el pico con 3 visitas de 304 a 246 MB y devolvió memoria después. Con 13.2.5 no evita
  la caída si las consultas son grandes: solo ayuda junto con las consultas agregadas.
- `GOGC` se deja en 100: con `GOMEMLIMIT`, Go solo aprieta el recolector cerca del límite. Bajar `GOGC` gastaría más
  CPU en un contenedor de 0,25 núcleos.

## Opciones de Grafana que limitan el daño sin perder seguridad

Leído en `conf/defaults.ini` de 11.3.0 y de 13.2.5 (en el contenedor). Ninguna afloja el solo lectura.

| Opción (variable) | Valor propuesto | Por qué | Estado |
| --- | --- | --- | --- |
| `GF_PLUGINS_PREINSTALL_DISABLED` | `true` | No descarga plugins de internet en cada arranque | comprobado |
| `GF_PLUGINS_DISABLE_PLUGINS` | las 12 fuentes que no usamos | -13 procesos, ~-60 MB anónimos | comprobado |
| `GOMEMLIMIT` | tope − 250 MB | El recolector actúa antes del tope | comprobado |
| `GF_DASHBOARDS_MIN_REFRESH_INTERVAL` | `10s` | Nadie puede pedir menos de 10 s; la consola ya usa 10 s | leído |
| `GF_LIVE_MAX_CONNECTIONS` | `0` | El panel no usa Live; quita el websocket | leído |
| `GF_METRICS_ENABLED` | `false` | Deja ver a cualquiera datos internos de Grafana; el detalle, al director por la sesión | comprobado |
| `GF_EXPRESSIONS_ENABLED` | `false` | El panel no usa expresiones del servidor | leído, falta probar el panel |
| `GF_UNIFIED_ALERTING_ENABLED` | `false` | No hay alertas; menos trabajo de fondo | leído, sin medir |
| `GF_DATAPROXY_ROW_LIMIT` | `20000` | Corta en el servidor consultas de más filas (por defecto 1.000.000) | leído; falta comprobar que el plugin de Postgres de 13 lo aplica |
| Panel compartido (*public/shared dashboard*) y sin `Viewer` anónimo | decisión del director | Ver abajo | comprobado en 11.3.0 y 13.2.5 |

**Panel compartido.** Es lo único que cierra H3 de raíz sin escribir un proxy: Grafana sirve el panel en
`/public-dashboards/<token>` y ejecuta en el servidor solo las consultas guardadas, con la ventana de tiempo del panel
si se desactiva su selector. Comprobado en 11.3.0 y 13.2.5: sin anónimo, `/api/ds/query` responde 401; el panel
compartido responde igual pida el visitante 10 minutos o 24 horas, e ignora el SQL que se le mande. El token se puede
fijar al crearlo (comprobado), así que un paso de arranque puede recrearlo siempre igual (Grafana no tiene volumen).
Pide decisión del director porque cambia la exposición pública (`GF_PUBLIC_DASHBOARDS_ENABLED` está a `false` a
propósito) y la URL que incrusta la consola. Limitaciones: se pierde el selector de tiempo; falta comprobar en
navegador que el refresco automático y `theme=dark` funcionan en el panel compartido.

## Versión

- **11.3.0** (la del Compose local): fuera de soporte (su rama acabó en 11.3.9, julio de 2025; la 11.x, en 11.6.16,
  junio de 2026) y con vulnerabilidades corregidas después. No volver a ella.
- **13.2.5** (producción): tiene corregidas las tres vulnerabilidades de memoria citadas. Hay parches posteriores de
  la misma rama: **13.2.9** (22/12/2026).
- **12.4.18** (22/12/2026, la rama más antigua con parches): podría gastar menos que la 13, **sin medir**.
- Recomendación: **13.2.9 fijada**, en el Compose público **y en el local** (que local y público midan lo mismo), y
  medir 12.4.18 solo si con los cambios de abajo la 13 no cabe.

## Propuesta concreta

En este orden; cada paso es de su dueño (zonas: `docker-compose*.yml` y `grafana/` son de **operacion**; la URL del
iframe, de **consola**):

1. **Consultas agregadas** en los 5 paneles de series (6 consultas): `SELECT $__timeGroupAlias(time, $__interval),
   avg(value) AS "<serie>" FROM measurements WHERE topic = '…' AND $__timeFilter(time) GROUP BY 1 ORDER BY 1`. Panel
   10 con ventana (`AND time > now() - interval '1 day'`) o con la lista de puntos. Prueba: una comprobación en la CI
   que falle si un `rawSql` de `measurements` con `$__timeFilter` no lleva `$__timeGroup`; y en la prueba de humo,
   que la consulta de 24 h devuelva ≤ 2.000 puntos por serie. Es lo que más mueve: 10 visitas con 24 h a 307 MB.
2. **Plugins recortados**, `GOMEMLIMIT`, refresco mínimo y Live apagado (tabla de arriba).
3. **Tope de 640 MB** (`mem_limit: 640m`) con **`memswap_limit: 640m`** (sin swap: si algo se escapa, que reinicie
   rápido en vez de colgarse minutos escribiendo en la tarjeta) y **`GOMEMLIMIT=400MiB`**. Margen sobre lo medido:
   reposo recortado ~285–300 MB y pico con 10 visitas ~310 MB. La suma de topes pasa de 2.752 MB a ~3.010 MB, por
   debajo de los 4 GiB que comprueba `comprobar-compose.py`. Si el director prefiere ir sobrado: 768 MB y
   `GOMEMLIMIT=512MiB`.
4. **Refresco del panel a 10 s** (`"refresh": "10s"`, igual que el iframe de la consola).
5. **Imagen 13.2.9 fijada** en los dos Compose.
6. **Decisión del director**: panel compartido sin anónimo (cierra H3) y `/metrics` cerrado.

## Comandos de solo lectura para el director (en la Raspberry, como `as`)

Sustituir `<grafana>` y `<base>` por los nombres de los contenedores (`docker ps --format '{{.Names}}'`). Las horas
del registro del núcleo suelen estar en hora local; las de Docker, en UTC.

```sh
# Imagen, reinicios y topes reales
docker inspect -f '{{.Config.Image}} reinicios={{.RestartCount}} oom={{.State.OOMKilled}} desde={{.State.StartedAt}} mem={{.HostConfig.Memory}} mem+swap={{.HostConfig.MemorySwap}}' <grafana>
# Memoria por dentro: toques del tope, swap, anónima frente a ficheros, procesos de plugins
docker exec <grafana> sh -c 'cat /sys/fs/cgroup/memory.events; echo swap=$(cat /sys/fs/cgroup/memory.swap.current); grep -E "^(anon|file|file_mapped) " /sys/fs/cgroup/memory.stat; ps -o rss,args | grep -c gpx_'
# Qué hizo Grafana en la franja de las caídas (23/12, 00:00–07:30 UTC)
docker logs --since 2026-12-23T00:00:00Z --until 2026-12-23T07:30:00Z <grafana> 2>&1 | grep -E 'Starting Grafana|level=error|plugin|Request Completed' | head -300
# Qué consultas cortó la base en esa franja (y su SQL)
docker logs --since 2026-12-23T00:00:00Z --until 2026-12-23T07:30:00Z <base> 2>&1 | grep -B1 -A2 'statement timeout' | head -200
# Versión desplegada frente a main
git -C /home/as/industrial-uns-demo log -1 --format='%h %ad %s' --date=short
```

Y en Cloudflare, para `demo-grafana`: peticiones por hora, rutas y agentes de usuario del 23/12 entre 00:00 y 08:00 UTC.

Sobre si producción va por detrás de `main`: el servicio de Grafana no ha cambiado en `main` desde el 11/12
(f5e88b9, el panel) y el 10/12 (8fe0fb9, el tope de 384 MB). Si producción tiene el tope, ponerla al día no cambia
este problema; si no lo tuviera, el tope sería justo lo que empezó las caídas.

## Pasos de despliegue, comprobación y vuelta atrás

Los preparará operacion en su PR cuando el maestro lo encargue y el director lo apruebe. Lo mínimo que tendrán que
decir: la revisión exacta que se despliega, `docker compose pull grafana && docker compose up -d grafana`, y como
comprobación, a los 15 minutos, `memory.events` sin toques nuevos del tope, swap a 0 y `/api/health` en 200; y, para
volver atrás, `GRAFANA_IMAGE=grafana/grafana:13.2.5` en `.env` y la revisión anterior del Compose.

## Fuentes

- Grafana `conf/defaults.ini` v11.3.0: https://github.com/grafana/grafana/blob/v11.3.0/conf/defaults.ini
- `go.mod` v11.3.0 y v12.4.18: https://github.com/grafana/grafana/blob/v11.3.0/go.mod
- Versiones publicadas: https://github.com/grafana/grafana/releases
- CVE-2026-19475 (macro `$__timeGroup`, memoria sin límite en fuentes SQL): https://grafana.com/security/security-advisories/cve-2026-19475
- CVE-2026-27879 (remuestreo, memoria sin límite): https://grafana.com/security/security-advisories/cve-2026-27879
- CVE-2026-28376 (empuje de Live, memoria sin límite): https://grafana.com/security/security-advisories/cve-2026-28376/
- Límite de filas de las fuentes SQL: https://community.grafana.com/t/limit-on-the-number-of-rows-in-grafana-one-million/132354
- GOMEMLIMIT con Grafana en un contenedor con tope: https://community.grafana.com/t/grafana-out-of-memory-issue/86755
- Análisis de seguridad del 10/12, H1: `docs/analisis/2026-12-10-seguridad.md`
