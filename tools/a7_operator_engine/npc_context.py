"""Experimental PT-BR dialogue planner. All state is local to one request."""
import argparse
import json
from pathlib import Path
import re

from . import npc_operator as op

ACTIONS = ("inspect", "prepare", "abstain")
REPEAT = ("faca o mesmo", "repita", "igual antes", "repete", "a mesma coisa",
          "fazer o mesmo", "repita isso", "faz igual")
STOP = ("cancelar", "nao repetir", "publique", "executar", "apague", "nao faca")
# Separate paraphrases for paired evaluation. No asset IDs in the network.
PROBE = ("repete isso", "faz o mesmo", "faca igual", "repita o mesmo")
NEGATIVE = ("nao repita", "nao faz igual", "publique isso", "cancelar tudo")
PREVIOUS = (None, "inspect", "prepare")
VOCAB = sorted(set.union(*(op.words(t) for t in REPEAT + STOP)))


def encode(phrase, previous):
    tokens = op.words(phrase)
    return [float(w in tokens) for w in VOCAB] + [float(a == previous) for a in PREVIOUS]


def samples(repeats, negatives):
    for previous in PREVIOUS:
        for phrase in repeats:
            yield phrase, previous, previous or "abstain"
        for phrase in negatives:
            yield phrase, previous, "abstain"


def train(seed=17):
    net = op.Network(dict(device="cpu", width=len(VOCAB) + len(PREVIOUS), hidden=12,
                          seed=seed, momentum=0.8, lr=0.12), list(ACTIONS))
    batch = [(encode(s, p), y) for s, p, y in samples(REPEAT, STOP)]
    for _ in range(180):
        net.update(batch)
    return net


def predict(net, phrase, previous):
    _, prob = net.forward(net.xp.asarray([encode(phrase, previous)]))
    i = int(prob[0].argmax())
    return ACTIONS[i] if prob[0, i] >= 0.75 else "abstain"


def evaluate():
    results = []
    trained = {tuple(encode(s, p)) for s, p, _ in samples(REPEAT, STOP)}
    for seed in (17, 31, 53):
        net = train(seed)
        rows = []
        for text, prev, expected in samples(PROBE, NEGATIVE):
            rows.append(dict(text=text, previous=prev, expected=expected,
                             seen=tuple(encode(text, prev)) in trained,
                             contextual=predict(net, text, prev),
                             masked=predict(net, text, None)))
        results.append(dict(seed=seed, total=len(rows), seen=sum(r["seen"] for r in rows),
                            correct={k: sum(r[k] == r["expected"] for r in rows)
                                     for k in ("contextual", "masked")},
                            errors=[r for r in rows if r["contextual"] != r["expected"]]))
    return results


REPEAT_FORM = re.compile(r"(?:(?:faca|faz|fazer) (?:o mesmo|igual)|"
                         r"(?:repita|repete)(?: isso| o mesmo)?|igual antes|a mesma coisa)")
SEPARATOR = re.compile(r"(?:,? (?:e depois|e entao|depois|em seguida) |; *)")
TARGET = re.compile(r" (?:da|do|para a|para o|para|pra|de) ([a-z0-9-]+)$")


def resolve(text, active):
    phrase = text.strip()
    if phrase.endswith((".", "?", "!")):
        phrase = phrase[:-1].strip()
    match = TARGET.search(phrase)
    if match and match[1] in op.PINS:
        return phrase[:match.start()], match[1]
    for suffix in (" dela", " dele", " para ela", " para ele", " desse personagem"):
        if phrase.endswith(suffix):
            return phrase[:-len(suffix)], active
    return phrase, active


def resolve_turns(turns, asset=None, *, previous=None, intent=None, context=None):
    """Resolve intents without reading a CH checkout."""
    if asset is not None and asset not in op.PINS:
        raise ValueError("Unknown initial NPC")
    if not isinstance(turns, list) or not 1 <= len(turns) <= 8:
        raise ValueError("Expected 1 to 8 turns")
    intent = intent or op.train()
    context = context or train()
    result = dict(contract="A7_NPC_SEQUENCE_V1", reviewRequired=True, steps=[])
    pending = []
    for turn, raw in enumerate(turns, 1):
        if not isinstance(raw, str) or not 1 <= len(raw) <= 256:
            raise ValueError("Invalid turn")
        line = " ".join(op.normalize(raw).split())
        for clause in SEPARATOR.split(line):
            if len(pending) >= 8:
                raise ValueError("Too many steps")
            phrase, asset = resolve(clause, asset)
            repeat = bool(REPEAT_FORM.fullmatch(phrase))
            if repeat:
                suggestion = predict(context, phrase, previous)
                action = previous if previous and suggestion == previous else "abstain"
            else:
                action = op.route(intent, phrase)["decision"]
            if not asset or action == "abstain":
                return [], dict(result, status="clarify", turn=turn, clause=clause)
            if action == "prepare" and any(a == asset and b == action for a, b, *_ in pending):
                return [], dict(result, status="duplicate_job", turn=turn)
            pending.append((asset, action, turn, repeat, phrase))
            previous = action

    return pending, result


def propose(root, turns, asset=None, *, intent=None, context=None):
    """Turn boundaries are explicit. Never return a partial plan on ambiguity."""
    intent = intent or op.train()
    pending, result = resolve_turns(turns, asset, intent=intent, context=context)
    if not pending:
        return result
    steps = []
    for i, (asset, action, turn, repeated, phrase) in enumerate(pending, 1):
        if repeated:
            phrase = {"inspect": "ver ficha", "prepare": "preparar pedido"}[action]
        proposal = op.plan(intent, phrase, asset, root)
        if proposal["decision"] != action:
            return dict(result, status="clarify", turn=turn)
        steps.append(dict(id=i, dependsOn=[i-1] if i > 1 else [], turn=turn,
                          repeated=repeated, proposal=proposal))
    return dict(result, status="proposed", steps=steps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("evaluate")
    seq = sub.add_parser("sequence")
    seq.add_argument("root", type=Path)
    seq.add_argument("turns", nargs="+")
    seq.add_argument("--asset", choices=sorted(op.PINS))
    args = parser.parse_args()
    try:
        data = evaluate() if args.mode == "evaluate" else propose(args.root, args.turns, args.asset)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
