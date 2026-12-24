"""Fixture pequena: molde repetido, ambiguidade, replay, split."""
from collections import namedtuple
import dataset_pairs as dp

Program = namedtuple("Program",
                     "language split family index clean syntax logic test")


def prog(i, clean=None):
    return Program("python", "train", "accumulator", i,
                   clean or f"def f():\n    return {i}\n",
                   f"def f()\n    return {i}\n",
                   f"def f():\n    return -{i}\n",
                   f"assert f() == {i}")


def test_pairs_supervisionados():
    pairs = dp.pairs_from_programs([prog(1)])
    assert len(pairs) == 3
    assert pairs[0][0].startswith("Escreva em python")
    assert pairs[1][0].startswith("Corrija")
    assert all(t == prog(1).clean for _, t, _ in pairs)


def test_limpeza_molde_e_ambiguidade():
    # 100 variantes do mesmo molde (so muda o digito) + 1 ambiguo
    pairs = dp.pairs_from_programs([prog(i) for i in range(100)])
    pairs += [("prompt x", "alvo um", "s"), ("prompt x", "alvo dois", "s")]
    kept, rep = dp.clean_pairs(pairs, max_per_pattern=4)
    assert rep["entrada"] == 302
    assert rep["prompts_ambiguos"] == 1
    assert rep["removidos_ambiguos"] == 2
    assert rep["saida"] <= 12  # 3 tipos de par x teto 4 por molde
    assert rep["padroes_unicos"] == 3


def test_split_sem_vazamento_e_replay():
    pairs, _ = dp.clean_pairs(
        dp.pairs_from_programs([prog(i) for i in range(50)]),
        max_per_pattern=100)
    train, val = dp.split_validation(pairs, fraction=0.5)
    assert not ({dp.normalize_pattern(p) for p, _, _ in train}
                & {dp.normalize_pattern(p) for p, _, _ in val})
    mixed = dp.mix_with_replay(train[:70], val, replay_fraction=0.3)
    assert 70 < len(mixed) <= 70 + int(70 * 0.3 / 0.7)


if __name__ == "__main__":
    test_pairs_supervisionados()
    test_limpeza_molde_e_ambiguidade()
    test_split_sem_vazamento_e_replay()
    pairs = dp.pairs_from_programs([prog(i) for i in range(100)])
    kept, rep = dp.clean_pairs(pairs)
    print("antes:", rep["entrada"], "pares | depois:", rep)
    print("OK 3 testes")
