import {createPostgresDocuments,postgresFieldValue} from './postgres-documents.mjs';

export async function openDataStore(env=process.env) {
 const provider=env.LHS_DATA_STORE||'firestore';
 if(provider==='firestore'){
  const {getFirestore,FieldValue}=await import('firebase-admin/firestore');
  return {db:getFirestore(env.FIRESTORE_DATABASE_ID||'lhs-game'),FieldValue,provider};
 }
 if(provider!=='postgres')throw Error('LHS_DATA_STORE inválido.');
 const db=createPostgresDocuments(env.LHS_DATABASE_URL);
 try{await db.check();}
 catch(error){await db.terminate();throw error;}
 return {db,FieldValue:postgresFieldValue,provider};
}
