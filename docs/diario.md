# Diario del equipo de la plataforma UNS

Lo escribe el maestro: qué se hizo, qué se decidió y por qué, y qué sigue. Lo más reciente arriba.

## 11/12/2026 (mañana) — Segundo post de LinkedIn y arreglos para la foto

- El agente de marketing escribió tres borradores (#51). El director pidió menos proceso y más idea: los datos
  desperdigados, el Unified Namespace y sobre todo su explotación, «computer vision» en vez de «IA», sin decir que el
  PLC nunca se escribe y sin GitHub. Texto final en #53. **El director lo publicó él mismo**.
- La captura de Grafana enseñó dos fallos que se arreglaron antes de publicar: la franja de XV-104 no llegaba a
  «ahora» y contradecía al recuadro (demo 1.1.3, #54) y nadie publicaba la reapertura de la válvula hasta la
  siguiente ronda del robot (demo 1.1.4, #57; el revisor bloqueó una vez por una prueba que no detectaba nada y por
  un timeout largo).
- Vista previa del enlace: título, descripción e imagen (consola 1.3.0, #17; bloqueado una vez por no validar
  `PUBLIC_URL`) y, como LinkedIn no deja imagen y enlace a la vez, la imagen pasa a ser la captura de Grafana
  (consola 1.3.1, #19, con nombre nuevo para saltar cachés).
- Desplegado por el director. Comprobado en la pública solo con GET: Grafana coherente, la válvula vuelve a
  «abierta» tras el ciclo y la vista previa sirve la imagen nueva.
- El director pausa el proyecto. Queda para más adelante: cerrar R7 en `docs/calidad/` con la comprobación en
  producción, R8 (llamadas lentas del robot al mundo), R4 (prueba de que la pasarela no escribe en el PLC), R6
  (huecos de la prueba de arquitectura), deudas de E/S (#38, gateway#3, inspector#6), la clave de Gemini del
  equipo para regrabar respuestas, y la cola antigua (S3, S5, S6, F3, H4, M3, protección de rama).

## 11/12/2026 — Alta del agente de marketing

- El director pide un agente de marketing: estudia andersein.com y la demo y escribe un segundo post de LinkedIn
  que siga al primero, con su voz, para dar a conocer la demo.
- Alta en #50 con su zona (`docs/marketing/`) y su prueba. Solo propone borradores: no publica ni escribe a nadie,
  eso lo hace el director. A la demo pública solo entra a mirar (GET), sin subir fotos ni gastar cupo de Gemini.
- El revisor lo aprueba. Nota: usa Playwright por Bash, que el hook no ve; sus PR se revisan con
  `zonas.py comprobar marketing`, como los del resto.

## 10/12/2026 (noche) — Rediseño de la consola y reorganización por dominio

**Despliegue verificado.** El director desplegó los arreglos de la tarde como `as`. Comprobado desde fuera: sin
puertos publicados, la historia completa en público y Grafana con 24 h de datos seguidas.

**Rediseño.** Nuevo agente `diseno`, con dos propuestas hechas por separado: A (Opus) y B (Fable). Coinciden en
doce puntos. El director eligió la portada B con el fondo azul noche de A, el cian de andersein.com y el titular
«Sobrepresión en la línea 104, paso a paso». También pidió que los textos suenen escritos por una persona. La
consola lo implementó en plant-console 1.2.0 (#5) y lo pulió en 1.2.1 (#13, histórico real y estados de Visión) y
1.2.2 (#12, sin pie de página y con crédito junto a cada foto). La propuesta B se fusionó aplastada (#31) para no
meter 16 MB de capturas en el historial.

**Screaming Architecture** (decisión del director, regla en AGENTS.md, #32). Los cuatro repositorios quedan
organizados por dominio: consola web (#5) y servidor (#15), demo (#39, que sustituye al #36), pasarela (#2) e
inspector (#5). Cada uno tiene su prueba de arquitectura con casos negativos. Lo que aún mezcla lógica y E/S queda
como deuda nombrada (demo#38, pasarela#3, inspector#6).

**Planta.** En reposo, la foto y el PLC ya coinciden: la presión normal simulada pasa a 5,3 bar, que es la de la
única foto real bajo la alarma. Las reglas tienen nombres cortos (demo 1.1.2, #35).

**CI.** Las pruebas de la web corren en la CI y se exige un mínimo de 90 (#7, #14). La demo ya se puede probar
contra ramas de los satélites con `workflow_dispatch`, construidas por commit y con permisos de solo lectura (#42,
#47). Así se cierran R1 y R5. Esa prueba cazó un import roto en la reorganización de la demo antes de que llegara
a `main`.

**Errores del maestro.**
- Al fusionar #35 se borró su rama, y GitHub cerró #36, que la tenía como base.
- Se fusionó #42 con el job `demo` en rojo y con tres commits temporales de operación dentro. Solo afectaba a la
  CI y se revirtió en #46.

Desde ahora: antes de fusionar se comprueba la CI de la cabeza exacta y si otro PR usa la rama como base.

**Sigue.**
- Inspector#4 (explicación en castellano), en revisión.
- Regrabar las respuestas con el cupo gratuito de Gemini (autorizado por el director, a la espera de una clave para
  `uns`).
- R4: prueba de que la pasarela no escribe en el PLC (gateway#4).
- R6: huecos de la prueba de arquitectura de la demo.
- Desplegar todo con copia de seguridad `antes-diseno`.

## 10/12/2026 (tarde) — Primer análisis a fondo y primeros arreglos

**Análisis.** Tres analistas en paralelo; solo uno levantó Docker, para no pasar de los topes de memoria. Cada uno
dejó su informe en `docs/analisis/2026-12-10-*.md`:
- **Historia y robustez** (PR #18): la historia del README funciona y se repite cada 6 min. Pero el
  `up --build` desde cero falla a la primera en la Raspberry, el histórico se para con un mensaje malo o con la
  base colgada, al reiniciar el broker se pierden los estados retenidos, y la consola miente en algunos estados.
- **Seguridad** (PR #2): lo más grave es que Grafana anónimo admite consultas que pueden saturar la base (S3). También:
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
- Algunos informes y comentarios en repositorios públicos traían más detalle del debido. El revisor los bloqueó y
  se pasaron a abstracto; lo que queda se trata con el director.
- El revisor bloqueó tres veces con razón cosas que las pruebas unitarias no veían: `work_mem`, que no es tope;
  la salud del histórico con la base colgada; y los hilos de cancelación sin límite. Ejecutar en Docker de verdad
  compensa.

**En curso.** F2 #19 / PR #22 (histórico robusto): tercera ronda de planta, por los hilos de cancelación.

**Sigue** (orden propuesto): F2 → F3 #20 (`up --build` desde cero + IMAGE_TAG) → S3 #5 (operacion) y S5
plant-console#3 (consola, productor primero) → H4 de historia (republicar lo retenido al reconectar) → protección
de rama en los cuatro repositorios (necesita al director) → consola que miente (H5–H7 de historia) → Gemini con
tiempo límite (H6 de seguridad, vision) → M3 #14 (`__version__`).

**Pendiente en producción** (desplegar no es posible desde la Raspberry): S1, S2, F1, M2 y S4 están en `main`
pero no desplegados; ver `docs/calidad/`.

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
