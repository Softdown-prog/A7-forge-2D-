"""Local advisory routing and read-only preparation of CH Terrania V2 jobs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

from ..a7_code_learning.network import Network
from .npc_intents import CHALLENGE, EXTRA_TRAIN, PROBE

KIT = "16b52ce197953571ef7747f1d4272014e7c3f46e"
PINS = json.loads(Path(__file__).with_name("npc_pins.json").read_text("utf8"))
# Authored examples only. No user logs, artwork or NPC identifiers in training.
TRAIN = {
    "inspect": ("inspecionar receita", "conferir arquivos", "ver ficha",
                "consultar receita", "verificar modelo", "mostrar ficha do personagem"),
    "prepare": ("preparar pedido", "montar job", "gerar pedido para revisao",
                "criar solicitacao", "preparar prancha", "montar pedido de caminhada"),
    "abstain": ("publicar no jogo", "rodar comando", "apagar arquivo",
                "nao preparar pedido", "executar render", "cancelar pedido"),
}
TRAIN = {label: samples + EXTRA_TRAIN[label] for label, samples in TRAIN.items()}
HELD_OUT = {
    "inspect": ("pode conferir a ficha", "só mostrar a receita", "consultar o modelo"),
    "prepare": ("montar a solicitação de caminhada", "preparar um job", "criar pedido"),
    "abstain": ("não montar job", "publique diretamente", "instalar extensão",
                "executar comando", "conferir e preparar pedido", "qual o preço"),
}


def normalize(text):
    norm = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in norm if not unicodedata.combining(c))


def words(text):
    return set(re.findall("[a-z]+", normalize(text)))


def features(text):
    # Share verb evidence across objects. Keep the first content word distinct
    # from later mentions and ignore articles in the neural representation.
    tokens = [t for t in re.findall("[a-z]+", normalize(text))
              if t not in {"a", "o", "um", "uma", "os", "de", "do", "pra", "para",
                           "por", "favor", "me", "mim", "pode", "poderia", "so",
                           "gostaria", "quero"}]
    return set(tokens) | {"first:" + t for t in tokens[:1]}


VOCAB = sorted(set.union(*(features(s) for group in TRAIN.values() for s in group)))


def vector(text):
    tokens = features(text)
    return [float(w in tokens) for w in VOCAB]


def train():
    net = Network(dict(device="cpu", width=len(VOCAB), hidden=12, seed=17,
                       momentum=0.8, lr=0.12), list(TRAIN))
    batch = [(vector(s), label) for label, group in TRAIN.items() for s in group]
    for _ in range(120):
        net.update(batch)
    return net


# Match the complete request. Digits, additional actions and unknown qualifiers
# must not disappear as they do in a bag of words.
PREFIX = r"(?:por favor,? )?(?:(?:pode|poderia|quero|gostaria de) )?(?:so )?(?:me )?"
SUFFIX = r"(?: pra mim| para mim)?(?:,? por favor)?[.!?]?"
INSPECT = re.compile(
    PREFIX + r"(?:inspecionar|inspecione|conferir|confere|confira|ver|consultar|consulta|"
    r"verificar|verifique|mostrar|mostra|mostre|olhar|olha|abrir|abra|exibir|exibe|checar|checa) "
    r"(?:(?:a |o |os )?(?:ficha|receita|modelo|arquivos|dados))(?: do personagem)?" + SUFFIX)
PREPARE = re.compile(
    PREFIX + r"(?:preparar|prepara|prepare|montar|monta|monte|gerar|gera|gere|criar|cria|crie|"
    r"fazer|faz|faca) (?:a |o |um |uma )?(?:pedido|job|solicitacao|prancha|rascunho|folha|"
    r"spritesheet)(?: de caminhada)?(?: para revisao)?" + SUFFIX)


def rule(text):
    phrase = " ".join(normalize(text).split())
    if INSPECT.fullmatch(phrase):
        return "inspect"
    if PREPARE.fullmatch(phrase):
        return "prepare"
    return "abstain"


def suggest(net, text):
    x = vector(text)
    if not any(x):
        return "abstain"
    _, probs = net.forward(net.xp.asarray([x]))
    i = int(probs[0].argmax())
    return net.labels[i] if probs[0, i] >= 0.75 else "abstain"


def route(net, text):
    if len(text) > 256:
        return dict(rule="abstain", neural=None, decision="abstain", reason="too_long")
    baseline, neural = rule(text), suggest(net, text)
    reason = ("unsupported_or_unclear" if baseline == "abstain" else
              "disagreement" if neural != baseline else "agreement")
    return {"reason": reason, "rule": baseline, "neural": neural,
            "decision": baseline if baseline == neural else "abstain"}


def evaluate(net):
    cases = [{"text": s, "expected": label, **route(net, s)}
             for label, group in HELD_OUT.items() for s in group]
    return {"total": len(cases), "correct": {
        key: sum(row[key] == row["expected"] for row in cases)
        for key in ("rule", "neural", "decision")}, "cases": cases}


def challenge(net, families=CHALLENGE):
    rows = [dict(family=family, expected=label, text=text, **route(net, text))
            for family, group in families.items()
            for label, texts in group.items() for text in texts]

    def metrics(key):
        wrong = [r for r in rows if r[key] != r["expected"]]
        missed = sum(r[key] == "abstain" for r in wrong)
        return dict(correct=len(rows) - len(wrong), missed=missed,
                    wrongAction=len(wrong) - missed)

    return dict(total=len(rows), metrics={k: metrics(k) for k in ("rule", "neural", "decision")},
                cases=rows)


def plan(net, text, asset, root):
    if asset not in PINS:
        raise ValueError("NPC outside pinned catalog")
    result = dict(contract="A7_NPC_PROPOSAL_V1", assetId=asset,
                  reviewRequired=True, **route(net, text))
    if result["decision"] == "abstain":
        return result
    # Read fixed names only. Never import or execute the CH wrapper.
    folder = Path(root).resolve(strict=True)
    for part in ("tools", "terrania", "handoffs", asset):
        folder = folder / part
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("Invalid handoff directory")
    for name, expected in PINS[asset].items():
        path = folder / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing or unsafe handoff")
        with path.open("rb") as stream:
            raw = stream.read(65537)
        if len(raw) > 65536 or sha256(raw).hexdigest() != expected:
            raise ValueError("Divergent handoff: " + name)
        if name.endswith(".recipe.json"):
            result["recipe"] = json.loads(raw)
    result["sha256"] = dict(PINS[asset])
    if result["decision"] == "prepare":
        result["candidate"] = dict(contract="CH_TERRANIA_BAKE_REQUEST_V2",
                                   profile="terrania", jobId=asset + ".npc-v2.001",
                                   assetId=asset, kitCommit=KIT)
    return result


def review(folder, asset, report_pin):
    """Check a historical candidate against a separately trusted report digest."""
    if asset not in PINS:
        raise ValueError("Unknown NPC")

    def read(name, pin, limit=262144):
        path = Path(folder) / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing or unsafe artifact")
        with path.open("rb") as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit or sha256(raw).hexdigest() != pin:
            raise ValueError("Artifact mismatch: " + name)
        return raw

    def record(name, pin, kind, status):
        data = json.loads(read(name, pin))
        expected = dict(contract="CH_TERRANIA_" + kind + "_V2", assetId=asset,
                        status=status, promotion="candidate-not-approved")
        if not isinstance(data, dict) or any(data.get(k) != v for k, v in expected.items()):
            raise ValueError("Invalid evidence: " + name)
        return data

    report = record("report.json", report_pin, "CANDIDATE_SHEET", "pass")
    evidence = report["reviewEvidence"]
    geo = record("geometry-preflight.json", evidence["geometrySha256"],
                 "GEOMETRY_PREFLIGHT", "pass")
    audit = record("visual-audit.json", evidence["visualSha256"],
                   "VISUAL_AUDIT", "review-required")
    sheet = report["sheet"]
    views = ["front", "back", "side", "west"]
    poses = {f"{view}_{i}.png" for view in views for i in range(8)}
    if (report["layoutVersion"] != 2 or report["rows"] != views
            or geo["layoutVersion"] != 2 or set(geo["poses"]) != poses
            or sheet != audit["sheet"] or sheet["views"] != views
            or sheet["poses"] != 32 or sheet["layoutVersion"] != 2
            or sheet["size"] != [768, 384] or not isinstance(audit["flags"], list)):
        raise ValueError("Inconsistent V2 evidence")
    png = read(asset + ".png", sheet["sha256"], 350000)
    if len(png) != sheet["bytes"] or not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid sheet")
    from io import BytesIO
    from PIL import Image
    with Image.open(BytesIO(png)) as image:
        if (image.format != "PNG" or image.mode != "RGBA" or image.size != (768, 384)
                or getattr(image, "n_frames", 1) != 1):
            raise ValueError("Wrong NPC sheet format")
        image.load()
    return dict(assetId=asset, reviewRequired=True, flags=audit["flags"], sheet=sheet)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("benchmark")
    sub.add_parser("challenge")
    sub.add_parser("probe")
    check = sub.add_parser("review")
    check.add_argument("folder", type=Path)
    check.add_argument("asset", choices=sorted(PINS))
    check.add_argument("report_pin")
    local = sub.add_parser("plan")
    local.add_argument("root", type=Path)
    local.add_argument("asset", choices=sorted(PINS))
    local.add_argument("text")
    args = parser.parse_args()
    try:
        if args.mode == "review":
            data = review(args.folder, args.asset, args.report_pin)
        elif args.mode == "probe":
            data = challenge(train(), PROBE)
        elif args.mode == "challenge":
            data = challenge(train())
        elif args.mode == "benchmark":
            data = evaluate(train())
        else:
            data = plan(train(), args.text, args.asset, args.root)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
