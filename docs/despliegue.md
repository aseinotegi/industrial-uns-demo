# Despliegue

## Prueba de humo contra las ramas de los satélites

Producción construye `plc-mqtt-gateway`, `poi-vision-inspector` y `plant-console` desde su rama `main`
(`build: https://github.com/...#main` en `docker-compose.yml`). Por eso, fusionar en `main` de un satélite cambia la
demo pública en su siguiente reconstrucción. Antes de fusionar un PR de un satélite, sobre todo si cambia un
contrato, la demo completa tiene que pasar la prueba de humo con la rama de ese PR.

El job `demo` de la CI de esta demo acepta las ramas por `workflow_dispatch`:

```sh
gh workflow run CI -R aseinotegi/industrial-uns-demo --ref main \
  -f pasarela_ref=<rama-de-plc-mqtt-gateway> \
  -f inspector_ref=<rama-de-poi-vision-inspector> \
  -f consola_ref=<rama-de-plant-console> \
  -f demo_ref=<rama-de-la-demo>          # opcional; vacío = la de --ref
gh run list -R aseinotegi/industrial-uns-demo --workflow CI --event workflow_dispatch -L 1
gh run view <id> -R aseinotegi/industrial-uns-demo --log   # o el resumen del job en la web
```

- Cada entrada vale por defecto `main`. Solo se cambian las que hacen falta, y se pueden combinar varias ramas
  de PR distintos para probarlas juntas.
- Las entradas admiten un nombre de rama o un commit completo (40 caracteres hexadecimales). Cualquier otra cosa
  se rechaza antes de llegar a Compose, también una rama que no existe.
- `.github/scripts/satelites-desde-ramas.sh` genera un override de Compose que **solo sustituye `build:`** de
  `plc-gateway`, `inspector` y `console`. Usuarios, ACL, límites y redes siguen siendo los de
  `docker-compose.yml`. Cada rama se resuelve **una vez** a su commit, y el override construye ese commit, no la
  rama: si la rama avanza o se borra a mitad de run (por ejemplo, al fusionar su PR), el run construye lo que anotó.
  El resumen del job deja escrito qué commit de cada repositorio se ha probado.
- En `push` y `pull_request` las tres entradas son `main`, que es lo mismo que compone producción.
- `demo_ref` sirve para probar a la vez un PR de la demo y uno de un satélite (contrato productor/consumidor). Con
  `demo_ref`, todos los jobs (`test`, `compose`, `demo` y `demo-rojo`) prueban esa rama de la demo. El script del
  override se toma del workflow lanzado, no de `demo_ref`, así que funciona con ramas de la demo que aún no lo
  tienen.
- El workflow corre con `permissions: contents: read` y sus checkouts con `persist-credentials: false`: el código
  de una rama ajena a `main` no recibe un token con escritura ni lo encuentra en `.git/config`.

Para fusionar el PR del satélite, el run correspondiente tiene que estar en verde y enlazado en el PR.

En local se puede hacer lo mismo sin la CI:

```sh
export COMPOSE_PROJECT_NAME=<agente>-<tema>
PASARELA_REF=<rama> .github/scripts/satelites-desde-ramas.sh /ruta/propia/satelites.yml
export COMPOSE_FILE=docker-compose.yml:/ruta/propia/satelites.yml
CONSOLE_PORT=18000 GRAFANA_PORT=13000 BROKER_PORT=11883 ./scripts/smoke-test.sh
docker compose down -v
```
