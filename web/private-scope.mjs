// Configuration is an access boundary, not proof of consent or authorship.
const ID=/^[A-Za-z0-9._-]{1,80}$/,DIGEST=/^[a-f0-9]{64}$/;
export function parsePrivateOptions(args){
 const values=new Set(['--store','--package-id','--package-sha256']),switches=new Set(['--allow-export','--allow-receipts']),options={};
 for(let i=0;i<args.length;i++){
  const key=args[i];if(!values.has(key)&&!switches.has(key))throw Error('Unknown private MCP option.');
  if(Object.hasOwn(options,key))throw Error('Duplicate private MCP option.');
  if(switches.has(key)){options[key]=true;continue;}
  const value=args[++i];if(!value||value.startsWith('--'))throw Error('Missing private MCP option value.');options[key]=value;
 }
 if(!options['--store'])throw Error('Use --store with a dedicated private directory.');
 const packageId=options['--package-id'],digest=options['--package-sha256'];
 if(Boolean(packageId)!==Boolean(digest))throw Error('Package ID and SHA-256 must be supplied together.');
 if(packageId&&(!ID.test(packageId)||!DIGEST.test(digest)))throw Error('Invalid package scope.');
 if((options['--allow-export']||options['--allow-receipts'])&&!packageId)throw Error('Write scopes require a pinned package.');
 return {root:options['--store'],packageId,digest,allowExport:!!options['--allow-export'],allowReceipts:!!options['--allow-receipts']};
}
export function assertPackageScope(scope,id,packageValue,hash){
 if(!scope.packageId||typeof id!=='string'||id!==scope.packageId)throw Error('Package outside configured scope.');
 if(packageValue!==undefined&&hash(JSON.stringify(packageValue))!==scope.digest)throw Error('Package content differs from configured scope.');
   }
