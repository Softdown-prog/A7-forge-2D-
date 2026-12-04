import pg from 'pg';
import {setTimeout as delay} from 'node:timers/promises';

const collections = new Set(['accounts','orders','payments','rateLimits']);
const subcollections = new Set(['items','ledger','orders','slots']);
const keys = new Set(['at','createdAt','type']);
const identifier = value => {
 if (typeof value !== 'string' || !value || value.includes('/') || value.includes('\0'))
  throw new TypeError('Identificador de documento inválido.');
 return value;
};
const documentSnapshot = (id, value) => ({id, exists: value !== undefined, data: () => value});
const affected = result => result.rowCount === 1;
const retryable = new Set(['40001','40P01','23505']);

export const postgresFieldValue = Object.freeze({serverTimestamp: () => new Date()});

export function createPostgresDocuments(connectionString) {
 if (!connectionString) throw Error('LHS_DATABASE_URL é obrigatória no modo PostgreSQL.');
 const pool = new pg.Pool({connectionString,max:8,connectionTimeoutMillis:5000,statement_timeout:10000});
 pool.on('error',()=>console.error(JSON.stringify({event:'lhs_postgres_idle_client_error'})));
 async function read(client,ref) {
  const {rows} = await client.query('SELECT body FROM lhs_documents WHERE scope=$1 AND id=$2',[ref.scope,ref.id]);
  return documentSnapshot(ref.id,rows[0]?.body);
 }
 function collection(parts,clauses={}) {
  const scope = JSON.stringify(parts);
  return {
   doc(id) {
    identifier(id);
    return Object.freeze({id,scope,get:()=>read(pool,{id,scope}),collection(name){
     if(parts.length!==1||parts[0]!=='accounts'||!subcollections.has(name))throw Error('Subcoleção não suportada.');
     return collection([...parts,id,name]);
    }});
   },
   where(key,op,value) {
    if(key!=='type'||op!=='=='||typeof value!=='string')throw Error('Filtro não suportado.');
    return collection(parts,{...clauses,where:[key,value]});
   },
   orderBy(key,dir) {
    if(!keys.has(key)||!['asc','desc'].includes(dir))throw Error('Ordenação não suportada.');
    return collection(parts,{...clauses,order:[key,dir]});
   },
   limit(count) {
    if(!Number.isSafeInteger(count)||count<1)throw Error('Limite inválido.');
    return collection(parts,{...clauses,limit:count});
   },
   async get() {
    const args=[scope];
    let query='SELECT id,body FROM lhs_documents WHERE scope=$1';
    if(clauses.where){
     const [key,value]=clauses.where;
     query+=" AND body->>'"+key+"'=$"+(args.push(value));
    }
    if(clauses.order){
     const [key,dir]=clauses.order;
     query+=" AND body ? '"+key+"' ORDER BY body->>'"+key+"' "+dir+' NULLS LAST, id '+dir;
    }else query+=' ORDER BY id';
    if(clauses.limit!==undefined)query+=' LIMIT $'+args.push(clauses.limit);
    const {rows}=await pool.query(query,args);
    return {docs:rows.map(({id,body})=>documentSnapshot(id,body))};
   }
  };
 }
 async function runTransaction(work) {
  for(let attempt=0;;attempt++){
   const client=await pool.connect();
   try{
    await client.query('BEGIN ISOLATION LEVEL SERIALIZABLE');
    const writes=[];
    const tx={
     get(ref){if(writes.length)throw Error('As leituras devem preceder as gravações.');return read(client,ref);},
     async getAll(...refs){const out=[];for(const ref of refs)out.push(await this.get(ref));return out;},
     create(ref,value){writes.push(['create',ref,value]);return this;},
     set(ref,value,options){writes.push([options?.merge?'merge':'set',ref,value]);return this;},
     update(ref,value){writes.push(['update',ref,value]);return this;}
    };
    const result=await work(tx);
    for(const [mode,ref,value] of writes){
     const args=[ref.scope,ref.id,JSON.stringify(value)];
     if(mode==='update'){
      if(!affected(await client.query('UPDATE lhs_documents SET body=body || $3::jsonb WHERE scope=$1 AND id=$2',args)))
       throw Error('Documento de atualização não encontrado.');
     }else{
      const insert='INSERT INTO lhs_documents (scope,id,body) VALUES ($1,$2,$3::jsonb)';
      const upsert=mode==='create'?'':' ON CONFLICT (scope,id) DO UPDATE SET body='+(mode==='merge'?'lhs_documents.body || ':'')+'excluded.body';
      await client.query(insert+upsert,args);
     }
    }
    await client.query('COMMIT');
    return result;
   }catch(error){
    await client.query('ROLLBACK').catch(()=>{});
    if(attempt>=7||!retryable.has(error.code))throw error;
   }finally{client.release();}
   await delay(5*(attempt+1)+Math.random()*15);
  }
 }
 return {
  collection(name){if(!collections.has(name))throw Error('Coleção não suportada.');return collection([name]);},
  runTransaction,
  async check(){
   await pool.query('SELECT scope FROM lhs_documents LIMIT 0');
   const {rowCount}=await pool.query('SELECT 1 FROM lhs_data_import WHERE singleton');
   if(!rowCount)throw Error('O banco PostgreSQL ainda não possui uma importação verificada.');
  },
  terminate:()=>pool.end()
 };
}
