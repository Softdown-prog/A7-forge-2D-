"""Synthetic Flask and Jinja2 families with local, framework-backed oracles."""

from .dataset_families import Program

FLASK = (
    ("train", "query-default"),
    ("train", "typed-route"),
    ("validation", "response-metadata"),
    ("validation", "blueprint-prefix"),
    ("test", "json-payload"),
    ("test", "redirect-target"),
)
JINJA2 = (
    ("train", "sequence-loop"),
    ("train", "conditional-branch"),
    ("validation", "macro-argument"),
    ("validation", "sort-filter"),
    ("test", "template-inheritance"),
    ("test", "empty-fallback"),
)
TEMPLATES = {"flask": FLASK, "jinja2": JINJA2}


def _flask(family, number):
    if family == "query-default":
        clean = f"""from flask import Flask, request

app = Flask(__name__)

@app.get('/tickets')
def tickets():
    quantity = request.args.get('quantity', default={number}, type=int)
    return {{'quantity': quantity}}
"""
        old, new = f"default={number}", f"default=-{number}"
        test = f"""client = app.test_client()
checks = [('/tickets', {number}), ('/tickets?quantity=9', 9), ('/tickets?quantity=NA', {number})]
observed = [(r.status_code, r.get_json()) for r in (client.get(url) for url, _ in checks)]
expected = [(200, {{'quantity': value}}) for _, value in checks]
"""
    elif family == "typed-route":
        clean = f"""from flask import Flask

app = Flask('inventory')

@app.get('/shelves/<int:shelf>')
def shelf_label(shelf):
    return 'R' + str(shelf + {number})
"""
        old, new = f"shelf + {number}", f"shelf - {number}"
        test = f"""client = app.test_client()
a = client.get('/shelves/3')
b = client.get('/shelves/north')
observed = [a.status_code, a.get_data(as_text=True), b.status_code]
expected = [200, 'R{number + 3}', 404]
"""
    elif family == "response-metadata":
        clean = f"""from flask import Flask, make_response

app = Flask(__name__)

@app.get('/calendar/<section>')
def calendar_section(section):
    response = make_response(section.upper(), 202)
    response.headers['X-Edition'] = '{number}'
    return response
"""
        old, new = "section.upper(), 202", "section.upper(), 200"
        test = f"""client = app.test_client()
r = client.get('/calendar/winter')
observed = [r.status_code, r.get_data(as_text=True), r.headers.get('X-Edition')]
expected = [202, 'WINTER', '{number}']
"""
    elif family == "blueprint-prefix":
        clean = f"""from flask import Blueprint, Flask

app = Flask('library')
collection = Blueprint('collection', __name__)

@collection.get('/summary')
def summary():
    return {{'volumes': {number}}}

app.register_blueprint(collection, url_prefix='/reading')
"""
        old, new = "url_prefix='/reading'", "url_prefix='/index'"
        test = f"""client = app.test_client()
r = client.get('/reading/summary')
observed = [r.status_code, r.get_json(), client.get('/summary').status_code]
expected = [200, {{'volumes': {number}}}, 404]
"""
    elif family == "json-payload":
        clean = f"""from flask import Flask, request

app = Flask('workshop')

@app.post('/parcels')
def box_total():
    parcel = request.get_json()
    units = parcel.get('units', 0)
    return {{'points': units * {number}}}, 201
"""
        old, new = f"units * {number}", f"units + {number}"
        test = f"""client = app.test_client()
orders = [{{'units': 0}}, {{'units': 3}}, {{}}]
observed = [(r.status_code, r.get_json()) for r in (client.post('/parcels', json=o) for o in orders)]
expected = [(201, {{'points': x}}) for x in (0, {3 * number}, 0)]
"""
    elif family == "redirect-target":
        clean = f"""from flask import Flask, redirect, url_for

app = Flask('schedule')

@app.get('/old-agenda')
def update_link():
    return redirect(url_for('agenda', week={number}), code=307)

@app.get('/agenda/<int:week>')
def agenda(week):
    return f'Agenda: {{week}}'
"""
        old, new = f"week={number}), code=307", f"week={number}, view='month'), code=307"
        test = f"""client = app.test_client()
a = client.get('/old-agenda')
b = client.get('/old-agenda', follow_redirects=True)
observed = [a.status_code, a.headers.get('Location'), b.status_code, b.get_data(as_text=True)]
expected = [307, '/agenda/{number}', 200, 'Agenda: {number}']
"""
    else:
        raise ValueError("unknown Flask family")
    return clean, old, new, "app.testing = True\n" + test


def _jinja(family, number):
    if family == "sequence-loop":
        template = '<ol start="%d">{%% for label in labels %%}<li>{{ label }}</li>{%% endfor %%}</ol>' % number
        clean = f"""from jinja2 import Environment

env = Environment(autoescape=True)
schedule = env.from_string({template!r})

def agenda(labels):
    return schedule.render(labels=labels)
"""
        old, new = "in labels %", "in labels | reverse %"
        test = f"""observed = [agenda(['café', 'almoço']), agenda([])]
expected = ['<ol start="{number}"><li>café</li><li>almoço</li></ol>', '<ol start="{number}"></ol>']
"""
    elif family == "conditional-branch":
        template = "{%% if score >= %d %%}Faixa avançada{%% else %%}Faixa inicial{%% endif %%}" % number
        clean = f"""from jinja2 import Template

banner = Template({template!r})

def headline(score):
    return banner.render(score=score)
"""
        old, new = f"score >= {number}", f"score > {number}"
        test = f"""observed = [headline(x) for x in ({number - 1}, {number}, {number + 1})]
expected = ['Faixa inicial', 'Faixa avançada', 'Faixa avançada']
"""
    elif family == "macro-argument":
        template = "{%% macro badge(count) %%}<strong class=\"edition-%d\">{{ count }}</strong>{%% endmacro %%}{{ badge(total) }}" % number
        clean = f"""from jinja2 import Environment, StrictUndefined

prototype = {template!r}

def badge_markup(total):
    engine = Environment(undefined=StrictUndefined, autoescape=True)
    return engine.from_string(prototype).render(total=total)
"""
        old, new = "badge(total)", "badge(total + 1)"
        test = f"""observed = [badge_markup(x) for x in (0, 8)]
expected = ['<strong class="edition-{number}">0</strong>', '<strong class="edition-{number}">8</strong>']
"""
    elif family == "sort-filter":
        template = "Lote %d: {{ values | sort | join(separator) }}" % number
        clean = f"""from jinja2 import DictLoader, Environment

renderer = Environment(loader=DictLoader({{'rank.txt': {template!r}}}))

def sorted_labels(values):
    return renderer.get_template('rank.txt').render(values=values, separator=' / ')
"""
        old, new = "values | sort | join", "values | sort(reverse=true) | join"
        test = f"""observed = [sorted_labels(['z', 'a', 'm']), sorted_labels(['b'])]
expected = ['Lote {number}: a / m / z', 'Lote {number}: b']
"""
    elif family == "template-inheritance":
        parent = "<main data-issue=\"%d\">{%% block page %%}Índice{%% endblock %%}</main>" % number
        child = "{% extends 'edition.html' %}{% block page %}{{ super() }}: {{ title }}{% endblock %}"
        clean = f"""from jinja2 import DictLoader, Environment, select_autoescape

pages = {{'edition.html': {parent!r}, 'story.html': {child!r}}}
press = Environment(loader=DictLoader(pages), autoescape=select_autoescape())

def article(title):
    return press.get_template('story.html').render(title=title)
"""
        old, new = "{{ super() }}: {{ title }}", "{{ title }}"
        test = f"""observed = [article('Manhã'), article('Tarde')]
expected = ['<main data-issue="{number}">Índice: Manhã</main>', '<main data-issue="{number}">Índice: Tarde</main>']
"""
    elif family == "empty-fallback":
        template = "<p data-series=\"%d\">{{ subtitle | default('Sem legenda', true) }}</p>" % number
        clean = f"""from jinja2 import Environment

caption = Environment(autoescape=True).from_string({template!r})

def display_caption(**context):
    return caption.render(**context)
"""
        old, new = ", true)", ")"
        test = f"""observed = [display_caption(), display_caption(subtitle=''), display_caption(subtitle='Mapa')]
expected = ['<p data-series="{number}">Sem legenda</p>'] * 2 + ['<p data-series="{number}">Mapa</p>']
"""
    else:
        raise ValueError("unknown Jinja2 family")
    return clean, old, new, test


def programs(variants, profile):
    if profile not in TEMPLATES or type(variants) is not int or not 1 <= variants <= 10_000:
        raise ValueError("invalid Flask/Jinja2 profile or variant count")
    render = _flask if profile == "flask" else _jinja
    for split, family in TEMPLATES[profile]:
        for index in range(variants):
            clean, old, new, test = render(family, index + 2)
            if clean.count(old) != 1:
                raise ValueError("ambiguous framework mutation")
            # Remove the colon from the first function definition, leaving test
            # fixtures out of the source and exercising the existing Python syntax check.
            lines = clean.splitlines(keepends=True)
            i = next(n for n, line in enumerate(lines) if line.startswith("def "))
            if not lines[i].endswith(":\n"):
                raise ValueError("malformed fixture function")
            lines[i] = lines[i][:-2] + "\n"
            yield Program("python", split, f"{profile}-{family}", index, clean, "".join(lines),
                          clean.replace(old, new, 1),
                          test + "if observed != expected:\n    raise SystemExit(42)\n")
