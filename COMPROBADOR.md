# Comprobador local del paquete

Fase 2 · Prototipo de solo lectura

## Usar

Descarga o clona el repositorio conservando la estructura de carpetas. En una terminal dentro de la carpeta:

```bash
python3 validate.py examples/paquete-demo.json
python3 validate.py examples/paquete-demo.json --json
python3 -m unittest -v
```

En Windows, el comando puede ser `py -3` en lugar de `python3`.

Requiere Python 3.9 o posterior y la base de zonas horarias IANA disponible en el sistema. No necesita paquetes externos ni instalación con pip. Si faltan los datos horarios, informa del problema y rechaza esa validación, no inventa una zona. La disponibilidad de esa base depende del equipo; la instalación en Windows o macOS no está probada.

## Qué comprueba

- Estructura del esquema incluido y versión exacta del borrador.
- Campos requeridos, valores admitidos y campos desconocidos.
- Identificadores únicos y referencias a bloques o trabajos existentes.
- Ciclos de dependencias.
- Fechas de instante con zona/offset y horarios locales válidos.
- Hora inexistente o ambigua por cambio estacional en DTSTART.
- Subconjunto de recurrencia: DAILY o WEEKLY, con BYDAY solo para WEEKLY; comprueba coincidencia con el día de DTSTART.
- Selección ninguno/todos/individual/bloques, exclusiones y bloques superpuestos sin duplicar.
- JSON con claves duplicadas, valores NaN/Infinity y archivos mayores de 5 MB.

Conserva la entrada intacta. Muestra avisos para condiciones de eventos que requieren adaptador, cobertura parcial, dependencia no seleccionada y ejecuciones en curso. Calcula la selección, pero no completa dependencias por su cuenta.

El código devuelve 0 si supera sus controles, incluso con avisos. Devuelve 1 ante un paquete inválido o un fallo de lectura. Los errores de uso del comando los gestiona argparse con código 2. `--json` produce un informe estructurado; no vuelca instrucciones, recuerdos ni credenciales. Puede mostrar IDs y referencias de error: no publicar informes reales sin revisarlos.

## Límites deliberados

- No es un validador general de JSON Schema. Implementa solo los elementos que usa el esquema de este borrador. Un cambio del esquema exige revisar código y pruebas.
- RRULE fuera del subconjunto se rechaza como no compatible con el comprobador, aunque pueda ser válida según RFC 5545.
- No calcula todas las próximas ejecuciones ni resuelve cambios estacionales futuros de una serie. Comprueba el inicio; un futuro motor deberá definir su política para toda la serie.
- No interpreta condiciones textuales de eventos ni verifica requisitos oficiales, identidad, consentimiento, acceso, cuentas, audiencia o estado actual del origen.
- No importa en agentes, exporta desde productos ni crea recibos de activación.
- «Válido» no significa autorizado, completo, seguro para compartir ni activo.
- No se han hecho pruebas en todos los sistemas operativos ni comparaciones exhaustivas contra todos los validadores del estándar.

## Cobertura de pruebas

Las pruebas locales con entradas ficticias cubren: ejemplo válido, entrada sin cambios, red prohibida mediante sustitución de socket, versiones/campos desconocidos, campos requeridos, extensiones conservadas, IDs repetidos, referencias rotas, ciclos, fechas imposibles, zona inexistente, cambios estacionales, recurrencia no soportada, día de semana discordante, tres modos de selección y exclusiones, dependencia que no se activa por inferencia, claves JSON duplicadas y códigos de salida del comando.

El paquete ficticio contiene nueve trabajos y ninguna activación seleccionada por defecto; el informe incluye avisos de cobertura y eventos. Esto no demuestra compatibilidad con agentes externos.

## Seguridad de ejecución

El código usa lectura local y escribe únicamente el informe en pantalla. No incorpora llamadas de red, ejecución de comandos del paquete, eval, envío de mensajes, programación o conexiones. Las pruebas crean archivos temporales ficticios que se limpian al terminar.

El esquema se lee junto al programa; se considera parte del código del proyecto, no un esquema remoto que se descarga al abrir el paquete. Las referencias de recursos del paquete son texto, no archivos que el comprobador abra.

## Relación con las demás capas

El [informe de revisión local](REVISION-DE-IMPORTACION.md) revisa un paquete antes de importarlo; no es un adaptador ni importa o activa en proveedores. La [matriz observada](COMPATIBILIDAD.md) distingue cada alcance. La [conservación local](CONSERVACION-LOCAL.md) añade copia, recibo inactivo y pruebas de fallo; tampoco activa trabajos ni conecta proveedores.

## Vista previa determinista por bloques

```sh
python3 validate.py examples/paquete-demo.json --select-blocks block-team block-personal --json
```

Devuelve `selected_work_ids: ["work-1", "work-6", "work-7", "work-8"]`: IDs de trabajos, nunca IDs de bloques. Calcula la unión, elimina repeticiones y ordena los IDs. No modifica el archivo ni su `activation_request`; tampoco concede permisos o activa trabajos. Rechaza bloques desconocidos o repetidos. La solicitud original también debe ser válida, para no ocultar errores al previsualizar. Esta opción sustituye la selección solo en la copia de cálculo; no aplica las exclusiones de la solicitud original. Para conservar exclusiones, validar la solicitud completa sin esta opción.

La selección por bloques se calculaba ya en el comprobador; la opción la expone directamente en la línea de comandos. Las pruebas cubren IDs exactos, orden independiente y ausencia de cambios.
