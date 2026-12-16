"""Deterministic C++17 examples. Only the separate validator runs code."""
from .dataset_families import Program

FAMILIES = (
    ("train", "template_scale"), ("train", "vector_sum"),
    ("validation", "counter"), ("validation", "filter"),
    ("test", "optional"), ("test", "pair_gap"),
)


def render(split, family, index):
    if (split, family) not in FAMILIES or type(index) is not int or not 0 <= index < 10**8:
        raise ValueError("invalid C++ family, split or variant")
    k = index + 2
    if family == "template_scale":
        clean = f"template<class T> constexpr T scale(T x) {{ return x * {k}; }}\n"
        mutation = ("x *", "x +")
        cases = [(f"scale({x})", x*k) for x in (-3, 0, 5)]
    elif family == "vector_sum":
        clean = ("#include <vector>\nint sum(const std::vector<int>& xs) {\n"
                 f"  int total = {k};\n"
                 "  for (auto x : xs) total += x;\n  return total;\n}\n")
        mutation = ("+=", "-=")
        cases = [("sum({})", k), ("sum({-2,3})", k+1), ("sum({4,4})", k+8)]
    elif family == "counter":
        clean = (f"class Counter {{\n  int value = {k};\npublic:\n"
                 "  int add(int step) { return value += step; }\n};\n")
        mutation = ("+=", "-=")
        cases = [(f"Counter{{}}.add({x})", k+x) for x in (0, -2, 3)]
    elif family == "filter":
        clean = ("#include <algorithm>\n#include <initializer_list>\n"
                 "int above(std::initializer_list<int> xs) {\n"
                 "  return std::count_if(xs.begin(), xs.end(), "
                 f"[](int x) {{ return x > {k}; }});\n}}\n")
        mutation = ("x >", "x >=")
        cases = [("above({})", 0), (f"above({{{k}}})", 0),
                 (f"above({{{k-1},{k},{k+1}}})", 1)]
    elif family == "optional":
        clean = ("#include <optional>\nint resolve(std::optional<int> x) {\n"
                 f"  return x.value_or({k});\n}}\n")
        mutation = ("value_or(", "value_or(-")
        cases = [("resolve(0)", 0), ("resolve(-1)", -1), ("resolve(std::nullopt)", k)]
    else:
        clean = ("#include <utility>\nint gap(std::pair<int,int> p) {\n"
                 f"  auto [a,b] = p;\n  return b - a + {k};\n}}\n")
        mutation = ("b - a", "a - b")
        cases = [(f"gap({{{a},{b}}})", k+b-a) for a,b in ((2,2), (-1,3), (5,1))]
    if clean.count(mutation[0]) != 1:
        raise ValueError("ambiguous mutation")
    syntax = clean.replace("return ", "return ) ", 1)
    logic = clean.replace(*mutation, 1)
    checks = "".join(f"  if ({call} != {expected}) return 42;\n" for call, expected in cases)
    test = "int main() {\n" + checks + "  return 0;\n}\n"
    return Program("cpp", split, "cpp-"+family, index, clean, syntax, logic, test)


def programs(variants):
    if type(variants) is not int or not 1 <= variants <= 10**8:
        raise ValueError("invalid C++ variant count")
    for split, family in FAMILIES:
        for index in range(variants):
            yield render(split, family, index)
