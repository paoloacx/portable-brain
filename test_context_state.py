"""Context origin/state tests with invented preferences only."""
import copy
import json
import unittest
from pathlib import Path

from context_state import KEY, annotate_context, context_review, text_hash
from validate import Invalid

ROOT=Path(__file__).parent
class ContextStateTests(unittest.TestCase):
    def setUp(self):self.package=json.loads((ROOT/'examples/paquete-contexto-demo.json').read_text())
    def annotate(self,package=None,item_id='fictional-tone',**kw):
        args=dict(origin='user_stated',status='current',source_ref='fictional-source',reviewed_at='2026-11-13T08:00:00Z');args.update(kw);return annotate_context(package or self.package,item_id,**args)
    def row(self,p,item_id='fictional-tone'):return next(v for v in context_review(p) if v['id']==item_id)
    def test_legacy_unknown_not_current(self):
        r=self.row(self.package);self.assertEqual(r['declared_origin'],'unknown');self.assertEqual(r['declared_status'],'unknown');self.assertTrue(r['review_needed'])
    def test_explicit_declaration_stays_unverified(self):
        r=self.row(self.annotate());self.assertEqual(r['declared_origin'],'user_stated');self.assertFalse(r['source_authenticated']);self.assertFalse(r['permission_granted'])
    def test_inferred_not_promoted(self):self.assertEqual(self.row(self.annotate(origin='inferred'))['declared_origin'],'inferred')
    def test_withdrawn_preserved_not_applied(self):
        r=self.row(self.annotate(status='withdrawn'));self.assertEqual(r['declared_status'],'withdrawn');self.assertTrue(r['review_needed'])
    def test_date_alone_does_not_mark_current(self):self.assertEqual(self.row(self.package)['declared_status'],'unknown')
    def test_text_edit_invalidates_old_review(self):
        p=self.annotate();p['instructions'][0]['text']='Otra preferencia ficticia';r=self.row(p);self.assertEqual(r['declared_origin'],'unknown');self.assertEqual(r['declared_status'],'unknown');self.assertFalse(r['metadata_matches_text'])
    def test_conflicting_current_and_replacement_flagged(self):
        p=self.annotate();p=self.annotate(p,item_id='fictional-review',supersedes=['fictional-tone']);self.assertTrue(self.row(p)['conflict'])
    def test_superseded_history_kept(self):
        p=self.annotate(status='superseded');p=self.annotate(p,item_id='fictional-review',supersedes=['fictional-tone']);r=self.row(p);self.assertEqual(r['superseded_by'],['fictional-review']);self.assertFalse(r['conflict']);self.assertEqual(len(p['instructions']),2)
    def test_cycle_rejected(self):
        p=self.annotate(supersedes=['fictional-review'])
        with self.assertRaises(Invalid):self.annotate(p,item_id='fictional-review',supersedes=['fictional-tone'])
    def test_self_replacement_rejected(self):
        with self.assertRaises(Invalid):self.annotate(supersedes=['fictional-tone'])
    def test_unknown_replacement_rejected(self):
        with self.assertRaises(Invalid):self.annotate(supersedes=['absent'])
    def test_unknown_origin_rejected(self):
        with self.assertRaises(Invalid):self.annotate(origin='trusted')
    def test_unknown_state_rejected(self):
        with self.assertRaises(Invalid):self.annotate(status='active')
    def test_unknown_item_rejected(self):
        with self.assertRaises(Invalid):self.annotate(item_id='absent')
    def test_bad_date_rejected(self):
        with self.assertRaises(ValueError):self.annotate(reviewed_at='yesterday')
    def test_malformed_record_rejected(self):
        self.package['extensions'][KEY]={'fictional-tone':'bad'}
        with self.assertRaises(Invalid):context_review(self.package)
    def test_original_not_mutated(self):
        before=copy.deepcopy(self.package);self.annotate();self.assertEqual(before,self.package)
    def test_unknown_extensions_preserved(self):
        self.package['extensions']['other']={'keep':'yes'};self.assertEqual(self.annotate()['extensions']['other'],{'keep':'yes'})
    def test_long_supersedes_chain_without_recursion(self):
        # Una cadena válida de 1200 sustituciones agotaba la recursión de Python
        # aunque check() aceptase el paquete. La revisión debe ser iterativa.
        from validate import check
        package=json.loads((ROOT/'examples/paquete-contexto-demo.json').read_text())
        records=package.setdefault('extensions',{}).setdefault(KEY,{})
        for index in range(1200):
            item_id=f'fictional-chain-{index}';text=f'Preferencia ficticia encadenada {index}.'
            package['memories'].append({'id':item_id,'text':text,'privacy':'private','source_ref':'fictional-chain','recorded_at':'2026-11-13T08:00:00Z'})
            records[item_id]={'origin':'user_stated','status':'superseded','text_sha256':text_hash(text),'source_ref':'fictional-chain','reviewed_at':'2026-11-13T08:00:00Z',
                              'supersedes':[f'fictional-chain-{index-1}'] if index else []}
        self.assertEqual(check(package,json.loads((ROOT/'portable-brain.schema.json').read_text()))['status'],'valid_with_warnings')
        rows=context_review(package)
        self.assertEqual(len(rows),len(package['memories'])+len(package['instructions']))
        last=next(row for row in rows if row['id']=='fictional-chain-1199');self.assertEqual(last['declared_status'],'superseded')
        first=next(row for row in rows if row['id']=='fictional-chain-0');self.assertEqual(first['superseded_by'],['fictional-chain-1'])
if __name__=='__main__':unittest.main()
