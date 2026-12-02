# Flujo prioritario: cambiar de agente con el mínimo trabajo manual

Objetivo de diseño

Guías, revisión y entrega web están disponibles; la reactivación, el mantenimiento y el corte operativo no. Capacidades en [README.md](README.md); próximos pasos en [PLAN.md](PLAN.md).

## Objetivo

Una vez configurada la conexión MCP, la experiencia debe ser lo más cercana posible a un clic:

1. Dar al agente antiguo un enlace o unas instrucciones de exportación.
2. Recibir de él un paquete con el contexto y los trabajos que pueda exportar.
3. Entregar ese paquete al nuevo agente.
4. Elegir qué trabajos reactivar: **todos**, **uno a uno** o **por grandes bloques**.
5. Recibir un resultado comprobable del cambio.

Esto es una prioridad de diseño, no una función implementada. MCP no garantiza que todos los agentes puedan exportar, programar o activar los mismos trabajos. Los permisos iniciales y las decisiones necesarias no deben ocultarse para aparentar un clic.

La utilidad local es opcional, el propósito no comercial y la nube opcional. Un enlace a las instrucciones no significa que los datos personales se publiquen en ese enlace.

## Recorrido propuesto

### A. Preparar la salida

La web pública ofrece guías de exportación y recepción, revisión/selección local y recursos MCP públicos de solo lectura. No existe una operación universal que extraiga datos del origen o migre cuentas. El resto de esta sección describe la conducta que se pretende del agente de origen.

El agente antiguo comprobaría qué puede exportar y devolvería un paquete con:

- Instrucciones y recuerdos explícitos seleccionados.
- Catálogo de trabajos, rutinas y dependencias.
- Bloques y límites asociados a cada trabajo.
- Estado conocido, fecha de exportación y referencias necesarias para verificarlo después.
- Lista de elementos no exportados o incompletos.

No contendría contraseñas, claves ni permisos reutilizables por el mero hecho de copiarlo. Si el origen no permite exportación automática, se ofrecería un recorrido guiado con limitaciones visibles, no una exportación fingida.

### B. Revisar en el nuevo agente

Antes de activar: validar formato, mostrar qué llegó y comparar capacidades. La importación conserva contexto y definiciones; no significa que los trabajos se estén ejecutando.

La persona debe poder revisar datos sensibles y excluir elementos. Para un cambio fluido puede bastar un resumen y desplegar el detalle cuando haya conflictos, sin obligar a revisar cada campo si no hay problemas.

### C. Elegir reactivación

| Modo | Comportamiento propuesto |
| --- | --- |
| Todos | Seleccionar todos los trabajos solicitados para comprobar su activación; no saltarse permisos, exclusiones ni incompatibilidades. |
| Uno a uno | Mostrar cada trabajo con su acción, canal, condición y dependencias para marcarlo o dejarlo conservado sin activar. |
| Por bloques | Seleccionar categorías amplias y permitir revisar sus trabajos antes de confirmar. |

Bloques ficticios posibles: trabajo, estudios, cuidados, trámites y vida personal. No son categorías obligatorias ni definitivas. Un trabajo puede tener varias etiquetas, pero se activa una sola vez por su identificador estable.

Si un trabajo elegido depende de otro no elegido, explicar la dependencia y ofrecer las opciones seguras. No reactivar silenciosamente el trabajo excluido. La selección de un bloque tampoco autoriza acciones nuevas que no estuvieran en su alcance.

### D. Activar y verificar

- Conservar sin activar lo que la persona no seleccionó.
- Comprobar permisos vigentes, conexiones y capacidades de cada trabajo seleccionado.
- Pedir solo las confirmaciones o conexiones que falten, agrupadas cuando tenga sentido.
- Registrar los trabajos compatibles, comprobar su resultado y su próxima ejecución cuando corresponda.
- Coordinar el corte con el origen. Una exportación antigua no demuestra si ya se entregó una ejecución pendiente.
- No repetir una activación al reimportar el mismo paquete sin comprobar si existe.

Una autorización de «reactivar todos» se aplica a los trabajos revisados y sus límites. No debe convertirse en permiso para cualquier acción futura ni para un destino alternativo no aprobado.

### E. Resultado claro

Propuesta de resumen con contadores y detalle por trabajo:

- Contexto importado y elementos omitidos.
- Activos y verificados.
- Conservados sin activar por elección.
- Pendientes de permiso o conexión.
- No compatibles o con error.
- Estado del origen y cualquier riesgo de duplicado o hueco.

No anunciar «todo trasladado» si hay elementos sin verificar. Permitir reanudar lo pendiente sin repetir lo ya completado.

## Simulaciones de escritorio

Son expectativas de diseño, no pruebas técnicas ejecutadas. Complementan C01-C08 de `CASOS-Y-PRUEBAS.md`.

### F01. Reactivar todos con una excepción

Entrada ficticia: cinco trabajos; cuatro compatibles y autorizados, uno sin canal disponible. Se elige «todos».

Esperado: intentar el recorrido autorizado de los cinco, verificar cuatro y conservar el quinto como pendiente. El resumen dice «4 activos, 1 pendiente», no «5 activos». No enviar el quinto por otro canal improvisado.

### F02. Selección individual

Entrada: tres trabajos A, B y C. Se eligen A y C; B es un seguimiento a un tercero.

Esperado: B conserva su definición y permanece desactivado. Su importación no crea envíos ni una programación. A y C necesitan superar los controles de activación.

### F03. Bloques superpuestos y dependencias

Entrada: se elige «estudios»; una rutina aparece también en «personal» y otra depende de una tarea del bloque no elegido «trabajo».

Esperado: una sola activación para el elemento compartido; explicar la dependencia del segundo y mantenerlo pendiente hasta una elección explícita. No activar todo «trabajo» por conveniencia.

### F04. Destino sin programación

Entrada: importa recuerdos y trabajos, pero el destino no puede programarlos.

Esperado: contexto importado; rutinas conservadas sin activar. Mostrar alternativa posible para decisión, sin contratar o conectar un ejecutor externo por cuenta propia.

### F05. Repetir el mismo traspaso

Entrada: la respuesta de importación se pierde y la persona vuelve a entregar el paquete.

Esperado: reconocer paquete y trabajos, consultar qué se completó y reanudar lo pendiente. No duplicar recordatorios ni volver a comunicar un mensaje ya enviado. Si el estado no se puede comprobar, mostrar incertidumbre.

### F06. Cambió el origen después de exportar

Entrada: el origen canceló un trabajo y completó otro tras crear el paquete.

Esperado: detectar o verificar el desfase antes del corte. No resucitar el cancelado ni repetir el completado por confiar en la copia antigua. Sin acceso al estado vigente, señalar la limitación y retener los efectos inciertos.

## Criterios de prueba futuros

- Medir acciones manuales para un caso compatible sin conflictos y para cada excepción.
- Verificar que funcionan los tres modos de selección y sus exclusiones.
- Comprobar dependencias, etiquetas superpuestas y reimportación.
- Probar exportación incompleta, permisos retirados y destino sin capacidad equivalente.
- Registrar tiempos, pasos, resultado observado y evidencia, sin inventar un objetivo numérico de clics.
- Usar solo ejemplos ficticios hasta autorizar pruebas concretas.

F01-F06 no están implementados ni ejecutados de extremo a extremo. La revisión local determinista por elemento, siempre inactiva, cubre controles de selección, dependencias, privacidad e incertidumbre; ver [REVISION-DE-IMPORTACION.md](REVISION-DE-IMPORTACION.md). No implementa activación, reimportación en proveedores ni corte. Documentar el flujo no establece compatibilidad con ningún agente.


## Continuidad tras el relevo: requisito del receptor

El nuevo agente no solo lee la instantánea: debe organizar un cerebro propio recuperable y mantener al día instrucciones, contexto, trabajos, rutinas, accesos y pendientes para el siguiente cambio. Puede ser un archivo o varios; no requiere GitHub ni imitar el almacenamiento interno del agente anterior. La [guía de traspaso](templates/TRASPASO.md#guía-al-receptor-tomar-el-relevo-y-dejar-preparado-el-siguiente) define qué separar, cómo relacionarlo por IDs, cuándo actualizarlo y cómo reexportar una instantánea nueva sin sobrescribir la entrada.

El receptor puede realizar la conservación y programación con sus capacidades nativas, mediante conversación; no se exige que Brain tenga una API externa que controle la memoria o el programador del proveedor. Sí deben distinguirse capacidad documentada, operación declarada y resultado comprobado. Dots documenta recepción por conversación/adjunto, recuerdos propios y tareas recurrentes, pero no permite inspeccionar recuerdos individuales: [guía oficial](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot), [límites de memoria](https://help.openai.com/en/articles/20001529-dots-privacy-security-and-safety-faqs). Esto orienta el diseño, no certifica compatibilidad ni un ensayo de Brain en Dots.

El acuse web es exclusivamente de lectura y no cambia su esquema: no acredita escrituras persistentes ni activación. La guía ampliada solo se aplica cuando la persona la pide en el destino y este dispone de capacidades y permisos. Sin almacenamiento mantenible debe declararse la continuidad como no disponible; devolver otra copia congelada no cumple el archivo vivo. Sin programación, las rutinas se conservan sin activar.

La guía y sus criterios están incluidos en el repositorio y en la web pública; la creación, el mantenimiento y la reexportación por un receptor real no están probados. Incluir la guía no demuestra su ejecución por un receptor.

Se propone un estándar de guardado del cerebro mantenido, no solo de transporte. La plantilla define el perfil de continuidad `brain-continuity/0.1-draft`: seis secciones lógicas comunes, índice recuperable con revisión/fecha, IDs/campos reutilizados del contrato existente, escritura en revisión nueva y condiciones de conformidad parcial/completa. El soporte físico es propio del destino. No hay esquema paralelo de paquete, adopción externa ni conformidad real comprobada.
