"""Original operational lessons, fixed rather than padded into numeric variants.

All commands refer to hypothetical systems; the corpus never runs them.
Modern platform scope is explicit, and read-only inspection is preferred.
"""
# family, split, subject, question, answer
LESSONS = (
    ("linux-pwd","train","linux","Como verificar em qual pasta estou no terminal Linux?",
     "Use pwd para imprimir o diretório de trabalho. Confira esse caminho antes de executar uma alteração em arquivos."),
    ("linux-ls","train","linux","Como listar arquivos ocultos e detalhes de permissões no Linux?",
     "Use ls -la no diretório pretendido. O resultado inclui nomes iniciados com ponto e metadados como permissões."),
    ("linux-mode","train","linux","Em um arquivo Linux comum, o que significa o modo octal 640?",
     "O dono pode ler e escrever; o grupo pode ler; os demais não têm permissões de leitura, escrita ou execução."),
    ("linux-disk","validation","linux","Qual é a diferença entre df -h e du -sh .?",
     "df -h mostra a utilização dos sistemas de arquivos; du -sh . estima o espaço ocupado pelo conteúdo da pasta atual."),
    ("linux-process","test","linux","Como consultar processos sem encerrá-los em um Linux com ps?",
     "Use ps aux para uma visão dos processos. Identifique o PID e o dono antes de decidir qualquer intervenção."),

    ("windows-tasklist","train","windows","No Windows 10 ou 11, como listar processos pelo CMD sem encerrá-los?",
     "Use tasklist. Verifique nome e PID; a listagem não encerra processos."),
    ("windows-ipconfig","train","windows","No CMD do Windows 10/11, como conferir endereços IP e gateway?",
     "Use ipconfig para consultar a configuração básica das interfaces. Não é necessário renovar o endereço só para inspecioná-lo."),
    ("windows-ps-files","train","windows","No PowerShell do Windows 10/11, como consultar os itens da pasta atual?",
     "Use Get-ChildItem. Esse cmdlet lista os itens sem precisar modificar o conteúdo."),
    ("windows-extensions","validation","windows","Por que conferir a extensão real de um arquivo no Explorador do Windows?",
     "A extensão ajuda a identificar o tipo do arquivo. Um nome que parece documento pode terminar em uma extensão executável; não abra arquivos desconhecidos só pelo nome."),
    ("windows-legacy-compat","test","windows","Posso presumir que um cmdlet do PowerShell moderno funciona no Windows 98?",
     "Não. Verifique o sistema e a versão da ferramenta. Para sistemas antigos, use documentação histórica e ambiente isolado; não presuma compatibilidade nem exponha a máquina sem suporte à rede pública."),

    ("git-fetch","train","git","Qual a diferença entre git fetch e git merge?",
     "git fetch obtém objetos e atualiza referências remotas conforme a configuração. git merge integra históricos na branch atual. Buscar não é o mesmo que integrar."),
    ("git-diff-worktree","train","git","Qual comando consulta as mudanças ainda não preparadas, e qual consulta o índice?",
     "git diff mostra diferenças entre árvore de trabalho e índice; git diff --cached mostra as diferenças preparadas em relação ao HEAD."),
    ("git-remote-list","train","git","Como conferir quais endereços remotos estão configurados sem fazer push?",
     "Use git remote -v e verifique se o remoto aponta ao repositório esperado. Não inclua credenciais no relatório."),
    ("git-show","validation","git","Como inspecionar o conteúdo e a mensagem do commit atual sem editar arquivos?",
     "Use git show HEAD. O comando consulta o commit apontado por HEAD."),
    ("git-conflict","test","git","O Git informou conflito ao integrar branches. Qual é o próximo passo prudente?",
     "Consulte git status, revise cada arquivo em conflito e decida o conteúdo correto. Execute testes antes de concluir a integração. Não descarte mudanças sem revisão."),

    ("github-cli-pr-read","train","github","Em um repositório selecionado no GitHub CLI, como consultar o PR 12?",
     "Use gh pr view 12. Confirme o repositório alvo; consultar o PR não o mescla."),
    ("github-cli-issue-list","train","github","Como listar issues pelo GitHub CLI sem criar ou alterar nenhuma?",
     "Use gh issue list no repositório correto. A consulta respeita as permissões e os filtros da ferramenta."),
    ("github-cli-runs","train","github","Como consultar os runs recentes do GitHub Actions pelo CLI?",
     "Use gh run list. Ele consulta a lista de execuções; não inicia um workflow."),
    ("github-cli-api","train","github","Como consultar metadados de um repositório fictício equipe/projeto por API via GitHub CLI?",
     "Com uma sessão autorizada, use gh api --method GET repos/equipe/projeto. Substitua o caminho pelo repositório real e preserve os tokens fora do texto."),
    ("github-cli-pr-checks","validation","github","Como consultar as verificações de um pull request pelo GitHub CLI?",
     "Use gh pr checks 12 para consultar as verificações do PR 12 no repositório selecionado."),
    ("github-api-permissions","test","github","Uma consulta API autorizada falhou com 403. Devo publicar meu token para investigar?",
     "Não. Confira permissões, repositório, limites e a mensagem do servidor sem divulgar credenciais. Use somente o acesso autorizado necessário."),

    ("docker-list","train","docker","Qual comando lista contêineres em execução e qual inclui os parados?",
     "docker ps lista os contêineres em execução; docker ps -a inclui também outros estados. A listagem não remove nada."),
    ("docker-logs","train","docker","Como ler as últimas 30 linhas de logs de um contêiner chamado app?",
     "Use docker logs --tail 30 app. Verifique se app é o contêiner correto e não compartilhe dados sensíveis dos logs."),
    ("docker-image-container","train","docker","Qual a diferença entre imagem, contêiner e volume?",
     "Uma imagem serve como base para criar contêineres; um contêiner é uma instância executável; volumes podem manter dados além da vida do contêiner."),
    ("docker-inspection","validation","docker","Como obter metadados de um contêiner sem entrar nele?",
     "Use docker inspect com o nome ou ID específico. A saída pode conter configuração sensível; compartilhe apenas o trecho necessário."),
    ("docker-cleanup-safety","test","docker","Um contêiner parado pode ser descartado automaticamente?",
     "Não necessariamente. Confirme o projeto, a finalidade, a possibilidade de retomada, os mounts e a existência de dados necessários. Só remova o recurso específico após revisão."),

    ("net-dns","train","redes","Qual é a diferença entre DNS e um endereço IP?",
     "DNS associa nomes a registros, entre eles endereços IP. O endereço identifica uma interface ou destino de rede; DNS não substitui o roteamento."),
    ("net-tcp-udp","train","redes","Qual a diferença básica entre TCP e UDP?",
     "TCP oferece um fluxo de bytes com controle de entrega e ordem. UDP envia datagramas sem essas garantias no próprio protocolo."),
    ("net-http-tls","train","redes","O que HTTPS acrescenta ao HTTP?",
     "HTTPS utiliza TLS para proteger a comunicação em trânsito e autenticar o servidor conforme o certificado. Isso não garante que a aplicação seja segura."),
    ("net-loopback","validation","redes","Qual a finalidade do endereço IPv4 127.0.0.1?",
     "Ele representa loopback local. Um serviço ligado apenas a esse endereço não é uma publicação normal em todas as interfaces."),
    ("net-timeout","test","redes","Um timeout prova que o servidor caiu?",
     "Não. Pode haver problemas de rota, firewall, resolução, congestionamento ou servidor. Investigue cada hipótese com ferramentas autorizadas e sem expor credenciais."),

    ("db-primary-key","train","bancos-de-dados","Para que serve uma chave primária em uma tabela relacional?",
     "Ela identifica univocamente cada linha e permite referenciá-la. Escolha uma chave adequada ao esquema."),
    ("db-index","train","bancos-de-dados","Um índice de banco de dados melhora toda consulta sem custo?",
     "Não. Pode acelerar certas buscas, ordenações ou joins, mas ocupa espaço e pode aumentar o custo de escritas. Avalie o plano e o padrão de acesso."),
    ("db-sql-parameters","train","bancos-de-dados","Por que usar parâmetros em uma consulta SQL com dados fornecidos pelo usuário?",
     "Parâmetros separam valores da estrutura SQL e reduzem risco de injeção. Use a API de parâmetros do driver, sem concatenar entrada não confiável."),
    ("db-postgres-transaction","validation","bancos-de-dados","O que significa confirmar uma transação em PostgreSQL?",
     "COMMIT confirma o conjunto de mudanças da transação. Antes disso, ROLLBACK pode desfazer suas alterações transacionais, conforme os comandos utilizados."),
    ("db-redis","test","bancos-de-dados","Redis pode sempre substituir um banco relacional?",
     "Não. Redis trabalha com estruturas e padrões de acesso diferentes. Avalie durabilidade, consultas, consistência e necessidades do projeto antes de escolher."),

    ("algo-complexity","train","algoritmos","O que significa complexidade O(n)?",
     "É um limite assintótico superior de crescimento linear em função do tamanho n. Não é uma medida direta de segundos."),
    ("algo-hash","train","algoritmos","Por que funções hash podem ter colisões?",
     "Várias entradas podem produzir o mesmo valor de hash, sobretudo quando o espaço de saídas é finito. A estrutura precisa tratar colisões."),
    ("algo-binary-precondition","train","algoritmos","Qual a precondição usual de uma busca binária em uma lista?",
     "A lista precisa estar ordenada segundo o mesmo critério de comparação usado na busca."),
    ("algo-edge-cases","validation","algoritmos","Quais casos de borda testar em um algoritmo que retorna o maior elemento de uma lista?",
     "Lista vazia conforme o contrato, um único item, valores negativos, máximos repetidos e listas de tamanhos diferentes."),
    ("algo-bfs-dfs","test","algoritmos","Qual a diferença entre BFS e DFS?",
     "BFS visita por camadas, normalmente com uma fila. DFS explora um caminho em profundidade antes de retroceder, normalmente com uma pilha ou recursão."),
)

DIALOGUES = (
    ("linux-dialogue-inspect","train","linux",(
        ("Como sei se a VPS está ficando sem espaço?","Consulte df -h e, em diretórios específicos, du -sh. Leia os resultados antes de decidir qualquer limpeza."),
        ("Posso apagar todos os arquivos grandes?","Não. Confirme a origem, a finalidade e as cópias de segurança; preserve dados e serviços ativos."))),
    ("github-dialogue-read","train","github",(
        ("Como descubro se meu PR já passou nos testes?","Consulte gh pr checks no PR correto e confira os resultados retornados."),
        ("Isso dispara novos testes?","Não, é uma operação de consulta. Disparar um workflow é outra ação e exige autorização adequada."))),
    ("docker-dialogue-dead","train","docker",(
        ("Vi contêineres em estado exited. Eles são todos lixo?","Não. Alguns podem ser jobs concluídos ou serviços temporariamente parados."),
        ("Então qual é a triagem?","Liste os recursos, confira labels, mounts, histórico e o responsável pelo projeto. Remova apenas os recursos confirmados como dispensáveis."))),
    ("db-dialogue-sql","train","bancos-de-dados",(
        ("SELECT com WHERE apaga o que não atende ao filtro?","Não. A condição WHERE limita as linhas retornadas pela consulta SELECT."),
        ("Posso testar na base de produção?","Prefira uma fixture isolada ou ambiente autorizado de leitura. Verifique permissões, custo da consulta e informações sensíveis."))),
)
