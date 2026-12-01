import type {GameState} from "../sim/types.js";
import {BANK_MAX_CENTS,BANK_TERMS,bankDebt,bankMonth,bankUnavailableReason,payBankOverdue,quoteBankLoan,takeBankLoan} from "../sim/bankLoan.js";

import type {BankRequest,BankResponse,BankView} from "./bankContracts.js";

const asCurrency=(cents:number):string=>(cents/100).toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
const closingDate=(month:number):string=>"Fechamento de "+String((month-1)%12+1).padStart(2,"0")+"/"+(1998+Math.floor((month-1)/12));

export function createBankPort(getState:()=>GameState){
 return {
  snapshot():BankView {
   const s=getState(),debt=bankDebt(s);
   return {month:bankMonth(s),unavailable:bankUnavailableReason(s),maximum:asCurrency(BANK_MAX_CENTS),
    debt:debt?{remaining:asCurrency(debt.remaining),overdue:debt.overdue?asCurrency(debt.overdue):null,
     next:debt.nextClosing===null?null:closingDate(debt.nextClosing)+" · "+asCurrency(debt.nextPayment),
     canPayOverdue:debt.canPayOverdue}:null};
  },
  request(request:BankRequest):BankResponse {
   const s=getState();
   if(request.action==="contract")return takeBankLoan(s,request.principal,request.term,request.firstClosing);
   if(request.action==="pay")return payBankOverdue(s);
   const offers=BANK_TERMS.flatMap(term=>{
    const offer=quoteBankLoan(s,request.principal,term);
    return offer?[{principal:offer.principal,term,firstClosing:offer.firstClosing,
     received:asCurrency(offer.principal),payment:asCurrency(offer.firstPayment),
     lastPayment:offer.lastPayment===offer.firstPayment?null:asCurrency(offer.lastPayment),
     total:asCurrency(offer.total),firstDue:closingDate(offer.firstClosing)}]:[];
   });
   return offers.length?{offers}:{message:bankUnavailableReason(s)??"Informe um valor entre R$ 1,00 e "+asCurrency(BANK_MAX_CENTS)+"."};
  }
 };
}
export type BankPort=ReturnType<typeof createBankPort>;
