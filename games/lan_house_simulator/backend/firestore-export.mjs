// Data conversion is deliberately limited to the families written by the LHS API.
const scopes = new Set(['accounts','orders','payments','rateLimits']);
const accountScopes = new Set(['items','ledger','orders','slots']);
export function firestoreJson(value) {
 if(value===null||typeof value==='string'||typeof value==='boolean'||Number.isFinite(value))return value;
 if(value instanceof Date)return value.toISOString();
 if(Array.isArray(value))return value.map(firestoreJson);
 if(value?.constructor?.name==='Timestamp'&&typeof value.toDate==='function')return value.toDate().toISOString();
 if(value&&[Object.prototype,null].includes(Object.getPrototypeOf(value)))
  return Object.fromEntries(Object.entries(value).map(([key,entry])=>[key,firestoreJson(entry)]));
 throw Error('Tipo Firestore inesperado; importação interrompida.');
}
export async function* firestoreEntries(source) {
 for(const scope of await source.listCollections()){
  if(!scopes.has(scope.id))throw Error('Coleção Firestore inesperada; importação interrompida.');
  // listDocuments also returns parents that only exist through their subcollections.
  for(const ref of await scope.listDocuments()){
   const snapshot=await ref.get();
   if(snapshot.exists)yield [[scope.id],snapshot.id,firestoreJson(snapshot.data())];
   for(const child of await ref.listCollections()){
    if(scope.id!=='accounts'||!accountScopes.has(child.id))throw Error('Subcoleção Firestore inesperada.');
    for await(const document of child.stream()){
     if((await document.ref.listCollections()).length)throw Error('Subcoleção Firestore aninhada inesperada.');
     yield [[scope.id,ref.id,child.id],document.id,firestoreJson(document.data())];
    }
   }
  }
 }
}
