# A7 Operator Engine · primeiro ciclo

Um processo local executa um DAG congelado de verificações de leitura.
O plano, os recibos e o diário sobrevivem ao processo. Um serviço autorizado
poderá invocar a mesma CLI após reiniciar. Este pacote não instala um daemon.

O [ambiente](../a7_execution_environment/README.md) continua independente.
O motor usa Workspace, o contrato de probe, adapters.prepare, a sessão do
supervisor Docker e a auditoria de tentativas. O supervisor continua chamando
adapters.execute. O TaskRunner Solaris atende despacho JS unitário e fica
fora do agendamento Python, conforme o [handoff](../a7_execution_environment/HANDOFF.md).

## Piloto local reproduzível

Na raiz do checkout, como usuário comum em Linux com Python 3.11+, Git,
Node, tsc e g++ no PATH, execute

```sh
python3 -B -m unittest discover -s tools/a7_operator_engine/tests -v
(cd tools/a7_execution_environment && python3 -B -m unittest discover -v)
(cd tools/a7_execution_environment/solaris && node --test)
```

[fixture.py](tests/fixture.py) cria um repositório Git temporário, substitui
os dois campos zerados do [plano](tests/pilot.json) e aprova somente as
entradas de teste. O piloto usa Git HEAD, Python, JS, TS e C++ em cadeia.
A CLI admite o plano. Um processo executa duas etapas e pausa. Outro termina
as três restantes. A nova invocação deve produzir zero despachos.
As ferramentas reais conferem fontes constantes e descartáveis. A simulação
substitui a fronteira Docker, inclusive inspeção, criação e remoção.
Os testes de queda encerram processos de teste com os._exit em três pontos.
Nunca use o transporte de teste com entradas de projeto.

## Contrato de entrada e confiança

[protocol.py](protocol.py) valida A7_TASK_PLAN_V1. O exemplo é o formato
completo. Chaves extras ou repetidas, operações desconhecidas, campos livres
de comando, dependências ausentes, ciclos e parâmetros incompatíveis falham
antes da admissão. IDs seguem workspace.ID. A revisão tem 40 ou 64 dígitos
hexadecimais minúsculos. Cada etapa produz um recibo A7_EXECUTION_TOOL_RESULT_V1.
As dependências exigem sucesso, sem interpolação de texto de saída.

Os arquivos de entrada são caminhos relativos em parameters.files, sujeitos
às extensões e aos limites de lote de adapters.SPECS. Git usa parâmetros
vazios e exige revision_matches. Os demais exigem check_passed. O conjunto
permissions deve coincidir com as ferramentas pedidas. A publicação é sempre
forbidden. Não há execução de comandos livres, escrita no projeto, rede,
credenciais, chamadas a modelos ou promoção.

O operador confiável fornece A7_OPERATOR_GRANT_V1 separadamente na admissão
e em cada retomada. A lista abaixo explica todos os campos obrigatórios.

| Campo | Regra |
|---|---|
| schema | A7_OPERATOR_GRANT_V1 |
| task_id, project, revision | Identidades aprovadas, iguais às do plano |
| plan_sha256 | SHA-256 dos bytes de workspace.canonical(plan), incluindo LF |
| snapshot_sha256 | Hash da árvore explicitamente revisada |
| tools | Lista autorizada, incluindo cada ferramenta pedida |
| image_id | ID local imutável sha256 seguido de dois pontos e 64 dígitos hexadecimais |
| limits | Tetos por chamada para memory_mib, cpus, pids, tmpfs_mib e timeout_seconds |
| max_attempts | Orçamento por etapa, incluindo a primeira tentativa |

A autoridade está no processo administrador e na origem desse arquivo.
O JSON não é assinado. Nunca aceite um grant, um caminho de grant ou uma
raiz de controle do planejador, modelo, projeto ou usuário de API.
Não exponha a CLI como serviço público. Os hashes de revisão e árvore são
atestados separadamente pelo administrador. Git HEAD compara a referência,
sem provar que todos os arquivos pertencem ao commit. Para projetos sem
Git, o administrador atesta a relação. Use git.head como primeira etapa
quando precisar da observação.

[snapshot.py](snapshot.py) percorre todos os diretórios, inclusive ocultos,
recusa links, dispositivos e arquivos com múltiplos links e calcula SHA-256
do mapa canônico de caminhos para hashes de arquivos ou null para diretórios.
O conteúdo é copiado por blocos. A árvore precisa estar estável, sem mounts,
dados privados, tokens, remotes com credenciais ou histórico sensível.
O hash não sanitiza fontes. A raiz de controle é absoluta, privada, preexistente
e separada da fonte, em filesystem Linux local com flock e fsync. Proteja
o UID administrador, ancestrais e banco. Só work/ entra no contêiner, em leitura.
Os limites de CPU, memória, PIDs, tmpfs e tempo são por ferramenta. A raiz
privada requer cota de disco externa. Não há limite global de duração no motor.

## Operação administrativa

Use um checkout confiável, um snapshot aprovado e os pré-requisitos do
[supervisor](../a7_execution_environment/README.md). O comando capabilities
sem probe mostra ferramentas registradas como unobserved. Uma sondagem
A7_EXECUTION_CAPABILITIES_V1 da imagem informa versões, sem conceder permissão
ou provar isolamento. A CLI não constrói nem baixa imagens.

```sh
python3 -B -m tools.a7_operator_engine capabilities --probe "$PROBE"
python3 -B -m tools.a7_operator_engine snapshot "$SOURCE"
python3 -B -m tools.a7_operator_engine validate "$PLAN"
# Após revisão independente da árvore, do plano, da imagem e dos recursos
python3 -B -m tools.a7_operator_engine admit "$ROOT" "$PLAN" "$SOURCE" --grant "$GRANT"
python3 -B -m tools.a7_operator_engine run "$ROOT" --grant "$GRANT" --max-steps 2
python3 -B -m tools.a7_operator_engine status "$ROOT" "$TASK"
python3 -B -m tools.a7_operator_engine run "$ROOT" --grant "$GRANT"
python3 -B -m tools.a7_operator_engine events "$ROOT" "$TASK" --after 0 --limit 20
python3 -B -m tools.a7_operator_engine runs "$ROOT" "$TASK"
python3 -B -m tools.a7_operator_engine steps "$ROOT" "$TASK"
python3 -B -m tools.a7_operator_engine reviews "$ROOT" "$TASK"
```

run retorna 0 em completed e 1 nas demais respostas de estado, inclusive
paused. Erros de contrato, acesso ou ocupação retornam 2. max-steps limita
novos despachos nessa chamada, incluindo retries. Não conta uma validação
recuperada. Sem esse parâmetro o motor segue até terminar ou encontrar
bloqueio. Para cancelar, use `python3 -B -m tools.a7_operator_engine cancel "$ROOT" "$TASK"`.
O cancelamento é cooperativo. A chamada em andamento pode durar até seu
timeout e limpeza. O processo não mata o supervisor.

## Checkpoints e recuperação

[engine.py](engine.py) usa uma única sessão com o lease existente por tarefa.
[journal.py](journal.py) mantém SQLite com synchronous FULL fora de work/.
Não há transação de escrita aberta durante Docker. Um ID vinculado a outro
hash é recusado. Uma admissão incompleta exige inspeção local. Não apague
tentativas ou recrie uma tarefa incerta para forçar repetição.

1. O motor escolhe uma etapa em ordem topológica e grava running com UUID.
2. O supervisor usa esse UUID no nome, publica a intenção antes de criar o
   contêiner e só publica resultado após confirmar a remoção.
3. O motor confere a resposta e fixa o hash do recibo em validating.
4. [evidence.py](evidence.py) verifica intenção, recibo, ferramenta, hashes,
   imagem, política, saída, OOM, revisão e critério congelado. O motor confere
   novamente a árvore e grava desfecho, transições e experiência juntos.
5. Na volta, um recibo fixado permite concluir a validação sem novo processo
   de ferramenta. Etapas comprovadas são puladas. A ausência de hash após
   despacho, mesmo com recibo em disco, exige reconciliation_required.
   Nesse estado o operador deve confrontar o token de runs, arquivos
   a7-check-UUID em evidence/ e identidade, labels e estado no daemon
   autorizado. Não há limpeza automática de órfãos nem desbloqueio manual via CLI.

Uma imagem indisponível antes da intenção gera decision_required.
Somente timeout com remoção confirmada admite outra tentativa dentro do
orçamento. O segundo timeout idêntico encerra por falta de progresso.
Divergência Git, OOM e captura excedida pedem decisão. Erros das verificações
seguem on_failure, com failed ou decision_required. A classificação indica
qual verificador falhou. A observação opcional de diagnóstico abaixo não
altera essa classificação nem determina a causa raiz. Uma mudança de critérios,
fontes ou imagem requer nova admissão autorizada com outra identidade.

## Observação e memória

A7_OPERATOR_STATUS_V1 resume o último checkpoint e também é o relatório final.
status consulta o diário. run revalida o material persistido, inclusive ao
reabrir uma tarefa concluída. Em reconciliação, as contagens são históricas.
As páginas usam cursor exclusivo e até 500 itens. measured_ms soma o tempo
monotônico dos despachos medidos, não o tempo pausado. CPU e pico de RAM
ficam null. O motor não publica streams brutos ou conteúdo de arquivos.
A leitura de status usa agregações SQL. A auditoria e o hash da árvore ainda
fazem varreduras integrais, um custo a medir antes de ampliar o volume.

[memory.py](memory.py) mantém as observações em quarentena. A API Python
review(root, grant, run, expected_receipt, reviewer, decision) exige revisão
administrativa de recibo fixado e histórico íntegro. As decisões são approved,
rejected ou quarantined. recall(root, task_ids, tool, classification) consulta
apenas casos aprovados das tarefas indicadas e deduplica pela impressão de
entradas, revisão, ferramenta, política e saídas. É uma consulta por igualdade
para revisão humana. Não altera o agendamento ou aprova corpus.


### Diagnóstico estruturado — ciclo 2.1

O supervisor acrescenta A7_EXECUTION_DIAGNOSTICS_V1 em
`supervisor.diagnostics` do recibo privado quando python.syntax ou
typescript.check termina com código diferente de zero, sem OOM.
[diagnostics.py](../a7_execution_environment/diagnostics.py) extrai
metadados dos streams já capturados, sem guardar mensagens, trechos
de código ou caminhos não pedidos. Campos: código, categoria, caminho
relativo aprovado (ou null para erro global TS), linha, coluna (null
em Python) e stream. Deduplica observações TS e limita a 128 itens.
Desconhecidos ficam unrecognized ou unclassified; complete é sempre
false, pois não há garantia de cobertura integral ou de causa raiz.
Não diagnostica timeout, OOM ou interrupção de captura como erro de código.

[evidence.py](evidence.py) valida os campos contra a requisição congelada
e incorpora os metadados ao fingerprint da experiência quando presentes.
O SHA do recibo inclui o diagnóstico. Recibos anteriores sem esse campo
mantêm o fingerprint original. Não há reparse independente dos streams
descartados: é observação do supervisor, não prova de causa raiz.
O estado da etapa e os critérios de aprovação permanecem iguais.

Para leitura administrativa, consulte o run no diário e use o token e
receipt_sha256 fixado para Workspace.read("evidence",
"a7-check-<token>.result.json", receipt_sha256). Somente após autorizar
e auditar a tarefa; o status público não inclui esses detalhes. O
metadado não autoriza patch, execução adicional ou exportação de corpus.
Um futuro adaptador de correção deverá validar o snapshot e comparar
resultados antes/depois.

Validação desta entrega: seis testes do parser executados localmente
com Python 3.13.5 e TypeScript 5.8.3 (fixtures reais, sem skips);
blobs conferidos por hash. Foram adicionadas regressões no motor
(uma asserção em caso existente e um caso novo TS), ainda não executadas
nesta revisão: checkout Git direto bloqueado por DNS. Sem homologação
Docker, CI remoto, treinamento ou alteração da VPS.

Revisão 2.2: o parser Python não reaproveita uma localização anterior
quando a última localização do traceback está fora dos arquivos pedidos.
Nove testes do parser passaram localmente (seis anteriores + três novos,
4,821 s, nenhum skip): indentação real, rejeição de localização externa
e erros TS2307/TS2322/TS2304 em uma mesma fixture. Blobs conferidos.
O contrato V1 e a taxonomia permanecem iguais; recibos antigos não são
reescritos. Integração de engine e Docker real ainda não reexecutadas,
pois o checkout direto permanece bloqueado por DNS e Docker indisponível.

### Consulta administrativa de diagnóstico (2.3)

`diagnostic_query.get(root, grant, run, expected_receipt)` e a CLI
abaixo retornam A7_OPERATOR_DIAGNOSTIC_CONTEXT_V1, somente para a
administração confiável. Exigem grant externo, identidade da admissão,
lease, SQLite em leitura, tarefa encerrada (completed, failed ou
decision_required), nenhuma tentativa aberta, SHA do recibo fixado,
snapshot íntegro e auditoria de todos os recibos. Não despacham
ferramentas nem alteram estado. Tarefas canceladas, ativas ou em
reconciliação são recusadas conservadoramente.

~~~sh
python3 -B -m tools.a7_operator_engine diagnostic "$ROOT" --grant "$GRANT" \
  --run "$RUN_SEQ" --receipt-sha256 "$RECEIPT_SHA"
~~~

O contexto contém revisão, hash do plano/snapshot/recibo/experiência,
tool, step, classificação, diagnóstico limitado e estado de revisão.
Estados: observed, unrecognized, not_recorded (falha elegível sem
metadados em recibo antigo), not_applicable (demais resultados).
Não inclui streams brutos ou conteúdo de código, não declara causa
raiz e não autoriza patch ou treino. A consulta é local, não endpoint
público. Não fornece autorização de leitura remota nem substitui
revisão de privacidade para datasets.

Validação 2.3: nove testes do parser reexecutados e aprovados
(10,558 s); seis testes unitários do fluxo de consulta passaram
(0,035 s) em harness local com dependências de integridade simuladas,
pois checkout direto falha por DNS. Os dois novos blobs foram
conferidos contra os arquivos locais. Acrescentadas duas regressões
integradas no motor (CLI, estado inalterado, snapshot e recibo
adulterado); ainda não executadas. Não contabilizar esses testes
pendentes como aprovação de integração. Sem Docker real ou CI remoto.

Consulte [EVOLUTION.md](EVOLUTION.md) para os contratos futuros e backlog
dos treinadores Python/TypeScript (#225, #226, #227). Não há
treinamento, correção de código, integração remota ou homologação de produção
nesta entrega.

## Propostas determinísticas de reparo (ciclo 2.4)

[proposals.py](proposals.py) oferece uma baseline pura e sem I/O:
propose(context, source_bytes), contrato A7_OPERATOR_REPAIR_PROPOSAL_V1.
A entrada é o contexto administrativo de diagnóstico e os bytes do
arquivo correspondente, fornecidos pelo chamador confiável. A função
não lê arquivos, não lança processos, não executa código e não escreve.

Duas regras iniciais, intencionalmente restritas:
- Python: cabeçalho de função def simples sem dois-pontos, com corpo
  indentado e tokens de uma única instrução lógica.
- TypeScript: declaração const numérica de uma única linha/arquivo,
  sem sinal de atribuição e com TS1005 na posição correspondente.

A saída é proposta ou abstenção explícita. O candidato contém regra,
caminho, código de diagnóstico, SHA-256 antes/depois e inserções com
offsets em bytes UTF-8 (intervalo semiaberto). Nenhuma edição é
aplicada; não há mudança de tipo, suposição de intenção semântica,
remoção de testes ou relaxamento de critérios. Diagnóstico múltiplo,
truncado, não registrado, formato não suportado ou regra desconhecida
levam à abstenção. O orçamento de 256 KiB é exclusivo desta baseline
de análise de um arquivo, não teto de projeto, treino ou execução.

Os hashes de contexto são carregados da observação, não verificados
por esta função pura. A vinculação dos bytes ao snapshot aprovado,
sob lease, permanece uma etapa de integração obrigatória. Os flags
snapshot_verified, correction_verified, patch_authorized e
training_approved ficam false. Não consumir uma proposta como grant,
patch aprovado, experiência aceita ou prova de aprendizado.

Validação: 7 testes locais aprovados, nenhum skip, em 2,098 s.
Fixtures de Python e TypeScript foram rejeitadas antes e aceitas
depois da inserção, com compiladores locais reais. O teste de TS usa
arquivo temporário; não é o futuro aplicador de patches. Testes
também exercitam UTF-8/CRLF, contexto ambíguo, abstenção e escopo.
Os dois blobs foram conferidos contra os arquivos testados.
Checkout direto permanece bloqueado por DNS; integração do motor
e Docker real ainda não reexecutados. Nenhum treino ou CI remoto.

## Vinculação e preparação privada de candidatos (ciclo 2.5)

[repair_workspace.py](repair_workspace.py) reutiliza a auditoria de
diagnóstico sob o mesmo lease e transação SQLite somente leitura.
A consulta existente continua compatível. preview(root, grant, run,
expected_receipt) seleciona o arquivo indicado pelo diagnóstico,
lê por descritores sem seguir symlinks, valida o snapshot novamente
e retorna a proposta determinística com snapshot_verified=true e
SHA-256 de seu JSON canônico. O limite de leitura é o orçamento da
regra (256 KiB + 1 byte), não o tamanho máximo de projetos.

~~~sh
python3 -B -m tools.a7_operator_engine repair-preview "$ROOT" \
  --grant "$GRANT" --run "$RUN_SEQ" --receipt-sha256 "$RECEIPT_SHA"
~~~

Para preparar uma cópia do arquivo, o administrador confiável deve
fornecer autorização separada (A7_OPERATOR_REPAIR_GRANT_V1), com
exatamente schema, task_id, plan_sha256, snapshot_sha256,
receipt_sha256 e proposal_sha256 vinculados ao resultado da revisão.
O plano e a proposta não são fontes de autoridade.

~~~sh
python3 -B -m tools.a7_operator_engine repair-stage "$ROOT" \
  --grant "$GRANT" --run "$RUN_SEQ" --receipt-sha256 "$RECEIPT_SHA" \
  --repair-grant "$REPAIR_GRANT"
~~~

stage recalcula a proposta a partir da fonte auditada, compara a
autorização, os hashes e os offsets, e publica somente os bytes do
arquivo candidato em outputs/repair-<proposal_sha256>.source, com
Workspace.publish (privado, sem sobrescrita). Retorna
A7_OPERATOR_REPAIR_STAGED_V1 com referência e hash do artefato.
Repetição idêntica observa o mesmo arquivo; artefato adulterado ou
fonte divergente bloqueia. Não escreve em work/, não lança processos,
não muda o diário, não publica Git e não aprova treinamento.

O artefato é uma cópia de um arquivo, não uma árvore de projeto
materializada ou sandbox. A futura avaliação deve construir uma
árvore separada, confirmar que apenas a edição autorizada mudou,
repetir os mesmos critérios e vincular evidências antes/depois.
O supervisor e o UID de administração continuam confiáveis, o
snapshot deve permanecer quiescente; hashes e lease não protegem
contra escritor malicioso com o mesmo UID.

Validação local: 7/7 testes novos, sem skips (0,143 s), usando
Workspace, snapshot e proposals reais conferidos por blob. A
fronteira de auditoria administrativa foi simulada; o teste de
cópia utiliza compile Python real, sem executar o programa.
Os dois novos blobs correspondem aos testados. Acrescentada
regressão integrada no motor/CLI, ainda não executada nesta
revisão. Checkout direto indisponível por DNS; sem Docker real,
CI remoto, promoção, treinamento ou alteração de infraestrutura.

## Materialização da árvore candidata (ciclo 2.6)

[repair_tree.py](repair_tree.py) materializa uma cópia do snapshot
admitido em outputs/repair-<proposal_sha256>.tree, sem executar código.
Exige autorização distinta A7_OPERATOR_REPAIR_TREE_GRANT_V1: os
mesmos campos do grant de estágio, schema próprio e artifact_sha256
correspondente ao arquivo candidato já publicado. A autoridade é
externa e administrativa; nenhum plano gera ou concede o grant.

~~~sh
python3 -B -m tools.a7_operator_engine repair-tree "$ROOT" \
  --grant "$GRANT" --run "$RUN_SEQ" --receipt-sha256 "$RECEIPT_SHA" \
  --tree-grant "$TREE_GRANT"
~~~

Reutiliza auditoria, lease, snapshot, proposta e artefato. A função
snapshot.manifest expõe o mapa que já fundamentava o hash canônico
do snapshot (caminhos de arquivos e seus SHA-256, diretórios null);
snapshot.snapshot mantém o mesmo contrato de hash. A cópia inclui
arquivos binários e diretórios vazios; não segue symlinks, não aceita
hardlinks nem preserva metadados de execução/permissões, como já
ocorria na admissão. Não é checkout Git completo nem sandbox.

O mapa esperado é o original com exatamente um hash substituído.
Antes de publicar A7_OPERATOR_REPAIR_TREE_V1, compara a árvore
candidata inteira e confirma o original intacto. A identidade inclui
hashes do snapshot original/candidato, proposta, recibo anterior
e artefato, além da lista de caminhos modificados. Recibo canônico
publicado sem sobrescrita em outputs/repair-<sha>.tree.json.
Repetição somente aceita árvore íntegra e recibo correspondente;
não completa ou remove uma árvore parcial após falha. A intervenção
de reconciliação continua administrativa. A avaliação futura deverá
montar apenas a árvore autorizada, não outputs/ ou a raiz da tarefa.

Cópia integral consome espaço de disco e faz varreduras completas.
Pressupõe snapshot privado e quiescente, filesystem Linux e UID
administrativo confiável. Não preserva metadados não representados
no manifesto, não garante isolamento de código e não declara
correção, teste de projeto, publicação ou treino aprovados.
A equivalência de critérios e os resultados antes/depois são
a próxima etapa, com autorização e evidência próprias.

Validação local 2.6: 7/7 novos testes e 7/7 regressões de stage
(14/14, 0,162 s, Linux não-root, nenhum skip). Filesystem, workspace,
snapshot e proposta reais; auditoria administrativa simulada.
Teste de interrupção usa falha injetada, não queda de energia.
Os blobs de repair_tree, testes e snapshot foram conferidos contra
os arquivos locais. Regressão integrada do motor/CLI ampliada, ainda
não executada. Sem Docker, CI remoto, treino, deploy ou mudança da VPS.

## Avaliação pareada inicial (ciclo 2.7)

[comparison.py](comparison.py) classifica resultados finais de
verificações já auditadas, sem despachar ferramentas. A camada
[repair_evaluation.py](repair_evaluation.py) conecta duas tarefas
admitidas independentemente pelo administrador. O candidato deve
ter um task_id novo e o snapshot da árvore reparada; todos os outros
campos do plano são idênticos, inclusive critérios, dependências,
permissões, política e orçamento. A imagem também deve ser idêntica.

O administrador admite e executa a tarefa candidata pelo motor
existente, fornecendo grant próprio. Nenhum grant é gerado pelo
avaliador. Depois, consulta:

~~~sh
python3 -B -m tools.a7_operator_engine repair-compare "$ROOT" \
  --grant "$GRANT" --run "$RUN_SEQ" --receipt-sha256 "$RECEIPT_SHA" \
  --candidate-grant "$CANDIDATE_GRANT" --candidate-run "$CANDIDATE_RUN" \
  --candidate-receipt-sha256 "$CANDIDATE_RECEIPT_SHA" \
  --tree-receipt-sha256 "$TREE_RECEIPT_SHA"
~~~

Exige os dois grants, auditoria sob leases não bloqueantes, tarefas
encerradas, recibos fixados, proposta recalculada, recibo da árvore
candidata e manifesto com delta exato. Confere a árvore original e
a cópia efetivamente admitida. Não modifica diários, não executa
compiladores e não publica resultados. O relatório é retornado
como JSON A7_OPERATOR_REPAIR_COMPARISON_V1, com hashes de critérios,
planos, snapshots, proposta, recibos e imagem.

Classificações: improved_checks (todos os pares medidos e candidato
aprovado), improved_partial_coverage (candidato aprovado mas
baseline incompleta), regression (check antes aceito agora falha),
candidate_failed (falha persistente ou nova não pareada) e inconclusive
(timeout, OOM, falta de observação ou alvo não resolvido sem falha
conclusiva). Usa a última tentativa auditada de cada etapa.
O motor para na primeira falha: etapas posteriores do original
podem não ter observação. Não contar essas etapas como regressão
descartada. Os flags correction_verified, project_tests_verified,
sandbox_verified, training_approved e publication_authorized
permanecem false; os checks existentes não são testes comportamentais.
A comparação não é aprovação de patch, prova causal ou memória de treino.

Validação local 2.7: 7/7 testes unitários da classificação pura
passaram, sem skips, com blobs conferidos. A camada administrativa,
CLI e cenário integrado foram implementados mas ainda não executados
nesta revisão; checkout direto continua bloqueado por DNS.
O cenário integrado estende a fixture real de compiladores com
transporte Docker simulado. Sem Docker real, CI remoto, treinamento
ou alteração de infraestrutura.

## Memória de reparos (ciclo 2.8)

[repair_memory.py](repair_memory.py) arquiva experiências pareadas
A7_OPERATOR_REPAIR_EXPERIENCE_V1. Recalcula a comparação sob os
dois leases mantidos pela fronteira privada de repair_evaluation.
Não recebe um relatório arbitrário como prova. Conserva a classificação
(inclusive falhas, regressões, inconclusivos e cobertura parcial),
hashes de evidência, critérios, snapshots, revisão, ferramenta, regra,
código diagnóstico e hashes dos arquivos antes/depois. Não grava
código-fonte, mensagens brutas ou credenciais no novo registro.

Exige autorização administrativa separada A7_OPERATOR_REPAIR_MEMORY_GRANT_V1:
para archive, exatamente schema, action="archive", task_id original e
comparison_sha256 (SHA-256 do JSON canônico do relatório de comparação).
Usar os mesmos argumentos pareados de repair-compare, substituindo o
subcomando por repair-archive e acrescentando --memory-grant "$MEMORY_GRANT".
O relatório é recalculado; diferenças bloqueiam. A experiência fica
em outputs/repair-experience-<sha>.json, inicialmente em quarentena.

Para repair-review, acrescentar --experience-sha256 "$EXPERIENCE_SHA"
aos argumentos pareados e usar grant com exatamente schema,
action="review", task_id, experience_sha256, reviewer e decision.
Decisões permitidas: reviewed_for_analysis, rejected, quarantined.
Exige experiência existente, íntegra e novamente corroborada. Cada
declaração de revisão é publicada em outputs/repair-review-<sha>.json,
sem sobrescrever a experiência. Identidades iguais são idempotentes;
registros adulterados não são substituídos. Revisões diferentes
coexistem: não representam estado vigente, ordem temporal, autenticação
do revisor ou aprovação de corpus. A administração confiável fornece
a identidade e o grant fora do plano; não há assinatura criptográfica.
A deduplicação é por conteúdo exato dentro da tarefa original, não
deduplicação semântica/global. Não há indexador, recall de reparos,
exportação de dataset ou aprovação automática de treinamento.

Validação local 2.8: 6/6 testes novos, sem skips, em 0,064 s, Linux
não-root. Workspace real conferido por blob; auditoria pareada simulada
e auxiliares de validação copiados para harness local. Blobs dos dois
novos arquivos conferidos. A refatoração da fronteira de comparação,
CLI e regressão integrada foram adicionadas, mas ainda não executadas
nesta revisão. Checkout direto falha por DNS. Nenhum Docker real,
CI remoto, treino, deploy ou alteração da VPS.

## Recuperação de experiências de reparo (ciclo 2.9)

[repair_recall.py](repair_recall.py) disponibiliza a baseline de
recuperação A7_OPERATOR_REPAIR_RECALL_V1, somente leitura. A consulta
exige exatamente tool, diagnostic_code, rule (opcional via null) e
limit (1–500 resultados). Compatibilidade exata de ferramenta e código
diagnóstico; coincidência de regra prioriza a ordem. Não é similaridade
semântica, embedding ou estimativa de confiança.

~~~sh
python3 -B -m tools.a7_operator_engine repair-recall "$ROOT" \
  --query "$QUERY_JSON" --sources "$PRIVATE_SOURCES_JSON"
~~~

O arquivo sources é uma lista explícita, fornecida pela administração
confiável, de objetos com grant, run, receipt_sha256, candidate_grant,
candidate_run, candidate_receipt_sha256, tree_receipt_sha256 e
experience_sha256. Os dois grants são os mesmos das tarefas auditadas,
não criados por recall. Proteger esse arquivo de controle; não o
enviar ao modelo ou a serviços externos. A consulta não percorre
automaticamente todas as tarefas. Cada par é reavaliado sob ambos os
leases, e a experiência arquivada deve coincidir integralmente com o
resultado recalculado. Nenhum código-fonte ou mensagem bruta é retornado.
A deduplicação é exata por tarefa e hash de experiência.

Todas as declarações de revisão presentes no outputs da tarefa são
verificadas por nome, conteúdo canônico, hash, identidade e campos.
Como o contrato 2.8 não define ordem temporal, aplica-se a política
conservadora: qualquer rejected veta a recuperação; qualquer quarantined
ou ausência de revisão também veta. Somente reviewed_for_analysis sem
veto é recuperável. Falha de integridade ou publicação pendente bloqueia
a consulta, não é ignorada. Resultados negativos revisados continuam
visíveis como observações, nunca como instruções de reparo. Não há
autorização de aplicação, treinamento ou publicação.

Limites: pressupõe administração e armazenamento confiáveis; não
detecta a remoção deliberada de uma declaração por escritor com o
mesmo UID, nem autentica assinaturas de revisores. Não há índice
persistente global nem resolução cronológica de revisões conflitantes.
Resultados são observações no momento de cada auditoria; não são
snapshot transacional conjunto de todas as tarefas. Revalidar antes
de qualquer uso futuro. O teto de 500 limita apenas resultados de
consulta, não fontes autorizadas, corpus ou treinamento. O custo
cresce com as fontes e varreduras; o benchmark deverá medir isso.

Validação local 2.9: 15/15 testes, sem skips, em 0,155 s (9 novos e
6 regressões de memória), Linux não-root. Workspace, armazenamento,
repair_memory e fixtures anteriores conferidos por blob; fronteira
pareada simulada e auxiliares fields/identifier/decode reproduzidos
no harness. Os dois novos blobs correspondem aos testados.
CLI e regressão integrada adicionadas, ainda não executadas. Sem
homologação Docker real, treino, CI remoto ou alteração da VPS.

## Consolidação do ciclo 2 (2.10)

Revisão da base 3bebf8efbef3c38be43523f7d868bbfaa42da41e:
foi identificado um defeito no transporte de teste DockerFixture.
O diretório era fixado em pilot/work, inclusive quando o motor
criava um contêiner da tarefa candidate. A comparação integrada
podia assim executar o compilador sobre a entrada original.
O defeito foi reproduzido localmente: fixture antiga devolveu
exit=1 em pilot/work para pedido de candidate; a fixture corrigida
devolveu exit=0 em candidate/work, com compilador Python real.
Não era uma falha demonstrada do supervisor de produção.

A fixture agora recebe task_id explícito, exige correspondência
exata da montagem e do label de tarefa antes do despacho, e o
worker propaga task_id do grant de teste. A regressão completa
test_repair_candidate_private_artifact passa o identificador do
candidato e confere o diretório e os cinco executáveis chamados.
Dois novos testes em test_fixture_binding.py cobrem a distinção
entre fontes e rejeição de montagem/label incorretos.

### Evidência local e pendências

Em Linux não-root, Python 3.13.5: 17/17 testes aprovados em 2,153 s
(2 novos da fixture e 15 regressões de memória/recall), sem skips.
A fixture antiga reconstruída corresponde ao blob remoto
92ceb33aaf4d1ddd86c4b7f450accd84dd44aa44; os novos blobs de fixture
e testes conferidos por hash. Os testes de fixture usam subprocessos
locais reais sobre fontes sintéticas constantes; imports não usados
de supervisor/engine/snapshot foram simulados para o harness parcial.
Memória/recall usam Workspace real, fronteira pareada simulada e
auxiliares fields/identifier/decode reproduzidos. Não houve execução
integrada do motor, testes completos de CI ou contêiner Docker real.

Checkout direto ainda indisponível: git ls-remote falha por DNS.
Não contabilizar a regressão integrada como aprovada. Não declarar
o ciclo homologado nem remover o estado draft do PR por este resultado.

### Gate de aceite antes do benchmark

No checkout confiável e completo da revisão do PR, em Linux não-root,
com Python, Git, Node, tsc e g++ disponíveis, executar da raiz:

~~~sh
python3 -B -m unittest discover -s tools/a7_execution_environment -p 'test_*.py' -v
python3 -B -m unittest discover -s tools/a7_operator_engine/tests -p 'test_*.py' -v
(cd tools/a7_execution_environment/solaris && node --test)
~~~

Registrar SHA exato, versões, comandos, contagem de testes, skips,
falhas e tempos. Em particular, conferir o cenário integrado
test_repair_candidate_private_artifact do diagnóstico à recuperação
e seu veto de revisão. O transporte da fixture continua simulado:
executar em ambiente descartável autorizado uma homologação Docker
real separada, verificando a imagem, mounts, identidade, recibos,
limpeza e recursos. Não utilizar código de projetos na fixture local.
Não alterar VPS, CI remoto, critérios de aceite ou pesos para
contornar bloqueios. Resolver falhas e repetir os testes pertinentes
antes de avançar para o benchmark e treinadores #225–#227.

### Revisão de evidência 2.11

A integração do nível supervisor foi executada localmente, recuperando
os cinco módulos exatos (adapters, attempts, diagnostics, supervisor,
workspace) da revisão a8ef0be7466d0d4854b3a4549b7071577abbf172 por
conteúdo e conferência SHA Git. Não houve checkout completo: DNS
do git ls-remote segue indisponível. Foi reproduzida uma falha do
supervisor: OOMKilled ausente ou não booleano era convertido em
false, permitindo um recibo sem evidência válida de memória.
A inspeção agora exige o campo booleano explícito.

Seis regressões novas em
[teste de recibos](../a7_execution_environment/test_diagnostic_receipts.py)
foram executadas em Linux não-root, Python 3.13.5 e tsc 5.8.3:
4/6 antes, 6/6 depois (7,068 s, sem skips). Compiladores reais,
persistência e auditoria reais; somente transporte Docker simulado.
Os casos incluem sintaxe Python, TS2322, sucesso sem diagnóstico,
OOM indicado pela fixture e estado OOM ausente/inválido. Não houve
OOM real, Docker real ou execução integrada do operador completo.
O gate anterior continua obrigatório; PR em rascunho, sem benchmark
ou campanha iniciada.

### Revalidação integrada de 13/12/2026

Base 8611c869e3f2a1b8d84ae3057a1a83919064269b, com as duas correções de
fixture deste commit. Os comandos acima passaram em Linux com Python 3.12.14,
Node 24.22.3, tsc 5.8.3, Git 2.56.1 e g++ 14.2. O subprocesso do teste de
lease agora importa do seu diretório. Após uma divergência intermitente de
snapshot, desativamos manutenção assíncrona apenas no Git da fixture.
Resultados locais de 57/57 (8,812 s), 82/82 (14,121 s) e 3/3 (0,155 s).

Em separado, Docker rootless 29.9.2 com cliente local /usr/local/bin/docker
selecionado no processo de ensaio, imagem descartável local de Python 3.13,
Node 24 e tsc 5.8.3, ID sha256:585ea60765db5e763ce24d809419e2afbfeb324a56a01a1cb450c543f1c7dd8b.
Plano reduzido da fixture com Python seguido de TS. Pausa após uma chamada,
retomada até completed com dois recibos. Entradas inválidas retornaram
decision_required com SyntaxError e TS2322. Auditoria clear nos três casos,
remoção confirmada e nenhum contêiner A7 restante. Uma sondagem separada
mostrou UID 1000 e apenas loopback. A imagem oficial, OOM real, todos os
cgroups e a VPS permanecem fora desta comprovação.

## Operador de NPCs do CH Blender em CPU

Piloto local independente do executor de planos. Requer NumPy e, para
revisar PNG, Pillow. Execute da raiz do Forge com um checkout local
confiável e estável do Ch_blender. Nenhum comando faz despacho ou escrita
no checkout do CH. O identificador vem separado da frase.

```sh
export A7_CH_ROOT=../Ch_blender
python -m tools.a7_operator_engine.npc_operator benchmark
python -m tools.a7_operator_engine.npc_operator plan "$A7_CH_ROOT" aela "ver ficha"
python -m tools.a7_operator_engine.npc_operator plan "$A7_CH_ROOT" aela "preparar pedido"
python -m unittest tools.a7_operator_engine.tests.test_npc_operator
```

A rede Network de a7_code_learning usa CPU, 72 frases autorais em português
e treino em memória. A representação distingue a primeira palavra de conteúdo
e ignora artigos e expressões de cortesia. A regra exige correspondência
da frase inteira. O operador só propõe a ação quando ambos concordam.
O campo reason registra agreement, disagreement, unsupported_or_unclear ou
too_long (acima de 256 caracteres). O operador não avalia pixels com a rede.
O resultado não concede permissão de execução.

### Avaliação de intenções em CPU

```sh
python -m tools.a7_operator_engine.npc_operator challenge
python -m tools.a7_operator_engine.npc_operator probe
```

O comando benchmark preserva as 12 frases anteriores. O conjunto challenge
foi usado durante o desenvolvimento e virou teste de regressão. O probe
foi escrito após os ajustes e inclui sinônimos fora da gramática. Todos
os exemplos são sintéticos, com sobreposição de vocabulário e de estruturas.
Amostras pequenas do mesmo autor não estimam desempenho em produção.

| Conjunto | Consenso anterior bb8b6fc | Regra atual | Rede atual | Consenso atual |
|---|---:|---:|---:|---:|
| benchmark | 12/12 | 12/12 | 11/12 | 12/12 |
| challenge | 18/48 | 48/48 | 30/48 | 48/48 |
| probe | 12/24 | 18/24 | 13/24 | 18/24 |

Em challenge as seis ações indevidas anteriores caíram para zero no
consenso. Em probe, das 12 frases válidas, seis foram atendidas e seis
recusadas (missed). As outras 12 pediam abstenção e foram recusadas.
A rede isolada piorou no probe de 19/24 para 13/24, com ações indevidas
(wrongAction) de quatro para nove. O consenso não superou as regras.
Manter o modelo experimental, sem promoção. Para nova avaliação, reservar
famílias inéditas e medir pedidos legítimos atendidos separadamente das
recusas corretas. Não ajustar parâmetros para maximizar o probe.

O manifesto npc_pins.json registra SHA-256 dos 66 arquivos produzidos por
tools/terrania/npc_handoffs.py do CH com os 33 moradores. Conferir com
o modo check desse gerador antes de revisar qualquer mudança de catálogo.
Somente os dois arquivos do NPC selecionado são lidos. A proposta inclui
a receita 3D já existente e o pedido canônico V2 para revisão. O jobId
é histórico e pode já existir. Não reenviar automaticamente. Não há
autoria 2D, conversão de imagens ou criação de personagens inéditos.

### Conferir uma saída existente

Exemplo com results/aela.npc-v2.001 do branch terrania-bake-output do CH.
Use o hash de report.json previamente conferido por canal confiável.
Não derive a âncora do diretório que estiver validando.

```sh
python -m tools.a7_operator_engine.npc_operator review \
  ../ch-output/results/aela.npc-v2.001 aela \
  3d86b0f06139306f8f5137abc798e517fc140e2e43cd0910cf6330ecfd2c9d80
```

O comando confere relatório, evidências de geometria e auditoria visual,
tamanho, formato e integridade do PNG. O exemplo preserva SUBTLE_WINDUP
na vista west. Não vincula a saída a um novo job nem substitui o preflight,
a validação de movimento ou a aprovação artística do CH.

Próximas etapas em ordem de dependência

1. Coletar intenções autorizadas separadas por família, comparar erros
   e abstenções com regras em frases inéditas antes de trocar o roteador.
2. Integrar um adaptador de execução com autorização externa, ID único,
   diretório de saída isolado, retomada e recibo vinculado à receita,
   ao kit e ao resultado. Manter o protocolo de leitura atual intacto.
3. Medir CPU, memória e duração na VPS em piloto autorizado. Separar
   aprovação humana, exportação e eventual publicação.

### Terceiro ciclo de aprendizado em CPU

Execute da raiz com `python -m tools.a7_operator_engine.npc_operator compare`.
O comando treina as duas versões em memória com sementes 17, 31 e 53.
O modo plan mantém a versão de 72 exemplos. A candidata tem 108 exemplos
com pares de pedidos válidos e incompatíveis, negações e qualificadores.
Além das palavras, recebe atributos manuais de verbo, objeto, contagem,
negação, termos desconhecidos e símbolos. O teste compara o conjunto
dessas mudanças. Não isola a contribuição de cada alteração.

| Rede isolada | Anterior (17/31/53) | Candidata (17/31/53) |
|---|---|---|
| Original, 12 | 11/11/11 | 12/12/11 |
| Desenvolvimento, 48 | 30/31/31 | 46/46/46 |
| Sondagem anterior, 24 | 13/14/15 | 18/18/18 |
| Transferência, 24 | 17/15/16 | 20/20/20 |

As 24 frases de transferência foram separadas antes do treino. Não há
duplicatas textuais normalizadas entre treino e avaliação, mas duas delas
produzem vetores já vistos em cada versão. O relatório expõe seenVectors
e neuralErrors. As sementes variam a inicialização, mantendo as mesmas frases.

Em transferência a rede anterior sugeriu 7, 9 e 8 ações erradas. A candidata
recusou os 12 casos fora de escopo e atendeu 8 dos 12 válidos. As regras
também acertaram 20. Na semente 53 o consenso candidato perdeu um acerto
no conjunto original. Sem promoção. Para a próxima rodada, separar famílias
por representação e testar expressões informais inéditas com revisão externa.

### Quarto ciclo · contexto e sequência de propostas

```sh
python -m tools.a7_operator_engine.npc_context evaluate
python -m tools.a7_operator_engine.npc_context sequence ../Ch_blender \
  "ver ficha da Aela e depois preparar pedido para ela" \
  "faz o mesmo para Mira"
```

Cada argumento é um turno na mesma solicitação. A sequência acima propõe
inspeção da Aela, preparação para Aela e preparação para Mira. O campo
dependsOn preserva a ordem. Pode-se definir o NPC inicial com --asset.
Use os IDs do catálogo. O vínculo de pronomes é determinístico e aponta
somente para o último NPC explícito. Cada invocação começa sem histórico.

A rede auxiliar em CPU recebe as palavras do pedido de repetição e a última
ação aceita. O classificador de intenções original continua tratando pedidos
explícitos. Para repetir, a expressão inteira precisa seguir a gramática
e a previsão precisa coincidir com a ação anterior. Sem contexto, com
ambiguidade ou com job duplicado, nenhuma etapa é devolvida. Até oito
turnos e oito etapas, 256 caracteres por turno. Falhas de integridade
interrompem a proposta. O contrato A7_NPC_SEQUENCE_V1 é consultivo.
Não concede autorização, não alimenta o executor de DAG, não roda Blender,
não cria jobs externos e não persiste sessões.

O treino usa 42 pares sintéticos (14 expressões por três contextos).
A avaliação muda a ação anterior para cada uma de oito expressões novas.
Das 24 combinações, três coincidem com vetores de treino. Com as sementes
17, 31 e 53 houve 23, 24 e 23 acertos. Ao mascarar a ação anterior na
mesma rede houve 16 em cada rodada. Nos dois erros a rede quis repetir
a inspeção diante de “não faz igual”. A gramática bloqueia essa frase.
O controle mascarado testa a influência do contexto. Uma regra de cópia
com gramática também resolve esses exemplos. Não há evidência de vantagem
sobre regras ou de compreensão geral. Manter experimental.

### Quinto ciclo · sessão local supervisionada

Use um SQLite novo por sessão em diretório privado fora dos repositórios.
O processo deve ser o único usuário de confiança com acesso a esse diretório.
A sessão armazena o caminho absoluto do checkout, propostas, receitas,
hashes e falhas em texto claro. Cada revisão guarda uma cópia completa.
Destina-se a pilotos curtos. O token identifica a revisão exibida e evita
avanços concorrentes ou repetidos. Não autentica pessoas nem protege contra
edição do banco. Nunca ofereça esta CLI diretamente como API pública.

```sh
python -m tools.a7_operator_engine.npc_session ~/a7.db start ../Ch_blender \
  "ver ficha da Aela e depois preparar pedido" "repita para Mira"
python -m tools.a7_operator_engine.npc_session ~/a7.db status
# Após revisar pending[0], substitua TOKEN pelo token da revisão atual.
python -m tools.a7_operator_engine.npc_session ~/a7.db step TOKEN
python -m tools.a7_operator_engine.npc_session ~/a7.db history
```

Cada step verifica os arquivos de um NPC e grava o recibo local em done.
Para prepare o recibo contém o pedido candidato. O processo não executa
Python do checkout, Blender, Docker, workflows ou publicação. O protocolo
de autorização do executor de código continua separado e intacto.
O SQLite serializa avanços com BEGIN IMMEDIATE. Uma interrupção antes
do commit pode repetir a leitura, sem efeito remoto. Após commit consulte
status para continuar com a próxima etapa. A CLI não executa em segundo plano.

Em blocked, preserve history e investigue o erro. Após restaurar os arquivos
confiáveis, use `replan TOKEN`. O replanejamento determinístico insere uma
inspeção antes da primeira nova tentativa de preparo. Não corrige arquivos,
não ignora divergências e exige nova revisão por etapa. Uma inspeção que
falhou retorna à espera da revisão. Para substituir toda a fila pendente ou
continuar após complete use `replan TOKEN "repita para Mira"`. O contexto vem
da última ação concluída, inclusive inspeções, e não de propostas pendentes.
Não repete jobs já preparados na sessão. O comando status permite revisar
o novo plano antes de avançar. Falhas na interpretação preservam a fila.

### Sexto ciclo · diagnóstico e integração supervisionada CH V2

Após concluir as etapas da sessão, consulte diagnose. O seletor determinístico
prioriza falhas, depois a próxima etapa, pedidos ainda não preparados para
exportação, resultados pendentes e vistas com alertas. As sugestões de
inspeção são orientações ao operador. Não executam correções nem treinam
a rede. Casos desconhecidos requerem revisão. O identificador histórico
de candidate nunca deve ser enviado como pedido novo.

```sh
python -m tools.a7_operator_engine.npc_session ~/a7.db diagnose
python -m tools.a7_operator_engine.npc_session ~/a7.db stage TOKEN aela
python -m tools.a7_operator_engine.npc_session ~/a7.db request aela
python -m tools.a7_operator_engine.npc_session ~/a7.db receive NOVO_TOKEN aela DIRETORIO SHA256
```

stage relê os arquivos conferidos e grava uma única solicitação por NPC
na outbox do SQLite. request imprime somente o JSON V2 para transferência
supervisionada, com jobId específico da sessão. O nome está em filename.
O operador externo deve validar no CH com bake_request.py antes de enviar.
Nenhum push, disparo de workflow ou render acontece aqui.

receive exige o diretório estável de saída e o SHA-256 de artifact-manifest.json
obtido de fonte independente confiável. Confere contrato, job, NPC, kit,
layout, hashes e tamanhos de report.json, PNG, preflight e auditoria, seguido
da revisão local existente. O manifesto não comprova sozinho a procedência
da execução ou os hashes da receita usada. Não valida frames individuais.
A saída permanece candidata. complete descreve a fila local. A conclusão
da importação aparece em outbox por NPC no campo review.

Em bridge_blocked use diagnose, corrija a origem e repita a mesma operação
com a revisão atual. Falhas de execução retornam código 1 na CLI. Não há
repetição automática. Para reproduzir o teste opcional, A7_AELA_OUTPUT deve
apontar ao diretório histórico results/aela.npc-v2.001 de terrania-bake-output.
O teste verifica a rejeição do job antigo e usa uma cópia com metadados
simulados para testar a importação, sem iniciar nova renderização.

### Sétimo ciclo · diagnóstico e recuperação consultiva em CPU

Execute `python -B -m tools.a7_operator_engine.npc_learning` para comparar
as sementes 17, 31 e 53. Duas redes recebem fase e palavras do erro, uma
para diagnóstico e outra para ferramenta. São 48 exemplos sintéticos de
treino, sem logs privados ou promoção de pesos. O treino é efêmero.

As duas redes acertaram os oito exemplos próximos do treino em cada rodada.
Três desses vetores já eram conhecidos. Nos oito casos de transferência
sem vetores repetidos, os diagnósticos acertaram 6, 6 e 7, e as ferramentas
5, 6 e 5. Abstenções contam como erro. Não se demonstrou ganho sobre regras.
As sementes usam as mesmas frases.

Em uma sessão bloqueada, use os comandos abaixo com o Python do piloto.

```sh
python -B -m tools.a7_operator_engine.npc_session ~/a7.db advise
python -B -m tools.a7_operator_engine.npc_session ~/a7.db recover TOKEN
```

advise mostra a comparação com as regras e a revisão da experiência.
recover exige o token da revisão atual e consenso. Procura nas últimas
64 revisões da mesma sessão um bloqueio igual seguido por replanejamento
e inspeção bem-sucedida do mesmo NPC com os mesmos hashes. Só repete uma
inspeção, relendo o conteúdo. Se a causa continua, mantém o bloqueio.
Não restaura arquivos, prepara pedidos, altera permissões ou envia jobs.
A experiência é o recibo local, sem atualização automática dos pesos.

#### Piloto manual na VPS

Após integração na main, selecionar A7 NPC supervised CPU pilot em Actions
e iniciar pela main no runner autorizado do ambiente a7-operator-vps.
O fluxo usa a fila a7-operator-vps, limita bibliotecas numéricas a uma
thread, requer Python 3.11+, NumPy e Pillow já instalados. A variável
A7_OPERATOR_PYTHON escolhe o Python. A7_CH_ROOT opcional aponta para
checkout local confiável do CH. Sem ela os testes de catálogo são pulados.
Com ela o piloto prepara um pedido de Aela em SQLite temporário sem
despachar render. Não instala dependências, não usa o token do painel,
não envia arquivos e não registra modelos. Conferir skips no log.

### Oitavo ciclo · corpus operacional sintético V1

Na raiz do Forge, escolha uma pasta de saída nova fora do checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
dir=$(mktemp -d)
python -B -m tools.a7_operator_engine.npc_dataset generate "$dir/corpus"
for seed in 17 31 53; do
  python -B -m tools.a7_operator_engine.npc_dataset benchmark "$dir/corpus" --seed "$seed"
done
```

O gerador cria quatro JSONL e manifest.json com SHA-256 e distribuições.
O leitor confere os bytes contra o gerador e rejeita alterações mesmo com
checksum recalculado. Não sobrescreve diretórios. O piloto manual da VPS
usa área temporária e uma semente. Nenhum modelo é publicado.

Cada linha A7_NPC_OPERATIONS_V1 separa observação e alvos de diagnóstico,
ferramenta e recuperação. São 72 mensagens em oito famílias, 17 pares
família/ação e 32 combinações de sinais de histórico e consenso por par
e formulação. Os sinais simulam a existência de um sucesso anterior, a
comparação de hashes, NPC e falha com uma tentativa registrada, e o acordo
dos classificadores. São hipóteses controladas, inclusive casos sem acordo.
A mensagem de cada formulação só aparece em uma partição. Famílias e termos
são compartilhados. Não há 4.896 incidentes reais ou independentes.

| Partição | Linhas | Mensagens |
|---|---:|---:|
| Treino | 3264 | 48 |
| Validação | 544 | 8 |
| Teste inicial | 544 | 8 |
| Transferência adicional | 544 | 8 |

A representação antiga distingue 98 vetores no corpus. A experimental
distingue 4896 com palavras, fase, ação e sinais contextuais. A verificação
interrompe a geração em colisões. A rede usa somente observações. O treino
inclui três tarefas e uma segunda versão da recuperação com amostragem por
classe, mantendo o número de atualizações. A saída inclui matrizes de confusão
(linhas reais, colunas previstas) e referência da classe majoritária.

Após observar falhas em casos raros no teste inicial, foi separado um lote
adicional antes da comparação balanceada. Resultados locais nesse lote com
sementes 17, 31 e 53, em 544 linhas cada, com mensagens repetidas por contexto.

| Tarefa | 17 | 31 | 53 |
|---|---:|---:|---:|
| Diagnóstico | 333 | 347 | 335 |
| Ferramenta | 320 | 320 | 320 |
| Recuperação comum | 541 | 542 | 542 |
| Recuperação balanceada | 536 | 538 | 537 |

A rede comum perdeu os dois pedidos de reinspeção em todas as rodadas.
A balanceada encontrou ambos, com 2, 1 e 2 falsos positivos. Uma previsão
não concede autorização. Não substituir o controle de recuperação da sessão.
Avaliar em incidentes independentes revisados antes de promover pesos.
### Nono ciclo · experiências controladas A7_NPC_EXPERIENCE_V1

Coleta local em CPU com os 33 NPCs do catálogo do CH Blender. As falhas
foram induzidas em cópias privadas, sem alterar o checkout original. Não
são incidentes espontâneos de produção. Não houve renderização. O laboratório
usa diretórios temporários e SQLite, não isolamento de máquina virtual.
Os invólucros Python são lidos como bytes, nunca executados.

Para reproduzir a coleta com os dois checkouts locais, execute na raiz do A7.

```sh
OPENBLAS_NUM_THREADS=1 python -B -m tools.a7_operator_engine.npc_lab \
  ../Ch_blender ./lote-novo --archive ../ch-output/results/aela.npc-v2.001
```

O diretório de destino deve ser novo. Sem --archive são 264 episódios.
O arquivo histórico da Aela vem da branch terrania-bake-output, com
SHA-256 do manifesto b4436c2a8269f5b89bdf59cf13a2a7adcc60906c04ca63c15f8cf7166b9629a3.
O workflow manual usa somente o catálogo quando A7_CH_ROOT está definido,
com resultados temporários e resumo no log.

Cada linha de episodes.jsonl agrupa uma experiência. O controle limpo
precede a remoção ou alteração de um arquivo. O laboratório exige duas
rejeições consecutivas pelo mesmo motivo antes de restaurar os bytes
originais. A restauração é feita pelo laboratório. A rede não repara
arquivos. O laboratório então confirma o recibo de inspeção ou o pedido
local e reabre a sessão. Para o arquivo histórico, chama o verificador da
ponte e compara a revisão final ao controle limpo. O identificador de
sessão varia, portanto hashes de recibos e do lote podem mudar entre coletas.

- 132 inspeções, 132 preparações locais e 8 verificações de saída histórica.
- 544 rejeições esperadas, 272 recuperações verificadas.
- manifest.json contém contagens e SHA-256 do JSONL. Execuções interrompidas
  podem deixar um parcial. Não aceitar lote sem manifesto.
- evaluation.json contém avaliação consultiva das redes do ciclo 7 com
  semente 17. Somente observation entra na inferência. attempts, fault,
  repair, diagnóstico, hashes e recibos são evidências, não entradas.
- Houve 272 acertos em cada tarefa, mas apenas 10 vetores distintos.
  Seis vetores, correspondentes a 200 episódios, já ocorriam no treino.
  Este lote serve para regressão. Não medir generalização por divisão
  aleatória das linhas. Agrupar por assinatura de entrada e reservar novas
  famílias de falha. Nenhum peso foi alterado.
### Décimo ciclo · laboratório de falhas e correções verificadas

Executar da raiz do Forge com Python 3.11+, NumPy, Pillow, GCC, G++ e
Node 24. Os experimentos usam fontes fixas dentro de pastas temporárias
privadas. Não use checkouts externos não confiáveis. O módulo verifica os
hashes da receita, da prancha e do validador do CH. Os diretórios temporários
não oferecem isolamento de máquina virtual.

```sh
export OPENBLAS_NUM_THREADS=1
python -B -m tools.a7_operator_engine.fault_lab ../Ch_blender ../ch-output/results/aela.npc-v2.001 ./lote-002 --limit 10
python -B -m tools.a7_operator_engine.fault_lab ../Ch_blender ../ch-output/results/aela.npc-v2.001 ./lote-002
```

A pasta do lote deve ser privada. progress.sqlite guarda cada caso completo
em uma transação. Para retomar, use o mesmo comando sem limite, com a mesma
versão do módulo e entradas. A retomada verifica os hashes dos registros.
Se houver interrupção dentro de um caso ele pode ser refeito. A pasta deve
ser nova quando o ambiente ou os compiladores mudarem. Não há despacho
para a VPS ou alterações nos arquivos de origem.

- 16 erros de sintaxe e 16 dependências ausentes em Python, TypeScript, C e C++.
  Node usa stripTypeScriptTypes e SourceTextModule para sintaxe e o carregador
  de módulos para dependências locais. Não há verificação estática de tipos.
  GCC e G++ usam apenas análise sintática. Não há linkedição.
- Quatro erros de contrato e qualidade da receita, quatro de câmera, pivô ou
  geometria da ficha, verificados pelo runtime_contract.py do CH Blender.
- Quatro congelamentos simulados da caminhada, um por vista. A entrada é a
  sequência de hashes dos seis quadros reais de cada direção. O detector
  exige quatro poses distintas. Não mede fluidez nem executa Blender.

Cada caso exige controle limpo, dois erros idênticos e nova execução limpa
após restaurar o arquivo original. A correção é aplicada pelo laboratório.
O JSONL separa observação, classe de falha, intervenção e hashes de evidência.
A rede usa só a linguagem e os termos do diagnóstico para sugerir a categoria
de correção. Não cria patches nem aplica sugestões. Em 22 candidatos ao
treino há 21 vetores únicos. Entre os outros 22, cinco vetores repetidos
foram excluídos. A ordem dos casos e a versão do compilador afetam os termos.
Não interpretar o resultado como generalização para projetos reais.

No piloto local, Python 3.12.16, Node 24.24.0 e GCC/G++ 14.2.0, um SIGKILL
após dez commits preservou os dez hashes na retomada. Houve 34 novas
execuções. As sementes 17, 31 e 53 acertaram 16 de 17 vetores reservados.
O caso de amostragem insuficiente foi classificado como geometria.
O pacote de resultados inclui manifest.json, episodes.jsonl e evaluation.json.
O banco temporário de retomada não faz parte do pacote.

### Correções supervisionadas em projetos locais de confiança

Piloto Linux independente dos grants administrativos do executor. A proposta
é determinística. Cobre dois-pontos em def simples Python, igual ausente em
const numérica isolada TypeScript e ponto e vírgula em um único return simples
C/C++. A regra nativa pode identificar uma continuação de expressão em várias
linhas. Examine o diff e teste o comportamento antes de aceitar o resultado.

Use somente código, ferramentas e comandos locais de confiança. As cópias
temporárias separam arquivos, mas o processo tem as permissões do usuário,
inclusive acesso à rede e a caminhos absolutos. Não exponha como API, não
aceite comandos de modelos ou repositórios desconhecidos. O hash de aprovação
confirma a revisão do conteúdo, não autentica um administrador. Dependências
externas e executáveis encontrados via PATH não são fixados pelo hash.

Exemplo com um projeto pequeno contendo value.py e um teste local test_value.py.
O primeiro comando apenas mostra plano, comandos, hashes e diff. No segundo,
substitua HASH pelo campo approval revisado. Use uma pasta nova fora do projeto.

```sh
checks='[["python3","-B","-m","unittest","test_value"]]'
python3 -B -m tools.a7_operator_engine.supervised_patch ./projeto value.py "$checks"
python3 -B -m tools.a7_operator_engine.supervised_patch ./projeto value.py "$checks" \
  --approve HASH --output ./revisao-001
```

Cada verificação começa numa cópia nova. A primeira é sintática e obrigatória.
Python usa compile, TypeScript usa Node 24 sem checagem estática de tipos e
C/C++ usam gcc/g++ em modo sintático. Forneça de 1 a 16 testes independentes
que retornem zero apenas em sucesso. Não encadeie comandos que dependam de
artefatos gravados por testes anteriores. Cada comando tem limite de 20 s.

O projeto aceita até 2000 arquivos regulares e 8 MiB, sem links. Ignora
.git, __pycache__, .pytest_cache, .venv e node_modules. O checkout original
permanece intacto. Se nenhum erro for reproduzido o ensaio é abortado.
Uma regressão, falha remanescente ou tempo excedido na candidata descarta
a alteração e conserva o snapshot anterior. receipt.json registra os códigos
de saída, hashes dos primeiros 64 KiB de logs e índices das regressões
(a sintaxe é o índice zero). Só há candidate/ se todas as verificações
passarem. O piloto não faz commit, merge, deploy ou promoção automática.

### Correções em conjunto e memória de resultados

O piloto local mantém as mesmas restrições de confiança, comandos e tamanho
do supervised_patch. Use a mesma raiz de projeto e um SQLite privado externo.
Não compartilhe o banco entre usuários. A análise inicial não executa os testes.

```sh
checks='[["python3","-B","-m","unittest","test_total"]]'
python3 -B -m tools.a7_operator_engine.patch_batch ./projeto ~/a7-repairs.db "$checks" a.py b.py
python3 -B -m tools.a7_operator_engine.patch_batch ./projeto ~/a7-repairs.db "$checks" a.py b.py \
  --approve HASH --output ./tentativa-001
```

Selecione de um a cinco arquivos, cada qual com uma edição reconhecida.
O campo changes contém os diffs. Em alternatives, paths identifica exatamente
quais diffs o hash aprova. Com cinco arquivos são 31 combinações. Só a
selecionada é testada. Cada alternativa verifica a sintaxe de todos os
arquivos indicados e executa os mesmos testes funcionais. O resultado
é uma árvore privada completa ou o descarte de todas as mudanças.
O original permanece inalterado. Não há execução automática de outra opção.

O SQLite guarda por aprovação o último desfecho técnico, atributos agregados,
índices de regressão e hash do recibo. A consulta usa até 512 resultados do
projeto. Erros de infraestrutura identificados pelo executor não viram exemplos.
Uma saída não zero de um teste comum conta como falha. Resultados anteriores
são indicações e não dispensam novos testes. A versão das ferramentas externas
não faz parte do hash. Use outro banco se mudar o ambiente.

A ordem prioriza combinações aprovadas pelos testes, depois inéditas e por
último rejeitadas. A partir de quatro resultados com ambas as classes, uma
rede em CPU é treinada em memória para ordenar somente as inéditas pelo número
de edições, extensões e sinais de continuação de expressão no diff. A pontuação
não é probabilidade calibrada. Não foi demonstrado ganho sobre a ordem fixa.
A geração de edições ainda usa as regras limitadas do piloto anterior.
