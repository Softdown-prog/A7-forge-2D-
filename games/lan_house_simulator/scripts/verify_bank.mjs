import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {mkdir} from "node:fs/promises";
import {resolve} from "node:path";
import {chromium} from "playwright";
import {createGame,stepGame} from "../dist/js/sim/engine.js";
import {takeBankLoan} from "../dist/js/sim/bankLoan.js";
import {DAY_MINUTES,GAME_SAVE_KEY} from "../dist/js/sim/types.js";
import {dismissPrivacyNotice} from "./privacyNoticeTest.mjs";
import {taskControl} from "./management_navigation.mjs";

const output=resolve(process.argv[2]??"out/bank");
const server=spawn(process.execPath,[resolve(import.meta.dirname,"serve.mjs")],{stdio:["ignore","pipe","inherit"]});
const month=30*DAY_MINUTES;
let browser;
try{
 await new Promise((ready,fail)=>{
  server.stdout.once("data",ready);
  server.once("error",fail);
  server.once("exit",code=>fail(new Error("Servidor encerrou com código "+code)));
 });
 await mkdir(output,{recursive:true});
 browser=await chromium.launch({args:["--no-sandbox"]});

 for(const [width,scenario] of [[1440,"contract"],[360,"contract"],[360,"locked"],[360,"overdue"]]){
  const mobile=width<700;
  const state=createGame(102,"historical");
  if(scenario!=="locked")state.totalMinutes=2*month;
  if(scenario==="overdue"){
   assert.ok(takeBankLoan(state,174000,12,3).ok);
   state.expenses=state.cash-500;
   state.cash=500;
   state.totalMinutes=3*month-1;
   stepGame(state,1);
   state.revenue+=500;
   state.cash+=500;
  }
  const context=await browser.newContext({viewport:{width,height:920},isMobile:mobile,hasTouch:mobile});
  await context.addInitScript(({key,fixture})=>{
   if(!localStorage.getItem(key))localStorage.setItem(key,JSON.stringify(fixture));
   localStorage.setItem("lhs.sound","off");
  },{key:GAME_SAVE_KEY,fixture:state});
  const page=await context.newPage();
  const errors=[];
  page.on("pageerror",error=>errors.push(error.message));
  const press=locator=>mobile?locator.tap():locator.click();
  const readSave=()=>page.evaluate(key=>JSON.parse(localStorage.getItem(key)),GAME_SAVE_KEY);
  const bank=page.locator("#angular-bank-panel");
  const openBank=async()=>{
   await press(page.locator("#menu-continue"));
   await press(page.locator("#open-admin"));
   await press(page.locator('#angular-admin-area-navigation [data-angular-admin-tab="finance"]'));
   await press(taskControl(page,"finance","bank"));
   await bank.getByRole("heading",{name:"Banco",exact:true}).waitFor();
  };
  await page.goto("http://127.0.0.1:4173/");
  await dismissPrivacyNotice(page,mobile);
  await openBank();
  if(scenario==="locked"){
   assert.match(await bank.locator("#bank-unavailable").innerText(),/março de 1998/);
   assert.equal(await bank.locator("#bank-amount").count(),0);
  }else if(scenario==="overdue"){
   assert.match(await bank.locator("#bank-overdue").innerText(),/162,40/);
   await press(bank.locator("#bank-pay"));
   await bank.getByRole("status").filter({hasText:"Pagamento ao banco registrado"}).waitFor();
   const saved=await readSave();
   assert.equal(saved.bank.principalPaid,14500);
   assert.equal(saved.bank.loan.overduePrincipal,0);
   assert.match(await bank.locator("#bank-next-payment").innerText(),/04\/1998/);
  }else{
   await bank.locator("#bank-amount").fill("1740");
   await press(bank.getByRole("button",{name:"Simular empréstimo"}));
   await bank.getByRole("heading",{name:"24 parcelas"}).waitFor();
   assert.equal(await bank.getByRole("heading",{name:/^(6|12|24) parcelas$/}).count(),3);
   assert.equal((await readSave()).bank,undefined);
   await press(bank.getByRole("button",{name:"Escolher 12 parcelas"}));
   const confirm=bank.getByRole("button",{name:"Confirmar empréstimo"});
   await confirm.waitFor();
   assert.match(await bank.innerText(),/1\.948,80/);
   assert.match(await bank.innerText(),/Fechamento de 03\/1998/);
   await bank.locator(".bank-confirmation").screenshot({path:resolve(output,`bank-offer-${width}.png`)});
   await press(confirm);
   await bank.getByRole("status").filter({hasText:"Empréstimo contratado"}).waitFor();
   const saved=await readSave();
   assert.equal(saved.cash,2590);
   assert.equal(saved.revenue,0);
   assert.equal(saved.bank.borrowed,174000);
   await page.reload();
   await openBank();
   assert.match(await bank.locator("#bank-debt").innerText(),/1\.948,80/);
   assert.equal(await bank.locator("#bank-amount").count(),0);
   await press(taskControl(page,"finance","balance"));
   await press(page.locator("#balance-details summary"));
   await page.locator("#balance-financing").filter({hasText:/1\.740,00/}).waitFor();
   assert.equal(await page.locator("#balance-reconciliation").isVisible(),false);
  }
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+3));
  assert.deepEqual(errors,[]);
  await context.close();
  console.log(`Banco ${scenario} validado em ${width}px`);
 }
}finally{
 await browser?.close();
 server.kill();
}
