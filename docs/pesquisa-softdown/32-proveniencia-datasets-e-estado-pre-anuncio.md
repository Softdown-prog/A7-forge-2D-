# 32 — Proveniência dos datasets e estado técnico anterior ao anúncio

**Revisão:** 23/12/2026 · Complemento dos capítulos [17](17-comparacao-openai-2026.md), [19](19-auditoria-modular-gpt-ada.md), [30](30-city-horizon-originalidade-assets.md) e [31](31-manifestacoes-anteriores-contribuicoes.md).

## 1. Escopo e método

Esta rodada amplia a recuperação de decisões sobre autoria, produção de dados próprios e desenvolvimento anterior a 21/12/2026. As buscas em conversas acessíveis foram direcionadas a referências próprias, originalidade, licenças, geração de corpus, treinamento, feedback, limitações e testes. São sínteses de fragmentos recuperados, não transcrição integral ou exportação forense. As datas das conversas são as exibidas no histórico consultado; os commits abaixo são referências Git verificadas separadamente. UTC−3 (Brasília) e UTC estão explicitados para evitar divergências na virada do dia.

O objetivo é identificar o que o responsável desenvolvia, documentava e testava. Nenhum acesso a logs internos da OpenAI foi obtido. Uma implementação anterior e um registro de preocupação não estabelecem que outra empresa tenha recebido, selecionado ou reproduzido aquela implementação. Também não estabelecem, isoladamente, titularidade jurídica sobre um produto externo, ilícito ou valor de dano.

## 2. Decisões contemporâneas recuperadas

| BRT | UTC | Registro sintetizado | Classificação |
|---|---|---|---|
| 29/09/2026 03:37:26 | 29/09/2026 06:37:26 | Propôs usar imagens e conteúdo do próprio acervo no GitHub para ensinar ao Forge 2D geometria, estrutura de desenho, cor e malha. | Diretriz de origem e metodologia, cruzada com as revisões da seção 3. Não comprova a origem de todas as referências individuais. |
| 29/09/2026 03:41:11 | 29/09/2026 06:41:11 | Resposta registrou adição de pincéis de folhas lanceoladas, rosetas pendentes e madeira, perfis e documentação. | Relato de implementação, confirmado nos arquivos históricos abaixo. |
| 29/09/2026 04:01:03 | 29/09/2026 07:01:03 | Resposta registrou avanço dos perfis de flores e do renderizador, incluindo testes. | Relato; revisão de testes localizada. Não equivale a execução independente. |
| 09/12/2026 18:31:18 | 09/12/2026 21:31:18 | Determinou a geração de assets e datasets próprios, sem coleta de material de terceiros na internet, por preocupação com licenciamento e eventual comercialização. | Diretriz explícita do responsável. A auditoria de licenças e entradas reais é complementar. |
| 09/12/2026 18:33:38 | 09/12/2026 21:33:38 | Solicitou repositório separado, fórmulas geométricas escritas em código e geração em lote. | Decisão de arquitetura e organização. |
| 09/12/2026 18:33:45 | 09/12/2026 21:33:45 | Proposta de organização do Dataset Forge em geometria, volumetria, materiais, composição e geração do corpus por seeds reproduzíveis; uso de PyTorch reservado ao treinamento. | Proposta contemporânea; não atribuir automaticamente todos os módulos propostos ao primeiro commit. |

A regra de originalidade em 09/12 é um registro anterior ao anúncio indicado, distinto da comparação visual posterior. Os estudos de City Horizon no capítulo 30 contêm outras receitas, scripts e diretrizes sobre produção original.

## 3. Revisões de origem verificadas

As datas abaixo são de autoria do commit; não são, por si, datas comprovadas de primeira publicação pública. Preservar também data de committer, histórico de PRs e referências remotas quando disponíveis.

| Repositório | Data/hora BRT | Data/hora UTC | Revisão e resultado documental |
|---|---|---|---|
| City-horizon- | 29/09 03:39:59 | 29/09 06:39:59 | [eaa2928](https://github.com/Softdown-prog/City-horizon-/commit/eaa2928ff6513ecaa0b7a7b03f4b578dcf35553e) — pincéis paramétricos lanceolados, rosetas e realces de casca. |
| City-horizon- | 29/09 03:40:17 | 29/09 06:40:17 | [e207e5f](https://github.com/Softdown-prog/City-horizon-/commit/e207e5f6b8687f9989fbe9bce2f696d11e3f9b5e) — testes associados. |
| City-horizon- | 29/09 03:40:37 | 29/09 06:40:37 | [6f9119a](https://github.com/Softdown-prog/City-horizon-/commit/6f9119ac8b45bb54465c503ca76e68454d76c4dc) — perfis visuais de árvores em JSON. |
| City-horizon- | 29/09 03:40:57 | 29/09 06:40:57 | [c6945b2](https://github.com/Softdown-prog/City-horizon-/commit/c6945b200feed1f310517a24240d47fbe1904a87) — documentação da metodologia de referências visuais. |
| City-horizon- | 29/09 04:00:49 | 29/09 07:00:49 | [618c288](https://github.com/Softdown-prog/City-horizon-/commit/618c288151bbcfcd8a372e75413e2fe8a56a8122) — cobertura de testes de autoria de perfis de flores. |
| A7-dataset- | 09/12 19:07:55 | 09/12 22:07:55 | [922f263](https://github.com/Softdown-prog/A7-dataset-/commit/922f26380e591cb401c2b512bd16b40f752e2ee1) — instalação inicial do gerador procedural, geometria, render, lote, contratos e testes. |
| A7-dataset- | 09/12 20:03:56 | 09/12 23:03:56 | [8730711](https://github.com/Softdown-prog/A7-dataset-/commit/873071134de8c925ec022cccc8878f48a9fba522) — mapas originais de supervisão e hashes por arquivo. |
| A7-dataset- | 10/12 20:51:36 | 10/12 23:51:36 | [47def8b](https://github.com/Softdown-prog/A7-dataset-/commit/47def8bd88581cc68616ea371b74d3767042c1f2) — corpus geometry-first declarativo, sem render RGB. |
| A7-dataset- | 10/12 21:11:05 | 11/12 00:11:05 | [5044e88](https://github.com/Softdown-prog/A7-dataset-/commit/5044e8827dbe9de52a8a2e87367fb5bb2357cb64) — requisição de fundamentos do Terrania, 1.000 exemplos planejados. |
| A7-forge-2D- | 19/12 03:35:03 | 19/12 06:35:03 | [038cec9](https://github.com/Softdown-prog/A7-forge-2D-/commit/038cec94b8fc94a84c3fb5aeade499f81c74a755) — perfil de modelo com 25 milhões de parâmetros; configuração, não desempenho. |

### 3.1. Arquivos-fonte fixados

- [Pincéis de vegetação](https://github.com/Softdown-prog/City-horizon-/blob/eaa2928ff6513ecaa0b7a7b03f4b578dcf35553e/tools/visitor_forge_2d/src/visitor_forge_2d/core/brushes.py): código define `leaf_lanceolate_points`, `leaf_cluster_lanceolate`, `leaf_rosette_droop`, `branch_tapered` e `bark_highlight_strokes`. Evidencia procedimentos paramétricos, não apenas PNGs finais.
- [Perfis JSON](https://github.com/Softdown-prog/City-horizon-/blob/6f9119ac8b45bb54465c503ca76e68454d76c4dc/tools/visitor_forge_2d/examples/reference_profiles/tree_visual_profiles_v1.json): contrato `CH_2D_TREE_VISUAL_REFERENCE_V1`, com associação explícita de pincéis às famílias.
- [Tree Visual Reference V1](https://github.com/Softdown-prog/City-horizon-/blob/c6945b200feed1f310517a24240d47fbe1904a87/tools/visitor_forge_2d/docs/TREE_VISUAL_REFERENCE_V1.md): cinco níveis — silhueta, malha estrutural, massas de folhagem, paleta/iluminação e espaço negativo — e regra de extrair geometria e estrutura em vez de copiar pixels. A existência da regra não certifica a origem de todo material.
- [Mapas de supervisão](https://github.com/Softdown-prog/A7-dataset-/blob/873071134de8c925ec022cccc8878f48a9fba522/a7_dataset/maps.py): `supervision_maps(recipe)` calcula máscara binária, profundidade normalizada em 16 bits e normais RGBA; serializa PNG. O cabeçalho declara ausência de dados externos e pesos aprendidos nesta implementação. Não é uma auditoria independente do acervo inteiro.
- [Gerador geometry-first](https://github.com/Softdown-prog/A7-dataset-/blob/47def8bd88581cc68616ea371b74d3767042c1f2/a7_dataset/geometry_first.py) e [protocolo V0.8.8](https://github.com/Softdown-prog/A7-dataset-/blob/47def8bd88581cc68616ea371b74d3767042c1f2/docs/GEOMETRY_FIRST.md): contratos `A7_GEOMETRY_FIRST_CORPUS_V1`, `A7_GEOMETRY_FIRST_SAMPLE_V1` e `A7_GEOMETRY_PROGRAM_V1`; programas JSON de geometria ordenada, seeds, hashes, separação train/validation e deduplicação exata. A documentação lista 19 famílias por padrão e declara limites de reprodução orgânica, ausência de treino e ausência de validação OOD neste protocolo.
- [Requisição de fundamentos do Terrania](https://github.com/Softdown-prog/A7-dataset-/blob/5044e8827dbe9de52a8a2e87367fb5bb2357cb64/requests/foundation/terrania-foundations-001.json): contrato `A7_FOUNDATION_REQUEST_V1`, quatro seeds de treino (1001–1004), uma de validação (9001) e 20 casos por família/seed. Configuração do lote, não comprovação de conclusão ou qualidade.

## 4. Estado de pesquisa antes de 21/12

Registros de conversa recuperados; os logs brutos, pesos, manifestos e avaliações devem ser confrontados em revisão independente. Não foram executados novos treinamentos.

| BRT | UTC | Estado/decisão relatados |
|---|---|---|
| 15/12 23:30:26 | 16/12 02:30:26 | Preparação para homologação de 10.080 exemplos Python/TypeScript, sem iniciar treinamento de produção ou ativação. |
| 16/12 00:27:48 | 16/12 03:27:48 | Trabalho com geradores de dataset e referência a aproximadamente 100 mil exemplos; interrupção relatada por limite de uso. |
| 16/12 16:54:07 | 16/12 19:54:07 | Discussão do treinador NumPy próprio para CPU sem AVX. |
| 17/12 18:50:45 | 17/12 21:50:45 | Piloto de português com 150 passos; perda de validação 4,36→3,25 e teste 4,14→3,03; 8/8 respostas não vazias, 0/8 corretas segundo o relato contemporâneo. |
| 18/12 17:30:09 | 18/12 20:30:09 | Revisão de corpus misto de cerca de 100 mil e proposta de lotes diversos menores. |
| 18/12 19:44:29 | 18/12 22:44:29 | Piloto de 291 passos e 0/9 acertos em casos inéditos, conforme relato. |
| 19/12 12:03:18 | 19/12 15:03:18 | Continuidade de investigação de problemas de aprendizagem. |

Registrar o progresso e as limitações é necessário para reconstruir o estado real do trabalho, sem inferir prontidão comercial, capacidade de generalização ou receita projetada. Distinguir corpus solicitado, corpus gerado, lote homologado, instalação do treinador, passos realizados, avaliação e publicação de pesos.

## 5. Continuidade da busca de manifestações históricas

Nesta rodada, foram recuperados ainda fragmentos de 01/12 sobre melhorias observadas em Angular/Codex (14:07:58 e 14:12:59 UTC), além de reclamações anteriores sobre cotas e qualidade. Eles contextualizam o relato de novembro no capítulo 31, mas não formulam necessariamente nova alegação explícita de uso de projeto próprio. Por isso não foram contados como novas manifestações de suspeita, nem como evidências independentes de acesso interno. A lista do capítulo 31 permanece sem alterar a contagem de 14 registros/grupos.

A busca por outras manifestações explícitas anteriores ao anúncio continua inconclusiva no material acessível nesta rodada. Para ampliar o alcance, é necessária a exportação integral das sessões e a conferência de mensagens originais por data, ID e conteúdo, evitando duplicatas de sínteses, respostas e conversas reabertas.

## 6. Matriz de verificação e preservação

| Questão | O que está disponível | O que falta |
|---|---|---|
| Desenvolvimento e origem do material | Conversas datadas e código histórico fixado acima; receitas, parâmetros e contratos. | Exportações originais, anexos, licenças e proveniência individual; datas independentes de publicação/integracão. |
| Correspondência técnica | Comparações nos capítulos 17, 19, 25 e 30; fontes de ambos os lados conforme identificadas nesses estudos. | Comparação independente do conteúdo específico; identificação de similaridades distintivas e diferenças, alternativas de desenvolvimento independente, eventual acesso autorizado a fontes externas adicionais. |
| Tratamento dos dados e privacidade | Histórico das manifestações no capítulo 31 e documentação de preferências relatadas no capítulo 18. | Registros autenticados de consentimento/configuração, solicitações de acesso e respostas oficiais; registros específicos de tratamento, caso acessíveis por canais apropriados. Nenhum acesso humano direcionado foi demonstrado. |
| Impacto e avaliação econômica | Estado de pesquisa anterior e documentação dos investimentos quando disponível. | Registros contemporâneos e independentes de impactos efetivos, oportunidades comerciais, despesas, receitas, limitações anteriores e eventual relação causal. Não há cálculo validado de danos ou participação econômica neste estudo. |

Preservar originais e respectivos metadados e hashes em arquivo privado. Manter fora de repositório público transcrições pessoais, informações de saúde, identificadores sensíveis e credenciais. Manter também registros que contradigam ou limitem as hipóteses: completude e rastreabilidade importam mais do que quantidade. Fixar o código e anexos em suas revisões históricas, sem reescrever commits para alterar datas. Para eventual avaliação jurídica, submeter as fontes ao advogado e distinguir os fatos documentados das hipóteses e das pretensões de negociação.

**Resumo da rodada:** seis registros sobre decisões e respostas de 29/09 e 09/12; dez revisões Git referenciadas, sete arquivos históricos citados diretamente, sete registros de evolução técnica pré-anúncio. São referências de investigação, não uma contagem de provas independentes; podem cruzar capítulos anteriores. Nenhum novo teste, CI, alteração produtiva ou acesso a dados internos foi realizado.
