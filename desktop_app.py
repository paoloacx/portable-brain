#!/usr/bin/env python3
"""Portable brain local desktop review prototype. No activation or connectors."""
import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from context_edit import edited_export, write_new_export
from desktop_model import REASONS, DesktopReview
from local_store import parse, read_plain, verify


def label(text):
    widget=QLabel(text);widget.setTextFormat(Qt.TextFormat.PlainText);widget.setWordWrap(True);return widget


class Window(QMainWindow):
    def __init__(self):
        super().__init__();self.model=None;self.report=None;self.loading=False;self.edits={};self.context_records={}
        self.schema=parse(read_plain(Path(__file__).with_name('portable-brain.schema.json')))
        self.setWindowTitle('Portable brain · Revisión local');self.resize(1180,800);self.setMinimumSize(900,700)
        root=QWidget();self.setCentralWidget(root);layout=QVBoxLayout(root);layout.setContentsMargins(28,24,28,20);layout.setSpacing(14)
        heading=label('Tu contexto, antes de cambiar de agente');heading.setFont(QFont(QApplication.font().family(),20,QFont.Weight.DemiBold));layout.addWidget(heading)
        layout.addWidget(label('Prototipo local. Revisa archivos y conserva una copia. No conecta cuentas ni activa trabajos.'))
        actions=QHBoxLayout();self.open_button=QPushButton('Abrir paquete…');self.open_button.clicked.connect(self.open_dialog);actions.addWidget(self.open_button)
        self.save_button=QPushButton('Conservar copia original…');self.save_button.clicked.connect(self.save_dialog);self.save_button.setEnabled(False);actions.addWidget(self.save_button)
        verify_button=QPushButton('Comprobar copia guardada…');verify_button.clicked.connect(self.verify_dialog);actions.addWidget(verify_button);actions.addStretch();layout.addLayout(actions)
        edit_row=QHBoxLayout();self.edit_button=QPushButton('Editar un recuerdo o instrucción…');self.edit_button.clicked.connect(self.edit_context);self.edit_button.setEnabled(False);edit_row.addWidget(self.edit_button)
        self.export_button=QPushButton('Exportar cambios a copia nueva…');self.export_button.clicked.connect(self.export_changes);self.export_button.setEnabled(False);edit_row.addWidget(self.export_button);self.edit_status=label('El archivo original no se modifica.');edit_row.addWidget(self.edit_status,1);layout.addLayout(edit_row)
        self.review_button=QPushButton('Revisar origen y vigencia…');self.review_button.clicked.connect(self.review_context);self.review_button.setEnabled(False)
        context_actions=QHBoxLayout();context_actions.addWidget(self.review_button)
        self.add_context_button=QPushButton('Añadir contexto…');self.add_context_button.setEnabled(False);self.add_context_button.clicked.connect(self.add_context);context_actions.addWidget(self.add_context_button)
        self.remove_context_button=QPushButton('Omitir contexto de otra copia…');self.remove_context_button.setEnabled(False);self.remove_context_button.clicked.connect(self.remove_context);context_actions.addWidget(self.remove_context_button);layout.addLayout(context_actions)
        self.file_label=label('Ningún archivo abierto. Elige un paquete JSON de Portable brain.');layout.addWidget(self.file_label)
        controls=QHBoxLayout();controls.addWidget(label('Revisar para'))
        self.target=QComboBox();self.target.addItem('Solo aquí, sin salir del equipo','local-review');self.target.addItem('Claude: estudiar entrega de archivo','claude-file-review');self.target.addItem('ChatGPT: estudiar entrega de archivo','chatgpt-file-review');controls.addWidget(self.target,1)
        controls.addWidget(label('Tareas de prueba'))
        self.mode=QComboBox();self.mode.addItems(['Ninguno','Todos','Uno a uno','Por bloques']);controls.addWidget(self.mode);layout.addLayout(controls)
        self.summary=label('Nada activo.');self.summary.setObjectName('summary');layout.addWidget(self.summary)
        self.selection_notice=label('La selección es una vista previa: no se guarda en el original ni autoriza activaciones. Elegir destino no envía el archivo.');layout.addWidget(self.selection_notice)
        self.blocks=QListWidget();self.blocks.setMaximumHeight(90);self.blocks.hide();layout.addWidget(self.blocks)
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1)
        self.context_views={}
        for key,title in [('memories','Recuerdos'),('instructions','Instrucciones')]:
            panel=QSplitter(Qt.Orientation.Horizontal);tree=QTreeWidget();tree.setHeaderLabels([title,'Privacidad']);tree.header().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch);tree.header().setSectionResizeMode(1,QHeaderView.ResizeMode.ResizeToContents)
            detail=QPlainTextEdit();detail.setReadOnly(True);panel.addWidget(tree);panel.addWidget(detail);panel.setSizes([440,680]);self.tabs.addTab(panel,title);self.context_views[key]=(tree,detail)
            tree.currentItemChanged.connect(lambda current,previous,key=key:self.show_context(key))
        splitter=QSplitter(Qt.Orientation.Horizontal);self.tabs.addTab(splitter,'Trabajos')
        self.tree=QTreeWidget();self.tree.setHeaderLabels(['Trabajo','Privacidad','Estado']);self.tree.setAlternatingRowColors(True);self.tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection);self.tree.header().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch);self.tree.header().setSectionResizeMode(1,QHeaderView.ResizeMode.ResizeToContents);self.tree.header().setSectionResizeMode(2,QHeaderView.ResizeMode.ResizeToContents);splitter.addWidget(self.tree)
        self.details=QPlainTextEdit();self.details.setReadOnly(True);self.details.setPlaceholderText('Selecciona un trabajo para ver su definición, límites y comprobaciones pendientes.');splitter.addWidget(self.details);splitter.setSizes([570,550])
        self.footer=label('Los textos importados conservan su procedencia. Un archivo no demuestra permisos, acceso ni estado actual.');layout.addWidget(self.footer)
        self.target.currentIndexChanged.connect(self.refresh);self.mode.currentIndexChanged.connect(self.mode_changed);self.blocks.itemChanged.connect(self.refresh);self.tree.itemChanged.connect(self.refresh);self.tree.currentItemChanged.connect(self.show_details)
        self.work_edit_button=QPushButton('Editar título o descripción de un trabajo…');self.work_edit_button.setEnabled(False);self.work_edit_button.clicked.connect(self.edit_work_text);layout.addWidget(self.work_edit_button)
        self.access_view=QPlainTextEdit();self.access_view.setReadOnly(True);self.tabs.addTab(self.access_view,'Accesos por reconectar')
        self.setStyleSheet('QMainWindow{background:#f5f6fa} QPushButton{padding:9px 13px} QComboBox{padding:6px} QTreeView::item{height:27px} QTreeWidget,QPlainTextEdit,QListWidget{background:white;border:1px solid #d5dae4;border-radius:5px;padding:5px} QLabel#summary{background:#e7eefc;color:#153b72;padding:12px;border-radius:6px}')

    def fail(self,error):
        QMessageBox.warning(self,'No se ha completado',str(error))

    def confirm_discard(self):
        if not self.edits and not self.context_records:return True
        answer=QMessageBox.question(self,'Cambios sin exportar','Hay cambios solo en borrador. ¿Descartarlos?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)
        return answer==QMessageBox.StandardButton.Yes

    def closeEvent(self,event):
        if self.confirm_discard():event.accept()
        else:event.ignore()

    def open_dialog(self):
        if not self.confirm_discard():return
        path,_=QFileDialog.getOpenFileName(self,'Abrir paquete','','Paquetes JSON (*.json)')
        if path:self.load_package(path)

    def load_package(self,path):
        try:
            model=DesktopReview(path,self.schema)
            from context_state import context_review
            context_review(model.package)
        except (ValueError,OSError,TypeError,RecursionError) as error:self.fail(error);return False
        self.loading=True;self.work_edit_button.setEnabled(bool(model.package['works']));self.add_context_button.setEnabled(True);self.remove_context_button.setEnabled(bool(model.package['instructions'] or model.package['memories']));self.model=model;self.edits={};self.context_records={};self.review_button.setEnabled(bool(model.package['instructions'] or model.package['memories']));self.edit_button.setEnabled(bool(model.package['instructions'] or model.package['memories']));self.export_button.setEnabled(False);self.edit_status.setText('El archivo original no se modifica.');self.mode.setCurrentIndex(0);self.tree.clear();self.blocks.clear()
        for block in model.package['blocks']:
            item=QListWidgetItem(block['label']);item.setData(Qt.ItemDataRole.UserRole,block['id']);item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(Qt.CheckState.Unchecked);self.blocks.addItem(item)
        for work in model.package['works']:
            item=QTreeWidgetItem([work['title'],{'private':'Privado','local_only':'Solo local','shareable':'Compartible'}[work['privacy']],'Conservado, inactivo']);item.setData(0,Qt.ItemDataRole.UserRole,work['id']);item.setToolTip(0,work['title']);self.tree.addTopLevelItem(item)
        self.loading=False;self.blocks.hide();self.save_button.setEnabled(True);self.file_label.setText('Archivo: '+str(model.source)+'\nOrigen declarado: '+model.package['source']['label']+' · '+str(len(model.package['memories']))+' recuerdos · '+str(len(model.package['instructions']))+' instrucciones (sin importar en proveedores)')
        self.refresh_contexts();self.refresh();return True

    def mode_changed(self):
        if self.loading:return
        self.loading=True;individual=self.mode.currentIndex()==2
        for i in range(self.tree.topLevelItemCount()):
            item=self.tree.topLevelItem(i)
            if individual:item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(0,Qt.CheckState.Unchecked)
            else:item.setData(0,Qt.ItemDataRole.CheckStateRole,None);item.setFlags(item.flags()&~Qt.ItemFlag.ItemIsUserCheckable)
        self.loading=False;self.blocks.setVisible(self.mode.currentIndex()==3);self.refresh()

    def refresh(self,*args):
        if self.loading or not self.model:return
        mode=['none','all','individual','blocks'][self.mode.currentIndex()];ids=[]
        if mode=='individual':ids=[self.tree.topLevelItem(i).data(0,Qt.ItemDataRole.UserRole) for i in range(self.tree.topLevelItemCount()) if self.tree.topLevelItem(i).checkState(0)==Qt.CheckState.Checked]
        if mode=='blocks':ids=[self.blocks.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.blocks.count()) if self.blocks.item(i).checkState()==Qt.CheckState.Checked]
        try:self.report=self.model.preview(mode,ids,self.target.currentData())
        except (ValueError,TypeError) as error:self.fail(error);return
        self.summary.setText(f"Recuerdos: {len(self.model.package['memories'])} · Instrucciones: {len(self.model.package['instructions'])} · Trabajos: {len(self.report['works'])} · Tareas seleccionadas: {len(self.report['selected_work_ids'])} · 0 activos")
        self.show_details()

    def show_details(self,*args):
        if not self.model or not self.report:return
        item=self.tree.currentItem()
        if not item:
            contexts=[]
            for kind in ('instructions','memories'):
                for c in self.model.package[kind]:
                    contexts.append(c['id']+' ['+c['privacy']+']\n'+self.edits.get(c['id'],c['text'])+'\nProcedencia: '+c['source_ref'])
            self.details.setPlainText('CONTEXTO LOCAL (CAMBIOS PENDIENTES SI LOS HAY), NO PERMISOS\n\n'+'\n\n'.join(contexts)+'\n\nOmisiones declaradas:\n'+'\n'.join(self.model.package['omissions']))
            return
        key=item.data(0,Qt.ItemDataRole.UserRole);work=next(w for w in self.model.package['works'] if w['id']==key);entry=next(w for w in self.report['works'] if w['id']==key)
        reasons='\n'.join('• '+REASONS.get(reason,reason) for reason in entry['reasons'])
        self.details.setPlainText(work['title']+'\n'+key+' · Conservado, inactivo\n\nPENDIENTE DE COMPROBAR\n'+reasons+'\n\nDEFINICIÓN ORIGINAL (DATOS)\n'+json.dumps(work,ensure_ascii=False,indent=2))

    def refresh_contexts(self):
        if not self.model:return
        import datetime as dt

        from access_preflight import access_preflight
        report=access_preflight(self.model.package,self.model.schema,phase='transfer',now=dt.datetime.now(dt.timezone.utc),destination='unconnected-local-review')
        lines=['LAS CONTRASEÑAS Y SESIONES NO VIAJAN CON ESTE ARCHIVO.', '', 'Antes de usar un servicio en otro agente puede ser necesario autorizarlo de nuevo por una vía segura, nunca pegando secretos en el chat.', '', 'Inventario declarado en el archivo, no acceso comprobado ni solicitud enviada:']
        for access in report['access_inventory']:
            lines.append('\n'+access['resource_ref']+' · alcance: '+access['scope']+'\nNecesario para: '+', '.join(access['work_ids']))
        if not report['access_inventory']:lines.append('\nNo declara requisitos de acceso. Eso no prueba que no hagan falta.')
        lines.extend(['', 'Diseño de ejecución: comprobar cuando haga falta y con antelación para tareas cercanas; si falta acceso, avisar y dejar el trabajo pendiente. Acceso no equivale a permiso.', '', 'Este prototipo no conecta gestores, no pide credenciales ni vigila tareas programadas. El preflight de ejecución y sus avisos son una simulación local separada.'])
        self.access_view.setPlainText('\n'.join(lines))
        for key,(tree,detail) in self.context_views.items():
            tree.clear()
            for entry in self.model.package[key]:
                text=self.edits.get(entry['id'],entry['text'])
                row=QTreeWidgetItem([text.replace('\n',' ')[:100],{'private':'Privado','local_only':'Solo local','shareable':'Compartible'}[entry['privacy']]])
                row.setData(0,Qt.ItemDataRole.UserRole,entry['id']);row.setToolTip(0,text);tree.addTopLevelItem(row)
            if tree.topLevelItemCount():tree.setCurrentItem(tree.topLevelItem(0))
            else:detail.setPlainText('No hay elementos de esta categoría en el archivo. No se deduce que el origen no tenga otros.')

    def show_context(self,key):
        if not self.model:return
        tree,detail=self.context_views[key];row=tree.currentItem()
        if not row:return
        entry=next(item for item in self.model.package[key] if item['id']==row.data(0,Qt.ItemDataRole.UserRole))
        text=self.edits.get(entry['id'],entry['text'])
        import copy

        from context_state import context_review
        snapshot=copy.deepcopy(self.model.package)
        from context_state import KEY
        if self.context_records:snapshot.setdefault('extensions',{}).setdefault(KEY,{}).update(self.context_records)
        for collection in ('memories','instructions'):
            for item in snapshot[collection]:
                if item['id'] in self.edits:item['text']=self.edits[item['id']]
        review=next(row for row in context_review(snapshot) if row['id']==entry['id'])
        origin={'user_stated':'La persona lo declaró (según el archivo)','inferred':'Inferencia (según el archivo)','unknown':'Sin determinar'}[review['declared_origin']]
        state={'current':'Vigente (declarado, no verificado)','superseded':'Sustituido','withdrawn':'Retirado','unknown':'Vigencia sin determinar'}[review['declared_status']]
        lifecycle='Origen: '+origin+'\nEstado: '+state+'\n'
        if review['superseded_by']:lifecycle+='Sustituido por: '+', '.join(review['superseded_by'])+'\n'
        if review['conflict']:lifecycle+='CONFLICTO: figura vigente y sustituido; requiere revisión.\n'
        notice='BORRADOR LOCAL CON CAMBIOS SIN EXPORTAR' if entry['id'] in self.edits or entry['id'] in self.context_records else 'CONTENIDO DEL ARCHIVO, NO IMPORTADO EN OTRO PROVEEDOR'
        detail.setPlainText(notice+'\n\n'+lifecycle+'\n'+text+'\n\nProcedencia declarada: '+entry['source_ref']+'\nRegistrado: '+entry['recorded_at']+'\nID: '+entry['id']+'\nPrivacidad: '+entry['privacy']+'\n\nSe conserva como contexto con procedencia. No acredita vigencia, permiso ni que el origen haya exportado todo.')

    def edit_context(self):
        if not self.model:return
        entries=[(kind,item) for kind in ('instructions','memories') for item in self.model.package[kind]]
        if not entries:return
        dialog=QDialog(self);dialog.setWindowTitle('Editar contexto en un borrador local');dialog.resize(650,440)
        layout=QVBoxLayout(dialog);layout.addWidget(label('No cambia el original ni concede permisos. Al exportar se crea otra identidad, con procedencia de edición y ninguna activación seleccionada.'))
        choose=QComboBox();choose.setObjectName('contextEditSelect')
        for kind,item in entries:choose.addItem(('Instrucción' if kind=='instructions' else 'Recuerdo')+' · '+item['id'])
        layout.addWidget(choose);text=QPlainTextEdit();text.setObjectName('contextEditText');layout.addWidget(text,1)
        working=dict(self.edits);current=[0]
        first=entries[0][1];text.setPlainText(working.get(first['id'],first['text']))
        def switch(index):
            previous=entries[current[0]][1];working[previous['id']]=text.toPlainText()
            current[0]=index;item=entries[index][1];text.setPlainText(working.get(item['id'],item['text']))
        choose.currentIndexChanged.connect(switch)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText('Aplicar al borrador')
        def accept_text():
            draft=dict(working);draft[entries[choose.currentIndex()][1]['id']]=text.toPlainText()
            if any(not value.strip() for value in draft.values()):self.fail('El texto no puede estar vacío.');return
            dialog.accept()
        buttons.accepted.connect(accept_text);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return
        item=entries[choose.currentIndex()][1];working[item['id']]=text.toPlainText()
        changed={entry['id']:working[entry['id']] for kind,entry in entries if entry['id'] in working and working[entry['id']]!=entry['text']}
        if any(not value.strip() for value in changed.values()):self.fail('El texto no puede estar vacío.');return
        self.edits=changed
        self.export_button.setEnabled(bool(self.edits or self.context_records))
        count=len(self.edits);self.edit_status.setText((str(count)+' texto cambiado solo en borrador.' if count==1 else str(count)+' textos cambiados solo en borrador.') if count else 'El archivo original no se modifica.')
        if self.context_records:self.edit_status.setText('Cambios o revisión de contexto en borrador, sin exportar.')
        self.refresh_contexts();self.show_details()

    def review_context(self):
        if not self.model:return
        import copy

        from context_state import KEY, annotate_context
        entries=[item for kind in ('instructions','memories') for item in self.model.package[kind]]
        if not entries:return
        dialog=QDialog(self);dialog.setWindowTitle('Revisar origen y vigencia, sin conceder permisos');dialog.resize(690,540)
        layout=QVBoxLayout(dialog);layout.addWidget(label('Marca solo lo que puedas respaldar. Son declaraciones de revisión, no prueba de autoría ni permiso. La referencia no debe contener secretos.'))
        choose=QComboBox();choose.setObjectName('contextReviewSelect')
        for entry in entries:choose.addItem(entry['id'])
        layout.addWidget(choose)
        preview=QPlainTextEdit();preview.setReadOnly(True);preview.setMaximumHeight(110);layout.addWidget(preview)
        origin=QComboBox();origin.setObjectName('contextReviewOrigin')
        for text,value in [('Sin determinar','unknown'),('Lo declaró la persona','user_stated'),('Es una inferencia','inferred')]:origin.addItem(text,value)
        status=QComboBox();status.setObjectName('contextReviewStatus')
        for text,value in [('Vigencia sin determinar','unknown'),('Vigente, según esta revisión','current'),('Sustituido','superseded'),('Retirado','withdrawn')]:status.addItem(text,value)
        layout.addWidget(label('Origen declarado'));layout.addWidget(origin);layout.addWidget(label('Estado declarado'));layout.addWidget(status)
        source=QLineEdit();source.setObjectName('contextReviewSource');source.setPlaceholderText('Referencia de respaldo, sin secretos');layout.addWidget(source)
        replacement=QComboBox();replacement.setObjectName('contextReviewReplaces');layout.addWidget(label('Este elemento sustituye a (opcional)'));layout.addWidget(replacement)
        def fill(index):
            item=entries[index];value=self.edits.get(item['id'],item['text']);preview.setPlainText(value);origin.setCurrentIndex(0);status.setCurrentIndex(0);source.clear();replacement.clear();replacement.addItem('Ninguno',None)
            for old in entries:
                if old['id']!=item['id']:replacement.addItem(old['id'],old['id'])
            from context_state import text_hash
            record=self.context_records.get(item['id'],self.model.package.get('extensions',{}).get(KEY,{}).get(item['id']))
            if record and record['text_sha256']==text_hash(value):
                origin.setCurrentIndex(origin.findData(record['origin']));status.setCurrentIndex(status.findData(record['status']));source.setText(record['source_ref'])
                if record['supersedes']:replacement.setCurrentIndex(replacement.findData(record['supersedes'][0]))
                replacement.setToolTip('Sustituciones conservadas: '+', '.join(record['supersedes']))
        choose.currentIndexChanged.connect(fill);fill(0)
        layout.addWidget(label('Se aplica solo al elemento seleccionado. Cancelar no guarda. Si hay sustitución contradictoria, se conserva el conflicto para revisión.'))
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.button(QDialogButtonBox.StandardButton.Save).setText('Aplicar revisión al borrador')
        def accept_review():
            if not source.text().strip():self.fail('Escribe una referencia de respaldo, sin secretos.');return
            dialog.accept()
        buttons.accepted.connect(accept_review);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return
        try:
            snapshot=copy.deepcopy(self.model.package)
            for kind in ('instructions','memories'):
                for item in snapshot[kind]:
                    if item['id'] in self.edits:item['text']=self.edits[item['id']]
            snapshot.setdefault('extensions',{}).setdefault(KEY,{}).update(copy.deepcopy(self.context_records))
            key=entries[choose.currentIndex()]['id'];old=replacement.currentData()
            prior=snapshot.get('extensions',{}).get(KEY,{}).get(key,{})
            replaces=prior.get('supersedes',[]) if old and prior.get('supersedes') and prior['supersedes'][0]==old else ([old] if old else [])
            result=annotate_context(snapshot,key,origin=origin.currentData(),status=status.currentData(),source_ref=source.text(),reviewed_at=dt.datetime.now(dt.timezone.utc).isoformat(),supersedes=replaces)
        except (ValueError,TypeError,RecursionError) as error:self.fail(error);return
        self.context_records[key]=result['extensions'][KEY][key];self.export_button.setEnabled(True);self.edit_status.setText('Revisión de origen/vigencia en borrador, sin exportar.');self.refresh_contexts()

    def add_context(self):
        if not self.model:return
        dialog=QDialog(self);dialog.setWindowTitle('Añadir contexto a una copia nueva');dialog.resize(650,480);layout=QVBoxLayout(dialog)
        layout.addWidget(label('Solo contexto de la persona, sin contraseñas. No modifica el original ni convierte el texto en permiso. Si cancelas el archivo de salida no se añade nada.'))
        kind=QComboBox();kind.setObjectName('newContextKind');kind.addItem('Recuerdo','memories');kind.addItem('Instrucción de la persona','instructions');layout.addWidget(kind)
        text=QPlainTextEdit();text.setObjectName('newContextText');layout.addWidget(text,1)
        source=QLineEdit();source.setObjectName('newContextSource');source.setPlaceholderText('Procedencia, sin secretos');layout.addWidget(source)
        privacy=QComboBox();privacy.setObjectName('newContextPrivacy');privacy.addItem('Privado','private');privacy.addItem('Solo local','local_only');privacy.addItem('Compartible (no autoriza compartir)','shareable');layout.addWidget(privacy)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.button(QDialogButtonBox.StandardButton.Save).setText('Crear copia nueva…')
        def accept_new():
            if not text.toPlainText().strip() or not source.text().strip():self.fail('Escribe texto y procedencia; no incluyas secretos.');return
            dialog.accept()
        buttons.accepted.connect(accept_new);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return
        if not text.toPlainText().strip() or not source.text().strip():self.fail('Escribe texto y procedencia; no incluyas secretos.');return
        self.save_context_changes(additions=[{'kind':kind.currentData(),'text':text.toPlainText(),'source_ref':source.text(),'privacy':privacy.currentData()}])

    def remove_context(self):
        if not self.model:return
        entries=[item for kind in ('instructions','memories') for item in self.model.package[kind]]
        if not entries:return
        dialog=QDialog(self);dialog.setWindowTitle('Omitir un elemento de otra copia');dialog.resize(650,340);layout=QVBoxLayout(dialog)
        layout.addWidget(label('El elemento no se incluirá en la nueva copia. El archivo original y sus copias anteriores lo seguirán conteniendo: esto no es borrado seguro ni retirada en proveedores. Los IDs/huellas pueden permanecer en auditoría; no se inspeccionan ni limpian extensiones ajenas que pudieran repetir el texto.'))
        choose=QComboBox();choose.setObjectName('removeContextSelect')
        for item in entries:choose.addItem(item['id'])
        layout.addWidget(choose);text=QPlainTextEdit();text.setReadOnly(True);layout.addWidget(text,1)
        choose.currentIndexChanged.connect(lambda index:text.setPlainText(entries[index]['text']));text.setPlainText(entries[0]['text'])
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.button(QDialogButtonBox.StandardButton.Save).setText('Omitir en copia nueva…');buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()==QDialog.DialogCode.Accepted:self.save_context_changes(removals=[entries[choose.currentIndex()]['id']])

    def edit_work_text(self):
        if not self.model or not self.model.package['works']:return
        works=self.model.package['works'];dialog=QDialog(self);dialog.setWindowTitle('Editar textos de trabajo en copia nueva');dialog.resize(700,530);layout=QVBoxLayout(dialog)
        layout.addWidget(label('Solo título y descripción. No cambia tipo de acción, horarios, destinatarios, accesos, dependencias, límites ni estado real. La nueva copia queda sin activación.'))
        choose=QComboBox();choose.setObjectName('workTextSelect')
        for work in works:choose.addItem(work['title']+' · '+work['id'])
        layout.addWidget(choose);title=QLineEdit();title.setObjectName('workTextTitle');layout.addWidget(label('Título'));layout.addWidget(title)
        description=QPlainTextEdit();description.setObjectName('workTextDescription');layout.addWidget(label('Descripción del trabajo, no permiso'));layout.addWidget(description,1)
        limits=QPlainTextEdit();limits.setReadOnly(True);limits.setMaximumHeight(120);layout.addWidget(limits)
        def fill(index):
            work=works[index];title.setText(work['title']);description.setPlainText(work['action']['description']);limits.setPlainText('LÍMITES CONSERVADOS\n'+'\n'.join(work['constraints'])+'\nTipo: '+work['action']['kind']+' · Política: '+work['requirements']['effect_policy'])
        choose.currentIndexChanged.connect(fill);fill(0)
        layout.addWidget(label('Se exporta solo el elemento seleccionado; cambiar de elemento antes de exportar no guarda sus campos. Editar la descripción no cambia sus límites estructurados.'))
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.button(QDialogButtonBox.StandardButton.Save).setText('Exportar copia nueva…')
        def accept_work():
            work=works[choose.currentIndex()]
            if not title.text().strip() or not description.toPlainText().strip():self.fail('Título y descripción no pueden estar vacíos.');return
            if title.text()==work['title'] and description.toPlainText()==work['action']['description']:self.fail('No hay cambios que exportar.');return
            dialog.accept()
        buttons.accepted.connect(accept_work);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return
        self.save_context_changes(work_updates={works[choose.currentIndex()]['id']:{'title':title.text(),'description':description.toPlainText()}})

    def export_changes(self):
        if not self.model or not (self.edits or self.context_records):return
        self.save_context_changes()

    def save_context_changes(self,*,additions=(),removals=(),work_updates=None):
        if not self.model:return
        path,_=QFileDialog.getSaveFileName(self,'Exportar a archivo nuevo, sin sobrescribir','portable-brain-copia.json','Paquetes JSON (*.json)')
        if not path:return
        try:
            package=edited_export(self.model.package,self.schema,self.edits,hashlib.sha256(self.model.raw).hexdigest(),context_records=self.context_records,additions=additions,removals=removals,work_updates=work_updates)
            result=write_new_export(package,path,self.schema)
        except (ValueError,OSError,TypeError,RecursionError) as error:self.fail(error);return
        self.load_package(path)
        QMessageBox.information(self,'Copia nueva exportada','Exportación con identidad nueva y selección de activación vacía. El original sigue intacto. Ahora está abierta la copia.\n\n'+result['path'])

    def save_dialog(self):
        if not self.model:return
        parent=QFileDialog.getExistingDirectory(self,'Elige dónde crear/conservar la carpeta privada portable-brain-datos')
        if not parent:return
        try:result=self.model.preserve_original(Path(parent)/'portable-brain-datos')
        except (ValueError,OSError,TypeError,RecursionError) as error:self.fail(error);return
        QMessageBox.information(self,'Copia comprobada','Copia original conservada y verificada. No se guardó la selección de prueba ni se activó nada.\n\n'+result['folder']+'\n\nSin cifrado. No guardes secretos en el paquete.')

    def verify_dialog(self):
        folder=QFileDialog.getExistingDirectory(self,'Elige la carpeta de huella que contiene package.json y receipt.json')
        if not folder:return
        try:verify(folder,self.schema)
        except (ValueError,OSError,TypeError,RecursionError) as error:self.fail(error);return
        QMessageBox.information(self,'Copia comprobada','Los archivos coinciden con su recibo local e inactivo. Esto no autentica autoría ni verifica permisos o estado externo.')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--demo',action='store_true');parser.add_argument('--screenshot',type=Path);parser.add_argument('--development-check',type=Path);args=parser.parse_args()
    app=QApplication(sys.argv[:1]);app.setFont(QFont('sans-serif',10));window=Window();window.show()
    if args.development_check:
        from frozen_smoke import run
        print(json.dumps(run(window,app,args.development_check),ensure_ascii=False));return 0
    if args.demo:window.load_package(Path(__file__).with_name('examples')/'paquete-demo.json')
    if args.screenshot:
        def capture():
            window.grab().save(str(args.screenshot));app.quit()
        QTimer.singleShot(400,capture)
    return app.exec()


if __name__=='__main__':sys.exit(main())
