# Decisiones

Separa las decisiones del director de las del equipo (IA). Las escribe el maestro.

## Del director

- **10/12/2026**: crear un equipo de agentes autogestionado para la plataforma UNS, que la analice a fondo y la
  deje correctamente funcional, con sesión remota propia en la Raspberry en paralelo a la de gipuzkoa mugituz.

- **10/12/2026**: Grafana público deja de aceptar consultas libres de los visitantes (S3, #5).

- **10/12/2026**: los cuatro repositorios se organizan con Screaming Architecture: carpetas por dominio, no por tipo
  técnico. Regla en AGENTS.md. Se aplica primero en la web de la consola, dentro del rediseño (plant-console#4).
  Después, repositorio a repositorio, en PR solo de movimientos.

- **10/12/2026**: rediseño de la consola con la propuesta B (industrial-uns-demo#31), con fondo azul noche, color
  de acción cian como andersein.com y el titular «Sobrepresión en la línea 104, paso a paso». Los textos de la demo
  tienen que sonar escritos por una persona.

- **10/12/2026**: Gemini es del plan gratuito, sin tarjeta. Se puede usar su cupo (por ejemplo, para regrabar
  respuestas) sin dejar sin cupo a la demo pública. Pasar a pago o cambiar de modelo sigue siendo decisión suya.

## Del equipo (IA)

- **10/12/2026**: umbrales de uso más bajos que los de mugituz (ahorro 70 %, pausa 85 %) porque comparten cuenta y
  mugituz tiene prioridad. Reversible: se ajusta midiendo dos semanas.
- **10/12/2026**: un analista dedicado (opus) abre el trabajo: primero hallazgos comprobados y priorizados, después
  arreglos, para no arreglar a ciegas una plataforma que el equipo aún no conoce.
- **10/12/2026**: S3 se hace con paneles públicos de Grafana (token en `.env`, nunca en Git), el anónimo
  desactivado y `auth.proxy` restringido a una red interna nueva para el contenedor que crea el panel. Se descarta
  activar la autenticación básica de la API porque relajaría un control. Consecuencia visible: el rango de tiempo
  del panel público queda fijo. Reversible.
- **10/12/2026**: S2 (`work_mem`/`temp_file_limit` del rol de Grafana) se acepta como mitigación parcial: PostgreSQL
  no tiene tope de memoria por rol. La protección real son S1 (tope del contenedor) y S3.
- **10/12/2026**: en el registro de riesgos, un hallazgo solo se cierra comprobado en producción. Los IDs llevan el
  informe delante (`SEG-2026-12-10/H1`).
- **10/12/2026**: en repositorios públicos, los hallazgos de seguridad sin arreglar en producción se describen en
  abstracto; la reproducción exacta va solo en la prueba de regresión del arreglo.
- **10/12/2026**: un PR con un falso positivo de GitGuardian se rehace en una rama nueva con un commit limpio, en
  lugar de forzar el push.
- **10/12/2026**: `MAX_SOCKETS_PER_VISITOR` es 20 y no 5 en escaparate, para que un público que comparte IP (una
  charla, una oficina) no se quede sin datos en vivo.
- **10/12/2026**: la propuesta de diseño B (#31) se fusionó aplastada, como excepción al `--merge`, para no meter
  en `main` los ~16 MB de capturas de sus primeros commits. Solo para PR de documentación sin versión.
- **10/12/2026**: un PR de satélite que pueda romper la composición no se fusiona sin pasar antes la prueba de humo
  de la demo contra su rama (`workflow_dispatch`).
