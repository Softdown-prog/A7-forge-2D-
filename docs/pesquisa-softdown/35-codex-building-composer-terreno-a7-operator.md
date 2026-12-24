# 35 — Codex: Building Composer, escultura de terreno e evolução do A7 Operator

**Coleta:** 23/12/2026, BRT. Complementa [26 — Codex local](26-codex-historico-local.md), [28 — CH Blender Legacy](28-ch-blender-legacy-sse2.md), [29 — Codex na nuvem](29-codex-nuvem-animacao-mascaras-terrenos.md) e [24 — pipelines](24-pipelines-integrados-softdown.md).

## 1. Escopo e método

A listagem local retornou as mesmas 20 sessões da coleta anterior, cujas sete sessões de jogos já estão inventariadas. Esta rodada aprofundou outras três sessões Codex na nuvem relacionadas diretamente à pesquisa, selecionadas entre os históricos ainda não analisados integralmente.

| Sessão | Tema | Período UTC | Turnos | Itens estruturados recuperados |
|---|---|---|---:|---:|
| N06 | MapForge2, Building Composer, gate de qualidade | 17–18/09 | 3 | 55 |
| N07 | Escultura de terreno, heightfield e mapa editável | 29/09 | 2 | 430 |
| N08 | Auditoria A7 Asset Forge/Dataset Forge e implementação do operador treinável | 12–13/12 | 8 | 749 |
| **Total** | | | **13** | **1.234** |

Todas as páginas de turnos e as páginas adicionais dos itens retornadas pelo leitor chegaram ao fim. Os itens incluem mensagens, eventos técnicos, chamadas e resultados de ferramentas; não são 1.234 mensagens nem provas independentes. Saídas extensas, anexos e transcrições privadas não foram exportados ou publicados. Os originais, o ambiente e o código permanecem intactos. O horário indicado abaixo é o início do turno, não necessariamente seu término.

A recuperação distingue três níveis: **registro histórico da sessão**, **revisão de código verificada no GitHub** e **resultado de teste arquivado**. Nenhum teste ou treinamento foi iniciado nesta auditoria.

## 2. N06 — Construção procedural e exigência de qualidade visual

| BRT / UTC | Marco |
|---|---|
| 17/09 18:57:46 / 21:57:46 | Acesso ao repositório City Horizon solicitado e registrado. |
| 17/09 21:01:23 / 18/09 00:01:23 | Inspeção do MapForge2 na pasta C++: Qt6 Widgets, C++20, SDL3 e CMake; núcleo de mapa, projeção e renderer compartilhados com runtime; pan/zoom, pincéis 1×1/3×3/5×5, traços, undo/redo e content packs JSON. O relato mantém salvamento de cenários de produção bloqueado até serialização lossless. |
| 17/09 **21:05:45** / 18/09 00:05:45 | Responsável rejeita a casa procedural como padrão comercial e determina um gate de qualidade: profundidade física de junções; iluminação de faces; oclusão ambiente discreta; beiral, janelas, portas e contatos estruturais; preservar câmera, quatro vistas, footprint, supersampling 2× e design. Não congelar o contrato antes de aprovação visual. |

O registro do último turno informa que a primeira gravação falhou por sintaxe e depois por perda de conexão, sem confirmação. A pesquisa independente identificou o [commit f560a35](https://github.com/Softdown-prog/City-horizon-/commit/f560a352d3548c5607d9066629333661c122c203), de **17/09 21:10:51 BRT**, que efetivamente incorporou o gate ao documento existente `CH_BUILDING_COMPOSER_V0.md`. O documento histórico confirma status PILOT e mantém `CH_WORLD_ASSET_CONTRACT_V1` não congelado.

Outras revisões datadas precedem e sucedem essa decisão: piloto de 16/09, supersampling, contato com chão, normalização de linhas, oclusão do beiral, iluminação, espessura do telhado e profundidade de janelas/portas. Elas demonstram uma sequência de decisões artísticas e suas implementações, não apenas um requisito retroativo. O commit posterior não prova que a tentativa de gravação específica daquele turno tenha sido a responsável.

### Pipeline de autoria

Parâmetros arquitetônicos → geometria e encaixes → projeção isométrica canônica → materiais e acabamento → quatro vistas → exportação supersampled → comparação e gate visual humano. O contrato permanece sujeito à aprovação de uma amostra real antes de sua adoção como referência geral.

## 3. N07 — Terreno esculpível em 2D, 29/09

| BRT / UTC | Marco |
|---|---|
| 09:43:52 / 12:43:52 | Responsável solicita colinas arredondadas e depressões suaves, em lugar de blocos elevados; elaborado conceito de heightfield com alturas por vértice, pincel radial, interpolação e projeção de altura. |
| 09:49:33 / 12:49:33 | Autoriza implementação no City Horizon. A sessão descreve um vertical slice preservando C++/SDL3, grid 2:1, editor e renderer canônico. O limite de uso impediu o encerramento final do turno. |

A recuperação de código confirma três commits específicos, nos próprios horários de execução:

1. **10:10:49 BRT** — [34fc711](https://github.com/Softdown-prog/City-horizon-/commit/34fc711d2fb5def94faf398e5269e0b618f1eee9): heightfield esparso, altura zero implícita, interpolação bilinear, limites de altura, pincel com queda `smoothstep`, suavização baseada em cópia estável da vizinhança e amostras ordenadas para persistência.
2. **10:18:18 BRT** — [c9cc7a9](https://github.com/Softdown-prog/City-horizon-/commit/c9cc7a9bbd01111e593e4827e89f74353d81cb91): modo interativo do runtime com H para subir, J para baixar, N para suavizar, arraste e sincronização das amostras; integração de save.
3. **10:25:51 BRT** — [50ad02f](https://github.com/Softdown-prog/City-horizon-/commit/50ad02fdd71d344325c14dac4c9c99467fa2262a): teste de persistência do relevo no MapDocument.

A sessão registra também que o terreno plano deveria conservar o caminho visual legado quando não houver deformação e que a atualização do save pretendia preservar versões anteriores. A confirmação da compilação integral não foi alcançada. A consulta ao GitHub retornou 15 runs de push para as três revisões: [um check de oclusão/navegação aprovado](https://github.com/Softdown-prog/City-horizon-/actions/runs/36573239191) e 14 falhas, incluindo [compilação 36573239375](https://github.com/Softdown-prog/City-horizon-/actions/runs/36573239375), [compilação 36574129343](https://github.com/Softdown-prog/City-horizon-/actions/runs/36574129343) e [MapForge2 36575038717](https://github.com/Softdown-prog/City-horizon-/actions/runs/36575038717). A falha não apaga a implementação histórica, mas impede classificá-la como homologação integral daquela revisão.

## 4. N08 — A7 Asset Forge, Dataset Forge e Operator Engine

| BRT / UTC | Marco |
|---|---|
| 12/12 02:50:58 / 05:50:58 | Auditoria inspeciona Asset Forge `ef6ee80` e Dataset Forge `1e898c1`, separando autoria gráfica, receitas, composição, treinamento e coordenação. A análise observa geometria determinística, revisão incremental, integração local por revisão fixada e integração via operador HTTP. |
| 12/12 03:02:03 / 06:02:03 | Responsável autoriza correções: encaixes editáveis no Studio 2D, recuperação de 12 prévias, montagem exportável, comparação 64/96 px, validação de receitas/âncoras/PNGs, detecção de campanhas sem ganho frente à regra. Relato: 89 testes e 12/12 comparações idênticas, sem publicação naquele turno. |
| 12/12 03:14:40 / 06:14:40 | Autoriza commits nas duas main. Objetos Git `864a71d` e `871b907`, ambos de 06:15:30 UTC, confirmam publicação de encaixes editáveis e integração direta com Studio. |
| 12/12 **17:48:51** / 20:48:51 | Especificação do próprio A7 Operator Engine: planos estruturados, execução autorizada, núcleo persistente, evidências verificáveis e aprendizagem por experiências. Define reuso explícito do ambiente Solaris/Dev Toolbox em lugar de reconstruí-lo. |
| 12/12 18:25:41 / 21:25:41 | Autoriza integrar à main local e recebe relatório de testes 27+42+3, sem push inicial. |
| 12/12 18:27:38 / 21:27:38 | Confirma que o commit ainda não havia chegado ao GitHub. |
| 12/12 18:27:58 / 21:27:58 | Autoriza o push; o agente declara confirmação remota de `d9c0f11`. O README do motor já existe nesse SHA e foi recuperado independentemente. |
| 13/12 **19:00:51** / 22:00:51 | Especificação para concluir ciclos restantes: corpora, retomada, redes neurais, treinadores por linguagem, comparação de hipóteses, benchmark, memória revisável e inferência consultiva. Relatório vincula cinco commits na main e evidências dos pilotos. |

### 4.1 Ciclo persistente de execução

No primeiro ciclo, o histórico declara contrato `A7_TASK_PLAN_V1`, autorização separada do plano, validação de dependências, journal SQLite, checkpoints e verificação de integridade, retomada, cancelamento, recibos, memória em quarentena e bloqueio de repetição quando faltam evidências. Relata piloto de cinco ferramentas reais: leitura de HEAD, sintaxe Python/JavaScript, TypeScript e C++, encerrado após interrupção de 2/5 para 5/5 etapas sem repetir as anteriores. Os 72 testes locais foram registrados como 27 do operador, 42 do ambiente Python e três do TaskRunner JS. São resultados históricos, não reexecutados nesta coleta.

O [README do operador no SHA d9c0f11](https://github.com/Softdown-prog/A7-forge-2D-/blob/d9c0f11b5f8bfedb31be435e79cc12a12b06901f/tools/a7_operator_engine/README.md) demonstra os comandos de admissão, validação, execução limitada, retomada, status, eventos e revisão. Os [PR #224](https://github.com/Softdown-prog/A7-forge-2D-/pull/224) (13/12 21:31:55 UTC) e [PR #228](https://github.com/Softdown-prog/A7-forge-2D-/pull/228) (21:37:20 UTC) foram conferidos como mesclados; abrangem reparo, memória e explicitação de evidência de falta de memória/recibos.

### 4.2 A7 Code Learning: implementação e resultados mensurados

O commit [9955a5f](https://github.com/Softdown-prog/A7-forge-2D-/commit/9955a5f0aba38e011ac2bffdcb5813a079117689) insere infraestrutura de corpus e campanhas treináveis; [8a2ca07](https://github.com/Softdown-prog/A7-forge-2D-/commit/8a2ca075e75d98e31952f067244028c442c7e5e7) introduz comparação de reparos e avaliações Docker; [36af2d1](https://github.com/Softdown-prog/A7-forge-2D-/commit/36af2d196d0d8ec36b8d8223950b4306bbc565d3) controla revisão e exportação da memória; [079fc63](https://github.com/Softdown-prog/A7-forge-2D-/commit/079fc631262d528f490df2efe74d57c6476fff3b) publica resultados e inferência consultiva.

O agente relatou o MLP experimental de 128 entradas, 24 unidades ocultas, tanh/softmax, NumPy CPU e SGD com momento. A presente coleta leu o [pilots.json original](https://github.com/Softdown-prog/A7-forge-2D-/blob/079fc631262d528f490df2efe74d57c6476fff3b/tools/a7_code_learning/evidence/pilots.json): **15 campanhas registradas, todas com atualização de pesos e equivalência na retomada**. A classificação Python acertou 2/2 entradas retidas; outras 11 linguagens, 1/2 cada; seleção de ferramentas e diagnóstico, 2/4 cada; geração de patches, 0/2 com duas abstenções.

A leitura do [benchmark.json original](https://github.com/Softdown-prog/A7-forge-2D-/blob/079fc631262d528f490df2efe74d57c6476fff3b/tools/a7_code_learning/evidence/benchmark.json) confirmou 18 linhas de avaliação e 17 registros de evidência de compilação/comportamento:

| Métrica | Regras | Recuperação | Modelo neural |
|---|---:|---:|---:|
| Ferramenta correta | 6/6 | 6/6 | 6/6 |
| Detecção | 6/6 | 4/6 | 5/6 |
| Diagnóstico | 6/6 | 2/6 | 3/6 |
| Falhas reparadas | 4/4 | 2/4 | 3/4 |
| Regressões | 0 | 0 | 0 |

Essa documentação comprova a existência de infraestrutura de aprendizagem e resultados arquivados na pesquisa anterior ao anúncio de 21/12. O resultado do modelo menor não superou a regra determinística no piloto. Não representa prova de autonomia ampla ou capacidade geral já concluída.

## 5. Índice de 25 revisões Git recuperadas

Todas as linhas desta tabela foram consultadas por objeto Git. O número de arquivos é a quantidade da lista retornada na revisão, não arquivos únicos de todo o projeto. Uma referência adicional do histórico, `86e5889`, retornou alteração de acabamento do Visitor Forge em consulta ao City Horizon e não foi usada como evidência de escultura de terreno.

| Repositório | Revisão | Data UTC (2026) | Arquivos | Alteração |
|---|---|---|---:|---|
| City-horizon- | [ead1061](https://github.com/Softdown-prog/City-horizon-/commit/ead1061f7f03c54cc237be34e29d01e37b2eead6) | 2026-09-16 14:45:16 | 9 | Add Building Asset Composer pilot |
| City-horizon- | [a9f5d00](https://github.com/Softdown-prog/City-horizon-/commit/a9f5d001e6534746ae1c88ec408eeb9f101ce7cd) | 2026-09-16 23:30:20 | 1 | Add 2x supersampling to Building Composer output |
| City-horizon- | [d2b0be9](https://github.com/Softdown-prog/City-horizon-/commit/d2b0be94f98c4b1be8674d73395af3287482044f) | 2026-09-17 22:53:06 | 1 | Refine Building Composer ground contact |
| City-horizon- | [e4b36eb](https://github.com/Softdown-prog/City-horizon-/commit/e4b36eb4134faf4f538fbd9df104baab5a0280c4) | 2026-09-17 23:16:05 | 1 | Normalize Building Composer visual line weights |
| City-horizon- | [f560a35](https://github.com/Softdown-prog/City-horizon-/commit/f560a352d3548c5607d9066629333661c122c203) | 2026-09-18 00:10:51 | 1 | docs: define final house production gate |
| City-horizon- | [e40f7ef](https://github.com/Softdown-prog/City-horizon-/commit/e40f7ef6a08b3eb957002e0af3279db7bc0bfe74) | 2026-09-18 00:25:32 | 1 | Add subtle eave ambient occlusion to Building Composer |
| City-horizon- | [9900293](https://github.com/Softdown-prog/City-horizon-/commit/9900293bc25c12d2c081ba26dc477cba0ea44a6a) | 2026-09-18 01:13:42 | 1 | Add soft wall face lighting to Building Composer |
| City-horizon- | [a61dbe5](https://github.com/Softdown-prog/City-horizon-/commit/a61dbe5a8eadf48280db0689adaee9b5f87889d5) | 2026-09-18 09:56:45 | 1 | Add physical eave thickness to Building Composer |
| City-horizon- | [0d8d458](https://github.com/Softdown-prog/City-horizon-/commit/0d8d458aa2e325be62ed277cc600fa710c7a80d8) | 2026-09-18 15:28:48 | 1 | Add recessed window depth to Building Composer |
| City-horizon- | [f33cbf0](https://github.com/Softdown-prog/City-horizon-/commit/f33cbf0174213464358db2a793d4dc55d371caf3) | 2026-09-18 19:08:21 | 1 | Add recessed door depth to Building Composer |
| City-horizon- | [34fc711](https://github.com/Softdown-prog/City-horizon-/commit/34fc711d2fb5def94faf398e5269e0b618f1eee9) | 2026-09-29 13:10:49 | 9 | Add smooth terrain heightfield foundation |
| City-horizon- | [c9cc7a9](https://github.com/Softdown-prog/City-horizon-/commit/c9cc7a9bbd01111e593e4827e89f74353d81cb91) | 2026-09-29 13:18:18 | 4 | Add interactive terrain sculpting and persistence |
| City-horizon- | [50ad02f](https://github.com/Softdown-prog/City-horizon-/commit/50ad02fdd71d344325c14dac4c9c99467fa2262a) | 2026-09-29 13:25:51 | 1 | Test terrain height persistence in MapDocument |
| A7-forge-2D- | [ef6ee80](https://github.com/Softdown-prog/A7-forge-2D-/commit/ef6ee8091c2644574f7d1b191383758a0b7902ae) | 2026-12-12 04:29:07 | 7 | feat(ai): replay and quarantine refinement experiences offline |
| A7-forge-2D- | [871b907](https://github.com/Softdown-prog/A7-forge-2D-/commit/871b907bf95387550efb633d0a805b4819ba3aea) | 2026-12-12 06:15:30 | 5 | feat(ai): route operator through graphics studio |
| A7-forge-2D- | [79da7a0](https://github.com/Softdown-prog/A7-forge-2D-/commit/79da7a01ceffd1cbe0728e8aafb703c0bb8ac824) | 2026-12-12 20:05:30 | 5 | test(operator): consolidate integrated regression and Codex handoff |
| A7-forge-2D- | [d9c0f11](https://github.com/Softdown-prog/A7-forge-2D-/commit/d9c0f11b5f8bfedb31be435e79cc12a12b06901f) | 2026-12-12 21:26:41 | 14 | feat(operator): add read-only toolbox capability discovery with tested contract |
| A7-forge-2D- | [97abc5c](https://github.com/Softdown-prog/A7-forge-2D-/commit/97abc5cc0996962b691210775c1f96a015a0722d) | 2026-12-13 21:32:47 | 6 | fix(operator): require explicit OOM evidence and integrate compiler receipt regressions |
| A7-forge-2D- | [e2455b2](https://github.com/Softdown-prog/A7-forge-2D-/commit/e2455b2f6691dc881fbb186072877d3b3659de84) | 2026-12-13 22:04:13 | 6 | test(operator): stabilize integrated fixtures and record rootless Docker checks |
| A7-forge-2D- | [9955a5f](https://github.com/Softdown-prog/A7-forge-2D-/commit/9955a5f0aba38e011ac2bffdcb5813a079117689) | 2026-12-13 22:08:41 | 13 | feat(learning): validate programming corpora and train resumable neural specialists (#225 #226 #227) |
| A7-forge-2D- | [8a2ca07](https://github.com/Softdown-prog/A7-forge-2D-/commit/8a2ca075e75d98e31952f067244028c442c7e5e7) | 2026-12-13 22:11:52 | 6 | feat(operator): compare repair hypotheses with independent Docker checks and neural baselines |
| A7-forge-2D- | [36af2d1](https://github.com/Softdown-prog/A7-forge-2D-/commit/36af2d196d0d8ec36b8d8223950b4306bbc565d3) | 2026-12-13 22:15:58 | 5 | feat(learning): authenticate repair reviews, gate corpus exports and verify compiler fixtures |
| A7-forge-2D- | [079fc63](https://github.com/Softdown-prog/A7-forge-2D-/commit/079fc631262d528f490df2efe74d57c6476fff3b) | 2026-12-13 22:18:44 | 9 | feat(learning): expose advisory inference and publish measured pilot results (#225 #226 #227) |
| A7-dataset- | [1e898c1](https://github.com/Softdown-prog/A7-dataset-/commit/1e898c1229bbc76a18f3f155cfdcda56645a24fd) | 2026-12-12 05:35:53 | 5 | feat(graphics): preview rigid part attachments [skip ci] |
| A7-dataset- | [864a71d](https://github.com/Softdown-prog/A7-dataset-/commit/864a71d3ba31f720cd868f656d1cda8d72a85eb1) | 2026-12-12 06:15:30 | 15 | feat(graphics): make studio attachments editable |

## 6. Oito arquivos históricos conferidos por conteúdo e blob

| Arquivo | SHA do blob Git |
|---|---|
| [C++/MapForge2/CH_BUILDING_COMPOSER_V0.md](https://github.com/Softdown-prog/City-horizon-/blob/f560a352d3548c5607d9066629333661c122c203/C%2B%2B/MapForge2/CH_BUILDING_COMPOSER_V0.md) | `b61eb6f7c6a1db657deee6f123d4bc190c069277` |
| [C++/MapForge2/ARCHITECTURE.md](https://github.com/Softdown-prog/City-horizon-/blob/f560a352d3548c5607d9066629333661c122c203/C%2B%2B/MapForge2/ARCHITECTURE.md) | `038665e2938852e4bf51ad6babfe1ab70d047b3f` |
| [src/ch_core/terrain_heightfield.cpp](https://github.com/Softdown-prog/City-horizon-/blob/34fc711d2fb5def94faf398e5269e0b618f1eee9/src/ch_core/terrain_heightfield.cpp) | `3ae1fce7cff85b2cf09c9d99f73d258b1a1b2538` |
| [src/main_runtime_impl.cpp](https://github.com/Softdown-prog/City-horizon-/blob/c9cc7a9bbd01111e593e4827e89f74353d81cb91/src/main_runtime_impl.cpp) | `31a8ee82d646bdfd7e3c6fe813abd6bc6a32bd4f` |
| [tools/a7_operator_engine/README.md](https://github.com/Softdown-prog/A7-forge-2D-/blob/d9c0f11b5f8bfedb31be435e79cc12a12b06901f/tools/a7_operator_engine/README.md) | `f66ff28169584e9d917951a3a51e9717be171484` |
| [tools/a7_code_learning/evidence/pilots.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/079fc631262d528f490df2efe74d57c6476fff3b/tools/a7_code_learning/evidence/pilots.json) | `140d7b459e2f9c92fec8014e52025c408de5f6b7` |
| [tools/a7_code_learning/evidence/benchmark.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/079fc631262d528f490df2efe74d57c6476fff3b/tools/a7_code_learning/evidence/benchmark.json) | `755f3a82e4bb3713d63da2554e97c1a431286f32` |
| [a7_dataset/graphics_core/attachment.py](https://github.com/Softdown-prog/A7-dataset-/blob/864a71d3ba31f720cd868f656d1cda8d72a85eb1/a7_dataset/graphics_core/attachment.py) | `2b54bc9f48ea75c5e9a7803253ff6af55ec58e64` |

## 7. Relação com o acervo

Os novos registros são rastreáveis por data de turno, especificação técnica, revisão Git, módulos e resultados arquivados. Eles ampliam a origem documentada do Building Composer, do MapForge2 e dos dois Forges, inclusive o operador. Os turnos podem conter revisões já catalogadas em outras passagens; a contagem de 25 objetos não deve ser simplesmente somada sem deduplicação aos inventários anteriores.

As sessões foram lidas sem alteração. Conteúdo privado e anexos permanecem em suas fontes originais.
