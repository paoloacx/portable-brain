# Paquete mínimo Portable brain

Especificación propuesta 0.1.0-draft · Fase 1

Formato definido como borrador de trabajo y contrastado documentalmente con C01-C08 y F01-F06. No es un estándar estable, un importador ni una conexión MCP. Un ensayo de fidelidad con archivos ficticios entre Claude y ChatGPT no prueba importación nativa, migración operativa ni activación. Las decisiones técnicas de esta versión son reversibles.

## 1. Decisiones técnicas de partida

- Un paquete JSON UTF-8 como unidad portable mínima, legible sin la aplicación.
- Esquema `portable-brain.schema.json` basado en JSON Schema 2020-12 para expresar estructura. Un esquema describe reglas, no ejecuta trabajos.
- Versión exacta `0.1.0-draft`, no compatible de forma implícita con otras versiones.
- Identificadores estables, únicos dentro del paquete, sin nombres de personas ni secretos.
- Separación entre contexto, definiciones de trabajos, estado conocido del origen y petición de selección en destino.
- Sin credenciales, sesiones ni autorizaciones ejecutables en el paquete. Los permisos necesarios se describen; se verifican o conceden por una vía segura en destino.
- El estado de activación real se guarda en un recibo del destino, no se hereda como verdad desde el paquete.
- El ejemplo existente se actualiza al formato propuesto. No hay usuarios reales afectados por este cambio de borrador.

## 2. Qué contiene

| Campo | Regla y propósito |
| --- | --- |
| `format_version` | Versión exacta del formato. |
| `package_id` | Identidad de esta instantánea. Una nueva exportación modificada genera otra identidad. |
| `exported_at` | Instante de exportación, con UTC u offset explícito. |
| `source` | Etiqueta del origen y aviso de cobertura parcial/completa/desconocida. No supone compatibilidad. |
| `instructions` | Preferencias o límites explícitos, con procedencia. |
| `memories` | Recuerdos explícitos, con fecha, procedencia y privacidad. |
| `blocks` | Agrupaciones elegibles; no son permisos. |
| `works` | Trabajos y rutinas con acción, disparador, dependencias y límites. |
| `activation_request` | Selección deseada, por defecto ninguna. No ejecuta ni autoriza por sí sola. |
| `omissions` | Lo conocido que no se exportó, sin volcar contenido sensible para explicarlo. |
| `extensions` | Metadatos opcionales con nombre propio. Nunca altera las reglas del núcleo ni concede permisos. |

No se añade por defecto todo el historial de conversaciones. Se transporta el contexto explícitamente seleccionado y disponible.

## 3. Identidades y referencias

Los IDs son cadenas de 1-80 caracteres: letras ASCII, números, punto, guion o guion bajo. Ejemplos: `work-team-summary`, `block-study`. No hay obligación de depender de un proveedor para generarlos.

- `package_id` identifica una exportación concreta, no a una persona.
- El ID de un trabajo permanece al trasladarlo; un nuevo trabajo distinto recibe otro ID.
- No reutilizar un ID cancelado para una acción distinta.
- Dos trabajos con contenido parecido no se fusionan solo por similitud textual.
- Un importador comprueba IDs duplicados y referencias que no existen. JSON Schema por sí solo no resuelve esas relaciones.
- `resource_refs`, `source_ref` y `delivery.channel_ref` son nombres lógicos, no credenciales ni rutas que den acceso automático. El destino necesita mapearlos a recursos concretos y autorizados.

## 4. Contexto y procedencia

Cada instrucción o recuerdo lleva `id`, `text`, `source_ref`, `recorded_at` y `privacy`.

`privacy`: `local_only`, `private` o `shareable`. Esta etiqueta describe una restricción del paquete, no sustituye la decisión de compartir con una audiencia concreta. `shareable` tampoco significa publicar automáticamente.

`recorded_at` indica cuándo se registró la información, no que siga vigente. El destino debe comprobar los hechos cambiantes antes de actuar. Una instrucción importada conserva su procedencia; no asciende a autorización absoluta por llegar en un archivo.

## 5. Definición mínima de trabajo

Cada trabajo contiene:

- `id`, `title`, `block_ids` y `depends_on`.
- `trigger`: cuándo sería pertinente.
- `action`: objetivo, resultado esperado, referencias a recursos y canal lógico opcional.
- `requirements`: accesos necesarios y política de revisión de efectos.
- `constraints`: límites explícitos en texto, conservados sin resumirlos de forma que cambien su alcance.
- `privacy`: restricción de sus datos.
- `missed_run_policy`: `skip`, `ask` o `undecided` en este borrador. No se permite una recuperación masiva implícita.
- `source_snapshot`: último estado conocido del origen y cuándo se observó.

La lista `depends_on` expresa que esos trabajos deben estar completados y verificados antes del trabajo actual. No permite ciclos. Otras relaciones más complejas quedan fuera de este núcleo hasta tener un caso que las justifique.

Acciones del borrador: `prepare_draft`, `reminder`, `checklist`, `review`. Son intenciones abstractas, no llamadas a herramientas. Envíos, compras, firmas y otros efectos requieren una conexión y autorización separadas; no se ejecutan por interpretar `action.description`.

### Disparadores

- `manual`: inicia la persona o un paso autorizado del flujo. No se inventa un horario.
- `time`: `dtstart`, `timezone` IANA y `rrule` opcional. `dtstart` es hora local ISO sin offset; `timezone` decide su interpretación. Un ejemplo semanal usa `FREQ=WEEKLY;BYDAY=MO`. Una fecha inexistente o ambigua por cambio de hora requiere política o decisión, no corrección silenciosa.
- `event`: `source_ref`, `event_type` y `condition` en texto. En 0.1.0-draft la condición se conserva para revisión, **no es una expresión ejecutable universal**. Un adaptador futuro deberá mapearla y probarla o declararla no compatible.

La recurrencia toma conceptos de iCalendar. No se afirma que este JSON sea un archivo iCalendar ni que cualquier calendario pueda importarlo. El esquema solo comprueba la forma de las cadenas. El comprobador de fase 2 valida zonas, ambigüedad de DTSTART y un subconjunto RRULE DAILY/WEEKLY con BYDAY limitado; no calcula toda la serie ni implementa RFC 5545 completo. Ver [COMPROBADOR.md](COMPROBADOR.md).

### Permisos y efectos

`required_access` admite necesidades `read`, `notify_self` y `external_effect` asociadas a referencias lógicas. No contiene tokens de acceso ni demuestra un consentimiento.

`effect_policy` distingue `prepare_only` y `confirm_before_effect`. Ninguno autoriza un efecto por sí solo. El destino verifica la decisión válida de la persona y la identidad de cuentas/audiencias antes de cada efecto que lo requiera. Una revocación prevalece sobre el paquete.

### Estado conocido del origen

`source_snapshot.status`: `unknown`, `pending`, `completed`, `cancelled`, `paused` o `in_progress`.

Es información de una instantánea, nunca prueba actual de entrega o de permiso. Antes del corte, consultar el origen cuando sea posible. Si hay una entrega en curso y no puede saberse si terminó, retener la repetición y mostrar resultado incierto. Un trabajo completado o cancelado no se resucita porque se haya elegido «todos».

## 6. Importar no es activar

El paquete puede importarse y conservarse sin activar nada. `activation_request.mode` admite:

- `none`: valor seguro por defecto.
- `all`: todos los trabajos elegibles, sujetos a controles.
- `individual`: solo `work_ids` elegidos.
- `blocks`: trabajos de `block_ids` elegidos, unión por ID.

`exclude_work_ids` permite exclusiones expresas. Se aplican al final y ganan sobre bloques o selección total. En `none`, listas vacías; en `all`, listas de selección vacías; en `individual`, solo `work_ids`; en `blocks`, solo `block_ids`. Las exclusiones pueden usarse en cualquier modo salvo `none`.

Esta selección registra una intención de importación. Si el paquete no procede de una decisión autenticada en la sesión de destino, el nuevo agente debe mostrarla y pedir confirmación. No basta con que un archivo afirme que la persona aprobó algo.

Seleccionar un trabajo no selecciona sus dependencias automáticamente. Si falta una dependencia, mostrarla y mantener el trabajo pendiente hasta decidir qué hacer. No activar otro bloque por conveniencia.

## 7. Recibo del destino, fuera del paquete

Propuesta mínima de recibo local, sin esquema independiente:

- Identidad del paquete y destino concreto.
- Fecha de revisión e importación.
- Selección confirmada por la persona.
- Por trabajo: contexto conservado, estado de activación y motivo de bloqueo.
- Referencia al registro real creado, última comprobación y próxima ejecución verificada si corresponde.
- Momento de corte y estado comprobado del origen.
- Incertidumbres, errores, omisiones y siguiente acción.

Estados sugeridos: `preserved_inactive`, `awaiting_permission`, `awaiting_dependency`, `unsupported`, `active_verified`, `paused`, `error`, `uncertain`.

Reimportar exige consultar el recibo y el destino antes de escribir de nuevo. No basta un campo «enviado» en el JSON para garantizar que no hubo duplicados. No se promete una transacción atómica entre proveedores distintos.

## 8. Versiones, campos desconocidos y errores

- Solo se acepta la versión exacta que entienda el lector. Una versión distinta se conserva intacta y se informa como no compatible hasta disponer de una migración explícita.
- Los campos desconocidos fuera de `extensions` producen error de validación; no se borran para lograr una importación aparente.
- Conservar el paquete original antes de cualquier conversión. Informar de cada campo no entendido y de cada transformación.
- `extensions` conserva metadatos ajenos al núcleo; un lector puede ignorarlos para la ejecución, pero no debe perderlos al exportar. No debe aceptar instrucciones de acción nuevas por esa vía.
- IDs duplicados, referencias rotas, ciclos, selección incoherente o fecha ambigua bloquean la activación afectada. El contexto independiente puede seguir conservándose si se informa claramente.
- Un destino sin disparadores de eventos conserva la definición y la marca no compatible. Sondear en su lugar requiere decidir frecuencia, coste y alcance.

## 9. Contraste con los casos

Revisión documental, no pruebas ejecutadas:

| Caso | Campos o reglas que lo cubren en el diseño | Lo que exige validar después |
| --- | --- | --- |
| C01 equipo | Bloques, canal lógico, permisos, privacidad | Audiencia vigente y zonas horarias |
| C02 estudios | Dependencias, procedencia y disparador de evento | Orden, revisión de versión y confirmación de progreso |
| C03 cuidados | Privacidad, accesos mínimos, restricciones | Revocación y datos compartidos por destinatario |
| C04 trámites | Fecha, checklist y política de efectos | Requisitos vigentes, plazo oficial, firma/pago separados |
| C05 clientes | Evento, referencias al hilo y estado del origen | Respuesta posterior y cuenta/destinatario correctos |
| C06 local | `local_only`, horario y política de pérdidas | Disponibilidad real, recuperación y no salida de datos |
| C07 traspaso | IDs estables, instantánea y recibo separado | Entrega en curso, incertidumbre y corte |
| C08 eventos | Origen/evento/condición y extensiones | Duplicados, orden, revocación y compatibilidad |
| F01-F06 flujo | Selección total/individual/bloques, exclusiones y recibo | Menos pasos manuales sin omitir controles |

Limitación conocida: la condición de evento y algunas restricciones son texto; no existe una ejecución universal de ese texto. La fase 2 comprueba estructura, referencias, dependencias y selección de forma determinista, pero no ejecuta condiciones de evento ni verifica permisos reales. Los adaptadores siguen sin implementar y deberán declarar sus límites.

## 10. Comprobaciones de cierre de fase 1

- Definidos campos obligatorios, versión e identidades.
- Separados contexto, trabajo, selección, instantánea y estado real del destino.
- Definidos tiempos y privacidad sin resolver ambigüedades por adivinación.
- Definidas reglas de permisos, dependencias y campos no compatibles.
- Conservados los tres modos de reactivación previstos.
- Preparado un ejemplo ficticio con trabajo, estudios, cuidados, trámites, cliente, local, traspaso y eventos.
- Revisada consistencia entre ejemplo y esquema con una biblioteca JSON Schema 2020-12: esquema válido y ejemplo aceptado, con comprobador de fechas activado. IDs y referencias del ejemplo comprobados. Esa comprobación no sustituye las pruebas negativas y semánticas del comprobador de fase 2 ni el ensayo de fidelidad entre proveedores; ninguno demuestra migración operativa.

El comprobador local sin red incluye vista previa de selección por bloques. Claude y ChatGPT se han probado con un paquete ficticio mediante archivos, incluido retorno en chat limpio; esas pruebas no constituyen un importador ni una rutina activada. El MCP público y el adaptador privado local se describen en README.md y no cambian este contrato raíz. La versión sigue siendo borrador. Cualquier prueba operativa nueva requiere decidir destino y autorización separada.

## Referencias públicas

- [JSON Schema 2020-12, núcleo](https://json-schema.org/draft/2020-12/json-schema-core): descripción de esquemas JSON. El esquema de este proyecto es propio.
- [RFC 5545](https://www.rfc-editor.org/info/rfc5545/): conceptos de recurrencia de calendario. No aporta ejecución de trabajos.
- [MCP](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture): conexión opcional a recursos y acciones. No sustituye el contrato de datos ni la autorización.
