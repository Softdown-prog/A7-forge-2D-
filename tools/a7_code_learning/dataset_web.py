"""HTML fragments and CSS stylesheets; original synthetic families and JSON oracles."""
import json

from .dataset_families import Program

HTML = (
    ("train", "form-label"),
    ("train", "navigation"),
    ("validation", "data-table"),
    ("validation", "ordered-list"),
    ("test", "figure"),
    ("test", "landmark"),
)
CSS = (
    ("train", "box"),
    ("train", "flex"),
    ("validation", "grid"),
    ("validation", "cascade"),
    ("test", "typography"),
    ("test", "position"),
)
TEMPLATES = {"html": HTML, "css": CSS}


def _html(family, k):
    if family == "form-label":
        clean = (f'<form><label for="field-{k}">Quantidade</label>'
                 f'<input id="field-{k}" name="quantity" type="number" value="{k}"/></form>')
        old, new = f'for="field-{k}"', 'for="missing"'
        checks = [["string(//label/@for)", f"field-{k}"],
                  ["count(//input[@id=//label/@for])", 1],
                  ["string(//input/@value)", str(k)]]
    elif family == "navigation":
        clean = (f'<nav aria-label="Atalhos"><a href="#chapter-{k}">Capítulo</a>'
                 f'<a href="#appendix-{k}">Anexo</a></nav>')
        old, new = f'href="#chapter-{k}"', f'href="#appendix-{k}"'
        checks = [["count(//nav/a)", 2], ["string(//a[1]/@href)", f"#chapter-{k}"],
                  ["string(//a[2]/@href)", f"#appendix-{k}"]]
    elif family == "data-table":
        clean = (f'<table><caption>Estoque {k}</caption><thead><tr><th scope="col">Item</th>'
                 f'<th scope="col">Total</th></tr></thead><tbody><tr><td>Caixa</td>'
                 f'<td>{k}</td></tr></tbody></table>')
        old, new = '</td></tr></tbody>', '</td><td>0</td></tr></tbody>'
        checks = [["count(//thead/tr/th[@scope='col'])", 2],
                  ["count(//tbody/tr/td)", 2], ["string(//tbody/tr/td[2])", str(k)]]
    elif family == "ordered-list":
        clean = (f'<ol start="{k}"><li>Preparar</li><li>Verificar</li>'
                 f'<li>Finalizar</li></ol>')
        old, new = '<li>Verificar</li><li>Finalizar</li>', '<li>Finalizar</li><li>Verificar</li>'
        checks = [["string(//ol/@start)", str(k)], ["count(//ol/li)", 3],
                  ["string(//ol/li[2])", "Verificar"]]
    elif family == "figure":
        clean = (f'<figure><img src="asset-{k}.png" alt="Mapa da região {k}"/>'
                 f'<figcaption>Região {k}</figcaption></figure>')
        old, new = f'alt="Mapa da região {k}"', 'alt=""'
        checks = [["string(//figure/img/@alt)", f"Mapa da região {k}"],
                  ["string(//figure/figcaption)", f"Região {k}"]]
    elif family == "landmark":
        clean = (f'<main><article aria-labelledby="title-{k}"><h2 id="title-{k}">Notícia {k}</h2>'
                 f'<p>Resumo da edição.</p></article></main>')
        old, new = f'aria-labelledby="title-{k}"', 'aria-labelledby="missing"'
        checks = [["count(//main/article/h2[@id=//article/@aria-labelledby])", 1],
                  ["string(//article/h2)", f"Notícia {k}"]]
    else:
        raise ValueError("unknown HTML family")
    # All fixtures have an explicit root closing tag. Remove its final delimiter.
    return clean, clean[:-1], clean.replace(old, new, 1), checks


def _css(family, k):
    if family == "box":
        clean = (f'.tile {{ box-sizing: border-box; width: {k}px; padding: 8px; '
                 'border-width: 2px; border-style: solid; }')
        old, new = f'width: {k}px', f'width: {k+1}px'
        fixture = '<div class="tile">Item</div>'
        checks = [["style", ".tile", "box-sizing", "border-box"],
                  ["style", ".tile", "width", f"{k}px"], ["width", ".tile", k]]
    elif family == "flex":
        clean = (f'.toolbar {{ display: flex; flex-direction: row; gap: {k}px; }} '
                 '.toolbar > span { width: 20px; flex-shrink: 0; }')
        old, new = f'gap: {k}px', f'gap: {k+1}px'
        fixture = '<div class="toolbar"><span class="first">A</span><span class="second">B</span></div>'
        checks = [["style", ".toolbar", "display", "flex"],
                  ["style", ".toolbar", "column-gap", f"{k}px"],
                  ["gap-x", ".first", ".second", k]]
    elif family == "grid":
        clean = (f'.board {{ display: grid; grid-template-columns: 40px {k}px; column-gap: 6px; }}')
        old, new = f'40px {k}px', f'40px {k+1}px'
        fixture = '<div class="board"><div>A</div><div class="cell">B</div></div>'
        checks = [["style", ".board", "grid-template-columns", f"40px {k}px"],
                  ["width", ".cell", k]]
    elif family == "cascade":
        r, g = divmod(k, 256)
        color = f"rgb({r}, {g}, 80)"
        clean = f'.note {{ color: rgb(1, 2, 3); }} .note.active {{ color: {color}; }}'
        old, new = '.note.active', '.note.inactive'
        fixture = '<div><p class="note">Base</p><p class="note active">Ativo</p></div>'
        checks = [["style", ".note.active", "color", color],
                  ["style", ".note:not(.active)", "color", "rgb(1, 2, 3)"]]
    elif family == "typography":
        clean = (f'.caption {{ font-size: {k}px; line-height: {k+4}px; text-align: center; }}')
        old, new = 'text-align: center', 'text-align: right'
        fixture = '<p class="caption">Legenda</p>'
        checks = [["style", ".caption", "font-size", f"{k}px"],
                  ["style", ".caption", "line-height", f"{k+4}px"],
                  ["style", ".caption", "text-align", "center"]]
    elif family == "position":
        clean = ('.frame { position: relative; width: 800px; height: 800px; } '
                 f'.pin {{ position: absolute; left: {k}px; top: 4px; width: 10px; height: 10px; }}')
        old, new = f'left: {k}px', f'left: {k+1}px'
        fixture = '<div class="frame"><div class="pin">X</div></div>'
        checks = [["style", ".pin", "position", "absolute"],
                  ["offset-x", ".frame", ".pin", k]]
    else:
        raise ValueError("unknown CSS family")
    return clean, clean.replace(":", "=", 1), clean.replace(old, new, 1), {
        "fixture": fixture, "checks": checks}


def programs(variants, language):
    if language not in TEMPLATES or type(variants) is not int or not 1 <= variants <= 10_000:
        raise ValueError("invalid web profile or variant count")
    for split, family in TEMPLATES[language]:
        for index in range(variants):
            k = index * 2 + 40 if language == "css" else index + 2
            clean, syntax, logic, checks = (_html(family, k) if language == "html" else _css(family, k))
            if len({clean, syntax, logic}) != 3:
                raise ValueError("ambiguous web mutation")
            yield Program(language, split, language+"-"+family, index,
                          clean+"\n", syntax+"\n", logic+"\n",
                          json.dumps(checks, ensure_ascii=True, separators=(",", ":")))
