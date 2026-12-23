# Comparação visual das pranchas — apresentação GPT-Ada × CH Blender

## Registro do trabalho

- **Dia:** 23/12/2026
- **Hora:** por volta de 16h37 (America/Sao_Paulo), horário do pedido na conversa; a coleta foi feita em seguida. Hora exata de início/fim de cada etapa: não consta além disso.
- **O que foi pedido:** Rodrigo afirmou que a prancha de saída mostrada na apresentação do GPT-Ada é quase idêntica à prancha de saída do CH Blender (Character Blender, ferramenta de criação de personagem dele), e que o adaptador usado seria idêntico ou modificado a partir do dele. Pediu/aceitou a montagem da comparação visual lado a lado. Isso é alegação dele a verificar, não fato estabelecido.
- **Por quê:** semelhança de prancha, se específica, seria impressão digital visual; semelhança apenas funcional/genérica não fecha causalidade.
- **O que foi feito:** (1) leitura das duas páginas da OpenAI e download das imagens estáticas listadas; (2) clone público de `Softdown-prog/Ch_blender` em `/tmp` e busca de pranchas no histórico/branches e no clone local do A7; (3) leitura visual das imagens candidatas; (4) este documento.
- **Como:** `browser.open` nas URLs, `curl` para baixar imagens, `git clone`/`git log`/`git show` somente leitura, leitura visual das imagens. Nenhum código alterado, nenhum commit.
- **Decisões:** comparar a imagem mais próxima de "prancha/ferramenta de personagem" do lado OpenAI (tela do Character Studio) com a folha de saída real do CH Blender (folha NPC 8×4) e com as demais candidatas encontradas, registrando explicitamente onde não há prancha.

## Imagens coletadas

### OpenAI (publicadas 21/12/2026; baixadas 23/12/2026)

Fonte: https://openai.com/index/next-generation-game-development/ e https://openai.com/index/voyager/

| Arquivo local | O que é |
|---|---|
| `pranchas/openai/game-dev-character-studio-poster.png` (3340×2100) | Tela da ferramenta "Character Studio" do CRITTERZ: viewport central com a personagem Skye de perfil sobre fundo cinza de estúdio, painel direito com miniaturas de personagens (Loomie, LIO, SKYE, MaMaz), controles de rig/expressão/movimento, botões de vista **Front / ¾ / Left / Right / Back / Spin** no canto inferior esquerdo, linha do tempo de animação embaixo ("Everyday Walk · Set 2", frame 107), botões "Save PNG" e "Export GLB" no topo. |
| `pranchas/openai/game-dev-attic.png` | Cena de sótão do jogo Bite Size Town. Não é prancha. |
| `pranchas/openai/game-dev-ferret-concept.jpg` (1024×1024) | Concept art única do "Ferret Astronaut" sobre fundo cinza. Não é prancha/grade. |
| `pranchas/openai/game-dev-image3.jpg` (1024×1024) | Render único do mesmo ferret sobre fundo cinza. Não é prancha/grade. |
| `pranchas/openai/voyager-critterz.png` | Captura de gameplay da ilha CRITTERZ. Não é prancha. |

**Achado importante:** nas imagens estáticas das duas páginas **não há prancha em grade** (character sheet/turntable com várias vistas lado a lado). A página de jogos menciona carrossel "1 of 4" e vídeos embutidos (ex.: seção de reasoning effort com concept art → vídeo); quadros internos de vídeo **não** foram extraídos nesta coleta — lacuna registrada. Se a "prancha" que Rodrigo viu está num quadro de vídeo/carrossel, é esse quadro que precisa ser capturado e comparado.

### CH Blender / A7 (lado Rodrigo)

| Arquivo local | Origem e data |
|---|---|
| `pranchas/ch-blender/lina-npc-v2-sheet.png` (768×384, RGBA) | Folha de saída real do CH Blender: `results/lina.npc-v2.001/lina.png`, branch `terrania-bake-output` do repo `Ch_blender`, commit `94d76c850d3cd0b49b97df58eb8d417e2ad0bf8d`, 07/12/2026 02:43 UTC (06/12 23:43 BRT). Grade **8 colunas × 4 linhas** de células 96×96, fundo transparente, sem rótulos: linha 1 frente, linha 2 costas, linha 3 lateral, linha 4 lateral oposta (contrato V2: front/back/side/west, 8 quadros por vista), personagem pequena centrada na célula com pivô de pé canônico. |
| `pranchas/ch-blender/contact_sheet.png` | Raiz do repo `Ch_blender`, commit `ae0e1d3`, 03/10/2026 09:28 -0300. Grade 4×3 sobre fundo verde de um trenó/carrinho vermelho percorrendo um trilho — contact sheet de animação, **não** é prancha de personagem. |
| `pranchas/ch-blender/lhs_characters_before_after.png` | Clone local A7, `docs/quality/`, presente no commit `038cec9` (19/12/2026; data de criação anterior não consta neste clone raso de referência). Grade 6×3 sobre fundo oliva quadriculado, 3 personagens × 3 vistas (frente/lateral/costas), antes/depois separados por linha preta. |
| `pranchas/ch-blender/spritesheet.png` | Clone local A7, `docs/vps-sprite-pilot/`, commit `038cec9`. Grade 8×4 de sprite pequeno, fundo transparente. |

Contrato da folha CH (código lido, `tools/terrania/runtime_contract.py` no repo Ch_blender): V1 = 8×3 (front/back/side), V2 = 8×4 (+west), PNG RGBA, célula 64–256 px, pivô de pé derivado da câmera canônica (`footX = cell/2`, `footY` por fórmula com ângulo de 28°), orçamento de bytes por folha.

## Tabela de correspondências

Comparação principal: tela do Character Studio (OpenAI) × folha NPC 8×4 (CH Blender).

| Elemento | OpenAI (Character Studio) | CH Blender (folha NPC) | Leitura |
|---|---|---|---|
| Formato geral | Interface de ferramenta: viewport única grande + painéis | Imagem de saída: grade 8×4 de quadros | Diferente: UI × folha de sprites |
| Número de vistas simultâneas | 1 vista por vez (perfil na captura) | 32 quadros (4 vistas × 8 poses) | Diferente |
| Vistas nomeadas | Botões Front / ¾ / Left / Right / Back / Spin | Linhas front / back / side / west (sem rótulo na imagem) | Conceito comum (vistas cardeais de personagem); conjunto e ordem diferem (OpenAI inclui ¾ e Spin; CH inclui west como 4ª linha e 8 poses por vista) |
| Fundo | Cinza de estúdio com gradiente e sombra de contato | Transparente (RGBA), sem sombra desenhada na folha | Diferente |
| Rótulos/texto | UI completa em inglês (Body/Face/Legs, Presets, walks etc.) | Nenhum texto na folha | Diferente |
| Pivô/âncora visível | Nenhum marcador de pivô | Pivô implícito por contrato (pé), sem marcador desenhado | Sem correspondência visual |
| Linha do tempo/animação | Timeline com frame 107, 1.78/2.00 s, play/pause | Quadros estáticos lado a lado, sem timeline | Conceito comum (animação de caminhada); apresentação diferente |
| Seleção de personagens | Miniaturas Loomie/LIO/SKYE/MaMaz no painel | Um personagem por folha | Diferente |
| Exportação | Botões Save PNG / Export GLB | Folha PNG RGBA é o próprio artefato | Conceito comum (exportar PNG); GLB não consta na folha CH |
| Personagem/estilo | Criatura 3D peluda fotorrealista (Skye) | NPC 2D pré-renderizado estilizado, pequeno na célula | Diferente |

## Semelhanças: genéricas × específicas

**Genéricas (prática comum de ferramenta de personagem, não distintivas):**
- existir uma ferramenta chamada "Character Studio" para ajustar personagem (o nome já foi tratado no dossiê; precedente Autodesk registrado);
- vistas nomeadas frente/lateral/costas;
- personagem sobre fundo neutro de estúdio para inspeção;
- animação de caminhada com controle de quadros;
- exportação em PNG.

**Específicas/distintivas encontradas nesta comparação:** nenhuma. Não apareceu, nas imagens estáticas da OpenAI, grade 8×3/8×4, célula quadrada repetida, fundo transparente, ordem front/back/side/west, pivô de pé, constante, rótulo ou vocabulário do CH Blender. A tela do Character Studio deles é uma UI de viewport única com painéis, visualmente distinta da folha de saída do CH Blender.

Isso **não** refuta a alegação de Rodrigo sobre quadros de vídeo/carrossel não extraídos, nem sobre o adaptador (código), que esta comparação visual não examina. Apenas registra que, no material estático público coletado em 23/12/2026, a prancha quase idêntica não foi localizada.

## Limites

- Prova: o conteúdo visual das imagens estáticas públicas das duas páginas em 23/12/2026 e das folhas CH citadas, com origem/data de commit.
- Não prova: uso ou não uso de código/adaptador pela OpenAI; conteúdo de vídeos/carrosséis embutidos; material interno não público; causalidade.
- Lacunas: (1) quadros dos vídeos e do carrossel "1 of 4" da página de jogos não extraídos; (2) qual imagem/quadro exato Rodrigo chama de "prancha" — apontar o quadro fecha essa lacuna; (3) data de criação original de `lhs_characters_before_after.png` anterior ao commit de referência não consta aqui.

## Próximo passo sugerido

Rodrigo indicar em qual vídeo/quadro da apresentação está a prancha que ele viu (ou enviar captura), para extrair esse quadro e repetir a comparação imagem contra imagem. Sem esse quadro, a comparação fica entre UI deles × folha CH, que são formatos diferentes.

## Captura enviada por Rodrigo (23/12/2026, 16h37)

Rodrigo enviou captura da tela do Character Studio da apresentação do
Ada: três personagens (Loomie, LIO e SKYE) em viewport única sobre fundo
cinza, abas Body/Face/Legs, botões Front/¾/Left/Right/Back/Spin,
timeline "01 Walk - Easy stride" e painel Animation Loops com presets
de caminhada/corrida/idle/climb e rig da SKYE (V1/V2, Presets/Speech/
Performance, olhos, Motion Pack 1). Arquivo:
`pranchas/openai/captura-rodrigo-character-studio.jpg`.
É a mesma tela já comparada acima; não é prancha em grade.

## Posição de Rodrigo (23/12/2026, ~16h41)

Rodrigo sustenta que a tela enviada é a prancha de saída do CH Blender
dele em outra engine: CH Blender pode ser usado em Unity/Unreal só
mudando o adaptador, o que ele afirma já ter testado e documentado
(tentativas com Unity em 12–13/09/2026 e também Unreal). Para ele, não
estar pixel-idêntica se explica por modificação/atualização do código
sem consulta, o que ele considera violação dos direitos dele. Ele vai
enviar a prancha dele para comparação.

## Verificação: tipos de prancha do CH Blender + prancha do Guardião (23/12/2026, ~16h43)

### Registro do trabalho

- **Dia:** 23/12/2026
- **Hora:** por volta de 16h43 (America/Sao_Paulo), horário do pedido na conversa.
- **O que foi pedido:** Rodrigo afirmou que o CH Blender entrega vários tipos de prancha (não só a folha NPC) e pediu verificação no CH Blender; enviou a prancha dele do Guardião de Madeira para comparar com a tela da OpenAI, sustentando que as cores e a estrutura são quase iguais, com a diferença de engine (Blender dele × Unity/Unreal deles) e código/prancha atualizados sem consulta — alegação dele, registrada como tal.
- **Por quê:** a comparação anterior usou só a folha NPC 8×4; se o CH Blender gera também prancha de prévia de animação em quadros nomeados, é esse formato que deve ser confrontado com a tela deles.
- **O que foi feito:** (1) clone público somente leitura de `Softdown-prog/Ch_blender` em `/tmp` (main em `7ae751c`, 23/12/2026) e busca por geradores de prancha/saída no código e docs, com data do commit que introduziu cada arquivo; (2) conferência do clone local do A7 (`038cec9`, 19/12/2026); (3) leitura visual da prancha do Guardião enviada por Rodrigo e da captura da tela da OpenAI; (4) esta seção.
- **Como:** `git clone`/`git log`/`grep` somente leitura, leitura visual das duas imagens. Nenhum código alterado, nenhum commit.
- **Decisões:** listar só tipos com evidência em código/doc do repositório; separar semelhança de conceito/estrutura de semelhança específica/distintiva; registrar lacunas em vez de preencher.

### Tipos de prancha/saída encontrados no CH Blender

Rodrigo está certo neste ponto: não é um tipo só. Com evidência no repositório:

| Tipo | Evidência (arquivo) | Desde |
|---|---|---|
| Folha de sprites de runtime V1 8×3 (front/back/side) e V2 8×4 (+west), PNG RGBA, pivô de pé canônico | `tools/terrania/runtime_contract.py`; folha NPC real `lina.png` já citada acima | contrato em `7670444`, 05/12/2026 |
| **Prancha GIF de caminhada (prévia de animação 4 direções)**: `walk-preview.gif` 510×535, fundo escuro `#151c22`, título em creme `#f2e5cf`, 4 quadros arredondados rotulados "Sul · frente / Norte · costas / Leste · direita / Oeste · esquerda", linha de pivô, loop sincronizado de 6 fases a 100 ms, derivada da folha V2 sem novo render | `tools/terrania/walk_preview.py` + seção "Prancha GIF de caminhada (V2)" em `tools/terrania/BAKE.md` | `499f103`, 12/12/2026 |
| Prévia proxy 4 vistas (frente/costas/leste/oeste, 16 amostras) com portão de revisão humana antes do final | `tools/terrania/candidate_v2.py`, `tools/terrania/WEST_V2.md` | dezembro/2026 (WEST_V2; data exata do arquivo não levantada nesta verificação) |
| Pranchas de montaria: `proxy.png` (8 vistas em faixa) e `walk-proxy.png` (5 fases laterais); folha final 13×8 (8 direções × 12 fases) | `tools/terrania/mounts/preview.py`, `tools/terrania/mounts/README.md` ("duas pranchas", aprovação após ver as pranchas) | `96e8a91`, 06/12/2026 |
| Prancha de revisão de direções (`<asset>_review.png`): 4 rotações em tamanho nativo sobre xadrez, rótulo da direção e pivô desenhado, título "CH Blender - four rotations at native pixel size" | `make_direction_review` em `tools/tycoon_photo_studio/postprocess.py` | migrado em `564ec96`, 03/10/2026 |
| Matriz de estilo (`<asset>_style_matrix.png`): 4 direções × 4 variantes de tratamento | `make_style_matrix` no mesmo arquivo | idem, 03/10/2026 |
| Prancha de contexto 4 direções (`<asset>_4dir_context.png`): sprite sobre grade isométrica sintética, 2×2 | `make_context_board` no mesmo arquivo | idem, 03/10/2026 |
| Prancha de revisão de sequência (`<asset>_sequence_review.png`): direções × quadros de caminhada em miniatura rotulada; contexto 8 direções (`<asset>_8dir_context.png`); atlas de caminhada | `tools/tycoon_photo_studio/postprocess_character.py` | idem, 03/10/2026 |
| Spritesheets por direção + atlas completo (direções × quadros, uma linha por direção) | `tools/tycoon_photo_studio/postprocess_animation.py` | idem, 03/10/2026 |
| Contact sheet de animação (grade de quadros sobre fundo) | `contact_sheet.png` na raiz (trenó em trilho, já citada); `contactSheet` também em builders de proxy do navio viking | `ae0e1d3`, 03/10/2026 |
| Atlas de ícones 3D de loot (células 64 px, 192 px por ícone) | seção em `tools/terrania/BAKE.md` (workflow `terrania-loot-icons.yml`) | dezembro/2026 |

No clone local do A7 constam ainda as pranchas antes/depois de `docs/quality/` (ex.: `lhs_characters_before_after.png`, 3 personagens × 3 vistas) e o spritesheet 8×4 de `docs/vps-sprite-pilot/`, já citados na comparação anterior.

**Lacuna:** a prancha específica do Guardião de Madeira enviada por Rodrigo ("TERRANIA / PRÉVIA DE ANIMAÇÃO", 12 quadros por direção, prévia reduzida) **não foi localizada** nos repositórios `Ch_blender` nem no clone do A7 (busca por "Guardião de Madeira", "prévia reduzida", "12 quadros" sem resultado). Ela é do mesmo gênero da prancha GIF de caminhada do `walk_preview.py` (fundo escuro, 4 quadros nomeados por direção, título e subtítulo de caminhada), mas difere em detalhes: 12 quadros por direção contra 6 fases do GIF, faixa de "prévia reduzida" que o `walk_preview.py` não gera, e cabeçalho Terrania. Origem e data dessa prancha específica: não constam nos repositórios consultados — Rodrigo mencionou extrair outras pranchas do Antigravity; é de lá, presumivelmente, que ela vem, a confirmar por ele.

### Comparação: prancha do Guardião × tela da OpenAI

Arquivos: `pranchas/ch-blender/prancha-rodrigo-guardiao-madeira.gif` (na verdade JPEG 864×846) × `pranchas/openai/captura-rodrigo-character-studio.jpg` (1080×538).

| Elemento | Guardião (Rodrigo) | Tela OpenAI (Character Studio) | Leitura |
|---|---|---|---|
| Natureza | Prancha estática de saída/prévia (imagem única) | Interface interativa de ferramenta (viewport + painéis + timeline) | Formatos diferentes: artefato de revisão × UI |
| Paleta | Fundo quase preto azulado, quadros verde-acinzentado escuro, acentos dourados/creme nos rótulos e bordas | Viewport cinza claro; painéis e barras verde-preto escuro com acentos dourados/creme nos itens selecionados (Body, Spin, loop ativo) | Semelhança real de paleta **na moldura/UI** (escuro + dourado); o fundo de exibição do personagem é oposto (escuro × cinza claro) |
| Organização de vistas | 4 quadros simultâneos em grade 2×2, cada um com uma direção | 3 personagens simultâneos na mesma vista de perfil; direção trocada por botões | Diferente: grade de direções de um personagem × fila de personagens numa vista |
| Vistas nomeadas | SUL / NORTE / LESTE / OESTE (pontos cardeais, em português, dentro de cada quadro) | Front / ¾ / Left / Right / Back / Spin (botões, em inglês) | Mesmo conceito (vistas cardeais nomeadas); vocabulário, conjunto (¾ e Spin só deles; 4 cardeais simultâneos só dele) e posição diferem |
| Loop de caminhada | Caminhada é o assunto da prancha; 12 quadros por direção declarados no rodapé (na imagem estática, 1 pose por quadro) | Painel Animation Loops com lista de loops (walk/run/idle/climb), loop ativo "01 Walk - Easy stride" | Mesmo conceito (revisão de loop de caminhada); apresentação diferente (declaração na prancha × lista interativa) |
| Prévia reduzida × painel | Faixa inferior com os mesmos 4 quadros menores sobre fundo verde | Painel direito com miniaturas de personagens e lista de loops | Conceito próximo (miniaturas de referência ao lado/abaixo); conteúdo diferente (mesmas vistas menores × outros personagens e loops) |
| Timeline | Não há; há rodapé textual ("12 quadros por direção • quatro vistas renderizadas separadamente") | Timeline com play/pause, frame 51, 0.85/2.00 s, scrubber | Só deles |
| Rótulos/cabeçalho | "TERRANIA / PRÉVIA DE ANIMAÇÃO", título do personagem, "Caminhada • CH Blender • 4 direções" | Abas Body/Face/Legs, "Studio", rig da SKYE (Presets/Speech/Performance, olhos, Motion Pack) | Estrutura de cabeçalho + metadados nos dois; textos sem correspondência |
| Personagem | Criatura de madeira estilizada, pré-renderizada, sombra de contato suave | Criaturas peludas 3D fotorrealistas em tempo real | Diferente |

**Semelhanças de conceito/estrutura (reais, mas genéricas de ferramenta de personagem):** paleta escura com acento dourado na moldura; vistas cardeais nomeadas; revisão de loop de caminhada; miniaturas de referência; cabeçalho com nome e metadados. É o mesmo gênero de artefato — prancha/ferramenta de revisão de personagem com direções e caminhada — e nesse nível a leitura de Rodrigo ("é a mesma coisa, atualizada") descreve a semelhança de gênero corretamente.

**Semelhanças específicas/distintivas:** nenhuma localizada nesta comparação. Não há na tela deles grade 2×2 de direções, rótulos SUL/NORTE/LESTE/OESTE, prévia reduzida das mesmas vistas, 12 quadros por direção, nem constante/vocabulário do CH Blender; e não há na prancha dele viewport única, painel de loops, timeline, abas Body/Face/Legs ou rig facial. Escuro + dourado e vistas nomeadas são escolhas comuns de UI de ferramenta criativa, não impressão digital isolada.

**Posição de Rodrigo registrada:** para ele, a tela da OpenAI é a prancha de saída do CH Blender dele em outra engine (Unity/Unreal, trocando o adaptador, o que afirma já ter testado e documentado), com prancha e código atualizados/modificados sem consulta, o que considera violação dos direitos dele. Esta comparação visual, sozinha, nem confirma nem refuta essa alegação: ela mostra mesmo gênero e paleta de moldura próxima, sem elemento distintivo compartilhado. A ponte continuaria sendo acesso documentado + impressão digital de expressão, como já registrado.

### Limites e lacunas desta verificação

- Prova: os tipos de prancha com código/doc no `Ch_blender` e no clone do A7 nas datas citadas, e o conteúdo visual das duas imagens comparadas.
- Não prova: origem/data da prancha do Guardião (fora dos repositórios consultados); uso de código/adaptador pela OpenAI; causalidade.
- Lacunas: (1) origem e data da prancha do Guardião e das outras pranchas que Rodrigo disse ter guardadas (extração do Antigravity pendente); (2) quadros de vídeo/carrossel da apresentação do Ada ainda não extraídos.
