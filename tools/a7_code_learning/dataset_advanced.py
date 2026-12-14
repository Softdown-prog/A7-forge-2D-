"""Advanced synthetic structural families with independent oracles."""
from .dataset_families import Program

ADVANCED_FAMILIES = (("train", "inheritance"), ("train", "generic_box"),
                     ("validation", "exception_fallback"), ("validation", "record_shape"),
                     ("test", "async_pipeline"), ("test", "type_narrowing"))


def render(language, split, family, index):
    k = index + 2
    if family == "inheritance":
        py = f"class Base:\n    def score(self, x):\n        return x * {k}\n\nclass Bonus(Base):\n    def score(self, x):\n        return super().score(x) + {k}\n\ndef score(x):\n    return Bonus().score(x)\n"
        ts = f"class Base {{\n    score(x: number): number {{ return x * {k}; }}\n}}\nclass Bonus extends Base {{\n    score(x: number): number {{ return super.score(x) + {k}; }}\n}}\nfunction score(x: number): number {{ return new Bonus().score(x); }}\n"
        mutation = (f" + {k}", f" - {k}")
        cases = [(f"score({x})", (x+1)*k) for x in (-3, 0, 5)]
    elif family == "generic_box":
        py = f"from typing import Generic, TypeVar\nT = TypeVar('T')\n\nclass Box(Generic[T]):\n    def __init__(self, value: T):\n        self.value = value\n    def get(self) -> T:\n        return self.value\n\ndef boxed(x):\n    return Box(x).get() * {k}\n"
        ts = f"class Box<T> {{\n    constructor(private value: T) {{}}\n    get(): T {{ return this.value; }}\n}}\nfunction boxed(x: number): number {{ return new Box(x).get() * {k}; }}\n"
        mutation = (f" * {k}", f" + {k}")
        cases = [(f"boxed({x})", x*k) for x in (-2, 0, 7)]
    elif family == "exception_fallback":
        py = f"def safe_quotient(x, divisor):\n    try:\n        if divisor == 0:\n            raise ValueError('zero')\n        return x // divisor\n    except ValueError:\n        return -{k}\n"
        ts = f"function safe_quotient(x: number, divisor: number): number {{\n    try {{\n        if (divisor === 0) throw new Error('zero');\n        return Math.floor(x / divisor);\n    }} catch {{\n        return -{k};\n    }}\n}}\n"
        mutation = (f"return -{k}", f"return {k}")
        cases = [(f"safe_quotient({a}, {b})", a//b if b else -k) for a,b in ((8,3),(-7,3),(0,0),(9,0))]
    elif family == "record_shape":
        py = f"from typing import TypedDict\n\nclass Price(TypedDict):\n    unit: int\n    amount: int\n\ndef bill(item: Price):\n    return item['unit'] * item['amount'] + {k}\n"
        ts = f"interface Price {{ unit: number; amount: number; }}\nfunction bill(item: Price): number {{\n    return item.unit * item.amount + {k};\n}}\n"
        mutation = (f" + {k}", f" - {k}")
        if language == "python":
            cases = [(f"bill({{'unit': {a}, 'amount': {b}}})", a*b+k) for a,b in ((0,0),(2,3),(5,1))]
        else:
            cases = [(f"bill({{unit: {a}, amount: {b}}})", a*b+k) for a,b in ((0,0),(2,3),(5,1))]
    elif family == "async_pipeline":
        py = f"async def fetch_value(x):\n    return x + {k}\n\nasync def pipeline(x):\n    value = await fetch_value(x)\n    return value * 3\n"
        ts = f"async function fetch_value(x: number): Promise<number> {{ return x + {k}; }}\nasync function pipeline(x: number): Promise<number> {{\n    const value = await fetch_value(x);\n    return value * 3;\n}}\n"
        mutation = ("value * 3", "value + 3")
        cases = [(f"pipeline({x})", (x+k)*3) for x in (-k, 0, 4)]
    elif family == "type_narrowing":
        py = f"def measure(value):\n    if isinstance(value, str):\n        return len(value) + {k}\n    if isinstance(value, int):\n        return value * {k}\n    raise TypeError('unsupported')\n"
        ts = f"function measure(value: string | number): number {{\n    if (typeof value === 'string') return value.length + {k};\n    return value * {k};\n}}\n"
        mutation = (f" * {k}", f" + {k}")
        cases = [("measure('')", k), ("measure('abc')", 3+k), ("measure(0)", 0), ("measure(-3)", -3*k)]
    else:
        raise ValueError("unknown advanced family")
    clean = py if language == "python" else ts
    if clean.count(mutation[0]) != 1:
        raise ValueError("ambiguous advanced mutation")
    logic = clean.replace(*mutation, 1)
    syntax = clean + ")\n" if language == "python" else clean.rstrip()[:-1] + "\n"
    if family == "async_pipeline":
        if language == "python":
            test = "import asyncio\n" + "\n".join(f"assert asyncio.run({call}) == {answer}" for call,answer in cases)
        else:
            test = "async function verify(): Promise<void> {\n" + "\n".join(
                f"    if (await {call} !== {answer}) throw Error('oracle');" for call,answer in cases) + "\n}\nvoid verify();"
    elif language == "python":
        test = "\n".join(f"assert {call} == {answer}" for call,answer in cases)
    else:
        test = "\n".join(f"if ({call} !== {answer}) throw Error('oracle');" for call,answer in cases)
    return Program(language, split, f"{language}-{family}", index, clean, syntax, logic, test)


def advanced_programs(variants):
    for language in ("python", "typescript"):
        for split, family in ADVANCED_FAMILIES:
            for index in range(variants):
                yield render(language, split, family, index)
