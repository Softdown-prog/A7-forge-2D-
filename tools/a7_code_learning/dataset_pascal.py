"""Original Pascal and Object Pascal programs and independent test statements."""
from .dataset_families import Program

FAMILIES = (
    ("train", "scale"), ("train", "procedure"),
    ("validation", "array_sum"), ("validation", "record_gap"),
    ("test", "class_counter"), ("test", "case_lookup"),
)

# A complete program can compile independently, with no oracle in the input.
ENTRY = "begin\nend.\n"


def with_oracle(source, test):
    """Insert trusted statements into the empty program entry point."""
    if not source.endswith(ENTRY) or not isinstance(test, str) or not test.strip():
        raise ValueError("Pascal behavior requires an empty program entry point and test")
    return source[:-len(ENTRY)] + "begin\n" + test + "\nend.\n"


def render(split, family, index):
    if (split, family) not in FAMILIES or type(index) is not int or not 0 <= index < 100_000_000:
        raise ValueError("invalid Pascal family, split or variant")
    k = index + 2
    header = "program Sample;\n"
    mode = "{$mode objfpc}\n" if family in ("class_counter", "record_gap") else "{$mode fpc}\n"
    if family == "scale":
        body = (f"function Scale(x: Int64): Int64;\nbegin\n  Scale := x * {k};\nend;\n")
        old, new = "x *", "x +"
        calls = [(f"Scale({x})", x*k) for x in (-3, 0, 5)]
    elif family == "procedure":
        body = (f"var value: Int64;\nprocedure Adjust(var x: Int64);\nbegin\n"
                f"  x := x + {k};\nend;\n")
        old, new = "x +", "x -"
        test = "\n".join(f"  value := {x}; Adjust(value); if value <> {x+k} then Halt(42);"
                         for x in (-2, 0, 7))
        calls = []
    elif family == "array_sum":
        body = ("function Sum(const xs: array of Int64): Int64;\nvar i: LongInt; total: Int64;\n"
                f"begin\n  total := {k};\n  for i := Low(xs) to High(xs) do total := total + xs[i];\n"
                "  Sum := total;\nend;\n")
        old, new = "total +", "total -"
        calls = [("Sum(["+", ".join(map(str, xs))+"])", k+sum(xs))
                 for xs in ([], [-4, 2], [3, 3, 1])]
    elif family == "record_gap":
        body = ("type TPair = record a, b: Int64; end;\n"
                "function Gap(a, b: Int64): Int64;\nvar p: TPair;\nbegin\n"
                f"  p.a := a; p.b := b; Result := p.b - p.a + {k};\nend;\n")
        old, new = "p.b - p.a", "p.a - p.b"
        calls = [(f"Gap({a}, {b})", k+b-a) for a,b in ((0,0), (-1,4), (3,1))]
    elif family == "class_counter":
        body = ("type TCounter = class\nprivate\n  FValue: Int64;\npublic\n"
                "  constructor Create;\n  function Add(step: Int64): Int64;\nend;\n"
                f"constructor TCounter.Create;\nbegin\n  inherited Create; FValue := {k};\nend;\n"
                "function TCounter.Add(step: Int64): Int64;\nbegin\n"
                "  FValue := FValue + step; Result := FValue;\nend;\n"
                "function Score(step: Int64): Int64;\nvar counter: TCounter;\nbegin\n"
                "  counter := TCounter.Create;\n  try\n    counter.Add(step); Result := counter.Add(2);\n"
                "  finally\n    counter.Free;\n  end;\nend;\n")
        old, new = "FValue + step", "FValue - step"
        calls = [(f"Score({x})", k+x+2) for x in (-3, 0, 4)]
    else:
        body = ("function Cost(key: Int64): Int64;\nbegin\n  case key of\n"
                "    1: Cost := 7;\n    2: Cost := 9;\n"
                f"    else Cost := {k};\n  end;\nend;\n")
        old, new = f"else Cost := {k}", f"else Cost := -{k}"
        calls = [("Cost(1)", 7), ("Cost(2)", 9), ("Cost(-1)", k)]
    if body.count(old) != 1:
        raise ValueError("ambiguous Pascal mutation")
    if calls:
        test = "\n".join(f"  if {call} <> {expected} then Halt(42);" for call, expected in calls)
    clean = header + mode + body + ENTRY
    logic = header + mode + body.replace(old, new, 1) + ENTRY
    # Exercise real grammar errors; all changes retain the variant constant.
    if family in ("scale", "case_lookup"):
        syntax = header.replace(";", "") + mode + body + ENTRY
    elif family in ("procedure", "array_sum"):
        syntax = clean[:-2] + "\n"  # missing final period
    else:
        syntax = clean.replace("end;\n", "end\n", 1)
    return Program("pascal", split, "pascal-"+family, index, clean, syntax, logic, test)


def programs(variants):
    if type(variants) is not int or not 1 <= variants <= 100_000_000:
        raise ValueError("invalid Pascal variant count")
    for split, family in FAMILIES:
        for index in range(variants):
            yield render(split, family, index)
