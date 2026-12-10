# Cambios de industrial-uns-demo

Qué cambia en cada versión y por qué, para quien usa la demo. Formato: [semver](https://semver.org/lang/es/).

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
