# 36 — Claude Code: inventário histórico de commits da Softdown

**Coleta:** 23/12/2026 (BRT). **Inventário integral:** [37 — 417 commits com marcadores Claude (CSV)](37-inventario-commits-claude.csv).

## 1. Método e resultado

Foi realizada busca GitHub por `Claude` na organização Softdown-prog e, complementarmente, nos repositórios envolvidos em ferramentas de jogos. A busca foi dividida em intervalos de datas de autoria para evitar o teto de 100 resultados por consulta. O intervalo amplo de dezembro do Terrania atingiu esse teto e foi subdividido em 01–02/12, 03–04/12 e 05/12. Cada subintervalo utilizado retornou menos de 100 entradas. As buscas individuais incluíram City Horizon, Terrania, CH Blender, A7 Forge 2D, Dataset Forge, Lan House Simulator, SoftVideo, G2d e 2d2. A busca por organização também encontrou Painel, um repositório A7 distinto e uma página institucional.

Após união dos resultados e deduplicação por repositório e SHA, foram encontrados 419 resultados. Dois eram commits da documentação comparativa deste próprio dia, que apenas mencionavam Claude; estes foram excluídos. Restaram **417 SHAs distintos com evidência textual de associação ao Claude**:

- **387** com trailer de coautoria Claude e referência de sessão;
- **30** com integração/merge de branch Claude, sem trailer de coautoria nos próprios commits de merge;
- **49** já referenciados (SHA completo ou prefixo correspondente) nos documentos anteriores;
- **368** ainda não localizados no índice documental anterior.

A verificação de duplicidades consultou o conteúdo de **49 arquivos do acervo**, incluindo capítulos, inventários CSV e os dois pares de documentos externos do Dataset Forge e CH Blender, além de uma comparação não indexada. O CSV marca explicitamente os 49 anteriores, para que não sejam somados novamente. A busca pode não recuperar commits sem qualquer referência textual ao Claude, branches excluídas ou históricos de sessões privados; por isso, 417 é o total encontrado sob o critério acima, não um limite universal de contribuições.

**44 objetos Git selecionados** foram também recuperados diretamente por SHA, com lista de arquivos alterados; todos corresponderam às revisões solicitadas. O CSV diferencia essa conferência direta dos demais registros, que foram recuperados pelos metadados públicos da busca GitHub.

## 2. Distribuição por repositório

| Repositório público | Total | Coautoria/sessão | Branch/merge | Já referenciados | Novos no acervo |
|---|---:|---:|---:|---:|---:|
| [landing_page](https://github.com/Softdown-prog/landing_page) | 2 | 1 | 1 | 0 | 2 |
| [a7-forge-2d](https://github.com/Softdown-prog/a7-forge-2d) | 5 | 3 | 2 | 0 | 5 |
| [A7-forge-2D-](https://github.com/Softdown-prog/A7-forge-2D-) | 33 | 22 | 11 | 6 | 27 |
| [Lan-House-Simulator](https://github.com/Softdown-prog/Lan-House-Simulator) | 24 | 16 | 8 | 2 | 22 |
| [Terrania](https://github.com/Softdown-prog/Terrania) | 337 | 332 | 5 | 31 | 306 |
| [Painel](https://github.com/Softdown-prog/Painel) | 5 | 5 | 0 | 0 | 5 |
| [Ch_blender](https://github.com/Softdown-prog/Ch_blender) | 11 | 8 | 3 | 10 | 1 |
| **Total** | **417** | **387** | **30** | **49** | **368** |

O repositório `a7-forge-2d` sem hífen final é distinto de `A7-forge-2D-`; ambos foram confirmados como públicos. Os commits do Lan House Simulator reaparecem em cópias/integrações do projeto em repositórios A7 com SHAs diferentes. Logo, embora sejam objetos Git distintos, não constituem necessariamente 417 inovações ou alterações independentes.

A primeira ocorrência no conjunto é de 20/07/2026 no site institucional (dois commits, sem relação direta com o motor gráfico). Os registros diretamente ligados aos jogos começam em 08/11/2026 nesta busca; o último é de 07/12/2026. O conjunto é anterior ao anúncio de GPT-Ada de 21/12/2026. O Painel é tratado como infraestrutura auxiliar. Os nomes de modelos são rótulos declarados nos trailers, não uma nova autenticação ou validação do conteúdo de sessões privadas.

## 3. Marcos técnicos selecionados: LHS e A7 Forge

- **08/11, 00:22 BRT:** [ed1fbcd1](https://github.com/Softdown-prog/a7-forge-2d/commit/ed1fbcd158b302a556fd567ab9876f8ff004c8f5) registra salão em Canvas na resolução nativa, unidades lógicas fixas de 1000×610, cache raster compartilhado, luz determinada pelo relógio da simulação, janelas dinâmicas e brilho de monitores. [a481107d](https://github.com/Softdown-prog/a7-forge-2d/commit/a481107da334efdcc73dd730b365cd5edb24fdcf) registra o segundo ciclo de acabamento de personagens, mantendo poses, âncoras e hitboxes.
- **08/11, 06:50 BRT:** [63300cc1](https://github.com/Softdown-prog/Lan-House-Simulator/commit/63300cc13d9a127d1d0899b0f119a885f3264423) confirma a refatoração no repositório independente do Lan House; [5b8e8d90](https://github.com/Softdown-prog/A7-forge-2D-/commit/5b8e8d90e9676bc3153ae9c404c7cbeca96cb4fc) documenta a mesma linha de desenvolvimento no Asset Forge. O conteúdo não deve ser contado em dobro como inovação.
- **08/11:** [dcf892a2](https://github.com/Softdown-prog/A7-forge-2D-/commit/dcf892a2c59bc66077dbdb1a4dd2d10a48eb464c) ajusta testes de captura e clique ao novo sistema de coordenadas; [cc1e4eb0](https://github.com/Softdown-prog/A7-forge-2D-/commit/cc1e4eb0b3e3bf1475ddbbc8e2dd57011b2a5fea) registra medições de Chromium headless e cache das camadas de iluminação. [fc873b85](https://github.com/Softdown-prog/A7-forge-2D-/commit/fc873b85c04edbfef2531c7d50228a999f6910a1) vincula emissão dos monitores ao relógio do jogo; [bb2ec023](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb2ec023bb8b256643af7185218c1f6a850745c7) confirma variações de rosto, cabelo e silhueta por direção.
- **08/11:** [be5eb1cf](https://github.com/Softdown-prog/A7-forge-2D-/commit/be5eb1cf0008ac8bbe517b2218d38e517c93b3d5) aprimora balcão, computador CRT, impressora e copiadora de discos sem alterar posições, rotas e economia; [62708483](https://github.com/Softdown-prog/A7-forge-2D-/commit/627084835e9e34e2af7cc99ac8239a0f124603f5) revisa cache de sprites do dono e texturas para reduzir custo por quadro. São implementações de desenho e composição procedural, não imagens coletadas de material externo segundo o escopo desses commits.
- **06/12, 16:14 BRT:** [736b0779](https://github.com/Softdown-prog/A7-forge-2D-/commit/736b07794685ca99dd1b6f81fea51bd99d0c2594) registra auditoria e arquitetura proposta do Procedural Lab, reuso de `plant_structure`, `art_planner` e `critic`, integração contratual com CH Blender e plano de aprovação. [f6e9ad9f](https://github.com/Softdown-prog/A7-forge-2D-/commit/f6e9ad9f4ee22bbbb59917f671f0d3a5303e68c0) confirma a integração pelo PR #139. Trata-se de documentação de proposta E0, não confirmação de implantação completa na data.

## 4. Marcos técnicos selecionados: Terrania e CH Blender

### Arte procedural, iluminação e QA (novembro)

- [a6b0e4ae](https://github.com/Softdown-prog/Terrania/commit/a6b0e4aeb50e8ca748b5611b2ea72fa3e74448d8) (08/11): contrato em nove camadas, rampa de três tons, gravador de operações do Canvas, controle de determinismo e portão de qualidade com teste de mutação; arquivo [CONTRATO_ARTE_PROCEDURAL.md](https://github.com/Softdown-prog/Terrania/blob/a6b0e4aeb50e8ca748b5611b2ea72fa3e74448d8/docs/CONTRATO_ARTE_PROCEDURAL.md).
- [0c1a5975](https://github.com/Softdown-prog/Terrania/commit/0c1a597537c58ad4701bcb6c8fe0175a9e1c69b7) (11/11): Gruta Luminosa, novo estilo visual com paleta, cogumelos, poças e colocação modular, sem alterar colisão e planta.
- [d8ced36c](https://github.com/Softdown-prog/Terrania/commit/d8ced36c9783f1c68da7dd3e73482c8ebbbc6ce0), [ec2a4e82](https://github.com/Softdown-prog/Terrania/commit/ec2a4e8299d1898b3441ea535d0c39ba0889e12c) e [21d7a886](https://github.com/Softdown-prog/Terrania/commit/21d7a886ea354769cc7c7180b87fb3b7820c2ce3) (12–13/11 BRT): campo de altura contínuo da rocha, oclusão nas junções, poças de contorno não repetitivo, variações de cristais/raízes/pedras. As revisões distinguem manipulação de superfície gráfica da simulação do jogo.
- [92bace54](https://github.com/Softdown-prog/Terrania/commit/92bace54718870bdc5823f47df0937e05223bc64) (26/11): extensão do bot QA às cavernas e ao Mago, descrita no próprio commit como solicitada pelo responsável; 24 cavernas, 34 andares e 150 criaturas analisadas, incluindo achado de ilha inalcançável. [b51e2c8b](https://github.com/Softdown-prog/Terrania/commit/b51e2c8b00660f0f0e5cdd46238358525be5c0e6): LightRig unificado, aplicação de luz na silhueta, oclusão de contato, cache limitado de quadros e estados visuais em degraus de animação.

### Pipeline 3D → 2D, receitas, revisão e integração (dezembro)

- [3ac89ce9](https://github.com/Softdown-prog/Terrania/commit/3ac89ce9edd355942878ea29e7a9dae128463d01), [93db90c8](https://github.com/Softdown-prog/Terrania/commit/93db90c8540d03cc3de6ac64a94676cff78a26dd) (05/12): piloto Blender do Gigante de Gelo e registro genérico de sprites 8×3, desenho procedural de reserva, limites de escala e peso.
- [2975f80b](https://github.com/Softdown-prog/Terrania/commit/2975f80bcb02ff4edf2d8675cdbc136d286fdb81), [9c8e409a](https://github.com/Softdown-prog/Terrania/commit/9c8e409acfb8b66e91404050f1291b0f34aaa719): kit Python, estúdio JSON e receita por criatura com materiais, escala e SHA-256; primeiros lotes do Norte. [b0dd2bde](https://github.com/Softdown-prog/Ch_blender/commit/b0dd2bde69cbe99cbb35fda27e0b1ea83f7365cc) alinha o perfil do CH Blender à revisão do Terrania com o lote 2.
- [fdcaca5b](https://github.com/Softdown-prog/Terrania/commit/fdcaca5b5f9c49c500ce16ee97c6372c9382f993) (05/12): lote Centro e vista Oeste renderizada para as 28 criaturas, substituindo espelhamento.
- [5edd69e8](https://github.com/Softdown-prog/Ch_blender/commit/5edd69e81e5af12ced981221cd63a71f29f6a6f0), [c4488874](https://github.com/Softdown-prog/Ch_blender/commit/c44888742d817f04f813cfcd98d3d1595a9d0624) (06/12 UTC): workflow manual de bake de ícones de itens, Blender 5.3 isolado e artefatos comparados por hash; validação PNG sem depender de PIL. O primeiro commit não disparou bake.
- [6f74dfaa](https://github.com/Softdown-prog/Terrania/commit/6f74dfaab0f64b259159cc0820bc1fcc75e2818e): explicita decisão de jogo 2D com arte pré-renderizada no Blender, ADR 0252.
- [e575612b](https://github.com/Softdown-prog/Terrania/commit/e575612bc54d834c302ee1fd5921a2a5401405cd), [d9d2afc7](https://github.com/Softdown-prog/Terrania/commit/d9d2afc72efe6c9677daf15a0c94ae13386eb72f): kit e roster paramétrico de NPCs, seguido de 33 folhas pré-renderizadas, registro e testes. [972a1c65](https://github.com/Softdown-prog/Terrania/commit/972a1c65d7a8c799176602e41c8a9077d4bea816): folha de 82 ícones de inventário com SVG procedural de reserva.
- [647d3672](https://github.com/Softdown-prog/Ch_blender/commit/647d36727ee839f57730a525ef374ff2cd404737): referência de receitas de 43 criaturas e moradores no CH Blender. [5c323bef](https://github.com/Softdown-prog/Terrania/commit/5c323bef0503a026aa72ae4f89a3cfdbf95f77bb): silhuetas diferenciadas, poses e ganchos para CH Blender; [c7f0a97b](https://github.com/Softdown-prog/Ch_blender/commit/c7f0a97b835b63929ef21efc649d132d25069d85): invólucros, receitas, pedidos V2 e execução em lote. [d0c89856](https://github.com/Softdown-prog/Terrania/commit/d0c898565262b312e3f97fbcb234ce8432072ced): instalação de 33 folhas renderizadas no CH Blender com hashes conferidos contra manifesto, segundo o commit. [0dc197e1](https://github.com/Softdown-prog/Ch_blender/commit/0dc197e1f689c5ef19085a960a88a95634850f83): merge do executor canônico V2 com lote de 33/33.
- Os registros do Painel, como [6c6633b7](https://github.com/Softdown-prog/Painel/commit/6c6633b7ad0441c0e8fd2b32af347d5c3abf25ca), documentam correções e auditoria de alinhamento do ambiente de operação. Não são contribuições visuais diretas.

## 5. Amostra de 44 objetos Git verificados diretamente

Todos os seguintes commits retornaram seu SHA completo, mensagem, timestamp e lista de arquivos na consulta direta. Não foram executados testes novos nem baixados todos os artefatos.

| Commit | Repositório | Data UTC | Arquivos retornados | Alteração |
|---|---|---|---:|---|
| [ed1fbcd1](https://github.com/Softdown-prog/a7-forge-2d/commit/ed1fbcd158b302a556fd567ab9876f8ff004c8f5) | a7-forge-2d | 2026-11-08 03:22:34 | 29 | feat(lhs): refatoração gráfica do salão (resolução nativa, luz e acabamento) |
| [a481107d](https://github.com/Softdown-prog/a7-forge-2d/commit/a481107da334efdcc73dd730b365cd5edb24fdcf) | a7-forge-2d | 2026-11-08 03:58:51 | 5 | feat(lhs): ciclo 2 da refatoração gráfica, acabamento dos personagens |
| [5b8e8d90](https://github.com/Softdown-prog/A7-forge-2D-/commit/5b8e8d90e9676bc3153ae9c404c7cbeca96cb4fc) | A7-forge-2D- | 2026-11-08 09:50:21 | 31 | feat(lhs): refatoração gráfica do salão e dos personagens |
| [63300cc1](https://github.com/Softdown-prog/Lan-House-Simulator/commit/63300cc13d9a127d1d0899b0f119a885f3264423) | Lan-House-Simulator | 2026-11-08 09:50:21 | 29 | feat(lhs): refatoração gráfica do salão e dos personagens |
| [dcf892a2](https://github.com/Softdown-prog/A7-forge-2D-/commit/dcf892a2c59bc66077dbdb1a4dd2d10a48eb464c) | A7-forge-2D- | 2026-11-08 09:57:00 | 2 | test(lhs): converter coordenadas do Canvas usando unidades lógicas |
| [cc1e4eb0](https://github.com/Softdown-prog/A7-forge-2D-/commit/cc1e4eb0b3e3bf1475ddbbc8e2dd57011b2a5fea) | A7-forge-2D- | 2026-11-08 10:36:41 | 5 | perf(lhs): reduzir o custo da iluminação e estabilizar capture_scene |
| [fc873b85](https://github.com/Softdown-prog/A7-forge-2D-/commit/fc873b85c04edbfef2531c7d50228a999f6910a1) | A7-forge-2D- | 2026-11-08 12:58:52 | 6 | feat(lhs): monitors brighten as night falls |
| [bb2ec023](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb2ec023bb8b256643af7185218c1f6a850745c7) | A7-forge-2D- | 2026-11-08 14:05:24 | 4 | feat(lhs): character cycle 3 - profile faces, hair from behind, four distinct customers |
| [a6b0e4ae](https://github.com/Softdown-prog/Terrania/commit/a6b0e4aeb50e8ca748b5611b2ea72fa3e74448d8) | Terrania | 2026-11-08 15:00:43 | 16 | feat(qualidade): contrato de arte procedural com portão automático; corrige barra de vida do slime |
| [be5eb1cf](https://github.com/Softdown-prog/A7-forge-2D-/commit/be5eb1cf0008ac8bbe517b2218d38e517c93b3d5) | A7-forge-2D- | 2026-11-08 18:33:11 | 10 | feat(lhs): richer counter for Tony - counter, cashier PC, printer and disc copier |
| [62708483](https://github.com/Softdown-prog/A7-forge-2D-/commit/627084835e9e34e2af7cc99ac8239a0f124603f5) | A7-forge-2D- | 2026-11-08 20:11:19 | 7 | perf(lhs): give the render engine its CPU headroom back (owner sprites, window cache, glow textures) |
| [0c1a5975](https://github.com/Softdown-prog/Terrania/commit/0c1a597537c58ad4701bcb6c8fe0175a9e1c69b7) | Terrania | 2026-11-11 09:45:26 | 22 | Cavernas: Gruta Luminosa, um segundo interior visual sorteado por entrada (ADR 0032) |
| [d8ced36c](https://github.com/Softdown-prog/Terrania/commit/d8ced36c9783f1c68da7dd3e73482c8ebbbc6ce0) | Terrania | 2026-11-13 01:35:30 | 15 | Cavernas, parte 1: rocha contínua no chão, nas paredes e na água (ADR 0051) |
| [ec2a4e82](https://github.com/Softdown-prog/Terrania/commit/ec2a4e8299d1898b3441ea535d0c39ba0889e12c) | Terrania | 2026-11-13 02:23:25 | 18 | Cavernas, parte 2: poças da Gruta Luminosa sem repetição (ADR 0052) |
| [21d7a886](https://github.com/Softdown-prog/Terrania/commit/21d7a886ea354769cc7c7180b87fb3b7820c2ce3) | Terrania | 2026-11-13 07:35:19 | 13 | Cavernas, parte 3: formações maiores e variadas por tema (ADR 0053) |
| [ab8f4016](https://github.com/Softdown-prog/Painel/commit/ab8f40162a93b1c1098bb813276301e9f6744a7f) | Painel | 2026-11-14 21:10:11 | 4 | chore(frontend): regenerate committed JS from TypeScript sources |
| [6c6633b7](https://github.com/Softdown-prog/Painel/commit/6c6633b7ad0441c0e8fd2b32af347d5c3abf25ca) | Painel | 2026-11-14 21:10:30 | 1 | docs(tasks): record alignment audit, fixes and warnings for operator |
| [92bace54](https://github.com/Softdown-prog/Terrania/commit/92bace54718870bdc5823f47df0937e05223bc64) | Terrania | 2026-11-26 10:48:27 | 16 | Bot de QA: cobre cavernas e o Mago, e acha um monstro numa ilha inalcançável |
| [b51e2c8b](https://github.com/Softdown-prog/Terrania/commit/b51e2c8b00660f0f0e5cdd46238358525be5c0e6) | Terrania | 2026-11-26 17:51:12 | 21 | Luz comum e cache de quadros para criaturas e montarias ("quase pré-renderizado") |
| [3ac89ce9](https://github.com/Softdown-prog/Terrania/commit/3ac89ce9edd355942878ea29e7a9dae128463d01) | Terrania | 2026-12-05 13:02:01 | 26 | Piloto 3D: Gigante de Gelo como sprite pré-renderizado (ADR 0224) |
| [93db90c8](https://github.com/Softdown-prog/Terrania/commit/93db90c8540d03cc3de6ac64a94676cff78a26dd) | Terrania | 2026-12-05 13:21:27 | 17 | Monstros em 3D pré-renderizado: registro genérico de folhas e gigante na escala certa (ADR 0225) |
| [2975f80b](https://github.com/Softdown-prog/Terrania/commit/2975f80bcb02ff4edf2d8675cdbc136d286fdb81) | Terrania | 2026-12-05 14:19:33 | 31 | Lote 1 do Norte em 3D (lebre, raposa, corvo), kit e receitas por criatura (ADR 0226) |
| [9c8e409a](https://github.com/Softdown-prog/Terrania/commit/9c8e409acfb8b66e91404050f1291b0f34aaa719) | Terrania | 2026-12-05 14:57:48 | 30 | Lote 2 do Norte em 3D: Yeti Boreal, Mamute Blindado, Urso Polar Rúnico e Lobo de Cristal Glacial (ADR 0227) |
| [b0dd2bde](https://github.com/Softdown-prog/Ch_blender/commit/b0dd2bde69cbe99cbb35fda27e0b1ea83f7365cc) | Ch_blender | 2026-12-05 15:58:37 | 2 | docs(terrania): atualiza a referência ao Terrania main (lote 2 do Norte, ADR 0227) |
| [9d944a3b](https://github.com/Softdown-prog/Ch_blender/commit/9d944a3b386b0d4ed80152bcb161fb39876f5475) | Ch_blender | 2026-12-05 18:21:21 | 2 | Merge pull request #6 from Softdown-prog/claude/terrania-lote2-ref |
| [fdcaca5b](https://github.com/Softdown-prog/Terrania/commit/fdcaca5b5f9c49c500ce16ee97c6372c9382f993) | Terrania | 2026-12-05 23:50:53 | 83 | 3D: Centro lote 1 (ADR 0235) e direção oeste de verdade nas 28 criaturas (ADR 0236) (#155) |
| [5edd69e8](https://github.com/Softdown-prog/Ch_blender/commit/5edd69e81e5af12ced981221cd63a71f29f6a6f0) | Ch_blender | 2026-12-06 04:11:32 | 3 | terrania: workflow de bake dos icones 3D dos itens de monstro (#9) |
| [c4488874](https://github.com/Softdown-prog/Ch_blender/commit/c44888742d817f04f813cfcd98d3d1595a9d0624) | Ch_blender | 2026-12-06 04:17:47 | 1 | terrania-loot-icons: validar o PNG sem PIL (o runner nao tem a biblioteca) (#10) |
| [a68b053a](https://github.com/Softdown-prog/Terrania/commit/a68b053aab2e367229d50ff7c69c2c208648636c) | Terrania | 2026-12-06 05:07:29 | 37 | Monstros 3D do Centro (lote 3) e icones 3D dos itens de monstro (ADR 0241, 0242) (#159) |
| [6f74dfaa](https://github.com/Softdown-prog/Terrania/commit/6f74dfaab0f64b259159cc0820bc1fcc75e2818e) | Terrania | 2026-12-06 17:43:08 | 23 | ADR: renumera Centro lote 3 e icones (0250, 0251) e registra a decisao de 2D pre-renderizado (0252) (#163) |
| [736b0779](https://github.com/Softdown-prog/A7-forge-2D-/commit/736b07794685ca99dd1b6f81fea51bd99d0c2594) | A7-forge-2D- | 2026-12-06 19:14:18 | 1 | docs(lab): auditoria do A7 Forge 2D e arquitetura proposta do Procedural Lab |
| [e575612b](https://github.com/Softdown-prog/Terrania/commit/e575612bc54d834c302ee1fd5921a2a5401405cd) | Terrania | 2026-12-06 23:26:50 | 9 | NPCs em 3D: kit paramétrico, roster, registro, pintura com reserva em código e ADR 0254 (folhas ainda por gerar) |
| [f6e9ad9f](https://github.com/Softdown-prog/A7-forge-2D-/commit/f6e9ad9f4ee22bbbb59917f671f0d3a5303e68c0) | A7-forge-2D- | 2026-12-06 23:35:07 | 1 | Merge pull request #139 from Softdown-prog/claude/procedural-lab-audit |
| [d9d2afc7](https://github.com/Softdown-prog/Terrania/commit/d9d2afc72efe6c9677daf15a0c94ae13386eb72f) | Terrania | 2026-12-07 00:01:34 | 43 | NPCs em 3D: 33 folhas pré-renderizadas, carimbo, testes e registro |
| [972a1c65](https://github.com/Softdown-prog/Terrania/commit/972a1c65d7a8c799176602e41c8a9077d4bea816) | Terrania | 2026-12-07 00:22:51 | 15 | art(inventario): ícones 3D pré-renderizados dos 82 itens do inventário (ADR 0255) |
| [647d3672](https://github.com/Softdown-prog/Ch_blender/commit/647d36727ee839f57730a525ef374ff2cd404737) | Ch_blender | 2026-12-07 01:45:02 | 46 | docs(terrania): copia de referencia das receitas 3D do jogo (43 criaturas + moradores) |
| [d820fc9a](https://github.com/Softdown-prog/Ch_blender/commit/d820fc9adac83439581aa0652dd7dc4e47f2fab4) | Ch_blender | 2026-12-07 01:50:20 | 46 | Merge pull request #16 from Softdown-prog/claude/terrania-game-recipes |
| [5c323bef](https://github.com/Softdown-prog/Terrania/commit/5c323bef0503a026aa72ae4f89a3cfdbf95f77bb) | Terrania | 2026-12-07 02:17:43 | 2 | art(npcs): silhuetas variadas (altura, corpo, cabeça, curvatura, saia longa, chapéu, capa, ombreiras) e ganchos para o CH Blender |
| [c7f0a97b](https://github.com/Softdown-prog/Ch_blender/commit/c7f0a97b835b63929ef21efc649d132d25069d85) | Ch_blender | 2026-12-07 02:28:16 | 106 | terrania: 33 moradores no CH Blender — invólucros, receitas, pedidos V2, lote sequencial e publicação da folha verificada em branch |
| [c0d79ae6](https://github.com/Softdown-prog/Ch_blender/commit/c0d79ae67f4f2a99759dc8503f879a88c50bfb40) | Ch_blender | 2026-12-07 02:32:20 | 37 | terrania: kit com cajado/chapéu no quadro e Gorrak ajustado (piloto mostrou corte de 1 px no topo) |
| [7925d172](https://github.com/Softdown-prog/Ch_blender/commit/7925d17259761c321528a41ffaf8dbce1d4077ef) | Ch_blender | 2026-12-07 02:37:30 | 3 | terrania: script de lote sequencial dos moradores e nota no BAKE.md |
| [d0c89856](https://github.com/Softdown-prog/Terrania/commit/d0c898565262b312e3f97fbcb234ce8432072ced) | Terrania | 2026-12-07 03:39:36 | 38 | art(npcs): 33 moradores com silhuetas variadas, renderizados no CH Blender do GitHub (ADR 0256) |
| [934abb5f](https://github.com/Softdown-prog/Ch_blender/commit/934abb5f54f449b1dbd2e5fd14b099fb0e71dbd0) | Ch_blender | 2026-12-07 03:40:34 | 34 | terrania: tira os 33 pedidos do PR (regenerar com write-jobs) e registra a rodada |
| [0dc197e1](https://github.com/Softdown-prog/Ch_blender/commit/0dc197e1f689c5ef19085a960a88a95634850f83) | Ch_blender | 2026-12-07 11:02:46 | 73 | Merge pull request #20 from Softdown-prog/claude/terrania-npc-bakes |

## 6. Relação com o acervo

O [inventário CSV](37-inventario-commits-claude.csv) preserva datas UTC/BRT, SHAs completos, assunto, tipo de marcador, referências anteriores e endereços públicos. Os identificadores de sessões privadas, transcrições e e-mails dos trailers não são copiados para o acervo.

Estes registros são uma fonte adicional do histórico de implementação nas ferramentas e dos participantes declarados nos commits. A atribuição nos trailers registra assistência do Claude Code ao trabalho Softdown; não constitui confirmação independente da origem de produtos externos. O inventário permite examinar o trabalho anterior e as comparações de maneira rastreável sem redefinir hashes, reescrever histórico ou duplicar os 49 já citados.
