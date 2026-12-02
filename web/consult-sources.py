"""Paso del build: tercer camino de consulta del propio cerebro (ES/EN).

Las fuentes viven en `web/sources/consult/`. El contenido privado de la persona
no se toca: este paso solo reconstruye las páginas públicas y sus pruebas.
"""
from buildlib import copy_sources, overlay, read, write

copied = copy_sources('consult')
css = read('site/style.css')
extra = overlay('consult-extra.css')
if '/* Three equal paths' not in css:
    write('site/style.css', css + extra)
print('Restored owner consultation path in ES/EN; private content stays local.')
print(f'  {len(copied)} archivos copiados desde sources/consult/')
