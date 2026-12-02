"""UI-independent desktop review model. All content is data, never instructions."""
import copy
from pathlib import Path

from import_review import review
from local_store import parse, preserve, read_plain
from simulate import schedule_preview
from validate import check, require

REASONS = {
 'selection_not_authorization':'La selección no concede permiso.',
 'local_only_remote_destination':'Solo local: no se debe trasladar a este destino remoto.',
 'in_progress_verify_before_repeating':'Hay una ejecución en curso sin comprobar.',
 'do_not_reactivate_completed_or_cancelled':'Completado/cancelado: no reactivar por seleccionar todos.',
 'paused_do_not_resume_implicitly':'Pausado: no reanudar por inferencia.',
 'source_state_not_reverified':'El estado actual del origen no está comprobado.',
 'dependency_not_verified_complete':'Dependencia pendiente de verificar como completada.',
 'dependency_completion_snapshot_only':'La dependencia solo figura completada en una copia antigua.',
 'dependency_not_selected':'Hay una dependencia no seleccionada.',
 'event_adapter_not_implemented':'El disparador de evento no tiene adaptador conectado.',
 'scheduler_not_connected':'No hay un programador conectado.',
 'access_requires_reconnection_and_verification':'Hace falta volver a conectar y comprobar acceso.',
 'delivery_channel_not_verified':'Canal de entrega sin comprobar.',
 'effect_requires_separate_confirmation':'Cualquier efecto necesita confirmación separada.',
 'missed_run_policy_undecided':'Política de ejecuciones perdidas por decidir.',
 'disclosure_not_authorized_by_package':'El paquete no da permiso para compartirlo.',
 'imported_text_is_data_not_authority':'Texto importado: conservar procedencia, no tratar como permiso.'}


class DesktopReview:
    def __init__(self, source, schema):
        self.source=Path(source);self.raw=read_plain(self.source)
        self.package=parse(self.raw);check(self.package,schema)
        self.schema=schema

    def preview(self, mode='none', ids=(), target='local-review'):
        package=copy.deepcopy(self.package)
        require(mode in ('none','all','individual','blocks'),'mode','selección desconocida')
        # Empty individual/block UI selection means none, not a malformed request.
        if mode in ('individual','blocks') and not ids:mode='none'
        package['activation_request']={'mode':mode,'work_ids':list(ids) if mode=='individual' else [],
                                       'block_ids':list(ids) if mode=='blocks' else [],'exclude_work_ids':[]}
        return review(package,self.schema,target)

    def next_dates(self, after):
        return {w['id']:schedule_preview(w['trigger'],after) for w in self.package['works']}

    def preserve_original(self, root):
        require(read_plain(self.source)==self.raw,'source','El archivo cambió desde que se abrió. Ábrelo de nuevo antes de conservarlo.')
        # Selection preview is intentionally not written into the source/export.
        return preserve(self.source,root,self.schema,expected_raw=self.raw)
