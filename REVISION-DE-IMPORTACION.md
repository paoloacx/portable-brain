# Revisión local antes de importar

Prototipo de desarrollo · Formato 0.1.0-draft

## Resultado

`import_review.py` abre un paquete sin modificarlo y genera un informe por trabajo y por elemento de contexto. Calcula selección, conserva los límites y señala qué falta comprobar antes de importar o activar. No es un importador: no entrega el contexto a Claude/ChatGPT, no guarda una memoria en ellos, no conecta cuentas, no programa nada y no concede permisos.

La suite automatizada se ejecuta en Linux/Python 3.10.12: las pruebas del comprobador y las del informe de importación. No son pruebas de compatibilidad con proveedores ni una prueba de escritorio Windows/macOS. No se ha incorporado código de AgentMove.

## Uso solo para desarrollo

```sh
python3 import_review.py examples/paquete-demo.json
python3 import_review.py examples/paquete-demo.json --target claude-file-review
python3 import_review.py examples/paquete-demo.json --target chatgpt-file-review
python3 -m unittest -v
```

Requiere el mismo Python 3.9+ y datos horarios IANA que `validate.py`. Las condiciones de instalación en Windows/macOS no están probadas. Estos comandos son herramientas internas, no el recorrido final para la persona usuaria.

Los perfiles `claude-file-review` y `chatgpt-file-review` solo describen una entrega de archivos a un destino remoto. No cubren todas las capacidades de esos productos ni autorizan subir datos. No hay red en el programa. El informe de ambos perfiles es deliberadamente conservador: una prueba de devolución de archivos no acredita un adaptador de memoria o de rutinas.

## Contrato del informe

- `kind: import_review_only`: impide confundir el informe con un recibo de activación.
- `active_count: 0`, `selection_confirmed: false` y `context_imported_in_provider: false` siempre. Una selección del archivo no es una decisión autenticada en el destino.
- `canonical_sha256`: huella de los valores JSON de entrada, incluido `extensions`; no es firma de autoría ni prueba de identidad. La huella canónica no afirma identidad de bytes.
- Todos los trabajos y elementos de contexto: `preserved_inactive`. Aquí significa conservados en el archivo de entrada, no importados ni registrados en un proveedor.
- Motivos por elemento, acumulables: revisar acceso/canal, dependencia, instantánea antigua, ejecución en curso, tarea completada/cancelada/pausada, ejecutor/adaptador no conectado, límites locales y política de ejecuciones perdidas.
- Un texto de evento se conserva como texto. No se sustituye por un sondeo silenciosamente.
- Los elementos `local_only` se señalan en perfiles remotos, tanto en trabajos como en instrucciones/recuerdos. `shareable` tampoco se trata como permiso de publicación.
- El programa no lee las rutas, enlaces o recursos mencionados dentro del paquete ni ejecuta su contenido o sus extensiones.
- No resume ni altera los límites; tampoco los vuelve a emitir completos en pantalla. IDs y errores del informe pueden ser privados: no compartir informes reales sin revisión.

Un resultado válido significa que se pudo calcular esta revisión del borrador. No significa que el contenido sea verdadero, seguro para compartir, autorizado, vigente o compatible con el proveedor. Se rechazan formato desconocido, referencias rotas y demás errores del comprobador sin escribir una copia depurada que pierda campos.

## Pruebas y evidencia reproducible

Entrada: ejemplo ficticio de nueve trabajos del repositorio y mutaciones temporales que crean las pruebas. Sin cuentas ni datos reales.

| Control local | Esperado | Observado |
| --- | --- | --- |
| Lectura del ejemplo | Nueve trabajos, ninguno activo | Nueve `preserved_inactive`, cero activos |
| Modos todos/individual/bloques y exclusiones | Mismos IDs que el comprobador; ninguna activación | Aprobado, sin añadir dependencias |
| C01 canal de equipo | No afirmar entrega | Canal sin verificar visible |
| C02 dependencia | No inferir que se terminó ni añadirla a selección | Dependencia pendiente o instantánea sin reverificar |
| C03 acceso y privacidad | No convertir requisitos o `shareable` en permiso | Avisos de acceso/divulgación por elemento |
| C04 efecto | No convertir preparación en firma/pago | Confirmación de efecto separada |
| C05 copia antigua | No afirmar que sigue faltando respuesta | Estado del origen sin reverificar |
| C06 solo local | No preparar una subida remota como permitida | Restricción marcada en ambos perfiles remotos |
| C07 ejecución en curso | No repetir por confiar en instantánea | Incertidumbre señalada |
| C08 evento | No confundir condición con suscripción conectada | Adaptador no implementado visible |
| Completado/cancelado/pausado | No resucitar por elegir todos | Nunca activo; motivo explícito |
| Entrada y extensiones | No modificar ni obedecer | Igualdad de entrada tras cálculo; extensiones no conceden activación |
| Red y procesos | No usarlos | Test bloquea socket y creación de procesos en el cálculo |
| Repetir revisión | Informe determinista, sin crear duplicados externos | Igualdad del informe; ningún efecto externo implementado |
| CLI válido/inválido | Códigos 0/1 y ninguna escritura de entrada | Aprobado; ficheros temporales sin cambios |

La huella del ejemplo es `2925393f89654c3853c1d53646358739eea9f1b6aa5e21adedd63c2bee71e7b2`. El test comprueba ese valor, no presupone conservación por el solo hecho de usar un hash.

Las pruebas son de la capa local de revisión. No verifican destinatarios reales, consentimiento vigente, revocación externa, entregas, requisitos oficiales, eventos de proveedores ni corte entre ejecutores. C01-C08 y P01-P12 no se declaran superados de extremo a extremo.

## Copia previa y recuperación: diseño antes de escribir

Este programa es de solo lectura. La recuperación de una revisión fallida consiste en corregir el programa o seleccionar otro archivo y repetir; no hay estado externo que revertir. El diseño para el futuro importador con escritura es:

1. Leer un archivo explícitamente elegido; guardar sus bytes intactos en una carpeta local privada y nueva, antes de convertirlo. Comparar tamaño y SHA-256 de la copia con el original. No sobrescribir el original ni seguir rutas sugeridas por su contenido.
2. Si versión/campos no se entienden, conservar el original y explicar el rechazo. No quitar campos para forzar aceptación.
3. Capturar el estado existente del destino solo con acceso autorizado. Si no se puede leer/exportar, no prometer copia completa ni reversión automática.
4. Preparar cambios sin aplicarlos. Mostrar origen, destino, elementos que se conservarían, conflictos y límites. Exigir decisión específica antes de activar o compartir.
5. Registrar por elemento intención, intento y resultado verificado con referencia real. Ante timeout o respuesta perdida, marcar incierto y consultar el destino antes de reintentar; no interpretar falta de respuesta como ausencia del registro.
6. Si hay fallo parcial, mantener intactos paquete y contexto ya conservado. Retener las nuevas activaciones afectadas; no borrar, pausar o revertir registros ajenos por inferencia. Ofrecer recuperación según capacidades reales del adaptador.
7. Acordar corte solo después de comprobar origen y destino. El recibo local no hace atómica una operación entre proveedores.

[La conservación local](CONSERVACION-LOCAL.md) implementa copia y recibo persistente inactivo; no implementa copia/restauración del estado de proveedores ni recuperación entre adaptadores. Este apartado describe el diseño de recuperación, no su ejecución.

## Recorrido de la futura app, sin comandos

Propuesta que se deberá probar con personas no técnicas en Windows y Mac:

1. Abrir la app y elegir el archivo con «Abrir paquete».
2. Elegir el destino o «Solo revisar aquí».
3. Ver resumen: qué se conserva, qué no puede salir, qué necesita reconexión y qué queda sin verificar.
4. Si se quiere continuar, elegir todos/individual/bloques y confirmar una revisión de la selección; esto no activa.
5. Conectar solo lo que falte y revisar incompatibilidades antes de un paso explícito de activación.
6. Ver un resultado por elemento y reanudar pendientes sin repetir los ya comprobados.

Son seis etapas propuestas, no seis clics medidos ni una interfaz implementada. Los pasos de conexión/consentimiento dependen del destino y no se ocultan para reducir un contador. La pantalla de revisión podrá usar este motor sin depender de su línea de comandos.

## Límites que se mantienen

La conservación local recuperable y los recibos inactivos tienen pruebas propias; ver [CONSERVACION-LOCAL.md](CONSERVACION-LOCAL.md). Interpretar el paquete no inicia una activación real ni conecta MCP. Una futura interfaz deberá empaquetarse y probarse en los dos sistemas antes de anunciar compatibilidad.
