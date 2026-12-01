export interface BankView {
 month:number;
 unavailable:string|null;
 maximum:string;
 debt:{remaining:string;overdue:string|null;next:string|null;canPayOverdue:boolean}|null;
}
export interface BankOfferView {
 principal:number;
 term:number;
 firstClosing:number;
 received:string;
 payment:string;
 lastPayment:string|null;
 total:string;
 firstDue:string;
}
export type BankRequest=
 | {action:"quote";principal:number}
 | {action:"contract";principal:number;term:number;firstClosing:number}
 | {action:"pay"};
export interface BankResponse {
 offers?:BankOfferView[];
 message?:string;
 ok?:boolean;
}
