"""Synthetic Swift and Linux x86-64 Assembly with independent numeric oracles."""
from .dataset_families import Program

SWIFT_FAMILIES = (
    ("train", "closure"), ("train", "optional"),
    ("validation", "filter"), ("validation", "enum"),
    ("test", "struct"), ("test", "dictionary"),
)
ASM_FAMILIES = (
    ("train", "affine"), ("train", "mask"),
    ("validation", "threshold"), ("validation", "accumulator"),
    ("test", "lookup"), ("test", "gap"),
)
TEMPLATES = {"swift": SWIFT_FAMILIES, "assembly": ASM_FAMILIES}


def _swift(family, k):
    if family == "closure":
        code = ("func task(_ x: Int) -> Int {\n"
                f"    let offset = {k}\n"
                "    let transform: (Int) -> Int = { value in value + offset }\n"
                "    return transform(x)\n}")
        old, new = "value + offset", "value - offset"
        cases = [(str(x), x+k) for x in (-3, 0, 5)]
    elif family == "optional":
        code = f"func task(_ x: Int?) -> Int {{\n    return x ?? {k}\n}}"
        old, new = f"?? {k}", f"?? -{k}"
        cases = [("nil", k), ("0", 0), ("-4", -4)]
    elif family == "filter":
        code = (f"func task(_ xs: [Int]) -> Int {{\n"
                f"    return xs.filter {{ $0 >= {k} }}.count\n}}")
        old, new = ">=", ">"
        cases = [(str(xs), sum(x >= k for x in xs))
                 for xs in ([], [k], [k-1, k, k+1])]
    elif family == "enum":
        code = ("enum Mode { case regular, bonus }\n"
                "func task(_ mode: Mode) -> Int {\n    switch mode {\n"
                f"    case .regular: return 7\n    case .bonus: return {k}\n"
                "    }\n}")
        old, new = f"return {k}\n", f"return -{k}\n"
        cases = [(".regular", 7), (".bonus", k)]
    elif family == "struct":
        code = ("struct Counter {\n    var total: Int\n"
                "    mutating func add(_ amount: Int) { total += amount }\n}\n"
                "func task(_ x: Int) -> Int {\n"
                f"    var counter = Counter(total: {k})\n"
                "    counter.add(x)\n    return counter.total\n}")
        old, new = "total += amount", "total -= amount"
        cases = [(str(x), k+x) for x in (-3, 0, 4)]
    elif family == "dictionary":
        code = ("func task(_ key: Int) -> Int {\n"
                "    let values: [Int: Int] = [1: 7, 2: 9]\n"
                f"    return values[key, default: {k}]\n}}")
        old, new = f"default: {k}", f"default: -{k}"
        cases = [(str(x), {1: 7, 2: 9}.get(x,k)) for x in (1,2,-1)]
    else:
        raise ValueError("unknown Swift family")
    if code.count(old) != 1:
        raise ValueError("ambiguous Swift mutation")
    # Linux Glibc is the oracle's only import; never present in model input.
    oracle = "import Glibc\n" + "\n".join(
        f"if task({arg}) != {expected} {{ exit(42) }}" for arg, expected in cases)
    return code, code.replace("task(", "task(,", 1), code.replace(old,new,1), oracle+"\n"


def _assembly(family, k):
    # GNU as, AT&T syntax, SysV AMD64: RDI/RSI integers in, RAX integer out.
    # Only caller-saved registers; no external I/O or direct syscalls in source.
    if family == "affine":
        body = f"    imulq ${k}, %rdi, %rax\n    addq $3, %rax\n    ret"
        old, new = "addq $3", "subq $3"
        cases = [((x,), x*k+3) for x in (-3,0,5)]
    elif family == "mask":
        body = f"    movq %rdi, %rax\n    andq ${k}, %rax\n    ret"
        old, new = "andq", "xorq"
        cases = [((x,), x & k) for x in (0,k,65535)]
    elif family == "threshold":
        body = f"    xorl %eax, %eax\n    cmpq ${k}, %rdi\n    setge %al\n    ret"
        old, new = "setge", "setg"
        cases = [((x,), int(x>=k)) for x in (k-1,k,k+1)]
    elif family == "accumulator":
        body = (f"    movq ${k}, %rax\n    testq %rdi, %rdi\n    jle .Ldone\n"
                ".Lloop:\n    addq %rdi, %rax\n    decq %rdi\n    jne .Lloop\n.Ldone:\n    ret")
        old, new = "addq %rdi", "subq %rdi"
        cases = [((n,), k+max(n,0)*(max(n,0)+1)//2) for n in (-1,0,1,5)]
    elif family == "lookup":
        body = ("    cmpq $1, %rdi\n    je .Lone\n    cmpq $2, %rdi\n    je .Ltwo\n"
                f"    movq ${k}, %rax\n    ret\n"
                ".Lone:\n    movq $7, %rax\n    ret\n.Ltwo:\n    movq $9, %rax\n    ret")
        old, new = f"movq ${k}, %rax", f"movq $-{k}, %rax"
        # k must not coincide with the literal branch outputs.
        cases = [((x,), {1:7,2:9}.get(x,k)) for x in (1,2,-1)]
    elif family == "gap":
        body = f"    movq %rsi, %rax\n    subq %rdi, %rax\n    addq ${k}, %rax\n    ret"
        old, new = "subq %rdi", "addq %rdi"
        cases = [((a,b), b-a+k) for a,b in ((0,0),(-1,4),(3,1))]
    else:
        raise ValueError("unknown Assembly family")
    if body.count(old) != 1:
        raise ValueError("ambiguous Assembly mutation")
    prefix = ".text\n.globl task\ntask:\n"
    # A real GNU assembler must reject this invented opcode.
    syntax = prefix+"    a7_invalid_opcode\n"+body
    # Linux exit syscall occurs solely in this trusted test harness.
    lines = [".text", ".globl _start", "_start:"]
    for args, expected in cases:
        lines.extend(f"    movq ${value}, %{reg}" for value, reg in zip(args, ("rdi","rsi")))
        lines.extend(("    call task", f"    cmpq ${expected}, %rax", "    jne .La7_mismatch"))
    lines.extend(("    xorl %edi, %edi", "    jmp .La7_exit", ".La7_mismatch:",
                  "    movl $42, %edi", ".La7_exit:", "    movl $60, %eax", "    syscall"))
    return prefix+body, syntax, prefix+body.replace(old,new,1), "\n".join(lines)+"\n"


def programs(variants, language):
    if language not in TEMPLATES or type(variants) is not int or not 1 <= variants <= 100_000:
        raise ValueError("invalid native profile or variant count")
    for split, family in TEMPLATES[language]:
        for index in range(variants):
            k = index + 10  # avoids coinciding with fixed lookup constants
            clean, syntax, logic, test = (_swift(family,k) if language == "swift" else _assembly(family,k))
            if len({clean, syntax, logic}) != 3:
                raise ValueError("ambiguous native mutation")
            yield Program(language, split, language+"-"+family, index,
                          clean+"\n", syntax+"\n", logic+"\n", test)
