# Registro de riesgos

Riesgos que no se resuelven en un solo PR. Lo mantiene el revisor. El detalle técnico está en el informe
enlazado. Aquí no se describe cómo explotar nada: el repositorio es público.

| ID | Estado | Informe | Issues que lo cierran | Notas |
| --- | --- | --- | --- | --- |
| SEG-2026-12-10/H1 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H1) | #3 (S1), #4 (S2, PR #8), #5 (S3, espera-director) | S2 es una mitigación parcial. S1 cubre también H3 (topes de los contenedores) |
| SEG-2026-12-10/H2 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H2) | #3 (S1, PR #15) | 10/12: en la Raspberry hay un proceso escuchando en `0.0.0.0:8000` del host. PR #15 lo quita en la composición pública y la CI lo comprueba; falta desplegarlo y verificar que Compose de producción admite `!reset` (2.24.4 o posterior; el plugin del sistema es 5.0.2) |
| SEG-2026-12-10/H3 | abierto | [Seguridad, 10/12/2026](../analisis/2026-12-10-seguridad.md) (H3) | #3 (S1, PR #15) | Topes de memoria, CPU y procesos en todos los servicios, comprobados en CI y con la prueba de humo en la Raspberry. Riesgo residual: la consola (256m) acepta cuerpos de ~11 MB antes de limitar los ensayos simultáneos; varias subidas grandes a la vez pueden provocar un OOM y un reinicio. Falta un tope de subidas simultáneas (zona consola) |

## Estados

- **abierto**: el riesgo existe en producción y no hay ninguna mitigación desplegada.
- **mitigado**: hay una mitigación desplegada y comprobada en producción, pero el riesgo no ha desaparecido del
  todo: falta alguno de los issues que lo cierran.
- **cerrado**: todos los issues que lo cierran están cerrados y el arreglo se ha comprobado en producción. Una
  comprobación local no basta. Los riesgos cerrados se quedan en la tabla, con su estado y la evidencia.

## IDs

Cada ID lleva el informe del que sale, `<informe>-<fecha>/<hallazgo>` (por ejemplo, `SEG-2026-12-10/H1`), para
que no choque con el mismo número de otro informe.
