// References are source IDs already present in the package, or safe JSON-style paths.
// They account for declarations only, never recover excluded or inaccessible content.
export function requiredGapRefs(original){
 const refs=new Set();
 if(original.source.coverage!=='complete')refs.add('package:source.coverage');
 if(original.omissions?.length)refs.add('package:omissions');
 for(const s of original.extensions?.['portable-brain.read-audit.v1']?.sources||[])if(s.read_status!=='full'||s.source_form!=='original'||!s.inventory_complete||s.total_items===null||s.items.some(i=>i.disposition==='deferred'))refs.add(s.source_ref);
 for(const category of ['memories','instructions'])for(const i of original[category])if(i.recorded_at===null)refs.add('item:'+i.id+':recorded_at');
 for(const w of original.works){if(w.trigger.kind==='unknown')refs.add('item:'+w.id+':trigger');if(w.source_snapshot.observed_at===null)refs.add('item:'+w.id+':observed_at');}
 return [...refs];
}
export function checkReceiptCore(original,receipt,validate,hash){
 const issues=[],limits=['A matching receipt is a declaration, not proof of actual reading, transport, retention or absence of external effects.'];
 if(!validate(receipt))return{ok:false,issues:validate.errors.map(e=>(e.instancePath||'/')+': '+e.message),limits};
 if(receipt.package_id!==original.package_id)issues.push('package_id is not an exact case-sensitive match.');
 if(receipt.package_format_version!==original.format_version)issues.push('Package format version differs.');
 if(receipt.source_coverage!==original.source.coverage)issues.push('Receipt changed the source coverage declaration.');
 const expected=new Map();for(const category of['memories','instructions','works'])for(const item of original[category]){if(expected.has(item.id))issues.push('Duplicate ID in original package.');expected.set(item.id,{item,category})}
 const seen=new Set();for(const item of receipt.items){if(seen.has(item.id))issues.push('Duplicate receipt ID: '+item.id);seen.add(item.id);const ref=expected.get(item.id);if(!ref){issues.push('Receipt ID not in original package: '+item.id);continue}if(item.category!==ref.category)issues.push('Wrong category: '+item.id);const state=ref.category==='works'?ref.item.source_snapshot.status:(original.extensions?.['portable-brain.context-review.v1']?.[item.id]?.status||'unknown');if(item.declared_state!==state)issues.push('Changed declared state: '+item.id);if(ref.category==='works'){if(item.text_sha256!==null)issues.push('Work receipt must not claim a context text hash: '+item.id)}else if(item.text_sha256===null)limits.push('Exact-text hash not calculated by recipient: '+item.id);else if(item.text_sha256!==hash(ref.item.text))issues.push('Text hash differs from exact original UTF-8 text: '+item.id);if(receipt.reading_scope==='full_package'&&item.review_status!=='read')issues.push('Full-package reading conflicts with unread/unsupported item: '+item.id)}
 for(const id of expected.keys())if(!seen.has(id))issues.push('Original item missing from receipt: '+id);
 if(receipt.reading_scope==='unread'&&receipt.items.some(i=>i.review_status==='read'))issues.push('Unread reading scope conflicts with read items.');
 const reported=new Set(receipt.missing.map(m=>m.source_ref));
 for(const ref of requiredGapRefs(original))if(!reported.has(ref))issues.push('Known gap reference missing from receipt: '+ref);
 if(receipt.reading_scope==='partial'&&receipt.items.every(i=>i.review_status==='read')&&!reported.has('package:unread_sections'))issues.push('Partial reading scope with all items read needs a package:unread_sections explanation.');
 if(receipt.retention.scope==='unverified')limits.push('Retention scope has not been established.');
 if(receipt.input_route==='mcp')limits.push('MCP input is recipient-declared. This comparison does not verify a connector invocation or provider-native retention.');
 if(receipt.input_route==='mixed'||receipt.input_route==='unknown')limits.push('File-only receipt cannot be inferred from the declared input route.');
 return{ok:!issues.length,issues,limits};
                                                       }
