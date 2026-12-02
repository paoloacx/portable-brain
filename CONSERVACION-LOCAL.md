# Conservación local recuperable

Prototipo de desarrollo · Sin activación

## Qué hace

`local_store.py` conserva los bytes exactos de un paquete elegido y un recibo de revisión inactivo en una carpeta local. Comprueba la copia y, al repetir, verifica lo guardado antes de decidir si ya existe. No importa memoria en un proveedor, no programa trabajos, no conecta recursos ni modifica el origen.

La suite de la raíz pasa entera con `python3 -m unittest discover -p "test_*.py"` (comprobador, revisión, conservación, contexto, simulación y modelo de escritorio; el comando da el recuento actual). Las pruebas usan carpetas temporales y paquetes ficticios; no datos reales ni cuentas. No se ha probado instalación, permisos ni ejecución en Windows/macOS. Es un motor interno para la futura app, no una app instalable.

## Uso de desarrollo

```sh
python3 local_store.py preserve examples/paquete-demo.json --store ../portable-brain-datos
python3 local_store.py verify ../portable-brain-datos/HUELLA_DEVUELTA_POR_EL_COMANDO
python3 -m unittest -v
```

El segundo argumento debe ser la carpeta real devuelta por la primera operación, no el texto de ejemplo. El almacén debe estar fuera del repositorio. No se deben subir paquetes/recibos reales a GitHub. La futura interfaz ofrecerá «Abrir paquete», «Guardar copia local» y «Comprobar copia», sin exigir comandos a quien la use.

El código requiere Python 3.9+ y datos horarios IANA, como el comprobador. `preserve` y `verify` son operaciones locales, no acciones sobre Claude o ChatGPT. Devuelven código 0 al completar sus controles y 1 ante error; argparse usa 2 para uso incorrecto.

## Contrato de conservación

1. Leer una sola vez el archivo elegido, limitado a 5 MB. Validar esa misma instantánea con el esquema incluido y calcular la revisión sin efectos.
2. Crear un almacén nuevo con permisos privados POSIX. Si ya existe en POSIX, rechazar permisos de grupo/otros, sin cambiarlos automáticamente. En Windows no se afirma haber establecido ACL privadas: falta empaquetado y prueba nativa.
3. Tomar un bloqueo exclusivo con creación de archivo. Si existe, detenerse. No borrar ni forzar bloqueos que podrían corresponder a otro proceso.
4. Verificar los registros comprometidos existentes antes de aceptar otra copia. Si un `package_id` ya existe con valores distintos, detenerse sin sobrescribir. Un nuevo contenido debe venir de una exportación con identidad nueva, no de renombrar automáticamente datos en el importador.
5. Escribir `package.json` y `receipt.json` en una carpeta temporal `.pending-...`, con permisos POSIX privados, flush y fsync de los archivos. Comparar bytes/recibo antes de renombrar la carpeta al SHA-256 de los bytes originales.
6. Usar cambio de nombre dentro del mismo almacén para hacer visible el conjunto, sincronizar el directorio del almacén y volver a verificar. Si falla la escritura o el cambio de nombre, limpiar solo el temporal que creó esta operación. El archivo original y los registros existentes no se borran.
7. Repetir exactamente los mismos bytes devuelve `already_preserved` tras verificar, conservando el recibo original. Una representación JSON con los mismos valores pero distinto formato se conserva aparte para no perder sus bytes, con la misma huella canónica. Esto no duplica activaciones porque no se implementa ninguna.

El recibo usa `kind: local_preservation_only`, fecha con zona, identidad, tamaño, huella de bytes, huella canónica y revisión inactiva recalculable. No puede marcar trabajo activo ni selección confirmada. Al verificar se comparan su estructura y la parte de la revisión que deriva del contenido: identidad, huellas, tamaño, estado inactivo, selección calculada y huella canónica del informe. Los avisos y los textos de la revisión son informativos: una versión nueva del comprobador puede añadirlos sin invalidar almacenes ya verificados, mientras cualquier discrepancia de contenido sigue siendo error explícito.

## Recuperación y fallos comprobados

| Prueba local ficticia | Resultado observado |
| --- | --- |
| Guardar y volver a leer | Bytes originales idénticos, recibo verificable, cero activos |
| Repetir misma entrada | Mismo registro, sin reescritura ni segundo recibo |
| Misma identidad con valores distintos | Rechazo, copia anterior intacta |
| Nueva identidad de exportación | Otra copia sin sobrescribir la anterior |
| JSON igual con formato distinto | Ambas copias de bytes conservadas; misma huella canónica |
| Archivo inválido, versión desconocida, JSON duplicado o exceso de tamaño | Rechazo antes de crear almacén |
| Fallo al escribir el segundo archivo | Temporal y bloqueo propios limpiados; reintento funciona |
| Fallo de cambio de nombre | No aparece registro comprometido; origen intacto; reintento funciona |
| Respuesta perdida después del cambio de nombre | Reintento encuentra y verifica lo ya guardado, no lo duplica |
| Copia/recibo alterados, incompletos o con fichero extra | Error explícito; no reparar ni sobrescribir silenciosamente |
| Recibo que dice activo o fecha sin zona | Rechazo |
| Bloqueo anterior | Se conserva y se pide revisión, no se fuerza |
| Carpeta `.pending-...` de interrupción brusca | No se considera registro válido ni se borra automáticamente; nueva operación independiente funciona |
| Enlaces simbólicos en origen, almacén o archivo comprometido | Rechazo en esas rutas comprobadas |
| Referencias a enlaces/rutas dentro del paquete | No se abren; prueba sin red ni creación de procesos |
| Permisos POSIX | Almacén/carpeta 0700 y archivos 0600 en el entorno probado; almacén existente público rechazado, también al comprobar |
| CLI de guardar/comprobar y entrada inexistente | Salida estructurada y códigos esperados |

Son fallos simulados a nivel de proceso/operación, no una certificación del sistema de archivos. No se ha probado corte de energía real, almacenamiento en red, antivirus, disco averiado o caída del sistema operativo.

## Límites que no se ocultan

- El recibo es local e inactivo. No verifica el estado actual del origen, identidad de cuentas, permisos, entregas ni el corte entre proveedores.
- El almacén **no está cifrado**. Los permisos POSIX reducen exposición local, no protegen frente al propietario del equipo, administradores o software con el mismo acceso. No guardar secretos; que el esquema acepte texto no es un detector de secretos.
- SHA-256 detecta cambios comparados con los datos del recibo, pero no autentica al autor ni impide que alguien con acceso reescriba coherentemente paquete y recibo. No es firma digital ni prueba de consentimiento.
- Un proceso terminado a la fuerza puede dejar bloqueo y temporales. Se detiene antes de forzar un bloqueo; la recuperación guiada de esos restos no está implementada. No basta asumir que son viejos para borrarlos.
- Solo se rechazan enlaces simbólicos de las rutas que se comprueban. No es un aislamiento frente a otros procesos hostiles del mismo equipo ni evita todas las carreras de rutas; usar una carpeta privada controlada por la persona.
- Hay fsync de los archivos y del directorio del almacén tras crear y renombrar, pero no es una garantía universal de durabilidad: discos, sistemas de archivos y cachés pueden incumplirla. Una carpeta que aparezca tras reiniciar siempre se verifica; si falta o está dañada, el origen se conserva para reintentar. No es una transacción infalible.
- Un registro comprometido dañado bloquea nuevas conservaciones en ese almacén hasta revisión. No se elimina para esconder el problema.
- Cambiar de versión del motor puede cambiar la revisión recalculada. Se aceptan las diferencias informativas (avisos y textos del informe) y se rechaza cualquier diferencia en lo que deriva del contenido, en vez de aceptar un recibo antiguo como permiso.
- Recuperar aquí significa comprobar y reutilizar la copia original intacta. No restaura estado de proveedores ni deshace mensajes o reservas.

## Simulación e interfaz

[La simulación acotada](SIMULACION.md) calcula próxima ejecución con zona, ambigüedad estacional, omisiones, duplicados e incertidumbre; no es un ejecutor. Preservación, preparación y activación verificada se mantienen separadas. Sobre estos controles podrán diseñarse adaptadores y una interfaz instalable, con pruebas reales de Windows/macOS y accesos específicos autorizados.
