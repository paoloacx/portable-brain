# Interfaz local de revisión: primer prototipo

Prototipo Qt, sin instalador Windows/macOS. Estado vigente: [README.md](README.md); capacidades observadas: [COMPATIBILIDAD.md](COMPATIBILIDAD.md); trabajo futuro: [PLAN.md](PLAN.md).

## Qué ofrece

`desktop_app.py` ofrece una ventana de escritorio sobre el mismo formato JSON, comprobador, revisión y almacén local. Entorno de referencia: Linux/Python 3.10.12 con PySide6 6.8.3 en modo de renderizado offscreen. No es una página web ni necesita subir el paquete para mostrarlo.

Hay dos suites separadas: **la suite de núcleo** con biblioteca estándar (incluye las pruebas del modelo de interfaz) y **las pruebas de interfaz Qt** (`gui_checks.py`, que requieren PySide6 y entorno gráfico). No se suman: miden cosas distintas y ninguna mide compatibilidad con proveedores o sistemas operativos. Este documento no repite recuentos, que cambian con cada prueba: el comando da la cifra.

A 1180×800 y 900×650 la lectura inicial, la selección total con destino remoto (aviso «Solo local») y la selección por bloques mantienen visible el estado; los títulos largos se abrevian con tooltip y detalle completo, y el panel de detalle se desplaza. No se ha inspeccionado una ventana nativa Mac/Windows.

## Recorrido disponible, con controles

1. **Abrir paquete** con selector de archivo. Valida antes de mostrar. Empieza sin selección de prueba, aunque el archivo incluya una petición de activación; no convertir esa petición en permiso.
2. Leer tres vistas independientes: **Recuerdos**, **Instrucciones** y **Trabajos**, con privacidad y procedencia. La memoria y las instrucciones funcionan también sin ninguna tarea, como prueba `examples/paquete-contexto-demo.json`. Los textos del archivo se muestran como texto plano, no como enlaces activos, HTML o instrucciones del programa.
3. Elegir **Solo aquí**, o estudiar una posible entrega a Claude/ChatGPT. Estos perfiles solo muestran restricciones: no conectan cuentas, verifican cuotas ni suben datos.
4. Elegir **Ninguno**, **Todos**, **Uno a uno** o **Por bloques**. La unión se calcula por código, sin repetir IDs ni añadir dependencias. La selección es una vista previa: no modifica ni se guarda dentro del original.
5. **Conservar copia original** con selector de carpeta. El programa crea/usa una subcarpeta privada `portable-brain-datos`, verifica que el archivo siga siendo exactamente el revisado y usa el almacén recuperable. Si cambió incluso entre el primer control y la lectura para guardar, rechaza antes de conservar otra versión. No guarda la selección de prueba ni activa nada.
6. **Comprobar copia guardada** con selector de la carpeta de huella devuelta por conservación. No anuncia autenticidad de autor ni permisos por coincidir un recibo.

7. **Editar un recuerdo o instrucción** existente. Se edita texto plano en un borrador visible; cambiar de elemento conserva los textos escritos. Cancelar no aplica; abrir otro archivo o cerrar con borrador exige confirmar descarte. No se cambia identidad, privacidad, trabajos ni permisos en el editor.
8. **Exportar cambios a copia nueva**: identidad y fecha nuevas; el elemento editado recibe procedencia local y fecha nueva. Auditoría conserva identidad/huella del paquete fuente y metadatos anteriores, no duplica el texto privado antiguo. La selección original se conserva solo como dato de auditoría y la nueva petición de activación queda en `none`. Escritura exclusiva rechaza archivos existentes y enlaces simbólicos; permiso 0600 en POSIX, flush/fsync y relectura exacta. Se abre la copia nueva después del guardado. La copia usa el archivo revisado en memoria, no una extracción nueva del origen ni una sincronización de cambios posteriores.

Las vistas propias y el editor se comprueban a 1180×800, 900×700 y diálogo 650×440, siempre con personas y preferencias ficticias. Las pruebas cubren identidad, procedencia, conservación de privacidad, rechazo de sobrescritura, fallo fsync con retirada del archivo parcial, permisos POSIX, borradores y paquete solo de contexto. La lectura exacta verifica bytes, no autenticidad ni cifrado.

**Accesos por reconectar** muestra el inventario por recurso y alcance y avisa de que contraseñas/sesiones no viajan. No pide configurarlo todo; no hay conexión ni avisos programados reales. El [preflight de acceso](ACCESOS-Y-VAULT.md) es motor simulado separado, con comprobación al intentar y antes de trabajos cercanos.

No hay botones de activar, enviar, borrar rutinas ni conectar MCP. Estado siempre inactivo. Si un archivo nuevo es inválido, aparece error y el archivo anterior sigue abierto con su nombre visible; no se cambia silenciosamente a un paquete incompleto.

## Tecnología reversible y dependencias

Se usa Qt/PySide6 para reutilizar el motor Python y poder estudiar empaquetado de escritorio en Windows y Mac. Es una elección de prototipo, no una promesa de compatibilidad ni decisión de pagar una licencia.

Dependencia de desarrollo fijada en `requirements-desktop.txt`: PySide6 6.8.3 y tzdata 2026.6. Se declara tzdata para no depender de que Windows incluya una base IANA del sistema. Los datos horarios se prueban también solo con ese paquete, sin usar TZPATH del sistema; eso no sustituye una prueba Windows. La suite de núcleo no la necesita. El repositorio no incluye ruedas binarias, herramientas externas ni datos de usuarios. El prototipo usa solo QtCore, QtGui y QtWidgets; no incluye un navegador ni QtWebEngine en el código.

Fuentes oficiales consultadas:
- https://doc.qt.io/qtforpython-6/ : bindings oficiales y opciones LGPLv3/GPLv3/comercial.
- https://doc.qt.io/qtforpython-6/deployment/index.html : rutas de despliegue, binario/directorio y formatos de instalador. Que exista una herramienta no acredita que el paquete del proyecto funcione en cada sistema.
- https://docs.python.org/3/library/zoneinfo.html : recomienda declarar tzdata para proyectos multiplataforma, especialmente Windows sin base IANA del sistema.
- https://doc.qt.io/qtforpython-6/licenses.html : licencias y avisos de componentes usados; revisar obligaciones del artefacto concreto antes de distribuir.

La licencia propia de Portable brain está pendiente. No hay licencia comercial comprada ni aplicación compilada distribuida. Antes de distribución hacen falta elección de licencia del proyecto, revisión de obligaciones de Qt/Python y componentes efectivamente incluidos, avisos, acceso al código correspondiente cuando proceda y verificación del empaquetado. No se presenta esta nota como asesoría legal ni como cumplimiento ya completado.

## Uso solo para desarrollo

```sh
python3 -m pip install -r requirements-desktop.txt
python3 desktop_app.py
python3 desktop_app.py --demo
python3 -m unittest -v
python3 -m unittest gui_checks -v
```

Estos son pasos de desarrollo, no requisitos aceptables para una persona no técnica. El objetivo final sigue siendo abrir una app instalada sin Python, pip, terminal ni GitHub. Todavía **no hay instaladores**, firma/notarización, pruebas de arranque sin herramientas ni pruebas de uso con personas en Windows y Mac.

`--demo` abre el ejemplo ficticio. La opción de desarrollo `--screenshot` guarda una captura local tras abrir la ventana y termina; no tiene relación con compartir datos. No usar con información real.

## Límites pendientes

- El editor permite cambiar textos existentes de recuerdos/instrucciones y exportar otra copia. También añade recuerdos/instrucciones u omite uno en otra copia mediante controles separados. Permite editar únicamente título y descripción de trabajos; no sus límites, horarios o tipo de acción.
- Origen explícito/inferido y vigencia/sustitución tienen revisión declarativa opcional con huella de texto, desconocido para archivos antiguos y conflicto visible. Ver [origen y vigencia](ORIGEN-Y-VIGENCIA.md). La GUI permite revisar etiquetas con referencia y exportarlas en nueva copia, incluso sin cambios de texto. Autenticación y confirmación de vigencia en destino siguen pendientes. La fecha no demuestra que siga vigente. No se ha extraído memoria personal real ni instrucciones de ninguna cuenta.
- Los perfiles de proveedor son avisos de revisión, no adaptadores ni importación de memoria nativa.
- No hay activación, vigilancia, recuperación de proveedores ni entrega móvil.
- El almacén conserva texto sin cifrado y mantiene los límites documentados en CONSERVACION-LOCAL.md. No usarlo para secretos.
- La prueba Qt offscreen verifica comportamiento y pixels del prototipo, no el selector nativo real, accesibilidad, teclado, alto contraste, permisos/ACL ni instalación Mac/Windows.
- Se necesita una vía de construcción y prueba nativa de cada sistema antes de afirmar compatibilidad. Cualquier servicio externo, cuenta, gasto, release o distribución requiere autoridad y revisión propias.

## Siguientes pasos

Completar origen/vigencia del contexto y su revisión sin asumir consentimiento, y continuar la preparación técnica de empaquetado y prueba nativa sin dar por hecho acceso a equipos ni contratar servicios. La fase5 de activación externa requiere destino y prueba específica aprobada por separado; no depende de que este prototipo se vea bien. Mantener independencia del formato y del almacén, y no convertir los resultados simulados en permisos reales.


## Prueba de empaquetado de desarrollo

[Receta e informe](EMPAQUETADO-LOCAL.md): ejecutable Linux construido localmente, recursos incluidos y humo funcional. `--development-check` prueba solo ejemplos ficticios en una carpeta nueva; no importa datos reales. No se distribuye binario ni se entrega como instalador. El host de prueba sigue teniendo Python instalado; Mac/Windows y equipo limpio sin Python quedan pendientes.


## Añadir y omitir contexto

**Añadir contexto** pide tipo, texto, procedencia y privacidad (privado por defecto). Se crea un ID y fecha nuevos en otra copia; origen/vigencia quedan desconocidos hasta revisión, no se deducen por escribirlo aquí. No se permite contenido vacío ni referencia vacía. Incluye cambios de borrador ya pendientes al exportar.

**Omitir contexto de otra copia** quita el elemento de su lista de recuerdos/instrucciones sin tocar el original. Si una sustitución de otro elemento lo referencia, se retiene hasta resolverla. No permite omitir trabajos ni editar/omitir el mismo elemento en una sola operación. La auditoría añade ID/huella, no copia el texto omitido. No es borrado seguro: original, otras copias y extensiones ajenas podrían seguir conteniéndolo; no se limpian esas extensiones por inferencia. Para una instrucción retirada que deba conservar historia, usar revisión de vigencia, no omisión.

Los dos controles exigen archivo de salida nuevo y cancelarlos no guarda nada. La suite de la receta rechaza un directorio fuente simbólico. Sin conexión, publicación ni datos personales reales.


## Textos de trabajos, sin cambios operativos

**Editar título o descripción de un trabajo** muestra sus límites conservados y permite cambiar solo esos dos textos, exportando copia nueva e inactiva. No modifica disparadores, canal/destinatario, tipo de acción, accesos, efecto permitido, dependencias, privacidad o instantánea del estado del origen. Cambiar palabras no convierte una definición de preparar en permiso para enviar. La auditoría conserva IDs y huellas de los textos anteriores, no los duplica. Referencia a paquete/fecha nueva en el recibo de edición.

Cambiar de elemento antes de exportar no guarda sus campos, indicado en el diálogo. Cancelar no modifica ni exporta. Campos vacíos y sin cambios se rechazan. El resto del editor de definiciones, incluyendo horarios/condiciones y revisión de posibles contradicciones de significado, sigue pendiente.


## Retención ante errores de formulario

Los botones de guardar de edición de texto, alta de contexto, revisión de etiquetas y edición de trabajo validan campos básicos antes de cerrar el diálogo. Un texto/título/procedencia requerido vacío o trabajo sin cambios deja el diálogo abierto, sin obligar a repetir lo escrito. La validación del exportador sigue siendo independiente antes de escribir. Las pruebas Qt comprueban retención, rechazo de metadatos opcionales manteniendo el paquete anterior y visualización literal de HTML importado. Esto no es una auditoría completa de seguridad ni prueba del selector nativo.


La receta de empaquetado excluye el plugin de teclado virtual no usado; el inventario de licencias y la lista nativa siguen pendientes en [empaquetado](EMPAQUETADO-LOCAL.md); no hay distribución ni validación Windows/Mac.
