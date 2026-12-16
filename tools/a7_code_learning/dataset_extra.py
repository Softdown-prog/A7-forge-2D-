"""Additional single-file profiles with shared arithmetic expectations."""
import json

from .dataset_families import Program
from .dataset_multilang import FAMILIES, cases

# Body, mutation site and replacement. K is the per-variant constant.
CS = {
    "scale": ("return x * K;", "*", "+"),
    "sum": ("int n = K; foreach (int x in xs) n += x; return n;", "+=", "-="),
    "threshold": ("return x >= K ? 1 : 0;", ">=", ">"),
    "count": ("int n = 0; foreach (int x in xs) if (x > K) n++; return n;", "> K", ">= K"),
    "lookup": ("return x == 1 ? 7 : (x == 2 ? 9 : K);", ": K", ": -K"),
    "gap": ("return b - a + K;", "b - a", "a - b"),
}
PHP = {
    "scale": ("return $x * K;", "*", "+"),
    "sum": ("return K + array_sum($xs);", "+", "-"),
    "threshold": ("return $x >= K ? 1 : 0;", ">=", ">"),
    "count": ("$n = 0; foreach ($xs as $x) if ($x > K) $n++; return $n;", "> K", ">= K"),
    "lookup": ("return [1 => 7, 2 => 9][$x] ?? K;", "?? K", "?? -K"),
    "gap": ("return $b - $a + K;", "$b - $a", "$a - $b"),
}
RUBY = {
    "scale": ("x * K", "*", "+"),
    "sum": ("K + xs.sum", "+", "-"),
    "threshold": ("x >= K ? 1 : 0", ">=", ">"),
    "count": ("xs.count { |x| x > K }", "> K", ">= K"),
    "lookup": ("{1 => 7, 2 => 9}.fetch(x, K)", ", K", ", -K"),
    "gap": ("b - a + K", "b - a", "a - b"),
}
SQL = {
    "scale": ("x * K", "*", "+"),
    "sum": ("K + COALESCE(SUM(x), 0)", "+", "-"),
    "threshold": ("CASE WHEN x >= K THEN 1 ELSE 0 END", ">=", ">"),
    "count": ("COUNT(CASE WHEN x > K THEN 1 END)", "> K", ">= K"),
    "lookup": ("CASE x WHEN 1 THEN 7 WHEN 2 THEN 9 ELSE K END", "ELSE K", "ELSE -K"),
    "gap": ("b - a + K", "b - a", "a - b"),
}
TEMPLATES = {"csharp": CS, "php": PHP, "ruby": RUBY, "sql": SQL}


def query(body, examples):
    selects = []
    for i, (value, _) in enumerate(examples):
        if isinstance(value, tuple):
            source = f"SELECT {value[0]} AS a, {value[1]} AS b"
        elif isinstance(value, list):
            source = " UNION ALL ".join(f"SELECT {x} AS x" for x in value) or "SELECT 0 AS x WHERE 0"
        else:
            source = f"SELECT {value} AS x"
        selects.append(f"SELECT {i} AS seq, {body} AS answer FROM ({source})")
    return " UNION ALL\n".join(selects) + " ORDER BY seq;\n"


def render(lang, family, body, examples):
    if lang == "sql":
        return query(body, examples), json.dumps([[i, y] for i, (_, y) in enumerate(examples)])
    array = family in ("count", "sum")
    args = "xs" if array else "a, b" if family == "gap" else "x"
    checks = []
    for value, expected in examples:
        arg = ", ".join(map(str, value)) if isinstance(value, tuple) else str(value)
        if lang == "csharp":
            if array:
                arg = "new int[]{" + arg[1:-1] + "}"
            checks.append(f"if (Sample.Task({arg}) != {expected}) System.Environment.Exit(42);")
        elif lang == "php":
            checks.append(f"if (task({arg}) !== {expected}) exit(42);")
        else:
            checks.append(f"exit(42) unless task({arg}) == {expected}")
    test = "\n".join(checks) + "\n"
    if lang == "csharp":
        params = "int[] xs" if array else "int " + args.replace(", ", ", int ")
        return ("class Sample { public static int Task("+params+") { "+body+" } }\n",
                "class Oracle { static void Main() {\n"+test+"} }\n")
    if lang == "php":
        return "<?php\nfunction task($"+args.replace(", ", ", $")+") { "+body+" }\n", test
    return "def task("+args+")\n  "+body+"\nend\n", test


def programs(variants, language):
    if type(variants) is not int or not 1 <= variants <= 100_000_000:
        raise ValueError("invalid variant count")
    for split, family in FAMILIES:
        body, old, new = TEMPLATES[language][family]
        if body.count(old) != 1:
            raise ValueError("ambiguous mutation")
        for index in range(variants):
            k = index + 2
            examples = cases(family, k)
            clean, test = render(language, family, body.replace("K", str(k)), examples)
            mutant = body.replace(old, new).replace("K", str(k))
            logic, _ = render(language, family, mutant, examples)
            if language == "sql":
                syntax = clean.replace("SELECT ", "SELECT , ", 1)
            elif language == "ruby":
                syntax = clean.replace("task(", "task(, ", 1)
            else:
                syntax = clean.replace("return ", "return ) ", 1)
            yield Program(language, split, language+"-"+family, index, clean, syntax, logic, test)
