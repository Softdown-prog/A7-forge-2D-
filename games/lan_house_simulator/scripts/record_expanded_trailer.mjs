/**
 * Publicidade: captura o runtime real do jogo com uma partida demonstrativa.
 * Todas as construcoes/equipamentos sao adquiridos pelas regras do motor.
 * Cosméticos pagos nunca são concedidos por fixtures. A loja é filmada sem login.
 */
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdir, rename, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { createGame, isValidSave, pcCount, pcPosition } from '../dist/js/sim/engine.js';
import { DAY_MINUTES, GAME_SAVE_KEY } from '../dist/js/sim/types.js';
import { computerSeat } from '../dist/js/sim/route.js';
import { expandShop } from '../dist/js/sim/economy.js';
import { buyComputer } from '../dist/js/sim/shop/computers.js';
import { buyPrinter } from '../dist/js/sim/printService.js';
import { buyDiscCopier } from '../dist/js/sim/discCopy.js';
import { buildWall, wallCandidates } from '../dist/js/sim/walls.js';
import { buyFurniture } from '../dist/js/sim/shop/furniture.js';
import { dismissPrivacyNotice } from './privacyNoticeTest.mjs';
const out = resolve(process.argv[2] ?? 'out/lhs-trailer-expanded');
await mkdir(out, { recursive: true });
const state = createGame(21994, 'historical');
// Sessão de DEMONSTRAÇÃO do ano 2012, não representa um save adquirido em gameplay.
state.totalMinutes = (14 * 360) * DAY_MINUTES + 94;
state.cash = 250000;
state.reputation = 94;
state.inventory = { soda: 44, candy: 60, snacks: 45 };
state.linuxMailSeenIds = [
 'linux-forum-contact','linux-magazine-01','linux-magazine-02',
 'linux-magazine-03','linux-magazine-04','linux-magazine-05','linux-magazine-06',
 'linux-forum-ready'
];
state.linuxResearchStartedDay = 421;
state.linuxMagazineSubscriptionDay = 421;
state.linuxMagazineIssuesReceived = 6;
state.linuxMagazineLastDeliveryDay = 600;
const ok = (result,label) => {
 if (!result.ok) throw Error(label + ': ' + result.message);
};
ok(expandShop(state),'expandir 1');
ok(expandShop(state),'expandir 2');
ok(buyComputer(state,'linux-lab-99'),'bancada Linux');
ok(buyComputer(state,'linux-dev-99'),'estação Linux de programação');
ok(buyComputer(state),'PC Windows adicional 1');
ok(buyComputer(state),'PC Windows adicional 2');
ok(buyPrinter(state),'impressora');
ok(buyDiscCopier(state),'copiadora de discos');
for (const kind of ['plant','table','poster']) {
 const result = buyFurniture(state,kind);
 if (!result.ok) console.log('Decoração indisponível nesta planta: '+kind+' - '+result.message);
}
let partitions = 0;
for (const wall of wallCandidates(state)) {
 if (partitions >= 4) break;
 if (wall.y > 2 || wall.x < 1 || wall.x > 10) continue;
 if (buildWall(state,wall).ok) partitions++;
}
if (partitions < 1) console.log('Atenção: nenhuma divisória não-bloqueante construída; não afirmar divisórias em texto.');
const stations = pcCount(state);
if (stations < 7) throw Error('O salão não atingiu sete PCs');
for (const i of [0,1,3,4]) {
 const seat = computerSeat(pcPosition(i,state));
 state.customers.push({
  id:i+1,x:seat.x,y:seat.y,stage:'using',target:seat,route:[],
  costume:i===4?'female':'regular',pcIndex:i,usedMinutes:3,
  sessionMinutes:70,waitingMinutes:0,offlineWait:0,happy:true
 });
}
state.nextCustomerId=9;
if (!isValidSave(state)) throw Error('Partida demonstrativa inválida; recusar filmagem');
const server = spawn(process.execPath,[resolve(import.meta.dirname,'serve.mjs')],{
 stdio:['ignore','pipe','inherit']
});
let browser;
try {
 await new Promise((ready,fail)=>{
  server.stdout.once('data',ready);
  server.once('error',fail);
  server.once('exit',code=>fail(Error('Servidor encerrou: '+code)));
 });
 browser = await chromium.launch({headless:true,args:['--no-sandbox']});
 const errors=[];
 const createPage = async(videoDir) => {
  const context=await browser.newContext({
   viewport:{width:1280,height:850},deviceScaleFactor:1,
   recordVideo:{dir:videoDir,size:{width:1280,height:850}}
  });
  const page=await context.newPage();
  page.on('pageerror',e=>errors.push(String(e)));
  await page.route('**/online-config.json',route=>route.fulfill({
   contentType:'application/json',
   body:JSON.stringify({enabled:false,apiUrl:'https://offline.invalid',firebaseApiKey:''})
  }));
  return {context,page};
 };
 {
  const {context,page}=await createPage(out);
  await page.addInitScript(({key,save})=>{
   localStorage.setItem(key,JSON.stringify(save));
   localStorage.setItem('lhs.sound','off');
  },{key:GAME_SAVE_KEY,save:state});
  await page.goto('http://127.0.0.1:4173/',{waitUntil:'domcontentloaded'});
  await dismissPrivacyNotice(page);
  await page.locator('#menu-continue').click();
  await page.locator('#game-app').waitFor({state:'visible'});
  await page.locator('#game').scrollIntoViewIfNeeded();
  // Enquadramento de filmagem APENAS: amplia o Canvas nativo em tela sem tocar no motor.
  await page.addStyleTag({content:'#game{position:fixed!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important;max-width:none!important;max-height:none!important;z-index:2147483647!important;object-fit:contain!important;background:#132826!important}'});
  await page.waitForTimeout(1500);
  const image=await page.locator('#game').screenshot({type:'png'});
  if (image.length<15000) throw Error('Canvas de jogo suspeito');
  await writeFile(resolve(out,'expanded-gameplay-real.png'),image);
  await page.waitForTimeout(10200);
  const path=await page.video().path();
  await context.close();
  await rename(path,resolve(out,'expanded-gameplay-real.webm'));
 }
 {
  const {context,page}=await createPage(out);
  await page.goto('http://127.0.0.1:4173/',{waitUntil:'domcontentloaded'});
  await dismissPrivacyNotice(page);
  await page.locator('#menu-account').click();
  await page.locator('#player-account').waitFor({state:'visible'});
  await page.locator('[data-account-tab="catalog"]').click();
  const count=await page.locator('#account-catalog .account-item').count();
  if(count<6) throw Error('Catálogo de cosméticos incompleto: '+count);
  await page.screenshot({path:resolve(out,'cookies-store-real.png')});
  await page.waitForTimeout(3400);
  const path=await page.video().path();
  await context.close();
  await rename(path,resolve(out,'cookies-store-real.webm'));
 }
 if (errors.length) throw Error('Exceções no navegador: '+errors.join('; '));
 const report={year:2012,pcCount:stations,linuxModels:state.pcLinuxModels?.filter(Boolean),
  printer:!!state.printer,discCopier:!!state.discCopier,partitions,
  cosmeticEntitlementsGranted:false,catalogRecorded:true};
 await writeFile(resolve(out,'capture-report.json'),JSON.stringify(report,null,2));
 console.log('CAPTURE_OK '+JSON.stringify(report));
} finally {
 await browser?.close();
 server.kill('SIGTERM');
}
