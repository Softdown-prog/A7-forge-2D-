import test from 'node:test';
import assert from 'node:assert/strict';
import { applyRules, blobHash, sourceLayerPlugin } from './source_layers.mjs';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const original = 'pose(casting); ring(casting);';
const rule = { path: 'src/render.ts', sha: blobHash(original), edits: [{ from: 'ring(casting);', to: '' }] };

test('only declared drawing is removed, pose remains', () => {
  assert.equal(applyRules(original, rule), 'pose(casting); ');
});
test('reject source drift and ambiguous anchors', () => {
  assert.throws(() => applyRules(original+' ', rule), /hash mismatch/);
  assert.throws(() => applyRules(original, {...rule, edits:[{from:'casting',to:''}]}), /Non-unique/);
});
test('plugin refuses paths outside source and verifies all rules are used', async () => {
  const dir = await mkdtemp(join(tmpdir(),'source-layers-'));
  try {
    await mkdir(join(dir,'src'));
    await writeFile(join(dir,rule.path), original);
    await assert.rejects(sourceLayerPlugin(dir,[{...rule,path:'src/../render.ts'}]), /Invalid/);
    const plugin = await sourceLayerPlugin(dir,[rule]);
    let load,end;
    plugin.setup({onLoad:(_,fn)=>{load=fn;},onEnd:fn=>{end=fn;}});
    assert.equal(end({errors:[]}).errors.length,1);
    assert.equal(load({path:join(dir,rule.path)}).contents,'pose(casting); ');
    assert.equal(end({errors:[]}),undefined);
  } finally { await rm(dir,{recursive:true,force:true}); }
});
