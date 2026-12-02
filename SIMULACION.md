# Simulación de horarios y estados

Fase 4 acotada · Sin ejecutor

## Resultado

`simulate.py` calcula próximas fechas del subconjunto admitido y simula controles de ejecución con entradas ficticias. **No programa, activa, entrega ni pausa ninguna rutina real**. El informe tiene `kind: simulation_only`, `actual_active: false` y cero efectos externos; un éxito simulado nunca se llama activación real verificada.

La suite completa se ejecuta en Linux/Python 3.10.12: comprobador, revisión, conservación y simulación. No se han probado servicios, notificaciones móviles ni instalación Windows/macOS.

## Recurrencia comprobable

Se mantiene el contrato de borrador: `dtstart` local, zona IANA, RRULE opcional DAILY o WEEKLY con BYDAY solo en semanal. El inicio se valida con el comprobador existente. No se admiten reglas mensuales, intervalos, COUNT, UNTIL ni RFC 5545 completo.

Para una recurrencia, la búsqueda recorre como máximo 370 días locales desde la fecha de consulta, ajustable a un valor menor. Devuelve la próxima ejecución **estrictamente posterior** al instante consultado, o que está fuera del horizonte. Para una fecha única devuelve su instante futuro o que ya pasó. No adelanta un recordatorio ni ejecuta una fecha pasada.

Ejemplo calculado con el paquete ficticio, consulta `2026-11-13T08:00:00Z`: el trabajo semanal de lunes a las 09:00 Europe/Madrid tiene próxima fecha el lunes 16 de noviembre de 2026 a las 08:00 UTC. El test comprueba el valor exacto. Otro test cruza el cambio estacional de marzo manteniendo 09:00 local y cambiando su correspondencia UTC.

Si una futura ejecución cae en una hora local inexistente o ambigua por cambio de hora, se devuelve `timezone_decision_required`. No se desplaza de las 02:30 a las 03:30 ni se elige una repetición de otoño silenciosamente. La función no busca más allá de esa incidencia como si se hubiese resuelto. Se prueban hueco de marzo, repetición de octubre, consulta entre las dos repeticiones y consulta posterior a ambas.

Una definición manual o basada en evento produce `not_time_based`, no un horario inventado. Las condiciones textuales de eventos siguen sin interpretar.

## Ejecuciones perdidas

`missed_preview` inspecciona una ventana explícita con instantes de inicio/fin y hasta 370 días. Enumera las ocurrencias posteriores al último control y hasta el instante de vuelta, sin entregas retroactivas:

- `skip`: omitir sin recuperar automáticamente.
- `ask` o `undecided`: pedir decisión antes de cualquier recuperación.
- Fecha ambigua/inexistente dentro de la ventana: detener la simulación y mostrar el problema. Un cambio estacional posterior a la ventana no se inventa como ejecución perdida.

No deduce del estado del equipo que una rutina se haya ejecutado. No hace catch-up masivo. No implementa vigilancia ni ejecución real tras encender un ordenador.

## Máquina de estados ficticia

`simulate_gate` recibe indicadores de escenario sobre selección, permiso, capacidad, acceso, origen y dependencias. Son datos de prueba, **no evidencia de autorización o de acceso en un sistema real**. No se debe usar esta función como comprobador de permisos de producción.

| Condición simulada | Estado esperado y probado |
| --- | --- |
| No seleccionado | `preserved_inactive` |
| Seleccionado sin permiso | `awaiting_permission` |
| Destino sin capacidad | `unsupported` |
| Acceso ausente/retirado | `paused`, sin leer recursos |
| Origen sin verificar, desconocido o en curso | `uncertain` |
| Origen completado, cancelado o pausado | Se conserva inactivo; no se resucita |
| Dependencia no verificada | `awaiting_dependency` |
| Sin ID de ocurrencia | `error` |
| Controles del escenario cumplidos, sin intento | `simulated_ready` |
| Resultado confirmado ficticio | `simulated_result_verified`, nunca activo real |
| Fallo ficticio | `error`, sin reintento automático |
| Respuesta perdida/resultado desconocido | `uncertain`; no repetir por falta de respuesta |
| Mismo ID ya confirmado | `simulated_duplicate_blocked` |
| Mismo ID fallido o incierto | Mantener incertidumbre hasta revisión, no duplicar |
| Otro ID de ocurrencia | Se evalúa aparte, no se confunde con el anterior |

El registro de deduplicación es una copia en memoria que devuelve la función. No se guarda como recibo operativo ni demuestra entrega exactamente una vez entre productos. Una misma ocurrencia debe mantener su identidad estable al cambiar de motor; eso exige un adaptador y un plan de corte aún pendientes.

## Uso solo de desarrollo

```sh
python3 simulate.py examples/paquete-demo.json --after 2026-11-13T08:00:00Z
python3 -m unittest -v
```

El motor se puede llamar desde una futura interfaz sin mostrar estos comandos. No hay red ni procesos externos en el cálculo: pruebas bloquean ambos. Las entradas no se modifican y los estados simulados no se añaden al paquete portable como permisos.

## Cobertura y límites

Las pruebas de esta capa cubren próxima fecha, igualdad del instante, offsets equivalentes, DAILY/WEEKLY/múltiples días, horizonte, fecha única, disparador manual/evento, cambios estacionales futuros, omisiones, ventana inválida, estados, acceso retirado, dependencias, identidades de ocurrencia, repetición, respuesta perdida, copia del registro y CLI. Los demás controles están en las pruebas del comprobador, la revisión y la conservación.

La implementación de fase 4 es **simulada y acotada**, no un motor de ejecución general. Sin probar: permisos reales, audiencia, pausa, recuperación, entrega móvil, ejecutor y corte entre proveedores. P01-P12 no están aprobadas de extremo a extremo.

## Alcance de la fase 5

La fase 5 requiere elegir un destino/ejecutor y autorizar la conexión y una prueba real nueva antes de ejecutarla; un ensayo previo no se reutiliza como aprobación para otra activación. El [corte simulado](CORTE-SIMULADO.md) no toca cuentas/rutinas ni acredita un traspaso operativo. La interfaz local de revisión no activa trabajos.
