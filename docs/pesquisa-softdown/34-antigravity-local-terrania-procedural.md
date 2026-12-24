# 34 — Antigravity local: gráficos e animações procedurais do Terrania

**Coleta:** 23/12/2026, horário de Brasília. **Revisão histórica principal:** 07/11/2026, 21h29min47s BRT (08/11, 00h29min47s UTC).

## 1. Recuperação local e limites

O aplicativo Antigravity instalado no computador foi localizado e consultado em modo de leitura. A lista visível continha sete sessões, incluindo:

- **Sprite Frame Validator JS** — sessão remota já detalhada no [capítulo 23](23-antigravity-terrania-ch-blender.md); não duplicar seu conteúdo na contagem.
- **Procedural Game Graphics And Animation Improvement** — sessão adicional, com indicador de paginação mostrando 50 de 743 entradas. Foi aberta nesta coleta.
- **Commit De Projeto Local** — sessão encontrada, conteúdo ainda não recuperado.
- **Construindo Missão Da Hidrelétrica** — sessão encontrada, conteúdo ainda não recuperado.

As três sessões restantes tinham títulos genéricos e conteúdo não recuperado. A data relativa da sessão de gráficos era de aproximadamente um mês; a correspondência no GitHub, abaixo, fornece data precisa para o código. O total de 743 indica o contador exibido pelo aplicativo, não 743 mensagens lidas ou provas únicas. A leitura integral ficou pendente de autorização de acesso ao aplicativo; não houve contorno do bloqueio. Os arquivos locais e as sessões originais não foram alterados.

## 2. Correspondência verificada: código exibido no Antigravity × GitHub

A sessão aberta exibia o painel de revisão com `src/render/draw.ts`, marcado como adição de 129 linhas. A parte visível continha as mesmas primitivas e trechos de implementação encontrados no arquivo do [commit original fc4d579](https://github.com/Softdown-prog/Terrania/commit/fc4d579df6c0e856d0059a36609986cb46ff90f5):

- cabeçalho de primitivas compartilhadas sem imagens ou DOM na importação;
- constantes e funções `TAU`, `clamp01`, `lerp`, `smoothstep`, `easeOutBack` e `ellipse`;
- conversão hexadecimal, cache de mistura cromática, quantização em 32 intervalos e limpeza do cache acima de 4.000 entradas.

A comparação dos trechos visíveis é direta; não foi possível calcular o hash do arquivo local completo. O arquivo integral do GitHub foi recuperado e seu identificador de blob fixado no inventário. A combinação entre o painel e o objeto Git confirma que o código em análise na sessão pertence àquela linha de desenvolvimento do Terrania.

### Histórico de integração

| Data UTC | Revisão | Registro |
|---|---|---|
| 08/11 00:29:47 | [fc4d579](https://github.com/Softdown-prog/Terrania/commit/fc4d579df6c0e856d0059a36609986cb46ff90f5) | WIP de gráficos procedurais e melhoria de animação, 11 arquivos alterados. |
| 08/11 00:50:14 | [50d42e9](https://github.com/Softdown-prog/Terrania/commit/50d42e98d6471445e4a6296cba032f0626a2f450) | Integração do [PR #75](https://github.com/Softdown-prog/Terrania/pull/75), com os mesmos 11 arquivos. |
| 08/11 00:53:08 | [099975e](https://github.com/Softdown-prog/Terrania/commit/099975ef63d48b6872b3994e86a822199c81172c) | Integração da revisão complementar [PR #74](https://github.com/Softdown-prog/Terrania/pull/74), documentação e testes. |

Todos os horários acima correspondem a 07/11 à noite em Brasília. O corpo do PR #74 atribui expressamente o trabalho original da branch recuperada ao Claude Code; a sessão Antigravity permite documentar uma revisão do mesmo código. São fontes complementares do trabalho do projeto, não atribuição exclusiva a um assistente. O PR inclui teste de passada, poses do Slime, piscada, suavização e fim do golpe, mais correção de rastro de espada que persistia com tempo de ataque zero. O PR #73 foi descrito como duplicado parcial.

### Estado dos testes na época

O PR #74 registrou aprovação parcial de arquitetura, typecheck, testes e build; a verificação integral ainda estava em curso no texto do PR. As execuções históricas de push consultadas mostram:

- Merge #75: [verificação 42431574649](https://github.com/Softdown-prog/Terrania/actions/runs/42431574649) e [publicação 42431574618](https://github.com/Softdown-prog/Terrania/actions/runs/42431574618), ambas com falha.
- Merge #74: [publicação 42431799230](https://github.com/Softdown-prog/Terrania/actions/runs/42431799230) com sucesso; [verificação 42431799404](https://github.com/Softdown-prog/Terrania/actions/runs/42431799404) com falha.

Não se confunde merge, publicação ou existência do código com aprovação integral. Não foram rodados testes novos nesta auditoria.

## 3. Inventário dos 11 módulos recuperados

A revisão histórica contém 2.687 linhas nos 11 arquivos recuperados (contagem de linhas sem quebra final). A coluna de SHA é o identificador Git do conteúdo, não um hash SHA-256 calculado no PC.

| Arquivo original | SHA do blob Git | Linhas | Função verificada no código |
|---|---|---:|---|
| [src/render/Effects.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/Effects.ts) | `17c06e3ed4585924f8284c826dea19f984f6f0fd` | 284 | Feedback visual descartável e limitado; PRNG determinístico, poeira sincronizada com passos, faíscas, manchas e animações de impacto; não aplica dano. |
| [src/render/WorldRenderer.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/WorldRenderer.ts) | `ae4e4104bcc05ec3ba7c956fdd2540f359fbb239` | 186 | Cache de terreno limitado por LRU, objetos e atores ordenados por profundidade, espuma e ondulações animadas. |
| [src/render/actors.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/actors.ts) | `f9918351dceb662b5cabbe6fb22263c1804b71d3` | 558 | Herói montado por partes, pernas articuladas, capa ordenada por profundidade, equipamentos e trajetória de espada; poses e feedback do Slime. |
| [src/render/animation.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/animation.ts) | `47f32a745612bb73f5783812802422f64758bbd9` | 95 | Matemática independente de Canvas: ciclo de marcha, passo, elevação dos pés, balanço dos braços, piscadas, suavização e expressões do Slime. |
| [src/render/draw.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/draw.ts) | `3169a47ba0353a2781c283c353eec36470046e97` | 129 | Primitivas reutilizáveis de Canvas 2D, curvas de interpolação, paleta quantizada, cache de mistura, sombra radial e segmentos arredondados. |
| [src/render/heroPose.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/heroPose.ts) | `922d4ce450fd1b544c8db397f7d99c4815726546` | 52 | Ângulo e rastro da espada, avanço corporal e intensidade de impacto. |
| [src/render/interior.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/interior.ts) | `41a479d6956d0f40607e95cfe6570ab661caeb1d` | 188 | Mobília, tábuas, janelas, iluminação, tapete, decoração própria e colisões da simulação como referência. |
| [src/render/npcs.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/npcs.ts) | `0994e00649b3127f1b9ee7dc6461c7e1f37faa97` | 204 | Aparência individual, adereços conforme o NPC e desenho de personagem em partes. |
| [src/render/scenery.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/scenery.ts) | `eec23d47016bedeb3a610a5cad86a3dd41513184` | 456 | Cache de sprites gerados por código, árvores, pinheiros, rochas, casas, arcos, placas e fogo procedurais. |
| [src/render/terrain.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/render/terrain.ts) | `6ce820252fda589725f3d2fd1acc9d719c4363f4` | 276 | Ruído em escalas múltiplas, margens de água, microdetalhes e rasterização única por chunk com vizinhança global. |
| [src/ui/CanvasScene.ts](https://github.com/Softdown-prog/Terrania/blob/fc4d579df6c0e856d0059a36609986cb46ff90f5/src/ui/CanvasScene.ts) | `a7aece4bf04e4fe9aee97dd4fa35f8c77fcea549` | 259 | Render compartilhado entre jogo e prévias, gel procedural, marca de toque, alvo de combate, partículas, adaptação de viewport e câmera. |

### Fluxo técnico documentado

Dados do mundo e entidades → primitivas e geometria procedurais → paleta, materiais, animação matemática e poses → rasterização/cache por chunk ou objeto → ordenação de cenário e personagens → efeitos de apresentação e Canvas para jogo/prévia.

O código separa matemática e apresentação das regras do jogo. A revisão documenta a evolução do pipeline 2D do Terrania em novembro, inclusive ferramentas de desenho, animação, terreno, componentes gráficos e avaliação. Essa data precede em 44 dias o anúncio de 21/12/2026, usando datas civis de Brasília.

A relação com os demais trabalhos está registrada em [22 — origem procedural](22-origem-procedural-ch-blender.md), [24 — pipelines integrados](24-pipelines-integrados-softdown.md) e [29 — animação e terrenos](29-codex-nuvem-animacao-mascaras-terrenos.md).

## 4. Infraestrutura de validação observada

O trecho final da conversa local registrava configuração e reinício de um runner Windows para Terrania, relatando verificação de integridade do pacote, execução por tarefa agendada e status operacional no momento. Esses relatos não foram reexecutados.

Como contexto independente, há três revisões do GitHub em 10/11/2026 sobre a migração de 11 fluxos de validação para runner próprio:
- [e48b8c5](https://github.com/Softdown-prog/Terrania/commit/e48b8c58d246449f8616f8fc1a06e5ceaf53e4b0), 23:08:05 UTC; documentação [ADR 0030](https://github.com/Softdown-prog/Terrania/blob/e48b8c58d246449f8616f8fc1a06e5ceaf53e4b0/docs/adr/0030-runner-proprio-no-github-actions.md).
- [3a3f991](https://github.com/Softdown-prog/Terrania/commit/3a3f9910931a88c4fe015edaf2a18e2bbb90b7a5), 23:16:24 UTC; merge #145.
- [a4644cb](https://github.com/Softdown-prog/Terrania/commit/a4644cb1307232420753567c5663d71e3fe95027), 23:32:15 UTC; reversão desse merge.

A existência da reversão impede interpretar aquela migração como uma instalação permanente. Os registros do aplicativo não têm data absoluta recuperada e não permitem atribuir a instalação local a uma dessas revisões específicas.

## 5. Preservação e próximas fontes

Foram fixados nesta coleta seis commits públicos e os 11 blobs do código, dois PRs de integração gráfica e quatro execuções históricas. Os registros podem se sobrepor aos capítulos anteriores; não devem ser simplesmente somados à contagem de revisões únicas sem deduplicação.

Faltam carregar as entradas antigas da sessão de 743 itens, examinar as outras sessões locais e a segunda conta Antigravity autorizada pelo titular, recuperar anexos relevantes e preservar os originais privadamente. O presente documento registra fatos observados e revisões Git, sem reproduzir conversas privadas, caminhos pessoais, nomes de máquina, credenciais ou tokens.
