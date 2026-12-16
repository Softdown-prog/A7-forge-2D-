"""Trusted isolated web checks. No general HTML/CSS conformance claim."""

# The script is passed as a fixed argv item to the existing isolated Validator.
# Source is read as data. The final JSON line (behavior only) is added by the
# trusted generator, never evaluated as Python, JS or shell.
WEB_CHECK = r'''
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HTML_TAGS = set("form label input nav a table caption thead tbody tr th td ol li figure img figcaption main article h2 p div span".split())
HTML_ATTRS = set("for id name type value aria-label href scope start src alt aria-labelledby class".split())
PX = r"(?:0|[1-9][0-9]{0,5})px"
CSS_VALUES = {
    "box-sizing": r"border-box|content-box",
    "width": PX, "height": PX, "padding": PX, "border-width": PX,
    "border-style": r"solid|dashed", "display": r"flex|grid|block",
    "flex-direction": r"row|column", "gap": PX, "column-gap": PX,
    "flex-shrink": r"0|1", "grid-template-columns": PX + " " + PX,
    "color": r"rgb\([0-9]{1,3}, [0-9]{1,3}, [0-9]{1,3}\)",
    "font-size": PX, "line-height": PX, "text-align": r"center|left|right",
    "position": r"relative|absolute|static", "left": PX, "top": PX,
}
CLASS = r"\.[a-z][a-z0-9-]*"
SELECTOR = CLASS + r"(?:" + CLASS + r"| > [a-z][a-z0-9-]*)?"
RULE = re.compile(r"\s*(" + SELECTOR + r")\s*\{([^{}]+)\}")
DECLARATION = re.compile(r"\s*([a-z-]+)\s*:\s*([^;{}]+);")


class SyntaxFailure(ValueError):
    pass


def html_syntax(source):
    # A deliberately stricter, XML-compatible HTML fragment subset. Exclude
    # DTDs, active content, external markup and ambiguous error recovery.
    if "<!" in source or "<?" in source:
        raise SyntaxFailure("declarations outside fragment subset")
    try:
        root = ET.fromstring(source)
    except ET.ParseError as exc:
        raise SyntaxFailure(str(exc)) from exc
    for node in root.iter():
        if node.tag not in HTML_TAGS or not set(node.attrib) <= HTML_ATTRS:
            raise SyntaxFailure("unsupported HTML fragment tag/attribute")
        if node.tag in ("input", "img") and (len(node) or node.text):
            raise SyntaxFailure("void element has content")
    return root


def css_syntax(source):
    # Narrow grammar of explicit, non-nested rules and known property/value
    # forms. Unlike CSS error recovery, reject every unconsumed token.
    rules = []
    pos = 0
    while source[pos:].strip():
        match = RULE.match(source, pos)
        if not match:
            raise SyntaxFailure("invalid or unsupported rule")
        selector, body = match.groups()
        declarations = {}
        offset = 0
        while body[offset:].strip():
            decl = DECLARATION.match(body, offset)
            if not decl:
                raise SyntaxFailure("invalid declaration")
            name, value = decl.group(1), decl.group(2).strip()
            if name in declarations or name not in CSS_VALUES or not re.fullmatch(CSS_VALUES[name], value):
                raise SyntaxFailure("unsupported or invalid property/value")
            if name == "color" and any(int(x) > 255 for x in re.findall(r"[0-9]+", value)):
                raise SyntaxFailure("color channel outside subset")
            declarations[name] = value
            offset = decl.end()
        if not declarations:
            raise SyntaxFailure("empty rule")
        rules.append((selector, declarations))
        pos = match.end()
    if not rules:
        raise SyntaxFailure("empty stylesheet")
    return rules


def html_behavior(source, expected):
    from lxml import html
    # Independent HTML tree construction; no browser execution, no fetching
    # image URLs. XPath assertions come from the trusted synthetic oracle.
    root = html.fragment_fromstring(source, parser=html.HTMLParser(no_network=True))
    return all(root.xpath(expression) == value for expression, value in expected)


MEASURE = """({checks, rules}) => {
    if (!rules.every(([selector, declarations]) => {
        return CSS.supports('selector(' + selector + ')') &&
            Object.entries(declarations).every(([name, value]) => CSS.supports(name, value));
    })) throw Error('Chromium rejected a property or selector');
    const sheet = document.styleSheets[0];
    if (!sheet || sheet.cssRules.length !== rules.length) throw Error('CSSOM dropped rules');
    const rect = s => document.querySelector(s).getBoundingClientRect();
    return checks.map(c => {
        if (c[0] === 'style') return getComputedStyle(document.querySelector(c[1])).getPropertyValue(c[2]);
        if (c[0] === 'width') return rect(c[1]).width;
        if (c[0] === 'gap-x') return rect(c[2]).left - rect(c[1]).right;
        if (c[0] === 'offset-x') return rect(c[2]).left - rect(c[1]).left;
        throw Error('unknown measurement');
    });
}"""


def css_behavior(source, expected, rules):
    from playwright.sync_api import sync_playwright
    html_syntax(expected["fixture"])
    with sync_playwright() as pw:
        # Chromium runs only inside the existing no-network, resource-limited,
        # disposable Docker container (or an explicit trusted local fixture test).
        browser = pw.chromium.launch(executable_path="/usr/bin/chromium",
                                     args=["--disable-dev-shm-usage"])
        try:
            page = browser.new_page(viewport={"width": 1024, "height": 900},
                                    device_scale_factor=1)
            page.route("**/*", lambda route: route.abort())
            page.set_content("<!doctype html><html><head></head><body>" +
                             expected["fixture"] + "</body></html>")
            page.add_style_tag(content=source)
            actual = page.evaluate(MEASURE, {"checks": expected["checks"], "rules": rules})
            return actual == [c[-1] for c in expected["checks"]]
        finally:
            browser.close()


def main():
    language, mode, path = sys.argv[1:]
    source = Path(path).read_text(encoding="utf-8")
    expected = None
    if mode == "behavior":
        source, oracle = source.rsplit("\n", 1)
        expected = json.loads(oracle)
    try:
        parsed = html_syntax(source) if language == "html" else css_syntax(source)
    except SyntaxFailure as exc:
        print(("A7HtmlSyntax:" if language == "html" else "A7CssSyntax:"), exc, file=sys.stderr)
        return 1
    if mode == "syntax":
        return 0
    passed = (html_behavior(source, expected) if language == "html" else
              css_behavior(source, expected, parsed))
    return 0 if passed else 42


if __name__ == "__main__":
    sys.exit(main())
'''
