# Origen y vigencia del contexto

Revisión local declarativa, no memoria nativa ni autoridad.

## Implementado

`context_state.py` distingue origen declarado (`user_stated`, `inferred`, `unknown`) y estado declarado (`current`, `superseded`, `withdrawn`, `unknown`) de cada recuerdo o instrucción. Conserva referencia y fecha de revisión y permite representar sustituciones sin borrar el texto anterior. La GUI muestra origen/estado y conflicto si un elemento figura vigente pero otro lo sustituye.

La extensión opcional `portable-brain.context-review.v1` guarda un mapa por ID, compatible con el borrador existente sin cambiar su versión. No hace obligatorios datos inexistentes ni reescribe archivos antiguos. Sin metadatos, ambos estados quedan **sin determinar**, nunca se deduce «lo dijo el usuario» ni «sigue vigente» por tener fecha o por estar en una lista de instrucciones.

Cada anotación se vincula a la huella del texto concreto. Editar el texto invalida esa revisión: la GUI vuelve a mostrar origen/vigencia desconocidos, aunque conserve el registro anterior. El editor no hereda sin comprobar una etiqueta de vigencia aplicada a otras palabras.

Se rechazan referencias inexistentes, campos incorrectos, estados no definidos, fechas sin zona, sustituciones propias y ciclos. Si un paquete trae metadatos de esta extensión inválidos, la GUI no abre ese archivo y mantiene el anterior. Las extensiones ajenas permanecen intactas.

## Qué no demuestra

«Declarado por el usuario» es un dato del archivo, no una autenticación de quién lo escribió. «Vigente» tampoco demuestra que continúe vigente. Ninguna etiqueta concede permiso o hace que un texto importado se aplique como instrucción operativa. Los datos importados pueden estar alterados o fuera de contexto: el destino debe comprobarlos con la persona y su política de autorización antes de usarlos para decisiones o efectos.

La revisión devuelve siempre `source_authenticated=false` y `permission_granted=false`. No recupera conversaciones reales, no clasifica automáticamente afirmaciones y no decide cuál prevalece ante conflicto. No extrae instrucciones internas de plataformas.

## Prueba y límites

Las pruebas cubren archivo antiguo, explícito/inferido, retirada, sustitución, conflicto, ciclos, edición del texto, fecha inválida, campos erróneos y conservación del original/extensiones. Las vistas usan ejemplos ficticios y muestran también los desconocidos. No son pruebas de importación nativa ni de compatibilidad Windows/Mac.

La GUI incluye **Revisar origen y vigencia**: selecciona un elemento, muestra el texto actual (incluido borrador), elige origen/estado, exige referencia sin secretos y permite indicar una sustitución. Se aplica solo al elemento seleccionado al pulsar el botón; cambiar de elemento antes de aplicar no guarda esos campos. Cancelar no aplica. Un borrador de etiquetas también exige confirmar descarte al cerrar/abrir. La exportación de solo etiquetas tiene nueva identidad y ninguna activación seleccionada, igual que la de texto. Los textos no cambian por marcar etiquetas. La GUI puede añadir una referencia de sustitución en cada revisión; conserva referencias múltiples preexistentes si no se cambia esa elección. No resuelve el significado del conflicto automáticamente.

El exportador y la GUI se prueban con revisión sin texto, texto con metadatos, rechazo de metadatos inválidos, cancelación, referencia requerida, exportación, sustitución y aviso de descarte.

Queda pendiente: evidencia de autoría recuperada por adaptadores autorizados, confirmación de vigencia en destino y tratamiento de conflictos de significado, no solo de referencias. La función local de anotar no sustituye esas etapas. No se da por cerrada toda la gestión de memoria personal.
