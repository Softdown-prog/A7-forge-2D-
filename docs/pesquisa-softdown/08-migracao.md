# Terranium e Terrania, dois projetos ligados por uma decisão

[Índice](README.md) · [Sessões](06-sessoes.md)

Em 29/10/2026 às 14h13, a conversa propôs reaproveitar ideias do RPG em um jogo para navegador. Às 14h57, o [commit de abertura](https://github.com/Softdown-prog/Terrania/commit/7aedc099cb1debadb0d730bf8b1c0998bfa80924) registra o [plano de migração](https://github.com/Softdown-prog/Terrania/blob/7aedc099cb1debadb0d730bf8b1c0998bfa80924/docs/MIGRACAO_TERRANIUM.md) e o código inicial de Terrania. Esses horários delimitam dois registros, sem medir o tempo total de desenvolvimento.

| Questão | Terranium em agosto | Terrania no primeiro commit |
|---|---|---|
| Como escolher a vista? | O jogo procura o arquivo da direção e do estado do herói. | A função renderHero calcula um ângulo com atan2 a partir de faceY e faceX e gira o contexto. |
| De onde vem a passada? | Uma lista de PNGs descreve a sequência e o manifesto informa a frequência. | A função usa o seno de walkTime multiplicado por três. Um retângulo avança enquanto o outro recua. |
| Como adaptar o projeto? | Motor nativo C++20, SDL3, dados em arquivos e integração Lua. | O plano escolhe TypeScript e Canvas e prevê revisar as regras aproveitáveis. |
| O que continua como questão de pesquisa? | Alinhar o desenho, a origem e o contato dos pés em cada vista. | Ajustar a amplitude, a direção e o encaixe das camadas geradas por código. |

Compare o [carregamento nativo](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/src/game/Game.cpp) com o [desenho inicial em Canvas](https://github.com/Softdown-prog/Terrania/blob/7aedc099cb1debadb0d730bf8b1c0998bfa80924/src/render/actors.ts). Para experimentar uma passada menor em Canvas, o ponto de partida era a amplitude do seno. No conjunto antigo, trocar apenas os fps altera a duração, mas mantém a distância desenhada entre os pés. Essa diferença liga a exigência artística de agosto a uma escolha técnica de outubro.

A [investigação de Terranium Online](10-terranium-online.md) reúne as sessões de setembro e a comparação com o catálogo de dezembro.

## Como situar os demais projetos

A [retrospectiva de setembro](06-sessoes.md) coloca City Horizon depois das dificuldades do RPG. A [comparação entre City Horizon e Forge](03-transferencia.md) demonstra arquivos comuns nesses dois projetos. Para Terranium e Terrania, o documento de outubro comprova a intenção de reaproveitar conceitos seletivamente. São relações distintas.

O repositório vizinho [G2d](https://github.com/Softdown-prog/G2d/tree/43fefe5c4a9a3c40542836f15bce7242651adb03) documenta um jogo de estratégia com cidades e o cliente nativo de Aurora. Foi consultado como possível pista pela proximidade de data e nome. Ainda falta uma fonte que o identifique como a tentativa online do Terranium.

Em dezembro, [o caso da montaria de Terrania](02-repositorios.md) volta a usar arte pré-renderizada. Assim, a decisão inicial de evitar as folhas antigas descreve aquela implementação de outubro. Ela não determina a política artística de todas as versões posteriores.
