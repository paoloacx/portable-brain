import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createHash,randomUUID} from 'node:crypto';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {checkReceiptCore} from './receipt-core.mjs';
import {mcpReceiptSchema} from './receipt-schemas.mjs';
const ajv=new Ajv2020({allErrors:true,strict:true,strictTypes:false});addFormats(ajv);
const schema=JSON.parse(fs.readFileSync(new URL('./site/portable-brain.schema.json',import.meta.url)));
export const receiptSchema=mcpReceiptSchema;
const validPackage=ajv.compile(schema),validReceipt=ajv.compile(receiptSchema);
export const sha=s=>createHash('sha256').update(s,'utf8').digest('hex');
const MAX=5*1024*1024,ID=/^[A-Za-z0-9._-]{1,80}$/;
function clean(value){const text=JSON.stringify(value);if(Buffer.byteLength(text)>MAX)throw Error('Payload exceeds 5 MB.');JSON.parse(text,(key,val)=>{if(['__proto__','constructor','prototype'].includes(key))throw Error('Unsafe key.');return val});return text;}
export function validatePackage(p){clean(p);if(!validPackage(p))throw Error('Package schema validation failed.');if(p.activation_request.mode!=='none'||p.activation_request.work_ids.length||p.activation_request.block_ids.length||p.activation_request.exclude_work_ids.length)throw Error('Only inactive packages accepted.');const items=[...p.instructions,...p.memories,...p.works];if(items.length+p.blocks.length>2000)throw Error('Too many items.');const ids=new Set();for(const i of [...items,...p.blocks]){if(ids.has(i.id))throw Error('Duplicate item ID.');ids.add(i.id);if(i.privacy==='local_only')throw Error('local_only items cannot be disclosed through MCP.');}return p;}
export class PrivateStore{
 constructor(root){this.root=path.resolve(root);if(this.root===path.parse(this.root).root)throw Error('A dedicated store directory is required.');const home=os.homedir();if(this.root===home||home.startsWith(this.root+path.sep))throw Error('The store must not be the home directory or one of its parents.');if(this.root===path.resolve(os.tmpdir()))throw Error('The store must be a dedicated directory, not the shared temporary directory.');fs.mkdirSync(this.root,{recursive:true,mode:0o700});const st=fs.lstatSync(this.root);if(st.isSymbolicLink()||!st.isDirectory())throw Error('Store must be a real directory.');if(process.platform!=='win32'&&(st.mode&0o077))throw Error('Store directory must have mode 0700.');this.recoverLinkedPending();}
 recoverLinkedPending(){let changed=false;const files=fs.readdirSync(this.root);for(const name of files.filter(n=>/^\.pending-[0-9a-f-]{36}$/.test(n))){const pending=path.join(this.root,name),st=fs.lstatSync(pending);if(!st.isFile()||st.nlink!==2)continue;const target=files.find(n=>/^[0-9a-f]{64}\.(package|receipt)\.json$/.test(n)&&(()=>{const t=fs.lstatSync(path.join(this.root,n));return t.isFile()&&t.dev===st.dev&&t.ino===st.ino})());if(target){fs.unlinkSync(pending);changed=true;}}if(changed){const d=fs.openSync(this.root,'r');try{fs.fsyncSync(d)}finally{fs.closeSync(d)}}}
 file(id,kind){if(!ID.test(id)||!['package','receipt'].includes(kind))throw Error('Invalid ID or kind.');return path.join(this.root,`${sha(id)}.${kind}.json`);}
 read(id,kind){const f=this.file(id,kind),fd=fs.openSync(f,fs.constants.O_RDONLY|fs.constants.O_NOFOLLOW);try{const st=fs.fstatSync(fd);if(!st.isFile()||st.size>MAX+2048||st.nlink!==1||(process.platform!=='win32'&&(st.mode&0o077)))throw Error('Unsafe store entry.');const text=fs.readFileSync(fd,'utf8'),record=JSON.parse(text);if(record.store_format!=='portable-brain-private-store.v1'||typeof record.sha256!=='string'||sha(clean(record.value))!==record.sha256)throw Error('Stored record integrity check failed.');return record.value;}finally{fs.closeSync(fd)}}
 put(id,kind,value){const f=this.file(id,kind),text=clean(value);try{const prev=this.read(id,kind);if(JSON.stringify(prev)!==text)throw Error('Existing ID has different content; no overwrite.');return {created:false,sha256:sha(text)};}catch(e){if(e.code!=='ENOENT')throw e;}
 const stored=JSON.stringify({store_format:'portable-brain-private-store.v1',sha256:sha(text),value});const tmp=path.join(this.root,`.pending-${randomUUID()}`);try{const fd=fs.openSync(tmp,'wx',0o600);try{fs.writeFileSync(fd,stored);fs.fsyncSync(fd);}finally{fs.closeSync(fd)}fs.linkSync(tmp,f);try{fs.unlinkSync(tmp)}catch(e){if(e.code!=='ENOENT')throw e}const d=fs.openSync(this.root,'r');try{fs.fsyncSync(d)}finally{fs.closeSync(d)}}finally{if(fs.existsSync(tmp))fs.unlinkSync(tmp)}return {created:true,sha256:sha(text)};}
 stage(p){validatePackage(p);return {package_id:p.package_id,...this.put(p.package_id,'package',p),retention:'local_private_store',activation:'none',provider_memory:'unverified'};}
 package(id){const p=this.read(id,'package');validatePackage(p);return p;}
 receipt(id,r){const p=this.package(id);const check=checkReceiptCore(p,r,validReceipt,sha);if(!check.ok)throw Error('Receipt mismatch: '+check.issues.join('; '));return {package_id:id,...this.put(id,'receipt',r),check,retention:'local_private_store',provider_memory:'unverified'};}
}
