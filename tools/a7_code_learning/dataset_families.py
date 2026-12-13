"""Original structural families and independent oracles for the expanded pilot."""
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Program:
    language: str
    split: str
    family: str
    index: int
    clean: str
    syntax: str
    logic: str
    test: str


# Fixed family assignments: never move variants across splits.
EXTRA_FAMILIES = (("train", "accumulator"), ("train", "composition"),
                  ("validation", "filter_count"), ("validation", "mapping"),
                  ("test", "recursion"), ("test", "linear_search"))


def _render(lang, split, family, i):
    k = i + 2
    if family == "accumulator":
        name = "accumulate"
        py = f"class Accumulator:\n    def __init__(self):\n        self.value = {i}\n    def add(self, x):\n        self.value += x\n\ndef accumulate(a, b):\n    acc = Accumulator()\n    acc.add(a)\n    acc.add(b)\n    return acc.value\n"
        ts = f"class Accumulator {{\n    value = {i};\n    add(x: number): void {{ this.value += x; }}\n}}\nfunction accumulate(a: number, b: number): number {{\n    const acc = new Accumulator();\n    acc.add(a);\n    acc.add(b);\n    return acc.value;\n}}\n"
        mutation = ("value +=", "value -=")
        cases = [((a, b), i + a + b) for a, b in ((0, 0), (2, 5), (-4, 3))]
    elif family == "composition":
        name = "combine"
        py = f"def step(x):\n    return x - {k}\n\ndef combine(a, b):\n    return step(a) * step(b)\n"
        ts = f"function step(x: number): number {{ return x - {k}; }}\nfunction combine(a: number, b: number): number {{\n    return step(a) * step(b);\n}}\n"
        mutation = ("step(a) *", "step(a) +")
        cases = [((a, b), (a-k)*(b-k)) for a, b in ((k, k), (k+2, k+3), (k-1, k+4))]
    elif family == "filter_count":
        name = "count_above"
        py = f"def count_above(items):\n    return len([x for x in items if x > {k}])\n"
        ts = f"function count_above(items: number[]): number {{\n    return items.filter(x => x > {k}).length;\n}}\n"
        mutation = ("x >", "x >=")
        cases = [((a,), sum(x > k for x in a)) for a in ([], [k], [k-1, k, k+1, k+2])]
    elif family == "mapping":
        name = "lookup_cost"
        py = f"def lookup_cost(key):\n    table = {{'red': {k}, 'blue': {k+3}}}\n    return table.get(key, -1)\n"
        ts = f"function lookup_cost(key: string): number {{\n    const table: Record<string, number> = {{red: {k}, blue: {k+3}}};\n    return table[key] ?? -1;\n}}\n"
        mutation = ("-1", "0")
        cases = [(('red',), k), (('blue',), k+3), (('missing',), -1)]
    elif family == "recursion":
        name = "factorial_scaled"
        py = f"def factorial_scaled(n):\n    if n == 0:\n        return {k}\n    return n * factorial_scaled(n - 1)\n"
        ts = f"function factorial_scaled(n: number): number {{\n    if (n === 0) return {k};\n    return n * factorial_scaled(n - 1);\n}}\n"
        mutation = ("n *", "n +")
        cases = [((0,), k), ((1,), k), ((4,), k*24)]
    elif family == "linear_search":
        name = "locate"
        py = "def locate(items, target):\n    j = 0\n    while j < len(items):\n        if items[j] == target:\n            return j\n        j += 1\n    return -1\n"
        ts = "function locate(items: number[], target: number): number {\n    let j = 0;\n    while (j < items.length) {\n        if (items[j] === target) return j;\n        j++;\n    }\n    return -1;\n}\n"
        # Vary an observable not-found sentinel, not merely the test cases.
        py = py.replace("return -1", f"return -{k}")
        ts = ts.replace("return -1", f"return -{k}")
        mutation = ("== target", "!= target") if lang == "python" else ("=== target", "!== target")
        cases = [(([], k), -k), (([k+1, k, k], k), 1), (([k+1], k), -k)]
    else:
        raise ValueError("unknown structural family")
    clean = py if lang == "python" else ts
    if clean.count(mutation[0]) != 1:
        raise ValueError("ambiguous mutation")
    logic = clean.replace(*mutation, 1)
    syntax = clean.replace("):\n", ")\n", 1) if lang == "python" else clean.rstrip()[:-1] + "\n"
    def call(args):
        render = repr if lang == "python" else json.dumps
        return name + "(" + ", ".join(render(a) for a in args) + ")"
    if lang == "python":
        test = "\n".join(f"assert {call(args)} == {answer}" for args, answer in cases)
    else:
        test = "\n".join(f"if ({call(args)} !== {answer}) throw Error('oracle');" for args, answer in cases)
    return Program(lang, split, f"{lang}-{family}", i, clean, syntax, logic, test)


def additional_programs(variants):
    for lang in ("python", "typescript"):
        for split, family in EXTRA_FAMILIES:
            for i in range(variants):
                yield _render(lang, split, family, i)
