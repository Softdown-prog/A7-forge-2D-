"""Small original synthetic fixtures. No downloaded data, no model promotion."""
from pathlib import Path

from ..a7_execution_environment.workspace import canonical, digest
from . import campaign
from .corpus import SCHEMA, Corpus, artifact, seal, SPLITS
from .languages import PROFILES

LICENSES = {"CC0-1.0": ["a7://synthetic/v1/CC0-1.0"]}
# Three disjoint families per language. Invalid variants stay with their parent.
SOURCES = {
    "python": ("def double(n):\n    return n * 2", "class Empty:\n    pass",
               "values = [i for i in range(5) if i]"),
    "typescript": ("function twice(n:number):number {return n*2;}",
                   "interface Box<T> {value:T}", "export const names:string[] = ['A'];"),
    "javascript": ("function inc(n){return n+1;}", "const y = new Set();", "class Hello {hi(){return true;}}"),
    "c": ("int f(int n){return n+1;}", "struct Point {int x;};", "int nums[3]={1,2,3};"),
    "cpp": ("template<class T> T f(T x){return x;}", "namespace a { int x; }", "constexpr bool ok=true;"),
    "rust": ("fn inc(x:i32)->i32{x+1}", "pub enum Color { Red, Blue }", "const N:usize=3;"),
    "go": ("package a\nfunc Next(n int) int{return n+1}", "package b\ntype V struct{ X int }",
           "package c\nvar Items = []int{3}"),
    "java": ("class A { int inc(int n){return n+1;} }", "interface B {void f();}", "enum C { YES, NO }"),
    "csharp": ("class A {public int F(int n){return n+1;}}", "public interface I {void F();}",
               "public enum State { On, Off }"),
    "sql": ("SELECT 1+2;", "CREATE TABLE test(id INTEGER);", "SELECT lower('ABC') AS value;"),
    "php": ("<?php function f($n){return $n+1;}", "<?php class Foo {}", "<?php echo 25;"),
    "html": ('<nav><a href="#about">Sobre</a></nav>',
             '<table><tbody><tr><td>7</td></tr></tbody></table>',
             '<figure><img src="asset.png" alt="Mapa"/><figcaption>Mapa</figcaption></figure>'),
    "css": (".box { width: 50px; padding: 8px; }",
            ".row { display: flex; gap: 10px; }",
            ".caption { font-size: 16px; text-align: center; }"),
    "swift": ("func f(_ n: Int) -> Int { return n+1 }", "enum Color { case red, blue }",
              "let values: [String: Int] = [\"a\": 1]"),
    "assembly": (".text\n.globl f\nf:\n movq %rdi, %rax\n ret",
                 ".text\n.globl g\ng:\n xorl %eax, %eax\n ret",
                 ".text\n.globl h\nh:\n cmpq $3, %rdi\n sete %al\n ret"),
    "lua": ("local function f(n) return n+1 end", "local values = {red = 7, blue = 9}",
            "for i = 1, 4 do print(i) end"),
    "bash": ("task() { echo 7; }", "task() { local x=$1; echo \"$x\"; }", "task() { if true; then echo 1; fi; }"),
    "powershell": ("function Task { return 7 }", "function Task { param([int]$x) return $x }",
                   "function Task { if ($true) { return 1 } }"),
    "pascal": ("program Sample; var n: Integer; begin n := 7 end.",
               "program Sample; type TPoint = record x: Integer; end; begin end.",
               "program Sample; procedure P; begin end; begin P end."),
    "ruby": ("def f(n)\n n + 1\nend", "class Box\nend", "puts [1,2].size"),
}


def sample(lang, name, split, code, labels, family=None):
    path = "sample." + PROFILES[lang][0]
    review = dict(reviewer="synthetic-fixture", approved=True)
    artifacts = {"source": artifact("input", path, code)}
    artifacts.update({k: artifact("target", "label/" + k, v) for k, v in labels.items()})
    family = family or name
    return seal(dict(schema=SCHEMA, sample_id=name, origin="a7://synthetic/"+family,
                     project_family=family, revision=digest(canonical(SOURCES)), path=path,
                     license="CC0-1.0", license_evidence=LICENSES["CC0-1.0"][0],
                     language=lang, category="synthetic", artifacts=artifacts,
                     validation=dict(tool="fixture_builder", version="1", image="local",
                                     policy="synthetic_only", outcome="constructed",
                                     evidence=digest(canonical(artifacts))),
                     privacy_review=review, approval=review, group_id=family, split=split,
                     inputs=["source"], targets={k:k for k in labels}))


def fixtures(languages):
    for lang in languages:
        for split, src in zip(SPLITS, SOURCES[lang]):
            family = lang + "-" + split
            for bad in (False, True):
                labels = dict(classification="invalid" if bad else "valid",
                              diagnosis="syntax" if bad else "clean", tool=PROFILES[lang][1])
                if bad:
                    labels["patch"] = src
                code = src if not bad else src[:-1] if lang == "pascal" else src + "\n)"
                yield sample(lang, family+str(int(bad)), split, code,
                             labels, family)


def pilot(root, c):
    db = Corpus(":memory:")
    try:
        db.ingest(fixtures(c["languages"]), LICENSES)
        full, sha = campaign.train(db, root/"continuous", c, 2)
        first, pin = campaign.train(db, root/"resumed", c, 1)
        last, resumed = campaign.train(db, root/"resumed", c, 1, first, pin)
        a, b = campaign.load(full, sha), campaign.load(last, resumed)
        if any(a[key] != b[key] for key in ("state", "history", "rng")):
            raise RuntimeError("resume divergence")
        if a["initial_sha256"] == a["weights_sha256"]:
            raise RuntimeError("no optimization")
        model_path = root/"inference.json"
        model = campaign.restore(model_path, campaign.export(full, sha, model_path))
        return dict(task=c["task"], languages=c["languages"], steps=model.steps,
                    resume_equal=True, weights_changed=True, resources=b["resources"],
                    weights_sha256=a["weights_sha256"], test=campaign.evaluate(model, db, "test"))
    finally:
        db.db.close()
