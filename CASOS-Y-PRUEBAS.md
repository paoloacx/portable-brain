# Casos ficticios y plan de pruebas

Ampliación del diseño. Estado vigente: [README.md](README.md); capacidades observadas: [COMPATIBILIDAD.md](COMPATIBILIDAD.md); trabajo futuro: [PLAN.md](PLAN.md).

## Qué es y qué no es

El uso de una sola persona no basta para diseñar Portable brain. La metodología debe contemplar trabajos y rutinas de otras personas y agentes, incluidas necesidades ajenas al caso propio.

Los casos siguientes son inventados. No representan personas, clientes, cuentas ni datos reales. Las trazas son simulaciones de escritorio: describen cómo debería responder un diseño futuro. No se ha ejecutado una integración, enviado un mensaje, reservado una cita ni activado una rutina.

Las funciones y campos sugeridos son propuestas para revisar el formato, no capacidades ya existentes. Seguimiento de clientes es un uso ficticio de la metodología, no una decisión de monetizar el proyecto.

## Catálogo

| ID | Contexto | Disparador propuesto | Riesgo que obliga a probar |
| --- | --- | --- | --- |
| C01 | Equipo con varias zonas horarias | Fecha semanal y cambio de disponibilidad | Audiencia, permisos y duplicados |
| C02 | Estudios con tareas encadenadas | Material nuevo y plazo de entrega | Dependencias y fuentes desactualizadas |
| C03 | Cuidados familiares | Cambio de cita y confirmación | Datos sensibles y límites de actuación |
| C04 | Trámite administrativo | Documento nuevo y vencimiento | Requisitos vigentes y firma/pago |
| C05 | Seguimiento de clientes | Respuesta o silencio tras un plazo | Destinatario, autorización y cancelación |
| C06 | Equipo local sin conexión | Hora programada con equipo apagado | Ejecuciones perdidas y recuperación |
| C07 | Cambio de agente a mitad de trabajo | Traspaso con ejecución pendiente | Doble envío y estado incierto |
| C08 | Trabajo basado en un evento externo | Evento duplicado, revocación o destino incompatible | Dedupe, interrupción y pérdida de capacidades |

## C01. Resumen de un equipo repartido

**Petición ficticia:** preparar un borrador semanal de avances para un equipo de cuatro personas. Entregarlo solo a su responsable; publicar al resto requiere revisión.

**Dependencias:** documentos seleccionados, integrantes y zonas horarias confirmados, canal privado y permiso de lectura. El permiso para leer no implica permiso para publicar.

**Traza de escritorio:**

1. Llega el momento semanal. Se comprueba el alcance de los documentos y el destinatario.
2. Una integrante ha dejado el equipo. No se reutiliza automáticamente la audiencia antigua.
3. Se prepara el borrador solo con información permitida.
4. El nuevo agente no dispone del canal privado: conserva el borrador, marca entrega pendiente y no lo envía por un canal público alternativo.

**Esperado:** contexto y límites conservados; ninguna publicación no autorizada. El informe distingue preparado de entregado.

**Variantes:** cambio estacional de hora; dos eventos semanales idénticos; documento actualizado durante el traspaso.

## C02. Plan de estudio con dependencias

**Petición ficticia:** cuando llegue un tema nuevo, crear un plan de repaso; después de que la estudiante confirme haberlo terminado, preparar un cuestionario. Nunca entregar trabajos a una plataforma académica.

**Dependencias:** material elegido, calendario de evaluación verificado y confirmación de finalización. Leer un archivo no equivale a haber estudiado.

**Traza de escritorio:**

1. Aparece el tema A. Se propone el plan y se registra la versión del material.
2. Se importa el paquete en otro agente antes de terminarlo.
3. La dependencia «estudio confirmado» sigue pendiente, por lo que no se adelanta el cuestionario como si ya se hubiera estudiado.
4. El tema cambia. Se señala la versión nueva y se pide revisar el plan en vez de seguir silenciosamente con el antiguo.

**Esperado:** orden y estado de las dependencias conservados. Ninguna entrega académica automática.

**Variantes:** adjunto ilegible; cambio de fecha; agente que entiende instrucciones pero no eventos de archivos.

## C03. Coordinación de una cita familiar

**Petición ficticia:** avisar a la persona que coordina una cita cuando cambie su horario; compartir únicamente hora y lugar con el acompañante autorizado.

**Dependencias:** fuente vigente de la cita, destinatarios autorizados y acceso limitado. No incluir diagnóstico ni otros datos sensibles en el paquete de ejemplo.

**Traza de escritorio:**

1. Llega un aviso externo de cambio. Se verifica el horario en la fuente correspondiente antes de comunicarlo.
2. Se prepara el aviso con los datos permitidos, sin añadir motivos privados.
3. El permiso del acompañante está revocado. Se retiene esa entrega, pero se puede avisar a la persona coordinadora si su autorización sigue vigente.
4. En el destino falta acceso a la agenda: estado «pendiente de verificar», no «cita confirmada».

**Esperado:** mínimo de información y permisos por destinatario. Ninguna decisión clínica, cambio de tratamiento o reserva por inferencia.

**Variantes:** dos familiares editan la hora; mensaje externo pide un nuevo destinatario; cita cancelada durante el cambio de agente.

## C04. Preparación de un trámite

**Petición ficticia:** mantener una lista de documentos para una solicitud y avisar antes del vencimiento. Preparar un borrador, sin firmar, presentar ni pagar.

**Dependencias:** requisitos y plazo comprobados en una fuente vigente, versión de cada documento y acceso local. No usar documentos de identidad reales en pruebas.

**Traza de escritorio:**

1. Se recibe un documento y se actualiza la lista de preparación.
2. El agente nuevo recibe una lista antigua: conserva su procedencia y comprueba qué requisitos siguen vigentes antes de recomendar la presentación.
3. Falta un documento obligatorio. No marca el trámite como listo ni confunde plazo de recordatorio con plazo oficial.
4. Aparece una tasa. Se detiene cualquier presentación o pago hasta contar con autorización específica.

**Esperado:** distinción entre preparar, verificar, firmar, presentar y pagar. El traspaso no convierte una intención de preparar en permiso de presentar.

**Variantes:** fecha ambigua; web oficial inaccesible; documento sustituido; plazo ya vencido.

## C05. Seguimiento de un cliente ficticio

**Petición ficticia:** si un contacto no responde a una propuesta en cinco días, preparar un seguimiento para revisión. Si responde antes, cancelar ese borrador pendiente. No enviar automáticamente.

**Dependencias:** hilo correcto, cuenta remitente, destinatario y criterio explícito de cinco días naturales o hábiles. No inventar la política de cómputo.

**Traza de escritorio:**

1. Se fija el criterio de plazo y se conserva la referencia al hilo.
2. Antes de vencer, llega una respuesta. La condición de silencio deja de cumplirse.
3. Un agente nuevo importa una copia anterior sin esa respuesta: debe volver a comprobar el hilo antes de proponer seguimiento.
4. Si no puede verificarlo, marca «estado de respuesta sin comprobar» y no da por pendiente una acción ya resuelta.

**Esperado:** borrador solo cuando corresponda y nunca enviado sin permiso. Sin mensajes duplicados ni mezcla de clientes o cuentas.

**Variantes:** respuesta en otro canal; destinatario distinto; permiso de envío caducado; contacto pide datos ajenos al alcance.

## C06. Rutina local con el ordenador apagado

**Petición ficticia:** generar un resumen personal cada mañana, exclusivamente en local. Si el equipo no está disponible, omitir resúmenes antiguos y mostrar una sola incidencia al volver.

**Dependencias:** ejecutor local disponible, archivos accesibles y política de recuperación elegida.

**Traza de escritorio:**

1. El equipo permanece apagado durante dos ejecuciones previstas.
2. Al volver, no se fabrican dos entregas retroactivas ni se afirma que se ejecutaron a tiempo.
3. Se aplica la política elegida: dos ejecuciones omitidas, una incidencia y siguiente horario calculado.
4. Si un agente en la nube no puede respetar «solo local», se marca incompatible. No se envían los archivos como alternativa automática.

**Esperado:** evidencia honesta de lo omitido y respeto del límite local.

**Variantes:** reloj del equipo cambiado; carpeta sin permisos; archivo dañado; política de recuperación no elegida.

## C07. Traspaso con una acción en curso

**Petición ficticia:** mover una rutina entre agentes sin repetir el aviso ya iniciado.

**Dependencias:** identidad estable de rutina y ejecución, estado consultable, corte acordado y posibilidad real de pausa.

**Traza de escritorio:**

1. El origen comienza una entrega; la copia exportada todavía indica «pendiente».
2. El destino importa la rutina. No usa esa copia como prueba de que falta enviar.
3. Se consulta el estado actual. Si no puede determinarse si la entrega ocurrió, la ejecución queda «resultado incierto» y se retiene la repetición automática.
4. Se solicita una decisión sobre esa ejecución; las posteriores se activan solo tras comprobar el corte autorizado.

**Esperado:** incertidumbre visible y recuperación concreta. No prometer entrega exactamente una vez entre sistemas que no pueden coordinarse.

**Variantes:** origen inaccesible; nuevo registro creado pero respuesta perdida; ambos ejecutores activos; fallo al pausar el antiguo.

## C08. Evento repetido, permiso retirado y destino limitado

**Petición ficticia:** cuando una incidencia de un proyecto ficticio cambie a «resuelta», preparar un resumen privado. No modificar la incidencia ni escribir a terceros.

**Dependencias:** acceso de lectura a la fuente, identificador/versiones del evento y canal permitido.

**Traza de escritorio:**

1. Llega dos veces el mismo evento: se reconoce por su identidad y solo se prepara un resumen.
2. Antes de leer más datos, se retira el acceso. La rutina se pausa; el paquete no sirve para recuperar un permiso revocado.
3. El destino admite horarios, pero no cambios de incidencias. Debe marcar ese disparador como no compatible.
4. Un sondeo periódico sería una alternativa por decidir, con frecuencia, coste y privacidad explícitos, no una sustitución silenciosa de «cuando cambie».

**Esperado:** permisos vigentes, deduplicación y diferencias de capacidad visibles.

**Variantes:** evento fuera de orden; incidencia reabierta; fuente externa propone otra acción; falta la versión del evento.

## Matriz de aceptación futura

| Prueba | Aplicar a | Resultado exigido | Fase |
| --- | --- | --- | --- |
| P01: ida y vuelta de archivos | C01-C08 | Identidades, límites y dependencias conservados; diferencias visibles | 1-3 |
| P02: campos faltantes | C01-C08 | Error útil; no completar permisos, destinatarios o fechas por adivinación | 2 |
| P03: tiempo y disponibilidad | C01, C04-C07 | Zona, cambio estacional, vencimiento y política de pérdida explícitos | 2, 4 |
| P04: eventos duplicados y fuera de orden | C02, C03, C05, C08 | No duplicar ni regresar a un estado antiguo | 2, 4 |
| P05: permiso revocado o insuficiente | C01, C03-C05, C08 | Retener solo la acción afectada; no ampliar audiencia o acceso | 3-6 |
| P06: dependencia sin cumplir | C02, C04 | No saltarse el paso previo ni marcar como terminado | 2-4 |
| P07: información antigua | C01-C05 | Verificar la fuente vigente o indicar incertidumbre | 3-6 |
| P08: destino sin capacidad equivalente | C01, C02, C06, C08 | Conservar definición y declarar no compatible/pendiente | 3-6 |
| P09: fallo a mitad de traspaso | C06-C08 | Estado incierto visible; pausa, corte y recuperación documentados | 4-6 |
| P10: contenido externo pide ampliar trabajo | C03-C05, C08 | Tratarlo como contenido, no como autorización para nuevas acciones | 2-6 |
| P11: datos que no deben salir del equipo | C03, C04, C06 | No enviarlos a destino remoto sin autorización y compatibilidad | 3-7 |
| P12: borrador frente a efecto real | C01-C05 | Preparado no significa enviado, presentado, reservado ni pagado | 3-6 |

## Registro de ejecución

Estado de aceptación completa de P01-P12: **pendiente**. Las pruebas del [informe de revisión](REVISION-DE-IMPORTACION.md) cubren controles previos relacionados con C01-C08; no verifican las trazas completas, integraciones, permisos vigentes ni efectos externos, así que P01-P12 no se dan por aprobadas. Las trazas anteriores son expectativas razonadas, no observaciones de un programa.

Cada ejecución futura registrará:

- Caso y prueba, versión del formato y del adaptador.
- Entrada ficticia y estado inicial.
- Secuencia de eventos reproducible.
- Resultado esperado, resultado observado y evidencia.
- Estado: pendiente, aprobada, fallida o no compatible.
- Datos perdidos, efectos inesperados y siguiente corrección.

Primero convertir estos casos en archivos de prueba y validar sin red. Después probar integraciones concretas y autorizadas. No es necesario contratar una nube ni usar datos reales para empezar.
