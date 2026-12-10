# Diario del equipo de la plataforma UNS

Lo escribe el maestro: qué se hizo, qué se decidió y por qué, y qué sigue. Lo más reciente arriba.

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
