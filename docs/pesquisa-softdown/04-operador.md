# O que cabe ao operador?

[Voltar ao caderno](README.md)

O pedido de setembro imaginava um agente que pudesse revisar o próprio desenho. Em dezembro, partes desse objetivo aparecem em módulos com responsabilidades diferentes. O exemplo abaixo acompanha uma forma fechada desde sua descrição até uma possível revisão. É uma leitura comparativa, sem execução de um fluxo integrado.

## 1. Descrever e verificar

Em 10/12, o Dataset [5044e88](https://github.com/Softdown-prog/A7-dataset-/commit/5044e8827dbe9de52a8a2e87367fb5bb2357cb64) registra fundamentos de geometria Canvas e um lote explícito de mil exemplos. Na mesma data, o Forge [d6f3d8e](https://github.com/Softdown-prog/A7-forge-2D-/commit/d6f3d8e94bd76dce2b323f24812fc4af55d8ed8a) introduz um verificador para **outro lote**, o de relações geométricas. A função de solução recebe a origem, a operação e os parâmetros. O alvo fica do lado da avaliação.

Esse limite evita um erro experimental. Se o executor puder ler a resposta esperada, acertar a comparação deixa de demonstrar que ele realizou a transformação. A correção da transformação também não mede o aprendizado do piloto do arco.

## 2. Escolher uma operação

Em 11/12, o Dataset [a18d3fa](https://github.com/Softdown-prog/A7-dataset-/commit/a18d3fa33e02ac624a836fe7705b3643c01c140c) conecta geometria fechada à extrusão volumétrica. No Forge [821320e](https://github.com/Softdown-prog/A7-forge-2D-/commit/821320e3fa395317d18ce8c248d3b22b0d729232), uma meta estruturada orienta a escolha da família geométrica e da fonte de parâmetros. A política de seleção é explícita. Assim, escolher uma rota que usa um modelo não significa que a própria escolha tenha sido aprendida.

## 3. Avaliar uma decisão aprendida

A revisão [718b5a4](https://github.com/Softdown-prog/A7-forge-2D-/commit/718b5a4ca05961db023fb39ac186c0cd803b9bba) verifica os artefatos congelados antes de medir decisões em validação e teste. A pergunta é se o modelo seleciona o campo de correção em casos reservados. Uma comparação útil precisa preservar a mesma divisão dos dados e medir as regras de referência nos mesmos casos.

## 4. Propor uma mudança no CH Blender

Em 15/12, o piloto de NPCs [bb8b6fc](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) permite trabalhar com um checkout local do CH Blender e revisar PNGs. O identificador é fornecido separadamente da frase. A revisão documenta o limite entre sugerir uma alteração e executá-la no projeto externo.

## Evidência que ainda falta reunir

| Pergunta | Próximo documento ou artefato a localizar |
|---|---|
| Qual amostra foi consumida pelo verificador do Lote 002? | Manifesto do lote, revisão do gerador e registro de entrada do verificador. |
| A correção aprendida superou a regra? | Relatório com contagens, conjunto reservado e resultados por campo. |
| A sugestão chegou ao jogo? | Proposta, revisão aprovada, render correspondente e commit de integração do mesmo NPC. |

Essas três perguntas separam desempenho matemático, aprendizado e uso no jogo. Cada uma requer sua própria evidência.

## 5. A7 Operator Engine · arquitetura de execução, reparo e operação de NPCs

**Recorte indicado em 23/12/2026:** [tools/a7_operator_engine](https://github.com/Softdown-prog/A7-forge-2D-/tree/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine). A evolução documentada em [EVOLUTION.md](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/EVOLUTION.md), atualizada em 13/12/2026, preserva os ciclos iniciais e separa propostas futuras do que foi implementado. O [README](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/README.md) descreve o motor local, suas fronteiras de confiança, recibos e testes relatados. Os módulos abaixo complementam os estudos de geometria e NPCs das seções anteriores.

### Execução persistente, sem confundir plano com autorização

| Componente | Decisão registrada |
|---|---|
| [protocol.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/protocol.py) · contrato A7_TASK_PLAN_V1 | Representar tarefas como grafo acíclico com operações conhecidas e dependências explícitas; recusar comandos livres, ciclos e entradas inválidas antes da admissão. |
| [snapshot.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/snapshot.py) · [engine.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/engine.py) · [journal.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/journal.py) | Congelar fontes por hash, persistir o plano e transições em SQLite, executar sob limites e retomar depois de interrupção sem despachar novamente etapas comprovadas. O pacote não instala um daemon. |
| [evidence.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/evidence.py) · [diagnostic_query.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/diagnostic_query.py) | Vincular resultado à intenção, ferramenta, imagem, revisão e critério de aprovação; consultar diagnósticos estruturados sem tratar observação parcial como causa raiz. |
| [memory.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/memory.py) | Guardar experiências em quarentena, exigir revisão independente e recuperar somente as autorizadas, sem admiti-las automaticamente para treino. |

O README relata testes de parser e consulta administrativa: no ciclo 2.2, nove testes do parser aprovados, 4,821 s, sem skips; no ciclo 2.3, nove testes do parser e seis testes unitários simulados da consulta. A integração Docker real permanecia não reexecutada. Não confundir números relatados com homologação atual ou cobertura do sistema inteiro.

### Reparo supervisionado por etapas (ciclos 2.4–2.9)

- [proposals.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/proposals.py): proposta determinística restrita, com abstenção em caso ambíguo; o README registra sete testes locais no ciclo 2.4, incluindo fixtures Python e TypeScript rejeitadas antes e aceitas após a correção.
- [repair_workspace.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/repair_workspace.py) e [repair_tree.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/repair_tree.py): vincular candidato a fonte e diagnóstico auditados; materializar somente cópia com autorização separada e manifesto do delta. O código distingue candidato criado, correção verificada, teste do projeto e autorização de publicação.
- [comparison.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/comparison.py), [repair_memory.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/repair_memory.py), [repair_recall.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/repair_recall.py): comparar recibos e preservar experiências revisadas. A evolução documenta prioridade de regra, reauditoria e veto a experiências não aprovadas.
- [supervised_patch.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/supervised_patch.py): ensaios locais com edições restritas em projetos de teste confiáveis, preservando checkout original. A validação sintática não substitui a validação de comportamento.
- [fault_lab.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/fault_lab.py): laboratório fechado de falhas sintéticas de sintaxe/dependência em Python, TypeScript, C e C++, e de receita, geometria e animação em fixtures CH Blender. Usa fontes identificadas; não é executor arbitrário de código de usuário.

### Operação experimental do CH Blender

- [npc_operator.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/npc_operator.py): classifica a intenção de inspecionar ou preparar uma solicitação, ou se abster. O identificador e a revisão dos arquivos de personagem são separados da frase. Os exemplos de classificação são autorais; fonte de treino não são logs de sessão, imagens nem identificadores dos NPCs.
- [npc_bridge.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/npc_bridge.py): preparação supervisionada de pedido em outbox, conferência do manifesto de artefatos, identidade do job, hash de PNG e relatórios de preflight/auditoria. Não faz despacho externo. Recusa evidência divergente e preserva condição de candidato não aprovado.
- [npc_learning.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/npc_learning.py): classificadores consultivos em CPU para código de diagnóstico e ferramenta sugerida. Exemplos sintéticos e frases de desafio separadas; abstenção se confiança insuficiente ou discordância da regra. Sem repetição automática de ações por indicação neural.

**Decisão de arquitetura:** dividir a interpretação/classificação, autorização, execução, produção de evidências, avaliação e memória. A rede pequena não renderiza os pixels diretamente; os adaptadores e o backend executam operações especializadas. A presença do piloto não demonstra treinamento generalizado, execução autônoma ilimitada ou publicação aprovada de um NPC.

### Trilha para reprodução documental

O repositório lista testes específicos para motor, recibos, reparo e NPCs no [índice de arquivos](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/docs/FILE_INDEX.md). O [piloto](https://github.com/Softdown-prog/A7-forge-2D-/blob/34007b4e80d1fbfe67b210a7606119ff2957ff0d/tools/a7_operator_engine/tests/pilot.json) demonstra o DAG de verificações de leitura com Git, Python, JS, TS e C++; a documentação relata pausa e retomada por processos separados. Os resultados numéricos acima são históricos, não nova execução nesta consulta. Nenhum treino, despacho, alteração da VPS ou CI foi iniciado.
