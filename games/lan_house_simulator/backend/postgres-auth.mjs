import {createHash} from 'node:crypto';
import pg from 'pg';
import {fault} from './domain.mjs';

const authPath='/api/auth';
const allowedPaths=new Map([
 ['GET',new Set(['/get-session'])],
 ['POST',new Set(['/sign-up/email','/sign-in/email','/sign-out','/send-verification-email','/request-password-reset','/reset-password'])]
]);
export function isPostgresAuthRoute(method,path){
 const suffix=path.slice(authPath.length);
 return path.startsWith(authPath+'/')&&allowedPaths.get(method)?.has(suffix);
}
function httpsOrigin(input){
 const url=new URL(input);
 if(url.protocol!=='https:'||url.username||url.password||url.hash||url.search||url.pathname!=='/')
  throw Error('Origem de autenticação inválida.');
 return url.origin;
}

export function createAuthMailer({db,key,siteOrigin,apiOrigin,dailyLimit=100,send=fetch,now=Date.now}){
 if(!key||!Number.isSafeInteger(dailyLimit)||dailyLimit<1)throw Error('Configuração de email da conta inválida.');
 return async ({user,url,kind})=>{
  const link=new URL(url);
  if(link.origin!==apiOrigin||!link.pathname.startsWith(authPath+'/'))throw Error('Link de conta fora da origem.');
  const token=kind==='verify'?link.searchParams.get('token'):link.pathname.split('/').at(-1);
  if(!token||!(/^[a-zA-Z0-9_.-]{16,2048}$/).test(token))throw Error('Token de conta inválido.');
  const userLink=new URL(kind==='verify'?'/conta/confirmar/':'/conta/?modo=nova-senha',siteOrigin);
  userLink.hash=new URLSearchParams({[kind==='verify'?'codigo':'redefinir']:token}).toString();
  const stamp=now(),day=Math.floor(stamp/86400000),hour=Math.floor(stamp/3600000);
  const hash=createHash('sha256').update(user.email.toLowerCase()).digest('hex');
  const recipient=db.collection('rateLimits').doc('postgres-auth-email-'+hash);
  const global=db.collection('rateLimits').doc('postgres-auth-email-global');
  await db.runTransaction(async tx=>{
   const [recipientSnapshot,globalSnapshot]=await tx.getAll(recipient,global);
   const r=recipientSnapshot.data()||{},g=globalSnapshot.data()||{};
   const hourly=r.hour===hour?r.hourly:0,daily=r.day===day?r.daily:0,total=g.day===day?g.daily:0;
   if(hourly>=3||daily>=6||(r.lastAttempt!==undefined&&stamp-r.lastAttempt<60000))throw fault(429,'Aguarde para solicitar outro email.');
   if(total>=dailyLimit)throw fault(503,'Limite temporário de emails.');
   const expiresAt=new Date(stamp+172800000);
   tx.set(recipient,{hour,day,hourly:hourly+1,daily:daily+1,lastAttempt:stamp,expiresAt});
   tx.set(global,{day,daily:total+1,expiresAt});
  });
  const subject=kind==='verify'?'Confirme seu email no Lan House Simulator':'Redefina sua senha do Lan House Simulator';
  const result=await send('https://api.resend.com/emails',{
   method:'POST',signal:AbortSignal.timeout(10000),
   headers:{Authorization:'Bearer '+key,'Content-Type':'application/json','Idempotency-Key':`lhs-auth/${kind}/${hash}/${stamp}`},
   body:JSON.stringify({from:'LHS <contas@lhs.analysepro.com>',to:[user.email],subject,
    text:`${subject}\n\n${userLink.href}\n\nSe você não fez esta solicitação, ignore esta mensagem.\n${siteOrigin}`})
  });
  if(!result.ok)throw fault(502,'Não foi possível enviar o email da conta.');
 };
}

export async function createPostgresAuth({env=process.env,db,send}){
 if(env.LHS_DATA_STORE!=='postgres')throw Error('O login PostgreSQL exige o banco PostgreSQL.');
 const secret=env.LHS_AUTH_SECRET;
 if(!secret||secret.length<32)throw Error('LHS_AUTH_SECRET deve ser independente e ter pelo menos 32 caracteres.');
 const baseURL=httpsOrigin(env.PUBLIC_API_URL),siteOrigin=httpsOrigin(env.PUBLIC_SITE_URL);
 const database=new pg.Pool({connectionString:env.LHS_DATABASE_URL,max:6,connectionTimeoutMillis:5000,statement_timeout:10000});
 database.on('error',()=>console.error(JSON.stringify({event:'lhs_auth_idle_client_error'})));
 const mail=createAuthMailer({db,key:env.RESEND_API_KEY,siteOrigin,apiOrigin:baseURL,dailyLimit:Number(env.VERIFICATION_EMAIL_DAILY_LIMIT||100),send});
 const {betterAuth}=await import('better-auth');
 const {toNodeHandler,fromNodeHeaders}=await import('better-auth/node');
 const options={
  database,baseURL,basePath:authPath,secret,trustedOrigins:[siteOrigin],telemetry:{enabled:false},
  advanced:{useSecureCookies:true,ipAddress:{ipAddressHeaders:['x-lhs-client-ip']}},
  rateLimit:{enabled:true,storage:'database',modelName:'lhs_auth_rate_limit',window:60,max:30,customRules:{
   '/sign-in/email':{window:60,max:5},
   '/sign-up/email':{window:60,max:5},
   '/request-password-reset':{window:60,max:4}
  }},
  user:{modelName:'lhs_auth_user'},session:{
   modelName:'lhs_auth_session',expiresIn:28800,disableSessionRefresh:true,cookieCache:{enabled:false}
  },
  account:{modelName:'lhs_auth_account',accountLinking:{enabled:false}},
  verification:{modelName:'lhs_auth_verification'},
  emailAndPassword:{
   enabled:true,minPasswordLength:8,maxPasswordLength:128,requireEmailVerification:true,autoSignIn:false,
   revokeSessionsOnPasswordReset:true,resetPasswordTokenExpiresIn:900,
   sendResetPassword:({user,url})=>mail({user,url,kind:'reset'})
  },
  emailVerification:{
   sendOnSignUp:true,sendOnSignIn:false,autoSignInAfterVerification:false,expiresIn:3600,
   sendVerificationEmail:({user,url})=>mail({user,url,kind:'verify'})
  },
  logger:{disabled:true}
 };
 const auth=betterAuth(options);
 return {auth,options,database,handler:toNodeHandler(auth),middleware:async(req,_res,next)=>{
  try{
   const session=await auth.api.getSession({headers:fromNodeHeaders(req.headers)});
   if(!session?.user)throw fault(401,'Entre na conta para usar a nuvem.');
   req.uid=session.user.id;req.authToken={email_verified:session.user.emailVerified};
   next();
  }catch(error){next(error);}
 }};
}
