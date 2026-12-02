import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {supportedReceiptSchema} from './receipt-schemas.mjs';
import {checkReceiptCore,requiredGapRefs} from './receipt-core.mjs';
export {requiredGapRefs};
const ajv=new Ajv2020({allErrors:true,strict:true,strictTypes:false});addFormats(ajv);
const validate=ajv.compile(supportedReceiptSchema);
const hash=text=>createHash('sha256').update(text,'utf8').digest('hex');
export const checkReceipt=(original,receipt)=>checkReceiptCore(original,receipt,validate,hash);
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){try{const original=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),receipt=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));const result=checkReceipt(original,receipt);console.log(JSON.stringify(result,null,2));if(!result.ok)process.exitCode=1}catch(e){console.error(e.message);process.exitCode=1}}
