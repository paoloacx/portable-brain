"""Utilidades de reconstrucción local del sitio: copiar fuentes y ejecutar pasos.

El sitio publicado se reconstruye desde `web/sources/` y `web/overlays/`. Nada de
este módulo toca la red ni escribe fuera de `web/`.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / 'sources'
OVERLAYS = ROOT / 'overlays'


def copy_sources(name):
    """Copia el árbol de fuentes `sources/<name>` sobre `web/`, en orden estable."""
    base = SOURCES / name
    if not base.is_dir():
        raise SystemExit(f'Faltan las fuentes: {base}')
    copied = []
    for source in sorted(base.rglob('*')):
        if source.is_dir():
            continue
        relative = source.relative_to(base)
        if relative.is_absolute() or '..' in relative.parts:
            raise SystemExit(f'Ruta no segura en las fuentes: {relative}')
        target = ROOT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied.append(relative)
    return copied


def overlay(*parts):
    """Lee un archivo de `web/overlays/` como texto UTF-8 exacto."""
    path = OVERLAYS.joinpath(*parts)
    if not path.is_file():
        raise SystemExit(f'Falta el overlay: {path}')
    return path.read_text(encoding='utf-8')


def run(script, *args):
    """Ejecuta un paso del build con el mismo intérprete que lanzó la reconstrucción.

    Nunca se invoca 'python' a secas: en macOS y muchas distribuciones de Linux
    ese nombre no existe y el build se rompe a mitad.
    """
    subprocess.run([sys.executable, str(ROOT / script), *args], cwd=ROOT, check=True)


def read(relative):
    return (ROOT / relative).read_text(encoding='utf-8')


def write(relative, text):
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
