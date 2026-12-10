---
description: Lanza al revisor sobre un PR de la plataforma UNS y aplica su resultado (APROBADO o BLOQUEADO).
argument-hint: "<repo>#<número>"
---

PR: $ARGUMENTS

1. Lanza al agente `revisor` con el repositorio, el número, el agente dueño y el issue.
2. **BLOQUEADO**: devuelve los motivos al dueño, en la misma rama, y vuelve a revisar cuando entregue.
3. **APROBADO**: añade tu commit de CHANGELOG y versión, espera la CI y fusiona con
   `gh pr merge N -R aseinotegi/<repo> --merge --delete-branch`. Anota en el diario.
