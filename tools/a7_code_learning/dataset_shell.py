"""Synthetic Bash and PowerShell generators. Never run untrusted sources."""
from .dataset_families import Program
from .dataset_multilang import FAMILIES, cases

BASH = {
    "scale": ('task() { local x=$1; printf "%s\n" "$(( x * K ))"; }', 'x * K', 'x + K'),
    "sum": ('task() { local total=K x; for x in "$@"; do total=$(( total + x )); done; printf "%s\n" "$total"; }', 'total + x', 'total - x'),
    "threshold": ('task() { local x=$1; if (( x >= K )); then printf "1\n"; else printf "0\n"; fi; }', 'x >= K', 'x > K'),
    "count": ('task() { local n=0 x; for x in "$@"; do if (( x > K )); then n=$(( n + 1 )); fi; done; printf "%s\n" "$n"; }', 'x > K', 'x >= K'),
    "lookup": ('task() { case "$1" in 1) printf "7\n";; 2) printf "9\n";; *) printf "%s\n" K;; esac; }', '" K;;', '" -K;;'),
    "gap": ('task() { local a=$1 b=$2; printf "%s\n" "$(( b - a + K ))"; }', 'b - a', 'a - b'),
}
POWERSHELL = {
    "scale": ('function Task { param([int]$x) return ($x * K) }', '$x * K', '$x + K'),
    "sum": ('function Task { param([int[]]$xs) $total=K; foreach ($x in $xs) { $total += $x }; return $total }', '$total += $x', '$total -= $x'),
    "threshold": ('function Task { param([int]$x) if ($x -ge K) { return 1 } else { return 0 } }', '$x -ge K', '$x -gt K'),
    "count": ('function Task { param([int[]]$xs) $n=0; foreach ($x in $xs) { if ($x -gt K) { $n++ } }; return $n }', '$x -gt K', '$x -ge K'),
    "lookup": ('function Task { param([int]$x) switch ($x) { 1 { return 7 } 2 { return 9 } default { return K } } }', 'return K', 'return (-K)'),
    "gap": ('function Task { param([int]$a,[int]$b) return ($b - $a + K) }', '$b - $a', '$a - $b'),
}
TEMPLATES = {"bash": BASH, "powershell": POWERSHELL}

def _syntax(language, family, clean):
    if language == "bash":
        if family == "scale":
            return clean.replace('task() {', 'task() (', 1)
        if family in ("sum", "count"):
            return clean.replace(' do ', ' ', 1)
        if family == "threshold":
            return clean.replace(' fi;', ' fii;', 1)
        if family == "lookup":
            return clean.replace(' esac;', ' esacc;', 1)
        return clean.replace('local a=$1 b=$2;', 'local a=$1 b=$2; then', 1)
    if family == "scale":
        return clean.replace('return ($x *', 'return ($x * (', 1)
    if family in ("sum", "count"):
        return clean.replace('foreach ($x in $xs)', 'foreach ($x $xs)', 1)
    if family == "threshold":
        return clean.replace('else {', 'else (', 1)
    if family == "lookup":
        return clean.replace('switch ($x)', 'switch ($x', 1)
    return clean.replace('return ($b -', 'return ($b - (', 1)

def _oracle(language, family, k):
    lines = []
    for value, expected in cases(family, k):
        if isinstance(value, list):
            vals = ' '.join(map(str, value))
            args = (' '+vals if vals else '') if language == 'bash' else ' -xs @('+','.join(map(str, value))+')'
        elif isinstance(value, tuple):
            args = (' ' + ' '.join(map(str, value))) if language == 'bash' else f' -a {value[0]} -b {value[1]}'
        else:
            args = ' '+str(value) if language == 'bash' else ' -x '+str(value)
        if language == 'bash':
            lines.append(f'[[ "$(task{args})" == "{expected}" ]] || exit 42')
        else:
            lines.append(f'if ((Task{args}) -ne {expected}) {{ exit 42 }}')
    return '\n'.join(lines) + '\nexit 0\n'

def programs(variants, language):
    if language not in TEMPLATES or type(variants) is not int or not 1 <= variants <= 100_000_000:
        raise ValueError('invalid shell profile or variant count')
    for split, family in FAMILIES:
        template, old, new = TEMPLATES[language][family]
        if template.count(old) != 1:
            raise ValueError('ambiguous mutation')
        for index in range(variants):
            k = index + 2
            clean = template.replace('K', str(k)) + '\n'
            logic = template.replace(old, new, 1).replace('K', str(k)) + '\n'
            syntax = _syntax(language, family, clean)
            if syntax == clean or syntax == logic:
                raise ValueError('invalid syntax mutation')
            yield Program(language, split, language+'-'+family, index,
                          clean, syntax, logic, _oracle(language, family, k))
