"""UI-independent desktop model tests; no Qt dependency."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from desktop_model import REASONS, DesktopReview
from local_store import verify
from validate import Invalid, instant

ROOT=Path(__file__).parent


class DesktopModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.source=self.root/'demo.json';self.source.write_bytes((ROOT/'examples/paquete-demo.json').read_bytes())
        self.schema=json.loads((ROOT/'portable-brain.schema.json').read_text());self.model=DesktopReview(self.source,self.schema)
    def test_default_none(self):self.assertEqual(self.model.preview()['selected_work_ids'],[])
    def test_all(self):self.assertEqual(len(self.model.preview('all')['selected_work_ids']),9)
    def test_individual(self):self.assertEqual(self.model.preview('individual',['work-2'])['selected_work_ids'],['work-2'])
    def test_blocks_exact(self):self.assertEqual(self.model.preview('blocks',['block-team','block-personal'])['selected_work_ids'],['work-1','work-6','work-7','work-8'])
    def test_empty_choice_safe_none(self):
        for mode in ['individual','blocks']:self.assertEqual(self.model.preview(mode)['selected_work_ids'],[])
    def test_unknown_choice_rejected(self):
        with self.assertRaises(Invalid):self.model.preview('unknown')
    def test_remote_local_only_visible(self):
        r=self.model.preview('all',target='chatgpt-file-review');w=next(w for w in r['works'] if w['id']=='work-6');self.assertIn('local_only_remote_destination',w['reasons'])
    def test_no_mutation(self):
        before=copy.deepcopy(self.model.package);raw=self.source.read_bytes();self.model.preview('all');self.assertEqual(self.model.package,before);self.assertEqual(self.source.read_bytes(),raw)
    def test_preserve_original_not_preview_selection(self):
        self.model.preview('all');r=self.model.preserve_original(self.root/'store');saved=json.loads((Path(r['folder'])/'package.json').read_text());self.assertEqual(saved['activation_request']['mode'],'none');verify(r['folder'],self.schema)
    def test_changed_source_refused(self):
        self.source.write_bytes(self.source.read_bytes()+b' ')
        with self.assertRaises(Invalid):self.model.preserve_original(self.root/'store')
        self.assertFalse((self.root/'store').exists())
    def test_changed_between_precheck_and_preserve_refused(self):
        original=self.source.read_bytes()
        with patch('desktop_model.read_plain',return_value=original):
            self.source.write_bytes(original+b' ')
            with self.assertRaises(Invalid):self.model.preserve_original(self.root/'store')
        self.assertFalse((self.root/'store').exists())
    def test_all_report_reasons_have_spanish_labels(self):
        for profile in ['local-review','claude-file-review','chatgpt-file-review']:
            for item in self.model.preview('all',target=profile)['works']:
                for reason in item['reasons']:self.assertIn(reason,REASONS)
    def test_schedule_available(self):self.assertEqual(self.model.next_dates(instant('2026-11-13T08:00:00Z'))['work-1']['next_utc'],'2026-11-16T08:00:00+00:00')
    def test_no_network_process(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            self.model.preview('all');self.model.preserve_original(self.root/'store')
    def test_malformed_file_rejected(self):
        self.source.write_text('{}')
        with self.assertRaises(Invalid):DesktopReview(self.source,self.schema)


if __name__=='__main__':unittest.main()
