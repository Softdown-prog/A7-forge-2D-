import test from "node:test";
import assert from "node:assert/strict";
import {A7_SCOPE,LHS_SCOPE,defaultScope,requireLhsIndex} from "./scope-policy.mjs";

test("A7 default uses the tracked Forge manifest, even with legacy files",()=>{
 assert.equal(defaultScope([A7_SCOPE+"/pyproject.toml"]),A7_SCOPE);
 assert.equal(defaultScope([LHS_SCOPE+"/package.json",A7_SCOPE+"/pyproject.toml"]),A7_SCOPE);
});
test("LHS manifest retains old default; unknown layout requires explicit scope",()=>{
 assert.equal(defaultScope([LHS_SCOPE+"/package.json"]),LHS_SCOPE);
 assert.throws(()=>defaultScope(["README.md"]),/--scope/);
});
test("LHS tools reject A7 and partial scopes",()=>{
 for(const scope of [A7_SCOPE,".",LHS_SCOPE+"/src"]){
  assert.throws(()=>requireLhsIndex({scope,files:[{path:A7_SCOPE+"/src/a.py"}]}),/LHS-only/);
 }
 assert.throws(()=>requireLhsIndex({scope:LHS_SCOPE+"/src",files:[{path:LHS_SCOPE+"/src/a.ts"}]}),/LHS-only/);
 for(const scope of [".",LHS_SCOPE]){
  assert.doesNotThrow(()=>requireLhsIndex({scope,files:[{path:LHS_SCOPE+"/src/a.ts"}]}));
 }
});
