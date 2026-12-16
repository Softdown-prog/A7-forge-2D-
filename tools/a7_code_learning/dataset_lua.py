"""Original Lua 5.4 fixtures with independent Python-calculated oracles."""
from .dataset_families import Program

FAMILIES = (
    ("train", "closure"),
    ("train", "sequence"),
    ("validation", "substring"),
    ("validation", "lookup"),
    ("test", "metatable"),
    ("test", "numeric-loop"),
)

# Each family has an independent algorithm, a unique logic mutation and a
# deliberately malformed expression. K is a positive integer parameter.
TEMPLATES = {
    "closure": (
        "local function task(x)\n    local offset = K\n"
        "    local function shift(y) return y + offset end\n"
        "    return shift(x)\nend", "y + offset", "y - offset"),
    "sequence": (
        "local function task(xs)\n    local total = K\n"
        "    for _, x in ipairs(xs) do total = total + x end\n"
        "    return total\nend", "total + x", "total - x"),
    "substring": (
        "local function task(s)\n    return s:sub(K, K + 2)\nend",
        "K + 2", "K + 1"),
    "lookup": (
        "local function task(key)\n    local values = {red = 7, blue = 9}\n"
        "    return values[key] or K\nend", "or K", "or -K"),
    "metatable": (
        "local function task(key)\n    local prototype = {bonus = K}\n"
        "    local obj = setmetatable({score = 3}, {__index = prototype})\n"
        "    return obj[key]\nend", "bonus = K", "bonus = -K"),
    "numeric-loop": (
        "local function task(n)\n    local value = K\n"
        "    for i = 1, n do value = value + i * 2 end\n"
        "    return value\nend", "i * 2", "i * 3"),
}


def _literal(value):
    if value is None:
        return "nil"
    if isinstance(value, str):
        # Only internal ASCII fixture strings reach this function.
        return '"' + value + '"'
    if isinstance(value, list):
        return "{" + ", ".join(map(_literal, value)) + "}"
    return str(value)


def _cases(family, k):
    if family == "closure":
        return [(x, x + k) for x in (-3, 0, 5)]
    if family == "sequence":
        return [(xs, k + sum(xs)) for xs in ([], [-4, 2], [3, 3, 1])]
    if family == "lookup":
        return [("red", 7), ("blue", 9), ("unknown", k)]
    if family == "metatable":
        return [("score", 3), ("bonus", k), ("missing", None)]
    if family == "numeric-loop":
        return [(n, k + n * (n + 1)) for n in (0, 1, 5)]
    raise ValueError("unknown Lua family")


def _oracle(family, k):
    if family == "substring":
        # The repeated prefix has length k-1; expected suffix is independent
        # of Lua's substring implementation. Empty input tests the boundary.
        checks = [(f'string.rep("a", {k-1}) .. "XYZQ"', '"XYZ"'),
                  (f'string.rep("a", {k-1}) .. "X"', '"X"'), ('""', '""')]
    else:
        checks = [(_literal(arg), _literal(expected)) for arg, expected in _cases(family, k)]
    return "\n".join(f"if task({arg}) ~= {expected} then os.exit(42) end"
                     for arg, expected in checks) + "\n"


def programs(variants):
    if type(variants) is not int or not 1 <= variants <= 100_000:
        raise ValueError("invalid Lua variant count")
    for split, family in FAMILIES:
        template, old, new = TEMPLATES[family]
        if template.count(old) != 1:
            raise ValueError("ambiguous Lua mutation")
        for index in range(variants):
            k = index + 2
            clean = template.replace("K", str(k)) + "\n"
            logic = template.replace(old, new, 1).replace("K", str(k)) + "\n"
            # An unexpected token in the local function declaration is a
            # parser failure, not a runtime exception.
            syntax = clean.replace("task(", "task(,", 1)
            yield Program("lua", split, "lua-"+family, index,
                          clean, syntax, logic, _oracle(family, k))
