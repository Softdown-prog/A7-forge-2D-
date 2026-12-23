# 29 — Histórico Codex na nuvem: personagens, máscaras, terrenos e Forge 2D

Levantamento de 23/12/2026. Complementa os capítulos [26](26-codex-historico-local.md), [27](27-codex-inventario-local.csv) e [28](28-ch-blender-legacy-sse2.md).

## Escopo e rastreabilidade

A listagem do histórico Codex na nuvem retornou 111 sessões ativas, incluindo sessões do ChatGPT Work registradas como Codex. Das 61 mais antigas (27/08 a 14/10), a leitura inicial retornou turnos em 17; 44 não expuseram turnos. Nesta passagem foram paginadas integralmente cinco sessões relevantes, com 277 turnos retornados. Os horários abaixo são os de início dos turnos; não representam necessariamente o instante de conclusão da tarefa. Eventos Git foram verificados separadamente.

| Referência | Período UTC | Turnos | Tema |
|---|---|---:|---|
| N01 | 28–29/08 | 69 | Ferrúria, Yeti, Hero, addons, câmera e caminhada |
| N02 | 30/08 | 35 | Muscórnio, padrão de câmera, motor de animação e mapas |
| N03 | 31/08–05/09 | 131 | Máscaras, paletas, assets, escala e início do city builder |
| N04 | 19–20/09 | 34 | Runner Blender, água pré-renderizada, autotiles e Map Forge |
| N05 | 03/10 | 8 | Auditoria City Horizon, CH Blender e A7 Forge 2D |

Acesso somente leitura aos históricos. Não foram baixados os anexos, nem reproduzidos os arquivos das conversas; alguns itens podem estar truncados. As referências públicas abaixo são commits e execuções originais, não novas provas criadas retroativamente.

## 1. Agosto: decisões de animação e câmera

- **28/08, 17:38:18 BRT (20:38:18 UTC), N01**: solicita correção de oito frames para Leste. O agente relata a sequência e o responsável rejeita a locomoção às 18:25:53 (21:25:53 UTC): personagem arrastava os pés, braços/pernas não se movimentavam suficientemente e partes de células adjacentes invadiam quadros.
- **18:29:51 BRT (21:29:51 UTC)**: o responsável afirma que está ajustando sua própria ferramenta de animação com Codex; decide não aproveitar cegamente frames inadequados. A conversa distingue recorte/alinhamento do trabalho de criar poses realmente diferentes.
- **18:49:46 BRT (21:49:46 UTC)**: ao apresentar Ferrúria, o agente descreve uma interface em funcionamento com grade 4×2, prévia em loop a 12 FPS, ajuste de transparência, tolerância 24, ponto de origem e seleção individual. É observação histórica relatada, não uma inspeção atual da captura.
- **19:30:41 BRT (22:30:41 UTC)**: o responsável pede um dossiê técnico de movimentos de caminhada nas quatro direções. O texto histórico define estabilidade do apoio, proporções consistentes, recorte/exportação e rejeição de deslizamento ou salto.
- **29/08, 00:09:27 BRT (03:09:27 UTC)**: define Hero base, addon 1 e addon 2 (capa, espada e acessórios na versão completa), cada variante nas quatro direções; mantém a identidade visual.
- **29/08, 13:23:32–13:41:45 BRT (16:23:32–16:41:45 UTC)**: questiona se sprites precisam nascer na perspectiva final. Rejeita a diagonal axonométrica e determina quatro orientações cardeais vistas de cima, em vez de corrigir por inclinação de uma figura pronta.
- **29/08, 12:27:03 BRT (15:27:03 UTC)**: debate Yeti com ataque físico e efeito glacial independente da animação; o efeito é abstraído do sprite de personagem para movimentação pelo motor.
- **29/08, 22:34:01 BRT (30/08 01:34:01 UTC), N02**: exige Muscórnio top-down, 90°, quatro direções sem texto/fundo; são relatados 32 frames, oito por direção. O responsável rejeita o erro de perspectiva e revisita a grade compatível com a ferramenta, demonstrando a iteração e não uma aprovação automática.
- **30/08, 10:39:51 BRT (13:39:51 UTC)**: pede para substituir referências isométricas no README do 2d2 pelo top-down 2D reto de 90°. [O commit bcfffb8](https://github.com/Softdown-prog/2d2/commit/bcfffb84c87e4bb270f7f7482754763e22f35403), de 10:41:59 BRT, confirma essa revisão.
- **30/08, 10:47:06 BRT (13:47:06 UTC)**: pesquisa de organização de mapa grande em JSON por chunks, mundo/região/chunks e conteúdo carregado sob demanda. É uma decisão de arquitetura discutida, não confirmação de implantação naquela data.
- **30/08, 16:18:37 BRT (19:18:37 UTC)**: pede menos balanço dos braços nas direções laterais, preservando maior movimento em Norte/Sul; a ferramenta de imagens reporta limite, não gera novo arquivo. A especificação permanece registrada.

## 2. Agosto: máscara de cores separada da animação

N03 é particularmente relevante para a origem do pipeline de personalização:

| BRT em 31/08 | UTC | Decisão/resultado registrado |
|---|---|---|
| 01:27:27 | 04:27:27 | Responsável pergunta se uma máscara separada permitiria aplicar cor sobre a spritesheet. |
| 01:35:18 | 04:35:18 | Solicita demonstração no Hero base para mudar cor da roupa sem alterar a identidade. |
| 01:40:48 | 04:40:48 | Define-se máscara alinhada aos 32 frames: vermelho para túnica, verde para calça, azul para detalhe; áreas fixas transparentes. |
| 01:44:39 | 04:44:39 | Demonstração relatada, não arquivo de produção; ainda requer alpha correto nas áreas fixas. |
| 01:52:39 | 04:52:39 | Confirma a regra de substituição seletiva mediante paleta. |
| 01:54:46 | 04:54:46 | Responsável propõe criar a máscara a partir da animação existente na ferramenta, sem perder alinhamento/ajustes realizados. |
| 01:57:39 | 04:57:39 | Questiona a diferença da máscara alpha em P&B da sua ferramenta Python; distingue alpha de zonas RGB. |
| 02:05:20 | 05:05:20 | Discute armazenamento de paletas por índices/JSON e aplicação seletiva pelo motor C++/SDL3. |

Em 01/09, 14:14:06 BRT (17:14:06 UTC), a conversa define recorte e exportação da máscara na mesma grade, pivô, ordem e dimensão da animação de roupa. Esse histórico explica por que as máscaras ganharam importância no CH Blender e Terrania e registra a pesquisa anterior à implementação posterior. A conversa não prova que todos os recursos já estavam implementados em agosto.

## 3. Setembro: do protótipo visual ao pipeline de produção

Em N03, nos dias 04–05/09, o responsável direciona outro jogo com câmera própria, distinta do RPG. Rejeita tiles top-down retos para city builder isométrico; exige consistência de projeção e ausência de halo. Às 08:37:39 BRT de 05/09 (11:37:39 UTC), o briefing fecha projeção ortográfica em 45° e ~35,264° (planejamento da época), tiles em losango 2:1, PNG com transparência e ferramentas Python para remoção de fundo/bordas. O contrato do CH Blender posteriormente passou a 45°/30°: são marcos distintos, não erro de cronologia.

N04 registra 19/09, 14:11:35 BRT (17:11:35 UTC), auditoria pedida do pipeline: versão Blender 4.2.3 headless, CH_CAMERA_V1, quatro rotações, luz fixa, PNG RGBA, sombra, pós-processamento, atlas e validação. O runner não encaminhava os argumentos obrigatórios de configuração e studio; commit [1dc6023](https://github.com/Softdown-prog/City-horizon-/commit/1dc60237385428cdb018a5d2b9552afbaf281197) corrige a orquestração, adiciona fingerprint/promoção controlada, valida posicionamento em terreno/calçada/rua, unifica câmera 45°/30° e formaliza o catálogo de personagens 8×8 (64 quadros).

A validação de animação inicialmente foi relaxada de 24 para 32 px após falha do gate (ee6a3d1). Em seguida o responsável dirige a correção do rig, em vez de aceitar a tolerância maior: b9cd242 restaura seis poses distintas e limite 24 px, reduz passada de 23° para 18° e balanço dos braços de 18° para 12°.

### Água: decisão explícita do responsável

**19/09 às 17:17:36 BRT (20:17:36 UTC)**: diante de uma prévia procedural que não estava no motor, o responsável determina que o material passe primeiro pelo Blender, com fonte 3D, pré-render e saída 2D. A implementação em 1b624ec cria superfícies profunda e rasa, plano com micro-ondulação, quatro variantes por profundidade, oito PNGs 128×64 RGBA em losango. 2223bc1 corrige o gate. A seguir, shaders e postprocess foram iterados com Caustics Voronoi 4D, loop de oito frames, plano Z=0, remoção de sombra e halo. Não se confundem resultados de cada revisão: após rejeições visuais, o shader passa a campos turquesa suaves de Noise 4D sem bump.

Em 19/09 às 18:18:48 BRT (21:18:48 UTC), o agente registra [captura 2×2 no Map Forge](https://github.com/Softdown-prog/City-horizon-/actions/runs/35470064503); o job capture foi verificado como concluído com sucesso. Em 20/09, 09:15:08 BRT (12:15:08 UTC), o agente relata o gerador de caminhos de terra isométricos: 16 tiles, conexões ponta/reta/curva/T/cruzamento, semântica pedonal separada da rua. Commit 95cb8c5 confirma fonte e PNGs; 1452b66 acrescenta a base sob os sprites que corrige a emenda. 22406e6 classifica 18 amostras em nove famílias, sem integrar os pixels de referência como assets do jogo.

## 4. Outubro: auditorias e evolução do Forge

Em 03/10, N05 analisa City Horizon no commit 1df339f, identifica desacoplamento do heightfield e renderer efetivo e divergência MapForge/runtime. Na iteração seguinte, registra correções de deformação de imagem, corte nas quatro vistas, validação de footprint, partes e identidade de jobs, materiais, proxy e proveniência de cada receita. 23 testes e 68 combinações direção/pose foram relatados. Em 9f1701e, 33 testes, diagnóstico de 64 frames e bake cor/sombra/máscara foram reportados; o código confirma expansão de validação e exportação, sem promoção automática.

No mesmo dia, 11adf5b corrige contaminação de alpha, distância de pinceladas e gates por vista. 6266aea melhora flores do ipê amarelo: dourado de 38–42% para 89–93% da copa na mesma configuração, 192 testes históricos relatados. 216de5e detalha raízes e casca mantendo aleatoriedade controlada. 93ca933 amplia desenho semântico a 44 famílias (704 variantes) e publica galeria de 88 estilos; 225 testes reportados. São estudos históricos e seus resultados publicados, não uma nova homologação.

Execuções conferidas nesta coleta:
- [Tree Bake 35464827461](https://github.com/Softdown-prog/City-horizon-/actions/runs/35464827461): bake-tree, success.
- [Map Forge 35470064503](https://github.com/Softdown-prog/City-horizon-/actions/runs/35470064503): capture, success.
- [A7 37124493528](https://github.com/Softdown-prog/A7-forge-2D-/actions/runs/37124493528): validate, success.

## 5. Índice dos 24 commits conferidos

Horário de autoria informado pelo GitHub, UTC e BRT. O horário do início da conversa pode anteceder a revisão do código.

| BRT | UTC | Repositório | Revisão | Alteração |
|---|---|---|---|---|
| 2026-08-30 10:41:59 | 2026-08-30T13:41:59Z | 2d2 | [bcfffb8](https://github.com/Softdown-prog/2d2/commit/bcfffb84c87e4bb270f7f7482754763e22f35403) | docs: corrigir visão para top-down 2D |
| 2026-09-19 14:22:13 | 2026-09-19T17:22:13Z | City-horizon- | [1dc6023](https://github.com/Softdown-prog/City-horizon-/commit/1dc60237385428cdb018a5d2b9552afbaf281197) | Complete Blender asset production pipeline |
| 2026-09-19 15:04:22 | 2026-09-19T18:04:22Z | City-horizon- | [ee6a3d1](https://github.com/Softdown-prog/City-horizon-/commit/ee6a3d1d41e5f49648a5604a25e78d9cab545ee1) | Allow controlled visitor walk silhouette variation |
| 2026-09-19 15:10:16 | 2026-09-19T18:10:16Z | City-horizon- | [b9cd242](https://github.com/Softdown-prog/City-horizon-/commit/b9cd2421fb4b30ca9677026d7a5d7b1b7a324bda) | Tighten visitor walk rig and restore strict validation |
| 2026-09-19 16:35:40 | 2026-09-19T19:35:40Z | City-horizon- | [1df3ab6](https://github.com/Softdown-prog/City-horizon-/commit/1df3ab6e90a9d90b94d58ec3148fa258e1fb2e0f) | Refine broadleaf tree crown and trunk |
| 2026-09-19 17:26:43 | 2026-09-19T20:26:43Z | City-horizon- | [1b624ec](https://github.com/Softdown-prog/City-horizon-/commit/1b624ecbcdc89fe0ac4345872363daaa215a4a61) | Add Blender water surface tile bake |
| 2026-09-19 17:37:56 | 2026-09-19T20:37:56Z | City-horizon- | [2223bc1](https://github.com/Softdown-prog/City-horizon-/commit/2223bc19c28697b8a8414a092b14743d626c5a24) | Fix water tile export gate |
| 2026-09-19 18:11:39 | 2026-09-19T21:11:39Z | City-horizon- | [19dbc1f](https://github.com/Softdown-prog/City-horizon-/commit/19dbc1f6ce817d043d3706118c257ed266e2c687) | Add classic Zoo Tycoon water shader |
| 2026-09-19 18:12:03 | 2026-09-19T21:12:03Z | City-horizon- | [b8d68ad](https://github.com/Softdown-prog/City-horizon-/commit/b8d68ad3f4f3fe091176a58024091303e7747846) | Animate classic water caustics on an eight-frame loop |
| 2026-09-19 18:12:13 | 2026-09-19T21:12:13Z | City-horizon- | [c458c8e](https://github.com/Softdown-prog/City-horizon-/commit/c458c8ecdec99f26b57291702e992801a0e71000) | Use classic water shader for deep surface |
| 2026-09-19 18:12:14 | 2026-09-19T21:12:14Z | City-horizon- | [39d6cf4](https://github.com/Softdown-prog/City-horizon-/commit/39d6cf447c6f801face2e9fa0c23954580b1d43b) | Use classic water shader for shallow surface |
| 2026-09-19 18:12:34 | 2026-09-19T21:12:34Z | City-horizon- | [19160f2](https://github.com/Softdown-prog/City-horizon-/commit/19160f23bdd24f0d30c2da9e06babed38f6c9fef) | Disable water shadows and edge halos in postprocess |
| 2026-09-19 18:29:34 | 2026-09-19T21:29:34Z | City-horizon- | [d1037fa](https://github.com/Softdown-prog/City-horizon-/commit/d1037fa60ad87e4985a70abc7d78e559b5c8b78f) | Strengthen classic water caustics for downsample |
| 2026-09-19 18:54:36 | 2026-09-19T21:54:36Z | City-horizon- | [f595944](https://github.com/Softdown-prog/City-horizon-/commit/f59594458477842737c9effa0caa1322e2802cfe) | Soften water caustics and remove granular shader noise |
| 2026-09-20 08:23:22 | 2026-09-20T11:23:22Z | City-horizon- | [6f0b3a8](https://github.com/Softdown-prog/City-horizon-/commit/6f0b3a8f264ff32d5253343aa072c4bac20085d3) | Use soft turquoise water texture fields |
| 2026-09-20 09:30:07 | 2026-09-20T12:30:07Z | City-horizon- | [95cb8c5](https://github.com/Softdown-prog/City-horizon-/commit/95cb8c51c57586b41f71ab7cf8f41ab518a9be26) | assets: add connected dirt path autotile family |
| 2026-09-20 09:45:08 | 2026-09-20T12:45:08Z | City-horizon- | [1452b66](https://github.com/Softdown-prog/City-horizon-/commit/1452b66b11c0fbd8dc2a2c2bacdd41021041eb84) | fix: eliminate dirt path tile seam underlay |
| 2026-09-20 10:04:38 | 2026-09-20T13:04:38Z | City-horizon- | [22406e6](https://github.com/Softdown-prog/City-horizon-/commit/22406e601db764f7874de8d4ed8f1b7356c1f446) | assets: classify terrain reference tile families |
| 2026-10-03 06:30:09 | 2026-10-03T09:30:09Z | City-horizon- | [1df339f](https://github.com/Softdown-prog/City-horizon-/commit/1df339fe017e42d66bae2aafc7c71c29600f204b) | mapforge: rebuild Flame proof as real coaster layout |
| 2026-10-03 09:20:38 | 2026-10-03T12:20:38Z | City-horizon- | [9f1701e](https://github.com/Softdown-prog/City-horizon-/commit/9f1701e92ea4f7b4e427a6a23ac6459dca2f66ea) | ch blender: validate source pixels and repair character export quality |
| 2026-10-03 09:56:10 | 2026-10-03T12:56:10Z | A7-forge-2D- | [11adf5b](https://github.com/Softdown-prog/A7-forge-2D-/commit/11adf5b116c6d0cf067acf8f6047213758376871) | fix(forge): preserve alpha edges and enforce per-view quality gates |
| 2026-10-03 10:46:16 | 2026-10-03T13:46:16Z | A7-forge-2D- | [6266aea](https://github.com/Softdown-prog/A7-forge-2D-/commit/6266aea4412ce01ceba712b9f128d1e20a38ec37) | Improve flowering plant composition against approved yellow ipe reference |
| 2026-10-03 11:17:18 | 2026-10-03T14:17:18Z | A7-forge-2D- | [216de5e](https://github.com/Softdown-prog/A7-forge-2D-/commit/216de5e6f5f4f054bb5b9f70b6ebf0b13bfd95ce) | Refine tree bark and canonical roots while preserving graph randomness |
| 2026-10-03 12:07:30 | 2026-10-03T15:07:30Z | A7-forge-2D- | [93ca933](https://github.com/Softdown-prog/A7-forge-2D-/commit/93ca9337bb028c2bc0724359dac7e4458e88105a) | Give all 44 gallery families semantic drawings and fix shared scene geometry |

## 6. Continuidade da investigação

Esta passagem estende o acervo do Codex local com a origem das decisões visuais em agosto, a máscara por zonas/materiais, a intervenção no pipeline de setembro e a evolução do núcleo compartilhado em outubro. Dos 111 itens ativos da nuvem, 61 mais antigos foram triados; restam as outras conversas com turnos e as 50 mais recentes para avaliação dirigida. A presença de documentação de decisões, códigos e testes registra a trajetória técnica da Softdown. A origem de implementações externas é uma investigação distinta.
