"""Fase 1: pares supervisionados requisito->codigo e quebrado->reparo.

Somente biblioteca padrao (VPS sem GPU, sem AVX, 4 vCPUs/4 GB).
Nao altera pesos/checkpoints. Produz pares (prompt, alvo, fonte) prontos
para janelas com mascara no prompt (instruction_data.response_windows),
com deduplicacao por padrao normalizado, remocao de ambiguidade
(mesmo prompt, alvos diferentes) e mistura com replay entre fontes.
"""
import hashlib
import random
import re
from collections import Counter, defaultdict

_DIGITS = re.compile(r"\d+")


def normalize_pattern(text):
    """Padrao estrutural: digitos viram '#', espacos colapsam."""
    return " ".join(_DIGITS.sub("#", text).split())


def requirement_prompt(program):
    return (f"Escreva em {program.language} a funcao da familia "
            f"{program.family} que passe nos testes:\n{program.test}")


def repair_prompt(program, broken_kind):
    broken = program.syntax if broken_kind == "syntax" else program.logic
    return (f"Corrija o codigo {program.language} abaixo para passar "
            f"nos testes:\n{broken}\nTestes:\n{program.test}")


def pairs_from_programs(programs):
    """Cada programa vira 3 pares supervisionados: requisito e 2 reparos."""
    pairs = []
    for p in programs:
        src = f"{p.family}:{p.split}"
        pairs.append((requirement_prompt(p), p.clean, src))
        pairs.append((repair_prompt(p, "syntax"), p.clean, src))
        pairs.append((repair_prompt(p, "logic"), p.clean, src))
    return pairs


def clean_pairs(pairs, *, max_per_pattern=4):
    """Remove duplicatas exatas, ambiguos e excesso do mesmo molde.

    Retorna (limpos, relatorio). Ambiguidade = mesmo prompt normalizado
    com alvos normalizados diferentes: o grupo inteiro sai, porque
    ensina respostas contraditorias para a mesma entrada.
    """
    seen = set()
    deduped = []
    for prompt, target, source in pairs:
        key = (prompt, target)
        if key in seen:
            continue
        seen.add(key)
        deduped.append((prompt, target, source))

    targets_by_prompt = defaultdict(set)
    for prompt, target, _ in deduped:
        targets_by_prompt[normalize_pattern(prompt)].add(
            normalize_pattern(target))
    ambiguous = {p for p, t in targets_by_prompt.items() if len(t) > 1}

    kept, pattern_counts = [], Counter()
    dropped_ambiguous = dropped_pattern = 0
    for prompt, target, source in deduped:
        if normalize_pattern(prompt) in ambiguous:
            dropped_ambiguous += 1
            continue
        pattern = (normalize_pattern(prompt), normalize_pattern(target))
        if pattern_counts[pattern] >= max_per_pattern:
            dropped_pattern += 1
            continue
        pattern_counts[pattern] += 1
        kept.append((prompt, target, source))

    report = {
        "entrada": len(pairs),
        "duplicatas_exatas": len(pairs) - len(deduped),
        "prompts_ambiguos": len(ambiguous),
        "removidos_ambiguos": dropped_ambiguous,
        "removidos_excesso_molde": dropped_pattern,
        "padroes_unicos": len(pattern_counts),
        "saida": len(kept),
    }
    return kept, report


def split_validation(pairs, *, fraction=0.1, seed=20261224):
    """Split deterministico por hash do prompt: sem vazamento de molde
    identico entre treino e validacao quando o prompt e o mesmo."""
    train, val = [], []
    for pair in pairs:
        digest = hashlib.sha256(
            f"{seed}:{normalize_pattern(pair[0])}".encode()).hexdigest()
        (val if int(digest[:8], 16) / 0xFFFFFFFF < fraction
         else train).append(pair)
    return train, val


def mix_with_replay(new_pairs, old_pairs, *, replay_fraction=0.3,
                    seed=20261224):
    """Mistura fonte nova com replay das antigas, embaralhado.

    Nunca treinar um gerador depois do outro sem dados antigos no lote:
    sem replay, o padrao anterior e apagado (diagnostico 19/12/2026).
    """
    if not 0.0 <= replay_fraction < 1.0:
        raise ValueError("replay_fraction fora de [0,1)")
    rng = random.Random(seed)
    old = list(old_pairs)
    rng.shuffle(old)
    n_replay = int(len(new_pairs) * replay_fraction
                   / max(1e-9, 1.0 - replay_fraction)) if old else 0
    mixed = list(new_pairs) + old[:n_replay]
    rng.shuffle(mixed)
    return mixed
