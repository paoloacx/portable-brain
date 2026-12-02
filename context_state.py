"""Review declared context origin/lifecycle without converting claims to authority."""
import copy
import hashlib

from validate import instant, require

KEY='portable-brain.context-review.v1'
ORIGINS=('user_stated','inferred','unknown')
STATES=('current','superseded','withdrawn','unknown')


def text_hash(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()


def context_review(package):
    entries={item['id']:item for kind in ('memories','instructions') for item in package[kind]}
    records=package.get('extensions',{}).get(KEY,{})
    require(isinstance(records,dict),KEY,'mapa de contexto requerido')
    require(set(records)<=entries.keys(),KEY,'metadatos de elemento inexistente')
    for item_id,record in records.items():
        require(isinstance(record,dict),item_id,'registro de procedencia inválido')
        require(set(record)=={'origin','status','text_sha256','source_ref','reviewed_at','supersedes'},item_id,'campos de revisión inválidos')
        require(record['origin'] in ORIGINS and record['status'] in STATES,item_id,'origen o vigencia desconocidos')
        require(isinstance(record['source_ref'],str) and bool(record['source_ref'].strip()),item_id,'referencia requerida')
        try:instant(record['reviewed_at'])
        except (ValueError,TypeError,AttributeError):raise ValueError(item_id+': fecha de revisión inválida')
        require(isinstance(record['text_sha256'],str) and len(record['text_sha256'])==64 and all(c in '0123456789abcdef' for c in record['text_sha256']),item_id,'huella inválida')
        replaces=record['supersedes']
        require(isinstance(replaces,list) and len(replaces)==len(set(replaces)) and set(replaces)<=entries.keys() and item_id not in replaces,item_id,'sustituciones inválidas')
    # Rechazar ciclos, en vez de quedarse con el texto que aparezca al final.
    # Búsqueda en profundidad iterativa: una cadena de sustituciones larga pero
    # válida agotaría la recursión de Python, y eso no es un error de los datos.
    visited=set()
    for item_id in records:
        if item_id in visited:continue
        # 'active' marca los nodos del camino actual; 'visited', los ya cerrados.
        stack=[(item_id,iter(records.get(item_id,{}).get('supersedes',[])))]
        active={item_id}
        while stack:
            node,children=stack[-1]
            child=next(children,None)
            if child is None:
                stack.pop();active.discard(node);visited.add(node);continue
            require(child not in active,node,'ciclo de sustituciones')
            if child in visited:continue
            active.add(child)
            stack.append((child,iter(records.get(child,{}).get('supersedes',[]))))
    rows=[]
    for kind in ('memories','instructions'):
        for item in package[kind]:
            record=records.get(item['id']);matches=bool(record and record['text_sha256']==text_hash(item['text']))
            origin=record['origin'] if matches else 'unknown';status=record['status'] if matches else 'unknown'
            replaced_by=[key for key,value in records.items() if item['id'] in value['supersedes'] and value['text_sha256']==text_hash(entries[key]['text'])]
            conflict=bool(replaced_by and status=='current')
            rows.append({'id':item['id'],'kind':kind,'declared_origin':origin,'declared_status':status,
                         'review_needed':not matches or status!='current' or origin=='unknown' or conflict,
                         'metadata_matches_text':matches,'superseded_by':replaced_by,'conflict':conflict,
                         'source_authenticated':False,'permission_granted':False,
                         'notice':'Declaración conservada del archivo, no prueba de autoría ni autorización.'})
    return rows


def annotate_context(package,item_id,*,origin,status,source_ref,reviewed_at,supersedes=()):
    result=copy.deepcopy(package)
    items={item['id']:item for kind in ('memories','instructions') for item in result[kind]}
    require(item_id in items,item_id,'elemento inexistente')
    result.setdefault('extensions',{}).setdefault(KEY,{})[item_id]={
        'origin':origin,'status':status,'source_ref':source_ref,'reviewed_at':reviewed_at,
        'text_sha256':text_hash(items[item_id]['text']),'supersedes':list(supersedes)}
    context_review(result)
    return result
