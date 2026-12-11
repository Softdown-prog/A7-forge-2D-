"""Offline CPU pilot: conditional hollow arch layout, no image targets."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

import numpy as np

SCHEMA="A7_ARCH_CORPUS_V1"
ROW="A7_ARCH_SAMPLE_V1"
RECIPE="A7_ARCH_CANVAS_RECIPE_V1"
MODEL="A7_ARCH_LAYOUT_MODEL_V1"
STYLES=("round","pointed","flat")
BANDS=(.65,.90,1.15,1.40,1.65)
FIELDS=("pierFraction","riseFraction","crownFraction","curveControl","overlapFraction")
BOUNDS=np.array([[.085,.27],[.20,.76],[.055,.18],[.22,.88],[.018,.075]])
FLAGS={"artApproved":False,"runtimePromotion":False}
HOLDOUT={"validation":((0,"pointed"),(2,"round"),(3,"flat")),
         "test":((0,"flat"),(1,"round"),(3,"pointed"))}
CELLS={**HOLDOUT,"train":tuple((i,s) for i in range(4) for s in STYLES
                             if (i,s) not in HOLDOUT["validation"]+HOLDOUT["test"])}
SEEDS={"train":729,"validation":8101,"test":9913}
METHODS=("rules","linear","nonlinear")


def require(ok,msg):
    if not ok: raise ValueError(msg)


def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def sha(v): return hashlib.sha256(v).hexdigest()


def strict(raw):
    def pairs(items):
        d={}
        for k,v in items:
            require(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(v): raise ValueError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)


def read(path,limit=32*1024*1024):
    path=Path(path);require(path.is_file() and not path.is_symlink() and path.stat().st_size<=limit,"invalid file")
    return path.read_bytes()


def write(path,v):
    with Path(path).open("xb") as f:f.write(canonical(v)+b"\n")


def check_input(x):
    require(set(x)=={"width","height","style","pierHint"} and x["style"] in STYLES,"invalid request")
    w,h=x["width"],x["height"];hint=x["pierHint"]
    require(all(type(v) in (int,float) and math.isfinite(v) and .28<=v<=.80 for v in (w,h)),"invalid dimensions")
    require(BANDS[0]<=w/h<=BANDS[-1],"unsupported aspect")
    require(hint is None or type(hint) in (int,float) and math.isfinite(hint) and .13<=hint<=.22,"invalid partial reference")
    return w,h,x["style"],hint


def rule(x):
    w,h,s,hint=check_input(x)
    return np.array([hint if hint is not None else .17,dict(round=.48,pointed=.58,flat=.34)[s],.105,dict(round=.55,pointed=.70,flat=.40)[s],.04])


def teacher(x,rng):
    w,h,s,hint=check_input(x);z=(w/h-1.15)/.5;v=rule(x)
    v+=np.array([.018*z+.008*math.sin(3*z),-.07*z+.025*z*z,.015*z*z,
                 -.07*z+(.035 if s=="pointed" else -.025)*z*z,.009*(w/h-1)])
    return v+rng.normal(0,[.006,.012,.005,.012,.003])


def recipe(x,p):
    w,h,s,_=check_input(x);p=np.asarray(p,float)
    require(p.shape==(5,) and np.isfinite(p).all() and np.all((p>=BOUNDS[:,0])&(p<=BOUNDS[:,1])),"predicted parameters outside bounds")
    t,r,c,k,o=p;left=.5-w/2;right=.5+w/2;bottom=.90;top=bottom-h;spring=top+r*h
    inner=left+t*w;inner_top=top+c*h;overlap=o*h
    require(inner_top<spring and spring-overlap>top,"degenerate cap")
    def half(l,a):
        radius=.5-l;rise=spring-a
        # Outer and inner use identical normalized monotone curves.
        return [l,spring-k*rise,.5-k*radius,a+(.22*rise if s=="pointed" else 0),.5,a]
    u=half(left,top);v=half(inner,inner_top)
    def mirror_reverse(a,l):return [1-a[2],a[3],1-a[0],a[1],1-l,spring]
    def reverse(a,l):return [a[2],a[3],a[0],a[1],l,spring]
    def cmd(op,*args):return {"op":op,"args":[round(float(z),9) for z in args]}
    return {"schema":RECIPE,"coordinates":"normalized_xy_y_down","parts":[
        {"id":"left_pier","commands":[cmd("rect",left,spring-overlap,t*w,bottom-spring+overlap)]},
        {"id":"right_pier","commands":[cmd("rect",right-t*w,spring-overlap,t*w,bottom-spring+overlap)]},
        {"id":"cap","commands":[cmd("moveTo",left,spring),cmd("bezierCurveTo",*u),cmd("bezierCurveTo",*mirror_reverse(u,left)),cmd("lineTo",1-inner,spring),cmd("bezierCurveTo",1-v[0],v[1],1-v[2],v[3],.5,inner_top),cmd("bezierCurveTo",*reverse(v,inner)),cmd("closePath")]}]}


def bezier(a,args):
    b,c,d=np.array(args,float).reshape(3,2);t=np.linspace(0,1,65)[:,None];a=np.array(a)
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d


def inspect(x,r):
    """Inspect actual commands, not latent params; sampled curve checks (not CAD proof)."""
    w,h,_,_=check_input(x)
    require(set(r)=={"schema","coordinates","parts"} and r["schema"]==RECIPE and r["coordinates"]=="normalized_xy_y_down","recipe contract")
    parts=r["parts"];require([p["id"] for p in parts]==["left_pier","right_pier","cap"],"part topology")
    expected=(("rect",),("rect",),("moveTo","bezierCurveTo","bezierCurveTo","lineTo","bezierCurveTo","bezierCurveTo","closePath"))
    arity={"rect":4,"moveTo":2,"lineTo":2,"bezierCurveTo":6,"closePath":0}
    for p,names in zip(parts,expected):
        require(set(p)=={"id","commands"} and tuple(c["op"] for c in p["commands"])==names,"command topology")
        for c in p["commands"]:
            require(set(c)=={"op","args"} and len(c["args"])==arity[c["op"]] and all(type(z) in (int,float) and math.isfinite(z) and 0<=z<=1 for z in c["args"]),"invalid coordinates")
    a,b=[p["commands"][0]["args"] for p in parts[:2]]
    require(all(v[2]>0 and v[3]>0 and v[0]+v[2]<=1 and v[1]+v[3]<=1 for v in (a,b)),"pier outside or degenerate")
    cs=[c["args"] for c in parts[2]["commands"]];outer=np.vstack((bezier(cs[0],cs[1]),bezier(cs[1][-2:],cs[2])[1:]));inner=np.vstack((bezier(cs[3],cs[4]),bezier(cs[4][-2:],cs[5])[1:]))[::-1]
    require(np.all(np.diff(outer[:,0])>0) and np.all(np.diff(inner[:,0])>0),"nonmonotone arch")
    for curve in (outer,inner):
        require(np.all(np.diff(curve[:65,1])<=1e-9) and np.all(np.diff(curve[64:,1])>=-1e-9),"nonmonotone rise")
    require(abs(outer[0,1]-outer[-1,1])<1e-7 and np.max(np.abs(inner[[0,-1],1]-outer[0,1]))<1e-7,"springline mismatch")
    require(outer[0,0]<inner[0,0]<inner[-1,0]<outer[-1,0],"invalid inner span")
    xx=np.linspace(inner[0,0],inner[-1,0],257);dy=np.interp(xx,inner[:,0],inner[:,1])-np.interp(xx,outer[:,0],outer[:,1])
    require(float(dy.min())>.005,"cap crossed or degenerate")
    spring=outer[0,1];bottom=min(a[1]+a[3],b[1]+b[3]);gap=b[0]-a[0]-a[2]
    require(gap>=.20*w and abs(a[1]+a[3]-b[1]-b[3])<1e-7 and abs(a[0]+a[2]-inner[0,0])<1e-7 and abs(b[0]-inner[-1,0])<1e-7 and bottom>spring,"blocked opening")
    # Integrate solid cap overlap with each pier over its actual x span.
    contacts=[]
    for l,y,pw,ph in (a,b):
        xx=np.linspace(l,l+pw,129);oy=np.interp(xx,outer[:,0],outer[:,1]);iy=np.interp(xx,inner[:,0],inner[:,1],left=spring,right=spring)
        overlap=np.maximum(0,np.minimum(iy,y+ph)-np.maximum(oy,y));contacts.append(float(np.trapezoid(overlap,xx)))
    require(min(contacts)>1e-5,"disconnected pier")
    require(abs(a[0]-outer[0,0])<1e-7 and abs(b[0]+b[2]-outer[-1,0])<1e-7,"outer alignment")
    area=float(np.trapezoid(bottom-inner[:,1],inner[:,0]));dw=abs(outer[-1,0]-outer[0,0]-w);dh=abs(bottom-outer[:,1].min()-h)
    require(area>=.18*w*h and dw<1e-6 and dh<1e-6,"insufficient opening or wrong dimensions")
    return {"openingFraction":area/(w*h),"gapFraction":gap/w,"contactArea":min(contacts),"widthError":dw,"heightError":dh}


def build(root,n):
    require(type(n) is int and 8<=n<=1000,"invalid group count");root=Path(root);root.mkdir(parents=True,exist_ok=False);meta={}
    for split in ("train","validation","test"):
        cells=CELLS[split]
        rng=np.random.default_rng(SEEDS[split]);rows=[]
        for i,s in cells:
            for _ in range(n):
                ratio=rng.uniform(BANDS[i]+1e-5,BANDS[i+1]-1e-5);h=rng.uniform(max(.40,.28/ratio),min(.76,.80/ratio));x={"width":float(ratio*h),"height":float(h),"style":s,"pierHint":None if rng.random()<.5 else float(rng.uniform(.13,.22))};p=teacher(x,rng);r=recipe(x,p);inspect(x,r)
                row={"schema":ROW,"input":x,"target":p.tolist(),"recipe":r,"cell":[i,s],"split":split};row["id"]=sha(canonical(x));rows.append(row)
        raw=b"".join(canonical(row)+b"\n" for row in rows);(root/(split+".jsonl")).write_bytes(raw);meta[split]={"count":len(rows),"sha256":sha(raw)}
    write(root/"corpus.json",{"schema":SCHEMA,"splits":meta,"n":n,"seeds":SEEDS,"cells":CELLS,**FLAGS})


def rows(root,expected,split):
    require(split in ("train","validation"),"final test sealed")
    raw=read(root/"corpus.json");require(sha(raw)==expected,"corpus hash mismatch");m=strict(raw)
    require(m["schema"]==SCHEMA and m["cells"]==strict(canonical(CELLS)) and m["seeds"]==SEEDS and all(m.get(k) is v for k,v in FLAGS.items()),"corpus contract")
    n=m["n"];require(type(n) is int and 8<=n<=1000,"invalid corpus count")
    raw=read(root/(split+".jsonl"));require(sha(raw)==m["splits"][split]["sha256"],"split hash mismatch")
    result=[strict(z) for z in raw.splitlines()];seen=set();counts=Counter()
    require(set(m["splits"])==set(CELLS) and len(result)==m["splits"][split]["count"]==n*len(CELLS[split]),"split count mismatch")
    for r in result:
        x=r["input"];w,h,s,_=check_input(x);cell=(int(np.searchsorted(BANDS,w/h,side="right")-1),s)
        require(r["schema"]==ROW and r["split"]==split and list(cell)==r["cell"] and cell in CELLS[split] and r["id"]==sha(canonical(x)) and r["id"] not in seen,"cell or duplicate mismatch")
        require(recipe(x,r["target"])==r["recipe"],"target recipe mismatch");seen.add(r["id"]);counts[cell]+=1
    require(all(counts[c]==n for c in CELLS[split]),"cell imbalance")
    return result,m


def features(x,nonlinear):
    w,h,s,hint=check_input(x);z=(w/h-1.15)/.5;v=[1,z,h,*[float(s==a) for a in STYLES],float(hint is not None),0 if hint is None else hint-.17]
    return np.array(v+([z*z,math.sin(3*z),*[z*float(s==a) for a in STYLES],*[z*z*float(s==a) for a in STYLES]] if nonlinear else []))


def fit(root,expected):
    data,m=rows(Path(root),expected,"train");y=np.array([r["target"] for r in data]);weights={}
    for name in METHODS[1:]:
        a=np.stack([features(r["input"],name=="nonlinear") for r in data]);penalty=np.eye(a.shape[1])*.001;penalty[0,0]=0;weights[name]=np.linalg.solve(a.T@a+len(a)*penalty,a.T@y).tolist()
    return {"schema":MODEL,"corpusSha256":expected,"trainSha256":m["splits"]["train"]["sha256"],"trainerSha256":sha(Path(__file__).read_bytes()),"weights":weights,"fields":list(FIELDS),**FLAGS}


def predict(model,x,method):
    require(method in METHODS and model["schema"]==MODEL and model["trainerSha256"]==sha(Path(__file__).read_bytes()) and model["fields"]==list(FIELDS) and all(model.get(k) is v for k,v in FLAGS.items()),"model contract")
    if method=="rules":return rule(x)
    a=features(x,method=="nonlinear");v=np.array(model["weights"][method]);require(v.shape==(len(a),5) and np.isfinite(v).all(),"invalid weights");return a@v


def evaluate(root,expected,model):
    root=Path(root);data,m=rows(root,expected,"validation");require(model["corpusSha256"]==expected and model["trainSha256"]==m["splits"]["train"]["sha256"],"model corpus mismatch")
    result={};target=np.array([r["target"] for r in data]);target_open=np.array([inspect(r["input"],r["recipe"])["openingFraction"] for r in data])
    for method in METHODS:
        scores=[];params=[];rejected=Counter();predictions=[];opening_error=[]
        for i,r in enumerate(data):
            x=r["input"];p=predict(model,x,method);predictions.append(p)
            try:
                score=inspect(x,recipe(x,p));scores.append(score);params.append(p)
                opening_error.append(abs(score["openingFraction"]-target_open[i]))
            except ValueError as e:rejected[str(e)]+=1;opening_error.append(1.)
        n=len(data);a=np.array(params);out={"count":n,"valid":len(scores),"invalidRate":1-len(scores)/n,"rejections":dict(rejected),"parameterMAE":dict(zip(FIELDS,np.abs(np.array(predictions)-target).mean(0).tolist())),"targetParameterStd":dict(zip(FIELDS,target.std(0).tolist())),"predictedParameterStd":dict(zip(FIELDS,a.std(0).tolist())) if len(a) else None,"uniqueStructures":len({tuple(np.round(p,4)) for p in a}),"targetUniqueStructures":len({tuple(np.round(p,4)) for p in target}),"openingFractionAll":sum(s["openingFraction"] for s in scores)/n,"targetOpeningFraction":float(target_open.mean()),"contactPassRate":len(scores)/n}
        out["openingMAEAll"]=float(np.mean(opening_error))
        out["normalizedParameterMAE"]=float(np.mean(np.abs(np.array(predictions)-target)/(BOUNDS[:,1]-BOUNDS[:,0])))
        for key in ("widthError","heightError","contactArea","gapFraction"):out[key+"ValidMean"]=float(np.mean([s[key] for s in scores])) if scores else None
        result[method]=out
    return {"schema":"A7_ARCH_EVALUATION_V1","corpusSha256":expected,"modelSha256":sha(canonical(model)),"trainerSha256":model["trainerSha256"],"validationSha256":m["splits"]["validation"]["sha256"],"testAccessed":False,"validationCells":CELLS["validation"],"methods":result,"default":"rules",**FLAGS}


def compose(model,x,method):
    p=predict(model,x,method);r=recipe(x,p)
    return {"input":x,"method":method,"prediction":p.tolist(),"recipe":r,"metrics":inspect(x,r),**FLAGS}


def sequence(model,method):
    base={"width":.56,"height":.56,"style":"round","pierHint":.17}
    fixed=predict(model,base,method);result=[]
    for label,w,h in (("base",.56,.56),("wider",.72,.56),("narrower",.42,.56),("taller",.56,.72)):
        x={**base,"width":w,"height":h};r=recipe(x,fixed)
        result.append({"label":label,"fixed":{"input":x,"prediction":fixed.tolist(),"recipe":r,"metrics":inspect(x,r)},"adapted":compose(model,x,method)})
    return {"schema":"A7_ARCH_EDIT_SEQUENCE_V1","method":method,"cases":result,**FLAGS}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    for name in ("build","fit","evaluate","sequence","compose"):
        a=sub.add_parser(name);a.add_argument("--output",type=Path,required=True)
        if name=="build":a.add_argument("--per-cell",type=int,default=80)
        if name in ("fit","evaluate"):a.add_argument("--corpus",type=Path,required=True);a.add_argument("--corpus-sha",required=True)
        if name in ("evaluate","sequence","compose"):a.add_argument("--model",type=Path,required=True);a.add_argument("--model-sha",required=True)
        if name in ("sequence","compose"):a.add_argument("--method",choices=METHODS,default="rules")
        if name=="compose":
            a.add_argument("--width",type=float,required=True);a.add_argument("--height",type=float,required=True);a.add_argument("--style",choices=STYLES,required=True);a.add_argument("--pier-hint",type=float)
    a=p.parse_args()
    if a.command=="build":build(a.output,a.per_cell);return
    if a.command=="fit":result=fit(a.corpus,a.corpus_sha)
    else:
        raw=read(a.model);require(sha(raw)==a.model_sha,"model hash mismatch");m=strict(raw)
        if a.command=="evaluate":result=evaluate(a.corpus,a.corpus_sha,m)
        elif a.command=="sequence":result=sequence(m,a.method)
        else:result=compose(m,{"width":a.width,"height":a.height,"style":a.style,"pierHint":a.pier_hint},a.method)
    write(a.output,result)


if __name__=="__main__":main()
