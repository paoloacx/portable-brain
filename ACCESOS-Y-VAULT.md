# Acceso a servicios sin transportar contraseñas

Diseño y simulación local, no conexión real.

## Requisito incorporado

Durante el traspaso se informa de que las contraseñas y sesiones no viajan con el contexto. Se muestra qué servicios harán falta, sin exigir configurar todos de golpe. Al intentar un trabajo, o con antelación si tiene una ejecución cercana, el destino debe comprobar el acceso concreto y solicitar su autorización por una vía segura cuando falte. Si no está disponible, avisa y deja el trabajo pendiente. No inventa éxito ni pide secretos por chat.

La selección del paquete no concede permiso. Tener acceso tampoco demuestra permiso para un efecto, soporte del ejecutor, dependencias completadas ni que el trabajo siga pendiente.

## Comportamiento y pruebas

`access_preflight.py` aplica escenarios ficticios sobre los requisitos declarados de cada trabajo:

- **Traspaso:** inventario por destino/recurso/alcance y aviso general. No pide todas las claves ni crea solicitudes reales.
- **Intento inmediato:** solo trabajos seleccionados expresamente por el escenario. Acceso ausente, retirado, denegado, antiguo, caducado, con destino distinto o comprobación inválida retiene el trabajo.
- **Próximos trabajos:** mira la próxima ocurrencia horaria de trabajos seleccionados dentro de una ventana configurable de 1 a 48 horas. El valor 4 horas es un parámetro de prototipo, no una preferencia confirmada de la persona ni una promesa horaria. Usa zona IANA y el simulador de horarios; un cambio de hora ambiguo exige decisión. No recupera ejecuciones pasadas.
- **Peticiones progresivas:** intenciones de solicitud segura, nunca contraseñas ni mensajes reales. Agrupa el mismo recurso y alcance, conserva un registro de solicitud pendiente para no insistir en cada comprobación. Una negativa o integración no soportada requiere decisión, no otro formulario de contraseña. Un acceso verificado elimina el pendiente; una retirada posterior puede generar una nueva intención.
- **Recomprobación:** la verificación anticipada no se reutiliza ciegamente al ejecutar. En los escenarios caduca a los 15 minutos, configurable entre 1 y 60; es una política conservadora de prueba, no evidencia de conexión ni garantía de sesión. El estado siempre mantiene `execution_allowed=false` y cero efectos.

La GUI tiene una vista **Accesos por reconectar**, con inventario y límites. No conecta servicios ni vigila horarios. Las fases de ejecución y sus solicitudes son pruebas de motor, no una función de avisos ya desplegada.

Las pruebas del preflight cubren falta, revocación, destino equivocado, caducidad, solicitud repetida, recurso compartido, alcance diferente, tarea cercana, tarea manual, instante exacto y omisión pasada, todo ficticio y local. Las pruebas no sustituyen un ensayo real con ejecutor/gestor/destino autorizado.

## Vault: opciones reales y límites

Orden de diseño recomendado, no integración implementada:

1. **Mantener el gestor:** no mover su contenido al cambiar de asistente. Autorizar su uso en destino únicamente si el destino ofrece una integración y alcance adecuados. Brain no presume que existan ni transporta esa autorización.
2. **Cambiar también de gestor:** operación separada con permiso propio, verificación de ambos extremos y recuperación. Preferir transferencia directa compatible cuando esté disponible. Comprobar tipos de elemento, adjuntos, passkeys, códigos de recuperación, reglas de acceso y capacidad de deshacer antes de retirar el origen.
3. **Exportación a archivo:** último recurso evaluado para el par concreto, fuera del paquete de memoria. Un archivo cifrado de respaldo no implica interoperabilidad con cualquier gestor. No se implementa lector/importador de secretos en este prototipo.

Hechos de documentación pública:

- 1Password 8 en Mac/Windows exporta 1PUX o CSV sin cifrar. CSV conserva solo un subconjunto de campos y elementos Login/Password. 1PUX conserva más estructura y archivos, pero sigue sin cifrar. No adjuntarlo al paquete ni guardarlo en el repositorio.
- 1Password documenta exportación directa por Credential Exchange en iOS/iPadOS 26+ y Android 14+, incluidas passkeys, a aplicaciones compatibles. La exportación de escritorio no exporta passkeys. No equivale a que cualquier agente pueda usarlas.
- Bitwarden distingue export cifrado restringido a la cuenta de origen de export protegido por contraseña que puede importarse en otra cuenta Bitwarden. Cambiar la clave de cifrado invalida copias restringidas anteriores. No es portabilidad universal.
- Bitwarden documenta importación por Credential Exchange con aplicaciones compatibles en iOS 26+/Android 14+, además de importación desde archivos. Los adjuntos requieren comprobación y carga separada en la ruta documentada desde 1Password.
- FIDO define formato e intercambio de credenciales, incluidas contraseñas y passkeys. La existencia del estándar no demuestra soporte en un par concreto. El formato exige transferencia confidencial, no credenciales incrustadas en un paquete de contexto.

## Fuentes oficiales

- 1Password, exportación: https://support.1password.com/export/?mac=
- 1Password, formato 1PUX: https://support.1password.com/1pux-format/
- 1Password, importación: https://support.1password.com/import/
- Bitwarden, export cifrado: https://bitwarden.com/help/encrypted-export/
- Bitwarden, importación 1Password/CXP: https://bitwarden.com/help/import-from-1password/
- FIDO, especificaciones: https://fidoalliance.org/specifications-credential-exchange-specifications/
- FIDO, formato 1.0: https://fidoalliance.org/specs/cx/cxf-v1.0-ps-errata-20260309.html

No se ha abierto, exportado ni trasladado ningún vault real. Quedan pendientes adaptadores, canal seguro de autorización, avisos reales, ejecución en segundo plano, verificación de acceso desde la fuente actual y ensayo con autoridad específica. No hay plazo garantizado ni activación implícita.
