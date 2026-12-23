# Auditoria modular comparativa — A7 Operator Engine e GPT-Ada

**Softdown · 23 de dezembro de 2026.** Registro técnico verificável, sem alteração de código ou de licença.

Revisão congelada: [`dd977b8826ce27a3d39d44c42db473eb8433646a`](https://github.com/Softdown-prog/A7-forge-2D-/tree/dd977b8826ce27a3d39d44c42db473eb8433646a). **27 arquivos** de implementação inventariados; **27** caminhos com histórico e cabeçalho antigo (primeira revisão retornada). [Inventário CSV por arquivo](20-inventario-operador-gpt-ada.csv). 

## Visão integrada

| Área | Arquivos de implementação inventariados | Caminhos com histórico + trecho antigo | Estudo e inventário |
|---|---:|---:|---|
| A7 Dataset Forge | 197 | 42 | [Estudo](https://github.com/Softdown-prog/A7-dataset-/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md) · [Inventário CSV](https://github.com/Softdown-prog/A7-dataset-/blob/main/docs/PESQUISA_GPT_ADA_INVENTARIO.csv) |
| CH Blender | 314 | 31 | [Estudo](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md) · [Inventário CSV](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/PESQUISA_GPT_ADA_INVENTARIO.csv) |
| A7 Operator Engine | 27 | 27 | [Estudo](https://github.com/Softdown-prog/A7-forge-2D-/blob/main/docs/pesquisa-softdown/19-auditoria-modular-gpt-ada.md) · [Inventário CSV](https://github.com/Softdown-prog/A7-forge-2D-/blob/main/docs/pesquisa-softdown/20-inventario-operador-gpt-ada.csv) |

Total: **538 arquivos** em **27 famílias analíticas**, **100 históricos individuais**, **77 commits distintos** nesses três repositórios; 100/100 marcos históricos recuperados precedem a divulgação pública de 21/12/2026, entre 4 e 79 dias (data committer, BRT). A origem City Horizon de setembro é analisada separadamente, sem somá-la ao total. Esta é uma ampliação do [capítulo 17](17-comparacao-openai-2026.md), não uma contagem acumulada independente: algumas revisões se sobrepõem ao levantamento anterior. O [capítulo 18](18-acesso-dados-treinamento-reconhecimento.md) registra a proposta voluntária e contexto de dados.

| Sequência documentada | Data BRT | Ponto verificável | Limite |
|---|---|---|---|
| [CH Blender no City Horizon](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) | 19/09 | Runner contratual e bake headless | Não exclusividade de Blender; E4 é de 04/09 |
| [CH Character Studio](https://github.com/Softdown-prog/City-horizon-/commit/bf30058b0c807174d24910b812f263930cb8f2f3) | 29/09 | Contrato de aparência por partes | Nome comum e finalidade ampla; divergência entre sprites e expressão 3D |
| [CH Blender standalone](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | 03/10 | Migração com código e contratos | Migração ≠ primeira invenção |
| [Dataset Forge](https://github.com/Softdown-prog/A7-dataset-/commit/922f26380e591cb401c2b512bd16b40f752e2ee1) | 09/12 | Gerador procedural com receitas e supervisão | Dados Ada não publicados individualmente |
| [A7 Operator](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 12/12* | Planos, evidência e retomada | Avaliações públicas Ada não revelam implementação |
| [GPT-Ada / demonstrações](https://openai.com/index/next-generation-game-development/) | 21/12 | Capacidade pública de desenvolvimento de jogos; system card | Anúncio ≠ data interna de criação/treino |

*Datas das linhas resumidas seguem o capítulo 17 e cabeçalhos do Git; a tabela por arquivo abaixo conserva datas do committer convertidas em BRT e UTC no CSV.

A documentação de E2 informa que o acesso inicial ao modelo se dá por preview empresarial limitado. Não é correto tratar as demonstrações de fluxo Codex e ferramentas sob medida como se todos fossem módulos nativos publicados do modelo. Sem o código e os dados individualizados da OpenAI, não existe comparação de identidade de implementação. Os marcos cronológicos e o caso de denominação são evidência de precedência documental em relação ao anúncio público, não de apropriação.

## Método reproduzível e limite da auditoria

- Data de registro: **23/12/2026**, referência de divulgação pública E1/E2: **21/12/2026**. Cada data Git preserva autoria e integração do commit em UTC; a diferença de dias é calculada pela data do committer convertida para Brasília (UTC−3), não pela hora de publicação externa.
- Inventário: árvore Git na revisão congelada abaixo; leitura das primeiras 48 linhas de cada arquivo selecionado, com SHA de blob, caminho, família comparativa e nota rastreável. Inclui fontes principais e receitas; exclui testes, imagens, arquivos `__init__.py` e demais áreas fora do escopo. As classificações são analíticas, não nomes internos do Ada. Quando não há docstring inequívoca, a nota registra apenas um símbolo ou a ausência de resumo.
- Histórico: consulta GitHub REST `commits?sha=<revisão>&path=<arquivo>&per_page=100`, seleção da entrada mais antiga retornada e leitura das primeiras 65 linhas nessa revisão. Nenhum dos 100 históricos retornou 100 entradas, e todos os trechos históricos selecionados foram recuperados. Data do caminho não significa data absoluta da invenção; migrações, renomes, autorias e datas de publicação efetiva podem divergir. As datas são metadados do Git, não certificação independente.
- A tabela associa cada módulo ao objetivo externo mais próximo, ou à ausência de informação específica. A comparação não executou código nem testou pesos, nem permite determinar equivalência de algoritmo/API, identidade de código, acesso ao repositório pela OpenAI ou uso em treino. Não foram inferidos módulos internos não publicados.
- Conteúdo histórico em inglês representa as próprias descrições/símbolos do código Softdown, não citações da OpenAI. As notas são evidência limitada e não substituem leitura integral. Referências fixadas em SHAs permitem aprofundamento.

## Leitura técnica aprofundada — A7 Operator Engine

A revisão 818c636dd de 12/12 introduz supervisor de tarefas locais, planos fechados, snapshots, journal transacional, memória revisada e recibos de evidência. A separação dos módulos permite distinguir proposta, autorização e execução. Em 12–13/12, seguem diagnóstico somente leitura, hipóteses de reparo Python/TypeScript, workspace privado ligado a hash, árvore de candidato, comparação de resultados, memória com revisão e contraprovas. Em 15–16/12, o piloto de NPCs/CH evolui para classificação CPU, intenções em português, sessão persistente, corpus sintético, recuperação supervisionada, laboratório de falhas e correções com regressões controladas.

A correspondência com E2 §2.1.3.2.1 ocorre na finalidade de concluir uma tarefa, testar resultados e fornecer evidência reprodutível; a avaliação Research Execution relata 0,58 para Ada e 0,48 para GPT-6.2 Astra sob mesmo orçamento de raciocínio, e ainda relata falhas em fluxos sequenciais. Essa escala não é comparável aos testes do A7: não foi rodado o mesmo benchmark, não se conhece a arquitetura interna do Ada, e os classificadores locais A7 são limitados ao domínio/corpus. O fato de ambos terem avaliação e revisão não demonstra código, treinamento ou infraestrutura compartilhados.

## Caso de denominação: CH Character Studio

No histórico City Horizon, o [contrato CH_CHARACTER_STUDIO_V0](https://github.com/Softdown-prog/City-horizon-/blob/bf30058b0c807174d24910b812f263930cb8f2f3/tools/ch_character_studio/studio_manifest.json) de **29/09/2026** define autoria de aparência com camadas, máscaras e passes de Blender; a [CLI](https://github.com/Softdown-prog/City-horizon-/blob/397eeef9e6a806bfae9bd563a46e41d4b6cdda0c/tools/ch_character_studio/character_studio.py), da mesma data, define validação de especificação, preparação de job e composição PNG. Não anima o personagem sozinha. A [interface](https://github.com/Softdown-prog/City-horizon-/commit/2b39ca884ea13e2a7270427fe2b89917d6e83f8c) complementa a autoria de aparência. O [PR #12](https://github.com/Softdown-prog/City-horizon-/pull/12) documenta a integração. O intervalo até E1 é de 83 dias.

E1 chama de **Character Studio** uma ferramenta customizada para editar expressões de Skye (sobrancelhas, pálpebras e boca). A correspondência textual de nome e a finalidade ampla de controle por partes são verificáveis. O produto CH é orientado a aparência e sprites, com postura/câmera aprovadas reutilizadas; a ferramenta demonstrada é dirigida à expressão de um personagem 3D. Não foram identificados arquivos, APIs, contratos ou código de CH no produto externo. A denominação é uma pista de comparação, não prova de derivação.

## Matriz de comparação por família

| Família analítica | Arquivos | Históricos | Evidência pública Ada | Diferença observável | Classificação |
|---|---:|---:|---|---|---|
| O01 Plano, execução, evidência | 6 | 6 | System Card §2.1.3.2.1: execução de pesquisa e evidência | Supervisor A7 local e autorização por contratos, com journal persistente; não sabemos como a infraestrutura Ada implementa esses objetivos. | Semelhança funcional |
| O02 Diagnóstico e correção | 6 | 6 | System Card §2.1.3.2.1: implementar e avaliar; correção de implementação | Hipóteses conservadoras, workspace privado e hashes; não há módulo equivalente publicado do Ada. | Semelhança funcional |
| O03 Contraprova e comparação | 3 | 3 | System Card §2.1.3.2.1: experimentos controlados, avaliação e replicação | Comparação de candidatos A7 com testes e cobertura explícitos não é a mesma métrica ou benchmark externo. | Semelhança funcional |
| O04 Memória revisada | 3 | 3 | System Card §2.1.3.2.1: handoff verificável | A7 arquiva e recupera experiências revisadas, sem exportação automática; memória interna do Ada não divulgada. | Paralelo limitado |
| O05 Operador NPC e CH | 5 | 5 | Demo: edição de personagens/missões, diálogo e iteração | Operador A7 local propõe e revisa jobs CH, sessão SQLite e planejamento. Não se conhece um adaptador CH em Ada. | Semelhança parcial |
| O06 Aprendizagem e falhas | 4 | 4 | System Card §1.1 e §2.1.3.1.4: RL e avaliação de ajuste | A7 corpus operacional sintético, classificadores CPU, falhas controladas e contraprovas; não são os dados ou método interno divulgado do Ada. | Métodos e escalas distintos |

## Evidência histórica por módulo

A data BRT corresponde ao committer; o CSV preserva autoria e committer completos. Cada link aponta ao arquivo naquela revisão. O texto de cabeçalho ou símbolo é evidência de desenho declarado; os links permitem verificar implementações completas sem depender de descrições. A correspondência externa é a da família acima, não equivalência de código.

### O01 Plano, execução, evidência

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/__main__.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/__main__.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Local administrative interface. Run from a trusted checkout only. | Semelhança funcional |
| [`tools/a7_operator_engine/engine.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Single-host scheduler. All tool dispatch remains inside the toolbox supervisor. | Semelhança funcional |
| [`tools/a7_operator_engine/evidence.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/evidence.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Acceptance is derived from the frozen request and corroborated observations. | Semelhança funcional |
| [`tools/a7_operator_engine/journal.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/journal.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | One transaction per checkpoint. No SQL transaction spans a tool invocation. | Semelhança funcional |
| [`tools/a7_operator_engine/protocol.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Closed JSON contracts. A plan is data, never an execution grant. | Semelhança funcional |
| [`tools/a7_operator_engine/snapshot.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/snapshot.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Import only a reviewed, offline, quiescent tree into private work/. | Semelhança funcional |

### O02 Diagnóstico e correção

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/diagnostic_query.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/5fa75482141bda22d84f971664f8bc48b10626c7/tools/a7_operator_engine/diagnostic_query.py#L1-L65) · [`5fa754821`](https://github.com/Softdown-prog/A7-forge-2D-/commit/5fa75482141bda22d84f971664f8bc48b10626c7) | 2026-12-12 | 9 | Administrative, read-only lookup of a pinned diagnostic observation. | Semelhança funcional |
| [`tools/a7_operator_engine/patch_batch.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/38eec6853c7d06af30dc8877055a0c46a318e964/tools/a7_operator_engine/patch_batch.py#L1-L65) · [`38eec6853`](https://github.com/Softdown-prog/A7-forge-2D-/commit/38eec6853c7d06af30dc8877055a0c46a318e964) | 2026-12-15 | 6 | Rank reviewed combinations of local repair rules, never execute a model output. | Semelhança funcional |
| [`tools/a7_operator_engine/proposals.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/ccddf091fd2e3a0817ee8cc72867aecf00a2ed7c/tools/a7_operator_engine/proposals.py#L1-L65) · [`ccddf091f`](https://github.com/Softdown-prog/A7-forge-2D-/commit/ccddf091fd2e3a0817ee8cc72867aecf00a2ed7c) | 2026-12-12 | 9 | Deterministic, non-writing repair hypotheses; not learned code generation. | Semelhança funcional |
| [`tools/a7_operator_engine/repair_tree.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/f671afd86e8cb6b4f4f9e4cfbc448c0e8a886891/tools/a7_operator_engine/repair_tree.py#L1-L65) · [`f671afd86`](https://github.com/Softdown-prog/A7-forge-2D-/commit/f671afd86e8cb6b4f4f9e4cfbc448c0e8a886891) | 2026-12-12 | 9 | Materialize a separately authorized, hash-bound project candidate; no execution. | Semelhança funcional |
| [`tools/a7_operator_engine/repair_workspace.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/fa112d4d46b5c45edf9d79a7c91fb19539bdb750/tools/a7_operator_engine/repair_workspace.py#L1-L65) · [`fa112d4d4`](https://github.com/Softdown-prog/A7-forge-2D-/commit/fa112d4d46b5c45edf9d79a7c91fb19539bdb750) | 2026-12-12 | 9 | Bind repair proposals to an audited workspace; stage only private file copies. | Semelhança funcional |
| [`tools/a7_operator_engine/supervised_patch.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/f590846896cb56a08718e2da1bc5d0223b8fd6a7/tools/a7_operator_engine/supervised_patch.py#L1-L65) · [`f59084689`](https://github.com/Softdown-prog/A7-forge-2D-/commit/f590846896cb56a08718e2da1bc5d0223b8fd6a7) | 2026-12-15 | 6 | Local supervised edits for trusted small projects. Never patch the checkout. | Semelhança funcional |

### O03 Contraprova e comparação

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/alternatives.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/8a2ca075e75d98e31952f067244028c442c7e5e7/tools/a7_operator_engine/alternatives.py#L1-L65) · [`8a2ca075e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/8a2ca075e75d98e31952f067244028c442c7e5e7) | 2026-12-13 | 8 | Untrusted, in-memory hypotheses. No execution, installation or edits to originals. | Semelhança funcional |
| [`tools/a7_operator_engine/comparison.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/633ce7e4b4d36c6b8b3ce54abe823128ffe4ce7b/tools/a7_operator_engine/comparison.py#L1-L65) · [`633ce7e4b`](https://github.com/Softdown-prog/A7-forge-2D-/commit/633ce7e4b4d36c6b8b3ce54abe823128ffe4ce7b) | 2026-12-13 | 8 | Compare audited final check outcomes; never treat missing evidence as success. | Semelhança funcional |
| [`tools/a7_operator_engine/repair_evaluation.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/633ce7e4b4d36c6b8b3ce54abe823128ffe4ce7b/tools/a7_operator_engine/repair_evaluation.py#L1-L65) · [`633ce7e4b`](https://github.com/Softdown-prog/A7-forge-2D-/commit/633ce7e4b4d36c6b8b3ce54abe823128ffe4ce7b) | 2026-12-13 | 8 | Compare two independently admitted tasks without dispatch or modification. | Semelhança funcional |

### O04 Memória revisada

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/memory.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/memory.py#L1-L65) · [`818c636dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 2026-12-12 | 9 | Trusted local review of operational observations. No training export. | Paralelo limitado |
| [`tools/a7_operator_engine/repair_memory.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/3c4d543dd2e5324d375606f096159543ca208abb/tools/a7_operator_engine/repair_memory.py#L1-L65) · [`3c4d543dd`](https://github.com/Softdown-prog/A7-forge-2D-/commit/3c4d543dd2e5324d375606f096159543ca208abb) | 2026-12-13 | 8 | Private, content-addressed repair experiences and independent review events. | Paralelo limitado |
| [`tools/a7_operator_engine/repair_recall.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/3bebf8efbef3c38be43523f7d868bbfaa42da41e/tools/a7_operator_engine/repair_recall.py#L1-L65) · [`3bebf8efb`](https://github.com/Softdown-prog/A7-forge-2D-/commit/3bebf8efbef3c38be43523f7d868bbfaa42da41e) | 2026-12-13 | 8 | Retrieve reviewed repair metadata from explicitly authorized, re-audited pairs. | Paralelo limitado |

### O05 Operador NPC e CH

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/npc_bridge.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/c0d73e256159f64245802c8558c0db88146b3bc9/tools/a7_operator_engine/npc_bridge.py#L1-L65) · [`c0d73e256`](https://github.com/Softdown-prog/A7-forge-2D-/commit/c0d73e256159f64245802c8558c0db88146b3bc9) | 2026-12-15 | 6 | Supervised CH V2 outbox and evidence checks. No external dispatch. | Semelhança parcial |
| [`tools/a7_operator_engine/npc_context.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/aca0513d12c0631c551cf369157d637d76cddd20/tools/a7_operator_engine/npc_context.py#L1-L65) · [`aca0513d1`](https://github.com/Softdown-prog/A7-forge-2D-/commit/aca0513d12c0631c551cf369157d637d76cddd20) | 2026-12-15 | 6 | Experimental PT-BR dialogue planner. All state is local to one request. | Semelhança parcial |
| [`tools/a7_operator_engine/npc_intents.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/6b7a855c6d29de59dd0771c32c5cb6a3e7c08c17/tools/a7_operator_engine/npc_intents.py#L1-L65) · [`6b7a855c6`](https://github.com/Softdown-prog/A7-forge-2D-/commit/6b7a855c6d29de59dd0771c32c5cb6a3e7c08c17) | 2026-12-15 | 6 | Hand-authored PT-BR training and evaluation families for the NPC pilot. | Semelhança parcial |
| [`tools/a7_operator_engine/npc_operator.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/bb8b6fc274d400563ca364afefa3cfe8751dafe8/tools/a7_operator_engine/npc_operator.py#L1-L65) · [`bb8b6fc27`](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) | 2026-12-15 | 6 | Local advisory routing and read-only preparation of CH Terrania V2 jobs. | Semelhança parcial |
| [`tools/a7_operator_engine/npc_session.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L1-L65) · [`2c4b06c83`](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc) | 2026-12-15 | 6 | Local supervised NPC sessions. No shell, network, Blender or publication. | Semelhança parcial |

### O06 Aprendizagem e falhas

| Módulo / revisão histórica | Data BRT | Dias antes de 21/12 | Cabeçalho ou símbolo na revisão | Comparação |
|---|---|---:|---|---|
| [`tools/a7_operator_engine/fault_lab.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/4b2a4ca94086de4e34afe8309b657509f3ca014c/tools/a7_operator_engine/fault_lab.py#L1-L65) · [`4b2a4ca94`](https://github.com/Softdown-prog/A7-forge-2D-/commit/4b2a4ca94086de4e34afe8309b657509f3ca014c) | 2026-12-15 | 6 | Closed local experiments. Never compile or run user-supplied source. | Métodos e escalas distintos |
| [`tools/a7_operator_engine/npc_dataset.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/ccc3d79adf67cd314ad9e1b5f8ed3b1919f28c67/tools/a7_operator_engine/npc_dataset.py#L1-L65) · [`ccc3d79ad`](https://github.com/Softdown-prog/A7-forge-2D-/commit/ccc3d79adf67cd314ad9e1b5f8ed3b1919f28c67) | 2026-12-15 | 6 | Reproducible synthetic operational corpus. No sessions, assets or credentials. | Métodos e escalas distintos |
| [`tools/a7_operator_engine/npc_lab.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/c222a0929ced1be39b5823d680ca4be82544ab6d/tools/a7_operator_engine/npc_lab.py#L1-L65) · [`c222a0929`](https://github.com/Softdown-prog/A7-forge-2D-/commit/c222a0929ced1be39b5823d680ca4be82544ab6d) | 2026-12-15 | 6 | Controlled fault injection against private copies of pinned CH inputs. | Métodos e escalas distintos |
| [`tools/a7_operator_engine/npc_learning.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/c0d73e256159f64245802c8558c0db88146b3bc9/tools/a7_operator_engine/npc_learning.py#L1-L65) · [`c0d73e256`](https://github.com/Softdown-prog/A7-forge-2D-/commit/c0d73e256159f64245802c8558c0db88146b3bc9) | 2026-12-15 | 6 | CPU-only advisory classifiers. Training data never comes from session logs. | Métodos e escalas distintos |

## Inventário completo e próximos passos verificáveis

O CSV registra todos os 27 arquivos desta seleção, inclusive os 0 cujos históricos específicos não foram pesquisados nesta passagem. A coluna de nota referencia apenas o trecho de abertura na revisão congelada. Para ampliar o trabalho: revisar integralmente os módulos prioritários, seguir renomes entre repositórios, recolher recibos de resultados e datas de integração/publicação corroboradas, e solicitar confirmação voluntária de eventual uso/atribuição por canal apropriado. Se houver documentação externa mais detalhada, comparar contratos, entradas/saídas, representações, comportamento e proveniência de forma reproduzível. Não requisitar credenciais nem código privado.

## Fontes externas consultadas em 23/12/2026

- **E1 —** [The next generation of game development](https://openai.com/index/next-generation-game-development/) — OpenAI, 21/12/2026. Demonstrações de jogos, produção de assets, ferramentas customizadas de autoria, animação e efeitos. Seções Skye and the island, Asset creation, From concept art to animated characters.
- **E2 —** [GPT-Ada system card, PDF](https://deploymentsafety.openai.com/gpt-ada/gpt-ada.pdf) — OpenAI, 21/12/2026. §1.1 (dados e treino), §2.1.3.1.4 (PostTrainBench Lite: Ada como agente que ajusta modelos de terceiros), §2.1.3.2.1 (Research Execution).
- **E3 —** [Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra) — 04/09/2026; demonstração anterior de geração procedural de mundos.
- **E4 —** [Architectural visualization with Astra](https://developers.openai.com/blog/architectural-visualization-with-astra) — 04/09/2026; exemplos anteriores de autoria procedural com bpy, iteração visual e Unreal.
- **E5 —** [Voyager](https://openai.com/index/voyager/) — 21/12/2026, iniciativa com parceiros de jogos.

E1 demonstra ferramentas e resultados em fluxo assistido por Codex. Isso não constitui uma lista de módulos internos de GPT-Ada. E2 é uma descrição de treinamento e avaliação pública, não inventário de arquivos ou dados de treino. E3/E4 são contrapontos indispensáveis: geração procedural e integração Blender já apareciam em publicação OpenAI anterior às revisões específicas CH analisadas. Não há validação de exclusividade do conceito.

## Autoria, atribuição e posição do mantenedor

O corpus de pesquisa preserva o desenvolvimento verificável de contribuições da Softdown, respeitando componentes e licenças de terceiros. Consulte a [política do repositório](../ATTRIBUTION_AND_COMMERCIAL_USE.md) e o [registro de acesso a dados e proposta de reconhecimento](https://github.com/Softdown-prog/A7-forge-2D-/blob/main/docs/pesquisa-softdown/18-acesso-dados-treinamento-reconhecimento.md). O mantenedor relata ter desenvolvido os projetos em interações com ChatGPT e habilitado a melhoria dos modelos; trata-se de relato sobre configuração e contexto, não confirmação de inclusão em treino. Sua proposta de reconhecimento e acordo voluntário de participação de pelo menos 1% nos lucros permanece registrada como **proposta**, não obrigação reconhecida nem cálculo de lucros. Não houve alteração de licença, reivindicação de autoria de Blender ou confirmação de que GPT-Ada seja derivado dos projetos.
