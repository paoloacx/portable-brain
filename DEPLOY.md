# Despliegue

El sitio se publica con **Cloudflare Pages**, proyecto **`portablebrain-mirlo`** (cuenta
Default), conectado a este repositorio. Sirven el mismo despliegue dos direcciones:

- `https://portablebrain.mirloapps.es/` (dominio propio)
- `https://portablebrain-mirlo.pages.dev/` (dominio del proyecto)

`web/site` es el directorio publicado: páginas estáticas más un `_worker.js` que el build
genera y que añade las cabeceras de seguridad y el MCP público de solo lectura.

## Configuración

En el panel (Settings → Build configuration):

- Repositorio: `paoloacx/portable-brain`, rama de producción `main`.
- Comando de build: `cd web && python3 restore-artifacts.py`.
- Directorio de salida: `web/site`.
- Sin variables de entorno ni secretos: el build no usa cuentas ni claves.

En el repositorio, `wrangler.toml` declara el nombre del proyecto y
`pages_build_output_dir`, para que `npx wrangler pages deploy` publique en el proyecto
correcto y desde el mismo directorio. El comando de build **no** se puede declarar en ese
archivo en Pages: vive en el panel. `compatibility_date` se omite a propósito, porque la
fecha del proyecto ya está en uso y cambiarla puede alterar el comportamiento del worker.

Si el comando de build cambia o se omite, el sitio servirá la copia versionada de
`web/site` (el CI la mantiene igual al build) pero sin reconstruir `_worker.js`, que no se
versiona: el MCP y las cabeceras dejarían de actualizarse.

## Ramas y vistas previas

`main` publica en producción. Para las demás ramas, Pages solo crea vista previa si el
proyecto lo tiene activado (Settings → Builds & deployments → Preview deployments: *All
non-Production branches*); con la forma `<rama>.portablebrain-mirlo.pages.dev`.

Con la configuración actual las ramas no se publican: lo que se sube a una rama solo se ve
al fusionarlo en `main`. Para revisar el sitio antes de fusionar, activa esa opción en el
panel y apunta el script a la URL de la vista previa.

## Comprobación

```sh
make deploy-check                                   # dominio propio
./scripts/check-deploy.sh https://portablebrain-mirlo.pages.dev
./scripts/check-deploy.sh https://<rama>.portablebrain-mirlo.pages.dev
```

El script compara los 19 archivos publicados con `web/site` del repositorio, revisa la
CSP de las catorce páginas (seis pantallas locales con `connect-src 'none'` y ocho páginas
medidas con la analítica opcional), pide `initialize` al MCP público, comprueba que
`GET /mcp` responde 405 y que las rutas internas devuelven 404. Solo lee: no despliega
nada.

## Qué comprueba el script

`./scripts/check-deploy.sh` en las dos direcciones: **47 comprobaciones correctas en cada
una**, es decir:

- 19 de 19 archivos idénticos byte a byte a `web/site`, incluidos `index.html`, las cinco
  pantallas, `analytics.js`, `mcp-connect.js` y el esquema.
- `connect-src 'none'` en `/copy.html`, `/copy-en.html`, `/receipt.html`, `/receipt-en.html`,
  `/consult.html` y `/consult-en.html`; analítica solo en las ocho páginas medidas.
- `POST /mcp` con `initialize` responde `portable-brain-public-guide`; `GET /mcp` da 405.
- Rutas internas que devuelven 404: `/package.json`, `/generated-artifacts.json`,
  `/.git/config`, `/wrangler.toml`, `/test-worker.mjs`, `/_worker.js`, `/site/index.html` y
  `/node_modules/…`.

El paso «La reconstrucción no debe cambiar lo versionado» del CI es lo que impide que el
repositorio y lo publicado se separen: si `restore-artifacts.py` produce algo distinto de
lo versionado, el flujo falla antes de desplegar.
