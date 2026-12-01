import test from "node:test";
import assert from "node:assert/strict";
import {createGame,isValidSave,stepGame} from "../dist/js/sim/engine.js";
import {DAY_MINUTES} from "../dist/js/sim/types.js";
import {GAME_END_DAY} from "../dist/js/sim/mailCalendar.js";
import {bankDebt,payBankOverdue,quoteBankLoan,takeBankLoan} from "../dist/js/sim/bankLoan.js";
import {financialSnapshot,monthlyClosingSnapshot} from "../dist/js/sim/financialClarity.js";
import {monthlyBills} from "../dist/js/sim/economy.js";
import {parseImportedSave,serializeSave} from "../dist/js/sim/saveTransfer.js";

const MONTH=30*DAY_MINUTES;
const money=n=>Math.round(n*100)/100;
function openBank(mode="historical"){
 const state=createGame(45,mode);
 state.totalMinutes=2*MONTH;
 return state;
}
function finishMonth(state,month){
 state.totalMinutes=month*MONTH-1;
 stepGame(state,1);
}

test("banco abre em março de 1998 e cotação informa parcelas, custo e primeiro vencimento sem mutar a partida",()=>{
 const state=openBank();
 state.totalMinutes--;
 assert.equal(quoteBankLoan(state,174000,12),null);
 stepGame(state,1);
 const before=JSON.stringify(state);
 assert.deepEqual(quoteBankLoan(state,174000,12),{
  principal:174000,term:12,total:194880,firstPayment:16240,lastPayment:16240,firstClosing:3
 });
 for(const term of [6,12,24])assert.ok(quoteBankLoan(state,3000000,term));
 for(const principal of [NaN,Infinity,-100,99,100.5,3000001])assert.equal(quoteBankLoan(state,principal,6),null);
 assert.equal(quoteBankLoan(state,3000000,36),null);
 assert.equal(takeBankLoan(state,174000,12,2).ok,false);
 assert.equal(JSON.stringify(state),before);
 state.totalMinutes=(GAME_END_DAY/30-7)*MONTH;
 assert.ok(quoteBankLoan(state,100,6));
 assert.equal(quoteBankLoan(state,100,12),null);
 state.totalMinutes+=MONTH;
 assert.equal(quoteBankLoan(state,100,6),null);
});

test("o contrato credita uma vez, provisiona a parcela e paga capital e juros separadamente",()=>{
 let state=openBank("classic");
 const quote=quoteBankLoan(state,60001,6);
 assert.equal(takeBankLoan(state,quote.principal,quote.term,quote.firstClosing).ok,true);
 assert.equal(takeBankLoan(state,quote.principal,quote.term,quote.firstClosing).ok,false);
 assert.equal(state.cash,1450.01);
 assert.equal(state.revenue,0);
 assert.equal(financialSnapshot(state).netResult,0);
 assert.equal(financialSnapshot(state).differenceCents,0);
 assert.equal(monthlyClosingSnapshot(state).provision,money(monthlyBills(state)+quote.firstPayment/100));
 // Account for funds already earned by the business during this fixture.
 state.cash+=5000;
 state.revenue+=5000;
 for(let month=3;month<=8;month++){
  const before=state.cash;
  finishMonth(state,month);
  assert.equal(money(before-state.cash-state.lastPaidMonthlyBill.total),
   (month===8?quote.lastPayment:quote.firstPayment)/100);
  assert.equal(financialSnapshot(state).differenceCents,0);
  assert.equal(isValidSave(state),true);
  state=parseImportedSave(serializeSave(state));
 }
 assert.equal(bankDebt(state),null);
 assert.equal(state.bank.principalPaid,60001);
 assert.equal(money(state.expenses-6*(270+110+75)),(quote.total-quote.principal)/100);
 assert.ok(quoteBankLoan(state,100,6));
});

test("parcelas sem caixa entram em atraso, acumulam juros no mês seguinte e podem ser regularizadas",()=>{
 let state=openBank();
 assert.equal(takeBankLoan(state,3000000,24,3).ok,true);
 // The capital was invested before the first installment.
 state.expenses=state.cash-500;
 state.cash=500;
 finishMonth(state,3);
 assert.equal(bankDebt(state).overdue,155000);
 assert.equal(bankDebt(state).nextPayment,155000);
 assert.equal(state.bank.principalPaid,0);
 const before=JSON.stringify(state);
 assert.equal(payBankOverdue(state).ok,false);
 assert.equal(JSON.stringify(state),before);
 state=parseImportedSave(serializeSave(state));
 finishMonth(state,4);
 assert.equal(bankDebt(state).overdue,311550);
 state.cash+=4000;
 state.revenue+=4000;
 const balance=state.cash,expenses=state.expenses;
 assert.equal(payBankOverdue(state).ok,true);
 assert.equal(money(balance-state.cash),3115.50);
 assert.equal(money(state.expenses-expenses),615.50);
 assert.equal(state.bank.principalPaid,250000);
 assert.equal(bankDebt(state).overdue,0);
 assert.equal(bankDebt(state).nextClosing,5);
 assert.equal(financialSnapshot(state).differenceCents,0);
 assert.equal(payBankOverdue(state).ok,false);
 assert.equal(isValidSave({...state,bank:{...state.bank,principalPaid:0}}),false);
 assert.equal(isValidSave({...state,bank:{...state.bank,loan:{...state.bank.loan,billed:3}}}),false);
});
