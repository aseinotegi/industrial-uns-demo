# Diario del equipo de la plataforma UNS

Lo escribe el maestro: qué se hizo, qué se decidió y por qué, y qué sigue. Lo más reciente arriba.

## 10/12/2026 (tarde) — Primer análisis a fondo y primeros arreglos

**Análisis.** Tres analistas en paralelo; solo uno levantó Docker, para no pasar de los topes de memoria. Cada uno
dejó su informe en `docs/analisis/2026-12-10-*.md`:
- **Historia y robustez** (PR #18): la historia del README funciona y se repite cada 6 min. Pero el
  `up --build` desde cero falla a la primera en la Raspberry, el histórico se para con un mensaje malo o con la
  base colgada, al reiniciar el broker se pierden los estados retenidos, y la consola miente en algunos estados.
- **Seguridad** (PR #2): lo más grave es que Grafana anónimo admite consultas libres sin tope de memoria. También:
  la consola seguía publicada en el host en la composición pública y ningún contenedor tenía topes. Se cumplen la
  ACL de órdenes, la lista blanca, las reglas de solo lectura y la pasarela de solo lectura.
- **Mantenibilidad y contratos** (PR #7): la prueba de humo daba verde aunque fallaran comprobaciones, ningún
  `main` tiene protección de rama y no hay pruebas entre repositorios ni contratos escritos.

**Fusionado** (demo 1.0.0 → 1.1.0; plant-console 1.0.0 → 1.1.0; primeros CHANGELOG):
- S2 #4 / PR #8: tope de disco temporal para el usuario de Grafana. Es una mitigación parcial: el revisor comprobó
  con una base real que `work_mem` no es un tope de memoria.
- M2 #10 / PR #11: reglas mal formadas rechazadas con su motivo (antes, 504).
- F1 #16 / PR #17: el árbol UNS vuelve a verse (entraba sin usuario y el broker lo rechazaba).
- S1 #3 / PR #23: topes de memoria, CPU y procesos en todos los contenedores; la consola sin puerto en la
  composición pública; trabajo de CI `compose`. Lo hubo que rehacer en un PR limpio (#15 cerrado) por un falso
  positivo de GitGuardian.
- M1 #9 / PR #25: la prueba de humo sale en rojo cuando algo falla, con un trabajo de CI `demo-rojo` que lo
  demuestra, y puertos configurables.
- plant-console S4 #1 / PR #2: subidas rechazadas antes de leerlas, `CF-Connecting-IP` solo desde un proxy de
  confianza y tope de sockets por visitante.
- Registro de riesgos `docs/calidad/README.md` (PR #12, #21, #26); `build/lib` fuera de Git (#27,
  poi-vision-inspector#1); reglas del Docker compartido para los agentes (PR #24).

**Decidido.** El director decidió que Grafana público deje de aceptar consultas libres (S3, #5). El equipo eligió
cómo: paneles públicos de Grafana con token en `.env`, y `auth.proxy` restringido a una red interna para crearlos,
sin relajar la autenticación básica. Ver decisiones.

**Incidentes y lecciones.**
- Un analista ejecutó `docker system prune` sobre el Docker compartido de `uns`; producción no se vio afectada,
  porque corre con otro usuario. Regla nueva en los agentes: proyecto y puertos propios, y nada de `prune`.
- Los informes y comentarios en repositorios públicos llegaron a traer recetas de ataque y datos del host de
  producción. El revisor los bloqueó y se pasaron a abstracto. Quedan en la historia del PR #2 y en el historial de
  ediciones de un comentario: borrarlos exige al director.
- El revisor bloqueó tres veces con razón cosas que las pruebas unitarias no veían: `work_mem`, que no es tope;
  la salud del histórico con la base colgada; y los hilos de cancelación sin límite. Ejecutar en Docker de verdad
  compensa.

**En curso.** F2 #19 / PR #22 (histórico robusto): tercera ronda de planta, por los hilos de cancelación.

**Sigue** (orden propuesto): F2 → F3 #20 (`up --build` desde cero + IMAGE_TAG) → S3 #5 (operacion) y S5
plant-console#3 (consola, productor primero) → H4 de historia (republicar lo retenido al reconectar) → protección
de rama en los cuatro repositorios (necesita al director) → consola que miente (H5–H7 de historia) → Gemini con
tiempo límite (H6 de seguridad, vision) → M3 #14 (`__version__`).

**Pendiente en producción** (desplegar no es posible desde la Raspberry): S1, S2, F1, M2 y S4 están en `main`
pero no desplegados; producción sigue con la consola publicada en el host y sin topes.

## 10/12/2026 — Nace el equipo

- El director pide un equipo de desarrollo e investigación, como el de gipuzkoa mugituz, que analice a fondo la
  plataforma (industrial-uns-demo, plc-mqtt-gateway, poi-vision-inspector, plant-console) y la deje
  correctamente funcional, con una sesión de control remoto propia en la Raspberry.
- Equipo: maestro, analista, planta, vision, consola, operacion, revisor y uso. Zonas en
  `.claude/equipo/zonas.json` para los cuatro repositorios, con su prueba.
- Vive en la Raspberry como usuario `uns` (sin sudo, Docker sin root, topes de memoria y CPU), separado de la
  producción (`as`) y del equipo de mugituz (`equipo`).
- Sigue: análisis a fondo por el analista; CI y protección de rama en los cuatro repositorios; camino de
  despliegue limitado (necesita al director).
