# Corte y vuelta atrás: simulación local

Preparación de fase 6 · Sin traspaso operativo

`cutover_sim.py` es una máquina de estados ficticia y sin conexiones, con pruebas propias en Linux/Python 3.10.12. No pausa ni activa motores reales, no borra registros y no acredita entrega exactamente una vez. `actual_effects` siempre vale cero.

## Orden simulado

1. Decisión explícita de corte en el escenario.
2. Origen comprobado sin ejecución en curso. Si está en curso o no se puede consultar, retener el corte de esa ocurrencia.
3. Preparar el destino **inactivo** y comprobar su configuración antes de tocar el origen. Una configuración aceptada no se llama ejecución verificada.
4. Comprobar pausa del origen. Si falla, conservar origen y no activar destino; si la respuesta se pierde, mantener incertidumbre.
5. Activar el destino solo tras la pausa comprobada y verificar el resultado del escenario.
6. Mostrar hueco desde pausa hasta verificación del destino. No prometer continuidad sin huecos por usar este orden.

Este orden privilegia no tener dos ejecutores activos a la vez. Es una política del modelo de prueba, no autorización para pausar una rutina real. Un corte real debe elegirse según capacidades y necesidades del trabajo; puede necesitar otra estrategia acordada y mostrar explícitamente su riesgo.

## Fallo y recuperación

- Fallo de preparación/verificación del destino antes del corte: el origen queda activo.
- Pausa del origen fallida: destino inactivo, origen conservado.
- Pausa o activación con resultado perdido: no repetir ni reactivar el origen a ciegas. Consultar ambos estados.
- Ambos inactivos comprobados: recuperación disponible. Reanudar origen requiere una decisión de vuelta atrás en el escenario.
- Destino activo y origen pausado comprobados después de una respuesta perdida: resolver como corte simulado verificado, sin otro intento.
- Ambos activos observados: `duplicate_risk_requires_decision`, no éxito ni parada automática inventada.
- Fallo del nuevo destino tras el corte: comprobarlo inactivo antes de ofrecer vuelta atrás. Fallo/resultado incierto al reanudar origen queda visible.
- Elegir dejarlos pausados conserva el hueco; no fabricar una entrega retroactiva para disimularlo.

## Identidades y repetición

Los IDs de trabajo y ocurrencia permanecen iguales durante el escenario. Repetir exactamente el último evento es inerte. Un evento antiguo fuera de orden se rechaza. No es deduplicación de webhooks reales ni consulta a un proveedor: requiere adaptador, versiones, recibos operativos y verificación externa.

## Cobertura de pruebas

Las pruebas cubren orden permitido/prohibido, decisión inicial, comprobación del destino antes de pausa, bloqueo por ejecución en curso, origen inaccesible, fallos de preparación/verificación/pausa, hueco visible, respuesta perdida, resolución tras consultar ambos estados ficticios, ambos activos, vuelta atrás aprobada, fallo de recuperación, pausa elegida, repetición y eventos fuera de orden, identidad estable, entrada sin cambios y cálculo sin red/procesos.

Entrada: motores, eventos e IDs ficticios incluidos en `test_cutover_sim.py`. Esperados y resultados observados coinciden. Se ejecutan con `python3 -m unittest -v` junto a las demás. No hay datos reales ni activaciones.

## Límites de esta simulación

La fase 6 **real** no está implementada: requiere adaptadores, permiso para una prueba nueva, destino/ejecutor, observaciones actuales, pausa real, entrega/recepción móvil, fallos de proveedor y recuperación autorizada. `templates/TRASPASO.md` no se ha aplicado a un cambio real y la fase 5 operativa requiere una decisión separada.

La interfaz local de revisión no conecta cuentas ni activa trabajos y debe reutilizar los mismos archivos y controles, distinguiendo prototipo de app instalada y probada en Windows y Mac. Las decisiones de tecnología son internas y reversibles; distribución/licencia y validación en los dos sistemas no están resueltas.
