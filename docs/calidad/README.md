# Registro de riesgos

Riesgos que no se resuelven en un solo PR. Lo mantiene el revisor. El detalle técnico está en el informe
enlazado. Aquí no se describe cómo explotar nada: el repositorio es público.

| ID | Estado | Informe | Issues que lo cierran | Notas |
| --- | --- | --- | --- | --- |
| SEG-2026-12-10/H1 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H1) | #3 (S1), #4 (S2, PR #8), #5 (S3, espera-director) | S2 es una mitigación parcial. S1 cubre también H3 (topes de los contenedores) |
| SEG-2026-12-10/H2 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H2) | #3 (S1, parte Compose), aseinotegi/plant-console#1 (S4, parte consola: CF-Connecting-IP) | La composición pública publica la consola en el host; el arreglo de S1 lo quita y la CI lo comprueba. Falta desplegarlo, verificar en producción que no queda ningún puerto publicado y que su Compose admite `!reset` (2.24.4 o posterior) |
| SEG-2026-12-10/H3 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H3) | #3 (S1) | Topes de memoria, CPU y procesos en todos los servicios, comprobados en CI y con la prueba de humo en la Raspberry. Falta desplegarlo |
| SEG-2026-12-10/H4 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H4) | aseinotegi/plant-console#1 | Las subidas se procesan antes de racionarlas; ver informe H4 |

## Estados

- **abierto**: el riesgo existe en producción y no hay ninguna mitigación desplegada.
- **mitigado**: hay una mitigación desplegada y comprobada en producción, pero el riesgo no ha desaparecido del
  todo: falta alguno de los issues que lo cierran.
- **cerrado**: todos los issues que lo cierran están cerrados y el arreglo se ha comprobado en producción. Una
  comprobación local no basta. Los riesgos cerrados se quedan en la tabla, con su estado y la evidencia.

## IDs

Cada ID lleva el informe del que sale, `<informe>-<fecha>/<hallazgo>` (por ejemplo, `SEG-2026-12-10/H1`), para
que no choque con el mismo número de otro informe.
