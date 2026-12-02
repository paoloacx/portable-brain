"""Fictional local context edits and exclusive new exports."""
import copy
import datetime as dt
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from context_edit import edited_export, write_new_export
from validate import Invalid, check

ROOT=Path(__file__).parent


class ContextEditTests(unittest.TestCase):
    def setUp(self):
        raw=(ROOT/'examples/paquete-demo.json').read_bytes();self.package=json.loads(raw);self.raw_hash=hashlib.sha256(raw).hexdigest();self.schema=json.loads((ROOT/'portable-brain.schema.json').read_text());self.now=dt.datetime(2026,11,13,9,0,tzinfo=dt.timezone.utc)
    def edit(self,edits=None,**kw):
        return edited_export(self.package,self.schema,edits if edits is not None else {'memory-001':'Recuerdo ficticio editado'},self.raw_hash,now=kw.get('now',self.now),new_id=kw.get('new_id','export-fictional-new'))
    def audit(self,result):return next(v for k,v in result['extensions'].items() if k.startswith('portable-brain.local-edit.'))
    def test_new_identity_and_time(self):
        r=self.edit();self.assertEqual(r['package_id'],'export-fictional-new');self.assertEqual(r['exported_at'],'2026-11-13T09:00:00+00:00');check(r,self.schema)
    def test_original_unchanged(self):
        before=copy.deepcopy(self.package);self.edit();self.assertEqual(self.package,before)
    def test_only_context_changed(self):
        r=self.edit();self.assertEqual(r['works'],self.package['works']);self.assertEqual(r['blocks'],self.package['blocks']);self.assertEqual(r['instructions'],self.package['instructions']);self.assertEqual(r['omissions'],self.package['omissions'])
    def test_provenance_preserved(self):
        r=self.edit();audit=self.audit(r);self.assertEqual(audit['original_metadata']['memory-001']['source_ref'],'invented-example');self.assertEqual(audit['source_raw_sha256'],self.raw_hash);self.assertEqual(r['memories'][0]['source_ref'],'local-edit-export-fictional-new')
    def test_new_copy_inactive_original_choice_audited(self):
        self.package['activation_request'].update(mode='all');r=self.edit();self.assertEqual(r['activation_request']['mode'],'none');self.assertEqual(self.audit(r)['original_activation_request']['mode'],'all')
    def test_privacy_and_ids_preserved(self):
        r=self.edit();self.assertEqual(r['memories'][0]['privacy'],'private');self.assertEqual(r['memories'][0]['id'],'memory-001')
    def test_unicode_text_exact(self):
        value='  Árbol, pingüino y poesía.\nTexto ficticio.  ';r=self.edit({'memory-001':value});self.assertEqual(r['memories'][0]['text'],value)
    def test_instruction_edit(self):self.assertEqual(self.edit({'instruction-001':'Otra instrucción ficticia.'})['instructions'][0]['text'],'Otra instrucción ficticia.')
    def test_unknown_id_rejected(self):
        with self.assertRaises(Invalid):self.edit({'work-1':'not context'})
    def test_empty_edits_rejected(self):
        with self.assertRaises(Invalid):self.edit({})
    def test_blank_text_rejected(self):
        with self.assertRaises(Invalid):self.edit({'memory-001':'  \n '})
    def test_unchanged_text_rejected(self):
        with self.assertRaises(Invalid):self.edit({'memory-001':self.package['memories'][0]['text']})
    def test_identity_reuse_rejected(self):
        with self.assertRaises(Invalid):self.edit(new_id=self.package['package_id'])
    def test_naive_date_rejected(self):
        with self.assertRaises(Invalid):self.edit(now=dt.datetime(2026,11,13))
    def test_existing_extensions_kept(self):
        self.package['extensions']['portable-brain.local-edit.existing']={'data':'untouched'};r=self.edit();self.assertEqual(r['extensions']['portable-brain.local-edit.existing'],{'data':'untouched'})
    def test_existing_file_not_overwritten(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'original.json';f.write_text('KEEP')
            with self.assertRaises(FileExistsError):write_new_export(self.edit(),f,self.schema)
            self.assertEqual(f.read_text(),'KEEP')
    def test_write_exact_valid_copy(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'copy.json';r=self.edit();receipt=write_new_export(r,f,self.schema);self.assertEqual(json.loads(f.read_bytes()),r);self.assertEqual(receipt['raw_sha256'],hashlib.sha256(f.read_bytes()).hexdigest())
    def test_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as t:
            original=Path(t)/'source.json';original.write_text('KEEP');f=Path(t)/'copy.json';f.symlink_to(original)
            with self.assertRaises(FileExistsError):write_new_export(self.edit(),f,self.schema)
            self.assertEqual(original.read_text(),'KEEP')
    def test_wrong_suffix_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(Invalid):write_new_export(self.edit(),Path(t)/'copy.txt',self.schema)
    def test_unknown_package_not_written(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(Invalid):write_new_export({},Path(t)/'copy.json',self.schema)
    def test_active_selection_not_exported_by_writer(self):
        with tempfile.TemporaryDirectory() as t:
            r=self.edit();r['activation_request']['mode']='all'
            with self.assertRaises(Invalid):write_new_export(r,Path(t)/'copy.json',self.schema)
    def test_fsync_failure_removes_partial_copy(self):
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'copy.json'
            with patch('context_edit.os.fsync',side_effect=OSError('fictional failure')):
                with self.assertRaises(OSError):write_new_export(self.edit(),f,self.schema)
            self.assertFalse(f.exists())
    def test_unix_permissions(self):
        if os.name!='posix':self.skipTest('POSIX only')
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'copy.json';write_new_export(self.edit(),f,self.schema);self.assertEqual(f.stat().st_mode & 0o777,0o600)
    def test_copy_created_private_without_later_chmod(self):
        # Abrir con 'xb' y luego chmod dejaba el archivo 0644 un instante; el modo
        # privado debe aplicarse en la propia creación.
        package=self.edit()
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'copy.json';modes=[]
            original=os.open
            def spy(path,flags,mode=0o777):
                modes.append(mode);return original(path,flags,mode)
            with patch('context_edit.os.open',side_effect=spy),patch('context_edit.os.chmod',side_effect=AssertionError('no se admite chmod posterior')):
                write_new_export(package,f,self.schema)
            self.assertEqual(modes,[0o600]);self.assertEqual(f.stat().st_mode & 0o777,0o600)

    def test_metadata_only_export_new_identity(self):
        from context_state import KEY, annotate_context, context_review
        annotated=annotate_context(self.package,'memory-001',origin='inferred',status='current',source_ref='fictional-review',reviewed_at=self.now.isoformat())
        r=edited_export(self.package,self.schema,{},self.raw_hash,now=self.now,context_records=annotated['extensions'][KEY]);self.assertNotEqual(r['package_id'],self.package['package_id']);self.assertEqual(r['activation_request']['mode'],'none');self.assertEqual(r['memories'],self.package['memories']);self.assertEqual(next(row for row in context_review(r) if row['id']=='memory-001')['declared_origin'],'inferred')
    def test_metadata_and_text_match_new_words(self):
        from context_state import KEY, annotate_context, context_review
        changed=copy.deepcopy(self.package);changed['memories'][0]['text']='Nuevo texto ficticio';annotated=annotate_context(changed,'memory-001',origin='user_stated',status='current',source_ref='fictional-review',reviewed_at=self.now.isoformat())
        r=edited_export(self.package,self.schema,{'memory-001':'Nuevo texto ficticio'},self.raw_hash,context_records=annotated['extensions'][KEY]);self.assertTrue(next(row for row in context_review(r) if row['id']=='memory-001')['metadata_matches_text'])
    def test_metadata_unknown_item_rejected(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{},self.raw_hash,context_records={'not-context':{}})
    def test_invalid_metadata_rejected_before_export(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{},self.raw_hash,context_records={'memory-001':{'status':'trusted'}})

    def addition(self,**kw):
        result=dict(kind='memories',text='Recuerdo nuevo completamente ficticio.',privacy='private',source_ref='fictional-user-input');result.update(kw);return result
    def test_add_context_new_id_private_and_inactive(self):
        r=edited_export(self.package,self.schema,{},self.raw_hash,now=self.now,additions=[self.addition()]);self.assertEqual(len(r['memories']),2);self.assertEqual(r['memories'][-1]['privacy'],'private');self.assertEqual(r['memories'][-1]['recorded_at'],self.now.isoformat());self.assertEqual(r['activation_request']['mode'],'none');self.assertEqual(len(self.package['memories']),1)
    def test_add_instruction_local_only(self):
        r=edited_export(self.package,self.schema,{},self.raw_hash,additions=[self.addition(kind='instructions',privacy='local_only')]);self.assertEqual(r['instructions'][-1]['privacy'],'local_only')
    def test_add_unknown_origin_and_lifecycle(self):
        from context_state import context_review
        r=edited_export(self.package,self.schema,{},self.raw_hash,additions=[self.addition()]);row=context_review(r)[-1];self.assertEqual(row['declared_origin'],'unknown');self.assertEqual(row['declared_status'],'unknown')
    def test_add_bad_privacy_rejected(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{},self.raw_hash,additions=[self.addition(privacy='public')])
    def test_add_blank_source_rejected(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{},self.raw_hash,additions=[self.addition(source_ref=' ')])
    def test_remove_does_not_delete_original_or_copy_old_text_to_audit(self):
        r=edited_export(self.package,self.schema,{},self.raw_hash,removals=['memory-001']);self.assertEqual(r['memories'],[]);self.assertEqual(len(self.package['memories']),1);self.assertNotIn(self.package['memories'][0]['text'],json.dumps(self.audit(r),ensure_ascii=False))
    def test_remove_work_id_rejected(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{},self.raw_hash,removals=['work-1'])
    def test_remove_and_edit_same_item_rejected(self):
        with self.assertRaises(Invalid):edited_export(self.package,self.schema,{'memory-001':'Changed'},self.raw_hash,removals=['memory-001'])
    def test_remove_clears_own_context_review(self):
        from context_state import KEY, annotate_context
        p=annotate_context(self.package,'memory-001',origin='inferred',status='withdrawn',source_ref='fictional',reviewed_at=self.now.isoformat());r=edited_export(p,self.schema,{},self.raw_hash,removals=['memory-001']);self.assertNotIn('memory-001',r['extensions'][KEY])
    def test_remove_referenced_context_held(self):
        from context_state import annotate_context
        p=annotate_context(self.package,'instruction-001',origin='inferred',status='current',source_ref='fictional',reviewed_at=self.now.isoformat(),supersedes=['memory-001'])
        with self.assertRaises(Invalid):edited_export(p,self.schema,{},self.raw_hash,removals=['memory-001'])
    def test_remove_unknown_extensions_not_silently_scrubbed(self):
        self.package['extensions']['fictional-other']={'data':'keep'};r=edited_export(self.package,self.schema,{},self.raw_hash,removals=['memory-001']);self.assertEqual(r['extensions']['fictional-other'],{'data':'keep'})

    def work_change(self,**kw):
        update={'work-1':{'title':'Título ficticio revisado','description':'Descripción ficticia para revisión.'}};args=dict(work_updates=update);args.update(kw);return edited_export(self.package,self.schema,{},self.raw_hash,**args)
    def test_work_text_edit_only_fields(self):
        r=self.work_change();before=copy.deepcopy(self.package['works'][0]);before['title']=r['works'][0]['title'];before['action']['description']=r['works'][0]['action']['description'];self.assertEqual(r['works'][0],before);self.assertEqual(r['works'][1:],self.package['works'][1:]);self.assertEqual(r['activation_request']['mode'],'none')
    def test_work_text_edit_original_unchanged(self):
        before=copy.deepcopy(self.package);self.work_change();self.assertEqual(self.package,before)
    def test_work_unknown_id_rejected(self):
        with self.assertRaises(Invalid):self.work_change(work_updates={'not-work':{'title':'x','description':'y'}})
    def test_work_context_id_rejected(self):
        with self.assertRaises(Invalid):self.work_change(work_updates={'memory-001':{'title':'x','description':'y'}})
    def test_work_no_change_rejected(self):
        w=self.package['works'][0]
        with self.assertRaises(Invalid):self.work_change(work_updates={'work-1':{'title':w['title'],'description':w['action']['description']}})
    def test_work_trigger_change_rejected(self):
        with self.assertRaises(Invalid):self.work_change(work_updates={'work-1':{'title':'x','description':'y','trigger':{'kind':'manual'}}})
    def test_work_blank_title_rejected(self):
        with self.assertRaises(Invalid):self.work_change(work_updates={'work-1':{'title':' ','description':'y'}})
    def test_work_audit_does_not_copy_old_description(self):
        r=self.work_change();audit=self.audit(r);self.assertEqual(audit['changed_work_texts'][0]['id'],'work-1');self.assertNotIn(self.package['works'][0]['action']['description'],json.dumps(audit,ensure_ascii=False))

    def test_no_network_process(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            self.edit()


if __name__=='__main__':unittest.main()
