"""Computing exercises over hypothetical local states, not live systems."""
from ipaddress import IPv4Interface
from pathlib import PurePosixPath, PureWindowsPath

MAX_VARIANTS = 1000
SUBJECTS = ("linux","windows","git","github","docker","redes","bancos-de-dados","algoritmos")
SKILLS = {
    "linux-parent-path":"linux", "linux-newlines":"linux",
    "windows-parent-path":"windows", "windows-space":"windows",
    "git-relative-history":"git", "git-index-worktree":"git",
    "docker-port-map":"docker", "docker-memory-units":"docker",
    "ipv4-network":"redes", "ipv4-broadcast":"redes", "ipv4-netmask":"redes",
    "ipv4-membership":"redes", "ipv4-host-range":"redes",
    "sql-filter-sum":"bancos-de-dados", "sql-null-count":"bancos-de-dados",
    "sql-inner-join":"bancos-de-dados", "sql-group-count":"bancos-de-dados",
    "sql-rollback":"bancos-de-dados",
    "algo-binary-search":"algoritmos", "algo-stable-sort":"algoritmos",
    "algo-queue":"algoritmos", "algo-stack":"algoritmos",
    "algo-bfs":"algoritmos", "algo-loop-count":"algoritmos",
}


def _ipv4(i):
    return IPv4Interface(f"10.{i//256}.{i%256}.{(13*i)%256}/{24+i%5}")


def computing_turn(skill,i):
    if skill not in SKILLS or type(i) is not int or not 1<=i<=3*MAX_VARIANTS:
        raise ValueError("invalid computing exercise")
    n=i+10
    k=2+i%7
    a=n+k
    b=n-k

    if skill=="linux-parent-path":
        path=PurePosixPath(f"/home/aluno/lote-{n}/src")
        return (f"Em Bash, o diretório atual é {path}. Sem links simbólicos ou erros de acesso, qual será o diretório após cd ..?",
                f"cd .. sobe um nível: {path.parent}.")
    if skill=="linux-newlines":
        return (f"Um arquivo possui {n} linhas terminadas por LF e, depois, texto final sem LF. Qual número wc -l retorna para esse arquivo?",
                f"wc -l conta caracteres de nova linha, não fragmentos finais: {n}.")
    if skill=="windows-parent-path":
        path=PureWindowsPath(f"C:/Projetos/lote-{n}/src")
        return (f"No CMD do Windows 10/11, o diretório atual é {path}. Sem junções ou erros, qual o caminho após cd ..?",
                f"A pasta pai é {path.parent}.")
    if skill=="windows-space":
        return (f"Um volume de teste do Windows tem {n} MiB livres. Uma cópia consome exatamente {k} MiB, sem outros gastos. Quanto sobra em bytes?",
                f"{n} - {k} = {b} MiB; 1 MiB = 1048576 bytes. Sobra {b*1048576} bytes.")

    if skill=="git-relative-history":
        return (f"Uma branch local e sua referência upstream partem do mesmo commit; a local tem {n} commits exclusivos e a upstream {k}, sem merges posteriores. Quais os valores ahead e behind locais?",
                f"A branch local está ahead {n} e behind {k} em relação à referência upstream. Isso não consulta o remoto automaticamente.")
    if skill=="git-index-worktree":
        return (f"Em um repositório Git normal, arquivo.txt tinha {n} no HEAD, foi alterado para {a} e preparado com git add; depois foi alterado para {b}, sem novo git add. Qual valor iria para o próximo commit comum?",
                f"O commit usa a versão preparada no índice: {a}. A alteração posterior ({b}) fica fora até ser preparada.")

    if skill=="docker-port-map":
        host=20000+i
        container=8000+k
        return (f"Interprete o mapeamento Docker -p 127.0.0.1:{host}:{container}/tcp. Qual porta pertence ao host e qual ao contêiner?",
                f"Host {host}/tcp, contêiner {container}/tcp. A publicação pede loopback IPv4; verifique versão, rede e regras do host antes de confiar no isolamento.")
    if skill=="docker-memory-units":
        return (f"Um limite de memória de contêiner corresponde a {n} MiB. Qual o valor em bytes?",
                f"Multiplique por 1048576: {n*1048576} bytes. Limite não significa consumo ou reserva atual.")

    if skill.startswith("ipv4-"):
        iface=_ipv4(i)
        net=iface.network
        if skill=="ipv4-network":
            return f"Determine o endereço de rede IPv4 de {iface}.",f"Aplique a máscara /{net.prefixlen}: {net.network_address}."
        if skill=="ipv4-broadcast":
            return f"Determine o endereço de broadcast da sub-rede IPv4 de {iface}.",f"Com bits de host todos em 1: {net.broadcast_address}."
        if skill=="ipv4-netmask":
            return f"Qual a máscara decimal pontuada da interface IPv4 {iface}?",f"Máscara: {net.netmask}."
        if skill=="ipv4-membership":
            other=net.network_address+1 if i%2 else net.broadcast_address+1
            return (f"O endereço IPv4 {other} pertence ao bloco da interface {iface}, incluindo rede e broadcast?",
                    f"Compare o endereço com os limites {net.network_address} e {net.broadcast_address}: {'sim' if other in net else 'não'}.")
        if skill=="ipv4-host-range":
            lo,hi=net.network_address+1,net.broadcast_address-1
            return (f"Qual o intervalo convencional de hosts utilizáveis da sub-rede de {iface} (prefixo entre /24 e /28)?",
                    f"Excluindo rede e broadcast: {lo} a {hi}, {net.num_addresses-2} endereços.")

    if skill=="sql-filter-sum":
        return (f"Uma tabela SQLite t(v) tem três linhas: {b}, {n}, {a}. Qual o resultado de SELECT SUM(v) FROM t WHERE v >= {n};?",
                f"Somente {n} e {a} passam pelo filtro; a soma é {n+a}.")
    if skill=="sql-null-count":
        # The number of identical nonnull rows changes, not just their values.
        return (f"Em SQLite, t(v) tem {n} linhas com valores inteiros não nulos e {k} linhas NULL. O que retorna SELECT COUNT(*), COUNT(v) FROM t;?",
                f"COUNT(*) conta todas as linhas, COUNT(v) só valores não nulos: ({n+k}, {n}).")
    if skill=="sql-inner-join":
        extra=i%4
        return (f"Em SQLite, clientes(id) contém {n} e {a}; pedidos(cliente_id) tem {k} linhas com {n}, {extra} com {a} e 2 com {b}. Quantas linhas retorna SELECT c.id FROM clientes c INNER JOIN pedidos p ON c.id=p.cliente_id;?",
                f"Os pedidos dos dois clientes cadastrados encontram correspondência; os de {b} não. Resultado: {k+extra} linhas.")
    if skill=="sql-group-count":
        return (f"Em SQLite, t(grupo) possui {n} registros com grupo A e {k} com grupo B. Qual a saída de SELECT grupo, COUNT(*) FROM t GROUP BY grupo ORDER BY grupo;?",
                f"Uma linha por grupo, ordenadas por nome: (A, {n}), (B, {k}).")
    if skill=="sql-rollback":
        return (f"Em SQLite, com t(v) já contendo uma linha confirmada de valor {n}, executa-se BEGIN; UPDATE t SET v={a}; ROLLBACK;. Sem erros nem outras conexões, qual o valor final?",
                f"ROLLBACK desfaz a alteração dessa transação; valor final: {n}.")

    if skill=="algo-binary-search":
        values=[b,n,a,a+k]
        target=values[i%5] if i%5<4 else n+1
        index=values.index(target) if target in values else -1
        return (f"Uma busca binária deve retornar o índice base zero de {target} em {values}, ou -1 se ausente. Qual o resultado?",
                f"A lista está ordenada; resultado: {index}.")
    if skill=="algo-stable-sort":
        keys=[n,b if i%2 else a,n,a if i%3 else b]
        order=", ".join("ABCD"[j] for j in sorted(range(4),key=lambda j:keys[j]))
        pairs=", ".join(f"({key}, {name})" for key,name in zip(keys,"ABCD"))
        return (f"Ordene por chave crescente, de modo estável, os pares (chave,id): [{pairs}]. Qual a ordem dos IDs?",
                f"Um sort estável conserva a ordem de entrada nos empates. Ordem: {order}.")
    if skill=="algo-queue":
        return (f"Uma fila FIFO contém [{n}, {a}]. Remova a frente, insira {b} no fim e remova a frente novamente. Qual valor saiu na segunda remoção e o que restou?",
                f"Saiu {a}; fila restante: [{b}].")
    if skill=="algo-stack":
        return (f"Uma pilha LIFO, da base ao topo, contém [{n}, {a}]. Empilhe {b}, desempilhe duas vezes. Quais valores saem e o que resta?",
                f"Saem {b} e {a}, nessa ordem; pilha restante: [{n}].")
    if skill=="algo-bfs":
        first,second=(a,b) if i%2 else (b,a)
        return (f"Num grafo dirigido, partindo de {n}, as listas de vizinhos na ordem dada são {n}:[{first},{second}], {a}:[{a+k}], {b}:[{a+k}], {a+k}:[]. Qual a ordem da BFS, marcando ao enfileirar?",
                f"Visite por camadas sem reenfileirar vértices: [{n}, {first}, {second}, {a+k}].")
    if skill=="algo-loop-count":
        return (f"Um algoritmo executa dois laços aninhados, o externo {n} vezes e o interno {k} vezes para cada iteração externa. Quantas vezes roda o corpo interno?",
                f"O número de iterações é o produto: {n*k}.")
    raise ValueError("unknown computing skill")
