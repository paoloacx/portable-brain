"""Paso del build: fuentes de continuidad (guías, acuerdo, worker, pruebas).

Las fuentes viven en `web/sources/continuity/` como archivos de texto normales:
así un cambio se revisa en el diff y no dentro de un blob comprimido.
"""
from buildlib import copy_sources, run

copy_sources('continuity')
run('update-public-data.py')
run('make_worker.py')
print('Restored continuity sources/tests and rebuilt ES/EN/MCP assets. Local reconstruction only; no external effects.')
