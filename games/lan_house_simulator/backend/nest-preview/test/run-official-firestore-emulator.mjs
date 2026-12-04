import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {createReadStream,createWriteStream} from 'node:fs';
import {mkdir,rename,rm,stat} from 'node:fs/promises';
import {connect} from 'node:net';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawn} from 'node:child_process';
import {pipeline} from 'node:stream/promises';
import {Readable} from 'node:stream';
import {setTimeout as delay} from 'node:timers/promises';

// The official Firebase CLI v15.34.1 pins this exact Firestore emulator jar.
// Source: firebase/firebase-tools/v15.34.1/src/emulator/downloadableEmulatorInfo.json.
// The URL and digest are immutable inputs, not a latest-version download.
const VERSION='1.22.0';
const SHA256='9b6498b7f62714d67f48f59b3818883cd682dbcd46b9f59511de81c97bb5166c';
const BYTES=136707194;
const URL='https://storage.googleapis.com/firebase-preview-drop/emulator/cloud-firestore-emulator-v'+VERSION+'.jar';
const HOST='127.0.0.1';
const PORT=8088;
const PROJECT='demo-lhs-nest-quota';
const EMULATOR_HOST=HOST+':'+PORT;

async function sha256(path){
 const hash=createHash('sha256');
 for await(const chunk of createReadStream(path))hash.update(chunk);
 return hash.digest('hex');
}

async function verifiedJar(){
 const dir=join(process.env.RUNNER_TEMP||tmpdir(),'lhs-firestore-emulator');
 const dest=join(dir,'cloud-firestore-emulator-v'+VERSION+'.jar');
 await mkdir(dir,{recursive:true});
 try{
  const current=await stat(dest);
  if(current.size===BYTES&&(await sha256(dest))===SHA256)return dest;
 }catch(error){if(error?.code!=='ENOENT')throw error;}
 const temp=dest+'.part-'+process.pid;
 try{
  const response=await fetch(URL,{signal:AbortSignal.timeout(240000)});
  if(!response.ok||!response.body)throw Error('Official Firestore JAR download failed: HTTP '+response.status);
  await pipeline(Readable.fromWeb(response.body),createWriteStream(temp,{flags:'wx'}));
  const metadata=await stat(temp);
  assert.equal(metadata.size,BYTES,'Official Firestore JAR has unexpected size');
  assert.equal(await sha256(temp),SHA256,'Official Firestore JAR failed SHA-256 verification');
  await rename(temp,dest);
  return dest;
 }finally{await rm(temp,{force:true});}
}

async function isPortListening(){
 return new Promise(resolve=>{
  const socket=connect({host:HOST,port:PORT});
  socket.setTimeout(1200);
  socket.once('connect',()=>{socket.destroy();resolve(true)});
  socket.once('timeout',()=>{socket.destroy();resolve(false)});
  socket.once('error',()=>{socket.destroy();resolve(false)});
 });
}

async function waitReady(child){
 for(let i=0;i<180;i++){
  if(child.exitCode!==null||child.signalCode!==null)
   throw Error('Official Firestore emulator exited before readiness');
  if(await isPortListening())return;
  await delay(500);
 }
 throw Error('Official Firestore emulator did not listen on '+EMULATOR_HOST);
}

async function terminate(child){
 if(!child||child.exitCode!==null||child.signalCode!==null)return;
 child.kill('SIGTERM');
 for(let i=0;i<20;i++){
  if(child.exitCode!==null||child.signalCode!==null)return;
  await delay(250);
 }
 child.kill('SIGKILL');
}

async function main(){
 if(process.env.NODE_ENV==='production'||process.env.GOOGLE_APPLICATION_CREDENTIALS)
  throw Error('Production mode and service account credentials are forbidden in isolated emulator CI');
 if(process.env.LHS_NEST_EMULATOR_ENABLED!=='1')
  throw Error('Explicit opt-in LHS_NEST_EMULATOR_ENABLED=1 is required');
 if(process.env.FIRESTORE_EMULATOR_HOST&&process.env.FIRESTORE_EMULATOR_HOST!==EMULATOR_HOST)
  throw Error('An unexpected Firestore emulator host was provided');
 if(await isPortListening())throw Error('Firestore emulator port is already occupied: '+EMULATOR_HOST);
 const jar=await verifiedJar();
 let emulator;
 let tests;
 const stop=async()=>{
  await terminate(tests);
  await terminate(emulator);
 };
 process.once('SIGINT',()=>{void stop().then(()=>{process.exitCode=130})});
 process.once('SIGTERM',()=>{void stop().then(()=>{process.exitCode=143})});
 try{
  emulator=spawn('java',[
   '-XX:+IgnoreUnrecognizedVMOptions','-XX:UseAVX=2',
   '-Duser.language=en','-jar',jar,
   '--host',HOST,'--port',String(PORT),'--project_id',PROJECT
  ],{stdio:'inherit',env:{...process.env,GOOGLE_CLOUD_PROJECT:PROJECT,GCLOUD_PROJECT:PROJECT}});
  emulator.once('error',e=>{console.error('Failed to launch official Firestore emulator:',e)});
  await waitReady(emulator);
  const npm=process.platform==='win32'?'npm.cmd':'npm';
  tests=spawn(npm,['run','test:emulator'],{
   stdio:'inherit',
   env:{...process.env,FIRESTORE_EMULATOR_HOST:EMULATOR_HOST,
    GOOGLE_CLOUD_PROJECT:PROJECT,GCLOUD_PROJECT:PROJECT,
    LHS_NEST_EMULATOR_ENABLED:'1'}
  });
  const code=await new Promise((resolve,reject)=>{
   tests.once('error',reject);
   tests.once('exit',(status,signal)=>resolve(status===0?0:(status??(signal?1:1))));
  });
  if(code!==0)throw Error('Real Firestore integration tests exited '+code);
 }finally{await stop();}
}

main().catch(e=>{console.error(e);process.exitCode=1});
