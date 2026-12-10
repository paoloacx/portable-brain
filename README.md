<p align="center">
  <img src="docs/portable-brain.png" alt="Portable Brain" width="112">
</p>

<h1 align="center">Portable Brain</h1>

<p align="center">
  Herramienta local y formato abierto para guardar, revisar y mover recuerdos, instrucciones personales y tareas entre asistentes de IA.
</p>

<p align="center">
  <a href="https://portablebrain.mirloapps.es/"><img src="https://img.shields.io/badge/web-portablebrain.mirloapps.es-17221e?style=flat-square" alt="Web pública"></a>
  <a href="https://github.com/paoloacx/portable-brain/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/paoloacx/portable-brain/test.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-4d5c51?style=flat-square" alt="Licencia MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776ab?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Node.js-20%2B-339933?style=flat-square" alt="Node.js 20+">
</p>

---

**Portable Brain** genera instrucciones claras para que un asistente de IA exporte tus datos en un archivo JSON legible y te ofrece pantallas locales en el navegador para revisarlo, filtrarlo, compararlo con copias anteriores o descargarlo empaquetado en `.zip`.

- **Sin cuentas ni subidas:** las pantallas de lectura, selección, comparación y acuse funcionan solo en tu navegador (`connect-src 'none'`).
- **Sin activación automática:** importar o entregar una copia no concede permisos, no conecta cuentas ni activa rutinas.
- **Formato legible:** aunque dejes de usar esta herramienta, tu copia sigue siendo un archivo de texto estructurado (`JSON` + resumen en `Markdown`).

Web pública (ES / EN): **<https://portablebrain.mirloapps.es/>** · Guía sencilla en 3 pasos: **<https://portablebrain.mirloapps.es/facil.html>**

---

## Cómo funciona

```mermaid
flowchart LR
    A["Asistente actual"] -->|"1. Exporta copia JSON"| B["Tu equipo"]
    B -->|"2. Revisar, filtrar o comparar (100% local)"| C["Navegador (sin servidor)"]
    C -->|"3. JSON o carpeta .zip"| D["Nuevo asistente o archivo personal"]
```

---

## Qué incluye la web

| Pantalla | Ruta ES / EN | Qué hace |
| --- | --- | --- |
| **Guía sencilla** | `/facil.html` · `/easy.html` | Recorrido resumido en 3 pasos con selector de asistente (ChatGPT, Claude, Gemini, Perplexity) y copia en un clic. Sin analítica. |
| **Preparar copia** | `/own-brain.html` · `/own-brain-en.html` | Genera la petición para organizar una copia con tu asistente actual eligiendo ubicación (carpeta local, Drive, OneDrive, GitHub privado o descarga). |
| **Mover copia** | `/move.html` · `/move-en.html` | Guía completa para exportar recuerdos, instrucciones y tareas de un asistente y entregarlos a otro. |
| **Selector y paquete `.zip`** | `/copy.html` · `/copy-en.html` | Valida el JSON en local, permite buscar/filtrar, avisa de posibles datos sensibles, genera petición de reparación si hay errores y exporta JSON o `.zip` organizado. |
| **Lector local** | `/consult.html` · `/consult-en.html` | Abre una copia para leer fichas, agrupar por personas/proyectos/temas, editar notas en una copia nueva y descargar `.zip`. |
| **Comparador de copias** | `/diff.html` · `/diff-en.html` | Compara dos copias localmente para ver altas, cambios de texto/estado y elementos eliminados. |
| **Acuse opcional** | `/receipt.html` · `/receipt-en.html` | Contrasta una declaración de lectura devuelta por el asistente receptor frente a la copia exacta entregada. |
| **MCP público** | `POST /mcp` | Servidor MCP de solo lectura con cinco recursos públicos (guías, acuerdo de continuidad, esquema y ejemplo ficticio). No acepta datos privados. |

---

## Ejecutar y probar en local

Requisitos: **Python 3.9+** (solo biblioteca estándar para el núcleo) y **Node.js 20+** (para las pruebas web).

```sh
# 1. Núcleo Python y coherencia de esquemas
make test-core
make schemas

# 2. Dependencias web, reconstrucción del sitio y pruebas de navegador/MCP
cd web
npm ci
npx playwright install chromium
python3 restore-artifacts.py
npm test
```

Tareas útiles desde la raíz (`Makefile`):

| Comando | Descripción |
| --- | --- |
| `make test` | Ejecuta núcleo Python, validación de esquemas y toda la suite web/Playwright/MCP. |
| `make build` | Reconstruye `web/site` y `web/site/_worker.js` desde `web/sources/` y `web/overlays/`. |
| `make verify` | Comprueba que reconstruir no altera archivos versionados. |
| `make deploy-check` | Verifica que lo publicado en `portablebrain.mirloapps.es` coincide byte a byte con `web/site`, sus cabeceras CSP y `/mcp`. |

> Edita siempre en `web/sources/` o `web/overlays/` y ejecuta `python3 web/restore-artifacts.py` para regenerar `web/site/`. El CI falla si el resultado reconstruido difiere de lo versionado.

---

## Estructura del repositorio

```text
portable-brain/
├── validate.py, import_review.py, local_store.py, simulate.py, cutover_sim.py
│   └── Núcleo Python (formato 0.1.0-draft, sin dependencias externas) + test_*.py
├── desktop_app.py, desktop_model.py, build_local.py
│   └── Prototipo de escritorio Qt (en desarrollo, separado de la web)
├── portable-brain.schema.json
│   └── Esquema JSON raíz (0.1.0-draft)
├── web/
│   ├── sources/          # Fuentes legibles (continuity, entries, consult, easy)
│   ├── overlays/         # Inyecciones de build (analítica opcional, MCP, avisos)
│   ├── site/             # Salida generada publicada en Cloudflare Pages
│   ├── restore-artifacts.py, make_worker.py, check-schemas.py
│   ├── private-mcp.mjs   # Adaptador MCP privado stdio (solo pruebas locales)
│   └── test-*.mjs        # Pruebas Playwright, Worker, ZIP, diff y MCP SDK
├── docs/                 # Diseño, acuerdo de continuidad e icono
├── examples/             # Paquetes de ejemplo 100 % ficticios
├── templates/            # Plantillas de traspaso
└── scripts/              # Comprobación de despliegue (check-deploy.sh)
```

---

## Límites conocidos

- **No es una migración automática:** cada asistente solo puede exportar aquello a lo que tiene acceso legítimo.
- **No garantiza memoria permanente ni ejecución:** que un asistente lea un archivo o devuelva un acuse no prueba que vaya a recordarlo en futuras conversaciones ni que reactive tareas.
- **Sin cliente nativo macOS/Windows aún:** la app de escritorio puente sigue en la hoja de ruta ([PLAN.md](PLAN.md)). Mientras tanto, `/copy.html` y `/consult.html` permiten descargar una carpeta ordenada en `.zip`.
- **Versiones de esquema:** el núcleo Python mantiene `0.1.0-draft` y la web usa `0.1.3-draft` (compatible hacia atrás con `0.1.0`–`0.1.2`). Son borradores propios, no un estándar adoptado.

---

## Privacidad y analítica

- Las pantallas locales (`/copy.html`, `/consult.html`, `/diff.html`, `/receipt.html`, `/facil.html` y sus versiones en inglés) **no cargan analítica** y se sirven con `Content-Security-Policy` estricta (`connect-src 'none'`).
- Las páginas públicas informativas ofrecen analítica opcional (GA4) **solo tras consentimiento explícito**, con aceptar y rechazar al mismo nivel y retirada en cualquier momento. No se envían contenidos de paquetes, nombres de archivo ni parámetros de URL.
- **Nunca subas datos personales, credenciales ni registros privados de proveedores a este repositorio.**

---

## Documentación

| Área | Documentos |
| --- | --- |
| **Proyecto y hoja de ruta** | [PLAN.md](PLAN.md) · [COMPATIBILIDAD.md](COMPATIBILIDAD.md) · [CHANGELOG.md](CHANGELOG.md) |
| **Web y MCP** | [web/README.md](web/README.md) · [DEPLOY.md](DEPLOY.md) · [web/RECEIPT-CONTRACT.md](web/RECEIPT-CONTRACT.md) · [web/PRIVATE-MCP.md](web/PRIVATE-MCP.md) |
| **Contratos del núcleo Python** | [PAQUETE-MINIMO.md](PAQUETE-MINIMO.md) · [COMPROBADOR.md](COMPROBADOR.md) · [REVISION-DE-IMPORTACION.md](REVISION-DE-IMPORTACION.md) · [CONSERVACION-LOCAL.md](CONSERVACION-LOCAL.md) |
| **Simulación y seguridad** | [SIMULACION.md](SIMULACION.md) · [CORTE-SIMULADO.md](CORTE-SIMULADO.md) · [ACCESOS-Y-VAULT.md](ACCESOS-Y-VAULT.md) · [SECURITY.md](SECURITY.md) · [CONTRIBUTING.md](CONTRIBUTING.md) |

---

## Licencia

Publicado bajo licencia **MIT** — ver [LICENSE](LICENSE).
