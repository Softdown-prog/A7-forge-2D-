/** Browser wiring test; uses a synthetic auth API and no external services. */
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {resolve,extname} from 'node:path';
import {chromium} from 'playwright';

const root=resolve(process.env.LHS_SITE_ROOT??resolve(import.meta.dirname,'../out/site-clean-angular'));
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml'};
const api='https://api.lhs.example',email='qa@example.test',password='synthetic-test-password';
const verification='syntheticToken012.headerPart01.signaturePart01',reset='syntheticResetToken012345';
const server=createServer(async(req,res)=>{
 try{
  const path=new URL(req.url,'http://localhost').pathname;
  if(path==='/account-config.json'){res.writeHead(200,{'Content-Type':'application/json'}).end(JSON.stringify({enabled:true,apiUrl:api,authProvider:'postgres'}));return;}
  const file=resolve(root,'.'+path+(path.endsWith('/')?'index.html':''));
  if(!file.startsWith(root+'/'))throw Error();
  const body=await readFile(file);
  res.writeHead(200,{'Content-Type':mime[extname(file)]??'application/octet-stream'}).end(body);
 }catch{res.writeHead(404).end();}
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const site='http://127.0.0.1:'+server.address().port;
let browser;
try{
 browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 for(const width of [1280,390]){
  const context=await browser.newContext({viewport:{width,height:850},isMobile:width<700,hasTouch:width<700});
  const page=await context.newPage(),unexpected=[],runtime=[];
  let signedIn=false,verified=false,changed=false,confirmed=0;
  page.on('pageerror',error=>runtime.push(error.message));
  await context.route('**/*',async route=>{
   const req=route.request(),url=new URL(req.url());
   if(url.origin===site){await route.continue();return;}
   if(url.origin!==api){unexpected.push(url.origin);await route.abort();return;}
   assert.equal(req.headers().authorization,undefined);
   const send=(json,status=200)=>route.fulfill({status,contentType:'application/json',headers:{
    'Access-Control-Allow-Origin':site,'Access-Control-Allow-Credentials':'true',
    'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'GET,POST,OPTIONS'
   },json});
   if(req.method()==='OPTIONS'){await send({});return;}
   const body=req.postDataJSON();
   switch(url.pathname){
    case '/api/auth/get-session':await send(signedIn?{user:{email,emailVerified:true}}:null);break;
    case '/api/auth/sign-up/email':assert.equal(body.email,email);assert.equal(body.password,password);await send({});break;
    case '/v1/auth/confirm-email':confirmed++;assert.deepEqual(body,{token:verification});verified=true;await send({verified:true});break;
    case '/api/auth/sign-in/email':assert.equal(verified,true);assert.equal(body.email,email);signedIn=true;await send({});break;
    case '/v1/account':assert.equal(signedIn,true);await send({cookiesBalance:12});break;
    case '/v1/saves/main':assert.equal(signedIn,true);await send({revision:null,save:null});break;
    case '/api/auth/sign-out':signedIn=false;await send({success:true});break;
    case '/api/auth/request-password-reset':assert.equal(body.email,email);await send({status:true});break;
    case '/api/auth/reset-password':assert.equal(body.token,reset);assert.equal(body.newPassword,password);changed=true;await send({status:true});break;
    default:unexpected.push(url.pathname);await send({},404);
   }
  });
  await page.goto(site+'/conta/?modo=cadastro');
  await page.locator('#account-email').fill(email);
  await page.locator('#account-password').fill(password);
  await page.locator('#account-terms').check();
  await page.locator('#auth-submit').click();
  await page.getByText('Conta criada. Confirme seu email para continuar.').waitFor();
  await page.goto(site+'/conta/confirmar/#codigo='+verification);
  await page.getByRole('button',{name:/confirmar/i}).waitFor();
  assert.equal(new URL(page.url()).hash,'');
  assert.equal(confirmed,0);
  await page.getByRole('button',{name:/confirmar/i}).click();
  await page.getByText(/Seu email foi confirmado/).waitFor();
  await page.goto(site+'/conta/');
  await page.locator('#account-email').fill(email);
  await page.locator('#account-password').fill(password);
  await page.locator('#auth-submit').click();
  await page.getByRole('button',{name:'Sair da conta'}).waitFor();
  assert.equal(await page.evaluate(()=>sessionStorage.getItem('lhs.account.session.v1')),null);
  await page.reload();
  await page.getByRole('button',{name:'Sair da conta'}).click();
  await page.getByText(/Você saiu da conta/).waitFor();
  await page.getByRole('button',{name:'Recuperar senha'}).click();
  await page.locator('#account-email').fill(email);
  await page.locator('#auth-submit').click();
  await page.getByText(/enviaremos instruções/).waitFor();
  await page.goto(site+'/conta/?modo=nova-senha#redefinir='+reset);
  await page.locator('#lhs-new-password').fill(password);
  await page.locator('#lhs-repeat-password').fill(password);
  assert.equal(new URL(page.url()).hash,'');
  await page.getByRole('button',{name:'Salvar nova senha'}).click();
  await page.getByText(/Senha atualizada/).waitFor();
  assert.equal(changed,true);
  assert.deepEqual(unexpected,[]);
  assert.deepEqual(runtime,[]);
  await context.close();
  console.log('PostgreSQL account UI passed at '+width+' px');
 }
}finally{
 await browser?.close();
 await new Promise(resolve=>server.close(resolve));
}
