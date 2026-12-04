import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import pg from 'pg';
import {firestoreEntries} from './firestore-export.mjs';

export async function importPostgresData(client, entries) {
 await client.query('BEGIN');
 try{
  await client.query(await readFile(new URL('./postgres-schema.sql',import.meta.url),'utf8'));
  await client.query('LOCK TABLE lhs_documents, lhs_data_import IN ACCESS EXCLUSIVE MODE');
  const {rows:[state]}=await client.query('SELECT EXISTS (SELECT 1 FROM lhs_documents) AS has_data, EXISTS (SELECT 1 FROM lhs_data_import) AS imported');
  if(state.has_data||state.imported)throw Error('O destino deve ser um banco LHS novo e vazio.');
  let count=0;
  for await(const [scope,id,body] of entries){
   await client.query('INSERT INTO lhs_documents (scope,id,body) VALUES ($1,$2,$3::jsonb)',[JSON.stringify(scope),id,JSON.stringify(body)]);
   count++;
  }
  const {rows:[row]}=await client.query('SELECT count(*)::int AS document_count FROM lhs_documents');
  if(row.document_count!==count)throw Error('A contagem importada diverge da origem.');
  await client.query('INSERT INTO lhs_data_import (singleton,document_count) VALUES (true,$1)',[count]);
  await client.query('COMMIT');
  return count;
 }catch(error){await client.query('ROLLBACK').catch(()=>{});throw error;}
}

async function main() {
 const {GOOGLE_CLOUD_PROJECT,FIRESTORE_DATABASE_ID,LHS_DATABASE_URL}=process.env;
 if(process.argv.length!==3||process.argv[2]!=='--source-writes-paused'||!GOOGLE_CLOUD_PROJECT||!FIRESTORE_DATABASE_ID||!LHS_DATABASE_URL)
  throw Error('Informe projeto, Firestore e destino explícitos; confirme a pausa de toda gravação na origem.');
 const {initializeApp,applicationDefault}=await import('firebase-admin/app');
 const {getFirestore}=await import('firebase-admin/firestore');
 initializeApp({credential:applicationDefault(),projectId:GOOGLE_CLOUD_PROJECT});
 const source=getFirestore(FIRESTORE_DATABASE_ID);
 const client=new pg.Client({connectionString:LHS_DATABASE_URL,connectionTimeoutMillis:5000});
 try{
  await client.connect();
  const count=await importPostgresData(client,firestoreEntries(source));
  console.log(JSON.stringify({importedDocuments:count}));
 }finally{await Promise.allSettled([source.terminate(),client.end()]);}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)
 main().catch(error=>{console.error(JSON.stringify({event:'lhs_data_import_failed',code:error.code??'invalid_import'}));process.exitCode=1;});
