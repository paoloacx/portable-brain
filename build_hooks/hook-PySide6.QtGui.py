"""Development build policy: do not collect the unused virtual-keyboard plugin.

This desktop prototype uses ordinary Qt Widgets and has no virtual keyboard UI.
Keep all other automatically found plugins. This is not a license clearance.
"""
from pathlib import Path

from PyInstaller.utils.hooks.qt import add_qt6_dependencies

hiddenimports, binaries, datas = add_qt6_dependencies(__file__)
binaries = [(source, target) for source, target in binaries
            if 'qtvirtualkeyboard' not in Path(source).name.lower()]
