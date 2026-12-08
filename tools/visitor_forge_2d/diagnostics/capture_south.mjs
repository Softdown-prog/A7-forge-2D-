// Capture the pinned Terrania procedural renderer, never a pre-rendered sprite.
import { mkdir, writeFile, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { createRequire } from 'node:module';
import { performance } from 'node:perf_hooks';

import { sourceLayerPlugin } from './source_layers.mjs';

const [sourceArg, outputArg, mode='original'] = process.argv.slice(2);
if (!sourceArg || !outputArg) throw Error('Usage: node capture_south.mjs TERRANIA OUTPUT');
const source = resolve(sourceArg), output = resolve(outputArg);
const require = createRequire(resolve(source, 'package.json'));
const { build } = require('esbuild');
const { chromium } = require('@playwright/test');
const manifest = JSON.parse(await readFile(new URL('./south-source-layers.json',import.meta.url),'utf8'));
if (manifest.contract !== 'A7_SOURCE_LAYER_RULES_V1' || (mode !== 'original' && !Object.hasOwn(manifest.variants,mode))) throw Error('Invalid capture mode');
const plugins = mode === 'original' ? [] : [await sourceLayerPlugin(source,manifest.variants[mode])];
const bundle = await build({
  plugins,
  stdin: { contents: [
    "import { renderRegionalCreature } from './src/render/regionalCreatures.ts';",
    "import { SOUTH_MONSTERS } from './src/monsters/south/index.ts';",
    "import { CREATURE_CATALOG } from './src/actors/CreatureCatalog.ts';",
    "globalThis.south = { renderRegionalCreature, SOUTH_MONSTERS, CREATURE_CATALOG };",
  ].join('\n'), resolveDir: source, loader: 'ts' },
  bundle: true, format: 'iife', write: false, logLevel: 'error',
});
await mkdir(output, { recursive: true });
const browser = await chromium.launch();
const results = [];
const expected = ['mire-hydra','dune-scorpion','solar-scarab','rotten-marsh-ent','poison-scout-toad','carrion-sandworm','sand-beetle','dune-rat','sand-goblin','desert-orc','clay-troll','dune-scout','oasis-elf','mirage-imp','horned-viper','carrion-vulture','cactus-sprout'];
try {
  const page = await browser.newPage();
  await page.route('**/*', route => route.abort());
  await page.setContent('<body></body>');
  await page.evaluate(() => { globalThis.Image = undefined; });
  await page.addScriptTag({ content: bundle.outputFiles[0].text });
  const actual = await page.evaluate(() => Object.keys(globalThis.south.SOUTH_MONSTERS).sort());
  if (JSON.stringify(actual) !== JSON.stringify([...expected].sort())) throw Error('South catalogue differs from pinned 17-monster fixture');
  for (const kind of expected) {
    const started = performance.now();
    try {
      const capture = await page.evaluate(kind => {
        const {renderRegionalCreature, CREATURE_CATALOG} = globalThis.south;
        const size = 256, cols = 4;
        const actions = ['idle','walk','attack'];
        const canvas = document.createElement('canvas');
        canvas.width = cols * size; canvas.height = actions.length * size;
        const ctx = canvas.getContext('2d');
        const frames = [], edgeFrames = [], blankFrames = [];
        for (let row=0; row<actions.length; row++) {
          for (let col=0; col<cols; col++) {
            const action = actions[row], x = col*size, y = row*size;
            ctx.save(); ctx.beginPath(); ctx.rect(x,y,size,size); ctx.clip();
            ctx.translate(x+size/2,y+205); ctx.scale(2.2,2.2);
            renderRegionalCreature(ctx, {kind,hp:CREATURE_CATALOG[kind].maxHp,
              id:'forge-batch:'+kind,moving:action==='walk'?1:0,
              motionPhase:col*Math.PI/2,casting:action==='attack'?(col+1)/4:0},
              0,0,col/4);
            ctx.restore();
            const data=ctx.getImageData(x,y,size,size).data;
            let opaque=0, edge=false;
            for(let py=0;py<size;py++) for(let px=0;px<size;px++){
              if(data[(py*size+px)*4+3]<128) continue;
              opaque++;
              if(px<3 || py<3 || px>=size-3 || py>=size-3) edge=true;
            }
            if(!opaque) blankFrames.push(action+':'+col);
            if(edge) edgeFrames.push(action+':'+col);
            frames.push({action,index:col,box:[x,y,x+size,y+size]});
          }
        }
        return {png:canvas.toDataURL('image/png').split(',')[1],
          layout:{contract:'A7_REFERENCE_LAYOUT_V1',inset:3,minArea:12,frames},
          edgeFrames,blankFrames};
      },kind);
      await writeFile(resolve(output,kind+'.png'),Buffer.from(capture.png,'base64'));
      await writeFile(resolve(output,kind+'.layout.json'),JSON.stringify(capture.layout,null,2)+'\n');
      results.push({id:kind,status:'captured',edgeFrames:capture.edgeFrames,blankFrames:capture.blankFrames,ms:Math.round(performance.now()-started)});
    } catch(error) {
      results.push({id:kind,status:'failed',error:String(error).slice(0,1000),ms:Math.round(performance.now()-started)});
    }
    await writeFile(resolve(output,'capture.json'),JSON.stringify({expected,results,captureMode:mode,sourceCommit:manifest.sourceCommit},null,2)+'\n');
  }
} finally { await browser.close(); }
