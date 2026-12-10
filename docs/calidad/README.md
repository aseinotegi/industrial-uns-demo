# Registro de riesgos

Riesgos que no se resuelven en un solo PR. Lo mantiene el revisor. El detalle técnico está en el informe
enlazado. Aquí no se describe cómo explotar nada: el repositorio es público.

| ID | Estado | Informe | Issues que lo cierran | Notas |
| --- | --- | --- | --- | --- |
| SEG-2026-12-10/H1 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H1) | #3 (S1), #4 (S2, PR #8), #5 (S3, espera-director) | S2 es una mitigación parcial. S1 cubre también H3 (topes de los contenedores) |
| SEG-2026-12-10/H2 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H2) | #3 (S1, parte Compose), aseinotegi/plant-console#1 (S4, parte consola: CF-Connecting-IP) | La composición pública publica la consola en el host; el arreglo de S1 lo quita y la CI lo comprueba. Falta desplegarlo, verificar en producción que no queda ningún puerto publicado y que su Compose admite `!reset` (2.24.4 o posterior). Parte consola en plant-console#2 (aprobado): `TRUSTED_PROXIES` por defecto confía en todas las redes privadas, también la red local, así que solo es eficaz cuando la consola no tenga puerto publicado. Pendiente (operacion): fijar la subred de `publica` y pasarla como `TRUSTED_PROXIES` en la composición pública |
| SEG-2026-12-10/H3 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H3) | #3 (S1) | Topes de memoria, CPU y procesos en todos los servicios, comprobados en CI y con la prueba de humo en la Raspberry. Falta desplegarlo |
| SEG-2026-12-10/H4 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H4) | aseinotegi/plant-console#1 (PR #2, aprobado) | Las subidas se procesan antes de racionarlas; ver informe H4. El arreglo rechaza antes de leer el cuerpo; falta desplegarlo y comprobar en producción, detrás de Cloudflare, que el visitante recibe el aviso de espera. El tope de foto sigue en 8 MiB (propuesta aparte) |
| REV-2026-12-10/R1 | abierto | Revisión de aseinotegi/poi-vision-inspector#5 | pendiente (maestro u operacion) | La CI de un satélite no pasa la prueba de humo de la demo: el job `demo` construye los satélites desde `#main`, y producción también. Un PR de un satélite (movimientos, contratos) solo se comprueba de extremo a extremo después de fusionarlo, cuando ya está en camino a la demo pública. Hace falta poder pasar la prueba de humo contra la rama del PR (referencia del `build:` por variable o una rama temporal de la demo). También afecta a aseinotegi/plant-console#15 (reorganización completa del servidor): allí la equivalencia se comprobó con una sonda de rutas, cabeceras y límites, y arrancando la imagen, no con la prueba de humo |
| REV-2026-12-10/R2 | abierto | Revisión de aseinotegi/poi-vision-inspector#5 | aseinotegi/poi-vision-inspector#5, aseinotegi/poi-vision-inspector#6 | En #5 (aprobado, sin fusionar), la prueba de arquitectura del inspector ya detecta marcos, HTTP y E/S de ficheros fuera de los adaptadores, y la E/S pasa a `servicio/http.py`, `evaluacion/ficheros.py` y `proveedores/fichero_respuestas.py`. Queda: `servicio/mqtt.py` mezcla el bucle del servicio con el cableado MQTT (#6), y la prueba aún no detecta un módulo interno importado como nombre (`from ..dominio import modulo`). La prueba de arquitectura de la consola (aseinotegi/plant-console#15, aprobado) tiene el mismo hueco: `from ..planta import fotos` pasa; los imports absolutos `plant_console.x.y` sí se detectan |
| REV-2026-12-10/R3 | abierto | Revisión de aseinotegi/plant-console#13 | pendiente (consola) | La tarjeta «Histórico» da por parado al historiador si su latido (`planta1/servicios/historian/db`, cada 5 s) tiene más de 15 s, y esa edad se calcula con el reloj del navegador del visitante frente al `ts` del historiador. Si el reloj del visitante va más de 15 s adelantado, verá «sin señal» con el historiador en marcha; si va atrasado, la parada tardará más en notarse. Se resolvería si la consola calculara la edad en el servidor, o si enviara su hora al navegador para corregir el desfase. Tampoco basta usar el `t` de recepción, que también sale del reloj del servidor |
| SEG-2026-12-10/H5 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H5) | aseinotegi/plant-console#1 (PR #2, aprobado) | Tope de WebSockets por visitante (5 por defecto en escaparate). Cuenta por IP: un público detrás de la misma salida (charla, oficina) comparte el tope. Una `TRUSTED_PROXIES` mal puesta junta a todos los visitantes en uno. Falta desplegarlo |

## Estados

- **abierto**: el riesgo existe en producción y no hay ninguna mitigación desplegada.
- **mitigado**: hay una mitigación desplegada y comprobada en producción, pero el riesgo no ha desaparecido del
  todo: falta alguno de los issues que lo cierran.
- **cerrado**: todos los issues que lo cierran están cerrados y el arreglo se ha comprobado en producción. Una
  comprobación local no basta. Los riesgos cerrados se quedan en la tabla, con su estado y la evidencia.

## IDs

Cada ID lleva el informe del que sale, `<informe>-<fecha>/<hallazgo>` (por ejemplo, `SEG-2026-12-10/H1`), para
que no choque con el mismo número de otro informe.
