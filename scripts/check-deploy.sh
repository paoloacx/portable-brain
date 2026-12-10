#!/usr/bin/env bash
# Comprueba que lo publicado es lo que hay en el repositorio.
#
# Compara el sitio servido con web/site, revisa la CSP de cada pantalla, el MCP
# público y que las rutas internas no se sirvan. Solo hace peticiones GET y un
# POST de `initialize` al MCP: no escribe nada ni despliega.
#
# Uso: scripts/check-deploy.sh [URL]   (por defecto el dominio público)
set -uo pipefail

base="${1:-https://portablebrain.mirloapps.es}"
base="${base%/}"
root="$(cd "$(dirname "$0")/.." && pwd)"
site="$root/web/site"

# sha256 en macOS (shasum) y en Linux (sha256sum).
hash_stdin () {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum | cut -d' ' -f1
  else shasum -a 256 | cut -d' ' -f1; fi
}

failures=0
checked=0
fail () { printf 'FALLO  %s\n' "$1"; failures=$((failures + 1)); }

echo "Comparando $base con web/site"
for file in index.html en.html facil.html easy.html diff.html diff-en.html move.html move-en.html own-brain.html own-brain-en.html \
            consult.html consult-en.html copy.html copy-en.html receipt.html receipt-en.html \
            privacy.html privacy-en.html app.js app-en.js style.css own-brain.css consult.js \
            easy.css easy.js diff.css diff.js brain-zip.js copy-helpers.js analytics.js mcp-connect.js export-guide.txt receive-guide.txt \
            continuity-agreement.txt portable-brain.schema.json example.json robots.txt sitemap.xml; do
  checked=$((checked + 1))
  live="$(curl -fsS --max-time 20 "$base/$file" 2>/dev/null | hash_stdin)"
  local_hash="$(hash_stdin < "$site/$file")"
  [ "$live" = "$local_hash" ] || fail "$file no coincide con web/site"
done

echo "Revisando CSP por pantalla"
for page in copy.html copy-en.html receipt.html receipt-en.html consult.html consult-en.html facil.html easy.html diff.html diff-en.html; do
  csp="$(curl -fsS -D - -o /dev/null --max-time 20 "$base/$page" 2>/dev/null | tr -d '\r' | awk 'tolower($1)=="content-security-policy:" {print}')"
  case "$csp" in
    *"connect-src 'none'"*) checked=$((checked + 1)) ;;
    *) fail "$page no responde con connect-src 'none'" ;;
  esac
  case "$csp" in
    *googletagmanager*) fail "$page carga analítica y no debería" ;;
  esac
done
for page in index.html en.html move.html own-brain.html privacy.html; do
  csp="$(curl -fsS -D - -o /dev/null --max-time 20 "$base/$page" 2>/dev/null | tr -d '\r' | awk 'tolower($1)=="content-security-policy:" {print}')"
  case "$csp" in
    *googletagmanager*) checked=$((checked + 1)) ;;
    *) fail "$page es una página medida y no declara la analítica en su CSP" ;;
  esac
done

echo "Comprobando el MCP público"
init="$(curl -fsS --max-time 20 -X POST "$base/mcp" \
  -H 'content-type: application/json' -H 'accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"check-deploy","version":"1"}}}' 2>/dev/null)"
case "$init" in
  *portable-brain-public-guide*) checked=$((checked + 1)) ;;
  *) fail "el MCP no responde a initialize como se espera" ;;
esac
code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$base/mcp")"
[ "$code" = 405 ] && checked=$((checked + 1)) || fail "GET /mcp devuelve $code y debería ser 405"

echo "Rutas que no deben existir"
for path in package.json generated-artifacts.json .git/config wrangler.toml test-worker.mjs _worker.js site/index.html node_modules/ajv/package.json; do
  code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 20 "$base/$path")"
  [ "$code" = 404 ] && checked=$((checked + 1)) || fail "/$path devuelve $code y debería ser 404"
done

echo
if [ "$failures" -ne 0 ]; then
  echo "$failures fallos tras $checked comprobaciones."
  exit 1
fi
echo "Todo coincide: $checked comprobaciones (archivos, CSP, MCP y rutas internas)."
