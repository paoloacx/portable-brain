"""Pure fictional cutover model. No provider API, scheduler, or account effects."""
import copy

from validate import require


def initial_cutover(work_id, occurrence_id):
    require(isinstance(work_id,str) and work_id and isinstance(occurrence_id,str) and occurrence_id,'identity','IDs explícitos requeridos')
    return {'kind':'cutover_simulation_only','phase':'origin_running','work_id':work_id,
            'occurrence_id':occurrence_id,'origin':'active','target':'absent',
            'approved':False,'origin_occurrence':'unknown','target_verified_inactive':False,
            'history':[],'risk':'not_cut_over','actual_effects':0}


def step(state, event):
    """One fictional observation/decision. Never treat this as live verification."""
    require(state.get('kind')=='cutover_simulation_only','state','solo simulación admitida')
    result=copy.deepcopy(state)
    phase=result['phase']
    allowed={
        'origin_running':{'approve_cutover'},
        'approved':{'origin_idle_verified','origin_in_progress','origin_unreachable'},
        'origin_ready':{'target_staged_inactive','target_stage_failed'},
        'target_staged':{'target_verified_inactive','target_verification_failed'},
        'target_ready':{'origin_pause_verified','origin_pause_failed','origin_pause_unknown'},
        'origin_paused':{'target_activation_verified','target_activation_failed_inactive','target_activation_unknown'},
        'target_running':{'target_failure_inactive_verified','target_state_unknown'},
        'recovery_available':{'approve_rollback','leave_paused'},
        'rollback_approved':{'origin_resume_verified','origin_resume_failed','origin_resume_unknown'},
        'uncertain':{'both_inactive_verified','both_active_observed','target_active_origin_paused_verified','origin_active_target_inactive_verified'},
        'blocked_in_progress':{'origin_idle_verified','origin_unreachable'},
    }
    # Exact re-delivery of an immediately processed event is inert, not a repeated effect.
    if result['history'] and result['history'][-1]==event:
        return result
    require(event in allowed.get(phase,set()),'event','transición no admitida en este estado')
    result['history'].append(event)
    if event=='approve_cutover':
        result.update(approved=True,phase='approved')
    elif event=='origin_in_progress':
        result.update(phase='blocked_in_progress',origin_occurrence='in_progress',risk='hold_current_occurrence')
    elif event=='origin_idle_verified':
        require(result['approved'],'approval','corte no aprobado')
        result.update(phase='origin_ready',origin_occurrence='idle',risk='not_cut_over')
    elif event=='origin_unreachable':
        result.update(phase='uncertain',origin='unknown',risk='hold_no_duplicate')
    elif event=='target_staged_inactive':
        result.update(phase='target_staged',target='inactive')
    elif event in ('target_stage_failed','target_verification_failed'):
        result.update(phase='failed_before_cut',target='inactive',risk='origin_retained')
    elif event=='target_verified_inactive':
        result.update(phase='target_ready',target_verified_inactive=True)
    elif event=='origin_pause_verified':
        require(result['target_verified_inactive'],'target','destino debe estar comprobado inactivo')
        result.update(phase='origin_paused',origin='paused',risk='gap_until_target_verified')
    elif event=='origin_pause_failed':
        result.update(phase='failed_before_cut',origin='active',target='inactive',risk='origin_retained')
    elif event=='origin_pause_unknown':
        result.update(phase='uncertain',origin='unknown',target='inactive',risk='hold_no_duplicate')
    elif event=='target_activation_verified':
        require(result['origin']=='paused','origin','no activar destino sin pausa comprobada del origen')
        result.update(phase='target_running',target='active',risk='simulated_cut_verified')
    elif event=='target_activation_failed_inactive':
        result.update(phase='recovery_available',target='inactive',risk='gap_both_inactive')
    elif event in ('target_activation_unknown','target_state_unknown'):
        result.update(phase='uncertain',target='unknown',risk='hold_no_duplicate')
    elif event=='target_failure_inactive_verified':
        result.update(phase='recovery_available',target='inactive',risk='gap_both_inactive')
    elif event=='approve_rollback':
        require(result['origin']=='paused' and result['target']=='inactive','rollback','ambos estados deben estar comprobados')
        result.update(phase='rollback_approved')
    elif event=='leave_paused':
        result.update(phase='left_paused',risk='gap_both_inactive')
    elif event=='origin_resume_verified':
        result.update(phase='rolled_back',origin='active',risk='origin_restored_target_inactive')
    elif event=='origin_resume_failed':
        result.update(phase='recovery_failed',origin='paused',risk='gap_both_inactive')
    elif event=='origin_resume_unknown':
        result.update(phase='uncertain',origin='unknown',risk='hold_no_duplicate')
    elif event=='both_inactive_verified':
        result.update(phase='recovery_available',origin='paused',target='inactive',risk='gap_both_inactive')
    elif event=='both_active_observed':
        # Do not invent permission to stop a particular real provider.
        result.update(phase='duplicate_risk_requires_decision',origin='active',target='active',risk='both_active')
    elif event=='target_active_origin_paused_verified':
        result.update(phase='target_running',origin='paused',target='active',risk='simulated_cut_verified')
    elif event=='origin_active_target_inactive_verified':
        result.update(phase='failed_before_cut',origin='active',target='inactive',risk='origin_retained')
    return result


def scenario(events, work_id='fictional-work', occurrence_id='fictional-occurrence'):
    state=initial_cutover(work_id,occurrence_id)
    for event in events:state=step(state,event)
    return state
