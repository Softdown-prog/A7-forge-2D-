"""Original JavaScript single-file families with independent executable oracles.

This module only constructs source strings. Validation and export remain
in the reviewed A7 code-forge pipeline; no program is executed here.
"""
import json

from .dataset_families import Program

# Family-level partitions. Never partition variants of a family across splits.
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
        raise ValueError("invalid variant index")
    k = index + 2
    if family == "affine":
        name = "affine"
        clean = f"function affine(x) {{\n  return x * {k} + {index};\n}}\n"
        mutation = ("x * ", "x + ")
        cases = [((-3,), -3*k+index), ((0,), index), ((4,), 4*k+index)]
    elif family == "accumulator":
        name = "sumOffset"
        clean = (f"function sumOffset(items) {{\n  let total = {index};\n"
                 "  for (const value of items) total += value;\n"
                 "  return total;\n}\n")
        mutation = ("total += value", "total -= value")
        cases = [(([],), index), (([2, -4],), index-2), (([1, 2, 3],), index+6)]
    elif family == "clamp_low":
        name = "clampLow"
        clean = f"function clampLow(x) {{\n  if (x < {k}) return {k};\n  return x;\n}}\n"
        mutation = ("x < ", "x > ")
        cases = [((k-2,), k), ((k,), k), ((k+3,), k+3)]
    elif family == "mapping":
        name = "getPrice"
        clean = (f"function getPrice(key) {{\n  const table = {{red: {k}, blue: {k+3}}};\n"
                 "  return Object.hasOwn(table, key) ? table[key] : -1;\n}\n")
        mutation = (": -1", ": 0")
        cases = [(("red",), k), (("blue",), k+3), (("missing",), -1)]
    elif family == "recursion":
        name = "scaledFactorial"
        clean = (f"function scaledFactorial(n) {{\n  if (n === 0) return {k};\n"
                 "  return n * scaledFactorial(n - 1);\n}\n")
        mutation = ("n * scaledFactorial", "n + scaledFactorial")
        cases = [((0,), k), ((1,), k), ((4,), 24*k)]
    elif family == "linear_search":
        name = "findTarget"
        clean = ("function findTarget(items, target) {\n"
                 "  let index = 0;\n  while (index < items.length) {\n"
                 "    if (items[index] === target) return index;\n"
                 "    index++;\n  }\n"
                 f"  return -{k};\n}}\n")
        mutation = (" === target", " !== target")
        cases = [(([], k), -k), (([k+1, k, k], k), 1), (([k+1], k), -k)]
    else:
        raise ValueError("unknown JavaScript family")

    if clean.count(mutation[0]) != 1:
        raise ValueError("ambiguous JavaScript mutation")
    logic = clean.replace(*mutation, 1)
    # Missing terminal closing brace is a syntax error, never a behavior label.
    syntax = clean.rstrip()[:-1] + "\n"
    test = "\n".join(
        f"if ({name}({', '.join(json.dumps(arg) for arg in args)}) !== {json.dumps(expected)}) "
        "throw Error('oracle');"
        for args, expected in cases
    )
    return Program("javascript", split, "javascript-"+family, index, clean, syntax, logic, test)


def programs(variants):
    if type(variants) is not int or variants <= 0:
        raise ValueError("positive variants required")
    for split, family in FAMILIES:
        for index in range(variants):
            yield render(split, family, index)
