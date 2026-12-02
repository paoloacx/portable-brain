# Contribuir a Portable Brain

Gracias por el interés. Este repositorio mantiene un prototipo con contratos
declarados: la prioridad no es añadir funciones rápido, sino no afirmar más de lo
que se ha comprobado. Antes de abrir un cambio, revisa el estado en
[README.md](README.md), la web en [web/README.md](web/README.md) y el alcance
privado en [web/PRIVATE-MCP.md](web/PRIVATE-MCP.md).

## Entorno

- **Núcleo Python**: Python 3.9 o superior. Las pruebas y el validador usan solo
  la biblioteca estándar; no hay dependencias que instalar.
- **Prototipo de escritorio (opcional)**: PySide6, según
  `requirements-desktop.txt`. No es necesario para las pruebas del núcleo.
- **Web**: Node.js 20 o superior (la integración continua usa la 22), npm y
  Python 3.9 o superior para reconstruir los artefactos.

No hace falta ninguna cuenta, credencial, servicio de pago ni túnel. Trabaja
siempre con datos ficticios.

## Pruebas del núcleo Python

Desde la raíz del repositorio:

```sh
python3 -m unittest discover -p "test_*.py" -v
```

La suite de núcleo la forman todos los `test_*.py` de la raíz. Las pruebas de
interfaz Qt necesitan PySide6 y no forman parte de la integración continua. Aquí no
se repiten recuentos: cambian con cada prueba nueva y el comando ya los dice.

Dos formas de comprobar la interfaz:

```sh
make test-gui      # humo automático: construye la ventana y abre el paquete de ejemplo
./gui_checks.py    # recorrido manual de los diálogos, con entorno gráfico
```

`test_desktop_app.py` se omite solo si PySide6 no está instalado, así que añadirlo a
la suite no rompe el CI. Con `pip install coverage` se puede ver qué queda sin cubrir:
`coverage run -m unittest discover -p 'test_*.py' && coverage report -m`.

## Pruebas de la web

Desde `web/`:

```sh
npm ci
npx playwright install chromium
python3 restore-artifacts.py
npm test
```

Las tareas están en el `Makefile`: `make test` (núcleo, esquemas y web),
`make build`, `make schemas`, `make lint`, `make verify` (comprueba que reconstruir
no cambia lo versionado) y `make deploy-check` (compara lo publicado con `web/site`;
acepta `URL=…` para apuntar a una vista previa de rama). `make lint` usa `ruff`; si no lo tienes, `pip install ruff`.

`npm test` ejecuta en orden los 21 archivos `test-*.mjs` de pruebas.
`npm run test:private` ejecuta solo los tres de alcance privado
(`test-private-mcp.mjs`, `test-private-recovery.mjs` y `test-private-scope.mjs`).
La lista vive en `web/package.json`; si añades una prueba, añádela ahí.

Las pruebas de navegador guardan capturas de inspección en un directorio temporal
(`$BRAIN_SHOTS`, por defecto uno nuevo bajo el directorio temporal del sistema).
No escriben en rutas absolutas, así que funcionan en macOS, en Linux y en la
integración continua sin preparar nada.

## `web/site` es generado: no se edita a mano

`web/site` se reconstruye desde las fuentes y mapas versionados con
`python3 restore-artifacts.py` (desde `web/`), que aplica los artefactos
comprimidos, las fuentes de continuidad y de entrada, y vuelve a generar el
worker. Cuando cambies algo que la reconstrucción sobrescribe, cambia también la
fuente correspondiente:

- `make_worker.py` reconstruye el worker;
- `build-receipt-pages.py`, `build-copy-en.py` y `build-validator.mjs`
  regeneran sus páginas o validadores;
- `update-public-data.py` inserta las guías en las páginas.

Si una edición manual de `web/site` no se reproduce al reconstruir, la
integración continua falla a propósito: compara `git status --porcelain web/site`
y volcados. No añadas pasos de despliegue, secretos ni recursos de proveedores
sin autorización explícita del responsable del repositorio.

## Estilo

- Los comentarios, los mensajes de error y la documentación van en **español**;
  las páginas públicas mantienen su versión ES/EN y el contenido personal no se
  traduce.
- Respeta el estilo del archivo que tocas: los `.mjs` y algunos `.py` de la web
  son compactos a propósito; no reformatees archivos completos por gusto.
- [pyproject.toml](pyproject.toml) fija `line-length = 120` y `target-version =
  "py39"` para Ruff. Mantén la compatibilidad con Python 3.9: sin sintaxis de
  3.10 ni posteriores.
- No introduzcas dependencias nuevas sin justificar para qué se usan y por qué no
  basta la biblioteca estándar o `node:`. Las dependencias de prueba van en
  `devDependencies`.
- Nada de datos personales, credenciales, sesiones, paquetes reales ni registros
  privados de proveedores en el repositorio, en pruebas ni en capturas.
- Los ejemplos y las pruebas usan identificadores y personas ficticias.

## Declarar lo observado, no lo deseado

Un cambio que añade capacidades debe decir qué se ha observado, con qué fecha y
con qué límites. No conviertas «preparado» o «registrado» en «entregado»,
«verificado» o «compatible», y no describas pruebas locales como certificación de
un proveedor. Los estados de la documentación (lo disponible, lo pendiente y lo
no demostrado) se separan, no se mezclan.

## Integración continua

El flujo [`.github/workflows/test.yml`](.github/workflows/test.yml) ejecuta las
pruebas del núcleo en Python 3.9 y 3.12 y las de la web en Node 22, incluida la
reconstrucción de `web/site` y una comprobación de que el árbol de `git` sigue
limpio. No contiene secretos ni pasos de despliegue.

## Seguridad

No abras issues públicos con detalles de explotación. Sigue
[SECURITY.md](SECURITY.md).

## Licencia

El proyecto se distribuye con licencia MIT (ver [LICENSE](LICENSE)). Al enviar un
cambio aceptas que se publique con esa misma licencia.
