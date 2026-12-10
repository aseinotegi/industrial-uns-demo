---
description: Convierte una decisión en un issue de GitHub del repositorio afectado, con criterio de aceptación, zona y dueño, y lo asigna al agente.
argument-hint: "<qué hay que hacer>"
---

Actúa como el maestro. Tarea: $ARGUMENTS

1. Decide el repositorio y el dueño con `python3 ~/plataforma/.claude/equipo/zonas.py dueno <repo/ruta>` de los ficheros
   afectados. Si son dos zonas o dos repositorios, crea dos issues en orden (productor → consumidor) y enlázalos.
2. `gh issue create -R aseinotegi/<repo>` con: problema (con la evidencia o el hallazgo `H<n>` del analista),
   criterio de aceptación medible, prueba de regresión esperada, dueño, ID, dependencias y límites (qué no tocar).
   Etiquetas `zona:<agente>` y `en-curso` (créalas con `gh label create` si faltan).
3. Lanza al dueño con el issue y lo que ya sabes, o déjalo en cola si depende de otro.
