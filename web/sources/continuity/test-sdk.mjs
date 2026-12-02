fs.mkdirSync('./test-output',{recursive:true});
import fs from 'node:fs';
import http from 'node:http';
import worker from './site/_worker.js';
import {Client} from '@modelcontextprotocol/sdk/client/index.js';
import {StreamableHTTPClientTransport} from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import assert from 'node:assert/strict';
const server=http.createServer(async(req,res)=>{const chunks=[];for await(const c of req)chunks.push(c);const r=await worker.fetch(new Request('http://127.0.0.1:9193'+req.url,{method:req.method,headers:req.headers,...(req.method==='POST'?{body:Buffer.concat(chunks)}:{})}));res.writeHead(r.status,Object.fromEntries(r.headers));res.end(Buffer.from(await r.arrayBuffer()))});
await new Promise(resolve=>server.listen(9193,'127.0.0.1',resolve));
const client=new Client({name:'portable-brain-compatibility-check',version:'1.0'});
try{await client.connect(new StreamableHTTPClientTransport(new URL('http://127.0.0.1:9193/mcp')));const tools=await client.listTools();assert.equal(tools.tools.length,5);const guide=await client.callTool({name:'get_export_guide',arguments:{}});assert.ok(guide.content[0].text.includes('PREPARE A COPY'));const resources=await client.listResources();assert.equal(resources.resources.length,5);const r=await client.readResource({uri:resources.resources[0].uri});assert.ok(r.contents[0].text);console.log('Official MCP SDK client: initialize/list tools/call guide/list resources/read resource passed');await client.close()}finally{server.close()}
