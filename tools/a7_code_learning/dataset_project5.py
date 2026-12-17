"""Five-file, offline inventory projects with separate acceptance oracles."""
from dataclasses import dataclass
from textwrap import dedent, indent

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import positive
from . import corpus

PROFILE = "project5"
FAMILIES = (("train", "reserve"), ("validation", "restock"), ("test", "transfer"))
EVIDENCE = "A7_CODE_FORGE_PROJECT_EVIDENCE_V1"


@dataclass(frozen=True)
class InventoryProject:
    split: str
    family: str
    index: int
    clean: tuple
    broken: tuple
    oracle: str


def _text(value):
    return dedent(value).strip() + "\n"


def _reserve(n):
    requirement = f"""# Reservar estoque
Um lote possui {n} unidades. Reservar uma quantidade positiva reduz o
saldo exatamente pelo valor pedido. Pedido maior que o saldo deve ser
recusado sem gravar. A operação usa um banco local de teste.
"""
    domain = """
    def saldo_apos_reserva(atual, quantidade):
        if type(quantidade) is not int or not 0 < quantidade <= atual:
            raise ValueError("reserva incompatível com o saldo")
        return atual - quantidade
    """
    store = """
    import sqlite3

    def criar(quantidade):
        banco = sqlite3.connect(":memory:")
        banco.execute("CREATE TABLE estoque (saldo INTEGER)")
        banco.execute("INSERT INTO estoque VALUES (?)", (quantidade,))
        return banco

    def saldo(banco):
        return banco.execute("SELECT saldo FROM estoque").fetchone()[0]

    def persistir(banco, total):
        with banco:
            banco.execute("UPDATE estoque SET saldo = ?", (total,))
    """
    entry = """
    from reserve_rules import saldo_apos_reserva
    from reserve_store import persistir, saldo

    def reservar(banco, quantidade):
        try:
            novo = saldo_apos_reserva(saldo(banco), quantidade)
        except ValueError:
            return False
        persistir(banco, novo)
        return True
    """
    tests = """
    from reserve_service import reservar
    from reserve_store import criar, saldo

    def exemplos_publicos():
        with criar(3) as banco:
            assert reservar(banco, 0) is False
            assert saldo(banco) == 3
    """
    oracle = f"""
    import reserve_checks
    from reserve_store import criar, saldo

    reserve_checks.exemplos_publicos()
    with criar({n}) as fixture:
        outcome = (reservar(fixture, 2), saldo(fixture),
                   reservar(fixture, {n + 1}), saldo(fixture))
    if outcome != (True, {n - 2}, False, {n - 2}):
        raise SystemExit(42)
    """
    return ("reserve", requirement, entry, domain, store, tests,
            "return atual - quantidade", "return atual + quantidade", oracle)


def _restock(n):
    requirement = f"""# Registrar entradas
Cada reposição acrescenta unidades de um lote ao saldo de um item.
O item de referência começa com {n} unidades. O diário JSON pode ser
aberto novamente; cada registro tem uma referência única.
"""
    domain = """
    def consolidar(entradas):
        itens = {}
        for evento in entradas:
            sku = evento["sku"]
            itens[sku] = itens.get(sku, 0) + evento["unidades"]
        return itens
    """
    store = """
    import json

    def ler_diario(caminho):
        if not caminho.exists():
            return []
        return json.loads(caminho.read_text(encoding="utf-8"))

    def escrever_diario(caminho, entradas):
        rascunho = caminho.with_suffix(".tmp")
        rascunho.write_text(json.dumps(entradas), encoding="utf-8")
        rascunho.replace(caminho)
    """
    entry = """
    from restock_rules import consolidar
    from restock_store import escrever_diario, ler_diario

    def registrar(caminho, sku, unidades, referencia):
        eventos = ler_diario(caminho)
        if any(e["ref"] == referencia for e in eventos):
            return False
        if type(unidades) is not int or unidades <= 0:
            return False
        escrever_diario(caminho, eventos + [{"sku": sku, "unidades": unidades, "ref": referencia}])
        return True

    def consultar(caminho):
        return consolidar(ler_diario(caminho))
    """
    tests = """
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from restock_service import consultar, registrar

    def exemplos_publicos():
        with TemporaryDirectory() as raiz:
            diario = Path(raiz) / "teste.json"
            assert registrar(diario, "vidro", 3, "pedido-x")
            assert not registrar(diario, "vidro", 4, "pedido-x")
            assert consultar(diario)["vidro"] == 3
    """
    oracle = f"""
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from restock_checks import exemplos_publicos

    exemplos_publicos()
    with TemporaryDirectory() as pasta:
        recibo = Path(pasta) / "registros.json"
        gravados = [registrar(recibo,"bronze",{n},"r-1"), registrar(recibo,"bronze",3,"r-2"),
                    registrar(recibo,"argila",4,"r-3"), registrar(recibo,"bronze",7,"r-2")]
        final = consultar(Path(str(recibo)))
    if gravados != [True, True, True, False] or final != {{"bronze": {n + 3}, "argila": 4}}:
        raise SystemExit(42)
    """
    return ("restock", requirement, entry, domain, store, tests,
            'itens.get(sku, 0) + evento["unidades"]', 'evento["unidades"]', oracle)


def _transfer(n):
    requirement = f"""# Transferir entre depósitos
O depósito azul começa com {n} unidades e o depósito verde com duas.
Uma transferência deve debitar a origem e creditar o destino, mantendo
o total. Transferências inválidas deixam o retrato do estoque intacto.
"""
    domain = """
    def transferir(origem, destino, pedido):
        if type(pedido) is not int or pedido <= 0 or origem < pedido:
            return None
        return origem - pedido, destino + pedido
    """
    store = """
    class Depositos:
        def __init__(self, initial):
            self.contagem = dict(initial)

        def snapshot(self):
            return {chave: valor for chave, valor in sorted(self.contagem.items())}

        def gravar_par(self, a, novo_a, b, novo_b):
            self.contagem.update({a: novo_a, b: novo_b})
    """
    entry = """
    from transfer_rules import transferir

    def remanejar(depositos, a, b, n):
        mapa = depositos.snapshot()
        if a == b or a not in mapa or b not in mapa:
            return "recusado"
        resultado = transferir(mapa[a], mapa[b], n)
        if resultado is None:
            return "recusado"
        depositos.gravar_par(a, resultado[0], b, resultado[1])
        return "transferido"
    """
    tests = """
    import unittest
    from transfer_service import remanejar
    from transfer_store import Depositos

    def exemplos_publicos():
        confere = unittest.TestCase()
        inicial = {"A": 1, "B": 2}
        estoque = Depositos(inicial)
        confere.assertEqual(remanejar(estoque, "A", "B", 2), "recusado")
        confere.assertEqual(estoque.snapshot(), inicial)
    """
    oracle = f"""
    from transfer_checks import exemplos_publicos
    from transfer_store import Depositos

    exemplos_publicos()
    dados = Depositos({{"azul": {n}, "verde": 2}})
    eventos = [remanejar(dados, "azul", "verde", 3), remanejar(dados, "verde", "verde", 1),
               remanejar(dados, "verde", "azul", 2)]
    valores = dados.snapshot()
    if eventos != ["transferido", "recusado", "transferido"] or valores != {{"azul": {n - 1}, "verde": 3}}:
        raise SystemExit(42)
    """
    return ("transfer", requirement, entry, domain, store, tests,
            "destino + pedido", "destino - pedido", oracle)


def projects(variants):
    positive(variants)
    for (split, family), fixture in zip(FAMILIES, (_reserve, _restock, _transfer)):
        for index in range(variants):
            prefix, req, entry, domain, storage, tests, old, new, oracle = fixture(index + 7)
            require(prefix == family and domain.count(old) == 1, "ambiguous inventory mutation")
            clean = ((f"{prefix}_service.py", _text(entry)),
                     (f"{prefix}_rules.py", _text(domain)),
                     (f"{prefix}_store.py", _text(storage)),
                     (f"{prefix}_checks.py", _text(tests)),
                     (f"{prefix}_requirements.md", _text(req)))
            broken = (clean[0], (clean[1][0], clean[1][1].replace(old, new, 1)), *clean[2:])
            # The visible tests import the service. Only the explicit entry
            # invocation may run the separately appended acceptance oracle.
            harness = 'if __name__ == "__main__":\n' + indent(_text(oracle), "    ")
            yield InventoryProject(split, "python-project5-" + family, index, clean, broken, harness)


def verify(validator, project, sources, *, expected):
    # The requirements are a bound input artifact, never executable.
    code = {path: txt for path, txt in sources if path.endswith(".py")}
    require(len(sources) == 5 and len(code) == 4, "invalid inventory project shape")
    checks = [validator.check("python", code),
              validator.check("python", code, project_entry=sources[0][0], test=project.oracle)]
    require(all(x["reason"] == "completed" and x["removed"] is True for x in checks),
            "inconclusive inventory verification")
    require(checks[0]["passed"] is True and checks[0].get("exit_code") == 0,
            "inventory source did not compile")
    require(checks[1]["passed"] is expected and checks[1].get("exit_code") == (0 if expected else 42)
            and checks[1]["image"] == checks[0]["image"],
            "inventory acceptance did not match the expected oracle")
    return checks


def records(validator, variants, revision, approval):
    review = dict(reviewer=approval["reviewer"], approved=True)
    for project in projects(variants):
        reference = verify(validator, project, project.clean, expected=True)
        failed = verify(validator, project, project.broken, expected=False)
        for category, sources, observed in (
                ("clean", project.clean, reference), ("logic", project.broken, failed)):
            evidence = dict(schema=EVIDENCE, family=project.family, index=project.index,
                            category=category, test=project.oracle, reference=reference, observed=observed,
                            sources_sha256=digest(canonical(dict(sources))))
            arts = {f"source{i}": corpus.artifact("input", path, txt)
                    for i, (path, txt) in enumerate(sources)}
            inputs = list(arts)
            labels = dict(classification="valid" if category == "clean" else "invalid",
                          diagnosis=category, tool="python.syntax")
            arts.update({key: corpus.artifact("target", "label/"+key, value)
                         for key, value in labels.items()})
            targets = {key: key for key in labels}
            if category == "logic":
                path, content = project.clean[1]
                evidence["repair_path"] = path
                arts["patch"] = corpus.artifact("target", path, content)
                targets["patch"] = "patch"
            row = corpus.seal(dict(schema=corpus.SCHEMA,
                sample_id=f"{project.family}-{project.index}-{category}",
                origin="a7://code-forge/project5/v1/"+project.family, project_family=project.family,
                revision=revision, path=sources[0][0], license=approval["license"],
                license_evidence=approval["license_evidence"], language="python", category=category,
                artifacts=arts, validation=dict(tool="code-forge-project-v1", version="1",
                    image=observed[0]["image"], policy="project5-functional-acceptance-v1",
                    outcome="observed", evidence=digest(canonical(evidence))),
                privacy_review=review, approval=review, group_id=project.family, split=project.split,
                inputs=inputs, targets=targets))
            yield row, evidence
