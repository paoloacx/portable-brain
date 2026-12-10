"""Reconstrucción local del sitio: artefactos comprobados, fuentes, overlays y worker.

Fuente de verdad del sitio publicado:

- `web/sources/<paso>/`: árboles de archivos de texto (páginas, guías, pruebas,
  estilos) que se copian sobre `web/`. Un cambio se revisa en el diff.
- `web/overlays/<área>/`: textos y CSS que el build inyecta en las páginas
  (analítica opcional, MCP público, avisos de guardado y de progreso).
- `web/*.json` (`binary-assets.json`, `generated-artifacts.json`,
  `receipt-artifacts.json`): únicamente los artefactos binarios o compilados con
  su sha256, para que el resultado sea siempre el mismo byte a byte.

El orden importa: continuidad, dos caminos, consulta, analítica, MCP, avisos,
guías, y por último el worker, que empaqueta todo `site/`. Este script no toca
la red, no escribe fuera de `web/` y no despliega nada.
"""
import base64
import hashlib
import json
import re
import zlib
from pathlib import Path

from buildlib import copy_sources, overlay, read, run, write

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'

# Páginas públicas que pueden cargar analítica opcional. Las pantallas de copia y
# de acuse nunca están aquí: mantienen su CSP estricta y no miden nada. La lista es
# la misma que usa make_worker.py para elegir la CSP de cada respuesta.
MEASURED = json.loads(overlay('analytics/measured.json'))

# El worker no se guarda comprimido: lo reconstruye make_worker.py desde site/ al final
# del build, así que el repositorio no arrastra una copia que se queda obsoleta.
CHECKED_ARTIFACTS = ['icon.png', 'favicon.png', 'validator.js', 'receipt-app.js']


def restore_checked_artifacts():
    """Escribe los artefactos compilados o binarios comprobando su sha256."""
    for manifest in ['binary-assets.json', 'generated-artifacts.json', 'receipt-artifacts.json']:
        items = json.loads(read(manifest))
        if not isinstance(items, dict):
            raise ValueError('Manifiesto inválido: ' + manifest)
        for filename, item in items.items():
            if filename not in CHECKED_ARTIFACTS:
                raise ValueError('Unexpected artifact filename')
            raw = zlib.decompress(base64.b64decode(item['zlib_base64']))
            if hashlib.sha256(raw).hexdigest() != item['sha256']:
                raise ValueError('Artifact hash mismatch: ' + filename)
            (SITE / filename).write_bytes(raw)
    print('Restored exact checked PNG and generated artifacts.')


def apply_analytics():
    """Analítica opcional; se aplica después de las fuentes para que un despliegue
    no pueda restaurar en silencio HTML sin consentimiento ni relajar la CSP."""
    write('site/analytics.js', overlay('analytics/analytics.js'))
    tag = '<script src="/analytics.js" defer></script>'
    for name in MEASURED:
        html = read('site/' + name)
        if tag not in html:
            write('site/' + name, html.replace('</html>', tag + '</html>'))
    css = read('site/style.css')
    if '.pb-consent{' not in css:
        write('site/style.css', css + overlay('analytics/consent.css'))
    for name, section in [('privacy.html', overlay('analytics/privacy-es.html')),
                          ('privacy-en.html', overlay('analytics/privacy-en.html'))]:
        text = read('site/' + name)
        text = text.replace('publicidad ni herramientas de análisis añadidas por el proyecto',
                            'publicidad. La analítica opcional se explica más abajo')
        text = text.replace('advertising or analytics added by this project',
                            'advertising. Optional analytics is explained below')
        if '<h2>Analítica opcional</h2>' not in text and '<h2>Optional analytics</h2>' not in text:
            text = text.replace('</main>', section + '</main>')
        write('site/' + name, text)


def apply_public_mcp():
    """Entrada pública de MCP, aprobada por el propietario el 15 de noviembre de 2026."""
    for name, lang in [('index.html', 'es'), ('en.html', 'en')]:
        text = read('site/' + name)
        marker = '<nav aria-label="' + ('Elige tu camino' if lang == 'es' else 'Choose your path') + '"'
        # La estructura del snapshot se comprueba para que un cambio de portada no
        # elimine esta llamada sin que nadie lo note.
        if marker not in text:
            raise ValueError('MCP entry: homepage navigation changed: ' + name)
        text = text.replace('</main>', overlay('mcp/block-' + lang + '.html') + '</main>', 1)
        text = text.replace('</html>', '<script src="/mcp-connect.js" defer></script></html>')
        write('site/' + name, text)
    write('site/mcp-connect.js', overlay('mcp/mcp-connect.js'))
    write('site/style.css', read('site/style.css') + overlay('mcp/mcp.css'))


def apply_desktop_notice():
    """Aviso de aplicaciones de escritorio, dentro de la sección MCP y sin atajos nuevos."""
    for name, lang in [('index.html', 'es'), ('en.html', 'en'),
                       ('move.html', 'es'), ('move-en.html', 'en')]:
        text = read('site/' + name)
        notice = '<section class="desktop-soon"><h2>' + (
            'Próximamente, en Windows y Mac' if lang == 'es' else 'Coming soon to Windows and Mac') + '</h2><p>' + (
            'Aplicaciones para guardar tu cerebro de forma local y privada.' if lang == 'es'
            else 'Apps to store your brain locally and privately.') + '</p></section>'
        if name.startswith('move'):
            text, count = re.subn(r'(<section class="mcp" id="mcp">.*?</section>)',
                                  lambda match: match.group(1) + notice, text, count=1, flags=re.S)
            if count != 1:
                raise ValueError('MCP section changed: ' + name)
        else:
            text = text.replace('</main>', notice + '</main>', 1)
        write('site/' + name, text)
    write('site/style.css', read('site/style.css') + (
        '\n.desktop-soon{border-top:1px solid var(--line);padding:36px 0 42px}'
        '.desktop-soon h2{font-size:clamp(25px,3vw,32px);line-height:1.2;margin:0 0 14px}'
        '.desktop-soon p{margin:0;max-width:720px;line-height:1.65}\n'))
    print('Kept MCP in the lower section and added owner-approved Windows/Mac notice.')


def apply_saving_guidance():
    """Guardado recuperable: la guía y las cuatro páginas lo explican igual (26 nov 2026)."""
    guidance = overlay('guidance/save-guidance.txt')
    for filename in ['export-guide.txt', 'receive-guide.txt']:
        text = read('site/' + filename)
        if 'RECOVERABLE SAVING AND MAINTENANCE' not in text:
            text = text.replace('\n\n', '\n\n' + guidance + '\n', 1)
        write('site/' + filename, text)
    for filename in ['own-brain.html', 'own-brain-en.html', 'move.html', 'move-en.html']:
        text = read('site/' + filename)
        english = filename.endswith('-en.html')
        heading = 'Saved means recoverable' if english else 'Guardado significa recuperable'
        body = overlay('guidance/save-body-' + ('en' if english else 'es') + '.txt')
        note = '<section class="creation-progress saving-verification"><h2>' + heading + '</h2><p>' + body + '</p></section>'
        if 'saving-verification' not in text:
            text = text.replace('</main>', note + '</main>', 1)
        write('site/' + filename, text)


def apply_progress_guidance():
    """Estimación honesta y progreso real, en guías, peticiones y cuatro páginas."""
    guidance = overlay('guidance/progress-guidance.txt')
    for filename in ['export-guide.txt', 'receive-guide.txt']:
        text = read('site/' + filename)
        if 'TIME ESTIMATE AND REAL PROGRESS' not in text:
            # El título y el límite de autoridad van primero.
            text = text.replace('\n\n', '\n\n' + guidance + '\n', 1)
        write('site/' + filename, text)
    # Regenera las guías incrustadas, los metadatos del ejemplo y las peticiones de enlace y texto completo.
    run('update-public-data.py')
    short = overlay('guidance/short-progress.txt')
    for filename in ['app.js', 'app-en.js']:
        text = read('site/' + filename)
        # Las constantes JSON comparten prefijo idéntico en los dos modos de entrega.
        text = text.replace('Read these instructions: ', short + ' Read these instructions: ')
        write('site/' + filename, text)
    text = read('site/own-brain.js')
    text = text.replace(
        'FIRST REPLY: no more than six short lines.',
        'FIRST REPLY: no more than six short lines. Include an honest initial time estimate or a concrete '
        'assessment checkpoint when the volume is not yet known.')
    text = text.replace(
        'AFTER I CONFIRM THE EXACT LOCATION AND SCOPE: ',
        'AFTER I CONFIRM THE EXACT LOCATION AND SCOPE: give or revise the initial duration range before '
        'substantial work. Follow the TIME ESTIMATE AND REAL PROGRESS rules in the common guide, including '
        'real stage updates and revised estimates; ')
    write('site/own-brain.js', text)
    for filename in ['own-brain.html', 'own-brain-en.html', 'move.html', 'move-en.html']:
        text = read('site/' + filename)
        english = filename.endswith('-en.html')
        note = overlay('guidance/progress-note-' + ('en' if english else 'es') + '.html')
        if 'class="creation-progress"' not in text:
            text = text.replace('</main>', note + '</main>', 1)
        write('site/' + filename, text)
    css = read('site/own-brain.css')
    if '/* Creation progress expectation */' not in css:
        css += ('\n/* Creation progress expectation */\n'
                '.creation-progress{grid-column:1/-1;border-top:1px solid var(--line);padding:28px 0;max-width:900px}'
                '.creation-progress h2{font-size:clamp(24px,3vw,32px);line-height:1.2}'
                '.creation-progress p{line-height:1.65}\n')
    write('site/own-brain.css', css)
    write('test-progress.mjs', read('sources/tests/test-progress.mjs'))
    print('Added honest time estimate and real progress guidance across first-brain and migration paths, ES/EN, '
          'link/full-text and MCP resources.')


def build_worker():
    """Empaqueta `site/` en el worker y comprueba que las páginas medidas llevan su CSP.

    La CSP no se parchea aquí: `make_worker.py` la emite desde `overlays/analytics/`.
    Solo se verifica el resultado, para que un cambio en el generador no desplegue una
    portada con analítica sin la política de conexión que la acompaña.
    """
    run('make_worker.py')
    code = read('site/_worker.js')
    expected = ['const MEASURED=' + json.dumps(MEASURED),
                'const ANALYTICS_CSP=' + json.dumps(overlay('analytics/csp.txt').strip()),
                "MEASURED.includes(name)?{'Content-Security-Policy':ANALYTICS_CSP}:{}"]
    for fragment in expected:
        if fragment not in code:
            raise ValueError('El worker no aplica la CSP de las páginas medidas: '
                             'revisar make_worker.py antes de desplegar')
    return code


def main():
    restore_checked_artifacts()
    # Cada paso copia sus fuentes y reconstruye lo que depende de ellas.
    run('continuity-sources.py')
    run('entry-sources.py')
    run('consult-sources.py')
    copy_sources('easy')
    apply_analytics()
    apply_public_mcp()
    apply_desktop_notice()
    apply_saving_guidance()
    apply_progress_guidance()
    build_worker()
    print('Applied opt-in Analytics to eight public pages; copy and receipt screens remain unmeasured.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
