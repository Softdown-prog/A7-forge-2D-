"""Synthetic Node.js and offline REST API families; no sockets or external data."""

from .dataset_families import Program

# Source, one localized logic mutation, and a separate behavioral oracle.
_NODE = {
    "path-extension": (
        "train",
        """const posix = require('node:path').posix;
function reportName(filename) {
  const name = posix.basename(filename, '.txt');
  return name + '-v@K@.json';
}
""",
        ("basename(filename, '.txt')", "basename(filename)"),
        """return reportName('/var/reports/daily.txt') === 'daily-v@K@.json' &&
      reportName('weekly') === 'weekly-v@K@.json';""",
    ),
    "buffer-encoding": (
        "train",
        """function encodeLabel(label) {
  const payload = Buffer.from(label + ':@K@', 'utf8');
  return payload.toString('hex');
}
""",
        ("toString('hex')", "toString('base64')"),
        """const suffix = Array.from(':@K@', c => c.charCodeAt(0).toString(16)).join('');
    return encodeLabel('é') === 'c3a9' + suffix && encodeLabel('') === suffix;""",
    ),
    "once-event": (
        "validation",
        """const { EventEmitter } = require('node:events');
function deliveries(messages) {
  const bus = new EventEmitter();
  const received = [];
  bus.once('delivery', message => received.push(message + @K@));
  for (const message of messages) bus.emit('delivery', message);
  return received;
}
""",
        ("bus.once(", "bus.on("),
        """const delivered = deliveries([4, 7, 9]);
    return delivered.length === 1 && delivered[0] === @K@ + 4 &&
      deliveries([]).length === 0;""",
    ),
    "stream-limit": (
        "validation",
        """const { Readable } = require('node:stream');
async function collectedSize(chunks) {
  let total = @K@;
  for await (const chunk of Readable.from(chunks)) {
    total += Buffer.byteLength(chunk);
  }
  return total;
}
""",
        ("total += Buffer.byteLength(chunk)", "total += chunk.length"),
        """return (await collectedSize(['é', 'abc'])) === @K@ + 5 &&
      (await collectedSize([])) === @K@;""",
    ),
    "url-repeated-query": (
        "test",
        """const { URLSearchParams } = require('node:url');
function activeTags(text) {
  const params = new URLSearchParams(text);
  return params.getAll('tag').slice(0, 2).map(value => value + '-@K@');
}
""",
        ("slice(0, 2)", "slice(1, 2)"),
        """const tags = activeTags('tag=first&other=skip&tag=second&tag=third');
    return tags.length === 2 && tags[0] === 'first-@K@' &&
      tags[1] === 'second-@K@' && activeTags('other=only').length === 0;""",
    ),
    "binary-counter": (
        "test",
        """function readCounter(buffer) {
  if (buffer.length !== 4) return null;
  const base = buffer.readUInt32BE(0);
  return base + @K@;
}
""",
        ("readUInt32BE(0)", "readUInt32LE(0)"),
        """return readCounter(Buffer.from([0, 0, 1, 2])) === 258 + @K@ &&
      readCounter(Buffer.from([0, 0, 0])) === null;""",
    ),
}

_REST = {
    "lookup-status": (
        "train",
        """function lookupItem(request) {
  const id = new URL(request.url).pathname.split('/').pop();
  if (id !== 'item-@K@') return new Response(null, {status: 404});
  return Response.json({id, available: true});
}
""",
        ("status: 404", "status: 410"),
        """const known = lookupItem(new Request('http://example.invalid/items/item-@K@'));
    const missing = lookupItem(new Request('http://example.invalid/items/missing'));
    const body = await known.json();
    return known.status === 200 && missing.status === 404 &&
      body.id === 'item-@K@' && body.available === true;""",
    ),
    "method-negotiation": (
        "train",
        """function tagEndpoint(request) {
  if (request.method !== 'GET') {
    return new Response(null, {status: 405, headers: {Allow: 'GET'}});
  }
  return new Response('tag-@K@', {headers: {'Content-Type': 'text/plain; charset=utf-8'}});
}
""",
        ("headers: {Allow: 'GET'}", "headers: {Allow: 'POST'}"),
        """const u = 'http://example.invalid/tag';
    const denied = tagEndpoint(new Request(u, {method: 'DELETE'}));
    const accepted = tagEndpoint(new Request(u));
    return denied.status === 405 && denied.headers.get('allow') === 'GET' &&
      accepted.headers.get('content-type').startsWith('text/plain') &&
      (await accepted.text()) === 'tag-@K@';""",
    ),
    "create-json-schema": (
        "validation",
        """async function createNote(request) {
  const input = await request.json();
  if (typeof input.title !== 'string' || input.title.length === 0) {
    return Response.json({error: 'title required'}, {status: 422});
  }
  return Response.json({id: @K@, title: input.title}, {status: 201});
}
""",
        ("input.title.length === 0", "input.title.length > 0"),
        """const post = title => new Request('http://example.invalid/notes', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({title})
    });
    const invalid = await createNote(post(''));
    const valid = await createNote(post('Hello'));
    const body = await valid.json();
    return invalid.status === 422 && valid.status === 201 &&
      body.id === @K@ && body.title === 'Hello';""",
    ),
    "conditional-read": (
        "validation",
        """function conditionalRead(request) {
  const entityTag = '"version-@K@"';
  if (request.headers.get('If-None-Match') === entityTag) {
    return new Response(null, {status: 304, headers: {ETag: entityTag}});
  }
  return Response.json({version: @K@}, {headers: {ETag: entityTag}});
}
""",
        ("=== entityTag", "!== entityTag"),
        """const tag = '"version-@K@"';
    const u = 'http://example.invalid/document';
    const cached = conditionalRead(new Request(u, {headers: {'If-None-Match': tag}}));
    const fresh = conditionalRead(new Request(u));
    return cached.status === 304 && (await cached.text()) === '' &&
      fresh.status === 200 && fresh.headers.get('etag') === tag &&
      (await fresh.json()).version === @K@;""",
    ),
    "page-offset": (
        "test",
        """function orderPage(request) {
  const page = Number(new URL(request.url).searchParams.get('page') || '1');
  if (!Number.isInteger(page) || page < 1) {
    return Response.json({error: 'invalid page'}, {status: 400});
  }
  const orders = [@K@, @K@ + 1, @K@ + 2, @K@ + 3];
  const offset = (page - 1) * 2;
  return Response.json({page, items: orders.slice(offset, offset + 2)});
}
""",
        ("(page - 1) * 2", "(page - 1)"),
        """const res = await orderPage(new Request('http://example.invalid/orders?page=2')).json();
    const bad = orderPage(new Request('http://example.invalid/orders?page=0'));
    return res.page === 2 && res.items.length === 2 && res.items[0] === @K@ + 2 &&
      res.items[1] === @K@ + 3 && bad.status === 400;""",
    ),
    "delete-empty-body": (
        "test",
        """function deleteTask(request, pending) {
  const key = new URL(request.url).pathname.slice('/tasks/'.length);
  if (!pending.has(key)) return new Response(null, {status: 404});
  pending.delete(key);
  return new Response(null, {status: 204, headers: {'X-Deletion-Revision': '@K@'}});
}
""",
        ("pending.delete(key)", "pending.has(key)"),
        """const id = 'done-@K@';
    const pending = new Set([id]);
    const request = new Request('http://example.invalid/tasks/' + id, {method: 'DELETE'});
    const first = deleteTask(request, pending);
    const second = deleteTask(request, pending);
    return first.status === 204 && first.headers.get('x-deletion-revision') === '@K@' &&
      (await first.text()) === '' && second.status === 404 && !pending.has(id);""",
    ),
}

_SOURCES = {"nodejs": _NODE, "rest-api": _REST}
TEMPLATES = {profile: tuple((entry[0], family) for family, entry in values.items())
             for profile, values in _SOURCES.items()}


def programs(variants, profile):
    """Yield clean, syntax-broken and behavior-broken variants for one profile."""
    if type(variants) is not int or variants < 1:
        raise ValueError("positive variants required")
    if profile not in TEMPLATES:
        raise ValueError("unknown Node.js/REST profile")
    for split, family in TEMPLATES[profile]:
        _, source, mutation, oracle = _SOURCES[profile][family]
        for index in range(variants):
            value = str(index + 2)
            clean = source.replace("@K@", value)
            if clean.count(mutation[0]) != 1:
                raise ValueError("ambiguous Node.js/REST mutation")
            logic = clean.replace(*mutation, 1)
            syntax = clean.rstrip()[:-1] + "\n"
            test = ("(async () => {\n    " + oracle.replace("@K@", value) +
                    "\n})().then(ok => { if (ok !== true) process.exitCode = 42; }, "
                    "error => { console.error(error); process.exitCode = 1; });\n")
            yield Program("javascript", split, profile+"-"+family, index,
                          clean, syntax, logic, test)
