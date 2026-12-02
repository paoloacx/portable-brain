"""Bounded fictional schedule/state tests; no execution of work."""
import copy
import datetime as dt
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from simulate import missed_preview, schedule_preview, simulate_gate
from validate import Invalid, instant

ROOT=Path(__file__).parent


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.package=json.loads((ROOT/'examples/paquete-demo.json').read_text())
        self.work=self.package['works'][0]
        self.trigger=self.work['trigger']
        self.ready=dict(selected=True,permission=True,access=True,capability=True,source_verified=True,dependencies_verified=True,source_state='pending',occurrence_id='fictional-run-1')

    def next(self,after):return schedule_preview(self.trigger,instant(after))

    def test_weekly_expected_utc(self):
        self.assertEqual(self.next('2026-11-13T08:00:00Z')['next_utc'],'2026-11-16T08:00:00+00:00')

    def test_equal_occurrence_strictly_next(self):
        self.assertEqual(self.next('2026-11-16T08:00:00Z')['next_utc'],'2026-11-23T08:00:00+00:00')

    def test_offset_same_instant(self):
        self.assertEqual(self.next('2026-11-13T09:00:00+01:00'),self.next('2026-11-13T08:00:00Z'))

    def test_daily(self):
        self.trigger['rrule']='FREQ=DAILY'
        self.assertEqual(self.next('2026-11-16T09:00:00Z')['next_utc'],'2026-11-17T08:00:00+00:00')

    def test_weekly_multiple_days(self):
        self.trigger['rrule']='FREQ=WEEKLY;BYDAY=MO,WE'
        self.assertEqual(self.next('2026-11-16T08:00:00Z')['next_utc'],'2026-11-18T08:00:00+00:00')

    def test_future_start_outside_horizon(self):
        self.trigger['dtstart']='2030-01-07T09:00:00'
        self.assertEqual(self.next('2026-11-13T08:00:00Z')['state'],'outside_preview_horizon')

    def test_one_shot_future(self):
        del self.trigger['rrule']
        self.assertEqual(self.next('2026-11-13T08:00:00Z')['next_utc'],'2026-11-16T08:00:00+00:00')

    def test_one_shot_past(self):
        del self.trigger['rrule']
        self.assertEqual(self.next('2026-11-16T08:00:00Z')['state'],'past_one_shot')

    def test_manual_and_event_not_time(self):
        for kind in ['manual','event']:
            self.assertEqual(schedule_preview({'kind':kind},instant('2026-11-13T08:00:00Z'))['state'],'not_time_based')

    def test_no_mutation(self):
        before=copy.deepcopy(self.package);self.next('2026-11-13T08:00:00Z');self.assertEqual(before,self.package)

    def test_future_spring_gap_requires_decision(self):
        self.trigger.update(dtstart='2026-03-28T02:30:00',rrule='FREQ=DAILY')
        r=self.next('2026-03-28T02:00:00Z')
        self.assertEqual(r['problem'],'nonexistent');self.assertIsNone(r['next_utc'])

    def test_future_autumn_fold_requires_decision(self):
        self.trigger.update(dtstart='2026-10-24T02:30:00',rrule='FREQ=DAILY')
        r=self.next('2026-10-24T02:00:00Z')
        self.assertEqual(r['problem'],'ambiguous');self.assertIsNone(r['next_utc'])

    def test_between_folds_not_silent_repeat(self):
        self.trigger.update(dtstart='2026-10-24T02:30:00',rrule='FREQ=DAILY')
        self.assertEqual(self.next('2026-10-25T01:00:00Z')['problem'],'ambiguous')

    def test_after_both_folds_next_day(self):
        self.trigger.update(dtstart='2026-10-24T02:30:00',rrule='FREQ=DAILY')
        self.assertEqual(self.next('2026-10-25T02:00:00Z')['next_utc'],'2026-10-26T01:30:00+00:00')

    def test_seasonal_normal_hour_preserves_local_time(self):
        self.trigger.update(dtstart='2026-03-23T09:00:00',rrule='FREQ=WEEKLY;BYDAY=MO')
        self.assertEqual(self.next('2026-03-23T09:00:00Z')['next_utc'],'2026-03-30T07:00:00+00:00')

    def test_invalid_start_gap_rejected(self):
        self.trigger.update(dtstart='2026-03-29T02:30:00',rrule='FREQ=DAILY')
        with self.assertRaises(Invalid):self.next('2026-03-28T09:00:00Z')

    def test_naive_after_rejected(self):
        with self.assertRaises(Invalid):schedule_preview(self.trigger,dt.datetime(2026,11,13))

    def test_horizon_bounds(self):
        for days in [0,371]:
            with self.assertRaises(Invalid):schedule_preview(self.trigger,instant('2026-11-13T08:00:00Z'),days)

    def test_C06_missed_skip_no_backfill(self):
        self.trigger['rrule']='FREQ=DAILY'
        r=missed_preview(self.trigger,instant('2026-11-16T08:00:00Z'),instant('2026-11-18T08:00:00Z'),'skip')
        self.assertEqual(r['missed_count'],2);self.assertEqual(r['retroactive_deliveries'],0)
        self.assertEqual(r['decision'],'skip_without_backfill')

    def test_missed_ask_and_undecided(self):
        for policy in ['ask','undecided']:
            r=missed_preview(self.trigger,instant('2026-11-13T08:00:00Z'),instant('2026-11-17T08:00:00Z'),policy)
            self.assertEqual(r['missed_count'],1);self.assertEqual(r['decision'],'ask_before_recovery')

    def test_future_dst_not_reported_as_missed(self):
        self.trigger.update(dtstart='2026-03-01T02:30:00',rrule='FREQ=DAILY')
        r=missed_preview(self.trigger,instant('2026-03-02T08:00:00Z'),instant('2026-03-03T08:00:00Z'),'skip')
        self.assertEqual(r['missed_count'],1);self.assertIsNone(r['timezone_problem'])

    def test_missed_window_stops_on_dst(self):
        self.trigger.update(dtstart='2026-03-28T02:30:00',rrule='FREQ=DAILY')
        r=missed_preview(self.trigger,instant('2026-03-28T08:00:00Z'),instant('2026-03-30T08:00:00Z'),'ask')
        self.assertEqual(r['timezone_problem']['problem'],'nonexistent')
        self.assertEqual(r['retroactive_deliveries'],0)

    def test_missed_oversize_or_reverse_window(self):
        for end in ['2025-01-01T00:00:00Z','2028-01-01T00:00:00Z']:
            with self.assertRaises(Invalid):missed_preview(self.trigger,instant('2026-01-01T00:00:00Z'),instant(end),'skip')

    def gate(self,**changes):
        args={**self.ready,**changes};return simulate_gate(self.work,**args)

    def test_default_inactive(self):
        self.assertEqual(simulate_gate(self.work)['state'],'preserved_inactive')

    def test_permission_missing(self):self.assertEqual(self.gate(permission=False)['state'],'awaiting_permission')
    def test_capability_missing(self):self.assertEqual(self.gate(capability=False)['state'],'unsupported')
    def test_revoked_access_pauses(self):self.assertEqual(self.gate(access=False)['state'],'paused')
    def test_unverified_source_uncertain(self):self.assertEqual(self.gate(source_verified=False)['state'],'uncertain')
    def test_in_progress_uncertain(self):self.assertEqual(self.gate(source_state='in_progress')['state'],'uncertain')

    def test_completed_cancelled_paused_not_reactivated(self):
        for state in ['completed','cancelled','paused']:
            self.assertEqual(self.gate(source_state=state)['state'],'preserved_inactive')

    def test_dependency_pending(self):
        self.work['depends_on']=['fictional-dependency']
        self.assertEqual(self.gate(dependencies_verified=False)['state'],'awaiting_dependency')

    def test_missing_occurrence_id_error(self):self.assertEqual(self.gate(occurrence_id=None)['state'],'error')
    def test_ready_not_actual_active(self):
        r=self.gate();self.assertEqual(r['state'],'simulated_ready');self.assertFalse(r['actual_active']);self.assertEqual(r['external_effects'],0)

    def test_confirmed_then_duplicate(self):
        a=self.gate(outcome='confirmed');b=self.gate(ledger=a['ledger'],outcome='confirmed')
        self.assertEqual(a['state'],'simulated_result_verified');self.assertEqual(b['state'],'simulated_duplicate_blocked')

    def test_unknown_outcome_retains_uncertainty(self):
        a=self.gate(outcome='unknown');b=self.gate(ledger=a['ledger'],outcome='confirmed')
        self.assertEqual(b['state'],'uncertain');self.assertEqual(b['ledger'],a['ledger'])

    def test_failed_not_blindly_retried(self):
        a=self.gate(outcome='failed');self.assertEqual(self.gate(ledger=a['ledger'],outcome='confirmed')['state'],'uncertain')

    def test_distinct_occurrence_not_duplicate(self):
        a=self.gate(outcome='confirmed');self.assertEqual(self.gate(ledger=a['ledger'],occurrence_id='fictional-2')['state'],'simulated_ready')

    def test_ledger_not_mutated(self):
        ledger={};self.gate(ledger=ledger,outcome='confirmed');self.assertEqual(ledger,{})

    def test_invalid_ledger_rejected(self):
        with self.assertRaises(Invalid):self.gate(ledger={'x':'active'})

    def test_no_network_or_process(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            self.next('2026-11-13T08:00:00Z');self.gate(outcome='confirmed')

    def test_cli(self):
        r=subprocess.run([sys.executable,str(ROOT/'simulate.py'),str(ROOT/'examples/paquete-demo.json'),'--after','2026-11-13T08:00:00Z'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr);value=json.loads(r.stdout);self.assertEqual(value['kind'],'simulation_only');self.assertFalse(value['actual_active'])


if __name__=='__main__':unittest.main()
