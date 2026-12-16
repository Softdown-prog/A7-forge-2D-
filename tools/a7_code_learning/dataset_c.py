"""Original, deterministic C17 programs with independent executable oracles.

Generation never executes source. The trusted validator runs built-in
templates under explicit isolated compiler and behavior capabilities.
"""
from .dataset_families import Program

FAMILIES = (
    ("train", "affine"),
    ("train", "accumulator"),
    ("validation", "clamp_low"),
    ("validation", "mapping"),
    ("test", "recursion"),
    ("test", "linear_search"),
)


def render(split, family, index):
    if type(index) is not int or index < 0:
        raise ValueError("invalid C variant")
    k = index + 2
    if family == "affine":
        clean = f"int affine(int x) {{ return x * {k} + {index}; }}\n"
        mutation = ("x * ", "x + ")
        calls = [(f"affine({x})", x*k+index) for x in (-3, 0, 4)]
    elif family == "accumulator":
        clean = (f"int accumulate(const int *items, int n) {{\n  int total = {index};\n"
                 "  for (int i = 0; i < n; ++i) total += items[i];\n"
                 "  return total;\n}\n")
        mutation = ("total += items[i]", "total -= items[i]")
        calls = [("accumulate((int[]){2,-4}, 2)", index-2),
                 ("accumulate((int[]){1,2,3}, 3)", index+6),
                 ("accumulate((int[]){0}, 0)", index)]
    elif family == "clamp_low":
        clean = f"int clamp_low(int x) {{ if (x < {k}) return {k}; return x; }}\n"
        mutation = ("x < ", "x > ")
        calls = [(f"clamp_low({x})", max(k, x)) for x in (k-2, k, k+3)]
    elif family == "mapping":
        clean = (f"int lookup_cost(int key) {{\n  switch (key) {{\n"
                 f"    case 1: return {k};\n    case 2: return {k+3};\n"
                 "    default: return -1;\n  }\n}\n")
        mutation = ("default: return -1", "default: return 0")
        calls = [("lookup_cost(1)", k), ("lookup_cost(2)", k+3),
                 ("lookup_cost(99)", -1)]
    elif family == "recursion":
        clean = (f"int scaled_factorial(int n) {{\n  if (n == 0) return {k};\n"
                 "  return n * scaled_factorial(n - 1);\n}\n")
        mutation = ("n * scaled_factorial", "n + scaled_factorial")
        calls = [("scaled_factorial(0)", k), ("scaled_factorial(1)", k),
                 ("scaled_factorial(4)", 24*k)]
    elif family == "linear_search":
        clean = ("int locate(const int *items, int n, int target) {\n"
                 "  for (int j = 0; j < n; ++j) {\n"
                 "    if (items[j] == target) return j;\n  }\n"
                 f"  return -{k};\n}}\n")
        mutation = (" == target", " != target")
        calls = [(f"locate((int[]){{{k+1},{k},{k}}}, 3, {k})", 1),
                 (f"locate((int[]){{{k+1}}}, 1, {k})", -k),
                 (f"locate((int[]){{0}}, 0, {k})", -k)]
    else:
        raise ValueError("unknown C family")
    if clean.count(mutation[0]) != 1:
        raise ValueError("ambiguous C mutation")
    logic = clean.replace(*mutation, 1)
    # A trailing token violates C17 syntax even with -fsyntax-only.
    syntax = clean + "int = ;\n"
    test = ("int main(void) {\n" +
            "\n".join(f"  if ({call} != {expected}) return {n+1};"
                      for n, (call, expected) in enumerate(calls)) +
            "\n  return 0;\n}\n")
    return Program("c", split, "c-"+family, index, clean, syntax, logic, test)


def programs(variants):
    if type(variants) is not int or variants <= 0:
        raise ValueError("positive C variants required")
    for split, family in FAMILIES:
        for index in range(variants):
            yield render(split, family, index)
