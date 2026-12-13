# Handoff — A7 Operator Engine

Objetivo: um plano JSON compacto, várias etapas verificáveis, execução
persistente na CPU após encerramento da sessão de chat. O ChatGPT planeja
e revisa; o motor executa operações registradas; decisões inéditas
retornam decision_required. Não confundir executor com modelo treinado.

## Estado de entrada 0.7

Branch `feat/a7-execution-environment`. Ler [REVIEW.md](REVIEW.md):
42 testes Python e 3 Solaris aprovados localmente (Docker simulado).
Não reimplementar workspace, adaptadores ou supervisor já existentes.
Homologação Docker real e compatibilidade CPU são gates pendentes.
O commit de revisão não altera modelos, serviços ou workflows.

## Pontos de entrada locais (não reauditar repositórios inteiros)

- tools/a7_execution_environment/Dockerfile: toolbox portado.
- tools/a7_execution_environment/probe.py: descoberta local de ferramentas, contrato
  A7_EXECUTION_CAPABILITIES_V1; não equivale à autorização de execução.
- tools/a7_execution_environment/workspace.py: A7_EXECUTION_WORKSPACE_V1,
  alocação privada e registros vinculados a hash; reutilizar no supervisor.
  Não montar metadados no sandbox; fila e recuperação ainda faltam.
- tools/a7_execution_environment/adapters.py: cinco operações tipadas,
  A7_EXECUTION_TOOL_REQUEST_V1 / A7_EXECUTION_TOOL_RESULT_V1. Reutilizar
  prepare e execute com runner confiável; não implementar shell genérico.
- tools/a7_execution_environment/supervisor.py: runner Docker opt-in,
  A7_EXECUTION_ATTEMPT_V1 / A7_EXECUTION_SUPERVISOR_V1, política externa
  ao plano, intenção e recibo persistidos. Requer homologação Docker real;
  lease local e auditoria de tentativas em attempts.py (0.6).
  Integrar reconciliação com daemon e idempotência por etapa antes de retries.
- tools/a7_execution_environment/attempts.py: A7_EXECUTION_ATTEMPT_AUDIT_V1,
  bloqueia concorrência e histórico incerto; não resolve órfãos nem retoma jobs.
- solaris/src/core/task-runner.js: despacho unitário do Solaris.
- tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_operator.py:
  autoria, execução e journals visuais.
- tools/visitor_forge_2d/src/visitor_forge_2d/inference/operator_mask_inspection.py:
  avaliação e refinamento visual.
- tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_refinement_memory.py:
  memória visual experimental, quarentena.
- tools/a7_dev_pool/README.md: consulta determinística, não executor de escrita.

Os caminhos relativos a tools são da raiz do repositório. Para
integração externa, ver fontes específicas fixadas no PROVENANCE e
docs/SAC_ACTIONS_SUBMIT.md, docs/CODEX-BRIDGE-ROLLOUT.md no Painel
(revisão a9a634d49d56f2db6af59129fef530f75303c483).
SAC legado admite jobs de perfis específicos, não shell genérico.
Não promover essa interface para operação universal sem nova revisão.

## Engenharia prioritária (não implementada nesta preparação)

O trabalho do Codex começa por esta branch, não pela main anterior.
Preservar o ambiente importado e reutilizar suas interfaces. A primeira
entrega deve ser um ciclo persistente de cinco etapas, com autorização
externa ao plano, sem credenciais do GitHub dentro dos containers.
O motor pode usar runner simulado nos testes, mas não declarar
homologação real. Se Docker local estiver disponível e autorizado,
realizar o gate de REVIEW.md em ambiente descartável. Se não estiver,
registrar o bloqueio e preservar os gates de qualidade.

1. Módulo independente tools/a7_operator_engine; contrato JSON versionado,
   validação estrita, DAG, inputs/outputs tipados e autorização por tool.
2. Executor persistente com admissão por identidade e hash, lock por
   tarefa, checkpoints atômicos e recuperação. Reconciliação de efeitos
   externos antes de retries, sem repetir commits.
3. Adaptadores isolados para capacidades realmente existentes; iniciar
   com operações locais determinísticas, sem IA paga ou GitHub write.
4. Piloto cinco etapas dependentes; interrupção/reinício, falha,
   critérios congelados, evidências e relatório compacto.
5. Evolução da inteligência: corpus licenciado Python e TypeScript,
   deduplicação por origem/projeto, splits sem vazamento, exemplos de
   código/teste/correção/uso de ferramentas, métricas de compilação e
   execução isolada; treino CPU exploratório e comparação com baselines.
   Não baixar dataset, executar código desconhecido ou treinar agora.
   Modelo gerador e treinamento são tarefas separadas, não consequência
   automática de implementar executor.

Preservar runtime/treinadores e contratos. Sem alteração da VPS,
deploy, acionamento CI ou substituição de serviços. Trabalhar em branch
isolada; reportar testes reais, limitações e SHA. Validar imagem e
ambiente antes de execução real. Nenhum segredo em JSON ou logs.
