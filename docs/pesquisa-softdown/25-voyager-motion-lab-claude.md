# 25 — Motion Lab, Voyager e registros cruzados do desenvolvimento

**Registro de 23/12/2026 (BRT, UTC−03:00).** Complemento de [SoftVideo](softvideo.md), [cronologia de desenvolvimento](21-cronologia-desenvolvimento-gpt-ada.md), [origem procedural](22-origem-procedural-ch-blender.md) e [pipelines integrados](24-pipelines-integrados-softdown.md). Esta rodada identifica artefatos efetivamente examinados, diferenças e correspondências técnicas, e registros versionados de assistência no desenvolvimento.

## 1. Artefatos audiovisuais examinados

| Artefato | Registro cronológico | Dados verificados |
|---|---|---|
| `SoftVideo_Motion_Lab.mp4` | Entrega original em 05/12/2026 às 23:55 BRT (06/12 às 02:55 UTC); cópia armazenada no Drive em 12/12 | 18,8 s; 720×1280; H.264 30 fps; áudio AAC; 3.484.284 bytes; SHA-256 `d0abca7561bd6a579adc6fe8ef9b71f3ced945ee9f79a2f724250e81ad25281e` |
| Vídeo principal de [Apresentamos o OpenAI Voyager](https://openai.com/pt-PT/index/voyager/) | Consultado em 23/12/2026; vídeo incorporado ao início da página, ID Vimeo 1257042132, versão 720p | 78,4 s; 1280×720; 27.203.983 bytes; SHA-256 `dd27e9575306a83a668063603280f18b3e244c6fdbad61742eed82066cb6fc30` |
| [Void Explorer — imagem orbital](https://cdn.openai.com/devhub/blog/how-to-build-games/orbital-flight-579e20d663e3.webp) | Artigo de 04/09/2026, [Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra) | Imagem oficial examinada separadamente; não é o vídeo principal do Voyager. |

A entrega original do Motion Lab consta da documentação anterior; a data de criação da cópia no Drive não deve ser confundida com a data da entrega. As somas SHA-256 identificam as versões dos arquivos baixadas e analisadas nesta rodada, não as datas originais de sua criação. O original da Softdown permanece guardado privadamente; não foi republicado.

### 1.1. Motion Lab: o que aparece no vídeo original

A inspeção usou FFmpeg e amostrou quadros ao longo dos 18,8 segundos. A peça vertical tem quatro cenas sintéticas com interface de laboratório e mudanças programadas de velocidade. É demonstração de movimento; não se trata de gameplay capturado.

| Tempo aproximado | Cena | Característica observada |
|---|---|---|
| 0–4 s | Órbita | Corpo circular central, curvas orbitais elípticas, pequenos corpos luminosos, fundo estrelado |
| 4–9 s | Impulso | Nave triangular em contorno, cidade magenta, sol estilizado e grade em perspectiva; movimento lateral e câmera lenta 0,5× |
| 9–14 s | Marés | Nave de contorno angular com centro circular, linhas onduladas e pontos luminosos; aceleração 1,25× |
| 14–18,8 s | Portal | Polígonos concêntricos rotacionados, centro luminoso e movimento contínuo |

Os registros do motor situam a concepção de SoftVideo em 04/12, a [captura de cenas controladas](https://github.com/Softdown-prog/SoftVideo-Engine/commit/796181d57b6de9ab56721d30b6c87e38bd5aa463) em 05/12 e a entrega do Motion Lab naquela noite. O fluxo SoftVideo de captura automatizada é uma funcionalidade distinta da geração sintética das quatro cenas deste vídeo.

### 1.2. Voyager: exame do vídeo principal

A montagem horizontal foi amostrada a cada dois segundos de ponta a ponta e, para o objeto espacial, a cada segundo no intervalo de 54–64 s.

| Tempo aproximado | Elemento observado |
|---|---|
| 0–28 s | Texto, visualizações de geometria, fluidos e formas técnicas; transições de visualização e render |
| 28–38 s | Ambiente interativo com plataformas, personagem em movimento, passagem de representação geométrica para cena renderizada |
| 54–56 s | Componentes e mecanismos apresentados em representação de projeto |
| 56–61 s | Objeto espacial semelhante a telescópio de espelhos hexagonais, estrutura metálica, rotação e transição para acabamento renderizado |
| 62–78 s | Síntese das áreas de aplicação, identidade visual e encerramento |

O objeto espacial localizado na montagem principal **não tem a mesma geometria observável** da nave triangular do Motion Lab: são diferentes em silhueta, estrutura, interface, fundo e movimento. A montagem contém transições entre representação técnica e render final; a demonstração Motion Lab mostra movimento procedural 2D com interface de laboratório. Ambos exploram animação por código e visualizações espaciais, mas esses elementos não identificam uma tomada idêntica.

### 1.3. Controle separado: Void Explorer, setembro

A publicação de desenvolvimento de jogos com Astra, datada de 04/09, descreve protótipo procedural de nave depois substituído por modelo produzido em Blender. A imagem orbital publica uma nave de quatro asas, casco com superfície sólida, dois propulsores ciano, planeta azul e anéis magenta; o HUD identifica navegação e posição no mundo simulado. A nave angular do Motion Lab compartilha tema espacial e alguns elementos de paleta, mas o desenho, a projeção, o HUD e o tipo de demonstração são distintos.

O registro de 30/08/2026 do Terranium documenta a concepção de um pipeline de personagens 2D → representação intermediária → 2D. Não se encontrou nesse registro um vídeo de nave correspondente. O Motion Lab de dezembro é anterior ao material publicado do Voyager em dezembro, mas posterior ao artigo Void Explorer de setembro. A publicação não revela toda a cronologia de produção interna.

Outra demonstração, [Animating Worlds, 23/12](https://openai.com/index/animating-worlds/), apresenta uma estação espacial em queda em Júpiter; trata-se de um terceiro artefato, diferente dos dois anteriores. Não atribuir a qualquer dessas demonstrações o trecho exato referido pelo desenvolvedor sem identificação da cena.

## 2. Correspondências com os outros projetos da Softdown

O pedido original foi comparar não apenas a nave, mas separar as ferramentas que se relacionam com os recursos apresentados. As correspondências abaixo são técnicas e funcionais, com fontes originais.

| Aspecto publicado | Desenvolvimento Softdown | Correspondência e distinção |
|---|---|---|
| Mundos e objetos procedurais, cenas 3D editáveis, renderização | [City Horizon — pipeline de assets, 21/09](https://github.com/Softdown-prog/City-horizon-/blob/9e994b54ed7ff9fd221635dffb4fe6a1478c28bd/docs/ASSET_PIPELINE.md); [CH Blender — integração procedural, 06/12](https://github.com/Softdown-prog/Ch_blender/commit/8e2ad04d9a78eca1edfe5a5278890a4a4f7be8f3) | Autoria estruturada, separação de geometria e render; Softdown frequentemente entrega sprites e atlas para jogos, enquanto Voyager mostra uma cena 3D editável. |
| Controle seletivo do aspecto e elementos de cena, preservando restante | [City Horizon, variação de aparência sem alterar ocupação/acessos, 18/09 BRT](https://github.com/Softdown-prog/City-horizon-/commit/d43d282fb9a05a13ce01397dda9d2f5944d9b096); [Asset Forge — grafo de partes editável, 11/12](https://github.com/Softdown-prog/A7-forge-2D-/commit/ae60a3e0804110657cf65c4a453ea6da3ac79e51) | Princípio de edição localizada e manutenção de estrutura. Os contratos e tipos de saída são próprios de cada motor. |
| Animação e áudio gerados por código, sincronização | [CH Audio Lab — orquestrador de geração, 29/09](https://github.com/Softdown-prog/City-horizon-/commit/8dd9ac327dfc8067fdbe10b7b23b1828af5219b3); [SoftVideo — captura programada, 05/12](https://github.com/Softdown-prog/SoftVideo-Engine/commit/796181d57b6de9ab56721d30b6c87e38bd5aa463) | Geração controlada e exportação de mídia; Voyager descreve ainda suspensão física, chuva e 12 faixas de áudio do rali. Essa simulação específica não foi identificada nos registros Softdown examinados. |
| Criação e ajuste de personagens (nome Character Studio) | [CH Character Studio — PR #12](https://github.com/Softdown-prog/City-horizon-/pull/12); [contrato original, 29/09](https://github.com/Softdown-prog/City-horizon-/commit/bf30058b0c807174d24910b812f263930cb8f2f3) | Nome e objetivo de autoria de personagem correspondem; Softdown documenta poses, máscaras, composição e tarefas Blender, enquanto o projeto demonstrado pela OpenAI inclui ajuste do personagem Skye. |
| Prototipagem de jogos e composição de conteúdo | [City Horizon Studio — PR #2, 14/09](https://github.com/Softdown-prog/City-horizon-/pull/2) | Composição validada de conteúdo por pacotes `CH_CONTENT_PACK_V1`; demonstração CRITTERZ inclui criação de missão jogável, personagens e ambiente. Sistemas tecnicamente distintos. |
| Iteração, revisão e retomada de trabalho por agentes | [A7 — piloto CPU do operador para NPCs do CH Blender](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) e [capítulo 19](19-auditoria-modular-gpt-ada.md) | Organização da execução e validação de resultados em fluxo longo; a comparação de módulos já está detalhada no caderno. |

Fontes públicas da outra parte: [Voyager](https://openai.com/pt-PT/index/voyager/), [The next generation of game development](https://openai.com/index/next-generation-game-development/), [Animating Worlds](https://openai.com/index/animating-worlds/) e [Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra). O capítulo 21 distingue as datas internas publicadas das datas de anúncios.

## 3. Referências versionadas do Claude Code

Para preservar a história do desenvolvimento em diferentes assistentes, os cinco registros abaixo foram consultados no GitHub. Eles permitem recuperar as revisões e identificar a assistência declarada. Não equivalem à recuperação das conversas originais.

| Data de criação BRT / UTC | Registro | Alteração técnica registrada | Revisão integrada |
|---|---|---|---|
| 08/11 15:33:30 / 18:33:30 | [A7 PR #113](https://github.com/Softdown-prog/A7-forge-2D-/pull/113) | Arte procedural Canvas 2D do balcão, computador, impressora e copiadora do Lan House Simulator; mantém hitbox, preços e save. Rodapé identifica sessão Claude Code. | [a7ba51f](https://github.com/Softdown-prog/A7-forge-2D-/commit/a7ba51f56214d29417849ebedf118d6593a9ad39) |
| 09/11 21:18:02 / 10/11 00:18:02 | [Terrania PR #112](https://github.com/Softdown-prog/Terrania/pull/112) | Regras de derrota, combate, defesa, persistência e casos de regressão; rodapé identifica sessão Claude Code. | [86ab0ad](https://github.com/Softdown-prog/Terrania/commit/86ab0adebf3c97ec5f1ce4ac06d8e07ef09f0d85) |
| 09/11 22:24:10 / 10/11 01:24:10 | [A7 PR #115](https://github.com/Softdown-prog/A7-forge-2D-/pull/115) | Validação de layout, expansão e persistência do Lan House Simulator; rodapé aponta a mesma sessão indicada no PR #112 do Terrania. | [53fe761](https://github.com/Softdown-prog/A7-forge-2D-/commit/53fe7616d7c0c73da14e3af2ba9e1bce6cd34ba2) |
| 02/12 16:57:15 / 19:57:15 | [Terrania PR #147](https://github.com/Softdown-prog/Terrania/pull/147) | Companheiro acompanha herói nas cavernas, com simulação compartilhada, render e recompensas; rodapé registra uso de Claude Code; mesclado em 04/12 UTC. | [986ec8d](https://github.com/Softdown-prog/Terrania/commit/986ec8d913fa737ffca6496e2dcd7b04fc26092d) |
| 07/12 00:40:34 / 03:40:34 | [CH Blender, commit 934abb5](https://github.com/Softdown-prog/Ch_blender/commit/934abb5f54f449b1dbd2e5fd14b099fb0e71dbd0) | Registra rodada dos 33 pedidos de NPCs Terrania, remove jobs da alteração para regenerar com `write-jobs`; 34 caminhos alterados, inclusive `tools/terrania/BAKE.md`. Mensagem declara coautoria assistida Claude Sonnet e identifica sessão cloud. | Commit original `934abb5f54f449b1dbd2e5fd14b099fb0e71dbd0`. |

A recuperação de transcrições completas ainda depende do acesso à conta do desenvolvedor. Os identificadores e links realmente gravados nos commits e PRs de origem permitem localizar a sessão correspondente sem republicar seus conteúdos. Históricos brutos devem ser preservados privadamente, registrando data, origem, artefatos e hashes, sem credenciais ou outros dados pessoais. O índice acima é amostra confirmada, não inventário exaustivo do Claude Code.

## 4. Resultado e limites desta etapa

- Original do Motion Lab recuperado e verificado por metadados, hash e inspeção visual.
- Vídeo principal Voyager analisado em sua versão 720p e objeto espacial localizado. A comparação identifica diferenças visuais concretas e não estabeleceu identidade da tomada; outro trecho referido pelo desenvolvedor permanece por identificar.
- Seis correspondências funcionais com ferramentas Softdown vinculadas aos registros históricos.
- Cinco referências GitHub ligadas à assistência Claude, com data e revisão. As sessões completas ainda não foram extraídas.
- O procedimento documenta a cronologia e características observadas, sem inferir acesso, cópia, proveniência de treinamento ou transferência de implementação a partir da semelhança.
- Nenhum código, workflow ou mídia original foi alterado. Não houve nova execução de CI, render ou teste de jogo.
