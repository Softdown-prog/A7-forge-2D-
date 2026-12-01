import {ChangeDetectionStrategy,Component,OnDestroy,OnInit,inject,ElementRef,signal} from '@angular/core';
import type {BankOfferView,BankRequest,BankResponse,BankView} from '../../src/application/bankContracts.js';

@Component({
 selector:'lhs-bank-panel',standalone:true,
 templateUrl:'./templates/bank-panel.html',styleUrl:'./bank-panel.css',
 changeDetection:ChangeDetectionStrategy.OnPush
})
export class BankPanelComponent implements OnInit,OnDestroy{
 private readonly host=inject<ElementRef<HTMLElement>>(ElementRef).nativeElement;
 readonly view=signal<BankView|null>(null);
 readonly offers=signal<BankOfferView[]>([]);
 readonly selected=signal<BankOfferView|null>(null);
 readonly message=signal('');

 private readonly update=(event:Event):void=>{
  const current=(event as CustomEvent<BankView|null>).detail;
  const previous=this.view();
  this.view.set(current);
  if(current?.month!==previous?.month||current?.unavailable!==previous?.unavailable)this.clearOffers();
 };

 ngOnInit():void {this.host.addEventListener('lhs:bank-updated',this.update);}
 ngOnDestroy():void {this.host.removeEventListener('lhs:bank-updated',this.update);}

 private request(request:BankRequest):BankResponse {
  const detail:{request:BankRequest;response?:BankResponse}={request};
  this.host.dispatchEvent(new CustomEvent('lhs:bank-request',{detail}));
  return detail.response??{message:'O banco está indisponível agora.'};
 }

 clearOffers():void {
  this.offers.set([]);
  this.selected.set(null);
  this.message.set('');
 }

 simulate(event:Event,amount:number):void {
  event.preventDefault();
  this.clearOffers();
  const response=this.request({action:'quote',principal:Math.round(amount*100)});
  this.offers.set(response.offers??[]);
  this.message.set(response.message??'');
 }

 confirm():void {
  const offer=this.selected();
  if(!offer)return;
  const {principal,term,firstClosing}=offer;
  const response=this.request({action:'contract',principal,term,firstClosing});
  this.clearOffers();
  this.message.set(response.message??'');
 }

 pay():void {
  const response=this.request({action:'pay'});
  this.message.set(response.message??'');
 }
}
