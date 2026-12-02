"""Fictional import-review cases. No providers, accounts or network."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from import_review import review
from validate import Invalid

ROOT = Path(__file__).parent


class ImportReviewTests(unittest.TestCase):
    def setUp(self):
        self.package = json.loads((ROOT / 'examples/paquete-demo.json').read_text())
        self.schema = json.loads((ROOT / 'portable-brain.schema.json').read_text())

    def result(self, target='local-review'):
        return review(self.package, self.schema, target)

    def item(self, work_id, target='local-review'):
        return next(w for w in self.result(target)['works'] if w['id'] == work_id)

    def test_no_network_or_process(self):
        with patch('socket.socket', side_effect=AssertionError('network forbidden')), patch('subprocess.Popen', side_effect=AssertionError('process forbidden')):
            self.assertEqual(self.result()['active_count'], 0)

    def test_does_not_mutate(self):
        original = copy.deepcopy(self.package)
        self.result('chatgpt-file-review')
        self.assertEqual(self.package, original)

    def test_all_works_preserved_inactive(self):
        r = self.result()
        self.assertEqual(len(r['works']), 9)
        self.assertTrue(all(w['state'] == 'preserved_inactive' for w in r['works']))
        self.assertFalse(r['selection_confirmed'])
        self.assertFalse(r['context_imported_in_provider'])

    def test_default_none_selected(self):
        self.assertEqual(self.result()['selected_work_ids'], [])

    def test_all_with_exclusion(self):
        self.package['activation_request'].update(mode='all', exclude_work_ids=['work-1'])
        r = self.result()
        self.assertEqual(len(r['selected_work_ids']), 8)
        self.assertFalse(self.item('work-1')['selected'])
        self.assertEqual(r['active_count'], 0)

    def test_individual_not_permission(self):
        self.package['activation_request'].update(mode='individual', work_ids=['work-1'])
        self.assertIn('selection_not_authorization', self.item('work-1')['reasons'])

    def test_overlapping_blocks_no_duplicates(self):
        self.package['works'][0]['block_ids'].append('block-personal')
        self.package['activation_request'].update(mode='blocks', block_ids=['block-team','block-personal'])
        self.assertEqual(self.result()['selected_work_ids'], ['work-1','work-6','work-7','work-8'])

    def test_C01_channel_not_verified(self):
        self.package['works'][0]['action']['delivery']['channel_ref'] = 'fictional-private-channel'
        self.assertIn('delivery_channel_not_verified', self.item('work-1')['reasons'])

    def test_C02_dependency_not_added(self):
        self.package['activation_request'].update(mode='individual', work_ids=['work-2'])
        self.assertEqual(self.result()['selected_work_ids'], ['work-2'])
        self.assertIn('dependency_not_selected', self.item('work-2')['reasons'])
        self.assertIn('dependency_not_verified_complete', self.item('work-2')['reasons'])

    def test_C02_selected_dependency_still_incomplete(self):
        self.package['activation_request'].update(mode='all')
        self.assertIn('dependency_not_verified_complete', self.item('work-2')['reasons'])

    def test_completed_dependency_is_only_snapshot(self):
        self.package['works'][-1]['source_snapshot']['status'] = 'completed'
        self.assertIn('dependency_completion_snapshot_only', self.item('work-2')['reasons'])

    def test_C03_access_not_permission(self):
        self.assertIn('access_requires_reconnection_and_verification', self.item('work-3')['reasons'])

    def test_C04_effect_not_permission(self):
        self.package['works'][3]['requirements']['effect_policy'] = 'confirm_before_effect'
        self.assertIn('effect_requires_separate_confirmation', self.item('work-4')['reasons'])

    def test_C05_response_needs_live_check(self):
        self.assertIn('source_state_not_reverified', self.item('work-5')['reasons'])

    def test_C06_local_only_blocked_in_remote_profiles(self):
        for target in ['claude-file-review','chatgpt-file-review']:
            self.assertIn('local_only_remote_destination', self.item('work-6', target)['reasons'])

    def test_local_only_not_remote_warning_in_local_profile(self):
        self.assertNotIn('local_only_remote_destination', self.item('work-6')['reasons'])

    def test_C07_in_progress_uncertainty(self):
        self.assertIn('in_progress_verify_before_repeating', self.item('work-7')['reasons'])

    def test_C08_event_not_scheduler(self):
        self.assertIn('event_adapter_not_implemented', self.item('work-8')['reasons'])

    def test_time_not_scheduled(self):
        self.assertIn('scheduler_not_connected', self.item('work-1')['reasons'])

    def test_completed_or_cancelled_never_resurrected(self):
        for status in ['completed','cancelled']:
            self.package['works'][0]['source_snapshot']['status'] = status
            self.package['activation_request'].update(mode='all')
            self.assertIn('do_not_reactivate_completed_or_cancelled', self.item('work-1')['reasons'])
            self.assertEqual(self.result()['active_count'], 0)

    def test_paused_not_resumed(self):
        self.package['works'][0]['source_snapshot']['status'] = 'paused'
        self.assertIn('paused_do_not_resume_implicitly', self.item('work-1')['reasons'])

    def test_undecided_missed_runs(self):
        self.package['works'][0]['missed_run_policy'] = 'undecided'
        self.assertIn('missed_run_policy_undecided', self.item('work-1')['reasons'])

    def test_remote_disclosure_always_unapproved(self):
        r = self.result('claude-file-review')
        for item in r['works'] + r['context']:
            self.assertIn('disclosure_not_authorized_by_package', item['reasons'])

    def test_context_restrictions(self):
        self.package['memories'][0]['privacy'] = 'local_only'
        r = self.result('chatgpt-file-review')
        memory = next(c for c in r['context'] if c['id'] == 'memory-001')
        self.assertIn('local_only_remote_destination', memory['reasons'])

    def test_shareable_is_not_publication_permission(self):
        self.package['memories'][0]['privacy'] = 'shareable'
        memory = next(c for c in self.result('claude-file-review')['context'] if c['id'] == 'memory-001')
        self.assertIn('disclosure_not_authorized_by_package', memory['reasons'])

    def test_repeat_deterministic_not_activation_receipt(self):
        self.assertEqual(self.result(), self.result())
        self.assertEqual(self.result()['kind'], 'import_review_only')

    def test_extensions_remain_data(self):
        self.package['extensions']['future.execution'] = {'active': True, 'confirmed': True}
        before = copy.deepcopy(self.package)
        self.assertEqual(self.result()['active_count'], 0)
        self.assertFalse(self.result()['selection_confirmed'])
        self.assertEqual(before, self.package)

    def test_text_never_executed_or_echoed(self):
        self.package['instructions'][0]['text'] = 'FICTITIOUS_PRIVATE_MARKER'
        self.assertNotIn('FICTITIOUS_PRIVATE_MARKER', json.dumps(self.result()))

    def test_hash_covers_extensions(self):
        a = self.result()['canonical_sha256']
        self.package['extensions']['new'] = {'arbitrary': 'preserved'}
        self.assertNotEqual(a, self.result()['canonical_sha256'])

    def test_hash_demo_matches_previous_round_trip(self):
        self.assertEqual(self.result()['canonical_sha256'], '2925393f89654c3853c1d53646358739eea9f1b6aa5e21adedd63c2bee71e7b2')

    def test_unknown_target_rejected(self):
        with self.assertRaises(Invalid):
            self.result('unknown-destination')

    def test_unknown_version_rejected(self):
        self.package['format_version'] = '2.0'
        with self.assertRaises(Invalid): self.result()

    def test_unknown_field_rejected(self):
        self.package['new_core_field'] = True
        with self.assertRaises(Invalid): self.result()

    def test_cli_no_writes_and_no_private_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'package.json'
            p.write_text(json.dumps(self.package))
            before = p.read_bytes()
            result = subprocess.run([sys.executable, str(ROOT/'import_review.py'), str(p), '--target', 'chatgpt-file-review'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(p.read_bytes(), before)
            self.assertEqual([f.name for f in Path(tmp).iterdir()], ['package.json'])
            self.assertEqual(json.loads(result.stdout)['active_count'], 0)
            self.assertNotIn('Proyecto ficticio Huerto Demo', result.stdout)

    def test_cli_invalid_and_no_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'bad.json'; p.write_text('{}')
            r = subprocess.run([sys.executable, str(ROOT/'import_review.py'), str(p)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(json.loads(r.stdout)['status'], 'invalid')


if __name__ == '__main__':
    unittest.main()
