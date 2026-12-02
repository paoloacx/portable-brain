#!/usr/bin/env python3
"""Bounded offline schedule/state simulation. Never schedules or executes work."""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from validate import Invalid, check, fold_candidates, instant, load, local_time, require

UTC = dt.timezone.utc
DAYS = ['MO','TU','WE','TH','FR','SA','SU']


def schedule_preview(trigger, after, horizon_days=370):
    """Find strictly next occurrence in bounded local-date horizon, or explain."""
    require(after.tzinfo is not None, 'after', 'instante con zona requerido')
    require(isinstance(horizon_days,int) and 1 <= horizon_days <= 370, 'horizon', 'horizonte de 1 a 370 días')
    if trigger['kind'] != 'time':
        return {'state':'not_time_based','next_utc':None}
    local_time(trigger, 'trigger')
    start = dt.datetime.fromisoformat(trigger['dtstart'])
    zone = ZoneInfo(trigger['timezone'])
    rule = trigger.get('rrule')
    after = after.astimezone(UTC)
    if not rule:
        value=fold_candidates(start,zone)[0]
        return {'state':'next' if value > after else 'past_one_shot',
                'next_utc':value.isoformat() if value > after else None}
    parts=dict(p.split('=',1) for p in rule.split(';'))
    weekdays=set(parts.get('BYDAY',DAYS[start.weekday()]).split(','))
    first_date=after.astimezone(zone).date()
    for day in range(horizon_days+1):
        date=first_date+dt.timedelta(days=day)
        if parts['FREQ']=='WEEKLY' and DAYS[date.weekday()] not in weekdays:
            continue
        wall=dt.datetime.combine(date,start.time())
        if wall < start:continue
        values=fold_candidates(wall,zone)
        # Only past wall times may be ignored. If a future candidate is ambiguous,
        # or nonexistent, do not silently choose a fold or move the clock.
        if not values:
            if wall > after.astimezone(zone).replace(tzinfo=None):
                return {'state':'timezone_decision_required','wall_time':wall.isoformat(), 'problem':'nonexistent','next_utc':None}
            continue
        future=[v for v in values if v > after]
        if not future:continue
        if len(values)!=1:
            return {'state':'timezone_decision_required','wall_time':wall.isoformat(),'problem':'ambiguous','next_utc':None}
        return {'state':'next','next_utc':values[0].isoformat(), 'local':wall.isoformat(), 'timezone':trigger['timezone']}
    return {'state':'outside_preview_horizon','next_utc':None}


def missed_preview(trigger, previous_check, now, policy):
    require(previous_check.tzinfo is not None and now.tzinfo is not None,'window','instantes con zona requeridos')
    previous_check=previous_check.astimezone(UTC);now=now.astimezone(UTC)
    require(now >= previous_check,'window','intervalo invertido')
    require((now-previous_check).total_seconds() <= 370*86400,'window','intervalo supera 370 días')
    require(policy in ('skip','ask','undecided'),'policy','política desconocida')
    cursor=previous_check
    missed=[]
    problem=None
    while True:
        result=schedule_preview(trigger,cursor)
        if result['state']=='timezone_decision_required':
            zone=ZoneInfo(trigger['timezone'])
            if dt.datetime.fromisoformat(result['wall_time']) <= now.astimezone(zone).replace(tzinfo=None):
                problem=result
            break
        if result['state']!='next':break
        value=instant(result['next_utc'])
        if value>now:break
        missed.append(value.isoformat());cursor=value
    return {'kind':'simulation_only','missed_count':len(missed),'missed_utc':missed,
            'decision':'skip_without_backfill' if policy=='skip' else 'ask_before_recovery',
            'retroactive_deliveries':0,'timezone_problem':problem}


def simulate_gate(work, *, selected=False, permission=False, access=False,
                  capability=False, source_verified=False, dependencies_verified=False,
                  source_state=None, occurrence_id=None, ledger=None, outcome=None):
    """Fictional state machine; booleans are scenario inputs, never live evidence."""
    ledger=dict(ledger or {})
    require(all(isinstance(k,str) and v in ('confirmed','failed','unknown') for k,v in ledger.items()),'ledger','registro simulado inválido')
    require(source_state in (None,'unknown','pending','in_progress','completed','cancelled','paused'),'source_state','estado desconocido')
    require(occurrence_id is None or isinstance(occurrence_id,str),'occurrence','identificador inválido')
    state='preserved_inactive'
    reasons=[]
    if selected:
        if not permission:state='awaiting_permission'
        elif not capability:state='unsupported'
        elif not access:state='paused';reasons.append('access_missing_or_revoked')
        elif not source_verified or source_state in (None,'unknown','in_progress'):
            state='uncertain';reasons.append('source_not_verified_or_in_progress')
        elif source_state in ('completed','cancelled','paused'):
            state='preserved_inactive';reasons.append('source_terminal_or_paused')
        elif work['depends_on'] and not dependencies_verified:
            state='awaiting_dependency'
        elif not occurrence_id:
            state='error';reasons.append('occurrence_id_required')
        elif occurrence_id in ledger:
            state='simulated_duplicate_blocked' if ledger[occurrence_id]=='confirmed' else 'uncertain'
        elif outcome not in ('confirmed','failed','unknown'):
            state='simulated_ready';reasons.append('no_attempt_simulated')
        else:
            ledger[occurrence_id]=outcome
            state={'confirmed':'simulated_result_verified','failed':'error','unknown':'uncertain'}[outcome]
    return {'kind':'simulation_only','state':state,'reasons':reasons,'ledger':ledger,
            'actual_active':False,'external_effects':0}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path);parser.add_argument('--after',required=True)
    args=parser.parse_args(argv)
    try:
        package=load(args.package);schema=load(Path(__file__).with_name('portable-brain.schema.json'));check(package,schema)
        after=instant(args.after)
        results=[{'id':w['id'],'schedule':schedule_preview(w['trigger'],after)} for w in package['works']]
    except (Invalid,ValueError,OSError,RecursionError) as error:
        print(json.dumps({'kind':'simulation_only','status':'error','error':str(error)},ensure_ascii=False));return 1
    print(json.dumps({'kind':'simulation_only','actual_active':False,'works':results},ensure_ascii=False,indent=2));return 0


if __name__=='__main__':sys.exit(main())
