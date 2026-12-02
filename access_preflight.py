"""Offline access preflight scenarios. No credentials, connections or real reminders."""
import copy
import datetime as dt

from simulate import schedule_preview
from validate import check, instant, require


def access_preflight(package, schema, *, phase, now, destination, selected_ids=(),
                     evidence=None, request_ledger=None, lead_hours=4, freshness_minutes=15):
    """All inputs describe a fictional scenario, never live proof or authority."""
    check(package,schema)
    require(phase in ('transfer','immediate','upcoming'),'phase','fase desconocida')
    require(now.tzinfo is not None,'now','instante con zona requerido')
    require(isinstance(destination,str) and destination.strip() and '|' not in destination,'destination','destino requerido')
    require(isinstance(lead_hours,int) and not isinstance(lead_hours,bool) and 1<=lead_hours<=48,'lead','anticipación entre 1 y 48 horas')
    require(isinstance(freshness_minutes,int) and not isinstance(freshness_minutes,bool) and 1<=freshness_minutes<=60,'freshness','vigencia de prueba entre 1 y 60 minutos')
    works={w['id']:w for w in package['works']}; selected=set(selected_ids)
    require(selected<=works.keys(),'selected','trabajo desconocido')
    evidence=evidence or {};ledger=copy.deepcopy(request_ledger or {})
    require(isinstance(evidence,dict) and isinstance(ledger,dict),'inputs','mapas requeridos')
    rows=[];needs={}; schedule_problems=[]
    for work in package['works']:
        included=phase=='transfer' or work['id'] in selected
        occurrence=None
        if included and phase=='upcoming':
            preview=schedule_preview(work['trigger'],now-dt.timedelta(microseconds=1))
            if preview['state']=='not_time_based':
                # Sin hora no hay ventana que situar: el trabajo se retiene y se
                # declara como problema de calendario, en lugar de desaparecer
                # de la lista sin fila, aviso ni acceso pendiente.
                schedule_problems.append({'work_id':work['id'],'state':'not_time_based'})
                rows.append({'work_id':work['id'],'next_utc':None,'state':'held_for_access_unknown','missing':[],'execution_allowed':False})
                continue
            if preview['state']=='timezone_decision_required':schedule_problems.append({'work_id':work['id'],'state':preview['state']})
            occurrence=preview.get('next_utc')
            included=bool(occurrence and instant(occurrence)<=now+dt.timedelta(hours=lead_hours))
        if not included:continue
        missing=[]
        for access in work['requirements']['required_access']:
            ref=access['resource_ref'];scope=access['scope'];key=destination+'|'+ref+'|'+scope
            record=evidence.get(key);reason='missing'
            if isinstance(record,dict) and record.get('destination')==destination:
                status=record.get('status')
                if status in ('denied','revoked','unsupported'):reason=status
                elif status=='verified':
                    try:
                        checked=instant(record['checked_at']);expires=instant(record['expires_at'])
                        if checked<=now<expires and now-checked<=dt.timedelta(minutes=freshness_minutes):reason=None
                        else:reason='stale_or_expired'
                    except (KeyError,ValueError,TypeError,AttributeError):reason='invalid_evidence'
            if reason:
                missing.append({'resource_ref':ref,'scope':scope,'reason':reason})
                item=needs.setdefault(key,{'destination':destination,'resource_ref':ref,'scope':scope,'work_ids':[],'reason':reason})
                item['work_ids'].append(work['id'])
            elif key in ledger:ledger.pop(key)
        rows.append({'work_id':work['id'],'next_utc':occurrence,'state':'held_for_access' if missing else 'access_check_passed_only','missing':missing,'execution_allowed':False})
    requests=[]
    for key,item in needs.items():
        if phase=='transfer':continue
        # Unsupported integrations need a choice, not repeated requests for a password.
        if item['reason'] in ('unsupported','denied'):continue
        if key not in ledger:
            request=dict(item);request['kind']='simulated_secure_access_request';request['channel']='secure_setup_not_chat';requests.append(request)
            ledger[key]={'state':'pending','requested_at':now.isoformat()}
    return {'kind':'access_preflight_simulation_only','phase':phase,'destination':destination,
            'notice':'Las contraseñas y sesiones no viajan. Puede ser necesario autorizar servicios por una vía segura antes de usarlos.',
            'works':rows,'access_inventory':list(needs.values()),'request_intents':requests,
            'request_ledger':ledger,'schedule_problems':schedule_problems,
            'lead_hours':lead_hours,'freshness_minutes':freshness_minutes,
            'actual_active':False,'real_requests_sent':0,'external_effects':0,
            'notice_limits':'Acceso comprobado no equivale a permiso, capacidad, dependencias ni éxito. Repetir la comprobación al ejecutar; no recuperar trabajos omitidos automáticamente.'}
