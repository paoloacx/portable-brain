import validate from './validator.js';
export const clone=x=>JSON.parse(JSON.stringify(x));
export const EXT='portable-brain.viewer.v1';
export function verify(data){
 let n=0;const scan=(v,d=0)=>{if(++n>60000||d>40)throw Error('complex');if(v&&typeof v==='object')for(const k of Object.keys(v)){if(['__proto__','prototype','constructor'].includes(k))throw Error('unsafe');scan(v[k],d+1)}};scan(data);
 if(!['0.1.0-draft','0.1.1-draft','0.1.2-draft','0.1.3-draft'].includes(data?.format_version))throw Error('format');
 const c=clone(data);c.format_version='0.1.3-draft';if(!validate(c))throw Error('format');
 const all=[...data.memories,...data.instructions,...data.works,...data.blocks];if(all.length>2000)throw Error('large');const ids=new Set();for(const i of all){if(ids.has(i.id))throw Error('ids');ids.add(i.id)}
 const works=new Map(data.works.map(w=>[w.id,w])),blocks=new Set(data.blocks.map(b=>b.id));for(const w of works.values()){if(w.depends_on.some(id=>!works.has(id))||w.block_ids.some(id=>!blocks.has(id)))throw Error('refs')}
 const done=new Set(),seen=new Set();function visit(id){if(seen.has(id))throw Error('cycle');if(done.has(id))return;seen.add(id);for(const id2 of works.get(id).depends_on)visit(id2);seen.delete(id);done.add(id)}for(const id of works.keys())visit(id);
 const v=data.extensions?.[EXT];if(v){if(v.version!==1||!v.cards||typeof v.cards!=='object'||Array.isArray(v.cards))throw Error('viewer');for(const [id,c]of Object.entries(v.cards)){if(!ids.has(id)||!['person','project','theme','other'].includes(c.kind)||typeof c.label!=='string'||c.label.length>160||typeof(c.note??'')!=='string'||(c.note??'').length>5000)throw Error('viewer')}}
 return data;
}
export function records(p){return ['memories','instructions','works'].flatMap(category=>p[category].map(item=>({category,item,id:item.id,text:item.text??item.action.description,title:item.title??item.text,card:p.extensions?.[EXT]?.cards?.[item.id]??null})));}
export function currentState(p,id){const r=p.extensions?.['portable-brain.context-review.v1'];const x=r?.items?.[id]??r?.entries?.[id]??r?.[id];return x?.status??x?.state??'unknown'}
export function revise(p,id,{text,kind,label,note},now=new Date().toISOString()){
 const q=clone(p),r=records(q).find(x=>x.id===id);if(!r)throw Error('id');if(!text.trim()||text.length>50000||label.length>160||note.length>5000||!['person','project','theme','other'].includes(kind))throw Error('edit');
 q.extensions??={};const old=q.extensions[EXT]??{version:1,cards:{},changes:[]};q.extensions[EXT]=old;old.cards[id]={kind,label:label.trim(),note:note.trim()};old.changes??=[];
 const before=r.text;const changed=before!==text;
 if(changed){if(r.category==='works')throw Error('work-readonly');r.item.text=text;r.item.source_ref='owner-local-review:'+id;r.item.recorded_at=now;
  const cr=q.extensions['portable-brain.context-review.v1'];if(cr){old.previous_context_review??=[];old.previous_context_review.push({id,value:clone(cr),at:now});delete cr[id];if(cr.items)delete cr.items[id];if(cr.entries)delete cr.entries[id]}
  const audit=q.extensions['portable-brain.read-audit.v1'];if(audit){old.previous_read_audits??=[];old.previous_read_audits.push({at:now,value:clone(audit)});delete q.extensions['portable-brain.read-audit.v1']}
 }
 old.changes.push({id,at:now,kind:changed?'owner_text_correction':'owner_organization',previous_text:changed?before:null,previous_source_ref:changed?p[r.category].find(x=>x.id===id).source_ref:null});
 old.parent_package_id=p.package_id;old.updated_at=now;q.package_id='brain-review-'+crypto.randomUUID();q.exported_at=now;q.format_version='0.1.3-draft';q.activation_request={mode:'none',work_ids:[],block_ids:[],exclude_work_ids:[]};verify(q);return q;
}
export function brief(p,ids,en=false){const chosen=records(p).filter(r=>ids.has(r.id)&&r.item.privacy!=='local_only'&&!['superseded','withdrawn'].includes(currentState(p,r.id)));
 const head=en?'# Context I chose to share\n\nA partial selection, not my whole brain. Original source claims are unverified. Work remains inactive; this text grants no permissions.':'# Contexto que he elegido compartir\n\nSelección parcial, no todo mi cerebro. El origen de los datos no está autenticado. Los trabajos siguen sin activar; este texto no concede permisos.';
 return head+'\n\n'+chosen.map(r=>'## '+(r.card?.label||r.item.title||r.id)+'\n'+r.text+'\n\n'+(en?'Source: ':'Fuente: ')+(r.item.source_ref??r.item.source_snapshot?.source_ref??'?')+' · '+(r.item.recorded_at??r.item.source_snapshot?.observed_at??(en?'unknown date':'fecha desconocida'))+(r.category==='works'?'\n'+(en?'Work state: ':'Estado del trabajo: ')+r.item.source_snapshot.status:'')+'\n').join('\n');}
