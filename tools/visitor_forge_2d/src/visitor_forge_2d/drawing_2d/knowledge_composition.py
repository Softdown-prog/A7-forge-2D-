"""Knowledge-guided 2D composition of explicitly reviewed reusable primitives.

No volumetric mesh, invented semantic parts, model API or automatic promotion.
Retrieval is lexical; geometry and palette placement are explicit and auditable.
"""
import argparse
import json
import math
from pathlib import Path
import re

from . import knowledge_services as services
from . import semantic_knowledge as semantic
from .core.shape_recipe import CONTRACT as RECIPE_CONTRACT, render_shape_recipe

REQUEST = "A7_COMPOSITION_REQUEST_V1"
COMPONENT = "A7_REUSABLE_COMPONENT_2D_V1"
RESULT = "A7_COMPOSITION_PLAN_V1"
SCOPE = "reusable-2d-component"
IDENT = re.compile(r"[a-z][a-z0-9_-]{0,79}")
COLOR = re.compile(r"#[0-9a-fA-F]{6}")
MIN_SCORE = .15
MIN_MARGIN = .04
PAYLOAD_KEYS = {"contract","projectId","knowledgeId","category","label","tags",
                "sourceSha256","evidence","geometry","reviewStatus"}


def fields(value, required, optional=()):
    if not isinstance(value,dict) or not set(required)<=set(value)<=set(required)|set(optional):
        raise ValueError("Unexpected or missing contract fields")


def name(value):
    if not isinstance(value,str) or not IDENT.fullmatch(value):
        raise ValueError("Invalid identifier")
    return value


def number(value):
    if type(value) not in (int,float) or not math.isfinite(value):
        raise ValueError("Invalid coordinate")
    return value


def dimensions(value, maximum):
    if (not isinstance(value,list) or len(value)!=2
            or any(type(x) is not int or not 1<=x<=maximum for x in value)):
        raise ValueError("Invalid canvas")
    return value


def point(value,w,h):
    if not isinstance(value,list) or len(value)!=2:
        raise ValueError("Invalid point")
    x,y=map(number,value)
    if not 0<=x<=w or not 0<=y<=h:
        raise ValueError("Point outside canvas")
    return x,y


def box(value,w,h):
    if not isinstance(value,list) or len(value)!=4:
        raise ValueError("Invalid box")
    x,y=point(value[:2],w,h)
    r,b=point(value[2:],w,h)
    if x>=r or y>=b:
        raise ValueError("Empty box")
    return x,y,r,b


def validate_request(request):
    fields(request,{"contract","id","projectId","canvas","anchor","palette","slots"})
    if request["contract"]!=REQUEST:
        raise ValueError("Unsupported composition request")
    name(request["id"])
    name(request["projectId"])
    w,h=dimensions(request["canvas"],512)
    point(request["anchor"],w,h)
    palette=request["palette"]
    if not isinstance(palette,dict) or not 1<=len(palette)<=64:
        raise ValueError("Invalid palette")
    for key,fill in palette.items():
        name(key)
        fields(fill,{"top"},{"bottom"})
        if any(not isinstance(v,str) or not COLOR.fullmatch(v) for v in fill.values()):
            raise ValueError("Invalid RGB palette")
    slots=request["slots"]
    if not isinstance(slots,list) or not 1<=len(slots)<=24:
        raise ValueError("Expected 1..24 ordered slots")
    ids=set()
    for slot in slots:
        fields(slot,{"id","role","query","category","box"},{"knowledgeId","revision"})
        ident=name(slot["id"])
        if ident in ids:
            raise ValueError("Duplicate slot")
        ids.add(ident)
        name(slot["role"])
        if not isinstance(slot["query"],str) or not 1<=len(slot["query"])<=500 or not semantic.tokens(slot["query"]):
            raise ValueError("Explicit slot query required")
        if slot["category"] not in semantic.CATEGORIES:
            raise ValueError("Invalid slot category")
        box(slot["box"],w,h)
        if ("knowledgeId" in slot)!=("revision" in slot):
            raise ValueError("Pin requires knowledgeId and exact revision")
        if "knowledgeId" in slot:
            semantic.safe_id(slot["knowledgeId"])
            if not isinstance(slot["revision"],str) or not semantic.SHA.fullmatch(slot["revision"]):
                raise ValueError("Invalid revision pin")
    return request


def primitive(shape,w,h):
    if not isinstance(shape,dict):
        raise ValueError("Invalid primitive")
    kind=shape.get("type")
    if kind in ("ellipse","rounded_rect"):
        fields(shape,{"type","box"},{"operation"}|({"radius"} if kind=="rounded_rect" else set()))
        x,y,r,b=box(shape["box"],w,h)
        if kind=="rounded_rect" and not 0<=number(shape.get("radius",0))<=min(r-x,b-y)/2:
            raise ValueError("Invalid corner radius")
    elif kind in ("polygon","line","quadratic"):
        fields(shape,{"type","points"}|({"width"} if kind!="polygon" else set()),{"operation"})
        pts=shape["points"]
        if not isinstance(pts,list) or (kind=="polygon" and not 3<=len(pts)<=64) or (
                kind!="polygon" and len(pts)!=(2 if kind=="line" else 3)):
            raise ValueError("Invalid primitive point count")
        coords=[point(p,w,h) for p in pts]
        if kind=="polygon":
            area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(coords,coords[1:]+coords[:1]))
            if not area:
                raise ValueError("Degenerate polygon")
        else:
            width=number(shape["width"])
            if not 0<width<=min(w,h) or len(set(coords))<2 or any(
                    not width/2<=x<=w-width/2 or not width/2<=y<=h-width/2 for x,y in coords):
                raise ValueError("Stroke outside component canvas")
    else:
        raise ValueError("Unsupported 2D primitive")
    if shape.get("operation","paint") not in ("paint","erase"):
        raise ValueError("Invalid primitive operation")


def component(payload):
    geom=payload["geometry"]
    fields(geom,{"contract","role","canvas","layers"})
    if geom["contract"]!=COMPONENT or payload["reviewStatus"]!="reviewed" or (
            payload["evidence"].get("reviewScope")!=SCOPE):
        raise ValueError("Explicit reusable component review required")
    name(geom["role"])
    w,h=dimensions(geom["canvas"],256)
    layers=geom["layers"]
    if not isinstance(layers,list) or not 1<=len(layers)<=16:
        raise ValueError("Invalid component layers")
    ids=set()
    for layer in layers:
        fields(layer,{"name","paletteSlot","shapes"})
        ident=name(layer["name"])
        if ident in ids:
            raise ValueError("Duplicate component layer")
        ids.add(ident)
        name(layer["paletteSlot"])
        shapes=layer["shapes"]
        if not isinstance(shapes,list) or not 1<=len(shapes)<=64:
            raise ValueError("Invalid component shapes")
        if not any(isinstance(s,dict) and s.get("operation","paint")=="paint" for s in shapes):
            raise ValueError("Layer must paint visible geometry")
        for s in shapes:
            primitive(s,w,h)
    return geom


def query_text(slot):
    return slot["role"]+" "+slot["query"]


def local_retriever(records, project):
    if not isinstance(records,list):
        raise ValueError("Expected knowledge records array")
    # Return exactly the same response contract as the PostgreSQL retriever.
    return lambda slot:semantic.search_local(records,project,query_text(slot),
        slot["category"],limit=100,reviewed_only=True)


def db_retriever(conn,project):
    def retrieve(slot):
        # Explicit pins can select an older immutable revision, but never observed rows.
        if "knowledgeId" in slot:
            with conn.cursor() as cur:
                cur.execute("""SELECT payload,revision FROM a7_knowledge.visual_evidence
                    WHERE project_id=%s AND knowledge_id=%s AND revision=%s
                      AND category=%s AND vector_model=%s AND review_status='reviewed'""",
                    (project,slot["knowledgeId"],slot["revision"],slot["category"],semantic.MODEL))
                rows=cur.fetchall()
            return [{**payload,"revision":revision,"score":1.0} for payload,revision in rows]
        return semantic.search_db(conn,project,query_text(slot),
                                   slot["category"],limit=100,reviewed_only=True)
    return retrieve


def select(slot, matches, project):
    compatible=[]
    pinned="knowledgeId" in slot
    for row in matches:
        payload={key:row[key] for key in PAYLOAD_KEYS}
        geom=payload["geometry"]
        if (payload["projectId"]!=project or payload["category"]!=slot["category"]
                or payload["reviewStatus"]!="reviewed"
                or not isinstance(geom,dict) or geom.get("contract")!=COMPONENT
                or geom.get("role")!=slot["role"]
                or payload["evidence"].get("reviewScope")!=SCOPE):
            continue
        if pinned and (payload["knowledgeId"]!=slot["knowledgeId"] or row["revision"]!=slot["revision"]):
            continue
        checked=semantic.record(payload)
        if checked["revision"]!=row["revision"]:
            raise ValueError("Knowledge revision hash mismatch")
        component(payload)
        # Recompute lexical score independently of retrieval transport.
        score=1.0 if pinned else sum(a*b for a,b in zip(
            semantic.vector(query_text(slot)),checked["embedding"],strict=True))
        if score>=MIN_SCORE:
            compatible.append((score,row["revision"],payload))
    # Deduplicate identical record revisions, not different reviewed alternatives.
    unique={(p["knowledgeId"],rev):(score,rev,p) for score,rev,p in compatible}
    ranked=sorted(unique.values(),key=lambda x:(-x[0],x[2]["knowledgeId"],x[1]))
    if not ranked:
        return {"status":"blocked","reason":"no_reviewed_compatible_component"}
    if len(ranked)>1 and ranked[0][0]-ranked[1][0]<MIN_MARGIN:
        return {"status":"blocked","reason":"ambiguous_reviewed_components",
                "alternatives":[{"knowledgeId":p["knowledgeId"],"revision":rev,
                                 "score":round(score,6)} for score,rev,p in ranked[:5]]}
    score,rev,payload=ranked[0]
    return {"status":"selected","score":round(score,6),"revision":rev,
            "knowledgeId":payload["knowledgeId"],"sourceSha256":payload["sourceSha256"],
            "geometry":payload["geometry"]}


def transform(geom,slot,palette):
    w,h=geom["canvas"]
    x,y,r,b=slot["box"]
    scale=min((r-x)/w,(b-y)/h)
    ox=x+(r-x-w*scale)/2
    oy=y+(b-y-h*scale)/2
    def mapped(point):
        return [round(ox+point[0]*scale,6),round(oy+point[1]*scale,6)]
    layers=[]
    for layer in geom["layers"]:
        if layer["paletteSlot"] not in palette:
            raise ValueError("Missing requested palette slot")
        shapes=[]
        for original in layer["shapes"]:
            target={"type":original["type"],"operation":original.get("operation","paint")}
            if "box" in original:
                target["box"]=mapped(original["box"][:2])+mapped(original["box"][2:])
            if "points" in original:
                target["points"]=[mapped(p) for p in original["points"]]
            for key in ("radius","width"):
                if key in original:
                    target[key]=round(original[key]*scale,6)
            shapes.append(target)
        layers.append({"name":slot["id"]+"/"+layer["name"],
                       "fill":dict(palette[layer["paletteSlot"]]),"shapes":shapes})
    return layers,{"scale":round(scale,8),"offset":[round(ox,6),round(oy,6)]}


def plan(request,retrieve):
    validate_request(request)
    layers=[]
    selections=[]
    for slot in request["slots"]:
        selected=select(slot,retrieve(slot),request["projectId"])
        selected["slot"]=slot["id"]
        if selected["status"]=="selected":
            geom=selected.pop("geometry")
            missing=sorted({l["paletteSlot"] for l in geom["layers"]}-request["palette"].keys())
            if missing:
                selected.update(status="blocked",reason="missing_palette_slots",missing=missing)
            else:
                parts,placement=transform(geom,slot,request["palette"])
                selected["placement"]=placement
                layers.extend(parts)
        selections.append(selected)
    if len(layers)>48 or sum(len(l["shapes"]) for l in layers)>512:
        raise ValueError("Composition exceeds resource budget")
    ready=all(s["status"]=="selected" for s in selections)
    recipe={"contract":RECIPE_CONTRACT,"id":request["id"],"canvas":request["canvas"],
            "anchor":request["anchor"],"layers":layers} if ready else None
    return {"contract":RESULT,"projectId":request["projectId"],"id":request["id"],
            "requestSha256":semantic.digest(request),"status":"ready" if ready else "blocked",
            "retrievalModel":semantic.MODEL,"selections":selections,"recipe":recipe,
            "artApproved":False,"runtimePromotion":False}


def render(plan_result):
    if plan_result["contract"]!=RESULT or plan_result["status"]!="ready" or plan_result["recipe"] is None:
        raise ValueError("Unresolved composition cannot be rendered")
    image,meta=render_shape_recipe(plan_result["recipe"])
    return image,{**meta,"compositionContract":RESULT,"requestSha256":plan_result["requestSha256"],
                  "selections":plan_result["selections"],"artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("plan","render"))
    parser.add_argument("request",type=Path)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--records",type=Path)
    source.add_argument("--db",action="store_true")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    try:
        request=validate_request(json.loads(services.read_file(args.request)))
        if args.db:
            with services.database() as conn:
                result=plan(request,db_retriever(conn,request["projectId"]))
        else:
            records=json.loads(services.read_file(args.records))
            result=plan(request,local_retriever(records,request["projectId"]))
        if args.command=="render":
            if result["status"]!="ready":
                print(json.dumps(result,ensure_ascii=False),flush=True)
                return 2
            if args.output is None:
                raise ValueError("Render requires --output")
            image,meta=render(result)
            args.output.mkdir(parents=True,exist_ok=False)
            image.save(args.output/"candidate.png",format="PNG")
            for name,data in (("plan.json",result),("recipe.json",result["recipe"]),("receipt.json",meta)):
                with (args.output/name).open("x",encoding="utf-8") as out:
                    json.dump(data,out,ensure_ascii=False,indent=2)
                    out.write("\n")
        print(json.dumps(result,ensure_ascii=False,allow_nan=False))
        return 0 if result["status"]=="ready" else 2
    except Exception as exc:
        parser.exit(2,"A7 composition failed ("+type(exc).__name__+"); check request, review and service configuration.\n")


if __name__=="__main__":
    raise SystemExit(main())
