/** Read-only stdio smoke for the actual Asset Forge checkout. */
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {repositoryRoot} from "./catalog.mjs";
import {A7_SCOPE} from "./scope-policy.mjs";
const root=repositoryRoot(process.cwd());
const calls=[["project_status",{}],["find_files",{query:"primitive_geometry_training.py"}],["plan_change",{query:"primitive_geometry_training"}],["review_diff",{}],["review_branch",{}],["read_file",{path:"AGENTS.md",line_count:1}]];
const requests=calls.map(([name,args],i)=>({jsonrpc:"2.0",id:i+1,method:"tools/call",params:{name,arguments:args}}));
const result=spawnSync(process.execPath,[fileURLToPath(new URL("./server.mjs",import.meta.url))],{cwd:root,encoding:"utf8",timeout:45000,maxBuffer:8*1024*1024,input:requests.map(x=>JSON.stringify(x)).join("\n")+"\n"});
assert.equal(result.status,0,result.stderr);
const replies=result.stdout.trim().split("\n").map(JSON.parse);
assert.equal(replies.length,calls.length);
const status=replies[0].result.structuredContent.result;
assert.equal(status.scope,A7_SCOPE);
assert.equal(status.writable,false);
assert.ok(status.files>0);
assert.ok(replies[1].result.structuredContent.result.some(f=>f.path.endsWith("/primitive_geometry_training.py")));
for(const reply of replies.slice(2,5)){
 assert.equal(reply.result.isError,true);
 assert.match(reply.result.content[0].text,/LHS-only/);
}
assert.equal(replies[5].result.isError,true);
console.log(JSON.stringify({ready:true,scope:status.scope,head:status.head,indexedFiles:status.files}));
