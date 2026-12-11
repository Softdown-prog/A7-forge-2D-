"""Verify the pinned official Lote 002 ZIP using the A7 CPU geometry core."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import zipfile
from .core import canvas_geometry as g

REVISION = "46a4f2d20388be705703b5682261e9d78aedd88b"
ZIP_SHA = "ac994a1f13baaebe84169b9495f4ea75ce328cb5d6c6a91d856dc2f41ed0ed1a"
CORPUS_SHA = "ca86099dc42d8e8a5246bd9acd8723e2f6a1818c242ec81c32bd08905abd9dd3"
EPS = 1e-10
FLAGS = {"art_approved": False, "training_approved": False}
SEEDS = {"train": [2001, 2002, 2003, 2004], "validation": [9201]}


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            g.require(key not in out, "duplicate JSON key")
            out[key] = value
        return out
    def reject(_):
        raise ValueError("nonfinite JSON")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject)


def delta(a, b):
    """Maximum absolute discrepancy; structural mismatches are hard failures."""
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return max((delta(a[k], b[k]) for k in a), default=0.0)
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return max((delta(x, y) for x, y in zip(a, b)), default=0.0)
    if type(a) in (int, float) and type(b) in (int, float):
        return abs(g.number(a)-g.number(b))
    if type(a) is type(b) and isinstance(a, (bool, str)) and a == b:
        return 0.0
    raise ValueError("target structure mismatch")


def polygon(p):
    cs = g.validate_program(p)
    g.require(4 <= len(cs) <= 8 and [c["op"] for c in cs] == ["moveTo"] + ["lineTo"]*(len(cs)-2) + ["closePath"], "invalid polygon")
    pts = [c["args"] for c in cs[:-1]]
    g.require(all(.01 <= v <= .99 for p in pts for v in p), "outside canvas")
    turns = [(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]) for a,b,c in zip(pts, pts[1:]+pts[:1], pts[2:]+pts[:2])]
    g.require(all(v > 0 for v in turns) or all(v < 0 for v in turns), "nonconvex or degenerate polygon")
    return pts


def area(p):
    return math.fsum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))/2


def bernstein(points, t):
    n = len(points)-1
    return [math.fsum(math.comb(n,i)*t**i*(1-t)**(n-i)*p[j] for i,p in enumerate(points)) for j in range(2)]


def checks(source, actual, target, measured):
    """Independent checks after solve, target never used to construct actual."""
    op = source["operation"]
    errors = {"target": delta(actual, target)}
    if op in g.AFFINE:
        p, q = polygon(source["source"]), polygon(actual["program"])
        m = actual["matrix"]
        d = g.determinant(m)
        errors["area"] = delta(area(q), area(p)*d)
        errors["roundtrip"] = delta([g.apply(g.inverse(m), v) for v in q], p)
        errors["measurements"] = delta({"determinant": d, "source_signed_area": area(p), "target_signed_area": area(q), "orientation_reversed": d < 0}, measured)
        if op == "compose":
            a, b = (source["parameters"][k] for k in ("first", "second"))
            errors["order"] = delta(q, [g.apply(b,g.apply(a,v)) for v in p])
        if op == "inverse":
            errors["requested_inverse"] = delta([g.apply(source["parameters"]["matrix"],v) for v in q], p)
        if op in ("translate", "rotate", "reflect"):
            edges = lambda x: [math.dist(a,b) for a,b in zip(x,x[1:]+x[:1])]
            errors["edge_length"] = delta(edges(p), edges(q))
        if op == "reflect":
            g.require(d < 0, "reflection must reverse orientation")
            errors["involution"] = delta([g.apply(m,v) for v in q], p)
    else:
        p, t = source["control_points"], source["t"]
        l, r = actual["left_control_points"], actual["right_control_points"]
        n = len(p)-1
        errors["join_position"] = delta(l[-1], r[0])
        dl = [n*(a-b)/t for a,b in zip(l[-1],l[-2])]
        dr = [n*(a-b)/(1-t) for a,b in zip(r[1],r[0])]
        deriv = bernstein([[n*(b-a) for a,b in zip(x,y)] for x,y in zip(p,p[1:])], t)
        errors["join_tangent"] = max(delta(dl,dr),delta(dl,deriv),delta(dr,deriv))
        errors["curve_shape"] = max(max(delta(bernstein(l,u),bernstein(p,t*u)),delta(bernstein(r,u),bernstein(p,t+(1-t)*u))) for u in (0,.125,.25,.5,.75,.875,1))
        errors["measurements"] = delta({"join": l[-1], "degree": n, "join_derivative": dl}, measured)
    return errors


def evaluate_rows(rows):
    stats = {op:{"count":0,"passed":0,"failed":0,"max_abs_error":{},"failures":[]} for op in g.FAMILIES}
    for row in rows:
        source = row["input"]
        s = stats[source["operation"]]
        s["count"] += 1
        try:
            result = g.solve(source)
            errors = checks(source,result,row["target"],row["measurements"])
            for k,v in errors.items():
                s["max_abs_error"][k] = max(s["max_abs_error"].get(k,0),v)
            failures = [k for k,v in errors.items() if not math.isfinite(v) or v > EPS]
        except (ValueError, TypeError, KeyError, ArithmeticError) as e:
            failures = [str(e)]
        if failures:
            s["failed"] += 1
            s["failures"].append({"sample_id":row["sample_id"],"checks":failures})
        else:
            s["passed"] += 1
    return stats


def verify(archive, *, audit_train=False):
    path = Path(archive)
    g.require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 2_000_000, "invalid archive")
    raw = path.read_bytes()
    g.require(digest(raw) == ZIP_SHA, "official ZIP SHA-256 mismatch")
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        g.require(len(z.namelist()) == len(set(z.namelist())), "duplicate ZIP entry")
        g.require(z.read("generator-revision.txt").decode().strip() == REVISION, "revision mismatch")
        root = "transforms/corpus/"
        meta_raw = z.read(root+"corpus.json")
        g.require(digest(meta_raw) == CORPUS_SHA, "corpus SHA-256 mismatch")
        m = strict(meta_raw)
        request = {"schema": "A7_TRANSFORM_REQUEST_V1", "train_seeds": SEEDS["train"], "validation_seeds": SEEDS["validation"], "per_family_per_seed": 20}
        g.require(m["schema"] == "A7_TRANSFORM_CORPUS_V1" and m["request"] == request and m["request_sha256"] == digest(canonical(request)) and m["families"] == list(g.FAMILIES) and m["protocol"] == "seed_group_in_domain" and m["count"] == 1000 and set(m["splits"]) == set(SEEDS), "invalid corpus contract")
        g.require(all(m.get(k) is v for k,v in {**FLAGS,"rgb_rendered":False,"png_written":False,"official_test_accessed":False,"exact_duplicates_checked":True}.items()), "invalid corpus flags")
        ids, inputs, valid, training = set(), set(), [], []
        for split,seeds in SEEDS.items():
            manifest = m["splits"][split]
            schedule = [(seed,op,i) for seed in seeds for op in g.FAMILIES for i in range(20)]
            g.require(manifest["path"] == split+".jsonl" and manifest["count"] == len(schedule) and manifest["per_family"] == len(seeds)*20, "manifest mismatch")
            data = z.read(root+manifest["path"])
            lines = data.splitlines()
            g.require(digest(data) == manifest["sha256"] and len(lines) == len(schedule), "split hash/count mismatch")
            for line,(seed,op,i) in zip(lines,schedule):
                row = strict(line)
                g.fields(row,["schema","sample_id","input","target","measurements","provenance","split",*FLAGS])
                source,target = row["input"],row["target"]
                identity = digest(canonical({"input":source,"target":target}))
                fingerprint = digest(canonical(source))
                g.require(row["schema"] == "A7_TRANSFORM_SAMPLE_V1" and row["split"] == split and row["sample_id"] == identity and source["operation"] == op and row["provenance"] == {"source":"original_analytic_formula","seed_group":seed,"index":i} and all(row[k] is v for k,v in FLAGS.items()), "invalid row identity/provenance")
                g.require(identity not in ids and fingerprint not in inputs, "duplicate sample or input across splits")
                ids.add(identity); inputs.add(fingerprint)
                if split == "validation":
                    valid.append(row)
                elif audit_train:
                    training.append(row)
    stats = evaluate_rows(valid)
    report = {"schema":"A7_TRANSFORM_VERIFICATION_V1","dataset_revision":REVISION,"zip_sha256":ZIP_SHA,"corpus_sha256":CORPUS_SHA,"split_sha256":{k:v["sha256"] for k,v in m["splits"].items()},"split_counts":{"train_integrity_only":800,"validation":len(valid)},"unique_inputs":len(inputs),"unique_samples":len(ids),"absolute_tolerance":EPS,"passed":sum(s["passed"] for s in stats.values()),"failed":sum(s["failed"] for s in stats.values()),"operations":stats,"art_approved":False,"training_approved":False}
    if audit_train:
        train_stats = evaluate_rows(training)
        report["split_counts"] = {"train_integrity_only":0,"train_audited":len(training),"validation":len(valid)}
        report["train_audit"] = {"count":len(training),"passed":sum(s["passed"] for s in train_stats.values()),"failed":sum(s["failed"] for s in train_stats.values()),"operations":train_stats}
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifact", required=True)
    p.add_argument("--report", required=True, type=Path)
    p.add_argument("--audit-train", action="store_true", help="Also calculate train separately; no fitting")
    a = p.parse_args()
    try:
        report = verify(a.artifact, audit_train=a.audit_train)
        with a.report.open("x") as f:
            json.dump(report,f,indent=2,sort_keys=True,allow_nan=False)
            f.write("\n")
        print(f"Validation: {report['passed']} passed, {report['failed']} failed")
        if a.audit_train:
            train = report["train_audit"]
            print(f"Train audit: {train['passed']} passed, {train['failed']} failed")
        return 1 if report["failed"] or report.get("train_audit", {}).get("failed", 0) else 0
    except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile) as e:
        p.exit(2,f"Corpus rejected: {e}\n")


if __name__ == "__main__":
    raise SystemExit(main())
