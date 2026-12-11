"""Bounded, read-only development workers for Asset Forge (stdlib only)."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
from pathlib import PurePosixPath
import re
import subprocess
import sys

SCHEMA="A7_DEV_POOL_REPORT_V1"
TOKEN=re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",re.ASCII)
SCOPES=("tools/visitor_forge_2d/","docs/",".github/workflows/")
EXTENSIONS={".py",".md",".yml",".yaml",".toml"}
MAX_FILE=256*1024
MAX_BYTES=24*1024*1024
MAX_FILES=1600
MAX_RESULTS=12
WORKERS=("map","find","impact","contracts","tests")


def require(ok,message):
    if not ok:
        raise ValueError(message)


def git(*args,raw=None):
    return subprocess.run(["git",*args],input=raw,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,check=True,timeout=30).stdout


@dataclass(frozen=True)
class Entry:
    path: str
    text: str


def snapshot():
    """Read committed blobs, not secrets from env, untracked files or symlinks."""
    head=git("rev-parse","HEAD").decode().strip()
    records=git("ls-tree","-r","-l","-z",head).split(b"\0")
    selected=[]; total=0; skipped=0
    for record in records:
        if not record:
            continue
        fields,rawpath=record.split(b"\t",1)
        mode,kind,oid,size=fields.split()
        path=rawpath.decode("utf-8")
        if (kind!=b"blob" or mode not in (b"100644",b"100755")
                or not (path=="AGENTS.md" or path.startswith(SCOPES))
                or PurePosixPath(path).suffix not in EXTENSIONS
                or any(x in PurePosixPath(path).parts for x in
                       ("references","assets","art","examples","fixtures","out","vendor","third_party"))
                or not re.fullmatch(r"[A-Za-z0-9_./-]+",path)):
            continue
        n=int(size)
        if n>MAX_FILE or len(selected)>=MAX_FILES or total+n>MAX_BYTES:
            skipped+=1;continue
        selected.append((path,oid,n));total+=n
    require(bool(selected),"no tracked sources in scope")
    raw=git("cat-file","--batch",raw=b"".join(oid+b"\n" for _,oid,_ in selected))
    entries=[];cursor=0
    for path,oid,size in selected:
        end=raw.index(b"\n",cursor)
        require(raw[cursor:end].split()==[oid,b"blob",str(size).encode()],
                "unexpected Git object response")
        start=end+1;end=start+size
        require(raw[end:end+1]==b"\n","truncated blob")
        try:
            content=raw[start:end].decode("utf-8")
        except UnicodeDecodeError:
            skipped+=1
        else:
            entries.append(Entry(path,content))
        cursor=end+1
    require(cursor==len(raw),"trailing Git object bytes")
    return head,entries,skipped


def index(entries):
    """AST only: never import or execute project source."""
    result={}; errors=[]
    for entry in entries:
        if not entry.path.endswith(".py"):
            continue
        try:
            tree=ast.parse(entry.text,filename=entry.path)
        except (SyntaxError,ValueError) as exc:
            errors.append({"path":entry.path,"line":getattr(exc,"lineno",None)})
            continue
        symbols=[];imports=[];constants=[]
        for node in ast.walk(tree):
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                symbols.append((node.name,node.lineno))
            elif isinstance(node,ast.Import):
                imports.extend((alias.name,node.lineno) for alias in node.names)
            elif isinstance(node,ast.ImportFrom):
                prefix=node.module or ""
                if prefix:
                    imports.append((prefix,node.lineno))
                imports.extend(((prefix+"." if prefix else "")+alias.name,node.lineno)
                               for alias in node.names)
            elif isinstance(node,(ast.Assign,ast.AnnAssign)):
                targets=node.targets if isinstance(node,ast.Assign) else [node.target]
                value=node.value
                if isinstance(value,ast.Constant) and isinstance(value.value,str):
                    # Only versioned A7/CH contracts, not arbitrary string values.
                    if re.fullmatch(r"(?:A7|CH)_[A-Z0-9_]+_V[0-9]+",value.value):
                        constants.extend((t.id,value.value,node.lineno) for t in targets
                                         if isinstance(t,ast.Name))
        result[entry.path]={"symbols":symbols,"imports":imports,"contracts":constants}
    return result,errors


def match(value,query):
    return query.casefold() in value.casefold()


def short(items):
    return {"count":len(items),"items":items[:MAX_RESULTS],"truncated":len(items)>MAX_RESULTS}


def map_worker(entries,parsed,query):
    groups=Counter()
    for entry in entries:
        parts=entry.path.split("/")
        group="/".join(parts[:2]) if len(parts)>2 else parts[0]
        if "/src/visitor_forge_2d/" in entry.path:
            group="forge/"+entry.path.split("/src/visitor_forge_2d/")[1].split("/")[0]
        elif "/runtime/a7_runtime/neural_core/" in entry.path:
            group="forge/runtime/neural_core"
        elif "/runtime/a7_runtime/drive/" in entry.path:
            group="forge/runtime/drive"
        elif "/runtime/tests/" in entry.path:
            group="forge/runtime/tests"
        elif "/runtime/" in entry.path:
            group="forge/runtime"
        elif "/tests_browser/" in entry.path:
            group="forge/tests_browser"
        elif "/tests/" in entry.path:
            group="forge/tests"
        groups[group]+=1
    return {"indexedFiles":len(entries),"pythonParsed":len(parsed),
            "groups":dict(sorted(groups.items()))}


def find_worker(entries,parsed,query):
    paths=[];symbols=[];mentions=[]
    for entry in entries:
        if match(entry.path,query):
            paths.append(entry.path)
        for name,line in parsed.get(entry.path,{}).get("symbols",[]):
            if match(name,query):
                symbols.append({"path":entry.path,"symbol":name,"line":line})
        if not match(entry.path,query):
            lines=[i for i,line in enumerate(entry.text.splitlines(),1) if match(line,query)]
            if lines:
                mentions.append({"path":entry.path,"lines":lines[:3],"matches":len(lines)})
    return {"paths":short(paths),"symbols":short(symbols),"mentions":short(mentions)}


def impact_worker(entries,parsed,query):
    # Python module basename / symbol lookup, not a complete dynamic graph.
    target=query.removesuffix(".py").split(".")[-1]
    definitions=[path for path in parsed if PurePosixPath(path).stem==target
                 or any(name==target for name,_ in parsed[path]["symbols"])]
    dependencies=[];consumers=[]
    for path,info in parsed.items():
        for name,line in info["imports"]:
            if path in definitions:
                dependencies.append({"path":path,"import":name,"line":line})
            elif target in name.split("."):
                consumers.append({"path":path,"import":name,"line":line})
    return {"definitions":short(definitions),"imports":short(dependencies),
            "directConsumers":short(consumers),"scope":"static Python AST; not dynamic or transitive"}


def contracts_worker(entries,parsed,query):
    results=[]
    for path,info in parsed.items():
        for name,value,line in info["contracts"]:
            if match(path,query) or match(name,query) or match(value,query):
                results.append({"path":path,"name":name,"contract":value,"line":line})
    return short(results)


def tests_worker(entries,parsed,query):
    results=[]
    for path,info in parsed.items():
        if not ("/tests/" in path or "/tests_browser/" in path or PurePosixPath(path).name.startswith("test_")):
            continue
        reasons=[]
        if match(path,query):reasons.append("filename")
        if any(match(name,query) for name,_ in info["imports"]):reasons.append("import")
        if any(match(name,query) for name,_ in info["symbols"]):reasons.append("symbol")
        if reasons:results.append({"path":path,"reasons":reasons})
    return {"candidates":short(results),"executed":False,
            "warning":"heuristic candidates, not exhaustive test selection"}


REGISTRY={"map":map_worker,"find":find_worker,"impact":impact_worker,
          "contracts":contracts_worker,"tests":tests_worker}


def parse_command(command):
    require(isinstance(command,str) and len(command)<=110,"invalid command length")
    parts=command.strip().split()
    require(2<=len(parts)<=3 and parts[0]=="/a7-dev","expected /a7-dev command")
    worker=parts[1]
    require(worker in (*WORKERS,"context"),"unknown worker")
    require((worker=="map" and len(parts)==2) or
            (worker!="map" and len(parts)==3 and TOKEN.fullmatch(parts[2])),
            "expected one literal module, contract or search token")
    return worker,parts[2] if len(parts)==3 else ""


def run(command,jobs=3):
    worker,query=parse_command(command)
    require(type(jobs) is int and 1<=jobs<=4,"jobs must be 1..4")
    head,entries,skipped=snapshot()
    parsed,errors=index(entries)
    names=WORKERS if worker=="context" else (worker,)
    # Each job receives an immutable snapshot and reads a shared AST index.
    with ThreadPoolExecutor(max_workers=min(jobs,len(names))) as pool:
        futures={name:pool.submit(REGISTRY[name],entries,parsed,query) for name in names}
        results={name:futures[name].result() for name in names}
    return {"schema":SCHEMA,"revision":head,"command":command.strip(),
            "indexedFiles":len(entries),"skippedFiles":skipped,
            "syntaxErrors":short(errors),"workers":results,
            "sourceChanged":False,"testsExecuted":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",help="Quoted /a7-dev command")
    p.add_argument("--jobs",type=int,default=3)
    a=p.parse_args()
    try:
        report=run(a.command,a.jobs)
        print(json.dumps(report,ensure_ascii=True,separators=(",",":")))
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,f"dev pool rejected: {type(exc).__name__}: {str(exc)[:200]}\n")


if __name__=="__main__":
    main()
