import test from 'node:test';
import assert from 'node:assert/strict';
import {randomBytes} from 'node:crypto';
import {spawn} from 'node:child_process';
import {createServer} from 'node:net';
import {setTimeout as delay} from 'node:timers/promises';
import pg from 'pg';
import {createPostgresDocuments,postgresFieldValue} from '../postgres-documents.mjs';
import {importPostgresData} from '../import-postgres-data.mjs';
import {firestoreJson} from '../firestore-export.mjs';
import {createPayments} from '../payments.mjs';
import {requireRevision} from '../domain.mjs';
import {DONATE_PACKAGES} from '../../donate-packages.mjs';

const connection=process.env.LHS_TEST_DATABASE_URL;
if(!connection)throw Error('LHS_TEST_DATABASE_URL deve apontar para um PostgreSQL descartável.');

async function setup(t) {
 const schema='lhs_test_'+randomBytes(6).toString('hex');
 const url=new URL(connection);
 url.searchParams.set('options','-c search_path='+schema);
 const admin=new pg.Client({connectionString:connection});
 await admin.connect();
 await admin.query('CREATE SCHEMA '+schema);
 const client=new pg.Client({connectionString:url.href});
 const db=createPostgresDocuments(url.href);
 t.after(async()=>{await Promise.all([db.terminate(),client.end()]);await admin.query('DROP SCHEMA '+schema+' CASCADE');await admin.end();});
 await client.connect();
 return {client,db,url};
}

test('import preserves child-only rows and chronological history, fails closed and never overwrites',async t=>{
 const {client,db}=await setup(t);
 await assert.rejects(db.check(),{code:'42P01'});
 async function* broken(){yield [['accounts'],'u',{cookiesBalance:50}];throw Error('Origem indisponível');}
 await assert.rejects(importPostgresData(client,broken()),/Origem indisponível/);
 await assert.rejects(db.check(),{code:'42P01'});
 const date=new Date('2026-01-03T00:00:00Z');
 assert.equal(await importPostgresData(client,[
  [['accounts'],'u',{cookiesBalance:50,cookiesBalanceSandbox:25}],
  [['accounts','u','ledger'],'x',{type:'item',delta:-5,at:firestoreJson(date)}],
  [['accounts','u','ledger'],'z',{type:'payment',delta:50,at:'2026-01-01T00:00:00.000Z'}],
  [['accounts','child-only','slots'],'main',{revision:'kept',backup:{object:'kept-file'}}]
 ]),4);
 await db.check();
 await assert.rejects(importPostgresData(client,[]),/vazio/);
 const u=db.collection('accounts').doc('u');
 assert.deepEqual((await u.get()).data(),{cookiesBalance:50,cookiesBalanceSandbox:25});
 assert.equal((await u.collection('ledger').orderBy('at','desc').limit(1).get()).docs[0].id,'x');
 assert.deepEqual((await u.collection('ledger').where('type','==','item').get()).docs.map(x=>x.id),['x']);
 assert.equal((await db.collection('accounts').doc('child-only').collection('slots').doc('main').get()).data().revision,'kept');
});

test('concurrent quota updates and stale saves cannot overwrite a successful commit',async t=>{
 const {client,db}=await setup(t);
 await importPostgresData(client,[]);
 const q=db.collection('rateLimits').doc('u');
 await Promise.all(Array.from({length:12},()=>db.runTransaction(async tx=>{
  const previous=(await tx.get(q)).data()?.count??0;
  tx.set(q,{count:previous+1});
 })));
 assert.equal((await q.get()).data().count,12);
 const slot=db.collection('accounts').doc('u').collection('slots').doc('main');
 const results=await Promise.allSettled(['r1','r2'].map(revision=>db.runTransaction(async tx=>{
  const old=(await tx.get(slot)).data();
  requireRevision(old?.revision??null,null);
  tx.set(slot,{revision});
 })));
 assert.equal(results.filter(x=>x.status==='fulfilled').length,1);
 assert.equal(results.find(x=>x.status==='rejected').reason.status,409);
});

test('payment approval, duplicate delivery and refund use the real PostgreSQL transaction',async t=>{
 const {client,db}=await setup(t);
 await importPostgresData(client,[]);
 let calls=0;
 const service=createPayments({db,FieldValue:postgresFieldValue,packages:DONATE_PACKAGES,sandbox:false,
  apiUrl:'https://api.example',siteUrl:'https://site.example',sellerId:'7',applicationId:'8',
  mp:async()=>{calls++;return {id:'pref',init_point:'https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=p'};}});
 const order=await service.createOrder('u','donate-5','key');
 assert.deepEqual(await service.createOrder('u','donate-5','key'),order);
 assert.equal(calls,1);
 const p={id:123,collector_id:7,application_id:8,live_mode:true,currency_id:'BRL',transaction_amount:5,
  status:'approved',external_reference:order.id,date_last_updated:'2026-10-17T20:00:00Z'};
 await Promise.all([service.applyPayment(p),service.applyPayment(p)]);
 const user=db.collection('accounts').doc('u');
 assert.equal((await user.get()).data().cookiesBalance,50);
 const refund={...p,status:'refunded',date_last_updated:'2026-10-18T20:00:00Z'};
 await service.applyPayment(refund);
 await service.applyPayment(refund);
 assert.equal((await user.get()).data().cookiesBalance,0);
 assert.equal((await user.collection('ledger').get()).docs.length,2);
 assert.equal((await service.listOrders('u')).length,1);
 assert.equal((await service.listOrders('other')).length,0);
});

test('canonical Express API boots over the imported PostgreSQL, with authentication and checkout still guarded',async t=>{
 const {client,url}=await setup(t);
 await importPostgresData(client,[]);
 const probe=createServer();
 await new Promise(resolve=>probe.listen(0,'127.0.0.1',resolve));
 const port=probe.address().port;
 await new Promise(resolve=>probe.close(resolve));
 const app=spawn(process.execPath,['backend/server.mjs'],{cwd:new URL('../..',import.meta.url),
  env:{PATH:process.env.PATH,PORT:String(port),LHS_DATA_STORE:'postgres',LHS_DATABASE_URL:url.href,
   GOOGLE_CLOUD_PROJECT:'lhs-test',SAVES_BUCKET:'lhs-test-private',PAYMENTS_ENABLED:'false'},
  stdio:['ignore','ignore','pipe']});
 let log='';
 app.stderr.on('data',chunk=>{log+=chunk.toString();});
 t.after(()=>app.kill());
 const root='http://127.0.0.1:'+port;
 let response;
 for(let attempt=0;attempt<100;attempt++){
  if(app.exitCode!==null)throw Error(log);
  try{response=await fetch(root+'/health');break;}catch{await delay(50);}
 }
 assert.equal(response?.status,200,log);
 assert.deepEqual(await response.json(),{ok:true,service:'lhs-backend',paymentsEnabled:false});
 assert.equal((await fetch(root+'/v1/account')).status,401);
 assert.equal((await fetch(root+'/webhooks/mercadopago',{method:'POST'})).status,503);
});

test('PostgreSQL identity: signup, verification, session restoration, logout and password reset',async t=>{
 const {client,db,url}=await setup(t);
 await importPostgresData(client,[]);
 const {createPostgresAuth}=await import('../postgres-auth.mjs');
 const {migratePostgresAuth}=await import('../migrate-postgres-auth.mjs');
 const site='https://lhs.example',api='https://api.example';
 const emails=[];
 const auth=await createPostgresAuth({db,env:{
  LHS_DATA_STORE:'postgres',LHS_DATABASE_URL:url.href,PUBLIC_SITE_URL:site,PUBLIC_API_URL:api,
  LHS_AUTH_SECRET:randomBytes(48).toString('base64url'),RESEND_API_KEY:'not-a-real-key'
 },send:async(endpoint,params)=>{
  assert.equal(endpoint,'https://api.resend.com/emails');
  emails.push(JSON.parse(params.body));
  return new Response('{}',{status:200});
 }});
 t.after(()=>auth.database.end());
 await migratePostgresAuth(auth.options);
 const invoke=(path,{body,cookie,origin=site,ip='127.0.0.8'}={})=>auth.auth.handler(new Request(api+'/api/auth/'+path,{
  method:body?'POST':'GET',
  headers:{origin,'x-lhs-client-ip':ip,...(body?{'content-type':'application/json'}:{}),...(cookie?{cookie}:{})},
  ...(body?{body:JSON.stringify(body)}:{})
 }));
 const email='player@example.test',password='test-password-not-secret';
 assert.equal((await invoke('sign-up/email',{origin:'https://untrusted.example',body:{email,password,name:'Player',callbackURL:site+'/conta/'}})).status,403);
 assert.equal((await invoke('sign-up/email',{body:{email,password,name:'Player',callbackURL:site+'/conta/'}})).status,200);
 assert.equal(emails.length,1);
 assert.equal((await invoke('sign-in/email',{body:{email,password}})).status,403);
 const verification=new URL(emails[0].text.match(/https:\/\/lhs\.example\/[^\s]+/)[0]);
 assert.equal(verification.pathname,'/conta/confirmar/');
 assert.equal(verification.search,'');
 const verifyToken=new URLSearchParams(verification.hash.slice(1)).get('codigo');
 assert.equal((await auth.auth.api.verifyEmail({query:{token:verifyToken}})).status,true);
 const signedIn=await invoke('sign-in/email',{body:{email,password}});
 assert.equal(signedIn.status,200);
 const cookie=signedIn.headers.getSetCookie()[0].split(';')[0];
 assert.match(signedIn.headers.getSetCookie()[0],/HttpOnly/i);
 assert.match(signedIn.headers.getSetCookie()[0],/Secure/i);
 const session=await (await invoke('get-session',{cookie})).json();
 assert.equal(session.user.emailVerified,true);
 assert.equal(session.user.email,email);
 assert.equal((await invoke('sign-out',{body:{},cookie})).status,200);
 assert.equal(await (await invoke('get-session',{cookie})).json(),null);
 // Move the simulated per-recipient clock past its cooldown without sleeping.
 await client.query("UPDATE lhs_documents SET body=jsonb_set(body,'{lastAttempt}','0') WHERE scope=$1",[JSON.stringify(['rateLimits'])]);
 assert.equal((await invoke('request-password-reset',{body:{email,redirectTo:site+'/conta/redefinir/'}})).status,200);
 assert.equal(emails.length,2);
 const reset=new URL(emails[1].text.match(/https:\/\/lhs\.example\/[^\s]+/)[0]);
 assert.equal(reset.pathname,'/conta/');
 assert.equal(reset.searchParams.get('modo'),'nova-senha');
 const token=new URLSearchParams(reset.hash.slice(1)).get('redefinir');
 assert.ok(token);
 const newPassword='test-new-password-not-secret';
 assert.equal((await invoke('reset-password',{body:{token,newPassword}})).status,200);
 assert.equal((await invoke('reset-password',{body:{token,newPassword}})).status,400);
 assert.equal((await invoke('sign-in/email',{ip:'127.0.0.9',body:{email,password}})).status,401);
 const after=await invoke('sign-in/email',{ip:'127.0.0.9',body:{email,password:newPassword}});
 assert.equal(after.status,200);
 assert.equal((await after.json()).user.id,session.user.id);
});
