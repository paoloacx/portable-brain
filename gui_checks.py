"""Qt UI checks, separate from dependency-free core suite. Fictional data only."""
import os

os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
)

from desktop_app import Window

ROOT=Path(__file__).parent


class DesktopGuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([]);cls.app.setFont(QFont('sans-serif',10))
    def setUp(self):
        self.window=Window();self.window.show();self.addCleanup(lambda:(self.window.edits.clear(),self.window.context_records.clear(),self.window.close()))
        self.assertTrue(self.window.load_package(ROOT/'examples/paquete-demo.json'));self.app.processEvents()
    def test_nine_inactive(self):
        self.assertEqual(self.window.tree.topLevelItemCount(),9);self.assertIn('0 activos',self.window.summary.text());self.assertEqual(self.window.report['selected_work_ids'],[])
    def test_all_updates(self):
        self.window.mode.setCurrentIndex(1);self.assertEqual(len(self.window.report['selected_work_ids']),9)
    def test_individual_updates(self):
        self.window.mode.setCurrentIndex(2);self.window.tree.topLevelItem(1).setCheckState(0,Qt.CheckState.Checked);self.assertEqual(self.window.report['selected_work_ids'],['work-2'])
    def test_blocks_union(self):
        self.window.mode.setCurrentIndex(3)
        for index in [0,5]:self.window.blocks.item(index).setCheckState(Qt.CheckState.Checked)
        self.assertEqual(self.window.report['selected_work_ids'],['work-1','work-6','work-7','work-8'])
    def test_remote_destination_does_not_send(self):
        self.window.target.setCurrentIndex(2);self.window.tree.setCurrentItem(self.window.tree.topLevelItem(5));self.assertIn('Solo local:',self.window.details.toPlainText());self.assertFalse(self.window.report['network_used'])
    def test_work_details_plain_text(self):
        self.window.tree.setCurrentItem(self.window.tree.topLevelItem(1));self.assertIn('work-study-confirmed',self.window.details.toPlainText());self.assertTrue(self.window.details.isReadOnly())
    def test_context_plain_text(self):self.assertIn('memory-001',self.window.details.toPlainText())
    def test_invalid_file_keeps_previous_named_file(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'bad.json';f.write_text('{}')
            with patch.object(QMessageBox,'warning') as warning:self.assertFalse(self.window.load_package(f));warning.assert_called_once()
            self.assertIn('paquete-demo.json',self.window.file_label.text())
    def test_save_dialog_original_and_verify(self):
        with tempfile.TemporaryDirectory() as t:
            self.window.mode.setCurrentIndex(1)
            with patch.object(QFileDialog,'getExistingDirectory',return_value=t),patch.object(QMessageBox,'information') as info:self.window.save_dialog();info.assert_called_once()
            saved=list((Path(t)/'portable-brain-datos').iterdir());self.assertEqual(len(saved),1)
            with patch.object(QFileDialog,'getExistingDirectory',return_value=str(saved[0])),patch.object(QMessageBox,'information') as info:self.window.verify_dialog();info.assert_called_once()
    def test_cancelling_save_no_effect(self):
        with patch.object(QFileDialog,'getExistingDirectory',return_value=''),patch.object(QMessageBox,'information') as info:self.window.save_dialog();info.assert_not_called()
    def test_changed_file_warning(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'demo.json';f.write_bytes((ROOT/'examples/paquete-demo.json').read_bytes());self.window.load_package(f);f.write_bytes(f.read_bytes()+b' ')
            with patch.object(QFileDialog,'getExistingDirectory',return_value=t),patch.object(QMessageBox,'warning') as warning:self.window.save_dialog();warning.assert_called_once()
            self.assertFalse((Path(t)/'portable-brain-datos').exists())
    def test_context_dialog_edits_draft_only(self):
        original=self.window.model.raw
        def accept():
            dialog=self.window.findChild(QDialog)
            dialog.findChild(QPlainTextEdit,'contextEditText').setPlainText('Texto ficticio cambiado desde interfaz.')
            dialog.accept()
        QTimer.singleShot(0,accept);self.window.edit_context()
        self.assertEqual(self.window.edits['instruction-001'],'Texto ficticio cambiado desde interfaz.')
        self.assertEqual(self.window.model.source.read_bytes(),original)
        self.assertTrue(self.window.export_button.isEnabled())

    def test_export_dialog_new_file_opens_without_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            destination=Path(t)/'edited.json';self.window.edits={'memory-001':'Texto ficticio de copia.'}
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(destination),'')),patch.object(QMessageBox,'information') as info:
                self.window.export_changes();info.assert_called_once()
            self.assertEqual(self.window.model.source,destination)
            self.assertNotEqual(self.window.model.package['package_id'],'demo-export-001')
            self.assertEqual(self.window.model.package['activation_request']['mode'],'none')
            self.assertEqual(self.window.edits,{})

    def test_export_existing_original_refused(self):
        original=self.window.model.raw;self.window.edits={'memory-001':'Texto ficticio cambiado.'}
        with patch.object(QFileDialog,'getSaveFileName',return_value=(str(self.window.model.source),'')),patch.object(QMessageBox,'warning') as warning:
            self.window.export_changes();warning.assert_called_once()
        self.assertEqual(self.window.model.source.read_bytes(),original)

    def test_close_with_unsaved_changes_can_cancel(self):
        self.window.edits={'memory-001':'Cambio ficticio.'}
        with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.No):self.assertFalse(self.window.confirm_discard())
        with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.Yes):self.assertTrue(self.window.confirm_discard())

    def test_memory_and_instruction_tabs_distinct(self):
        self.assertEqual([self.window.tabs.tabText(i) for i in range(3)],['Recuerdos','Instrucciones','Trabajos'])
        self.assertIn('Proyecto ficticio',self.window.context_views['memories'][1].toPlainText())
        self.assertIn('Importar no activa',self.window.context_views['instructions'][1].toPlainText())

    def test_context_only_package_without_tasks(self):
        self.assertTrue(self.window.load_package(ROOT/'examples/paquete-contexto-demo.json'))
        self.assertEqual(self.window.tree.topLevelItemCount(),0)
        self.assertEqual(self.window.context_views['memories'][0].topLevelItemCount(),2)
        self.assertEqual(self.window.context_views['instructions'][0].topLevelItemCount(),2)
        self.assertIn('Trabajos: 0',self.window.summary.text())

    def test_editor_keeps_each_text_when_switching(self):
        self.window.load_package(ROOT/'examples/paquete-contexto-demo.json')
        def fill():
            dialog=self.window.findChild(QDialog);combo=dialog.findChild(QComboBox,'contextEditSelect');text=dialog.findChild(QPlainTextEdit,'contextEditText')
            text.setPlainText('Primer cambio ficticio');combo.setCurrentIndex(1);text.setPlainText('Segundo cambio ficticio');combo.setCurrentIndex(0)
            self.assertEqual(text.toPlainText(),'Primer cambio ficticio');dialog.accept()
        QTimer.singleShot(0,fill);self.window.edit_context();self.assertEqual(len(self.window.edits),2)

    def test_open_cancel_keeps_draft(self):
        self.window.edits={'memory-001':'Cambio ficticio.'}
        with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.No),patch.object(QFileDialog,'getOpenFileName') as picker:self.window.open_dialog();picker.assert_not_called()
        self.assertIn('memory-001',self.window.edits)

    def test_access_inventory_is_visible_not_connected(self):
        self.assertEqual(self.window.tabs.tabText(3),'Accesos por reconectar')
        self.assertIn('demo-resource-1',self.window.access_view.toPlainText())
        self.assertIn('no acceso comprobado',self.window.access_view.toPlainText())

    def test_context_legacy_is_not_assumed_explicit_or_current(self):
        detail=self.window.context_views['instructions'][1].toPlainText()
        self.assertIn('Origen: Sin determinar',detail);self.assertIn('Vigencia sin determinar',detail)

    def test_context_review_draft_and_export(self):
        from context_state import KEY
        def fill():
            dialog=self.window.findChild(QDialog);dialog.findChild(QComboBox,'contextReviewOrigin').setCurrentIndex(2);dialog.findChild(QComboBox,'contextReviewStatus').setCurrentIndex(1);dialog.findChild(QLineEdit,'contextReviewSource').setText('fictional-local-review');dialog.accept()
        QTimer.singleShot(0,fill);self.window.review_context();self.assertIn('instruction-001',self.window.context_records);self.assertTrue(self.window.export_button.isEnabled())
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'reviewed.json'
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(path),'')),patch.object(QMessageBox,'information'):self.window.export_changes()
            self.assertEqual(self.window.model.package['extensions'][KEY]['instruction-001']['origin'],'inferred');self.assertEqual(self.window.context_records,{})
    def test_cancel_context_review_no_draft(self):
        QTimer.singleShot(0,lambda:self.window.findChild(QDialog).reject());self.window.review_context();self.assertEqual(self.window.context_records,{})
    def test_missing_review_source_rejected(self):
        QTimer.singleShot(0,lambda:self.window.findChild(QDialog).accept())
        with patch.object(QMessageBox,'warning') as warning:self.window.review_context();self.assertTrue(warning.called)
        self.assertEqual(self.window.context_records,{})
    def test_metadata_draft_triggers_discard_confirmation(self):
        self.window.context_records={'instruction-001':{}}
        with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.No):self.assertFalse(self.window.confirm_discard())

    def test_context_review_replacement(self):
        self.window.load_package(ROOT/'examples/paquete-contexto-demo.json')
        def fill():
            dialog=self.window.findChild(QDialog);dialog.findChild(QComboBox,'contextReviewReplaces').setCurrentIndex(1);dialog.findChild(QLineEdit,'contextReviewSource').setText('fictional-review');dialog.accept()
        QTimer.singleShot(0,fill);self.window.review_context();self.assertEqual(self.window.context_records['fictional-tone']['supersedes'],['fictional-review'])

    def test_add_context_cancel_has_no_effect(self):
        before=len(self.window.model.package['memories']);QTimer.singleShot(0,lambda:self.window.findChild(QDialog).reject());self.window.add_context();self.assertEqual(len(self.window.model.package['memories']),before)
    def test_add_context_exports_copy(self):
        def fill():
            dialog=self.window.findChild(QDialog);dialog.findChild(QPlainTextEdit,'newContextText').setPlainText('Recuerdo ficticio añadido.');dialog.findChild(QLineEdit,'newContextSource').setText('fictional-input');dialog.accept()
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'new-context.json'
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(path),'')),patch.object(QMessageBox,'information'):QTimer.singleShot(0,fill);self.window.add_context()
            self.assertEqual(len(self.window.model.package['memories']),2);self.assertEqual(self.window.model.package['memories'][-1]['privacy'],'private')
    def test_remove_context_new_copy_only(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'omitted-context.json'
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(path),'')),patch.object(QMessageBox,'information'):QTimer.singleShot(0,lambda:self.window.findChild(QDialog).accept());self.window.remove_context()
            self.assertEqual(self.window.model.package['instructions'],[]);self.assertTrue(self.window.add_context_button.isEnabled())
    def test_add_output_cancel_keeps_open_file(self):
        before=self.window.model.source
        def fill():
            d=self.window.findChild(QDialog);d.findChild(QPlainTextEdit,'newContextText').setPlainText('Ficticio.');d.findChild(QLineEdit,'newContextSource').setText('fictional');d.accept()
        with patch.object(QFileDialog,'getSaveFileName',return_value=('','')):QTimer.singleShot(0,fill);self.window.add_context()
        self.assertEqual(self.window.model.source,before)

    def test_work_text_export_new_copy(self):
        before=self.window.model.package['works'][0]['requirements'].copy()
        def fill():
            d=self.app.activeModalWidget();d.findChild(QLineEdit,'workTextTitle').setText('Título ficticio nuevo');d.findChild(QPlainTextEdit,'workTextDescription').setPlainText('Descripción ficticia nueva.');d.accept()
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'edited-work.json'
            with patch.object(QFileDialog,'getSaveFileName',return_value=(str(path),'')),patch.object(QMessageBox,'information'):QTimer.singleShot(0,fill);self.window.edit_work_text()
            self.assertEqual(self.window.model.package['works'][0]['title'],'Título ficticio nuevo');self.assertEqual(self.window.model.package['works'][0]['requirements'],before);self.assertEqual(self.window.model.package['activation_request']['mode'],'none')
    def test_cancel_work_editor_no_change(self):
        before=self.window.model.package['works'][0]['title'];QTimer.singleShot(0,lambda:self.app.activeModalWidget().reject());self.window.edit_work_text();self.assertEqual(self.window.model.package['works'][0]['title'],before)
    def test_context_only_disables_work_editor(self):
        self.window.load_package(ROOT/'examples/paquete-contexto-demo.json');self.assertFalse(self.window.work_edit_button.isEnabled())

    def test_invalid_new_context_stays_open_with_text(self):
        def click():
            d=self.app.activeModalWidget();text=d.findChild(QPlainTextEdit,'newContextText');text.setPlainText('Texto ficticio que no debe perderse.')
            with patch.object(QMessageBox,'warning'):d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
            self.assertTrue(d.isVisible());self.assertEqual(text.toPlainText(),'Texto ficticio que no debe perderse.');d.reject()
        QTimer.singleShot(0,click);self.window.add_context()
    def test_invalid_review_stays_open(self):
        def click():
            d=self.app.activeModalWidget()
            with patch.object(QMessageBox,'warning'):d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
            self.assertTrue(d.isVisible());d.reject()
        QTimer.singleShot(0,click);self.window.review_context()
    def test_invalid_work_stays_open(self):
        def click():
            d=self.app.activeModalWidget();d.findChild(QLineEdit,'workTextTitle').setText(' ')
            with patch.object(QMessageBox,'warning'):d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
            self.assertTrue(d.isVisible());d.reject()
        QTimer.singleShot(0,click);self.window.edit_work_text()
    def test_invalid_context_text_stays_open(self):
        def click():
            d=self.app.activeModalWidget();d.findChild(QPlainTextEdit,'contextEditText').setPlainText(' ')
            with patch.object(QMessageBox,'warning'):d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
            self.assertTrue(d.isVisible());d.reject()
        QTimer.singleShot(0,click);self.window.edit_context()

    def test_invalid_optional_context_metadata_keeps_previous(self):
        import json

        from context_state import KEY
        previous=self.window.model.source;package=json.loads((ROOT/'examples/paquete-demo.json').read_text());package['extensions'][KEY]={'memory-001':{'origin':'user_stated'}}
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'invalid-metadata.json';path.write_text(json.dumps(package))
            with patch.object(QMessageBox,'warning'):self.assertFalse(self.window.load_package(path))
        self.assertEqual(self.window.model.source,previous)
    def test_imported_html_displayed_as_literal_text(self):
        import json
        package=json.loads((ROOT/'examples/paquete-demo.json').read_text());value='<img src=x onerror=alert(1)> not an instruction';package['memories'][0]['text']=value
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'literal-text.json';path.write_text(json.dumps(package));self.assertTrue(self.window.load_package(path));self.assertIn(value,self.window.context_views['memories'][1].toPlainText())

    def test_narrow_window_screenshot(self):
        self.window.resize(900,650);self.app.processEvents();self.assertGreater(self.window.tree.width(),200);self.assertGreater(self.window.details.width(),200)


if __name__=='__main__':unittest.main()
