#!/usr/bin/env python3
"""Humo de la interfaz Qt: se ejecuta si PySide6 está instalado y se omite si no.

`gui_checks.py` recorre los diálogos a mano. Estas pruebas solo comprueban que la
ventana se construye, que abre un paquete ficticio y que un archivo inválido no la
rompe, para que la app de escritorio no envejezca sin que nadie la importe. En la
integración continua se omiten: allí no se instala PySide6.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

try:
    from PySide6.QtWidgets import QApplication

    import desktop_app
except ImportError:  # sin PySide6 no hay nada que probar aquí
    QApplication = None
    desktop_app = None

ROOT = Path(__file__).parent


@unittest.skipUnless(QApplication, 'PySide6 no está instalado: la interfaz se comprueba con gui_checks.py')
class WindowSmokeTests(unittest.TestCase):
    def setUp(self):
        self.app = QApplication.instance() or QApplication([])
        # Sin usuario delante, un diálogo modal bloquearía la prueba: se intercepta y
        # se guarda lo que la ventana habría contado.
        self.messages = []
        for name in ('warning', 'information', 'critical'):
            patcher = patch.object(desktop_app.QMessageBox, name,
                                   staticmethod(lambda *args, _name=name, **kwargs: self.messages.append((_name, args[2] if len(args) > 2 else ''))))
            patcher.start()
            self.addCleanup(patcher.stop)
        answered = patch.object(desktop_app.QMessageBox, 'question',
                               staticmethod(lambda *args, **kwargs: desktop_app.QMessageBox.StandardButton.Yes))
        answered.start()
        self.addCleanup(answered.stop)
        self.window = desktop_app.Window()
        self.addCleanup(self.window.close)

    def test_window_builds_with_its_actions_disabled(self):
        self.assertIn('Portable brain', self.window.windowTitle())
        self.assertFalse(self.window.save_button.isEnabled())
        self.assertFalse(self.window.review_button.isEnabled())

    def test_demo_package_loads_and_lists_its_work(self):
        self.assertTrue(self.window.load_package(ROOT / 'examples/paquete-demo.json'))
        package = self.window.model.package
        self.assertEqual(self.window.tree.topLevelItemCount(), len(package['works']))
        self.assertTrue(self.window.save_button.isEnabled())
        self.assertIn('Recuerdos:', self.window.summary.text())

    def test_selecting_all_works_previews_without_activating(self):
        self.assertTrue(self.window.load_package(ROOT / 'examples/paquete-demo.json'))
        self.window.mode.setCurrentIndex(1)  # all
        self.window.mode_changed()
        report = self.window.report
        works = self.window.model.package['works']
        self.assertEqual(len(report['works']), len(works))
        self.assertEqual(sorted(report['selected_work_ids']), sorted(work['id'] for work in works))
        # Previsualizar no activa ni abre red: el paquete abierto sigue intacto.
        self.assertEqual(report['active_count'], 0)
        self.assertFalse(report['network_used'])
        self.assertEqual(self.window.model.package['activation_request']['mode'], 'none')

    def test_invalid_file_reports_error_instead_of_crashing(self):
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as handle:
            json.dump({'format_version': '0.1.0-draft'}, handle)
            name = handle.name
        try:
            self.assertFalse(self.window.load_package(Path(name)))
            self.assertEqual(len(self.messages), 1, 'el archivo inválido debe avisar una sola vez')
            self.assertEqual(self.messages[0][0], 'warning')
            self.assertIn('falta', self.messages[0][1].lower())
            self.assertIsNone(self.window.model, 'un archivo inválido no debe dejar modelo a medias')
        finally:
            os.unlink(name)


if __name__ == '__main__':
    unittest.main()
