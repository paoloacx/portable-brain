# Historial de cambios

Sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y agrupa los cambios por
versión declarada. Las etiquetas del proyecto (`0.1.0-draft` en el núcleo raíz,
`0.1.3-draft` en la web) son borradores propios, no versiones publicadas en un registro de
paquetes. Estado y límites: [README.md](README.md).

## [Sin publicar]

### Añadido

- Versión fácil ES/EN (`/facil.html` y `/easy.html`) sin tecnicismos ni analítica, con
  selector de objetivo en 3 pasos, selector de IA (`ChatGPT`, `Claude`, `Gemini`,
  `Perplexity`), copia en un clic y preguntas frecuentes, más su prueba automatizada
  (`web/test-easy.mjs`).
- Descarga empaquetada local en `.zip` (`brain-zip.js`, sin dependencias) en `/copy.html`,
  `/copy-en.html`, `/consult.html` y `/consult-en.html`: incluye el JSON exacto, un resumen
  legible en Markdown, `LEEME-PRIMERO.txt` y la guía de recepción.
- Buscador y filtros locales, detector heurístico de posibles datos sensibles (claves,
  contraseñas, IBAN, tarjetas, DNI) y botón de petición de reparación en un clic cuando un
  JSON falla la validación en `/copy.html` y `/copy-en.html`.
- Comparador visual local de dos copias (`/diff.html` y `/diff-en.html`) con ejemplo
  ficticio, sin subida de archivos y CSP estricta (`connect-src 'none'`), probado en
  `web/test-bundle-diff.mjs`.
- Metadatos Open Graph, enlaces `canonical`/`hreflang`, `robots.txt` y `sitemap.xml`.
- Cabeceras de seguridad adicionales en `_worker.js`: `Strict-Transport-Security`,
  `X-Frame-Options: DENY` y `Permissions-Policy`.
- Integración continua: núcleo en Python 3.9 y 3.12, web en Node 22 con Chromium, guardián
  de esquemas y `ruff`. Falla si reconstruir `web/site` cambia algo versionado.
- `Makefile` (`test`, `build`, `schemas`, `lint`, `verify`, `deploy-check`) y
  `scripts/check-deploy.sh`, que compara el sitio publicado con `web/site`.
- `wrangler.toml` con el proyecto de Cloudflare Pages y su directorio de salida.
- `web/check-schemas.py`: el esquema publicado no puede perder ninguna restricción que el
  esquema raíz exija.
- Pruebas nuevas: mutaciones del comprobador (600 paquetes corrompidos), humo de la
  interfaz Qt con la plataforma `offscreen`, ubicación y recuperación del almacén privado y
  CSP real de las catorce páginas públicas.
- Licencia MIT, `SECURITY.md`, `CONTRIBUTING.md` y este historial.

### Corregido

- Enlaces de flujo corregidos en `/copy.html`, `/copy-en.html`, `/own-brain.html` y
  `/own-brain-en.html` para apuntar a `/move.html` y `/move-en.html` en lugar de la portada.
- Paridad ES/EN en `/en.html` (tres caminos en la introducción y el aviso inferior),
  espaciado de botones en `/copy.html`, placeholder del buscador en `/consult.html` y
  comentarios duplicados en `consult.css`.
- Banner de consentimiento de analítica armonizado con la paleta visual del sitio y
  vulnerabilidad crítica de `cross-spawn` corregida en `web/package-lock.json`.
- `DEPLOY.md` y `wrangler.toml` actualizados para reflejar el comando de build y las vistas
  previas reales de Cloudflare Pages.
- `validate.py` ya no se bloquea con archivos que no son regulares ni lee sin límite, y
  acepta los tipos numéricos y booleanos del esquema.
- Un trabajo con disparador de evento ya no desaparece en silencio del preflight de accesos.
- La conservación local exige los mismos permisos al comprobar que al escribir, sincroniza
  el directorio y no invalida copias sanas cuando el comprobador añade un aviso.
- El almacén privado rechaza el directorio personal, sus padres y el temporal compartido, y
  tolera que otro proceso retire su archivo pendiente.
- Cadenas largas de sustituciones de contexto ya no provocan recursión.
- Un archivo JSON mal formado se explica en español y con la línea exacta.

### Cambiado

- El build del sitio se divide en pasos con nombre y sus fuentes son archivos de texto en
  `web/sources/` y `web/overlays/`; los blobs comprimidos desaparecen.
- El worker calcula su CSP a partir de `overlays/analytics/measured.json`.
- La documentación deja de repetir recuentos de pruebas, que cambian con cada prueba nueva.

## [0.1.3-draft] - 2026-11-26

Contrato de la web. El núcleo Python conserva su propio formato, `0.1.0-draft`.

### Added

- Dos entradas públicas ES/EN con el mismo rango: construir una copia organizada con el
  asistente actual o preparar un traslado a otro. La primera genera una petición; no crea
  ni mantiene el archivo.
- Guía de exportación con fuentes, inventario, exclusiones y huecos declarados, y guía de
  recepción asociada.
- Lector web local: formato, IDs, referencias y dependencias; revisión, selección y salida
  en JSON/texto o para compartir con guía incluida. No sube contenido ni conserva el
  paquete tras recargar, y deja la activación vacía.
- Acuse opcional comparado con la copia exacta preparada: estructura, IDs, estados, huellas
  de texto y huecos declarados; una coincidencia no demuestra lectura profunda, memoria ni
  ejecución.
- Acuerdo de continuidad con seis secciones, revisiones y siguiente exportación, incluido en
  las peticiones y en la salida seleccionada. Su cumplimiento por un asistente receptor no
  está demostrado.
- MCP público de solo lectura con cinco recursos o herramientas: guía de exportación, guía de
  recepción, acuerdo de continuidad, esquema y ejemplo ficticio. No transporta paquetes
  privados.
- Analítica opcional (GA4) solo en páginas públicas, tras consentimiento explícito, con
  aceptar y rechazar equivalentes, retirada y páginas de privacidad ES/EN. Las pantallas de
  copia local y de recibo no se miden.
- Adaptador MCP privado stdio con almacén local recuperable y alcance de un solo paquete,
  probado con el SDK y datos ficticios. No está desplegado como servicio ni conectado a un
  asistente nativo.
- Núcleo Python `0.1.0-draft`: comprobador, revisión y selección, conservación local
  recuperable, procedencia y vigencia declarativas, preflight simulado de accesos y
  simulaciones acotadas de horarios y corte sin efectos reales.
- Prototipo Qt de escritorio sobre el mismo formato: vistas de recuerdos, instrucciones y
  trabajos, edición acotada y exportación de copias nuevas.

### Changed

- Formatos de la web en `0.1.3-draft`, con fechas explícitamente desconocidas, disparador
  desconocido y auditoría declarada de lectura de fuentes. Acepta la entrada de versiones
  anteriores sin actualizar el código raíz.
- La selección preparada mantiene identidad y bytes estables entre guardar, portapapeles y
  compartir mientras la selección no cambie; cualquier cambio la invalida junto con el
  acuse.

### Security

- Las páginas de copia local y de recibo usan política de contenido estricta y no cargan
  analítica; el MCP público no recibe paquetes ni conecta cuentas.

### No incluido

No forma parte de esta versión, porque no existe: migración automática, exportación íntegra
de memoria o historial nativos, persistencia en el proveedor, sincronización entre agentes,
corte operativo sin duplicados, ejecutor universal de trabajos, recepción privada nativa de
MCP, uso nativo de archivos y compartir en iPhone o Android, instaladores de escritorio
firmados ni validación en Windows o macOS. El detalle está en [README.md](README.md) y
[web/README.md](web/README.md).
