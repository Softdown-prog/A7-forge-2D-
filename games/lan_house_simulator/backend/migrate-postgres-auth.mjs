import {pathToFileURL} from 'node:url';
import {createPostgresAuth} from './postgres-auth.mjs';
import {openDataStore} from './data-store.mjs';

export async function migratePostgresAuth(options){
 const {getMigrations}=await import('better-auth/db/migration');
 const migrations=await getMigrations(options);
 await migrations.runMigrations();
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const run=async()=>{
  const {db}=await openDataStore();
  let auth;
  try{auth=await createPostgresAuth({db});await migratePostgresAuth(auth.options);}
  finally{await Promise.allSettled([auth?.database.end(),db.terminate()]);}
 };
 run().catch(error=>{console.error(JSON.stringify({event:'lhs_auth_schema_failed',code:error.code??'invalid_config'}));process.exitCode=1;});
}
