---
description: Despliega en la demo pública (demo.andersein.com) lo fusionado en main, con imagen de reversión y prueba de humo. Solo cuando exista el camino de despliegue limitado.
argument-hint: "[repositorios o versiones]"
---

Despliegue: $ARGUMENTS

1. Comprueba que la CI de `main` de los cuatro repositorios está en verde y que lo que se despliega está en sus
   CHANGELOG.
2. Si todavía no existe el script de despliegue con su regla de sudo instalada por el director
   (`docs/despliegue.md`), **para**: crea o actualiza el issue `espera-director` con los pasos que debe hacer él
   desde su PC y termina.
3. Si existe, lanza a `operacion` para ejecutarlo: imagen de reversión, despliegue, prueba de humo contra la demo
   pública y reversión si falla. Anota el resultado en el diario.
