"""Parallel Rust, Go and Java tasks with independent Python expectations."""
from .dataset_families import Program

FAMILIES = (
    ("train", "scale"), ("train", "sum"),
    ("validation", "threshold"), ("validation", "count"),
    ("test", "lookup"), ("test", "gap"),
)

# Each template supplies one mutation site. Keep numeric parameters in the
# source even after mutation so different variants remain distinguishable.
RUST = {
    "scale": ("x *", "x +", "pub fn task(x: i32) -> i32 { x * K }"),
    "sum": ("+ K", "- K", "pub fn task(xs: &[i32]) -> i32 { xs.iter().sum::<i32>() + K }"),
    "threshold": (">=", ">", "pub fn task(x: i32) -> i32 { if x >= K { 1 } else { 0 } }"),
    "count": ("> K", ">= K", "pub fn task(xs: &[i32]) -> i32 {\n"
              "    xs.iter().filter(|&&x| x > K).count() as i32\n}"),
    "lookup": ("_ => K", "_ => -K", "pub fn task(x: i32) -> i32 {\n"
               "    match x { 1 => 7, 2 => 9, _ => K }\n}"),
    "gap": ("b - a", "a - b", "pub fn task(a: i32, b: i32) -> i32 { b - a + K }"),
}

GO = {
    "scale": ("x *", "x +", "func task(x int) int { return x * K }"),
    "sum": ("+=", "-=", "func task(xs []int) int {\n"
            "    total := K\n    for _, x := range xs { total += x }\n    return total\n}"),
    "threshold": (">=", ">", "func task(x int) int {\n    if x >= K { return 1 }\n    return 0\n}"),
    "count": ("> K", ">= K", "func task(xs []int) int {\n    n := 0\n"
              "    for _, x := range xs { if x > K { n++ } }\n    return n\n}"),
    "lookup": ("return K", "return -K", "func task(x int) int {\n"
               "    prices := map[int]int{1: 7, 2: 9}\n"
               "    if price, ok := prices[x]; ok { return price }\n    return K\n}"),
    "gap": ("b - a", "a - b", "func task(a, b int) int { return b - a + K }"),
}

JAVA = {
    "scale": ("x *", "x +", "static int task(int x) { return x * K; }"),
    "sum": ("+=", "-=", "static int task(int[] xs) {\n"
            "    int total = K;\n    for (int x : xs) total += x;\n    return total;\n}"),
    "threshold": (">=", ">", "static int task(int x) { return x >= K ? 1 : 0; }"),
    "count": ("> K", ">= K", "static int task(int[] xs) {\n"
              "    int n = 0;\n    for (int x : xs) if (x > K) n++;\n    return n;\n}"),
    "lookup": ("return K", "return -K", "static int task(int x) {\n"
               "    switch (x) { case 1: return 7; case 2: return 9; default: return K; }\n}"),
    "gap": ("b - a", "a - b", "static int task(int a, int b) { return b - a + K; }"),
}
TEMPLATES = {"rust": RUST, "go": GO, "java": JAVA}


def cases(family, k):
    if family == "scale":
        return [(x, x*k) for x in (-3, 0, 5)]
    if family == "sum":
        return [(xs, k+sum(xs)) for xs in ([], [-4, 2], [3, 3, 1])]
    if family == "threshold":
        return [(k-1, 0), (k, 1), (k+1, 1)]
    if family == "count":
        return [([], 0), ([k], 0), ([k-1, k, k+1, k+1], 2)]
    if family == "lookup":
        return [(1, 7), (2, 9), (-1, k)]
    if family == "gap":
        return [((a, b), k+b-a) for a, b in ((0, 0), (-1, 4), (3, 1))]
    raise ValueError("unknown family")


def oracle(language, family, k):
    checks = []
    for value, expected in cases(family, k):
        if isinstance(value, list):
            items = ", ".join(map(str, value))
            args = {"rust": "&["+items+"]", "go": "[]int{"+items+"}",
                    "java": "new int[]{"+items+"}"}[language]
        else:
            args = ", ".join(map(str, value)) if isinstance(value, tuple) else str(value)
        condition = f"task({args}) != {expected}"
        if language == "rust":
            checks.append("    if "+condition+" { std::process::exit(42); }")
        elif language == "go":
            checks.append('    if '+condition+' { println("mismatch"); return }')
        else:
            checks.append("    if (Sample."+condition+") System.exit(42);")
    body = "\n".join(checks)
    if language == "rust":
        return "fn main() {\n"+body+"\n}\n"
    if language == "go":
        return 'func main() {\n'+body+'\n    println("ok")\n}\n'
    return "class Oracle { public static void main(String[] args) {\n"+body+"\n} }\n"


def programs(variants, language):
    if type(variants) is not int or not 1 <= variants <= 100_000_000:
        raise ValueError("invalid variant count")
    for split, family in FAMILIES:
        old, new, template = TEMPLATES[language][family]
        if template.count(old) != 1:
            raise ValueError("ambiguous mutation")
        if language == "java":
            template = "class Sample {\n"+template+"\n}"
        elif language == "go":
            template = "package main\n\n"+template
        for index in range(variants):
            k = index + 2
            clean = template.replace("K", str(k)) + "\n"
            logic = template.replace(old, new).replace("K", str(k)) + "\n"
            if family in ("scale", "lookup"):
                syntax = clean.replace("task(", "task((", 1)
            elif family in ("sum", "count"):
                syntax = clean.rstrip()[:-1] + "\n"  # missing closing brace
            else:
                syntax = clean.replace(")", "", 1)
            yield Program(language, split, language+"-"+family, index, clean, syntax,
                          logic, oracle(language, family, k))
