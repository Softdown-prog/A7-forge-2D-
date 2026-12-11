"""CPU-only family-conditioned Canvas geometry distribution (foundation V1)."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import numpy as np

REVISION = "c0c5b13b935b3ea9a9673b776f4b3898dc4e7ddb"
CORPUS = "A7_FOUNDATION_CORPUS_V1"
ROW = "A7_FOUNDATION_SAMPLE_V1"
PROGRAM = "A7_CANVAS_GEOMETRY_V1"
MODEL = "A7_FOUNDATION_DISTRIBUTION_V1"
COORD = "normalized_xy_y_down"
FAMILIES = ("point","segment","polyline","quadratic","cubic","circle","ellipse","rectangle","triangle","regular_polygon")
SUPPORTED = ("circle","ellipse","rectangle","cubic")
FLAGS = {"artApproved":False,"runtimePromotion":False}
TAU = 2*math.pi
# Physical parameter bounds from the pinned generator. Rounding tolerance only on extraction.
BOUNDS = {"circle":((.39,.61),(.39,.61),(.16,.29)),
          "ellipse":((.39,.61),(.39,.61),(.16,.29),(.35,.83),(-math.pi,math.pi)),
          "rectangle":((.39,.61),(.39,.61),(.16,.29),(.65,1.8)),
          "cubic":((.39,.61),(.39,.61),(.16,.29),(.4,1.),(.4,1.))}
ARITY = {"moveTo":2,"lineTo":2,"quadraticCurveTo":4,"bezierCurveTo":6,"arc":6,"ellipse":8,"rect":4,"closePath":0}
EXACT = {"point":["moveTo"],"segment":["moveTo","lineTo"],"quadratic":["moveTo","quadraticCurveTo"],"cubic":["moveTo","bezierCurveTo"],"circle":["arc","closePath"],"ellipse":["ellipse","closePath"],"rectangle":["rect"]}
MAX_ROWS = 100000
MAX_BYTES = 128*1024**2


def require(ok,message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(items):
        out={}
        for k,v in items:
            require(k not in out,"duplicate JSON field");out[k]=v
        return out
    def reject(v):
        raise ValueError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=reject)


def read(path,limit=MAX_BYTES):
    path=Path(path)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=limit,"invalid input file")
    with path.open("rb") as f:
        raw=f.read(limit+1)
    require(len(raw)<=limit,"input exceeds budget")
    return raw


def validate(f,p):
    require(f in FAMILIES and set(p)=={"schema","coordinates","commands"} and p["schema"]==PROGRAM and p["coordinates"]==COORD,"invalid program contract")
    cmds=p["commands"]
    require(isinstance(cmds,list) and 1<=len(cmds)<=11,"invalid command count")
    names=[c["op"] for c in cmds]
    if f in EXACT:
        require(names==EXACT[f],"invalid command sequence")
    else:
        core=names if f=="polyline" else names[:-1]
        require(bool(core) and core[0]=="moveTo" and all(n=="lineTo" for n in core[1:]) and (f=="polyline" or names[-1]=="closePath"),"invalid path")
        require(3<=len(core)<=6 if f=="polyline" else len(core)==3 if f=="triangle" else 5<=len(core)<=10,"invalid vertex count")
    points=[]
    def bounded(*v):
        require(all(.01<=x<=.99 for x in v),"outside_canvas")
    for c in cmds:
        op,a=c["op"],c["args"]
        require(set(c)=={"op","args"} and isinstance(a,list) and op in ARITY and len(a)==ARITY[op],"invalid arity")
        for i,v in enumerate(a):
            require(v is False if op in ("arc","ellipse") and i==len(a)-1 else type(v) in (int,float) and math.isfinite(v),"invalid argument")
        if op in ("moveTo","lineTo","quadraticCurveTo","bezierCurveTo"):
            bounded(*a)
            if op in ("moveTo","lineTo"):points.append(a)
            if op in ("quadraticCurveTo","bezierCurveTo"):
                require(math.dist(points[0],a[-2:])>1e-5,"degenerate")
        elif op in ("arc","ellipse"):
            x,y,r=a[:3];ry=r if op=="arc" else a[3]
            require(r>1e-5 and ry>1e-5,"degenerate")
            m=max(r,ry);bounded(x-m,y-m,x+m,y+m)
            require(a[-3]==0 and a[-2]==TAU,"invalid full curve")
        elif op=="rect":
            x,y,w,h=a;require(w>1e-5 and h>1e-5,"degenerate");bounded(x,y,x+w,y+h)
    require(all(math.dist(a,b)>1e-5 for a,b in zip(points,points[1:])),"degenerate")
    if f in ("triangle","regular_polygon"):
        area=abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1])))/2
        turns=[(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]) for a,b,c in zip(points,points[1:]+points[:1],points[2:]+points[:2])]
        require(area>.001 and (all(x>0 for x in turns) or all(x<0 for x in turns)),"degenerate or nonconvex polygon")
    return p


def parameters(f,p):
    validate(f,p);a=p["commands"][0]["args"];group=0
    if f=="circle":v=a[:3]
    elif f=="ellipse":v=[*a[:3],a[3]/a[2],a[4]]
    elif f=="rectangle":
        x,y,w,h=a;v=[x+w/2,y+h/2,w/2,2*h/w]
    else:
        x,y=a;c1x,c1y,c2x,c2y,bx,by=p["commands"][1]["args"]
        r=(bx-x)/2;cx=x+r
        require(r>0 and abs(by-y)<1e-7 and abs(c1x-(cx-.4*r))<1e-7 and abs(c2x-(cx+.4*r))<1e-7,"unsupported cubic topology")
        u,w=(c1y-y)/r,(c2y-y)/r;group=int(u>0)*2+int(w>0)
        v=[cx,y,r,abs(u),abs(w)]
    bounds=np.asarray(BOUNDS[f]);z=(np.asarray(v)-bounds[:,0])/(bounds[:,1]-bounds[:,0])
    require(np.isfinite(z).all() and np.all((z>=-1e-6)&(z<=1+1e-6)),"parameter outside pinned lesson domain")
    return np.clip(z,0,1),group


def encode(f,z,group=0,*,check=True):
    bounds=np.asarray(BOUNDS[f]);z=np.asarray(z,dtype=float)
    require(z.shape==(len(bounds),) and np.isfinite(z).all() and np.all((z>=0)&(z<=1)),"invalid sampled parameters")
    v=bounds[:,0]+z*(bounds[:,1]-bounds[:,0]);x,y,r=map(float,v[:3]);ops=[]
    def emit(op,*a):ops.append({"op":op,"args":list(a)})
    q=lambda a:round(float(a),8)
    if f=="circle":emit("arc",q(x),q(y),q(r),0,TAU,False);emit("closePath")
    elif f=="ellipse":emit("ellipse",q(x),q(y),q(r),q(r*v[3]),q(v[4]),0,TAU,False);emit("closePath")
    elif f=="rectangle":emit("rect",q(x-r),q(y-r*v[3]/2),q(2*r),q(r*v[3]))
    else:
        require(type(group) is int and 0<=group<4,"invalid cubic sign group")
        emit("moveTo",q(x-r),q(y));emit("bezierCurveTo",q(x-.4*r),q(y+r*v[3]*(1 if group&2 else -1)),q(x+.4*r),q(y+r*v[4]*(1 if group&1 else -1)),q(x+r),q(y))
    program={"schema":PROGRAM,"coordinates":COORD,"commands":ops}
    return validate(f,program) if check else program


def metadata(root,expected):
    raw=read(root/"corpus.json",65536);require(digest(raw)==expected,"corpus hash mismatch");m=strict(raw)
    require(m["schema"]==CORPUS and m["protocol"]=="seed_group_in_domain" and m["families"]==list(FAMILIES) and set(m["splits"])=={"train","validation"},"unsupported corpus")
    require(all(m.get(k) is v for k,v in {"rgb_rendered":False,"png_written":False,"official_test_accessed":False,"exact_program_duplicates_checked":True,"art_approved":False,"training_approved":False}.items()),"invalid corpus flags")
    s=m["request"];require(set(s)=={"schema","train_seeds","validation_seeds","per_family_per_seed"} and s["schema"]=="A7_FOUNDATION_REQUEST_V1" and digest(canonical(s))==m["request_sha256"],"request mismatch")
    for k in ("train_seeds","validation_seeds"):
        require(isinstance(s[k],list) and s[k] and all(type(x) is int for x in s[k]) and len(set(s[k]))==len(s[k]),"invalid seed groups")
    require(not set(s["train_seeds"])&set(s["validation_seeds"]),"seed leakage")
    n=s["per_family_per_seed"];require(type(n) is int and n>0,"invalid count")
    for split in ("train","validation"):
        a=m["splits"][split];count=len(s[split+"_seeds"])*n
        require(a["path"]==split+".jsonl" and a["per_family"]==count and a["count"]==count*len(FAMILIES) and 0<a["count"]<=MAX_ROWS,"manifest count/path mismatch")
    require(m["count"]==sum(a["count"] for a in m["splits"].values()),"corpus count mismatch")
    return m


def split_rows(root,m,split):
    a=m["splits"][split];raw=read(root/a["path"]);require(digest(raw)==a["sha256"],"manifest hash mismatch")
    lines=raw.splitlines();require(len(lines)==a["count"],"manifest length mismatch")
    s=m["request"];schedule=((g,f,i) for g in s[split+"_seeds"] for f in FAMILIES for i in range(s["per_family_per_seed"]))
    seen=set();programs={f:[] for f in SUPPORTED}
    for line,(g,f,i) in zip(lines,schedule):
        row=strict(line);p=row["target"];key=digest(canonical(p))
        require(set(row)=={"schema","sample_id","input","target","properties","measurements","provenance","art_approved","training_approved","split"} and isinstance(row["properties"],dict) and isinstance(row["measurements"],dict),"invalid row fields")
        require(row["schema"]==ROW and row["split"]==split and row["sample_id"]==key and key not in seen and row["input"]=={"family":f,"coordinate_system":COORD} and row["provenance"]=={"source":"original_analytic_formula","seed_group":g,"index":i} and row["art_approved"] is False and row["training_approved"] is False,"row identity, schedule or duplicate mismatch")
        validate(f,p);seen.add(key)
        if f in SUPPORTED:parameters(f,p);programs[f].append(p)
    return seen,programs


def fit(root,expected):
    root=Path(root);m=metadata(root,expected);_,programs=split_rows(root,m,"train");models={}
    for f,ps in programs.items():
        require(len(ps)>=8,"need eight training samples per family")
        rows=[parameters(f,p) for p in ps];z=np.stack([v for v,_ in rows]);mean=z.mean(0);var=z.var(0)
        # Moment-fit beta marginals with finite regularization; no source seed or measurement inputs.
        mean=np.clip(mean,.005,.995);strength=np.clip(mean*(1-mean)/np.maximum(var,1e-6)-1,.2,1000)
        prob=np.bincount([g for _,g in rows],minlength=4)/len(rows)
        models[f]={"count":len(rows),"alpha":(mean*strength).tolist(),"beta":((1-mean)*strength).tolist(),"groups":prob.tolist()}
    return {"schema":MODEL,"datasetRevisionExpected":REVISION,"corpusSha256":expected,"trainManifestSha256":m["splits"]["train"]["sha256"],"families":models,"trainerSha256":digest(Path(__file__).read_bytes()),**FLAGS}


def checked_model(model):
    require(model["schema"]==MODEL and model["datasetRevisionExpected"]==REVISION and model["trainerSha256"]==digest(Path(__file__).read_bytes()) and set(model["families"])==set(SUPPORTED) and all(model.get(k) is v for k,v in FLAGS.items()),"invalid model contract")
    for f,v in model["families"].items():
        require(type(v["count"]) is int and v["count"]>=8,"invalid training count")
        for name in ("alpha","beta"):
            a=np.asarray(v[name],dtype=float);require(a.shape==(len(BOUNDS[f]),) and np.isfinite(a).all() and np.all(a>0) and np.all(a<=1000),"invalid beta parameters")
        g=np.asarray(v["groups"],dtype=float);require(g.shape==(4,) and np.isfinite(g).all() and np.all(g>=0) and abs(g.sum()-1)<1e-9 and (f=="cubic" or g[0]==1),"invalid group probabilities")
    return model


def sample_programs(model,f,count,seed,method="learned",train=None,*,check=True):
    require(f in SUPPORTED and type(count) is int and 1<=count<=20000 and type(seed) is int and 0<=seed<2**64,"invalid sample request")
    rng=np.random.Generator(np.random.PCG64(seed));v=model["families"][f]
    for _ in range(count):
        if method=="resample":yield train[int(rng.integers(len(train)))];continue
        z=rng.beta(v["alpha"],v["beta"]) if method=="learned" else rng.random(len(BOUNDS[f]))
        g=int(rng.choice(4,p=v["groups"])) if method=="learned" else int(rng.integers(4)) if f=="cubic" else 0
        yield encode(f,z,g,check=check)


def features(f,p):
    z,g=parameters(f,p);b=np.asarray(BOUNDS[f]);x=b[:,0]+z*(b[:,1]-b[:,0]);r=x[2]
    result={"center_x":x[0],"center_y":x[1],"scale":r}
    if f=="circle":result.update(area=math.pi*r*r,curvature=1/r)
    elif f=="ellipse":
        ratio=x[3];result.update(aspect=ratio,area=math.pi*r*r*ratio,curvature_min=ratio/r,curvature_max=1/(r*ratio**2),rotation_cos=math.cos(2*x[4]),rotation_sin=math.sin(2*x[4]))
    elif f=="rectangle":result.update(aspect=x[3]/2,area=2*r*r*x[3])
    else:
        a=np.array(p["commands"][0]["args"]);c,d,e=np.array(p["commands"][1]["args"]).reshape(3,2);t=np.linspace(0,1,65)[:,None]
        first=3*((1-t)**2*(c-a)+2*(1-t)*t*(d-c)+t*t*(e-d));second=6*((1-t)*(d-2*c+a)+t*(e-2*d+c))
        k=np.abs(first[:,0]*second[:,1]-first[:,1]*second[:,0])/np.linalg.norm(first,axis=1)**3
        result.update(control_ratio_1=x[3],control_ratio_2=x[4],same_side=float(g in (0,3)),mean_curvature=float(k.mean()),max_curvature=float(k.max()))
    return result


def metrics(f,generated,reference,train):
    values=[];ids=set();train_ids={digest(canonical(p)) for p in train};matches=0;bad=Counter();n=0
    for p in generated:
        n+=1
        try:values.append(features(f,p))
        except (ValueError,KeyError,TypeError) as e:bad[str(e)]+=1;continue
        key=digest(canonical(p));ids.add(key);matches+=key in train_ids
    out={"requested":n,"valid":len(values),"outsideCanvas":bad["outside_canvas"],"degenerate":bad["degenerate"],"invalid":n-len(values),"uniqueValid":len(ids),"uniqueFraction":len(ids)/max(1,len(values)),"exactTrainMatches":matches,"featureDistances":{}}
    if values:
        for name in reference[0]:
            a=np.array([v[name] for v in values]);b=np.array([v[name] for v in reference]);q=np.linspace(0,1,101);joined=np.sort(np.r_[a,b]);ks=np.max(np.abs(np.searchsorted(np.sort(a),joined,side="right")/len(a)-np.searchsorted(np.sort(b),joined,side="right")/len(b)))
            out["featureDistances"][name]={"ks":float(ks),"quantileMAE":float(np.abs(np.quantile(a,q)-np.quantile(b,q)).mean()),"sampleStd":float(a.std()),"validationStd":float(b.std())}
    return out


def evaluate(root,expected,model,seed):
    checked_model(model);root=Path(root);m=metadata(root,expected)
    require(model["corpusSha256"]==expected and model["trainManifestSha256"]==m["splits"]["train"]["sha256"] and all(model["families"][f]["count"]==m["splits"]["train"]["per_family"] for f in SUPPORTED),"model/corpus mismatch")
    train_ids,train=split_rows(root,m,"train");val_ids,val=split_rows(root,m,"validation");require(not train_ids&val_ids,"cross-split duplicate programs")
    result={}
    for f in SUPPORTED:
        ref=[features(f,p) for p in val[f]];n=len(ref);require(1<=n<=20000,"validation family exceeds sampling budget")
        result[f]={name:metrics(f,sample_programs(model,f,n,seed,name,train[f],check=False),ref,train[f]) for name in ("learned","analytic","resample")}
    return {"schema":"A7_FOUNDATION_EVALUATION_V1","datasetRevisionExpected":REVISION,"trainerSha256":model["trainerSha256"],"corpusSha256":expected,"trainManifestSha256":m["splits"]["train"]["sha256"],"validationManifestSha256":m["splits"]["validation"]["sha256"],"modelCanonicalSha256":digest(canonical(model)),"seed":seed,"trainingRowsAudited":len(train_ids),"validationRowsAudited":len(val_ids),"families":result,**FLAGS}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    for name in ("fit","evaluate","sample"):
        a=sub.add_parser(name);a.add_argument("--output",type=Path,required=True)
        if name!="sample":a.add_argument("--corpus",type=Path,required=True);a.add_argument("--corpus-sha",required=True)
        if name!="fit":a.add_argument("--model",type=Path,required=True);a.add_argument("--model-sha",required=True);a.add_argument("--seed",type=int,required=True)
        if name=="sample":a.add_argument("--family",choices=SUPPORTED,required=True);a.add_argument("--count",type=int,default=8)
    a=p.parse_args()
    try:
        if a.command=="fit":result=fit(a.corpus,a.corpus_sha)
        else:
            raw=read(a.model,65536);require(digest(raw)==a.model_sha,"model hash mismatch");model=checked_model(strict(raw));require(0<=a.seed<2**64,"invalid sample seed")
            if a.command=="evaluate":result=evaluate(a.corpus,a.corpus_sha,model,a.seed)
            else:result={"schema":"A7_FOUNDATION_SAMPLES_V1","family":a.family,"seed":a.seed,"modelSha256":a.model_sha,"programs":list(sample_programs(model,a.family,a.count,a.seed)),**FLAGS}
        with a.output.open("xb") as out:out.write(canonical(result)+b"\n")
    except (ValueError,OSError,KeyError,TypeError,OverflowError) as exc:p.exit(2,f"foundation trainer rejected: {exc}\n")


if __name__=="__main__":main()
