"""Fictional scenarios only, no accounts or secrets."""
import copy
import datetime as dt
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from access_preflight import access_preflight
from validate import Invalid

ROOT=Path(__file__).parent
class AccessPreflightTests(unittest.TestCase):
    def setUp(self):
        self.package=json.loads((ROOT/'examples/paquete-demo.json').read_text());self.schema=json.loads((ROOT/'portable-brain.schema.json').read_text());self.now=dt.datetime(2026,11,16,7,0,tzinfo=dt.timezone.utc)
    def run_check(self,**kw):
        args=dict(phase='immediate',now=self.now,destination='fictional-target',selected_ids=['work-1']);args.update(kw);return access_preflight(self.package,self.schema,**args)
    def evidence(self,**kw):
        item=dict(destination='fictional-target',status='verified',checked_at=self.now.isoformat(),expires_at=(self.now+dt.timedelta(hours=2)).isoformat());item.update(kw);return {'fictional-target|demo-resource-1|read':item}
    def test_transfer_inventory_does_not_prompt_all(self):
        r=self.run_check(phase='transfer');self.assertGreater(len(r['access_inventory']),0);self.assertEqual(r['request_intents'],[])
    def test_transfer_notice(self):self.assertIn('no viajan',self.run_check(phase='transfer')['notice'])
    def test_missing_immediate_held(self):
        r=self.run_check();self.assertEqual(r['works'][0]['state'],'held_for_access');self.assertEqual(len(r['request_intents']),1);self.assertEqual(r['request_intents'][0]['channel'],'secure_setup_not_chat')
    def test_no_selection_means_no_runtime_request(self):self.assertEqual(self.run_check(selected_ids=[])['request_intents'],[])
    def test_package_all_is_not_runtime_permission(self):
        self.package['activation_request']['mode']='all';self.assertEqual(self.run_check(selected_ids=[])['works'],[])
    def test_verified_access_not_execution_permission(self):
        r=self.run_check(evidence=self.evidence());self.assertEqual(r['works'][0]['state'],'access_check_passed_only');self.assertFalse(r['works'][0]['execution_allowed']);self.assertFalse(r['actual_active'])
    def test_wrong_destination_not_trusted(self):self.assertEqual(len(self.run_check(evidence=self.evidence(destination='other'))['request_intents']),1)
    def test_revoked_access_held(self):self.assertEqual(self.run_check(evidence=self.evidence(status='revoked'))['works'][0]['missing'][0]['reason'],'revoked')
    def test_denied_not_success(self):self.assertEqual(self.run_check(evidence=self.evidence(status='denied'))['works'][0]['state'],'held_for_access')
    def test_unsupported_no_password_request_loop(self):
        r=self.run_check(evidence=self.evidence(status='unsupported'));self.assertEqual(r['request_intents'],[]);self.assertEqual(r['works'][0]['missing'][0]['reason'],'unsupported')
    def test_expired_access_not_reused(self):self.assertEqual(len(self.run_check(evidence=self.evidence(expires_at=self.now.isoformat()))['request_intents']),1)
    def test_stale_check_not_trusted(self):self.assertEqual(len(self.run_check(evidence=self.evidence(checked_at=(self.now-dt.timedelta(minutes=16)).isoformat()))['request_intents']),1)
    def test_future_check_rejected(self):self.assertEqual(len(self.run_check(evidence=self.evidence(checked_at=(self.now+dt.timedelta(seconds=1)).isoformat()))['request_intents']),1)
    def test_bad_evidence_safe_hold(self):self.assertEqual(len(self.run_check(evidence=self.evidence(checked_at='bad'))['request_intents']),1)
    def test_pending_request_deduplicated(self):
        a=self.run_check();b=self.run_check(request_ledger=a['request_ledger']);self.assertEqual(b['request_intents'],[]);self.assertEqual(b['works'][0]['state'],'held_for_access')
    def test_verified_clears_pending_and_later_revocation_requests_again(self):
        a=self.run_check();b=self.run_check(evidence=self.evidence(),request_ledger=a['request_ledger']);self.assertEqual(b['request_ledger'],{});c=self.run_check(evidence=self.evidence(status='revoked'),request_ledger=b['request_ledger']);self.assertEqual(len(c['request_intents']),1)
    def test_shared_service_one_request(self):
        self.package['works'][1]['requirements']['required_access']=copy.deepcopy(self.package['works'][0]['requirements']['required_access']);r=self.run_check(selected_ids=['work-1','work-2']);self.assertEqual(len(r['request_intents']),1);self.assertEqual(len(r['request_intents'][0]['work_ids']),2)
    def test_scope_is_separate(self):
        self.package['works'][1]['requirements']['required_access']=[{'resource_ref':'demo-resource-1','scope':'notify_self'}];self.assertEqual(len(self.run_check(selected_ids=['work-1','work-2'])['request_intents']),2)
    def test_upcoming_nearby_included(self):self.assertEqual(len(self.run_check(phase='upcoming')['request_intents']),1)
    def test_upcoming_outside_window_not_requested(self):self.assertEqual(self.run_check(phase='upcoming',now=self.now-dt.timedelta(hours=5))['request_intents'],[])
    def test_upcoming_manual_not_requested(self):self.assertEqual(self.run_check(phase='upcoming',selected_ids=['work-2'])['request_intents'],[])
    def test_at_exact_time_included(self):self.assertEqual(len(self.run_check(phase='upcoming',now=self.now+dt.timedelta(hours=1))['works']),1)
    def test_past_one_shot_no_backfill(self):
        self.package['works'][0]['trigger'].pop('rrule');self.assertEqual(self.run_check(phase='upcoming',now=self.now+dt.timedelta(hours=2))['works'],[])
    def test_upcoming_event_trigger_held_and_declared(self):
        self.package['works'][0]['trigger']={'kind':'event','source_ref':'fictional-source','event_type':'fictional.changed','condition':'Condición ficticia declarada.'}
        r=self.run_check(phase='upcoming',selected_ids=['work-1'])
        self.assertEqual([row['work_id'] for row in r['works']],['work-1'])
        self.assertEqual(r['works'][0]['state'],'held_for_access_unknown')
        self.assertIsNone(r['works'][0]['next_utc']);self.assertFalse(r['works'][0]['execution_allowed'])
        self.assertEqual(r['schedule_problems'],[{'work_id':'work-1','state':'not_time_based'}])
        self.assertEqual(r['request_intents'],[]);self.assertFalse(r['actual_active'])
    def test_upcoming_manual_trigger_held_not_dropped(self):
        self.assertEqual(self.run_check(phase='upcoming',selected_ids=['work-2'])['works'][0]['state'],'held_for_access_unknown')
    def test_boolean_freshness_rejected(self):
        with self.assertRaises(Invalid):self.run_check(freshness_minutes=True)
    def test_boolean_lead_hours_rejected(self):
        with self.assertRaises(Invalid):self.run_check(lead_hours=True)
    def test_no_requirements_does_not_prompt(self):
        self.package['works'][0]['requirements']['required_access']=[];self.assertEqual(self.run_check()['request_intents'],[])
    def test_unknown_selected_rejected(self):
        with self.assertRaises(Invalid):self.run_check(selected_ids=['unknown'])
    def test_naive_instant_rejected(self):
        with self.assertRaises(Invalid):self.run_check(now=dt.datetime(2026,11,16))
    def test_invalid_phase_rejected(self):
        with self.assertRaises(Invalid):self.run_check(phase='activate')
    def test_unbounded_lead_rejected(self):
        with self.assertRaises(Invalid):self.run_check(lead_hours=49)
    def test_inputs_not_mutated(self):
        before=copy.deepcopy(self.package);ledger={};self.run_check(request_ledger=ledger);self.assertEqual(ledger,{});self.assertEqual(self.package,before)
    def test_no_network_or_process(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            r=self.run_check();self.assertEqual(r['real_requests_sent'],0);self.assertEqual(r['external_effects'],0)
if __name__=='__main__':unittest.main()
