import type {BankPort} from "../application/bankPort.js";
import type {BankRequest,BankResponse,BankView} from "../application/bankContracts.js";

export function installBankPanel(doc:Document,port:BankPort,isActive:()=>boolean,onPayment:()=>void){
 const host=doc.getElementById("angular-bank-panel");
 let previous="";
 host?.addEventListener("lhs:bank-request",event=>{
  const detail=(event as CustomEvent<{request:BankRequest;response?:BankResponse}>).detail;
  if(!detail?.request||!isActive())return;
  detail.response=port.request(detail.request);
  if(detail.response.ok)onPayment();
 });
 return {render(){
  if(!host)return;
  const view=isActive()?port.snapshot():null;
  const key=JSON.stringify(view);
  if(key===previous)return;
  previous=key;
  host.dispatchEvent(new CustomEvent<BankView|null>("lhs:bank-updated",{detail:view}));
 }};
}
