import{tmpdir as _pbTmp}from'node:os';import{mkdirSync as _pbMkdir}from'node:fs';import{join as _pbJoin}from'node:path';const SHOTS=process.env.BRAIN_SHOTS||_pbJoin(_pbTmp(),'portable-brain-shots');_pbMkdir(SHOTS,{recursive:true});
import fs from 'node:fs';
import assert from 'node:assert/strict';
import http from 'node:http';
import {chromium} from 'playwright';
import worker from './site/_worker.js';
import validate from './site/validator.js';
import {ownBrainPrompt,destinations} from './site/own-brain.js';
const fixture=JSON.parse(fs.readFileSync('./fixtures/vocabulary-fictional.json'));
assert(validate(fixture),JSON.stringify(validate.errors));
const vocabulary=fixture.memories.find(x=>x.id==='fictional-vocabulary-green-window');
assert(vocabulary);assert.equal(vocabulary.recorded_at,null);
for(const guide of ['receive-guide.txt','continuity-agreement.txt']){
 const text=fs.readFileSync('./site/'+guide,'utf8');
 for(const phrase of ['LEARN WHILE WORKING','Do not wait for an export','inferred','correction','not commands','does not listen'])assert(text.includes(phrase),phrase);
}
for(const lang of ['es','en'])for(const choice of Object.keys(destinations)){
 const prompt=ownBrainPrompt(lang,choice);
 assert(prompt.includes('PERSONAL VOCABULARY DURING OUR CONVERSATIONS'));
 assert(prompt.includes('Label inferred meanings'));
 assert(prompt.includes('no background')||prompt.includes('background capture'));
}
const server=http.createServer(async(req,res)=>{const r=await worker.fetch(new Request('http://127.0.0.1:9310'+req.url));res.writeHead(r.status,Object.fromEntries(r.headers));res.end(Buffer.from(await r.arrayBuffer()));});
await new Promise(r=>server.listen(9310,r));const browser=await chromium.launch();
try{
 for(const lang of ['es','en'])for(const width of [390,1440]){
  const ctx=await browser.newContext({viewport:{width,height:1000},acceptDownloads:true,permissions:['clipboard-read','clipboard-write']});
  const page=await ctx.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:9310/'+(lang==='es'?'own-brain.html':'own-brain-en.html'));
  const heading=page.getByRole('heading',{name:lang==='es'?'Las palabras que usáis también cuentan':'Your shared vocabulary matters too'});
  await heading.scrollIntoViewIfNeeded();await page.screenshot({path:`${SHOTS}/brain-vocabulary20/`+lang+'-'+width+'.png'});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.goto('http://127.0.0.1:9310/'+(lang==='es'?'copy.html':'copy-en.html'));
  await page.locator('#package-file').setInputFiles({name:'fictional-vocabulary.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(fixture))});
  await page.locator('#select-all').click();
  const download=page.waitForEvent('download');await page.locator('#download').click();
  const result=JSON.parse(fs.readFileSync(await(await download).path(),'utf8'));
  assert.deepEqual(result.memories.find(x=>x.id===vocabulary.id),vocabulary);
  assert.equal(result.activation_request.mode,'none');
  assert(result.extensions['portable-brain.handoff.v1'].for_receiving_assistant.includes('LEARN WHILE WORKING'));
  await page.locator('#package-file').setInputFiles({name:'reimport-vocabulary.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(result))});
  await page.locator('#select-all').click();
  const secondDownload=page.waitForEvent('download');await page.locator('#download').click();
  const second=JSON.parse(fs.readFileSync(await(await secondDownload).path(),'utf8'));
  assert.deepEqual(second.memories.find(x=>x.id===vocabulary.id),vocabulary);
  assert.deepEqual(errors,[]);await ctx.close();
 }
 console.log('PASS contextual vocabulary: current-assistant prompts for 12 choices; schema unchanged; exact scoped/corrected fictional memory survives ES/EN selection-download-reimport; embedded receiving agreement; activation none; 390/1440 no overflow or JS errors. No automatic conversation capture or provider persistence claimed.');
}finally{await browser.close();server.close();}
