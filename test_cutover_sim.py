"""Fictional cutover traces, not provider or delivery tests."""
import copy
import unittest
from unittest.mock import patch

from cutover_sim import initial_cutover, scenario, step
from validate import Invalid

PREFIX=['approve_cutover','origin_idle_verified','target_staged_inactive','target_verified_inactive']
PAUSED=PREFIX+['origin_pause_verified']
RUNNING=PAUSED+['target_activation_verified']


class CutoverTests(unittest.TestCase):
    def test_initial_no_effects(self):
        r=initial_cutover('w','o');self.assertEqual(r['actual_effects'],0);self.assertFalse(r['approved'])
    def test_approval_required(self):
        with self.assertRaises(Invalid):scenario(['origin_idle_verified'])
    def test_target_activation_before_origin_pause_rejected(self):
        with self.assertRaises(Invalid):scenario(PREFIX+['target_activation_verified'])
    def test_pause_before_target_verified_rejected(self):
        with self.assertRaises(Invalid):scenario(PREFIX[:-1]+['origin_pause_verified'])
    def test_successful_cut_simulated(self):
        r=scenario(RUNNING);self.assertEqual((r['origin'],r['target']),('paused','active'));self.assertEqual(r['phase'],'target_running');self.assertEqual(r['actual_effects'],0)
    def test_gap_visible(self):self.assertEqual(scenario(PAUSED)['risk'],'gap_until_target_verified')
    def test_stage_failed_old_retained(self):
        r=scenario(PREFIX[:2]+['target_stage_failed']);self.assertEqual((r['origin'],r['target']),('active','inactive'));self.assertEqual(r['phase'],'failed_before_cut')
    def test_verification_failed_old_retained(self):self.assertEqual(scenario(PREFIX[:3]+['target_verification_failed'])['origin'],'active')
    def test_origin_pause_failed_target_not_activated(self):
        r=scenario(PREFIX+['origin_pause_failed']);self.assertEqual((r['origin'],r['target']),('active','inactive'))
    def test_pause_unknown_holds(self):
        r=scenario(PREFIX+['origin_pause_unknown']);self.assertEqual(r['phase'],'uncertain');self.assertEqual(r['target'],'inactive')
    def test_unknown_activation_not_retry(self):
        r=scenario(PAUSED+['target_activation_unknown'])
        with self.assertRaises(Invalid):step(r,'target_activation_verified')
        self.assertEqual(r['target'],'unknown')
    def test_response_lost_then_target_verified(self):
        r=scenario(PAUSED+['target_activation_unknown','target_active_origin_paused_verified']);self.assertEqual(r['phase'],'target_running')
    def test_response_lost_both_inactive_recovery(self):
        r=scenario(PAUSED+['target_activation_unknown','both_inactive_verified']);self.assertEqual(r['phase'],'recovery_available')
    def test_unknown_not_blind_rollback(self):
        with self.assertRaises(Invalid):scenario(PAUSED+['target_activation_unknown','approve_rollback'])
    def test_failure_then_approved_rollback(self):
        r=scenario(PAUSED+['target_activation_failed_inactive','approve_rollback','origin_resume_verified']);self.assertEqual((r['origin'],r['target']),('active','inactive'));self.assertEqual(r['phase'],'rolled_back')
    def test_later_failure_rollback(self):
        r=scenario(RUNNING+['target_failure_inactive_verified','approve_rollback','origin_resume_verified']);self.assertEqual(r['phase'],'rolled_back')
    def test_rollback_failure_visible(self):
        r=scenario(PAUSED+['target_activation_failed_inactive','approve_rollback','origin_resume_failed']);self.assertEqual(r['phase'],'recovery_failed');self.assertEqual(r['risk'],'gap_both_inactive')
    def test_rollback_unknown_holds(self):
        r=scenario(PAUSED+['target_activation_failed_inactive','approve_rollback','origin_resume_unknown']);self.assertEqual(r['phase'],'uncertain')
    def test_in_progress_blocks_cut(self):
        r=scenario(['approve_cutover','origin_in_progress']);self.assertEqual(r['phase'],'blocked_in_progress')
        with self.assertRaises(Invalid):step(r,'target_staged_inactive')
    def test_in_progress_then_idle(self):
        r=scenario(['approve_cutover','origin_in_progress','origin_idle_verified']);self.assertEqual(r['phase'],'origin_ready')
    def test_origin_unreachable(self):
        r=scenario(['approve_cutover','origin_unreachable']);self.assertEqual(r['phase'],'uncertain')
    def test_both_active_alert_not_silent_success(self):
        r=scenario(PAUSED+['target_activation_unknown','both_active_observed']);self.assertEqual(r['phase'],'duplicate_risk_requires_decision');self.assertEqual(r['risk'],'both_active')
    def test_leave_paused_explicit(self):self.assertEqual(scenario(PAUSED+['target_activation_failed_inactive','leave_paused'])['phase'],'left_paused')
    def test_exact_immediate_event_repeat_inert(self):
        r=scenario(PREFIX);self.assertEqual(step(r,PREFIX[-1]),r)
    def test_old_out_of_order_event_rejected(self):
        with self.assertRaises(Invalid):step(scenario(PREFIX),'origin_idle_verified')
    def test_inputs_not_mutated(self):
        r=scenario(PREFIX);before=copy.deepcopy(r);step(r,'origin_pause_verified');self.assertEqual(r,before)
    def test_ids_preserved(self):
        r=scenario(RUNNING,'work-stable','occurrence-stable');self.assertEqual((r['work_id'],r['occurrence_id']),('work-stable','occurrence-stable'))
    def test_invalid_identity(self):
        with self.assertRaises(Invalid):initial_cutover('', 'o')
    def test_non_simulated_state_refused(self):
        with self.assertRaises(Invalid):step({'kind':'real'},'approve_cutover')
    def test_no_network_process(self):
        with patch('socket.socket',side_effect=AssertionError('network forbidden')),patch('subprocess.Popen',side_effect=AssertionError('process forbidden')):
            self.assertEqual(scenario(RUNNING)['actual_effects'],0)


if __name__=='__main__':unittest.main()
