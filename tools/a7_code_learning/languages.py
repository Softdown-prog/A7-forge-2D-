"""Feature extraction only. Compiler recipes are metadata for a trusted validator."""
import ast
from functools import lru_cache
import io
import json
from pathlib import Path
import re
import subprocess
import tokenize

# Extension, proposed tool, language constructs, diagnostic signatures.
PROFILES = {
    "python": ("py", "python.syntax", "def class try except async await yield import lambda", r"SyntaxError|IndentationError|NameError|TypeError|ModuleNotFoundError|ImportError"),
    "typescript": ("ts", "typescript.check", "interface type class extends implements keyof infer as export import async await", r"TS\d{4,5}"),
    "javascript": ("js", "javascript.syntax", "function const let var async await export require class", r"SyntaxError|ReferenceError|TypeError"),
    "c": ("c", "c.syntax", "struct typedef union enum sizeof include void", r"error:|warning:"),
    "cpp": ("cpp", "cpp.syntax", "namespace template typename class auto constexpr public", r"error:|warning:"),
    "rust": ("rs", "rust.check", "fn impl trait mut let match pub use enum", r"error(?:\[E\d+\])?"),
    "go": ("go", "go.compile", "package func defer go chan var range interface", r"syntax error|undefined:|cannot use"),
    "java": ("java", "java.compile", "public class extends implements static throws import", r"error:|Exception"),
    "csharp": ("cs", "csharp.compile", "namespace using class interface async await public", r"CS\d+"),
    "sql": ("sql", "sql.explain", "select from where create join group having insert update", r"syntax error|no such (?:column|table)"),
    "php": ("php", "php.lint", "function namespace use public echo foreach require", r"Parse error|Fatal error"),
    "html": ("html", "html.structure", "form label input table caption thead tbody tr th td nav main article figure img figcaption ol li a div span id aria-labelledby href alt", r"A7HtmlSyntax:"),
    "css": ("css", "css.structure", "display flex grid position width height color padding gap font-size line-height box-sizing text-align relative absolute", r"A7CssSyntax:"),
    "swift": ("swift", "swift.typecheck", "func let var struct enum switch case return mutating nil import guard if else in", r"error:"),
    "assembly": ("s", "assembly.assemble", "movq movl addq subq imulq andq xorq xorl cmpq testq setge setg jle je jne jmp decq ret call text globl", r"Error:"),
    "lua": ("lua", "lua.syntax", "local function end if then elseif else for while do repeat until return nil table pairs ipairs setmetatable __index", r"<name>|<eof>|unexpected symbol|unfinished string|expected"),
    "bash": ("sh", "bash.syntax", "function local for while case in do done if then fi esac return", r"syntax error"),
    "powershell": ("ps1", "powershell.syntax", "function param foreach switch if else return int array", r"A7ParserError:"),
    "pascal": ("pas", "pascal.compile", "program unit interface implementation function procedure begin end var const type record class constructor destructor inherited try finally case of array", r"Fatal: Syntax error"),
    "ruby": ("rb", "ruby.syntax", "def module class end rescue unless yield do", r"syntax error|NameError|ArgumentError"),
}
LEX = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\w+|[^\s]""", re.S)


def normalized(lang, text):
    words = set((PROFILES[lang][2] + " if else for return while break continue new in true false int number string").split())
    result = []
    for t in LEX.findall(text):
        if t.startswith(("//", "/*")):
            continue
        result.append(t.lower() if t.lower() in words else "ID" if t.isidentifier()
                      else "NUM" if t.isnumeric() else "STR" if t[0] in "\"'" else t)
    return result


def _python(text):
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            yield "tok:" + tokenize.tok_name[token.type]
            if token.type == tokenize.INDENT:
                yield f"indent:{len(token.string)}"
        tree = ast.parse(text)
        for node in ast.walk(tree):
            yield "ast:" + type(node).__name__
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                yield "scope:" + type(node).__name__
            if isinstance(node, ast.Name):
                yield "name:" + type(node.ctx).__name__
    except (SyntaxError, tokenize.TokenError, ValueError):
        yield "incomplete"


@lru_cache(maxsize=128)
def _typescript(text):
    result = subprocess.run(["node", str(Path(__file__).with_name("structure.cjs"))],
                            input=text, capture_output=True, text=True, check=True, timeout=30)
    return json.loads(result.stdout)


def features(lang, sources, *, structural=True):
    ext, _, keywords, _ = PROFILES[lang]
    yield "lang:" + lang
    for path, text in sources:
        yield "extension:" + Path(path).suffix
        tokens = normalized(lang, text)
        yield from tokens
        yield from ("pair:" + a + "|" + b for a, b in zip(tokens, tokens[1:]))
        for word in LEX.findall(text):
            if word.lower() in keywords.split():
                yield ext + ":" + word.lower()
        if structural and lang == "python":
            yield from _python(text)
        elif structural and lang == "typescript":
            yield from _typescript(text)


def diagnostic(lang, output):
    match = re.search(PROFILES[lang][3], output)
    return match[0] if match else None
