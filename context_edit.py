"""Create a new inactive export from explicit local package edits, never overwrite."""
import copy
import datetime as dt
import hashlib
import json
import os
import uuid
from pathlib import Path

from validate import check, require


def edited_export(package, schema, edits, raw_sha256, *, now=None, new_id=None, context_records=None, additions=(), removals=(), work_updates=None):
    check(package,schema)
    require(isinstance(edits,dict) and (edits or context_records or additions or removals or work_updates),'edits','no hay cambios de texto ni revisión')
    now=now or dt.datetime.now(dt.timezone.utc)
    require(now.tzinfo is not None,'now','fecha de edición con zona requerida')
    new_id=new_id or 'export-'+uuid.uuid4().hex
    require(new_id != package['package_id'],'identity','la copia debe tener identidad nueva')
    result=copy.deepcopy(package)
    timestamp=now.astimezone(dt.timezone.utc).isoformat()
    from context_state import KEY, context_review
    all_ids={item['id'] for collection in ('instructions','memories','works','blocks') for item in result[collection]}
    added_ids=[]
    for addition in additions:
        require(isinstance(addition,dict) and set(addition)=={'kind','text','privacy','source_ref'},'addition','campos de contexto inválidos')
        require(addition['kind'] in ('instructions','memories'),'addition','tipo de contexto inválido')
        require(isinstance(addition['text'],str) and addition['text'].strip() and isinstance(addition['source_ref'],str) and addition['source_ref'].strip(),'addition','texto y procedencia requeridos')
        item_id='context-'+uuid.uuid4().hex
        require(item_id not in all_ids,'addition','identidad repetida')
        all_ids.add(item_id);added_ids.append(item_id)
        result[addition['kind']].append({'id':item_id,'text':addition['text'],'privacy':addition['privacy'],'source_ref':addition['source_ref'],'recorded_at':timestamp})
    lookup={item['id']:item for key in ('instructions','memories') for item in result[key]}
    require(isinstance(removals,(list,tuple,set)) and set(removals)<=lookup.keys(),'removals','elemento de contexto inexistente')
    require(not(set(edits)&set(removals)) and not(set(context_records or {})&set(removals)),'removals','no editar y retirar el mismo elemento a la vez')
    records=result.get('extensions',{}).get(KEY,{})
    for item_id,record in records.items():
        require(item_id in removals or not(set(record['supersedes'])&set(removals)),'removals','otra revisión referencia este elemento; resolver la sustitución antes de retirarlo')
    removed_hashes={item_id:hashlib.sha256(lookup[item_id]['text'].encode('utf-8')).hexdigest() for item_id in removals}
    for collection in ('instructions','memories'):result[collection]=[item for item in result[collection] if item['id'] not in removals]
    if KEY in result.get('extensions',{}):result['extensions'][KEY]={key:value for key,value in records.items() if key not in removals}

    require(set(edits)<=lookup.keys(),'edits','solo instrucciones/recuerdos existentes')
    metadata={}
    for key,text in edits.items():
        require(isinstance(text,str) and bool(text.strip()),key,'texto de edición vacío')
        item=lookup[key]
        require(text != item['text'],key,'sin cambio respecto al original')
        metadata[key]={'source_ref':item['source_ref'],'recorded_at':item['recorded_at']}
        item['text']=text;item['source_ref']='local-edit-'+new_id;item['recorded_at']=timestamp
    if context_records:
        from context_state import KEY, context_review
        require(isinstance(context_records,dict) and set(context_records)<=lookup.keys(),'context_records','revisión de elemento inexistente')
        result.setdefault('extensions',{}).setdefault(KEY,{}).update(copy.deepcopy(context_records))
        context_review(result)
    changed_works=[]
    if work_updates:
        works={work['id']:work for work in result['works']}
        require(isinstance(work_updates,dict) and set(work_updates)<=works.keys(),'works','trabajo inexistente')
        for key,values in work_updates.items():
            require(isinstance(values,dict) and set(values)=={'title','description'},key,'solo título y descripción editables')
            require(all(isinstance(value,str) and value.strip() for value in values.values()),key,'texto vacío')
            work=works[key]
            require(values['title']!=work['title'] or values['description']!=work['action']['description'],key,'trabajo sin cambios')
            changed_works.append({'id':key,'previous_title_sha256':hashlib.sha256(work['title'].encode('utf-8')).hexdigest(),'previous_description_sha256':hashlib.sha256(work['action']['description'].encode('utf-8')).hexdigest()})
            work['title']=values['title'];work['action']['description']=values['description']
    result['package_id']=new_id;result['exported_at']=timestamp
    # Explicit safe export policy; original choice is retained as data in the audit.
    original_selection=copy.deepcopy(result['activation_request'])
    result['activation_request']={'mode':'none','work_ids':[],'block_ids':[],'exclude_work_ids':[]}
    result.setdefault('extensions',{})['portable-brain.local-edit.'+uuid.uuid4().hex]={
        'kind':'local_package_edit_only','source_package_id':package['package_id'],
        'source_raw_sha256':raw_sha256,'original_metadata':metadata,'reviewed_context_ids':list(context_records or {}),'added_context_ids':added_ids,'changed_work_texts':changed_works,'removed_context_hashes':removed_hashes,
        'original_activation_request':original_selection,'edited_at':timestamp}
    check(result,schema)
    context_review(result)
    require(len(json.dumps(result,ensure_ascii=False).encode('utf-8'))<=5_000_000,'export','copia supera 5 MB')
    return result


def write_new_export(package, destination, schema):
    check(package,schema)
    from context_state import context_review
    context_review(package)
    require(package['activation_request']['mode']=='none','export','la copia editada debe quedar sin selección de activación')
    path=Path(destination)
    require(path.suffix.lower()=='.json',str(path),'elige un nombre .json')
    data=json.dumps(package,ensure_ascii=False,indent=2).encode('utf-8')
    require(len(data)<=5_000_000,str(path),'copia supera 5 MB')
    # os.open con O_EXCL|O_NOFOLLOW y modo 0600: rechaza archivos y enlaces que ya
    # existan y el archivo no llega a existir con permisos por defecto, ni siquiera
    # entre la creación y un chmod posterior.
    flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)
    fd=os.open(str(path),flags,0o600)
    try:
        with os.fdopen(fd,'wb') as f:
            fd=None
            f.write(data);f.flush();os.fsync(f.fileno())
    except BaseException:
        if fd is not None:os.close(fd)
        path.unlink(missing_ok=True)
        raise
    require(path.read_bytes()==data,str(path),'copia escrita no coincide; revisar archivo')
    return {'path':str(path),'raw_sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),
            'package_id':package['package_id'],'active_count':0}
