/** Project boundaries for the legacy LHS tools and the A7 checkout. */
export const A7_SCOPE="tools/visitor_forge_2d";
export const LHS_SCOPE="games/lan_house_simulator";

export function defaultScope(trackedPaths){
 if(trackedPaths.includes(A7_SCOPE+"/pyproject.toml"))return A7_SCOPE;
 if(trackedPaths.includes(LHS_SCOPE+"/package.json"))return LHS_SCOPE;
 throw Error("Unknown repository layout: pass --scope explicitly");
}

export function requireLhsIndex(index){
 if(![".",LHS_SCOPE].includes(index.scope)||
    !index.files.some(file=>file.path.startsWith(LHS_SCOPE+"/src/")))
  throw Error("Legacy LHS-only tool unavailable in this scope; use A7 Dev Pool for Python context and test candidates");
}
