import base64
import json
from pathlib import Path

s=Path(__file__).parent/'site'
assets={p.name:p.read_text() for p in s.iterdir() if p.is_file() and not p.name.startswith('_') and p.suffix != '.png'}
code='const ASSETS='+json.dumps(assets,ensure_ascii=False)+';\n'
code+='const BINARY='+json.dumps({p.name:base64.b64encode(p.read_bytes()).decode() for p in s.glob('*.png')})+';\n'
# Páginas públicas que pueden cargar analítica opcional y su CSP propia. Se leen de
# overlays/analytics para que el build no tenga que parchear el worker después.
overlays=Path(__file__).parent/'overlays'/'analytics'
measured=json.loads((overlays/'measured.json').read_text())
analytics_csp=(overlays/'csp.txt').read_text().strip()
code+='const MEASURED='+json.dumps(measured)+';\nconst ANALYTICS_CSP='+json.dumps(analytics_csp)+';\n'
code+='''const VERSION='2025-11-25';
const entries=[{name:'get_export_guide',file:'export-guide.txt',description:'Read the public export guide. Prepare a private copy without importing or activating.'},{name:'get_receiving_guide',file:'receive-guide.txt',description:'Read reception and separately owner-authorized continuity guidance. Does not activate work.'},{name:'get_continuity_agreement',file:'continuity-agreement.txt',description:'Read the portable work discipline agreement. It grants no access, authority, storage or scheduling.'},{name:'get_package_schema',file:'portable-brain.schema.json',description:'Read the draft Portable Brain 0.1.3 package schema.'},{name:'get_fictional_example',file:'example.json',description:'Read a fictional context example with an inactive routine.'}];
const types={'html':'text/html; charset=utf-8','css':'text/css; charset=utf-8','js':'application/javascript; charset=utf-8','txt':'text/plain; charset=utf-8','json':'application/json; charset=utf-8','svg':'image/svg+xml','xml':'application/xml; charset=utf-8'};
const baseHeaders={'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Strict-Transport-Security':'max-age=31536000; includeSubDomains','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=(), usb=()','Cache-Control':'no-store','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; connect-src 'none'; form-action 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"};
function json(data,status=200){return new Response(JSON.stringify(data),{status,headers:{...baseHeaders,'Content-Type':'application/json'}})}
function err(id,code,message,status=200){return json({jsonrpc:'2.0',id,error:{code,message}},status)}
function resource(e){return {uri:'portablebrain://public/'+e.file,name:e.name,mimeType:e.file.endsWith('.json')?'application/json':'text/plain',description:e.description}}
export default {async fetch(request,env){
const url=new URL(request.url);let path;
try{path=decodeURIComponent(url.pathname)}catch{return new Response('Invalid path',{status:400})}
if(path!='/mcp'){
 if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD'}});
 const name=path==='/'?'index.html':path.slice(1);
 if(Object.hasOwn(BINARY,name))return new Response(request.method==='HEAD'?null:Uint8Array.from(atob(BINARY[name]),c=>c.charCodeAt(0)),{headers:{...baseHeaders,'Cache-Control':'public, max-age=3600','Content-Type':'image/png'}});
 if(!Object.hasOwn(ASSETS,name))return new Response('Not found',{status:404,headers:baseHeaders});
 return new Response(request.method==='HEAD'?null:ASSETS[name],{headers:{...baseHeaders,...(MEASURED.includes(name)?{'Content-Security-Policy':ANALYTICS_CSP}:{}),'Content-Type':types[name.split('.').pop()]||'text/plain'}});
}
const origin=request.headers.get('Origin');if(origin&&origin!==url.origin)return new Response('Forbidden origin',{status:403,headers:baseHeaders});
if(request.method==='GET')return new Response(null,{status:405,headers:{...baseHeaders,Allow:'POST'}});
if(request.method!=='POST')return new Response(null,{status:405,headers:{...baseHeaders,Allow:'POST'}});
if(!(request.headers.get('content-type')||'').includes('application/json'))return err(null,-32600,'Use application/json',415);
const accept=request.headers.get('accept')||'';if(!accept.includes('application/json')||!accept.includes('text/event-stream'))return err(null,-32600,'Accept must include application/json and text/event-stream',406);
const protocol=request.headers.get('MCP-Protocol-Version');if(protocol&&protocol!==VERSION)return err(null,-32600,'Unsupported protocol version',400);
const body=await request.text();if(new TextEncoder().encode(body).length>8192)return err(null,-32600,'Request too large. Do not send private packages.',413);
let msg;try{msg=JSON.parse(body)}catch{return err(null,-32700,'Parse error',400)}
if(!msg||Array.isArray(msg)||msg.jsonrpc!=='2.0'||typeof msg.method!=='string')return err(null,-32600,'Invalid request',400);
const id=msg.id??null;if(msg.id===undefined){if(msg.method.startsWith('notifications/'))return new Response(null,{status:202,headers:baseHeaders});return err(null,-32600,'Request id required',400)}
if(!['string','number'].includes(typeof id))return err(null,-32600,'Invalid request id',400);
let result;
switch(msg.method){
case 'initialize':result={protocolVersion:VERSION,capabilities:{tools:{listChanged:false},resources:{subscribe:false,listChanged:false}},serverInfo:{name:'portable-brain-public-guide',version:'0.1.5-preview'},instructions:'Public read-only guide. No account access, package upload, validation or task activation. Use only for preparing an export requested by the person.'};break;
case 'ping':result={};break;
case 'tools/list':result={tools:entries.map(e=>({name:e.name,description:e.description,inputSchema:{type:'object',properties:{},additionalProperties:false},annotations:{readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false}}))};break;
case 'tools/call':{const e=entries.find(e=>e.name===msg.params?.name);if(!e)return err(id,-32602,'Unknown tool');const a=msg.params?.arguments??{};if(!a||typeof a!=='object'||Array.isArray(a)||Object.keys(a).length)return err(id,-32602,'No arguments accepted. Do not send private content.');result={content:[{type:'text',text:ASSETS[e.file]}]};break;}
case 'resources/list':result={resources:entries.map(resource)};break;
case 'resources/templates/list':result={resourceTemplates:[]};break;
case 'resources/read':{const e=entries.find(e=>'portablebrain://public/'+e.file===msg.params?.uri);if(!e)return err(id,-32602,'Unknown public resource');result={contents:[{uri:resource(e).uri,mimeType:resource(e).mimeType,text:ASSETS[e.file]}]};break;}
default:return err(id,-32601,'Method not found');
}
return json({jsonrpc:'2.0',id,result});
}};
'''
(s/'_worker.js').write_text(code)
