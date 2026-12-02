"""Paso del build: los dos caminos de entrada (ES/EN), estilos y pruebas.

Las fuentes viven en `web/sources/entries/`. Se aplican después de las de
continuidad y antes de las de consulta, que es el orden que espera el sitio.
"""
from buildlib import copy_sources, run

copy_sources('entries')
run('make_worker.py')
print('Restored two entry flows ES/EN, styles, regression tests and report. Local reconstruction only.')
