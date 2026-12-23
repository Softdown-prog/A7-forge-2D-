# Linha do tempo · Pesquisa e desenvolvimento de jogos da Softdown

**Autoria e pesquisa: Softdown** · Síntese de 22 de dezembro de 2026, complementada em 23 de dezembro de 2026

[Índice do caderno](README.md) · [Histórico detalhado](A7-PESQUISA-SOFTDOWN.md) · [CH Blender](13-ch-blender.md) · [Asset Forge 2D](14-asset-forge.md) · [Ferramentas complementares](15-oficinas.md)

## Marcos técnicos verificáveis

Datas em Brasília (UTC−3), segundo os commits consultados ou os horários das sessões históricas recuperadas. Os links de commits apontam para revisões originais; os registros de conversas estão identificados como sínteses, não como código versionado nem logs de execução.

| Data | Projeto e revisão | Resultado registrado |
|---|---|---|
| 22/11/2024 | [StartPCGame · 411c087](https://github.com/Softdown-prog/StartPCGame-Scripts/commit/411c08733500f130f01def6c872c0c784e0bc988) | Ajustes gráficos para Cities: Skylines 2; antecedente da pesquisa de desempenho, sem presumir desenvolvimento de motor próprio nessa data. |
| 24/08/2026 | [G2d · 5df5b1b](https://github.com/Softdown-prog/G2d/commit/5df5b1b095d6de18f1e6ed2a48a90fdc5b6363a9) e [ce25a68](https://github.com/Softdown-prog/G2d/commit/ce25a6815694bf9a66754d71ca0880df2627f476) | Requisitos de consistência visual: câmera, ângulo, escala, luz, sombra, PNG e progressão de edifícios. Não demonstram implementação do Blender. |
| 26/08/2026 | [Worldgame / Terranium · bc813cd](https://github.com/Softdown-prog/2d2/commit/bc813cd4839067099af5aa4110a82b105a57e8fd) | Primeiro conjunto versionado com arquivos de personagem, folhas de caminhada e montaria, manifestos por direção e motor de jogo. |
| 26–28/08/2026 | [Sprite Tool externa citada](https://github.com/Softdown-prog/2d2/blob/bc813cd4839067099af5aa4110a82b105a57e8fd/tools/README.md) e [revisão 098ab91](https://github.com/Softdown-prog/2d2/commit/098ab91a53ee551137ce9e7dedca5463ff93fcb7) | Ferramenta Python de produção de assets separada do motor C++/SDL3, com referência aos JSON de animação. Código externo e backend não recuperados. |
| 29/08/2026 | [Worldgame · eb7db5d](https://github.com/Softdown-prog/2d2/commit/eb7db5d9d12d3a2757fd03c8abb479f73797e1ab) | Expansão da jogabilidade e revisão dos quadros de animação. O estudo detalhado compara 136 PNGs e 17 manifestos na revisão final de agosto. |
| 30/08/2026 | [Origem dos requisitos](origem-prompts-pipeline.md#1-agosto-o-problema-original-do-terranium) e [árvore histórica do Terranium](https://github.com/Softdown-prog/2d2/tree/a2ad28e6acec3e905d36a331c7b7a47dde54464c) | Proposta de animação com representação 3D intermediária, rig, câmera e render 2D às 16h52–16h56; às 21h48, relato de dificuldade na conversão. O backend da tentativa não está identificado. |
| 05/09/2026 | [Sessões históricas recuperadas](origem-prompts-pipeline.md#2-setembro-do-teste-de-personagem-à-fábrica-de-sprites) | Pedido explícito de uso do Blender com Codex às 10h03; inspeção do PC Windows às 10h28 sem instalação detectada; às 11h39 primeiro render relatado e às 12h37 avaliação de três renders de cafeteria. Ainda não foram associados os arquivos originais e logs. |
| 14/09/2026 | [tools_python · 01604c5](https://github.com/Softdown-prog/tools_python/commit/01604c5da353ec6606271a5e60e0046fd6ac268b) | Ferramentas de máscaras indexadas e transições de terreno: variar regiões preservando partes independentes da arte. |
| 19/09/2026 | [City Horizon · d1c3c8a](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) | Formalização versionada do orquestrador Blender (não o início da pesquisa) por contrato JSON: execução sem interface, quatro direções, pós-processamento, validação e relatório de produção. |
| 24/09/2026 | [City Horizon · 4a85051](https://github.com/Softdown-prog/City-horizon-/commit/4a850511043015d8f85f634c89f4cc656a4eb284) | Candidato de caminhada em quatro direções mantendo a identidade do visitante. O estudo registra as limitações de articulação da arte plana. |
| 29/09/2026 | [City Horizon · 8dd9ac3](https://github.com/Softdown-prog/City-horizon-/commit/8dd9ac327dfc8067fdbe10b7b23b1828af5219b3) | Orquestrador do CH Audio Lab V1, ampliando o trabalho de autoria para som. |
| 01/10/2026 | [A7 Forge 2D · ecd77b1](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836) | Separação do Forge a partir do City Horizon. O [estudo por hashes](03-transferencia.md) identifica 14 arquivos comuns, incluindo poses, imagens e teste de rig. |
| 03/10/2026 | [CH Blender · 76172a8](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | Migração para repositório próprio: CLI, workers, receitas, contratos e verificações; produção independente do jogo. |
| 06/10/2026 | [A7 Forge · 78bbe70](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb) | Gerador de animação de personagens diretamente na grade de pixels, distinguindo geração de poses do empacotamento de quadros. |
| 29/10/2026 | [Terrania: Origins · 7aedc09](https://github.com/Softdown-prog/Terrania/commit/7aedc099cb1debadb0d730bf8b1c0998bfa80924) | Novo RPG em Canvas 2D procedural, com plano de reaproveitamento seletivo dos conceitos do Terranium. A revisão inicial inclui multiplayer experimental, não uma afirmação sobre a versão atual. |
| 06/12/2026 | [A7 Forge · 39c24a1](https://github.com/Softdown-prog/A7-forge-2D-/commit/39c24a19599c048a53f6191d063b0aaf27ca9209) | Piloto de caminhada procedural do pirata: vínculo entre partes volumétricas e articulações. |
| 10/12/2026 | [A7 Dataset · 5044e88](https://github.com/Softdown-prog/A7-dataset-/commit/5044e8827dbe9de52a8a2e87367fb5bb2357cb64) | Fundamentos geométricos em Canvas, gerador e solicitação explícita de lote de mil exemplos com verificação. |
| 12/12/2026 | [CH Blender · 499f103](https://github.com/Softdown-prog/Ch_blender/commit/499f1031f34482027db1c598c24830302a766dc1) | Exportação de GIF de revisão da caminhada a partir da folha V2 candidata, sem renderizá-la novamente. |
| 15/12/2026 | [A7 Forge · bb8b6fc](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) | Piloto CPU do operador A7 para propor mudanças em NPCs e revisar saídas do CH Blender, com código, configuração e testes. |
| 16/12/2026 | [Terrania · d636463](https://github.com/Softdown-prog/Terrania/commit/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6) | Integração da caminhada pré-renderizada do Urso das Cavernas, com 104 quadros em oito direções e cavaleiro separado. O [estudo de produção](13-ch-blender.md) liga a receita, relatório, spritesheet e configuração do jogo. |

## O percurso em uma frase

A pesquisa partiu de necessidades concretas dos jogos: desenhar e animar personagens consistentes; evoluiu para motores de autoria editáveis, produção procedural 2D/3D, controle de câmera e materiais, exportação e validação; posteriormente incorporou datasets geométricos e experimentos de um operador capaz de propor e revisar operações.

A documentação preserva também as tentativas que falharam, as correções, a origem dos arquivos e as limitações dos pilotos. A linha do tempo sintetiza o desenvolvimento registrado nos projetos da Softdown; não atribui a ela, por semelhança ou coincidência de datas, a implementação de produtos externos. Os registros de Git foram consultados por leitura, sem reexecutar testes ou renderizações nesta revisão.
