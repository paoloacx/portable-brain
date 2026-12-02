# Empaquetado local: prueba Linux, no instaladores Windows/Mac

Artefacto interno de desarrollo, sin distribución. Estado vigente: [README.md](README.md); capacidades observadas: [COMPATIBILIDAD.md](COMPATIBILIDAD.md); trabajo futuro: [PLAN.md](PLAN.md).

## Resultado observado

La receta construye un ejecutable Linux de directorio con PyInstaller 6.22.3, Python 3.10.12, PySide6 6.8.3 y tzdata 2026.6. El tamaño resultante depende del entorno; no es una promesa de tamaño final ni de build reproducible byte a byte.

El binario arranca desde otra carpeta, sin `PYTHONPATH` ni `PYTHONHOME`, con `PATH` vacío, `PYTHONTZPATH` vacío y renderizado Qt offscreen. Abre el esquema y los ejemplos incluidos sin recurrir al árbol original. El host sigue teniendo Python y bibliotecas del sistema: **no es una prueba en equipo limpio sin Python instalado**. Tampoco una prueba nativa Windows/macOS ni de selector del sistema, accesibilidad, instalación o desinstalación.

Las capturas de la demo corresponden al ejecutable congelado, no al intérprete.

## Receta limitada y verificable

`build_local.py` copia solo una lista explícita de módulos, esquema y dos ejemplos ficticios. No copia todo el repositorio ni carpetas de datos, credenciales, archivos elegidos por la persona o archivos ajenos añadidos después. Rechaza fuentes ausentes/enlaces y destino ya existente o dentro del árbol original. No instala dependencias, contrata servicios, crea cuentas, usa Actions ni sube el resultado.

Versiones de construcción en `requirements-build.txt`, separadas del núcleo y GUI. Se usan `--onedir` y `--windowed`, recursos explícitos y tzdata. Se excluyen QtWebEngineCore/Widgets. La construcción sí incluye QtNetwork y plugins de red como dependencia transitiva; **no afirmar que el artefacto carece de bibliotecas de red**. No hay conector ni operación de red en el recorrido de la app, pero esta prueba no es una auditoría de tráfico ni del código de terceros.

Se guarda inventario local con versiones del entorno, huellas/tamaño de fuentes y de archivos del artefacto, más log y advertencias del empaquetador. Un inventario no demuestra que las licencias estén resueltas ni que no haya componentes transitivos pendientes.

## Humo funcional del ejecutable

La opción solo de desarrollo `--development-check` usa exclusivamente ejemplos ficticios empaquetados y una carpeta nueva:

1. Abre demo y selecciona 9 trabajos sin activarlos.
2. Cambia a revisión de posible destino remoto sin importar ni enviar.
3. Exporta un recuerdo ficticio editado a identidad nueva, añade revisión de inferencia y comprueba original intacto.
4. Abre la copia, conserva y verifica su recibo local.
5. Comprueba que acceso ausente a una próxima rutina queda retenido, sin solicitud real.
6. Resuelve su próxima ocurrencia con datos horarios incluidos.
7. Captura la ventana y escribe resultado local.

El humo consta de diez comprobaciones, no diez pruebas de sistema operativo adicionales ni compatibilidad con proveedores. Las pruebas de receta, con constructor simulado, verifican lista explícita, rechazo de sobrescritura/enlaces/versiones, inventario y opciones; no ejecutan un compilador en cada suite.

## Licencias y distribución, abiertas

No se distribuye ni añade el binario al repositorio. PyInstaller documenta una excepción para el ejecutable generado, condicionada a respetar licencias de sus dependencias. Eso no resuelve Qt/Python ni el resto de bibliotecas empaquetadas. El inventario de rutas de licencias solo localiza avisos de tzdata; el conjunto de avisos y el acceso a fuentes requerido para distribución no están completos.

Antes de distribuir: elegir licencia de Portable brain, inventariar componentes reales y versiones por plataforma, reunir textos/avisos y fuentes cuando proceda, revisar posibilidad de reemplazo/revinculación de Qt bajo la licencia elegida, comprobar obligaciones y cerrar revisión. No hay licencia comercial comprada ni se presenta este documento como asesoría legal.

## Prueba nativa necesaria

PyInstaller no es compilador cruzado. Un build Linux no genera ni prueba Windows/Mac. Se necesita una vía autorizada de construcción/prueba en cada sistema; no se ha activado Actions ni ningún servicio con posible consumo de dinero o créditos. En esa vía habrá que verificar arranque con cuenta limpia y sin herramientas de desarrollo, arquitectura, dependencias reales, rutas con espacios/acentos, selector nativo, guardado y permisos, datos horarios, alta resolución, teclado/accesibilidad, firma/notarización, instalación/desinstalación y protección del original.

La persona final debe abrir una app sin terminal, Python, pip ni GitHub. Los comandos siguientes son **solo de desarrollo**, no una entrega final:

```sh
python -m pip install -r requirements-build.txt
python build_local.py --output /ruta/nueva/fuera-del-repositorio
# En cada sistema, ejecutar el binario de ese mismo sistema con:
# --development-check /ruta/nueva/para-el-humo
```

## Fuentes oficiales consultadas

- PyInstaller, alcance y ausencia de compilación cruzada: https://pyinstaller.org/en/stable/
- Recursos explícitos en el paquete: https://pyinstaller.org/en/stable/spec-files.html?highlight=add-data
- Ubicación de recursos por `__file__`: https://pyinstaller.org/en/stable/runtime-information.html
- Licencia/excepción del empaquetador: https://pyinstaller.org/en/stable/license.html
- Qt, rutas de despliegue: https://doc.qt.io/qtforpython-6/deployment/index.html
- Qt, licencias/componentes: https://doc.qt.io/qtforpython-6/licenses.html

Pendientes externos: ruta nativa Windows/Mac y licencia/distribución. La prueba de ejecución real fase5 mantiene su permiso separado. Este artefacto no activa ninguna tarea ni demuestra migración operativa.


## Componentes y receta actual

El artefacto incluía `libQt6VirtualKeyboard.so.6` y su plugin aunque la app no ofrece teclado virtual. La documentación oficial de ese módulo indica GPLv3 o licencia comercial: https://doc.qt.io/qt-6/qtvirtualkeyboard-index.html . No extrapolar el régimen de licencia de Widgets a todos los plugins incluidos, ni interpretar esta nota como dictamen jurídico sobre la app.

La receta incluye un hook propio de desarrollo, `build_hooks/hook-PySide6.QtGui.py`: llama al recolector normal del empaquetador y excluye solo el plugin cuyo nombre contiene `qtvirtualkeyboard`. No borra bibliotecas a mano después de construir. Se mantiene el resto de los plugins; la prueba unitaria comprueba que no elimina el de composición de texto. Esta exclusión reduce alcance, no completa licencias ni garantiza equivalencia en otros sistemas.

No hay coincidencias de VirtualKeyboard, QML ni Quick en los nombres del artefacto resultante. El humo congelado de diez comprobaciones pasa con las mismas restricciones de entorno; sigue siendo Linux/offscreen, no equipo limpio.

Bibliotecas Qt observadas en el análisis de esta construcción:

- `libQt6Core.so.6`
- `libQt6DBus.so.6`
- `libQt6EglFSDeviceIntegration.so.6`
- `libQt6EglFsKmsSupport.so.6`
- `libQt6Gui.so.6`
- `libQt6Network.so.6`
- `libQt6OpenGL.so.6`
- `libQt6Pdf.so.6`
- `libQt6Svg.so.6`
- `libQt6WaylandClient.so.6`
- `libQt6WaylandEglClientHwIntegration.so.6`
- `libQt6Widgets.so.6`
- `libQt6WlShellIntegration.so.6`
- `libQt6XcbQpa.so.6`

También se observan Python, Shiboken, OpenSSL (`libssl.so.3`, `libcrypto.so.3`) y bibliotecas del sistema. El nombre de archivo no acredita versión exacta, licencia ni obligación aplicable. El manifiesto registra huellas de cada archivo, pero NO es un SBOM completo ni prueba de procedencia de cada componente. El artefacto contiene dos archivos de licencia reconocibles por nombre, ambos bajo tzdata; encontrar dos avisos no demuestra que baste con dos. No se distribuye este build ni se elige licencia propia. Antes de entrega se deben completar avisos/textos, versiones/orígenes, fuentes y condiciones aplicables de todos los componentes realmente incluidos por plataforma.

## Lista de aceptación nativa pendiente

Registrar cada fila por Windows y macOS: sistema/arquitectura, versión del programa, fecha, resultado, evidencia y fallo. Estado inicial de todas las filas: **pendiente**. No sustituirlas por pruebas Linux.

| Prueba | Criterio de aceptación |
| --- | --- |
| Abrir e instalar | Cuenta limpia, sin Python/pip/Git/GitHub, abre con acción normal de escritorio. No necesita terminal. Registrar los avisos de seguridad sin desactivarla. |
| Primera lectura | Demo ficticia legible y paquete elegido con selector nativo, también rutas con espacios/acentos. No carga archivos de otra persona por defecto. |
| Contexto y borradores | Recuerdos/instrucciones/trabajos separados, edición y etiquetas, texto retenido ante error y descarte explicado. Ninguna etiqueta equivale a autoría autenticada. |
| Guardado | Nueva copia, sin sobrescribir original; cancelación no escribe; colisión, carpeta no escribible y disco lleno no muestran éxito falso. Reabrir y verificar copia/recibo. |
| Datos horarios | Zona y cambios estacionales de ejemplos producen resultado esperado en el sistema de destino, sin ejecución real. |
| Accesibilidad | Teclado completo, foco visible, escalado/alto contraste y lector de pantalla; registrar límites en lugar de asumirlos. |
| Privacidad | Ninguna cuenta necesaria para recorrido local; no secretos en ejemplos/logs; comprobar tráfico con herramienta del sistema antes de afirmar auditoría de red. |
| Ciclo del programa | Cerrar, reabrir, actualizar y desinstalar sin borrar documentos de la persona; ruta de recuperación documentada. |
| Distribución | Licencia/avisos/fuentes revisados; decidir instalador, firma/notarización y audiencia autorizada antes de entregar. |

Para empezar no hace falta exportar memoria personal ni conectar un vault. Hace falta identificar equipos/ruta nativa autorizada. La licencia del proyecto y la prueba real de programación tienen decisiones separadas, sin pedir contraseñas ni permiso global a la persona.
