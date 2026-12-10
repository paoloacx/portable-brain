import worker from './site/_worker.js';
import assert from 'node:assert/strict';
const url='https://example.test/mcp';
const h={'content-type':'application/json',accept:'application/json, text/event-stream'};
async function call(method,params={},id=1,headers={}){const r=await worker.fetch(new Request(url,{method:'POST',headers:{...h,...headers},body:JSON.stringify({jsonrpc:'2.0',id,method,params})}));return {r,b:await r.json()}}
let c=await call('initialize',{protocolVersion:'2025-11-25',capabilities:{},clientInfo:{name:'test',version:'1'}});assert.equal(c.b.result.protocolVersion,'2025-11-25');
c=await call('tools/list');assert.equal(c.b.result.tools.length,5);
for(const t of c.b.result.tools){const x=await call('tools/call',{name:t.name});assert.equal(x.b.result.content[0].type,'text');assert.ok(x.b.result.content[0].text.length>100)}
c=await call('resources/list');assert.equal(c.b.result.resources.length,5);
for(const resource of c.b.result.resources){let x=await call('resources/read',{uri:resource.uri});assert.ok(x.b.result.contents[0].text.length>100)}
c=await call('tools/call',{name:'get_export_guide',arguments:{private:'fictional sentinel'}});assert.equal(c.b.error.code,-32602);
c=await call('tools/call',{name:'wrong'});assert.equal(c.b.error.code,-32602);
c=await call('nothing');assert.equal(c.b.error.code,-32601);
let r=await worker.fetch(new Request(url,{method:'POST',headers:{...h,Origin:'https://evil.invalid'},body:'{}'}));assert.equal(r.status,403);
r=await worker.fetch(new Request(url));assert.equal(r.status,405);
r=await worker.fetch(new Request(url,{method:'POST',headers:h,body:JSON.stringify({jsonrpc:'2.0',method:'notifications/initialized'})}));assert.equal(r.status,202);
r=await worker.fetch(new Request(url,{method:'POST',headers:h,body:'invalid'}));assert.equal(r.status,400);
r=await worker.fetch(new Request(url,{method:'POST',headers:{...h,'MCP-Protocol-Version':'unknown'},body:'{}'}));assert.equal(r.status,400);
r=await worker.fetch(new Request(url,{method:'POST',headers:h,body:'x'.repeat(8193)}));assert.equal(r.status,413);
for(const path of ['/','/style.css','/app.js','/export-guide.txt','/portable-brain.schema.json','/example.json','/privacy.html','/receipt.html','/receipt-en.html','/receipt-app.js','/receipt.css','/receipt.schema.json','/receipt-guide.txt','/facil.html','/easy.html','/easy.css','/easy.js','/diff.html','/diff-en.html','/diff.css','/diff.js','/brain-zip.js','/copy-helpers.js','/robots.txt','/sitemap.xml']){r=await worker.fetch(new Request('https://example.test'+path));assert.equal(r.status,200,path);assert.ok(r.headers.get('Strict-Transport-Security'));assert.equal(r.headers.get('X-Frame-Options'),'DENY');assert.ok(r.headers.get('Permissions-Policy'))}
r=await worker.fetch(new Request('https://example.test/no-such'));assert.equal(r.status,404);
// CSP y analítica: las pantallas locales no permiten red; las páginas medidas sí, y solo con consentimiento.
const LOCAL=['/copy.html','/copy-en.html','/receipt.html','/receipt-en.html','/consult.html','/consult-en.html','/facil.html','/easy.html','/diff.html','/diff-en.html'];
const MEASURED_PAGES=['/','/en.html','/move.html','/move-en.html','/own-brain.html','/own-brain-en.html','/privacy.html','/privacy-en.html'];
for(const path of LOCAL){
 const res=await worker.fetch(new Request('https://example.test'+path));const csp=res.headers.get('Content-Security-Policy')||'';const html=await res.text();
 assert.equal(res.status,200,path);
 assert.ok(csp.includes("connect-src 'none'"),'Pantalla local sin connect-src none: '+path);
 assert.ok(!csp.includes('googletagmanager'),'Analítica permitida en pantalla local: '+path);
 assert.ok(!html.includes('/analytics.js'),'Etiqueta de analítica en pantalla local: '+path);
}
for(const path of MEASURED_PAGES){
 const res=await worker.fetch(new Request('https://example.test'+path));const csp=res.headers.get('Content-Security-Policy')||'';const html=await res.text();
 assert.equal(res.status,200,path);
 assert.ok(csp.includes('https://www.googletagmanager.com'),'Página medida sin CSP de analítica: '+path);
 assert.ok(csp.includes("default-src 'self'"),'CSP base ausente: '+path);
 assert.ok(html.includes('/analytics.js'),'Página medida sin etiqueta de analítica: '+path);
}
console.log('Worker functional, read-only, protocol, rejection, static route and CSP/analytics checks passed');
