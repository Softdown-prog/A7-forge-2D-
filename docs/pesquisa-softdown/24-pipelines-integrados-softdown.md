# 24 — Pipelines de criação da Softdown: procedural, Asset Forge 2D e CH Blender

**Registro retrospectivo de 23/12/2026.** Desenvolvimento e pesquisa dos projetos da organização Softdown-prog. Recorte: como se chegou aos fluxos de produção de assets para jogos, com decisões, entradas, processamento, saídas e revisão. Este capítulo complementa [22 — Origem do fluxo procedural](22-origem-procedural-ch-blender.md) e [23 — Histórico técnico Antigravity](23-antigravity-terrania-ch-blender.md); não substitui os registros originais.

## 1. Arquitetura e motivos

A decisão de separar autoria procedural de renderização decorre da necessidade de criar primeiro uma representação estruturada, editável e repetível do asset, conferir o funcionamento e a geometria, e só então aumentar a qualidade visual sem perder dimensões, identidade nem integração com o jogo. O registro histórico de 30/08 e as tentativas de rig/FBX em setembro estão no capítulo 22. Em setembro a ideia já foi convertida em contratos e código de City Horizon. Em outubro Forge 2D e CH Blender foram separados em repositórios próprios; em dezembro a conversão do terreno do Terrania passou a consumir o código real do jogo.

Os três caminhos são complementares, não um único programa monolítico:

```mermaid
flowchart TD
  I["Intenção do desenvolvedor / referência"] --> P["Ferramenta procedural: regras, geometria, semente"]
  P --> G["Protótipo funcional do jogo"]
  P --> R["Receita / plano estruturado"]
  I --> A["Asset Forge 2D: receita e grafo de partes"]
  A --> D["Render nativo 2D / sprite / atlas"]
  R --> C["CH Blender: validar e expandir tarefa"]
  B["Modelo .blend ou mesh já disponível"] --> C
  C --> F["Blender headless: cena, estúdio, câmera"]
  F --> O["Pós-processamento: sprites, máscaras, manifesto"]
  O --> V["Revisão de qualidade"]
  D --> V
  V -->|Aprovado| T["Integração / runtime do jogo"]
  V -->|Reprovado| R
  V -->|Revisão 2D| A
```

Diagrama de arquitetura conceitual reconstruído dos contratos. Não representa teste de ponta a ponta de todos os caminhos nem exige Blender para todo asset.

| Fluxo | Entrada | Processamento | Saídas e critérios |
|---|---|---|---|
| Procedural (City Horizon/Terrania) | Intenção, tipologia, dimensões, semente, regras, coordenadas | Geometria e variação determinísticas, composição de protótipo, mapa ou objeto; preservar invariantes de jogo | Protótipo executável ou plano/receita; dimensões, ocupação, acesso, conexão viária e identidade estáveis |
| Asset Forge 2D | Receita JSON, câmera, caminhos, pincéis, grafo editável, paleta, referências | Motor 2D de caminhos, pincel, distribuição, máscara, partes, grafo e animação | RGBA, vistas, sprite/atlas, manifesto, pivô e revisão; pode operar sem Blender |
| CH Blender | Receita estruturada, trabalho de render ou modelo existente | Planner, validação, expansão, cena headless, câmera/iluminação constantes, render por direção/quadro, pós-processamento | Quadros, folhas, atlas, máscaras, manifesto e candidato para aprovação |
| Integração | Candidato e contrato do jogo | Revisão visual/técnica, pivô, tamanho, orientação, transparência, estabilidade e promoção | Asset aprovado para runtime; candidato rejeitado retorna à etapa adequada |

## 2. Ferramenta procedural: decisões rastreáveis

### City Horizon — composição determinística e geometria

Em 18/09/2026, entre 20:56 e 21:31 (BRT), o compositor ganhou interface C++, configuração de build, manifesto, campos de semente e intensidade, contrato versionado e preservação da variação ao reabrir. A intenção técnica documentada é permitir diversidade **sem alterar o comportamento**: o aspecto cosmético não pode mudar footprint, quantidade de pavimentos, acesso ou ligação à estrada. O contrato JSON limita a semente a 0–999999 (padrão 101) e intensidade a 0–1 (padrão 0,35); os canais são paleta, materiais, telhado e fachada. O código usa `mt19937` com `seed_seq` derivada das dimensões e do tipo, limita intensidade e varia HSL. O manifesto guarda o resultado da decisão. Isso possibilita refazer o mesmo edifício com as mesmas entradas e manter a geometria funcional quando a aparência muda.

Fontes fixadas: [contrato de composição](https://github.com/Softdown-prog/City-horizon-/commit/d43d282fb9a05a13ce01397dda9d2f5944d9b096), [implementação](https://github.com/Softdown-prog/City-horizon-/commit/61f3fb068df1bdb472c95cc9cddeca16d2993945), [reabertura](https://github.com/Softdown-prog/City-horizon-/commit/d85326b94723312130ba77176cd6f946e1fbe053).

### 21/09/2026, 17:34:29 BRT — contrato de produção completo

O documento histórico [ASSET_PIPELINE.md](https://github.com/Softdown-prog/City-horizon-/blob/9e994b54ed7ff9fd221635dffb4fe6a1478c28bd/docs/ASSET_PIPELINE.md), blob `8abfe747f763048a31571f072820ac6915c6ba76`, registra:

1. Intenção de design e uso no jogo.
2. Receita procedural compacta ou plano.
3. Expansão determinística em geometria, quando necessária.
4. Fonte `TYCOON_ASSET_SOURCE_V1`.
5. Blender headless com estúdio congelado.
6. Render de quatro direções.
7. Pós-processamento e redução de resolução.
8. Produção de artefatos para revisão.
9. Aprovação humana.
10. Classificação e promoção para runtime.

O mesmo documento prevê um caminho alternativo: se já existe um arquivo .blend ou malha utilizável, importar diretamente, sem criar uma etapa procedural redundante. Contratos de produção: `CH_CAMERA_V1`, `CH_TYCOON_STUDIO_V1`, `TYCOON_ASSET_BAKE_V1`, `CH_STYLIZED_PRERENDER_V1`. A câmera ortográfica usa yaw 45°, elevação 30° e grade 128×64; gira-se a raiz do asset, não câmera e luzes. Blender 4.2.3 LTS; `build_scene.py` prepara a cena e `postprocess.py` produz RGBA, limpa bordas, compõe sombra, mantém pivô comum e gera folhas de quatro vistas, atlas aparado e contexto. Em 19/09 o contrato de animação já registrava moinho de oito quadros a 12 fps, layout e pivô. A promoção do vendedor de raspadinha em 21/09 registra a etapa de aprovação em caso específico.

### Terrania e conversão do protótipo real

A base Canvas procedural aparece em 29/10; em 07/11 o código abrangia terreno, cena, efeitos, render do mundo, poses, atores, animação, desenho, interior, NPCs e cenário. Em 06/12 o CH Blender passou a planejar lotes limitados extraídos da fonte real, não uma geometria fictícia criada apenas a partir de imagem. A cadeia documentada é:

- `sample-terrania.mts` importa `getTile` real e gera `CH_PROCEDURAL_TILES_V1`.
- `capture-reference.mjs` usa `generateChunkCanvas` para gerar referência PNG 512×512 e `CH_PROCEDURAL_REFERENCE_V1`.
- `planner.py` produz `CH_PROCEDURAL_PLAN_V1`, até 16 chunks de 16×16 tiles; o candidato não é aprovação automática e o planner não lança Blender.
- `render-proxy.py` usa bpy, textura original e malhas provisórias para revisão.
- Correção posterior: commit [e1284a3](https://github.com/Softdown-prog/Ch_blender/commit/e1284a3ae5e7a22d1e8dc963b57688e056a9becd) registra exportação nativa corrigida e piloto de oito chunks.

Consulte as fontes detalhadas e os limites dessa transformação no [capítulo 22](22-origem-procedural-ch-blender.md).

## 3. Asset Forge 2D — criação 2D editável por receitas

Em 01/10, a extração do Forge 2D do City Horizon preservou a autoria automatizada por contratos. A receita de vegetação `CH_2D_ORGANIC_SCENERY_V1` traz semente, resolução 256×320, origem [128,311], câmera e quatro vistas. O motor `A7_BRUSH_ENGINE_V2` e `CH_2D_GRAPH_RECIPE_V1` separam intenção dos detalhes rasterizados. O grafo encadeia canvas, path_brush, brush_scatter, blend, levels e output; as ferramentas de pincel reutilizáveis aplicam distribuição determinística. No dia seguinte surgiram dinâmica de pressão/distribuição, grupos hierárquicos (até profundidade cinco), caminhos dinâmicos e `A7_VECTOR_PATH_V1`, com curvas quadráticas, cúbicas, segmentos e contornos separados. As fontes registram referências abertas, atribuição e licenças, incluindo a inspiração em Skia para caminhos; preservar esses créditos é parte do histórico.

**Por que isso importa para o pipeline:** em lugar de gerar imagem isolada, a receita mantém a geometria e a identidade ajustáveis. Em 02/10 o planner vegetal ganhou o portão de identidade de galhos, e a geometria V2 preservou topologia e semente. Em 03/10 um comparativo do ipê, na mesma intenção e quatro direções, registrou pixels dourados de 37,8–41,9% para 88,7–92,8%, verdes de 54,7–58,9% para 0,5–2,7%, margem de 4 para 11 px e nota estrutural de 96,8 para 95,2; quatro vistas reportadas. Isso é um resultado histórico de revisão, não nova execução nem aprovação artística automática. [Fonte](https://github.com/Softdown-prog/A7-forge-2D-/blob/6266aea4412ce01ceba712b9f128d1e20a38ec37/docs/A7_FLOWERING_REFERENCE.md).

Em 06/10 foram registrados empacotador genérico, animação pixel-native e receita de personagem de 32×48 com âncora (16,46), 140 ms por quadro. Uma árvore de revisão 7 (semente 731407) preserva referência estrutural sem embutir pixels da foto, com coordenadas de tronco/galhos, quatro vistas e paleta. Em 07/10, as três revisões do mago documentam alteração de receita, silhueta completa e ajuste de face/sombras; evita-se apenas recolorir um personagem anterior. Em 11/12 a evolução de grafo de partes compartilhadas tornou a intenção editável, com adaptadores de conjuntos e contornos articulados. [Documentação A7 Asset Graph](https://github.com/Softdown-prog/A7-forge-2D-/blob/73cd31d92394f70f285e930e6946c9d3b30168a9/tools/visitor_forge_2d/docs/A7_ASSET_GRAPH.md).

## 4. CH Blender — conversão e revisão

O runner genérico de 19/09 já separava orquestração do jogo e produção em Blender. Em 29/09 há registros distintos do contrato Character Studio (15:46:58 BRT), sua implementação de spec/tarefa CH Blender/compositor CLI (15:47:37) e interface de máscaras e objetos empunhados (16:23:23). Em 03/10, 09:39:17 BRT, CH Blender foi migrado de City Horizon para seu próprio repositório; em 04/10 foi acrescentado o core de texturas procedurais. A separação entre o que o agente descreve e o que o motor executa permite validar o contrato antes de desperdiçar tempo em renderização, reutilizar o mesmo estúdio e comparar revisões. A etapa de aprovação não é substituída por ter um render disponível. A folha/GIF V2 de caminhada de dezembro, por exemplo, é registrada como candidato de revisão.

**Interfaces**: o Asset Forge pode concluir a saída no próprio motor 2D; o CH Blender trata o caminho de bake 3D para 2D. A ferramenta procedural pode ser fonte de geometria para um dos dois conforme o tipo de asset. O piloto CPU do operador A7 de dezembro propõe e revisa NPCs do CH Blender, mas não comprova que todo o grafo A7 seja automaticamente interoperável nem que a aprovação humana foi dispensada.

## 5. Linha do tempo auditável — 54 revisões

Horários do registro Git consultado (`date` do commit), UTC e BRT (UTC−03:00). O registro documenta o instante da revisão, não o começo exato do trabalho nem uma hora de publicação independente. O motivo indicado neste capítulo é o objetivo técnico inferível de cada mudança, salvo decisão expressamente registrada. Os SHAs remetem aos commits originais, sem reescrever datas.

| Data e hora BRT | Data e hora UTC | Repositório / revisão | O que mudou / objetivo técnico |
|---|---|---|---|
| 2026-09-13 20:21:56 | 2026-09-13 23:21:56 | City-horizon- · [`e8acb55`](https://github.com/Softdown-prog/City-horizon-/commit/e8acb55a778c2c134e44268967d0bee99c8163c6) | Ponte nativa do Map Forge para núcleo de mapa. |
| 2026-09-18 20:48:19 | 2026-09-18 23:48:19 | City-horizon- · [`945817e`](https://github.com/Softdown-prog/City-horizon-/commit/945817edcb641912f0789837a2b67a97d0e78faa) | Valida e exporta máscaras flexíveis de ocupação. |
| 2026-09-18 20:56:05 | 2026-09-18 23:56:05 | City-horizon- · [`a440c81`](https://github.com/Softdown-prog/City-horizon-/commit/a440c811c2ec23aaf3deb19e326290dc770eebbc) | Variação cosmética sem alterar ocupação, pavimentos, acesso ou conexão viária. |
| 2026-09-18 20:56:11 | 2026-09-18 23:56:11 | City-horizon- · [`2c0c98d`](https://github.com/Softdown-prog/City-horizon-/commit/2c0c98d17d4776d7770e8b0959e9db72843d0bba) | Interface C++ para geração e manifesto; separa entrada da saída. |
| 2026-09-18 20:56:53 | 2026-09-18 23:56:53 | City-horizon- · [`ec78ff7`](https://github.com/Softdown-prog/City-horizon-/commit/ec78ff72647df1995c38d08b2ba446662db27a7a) | Integra compilação do compositor por CMake. |
| 2026-09-18 20:57:46 | 2026-09-18 23:57:46 | City-horizon- · [`d4273c9`](https://github.com/Softdown-prog/City-horizon-/commit/d4273c93be5cb20525a11cc4e730781af110a0b1) | Exporta manifesto e variação para rastrear o resultado. |
| 2026-09-18 20:58:03 | 2026-09-18 23:58:03 | City-horizon- · [`a0877f3`](https://github.com/Softdown-prog/City-horizon-/commit/a0877f3754f8266db43c88298e6d59577c474080) | Expõe semente e intensidade na interface. |
| 2026-09-18 20:59:49 | 2026-09-18 23:59:49 | City-horizon- · [`00d7240`](https://github.com/Softdown-prog/City-horizon-/commit/00d7240efd57cdf998dbc2d58a6512aca66d6518) | Integra edição da composição no fluxo de autoria. |
| 2026-09-18 21:00:27 | 2026-09-19 00:00:27 | City-horizon- · [`d43d282`](https://github.com/Softdown-prog/City-horizon-/commit/d43d282fb9a05a13ce01397dda9d2f5944d9b096) | Formaliza contrato JSON: semente 0–999999, intensidade 0–1; imutabilidade da tipologia, células e acessos. |
| 2026-09-18 21:00:58 | 2026-09-19 00:00:58 | City-horizon- · [`d05f83f`](https://github.com/Softdown-prog/City-horizon-/commit/d05f83fec817418312503c4027ef7bec10aca685) | Inclui preset reproduzível para composição. |
| 2026-09-18 21:01:49 | 2026-09-19 00:01:49 | City-horizon- · [`61f3fb0`](https://github.com/Softdown-prog/City-horizon-/commit/61f3fb068df1bdb472c95cc9cddeca16d2993945) | Implementa variação determinística com mt19937/seed_seq, limites e modulação HSL sem alterar acesso. |
| 2026-09-18 21:31:44 | 2026-09-19 00:31:44 | City-horizon- · [`d85326b`](https://github.com/Softdown-prog/City-horizon-/commit/d85326b94723312130ba77176cd6f946e1fbe053) | Preserva a versão realizada ao reabrir a edição. |
| 2026-09-19 11:36:50 | 2026-09-19 14:36:50 | City-horizon- · [`d1c3c8a`](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) | Orquestrador genérico de bake Blender: desacopla o jogo do render. |
| 2026-09-19 16:16:22 | 2026-09-19 19:16:22 | City-horizon- · [`b64e191`](https://github.com/Softdown-prog/City-horizon-/commit/b64e191d3dbfe3df426c0f418a058bba1fe91086) | Animação por direções e quadros: exemplo moinho (8 quadros/12 fps), manifesto de pivô e layout. |
| 2026-09-19 16:52:43 | 2026-09-19 19:52:43 | City-horizon- · [`74ff2d9`](https://github.com/Softdown-prog/City-horizon-/commit/74ff2d9442f92c10ff3f3d64d7a0db7dd2bef71b) | Configura primeiro bake de gramática procedural por CI; configuração não é recibo da execução. |
| 2026-09-21 17:34:29 | 2026-09-21 20:34:29 | City-horizon- · [`9e994b5`](https://github.com/Softdown-prog/City-horizon-/commit/9e994b54ed7ff9fd221635dffb4fe6a1478c28bd) | Documenta os dez estágios de produção, incluindo importação direta de .blend, câmera/estúdio fixos, revisão e promoção. |
| 2026-09-21 21:09:31 | 2026-09-22 00:09:31 | City-horizon- · [`93ec079`](https://github.com/Softdown-prog/City-horizon-/commit/93ec079d4910ddb52d74926e6f1f2e7ab9dbe4ba) | Registra aprovação de promoção de vendedor de raspadinha para runtime. |
| 2026-09-29 13:08:20 | 2026-09-29 16:08:20 | City-horizon- · [`e1811c9`](https://github.com/Softdown-prog/City-horizon-/commit/e1811c9ec3cab92ddc7ebd5b22e8c01cd59a3bf9) | Implementa fundação de malha de estrada procedural. |
| 2026-09-29 15:46:58 | 2026-09-29 18:46:58 | City-horizon- · [`bf30058`](https://github.com/Softdown-prog/City-horizon-/commit/bf30058b0c807174d24910b812f263930cb8f2f3) | Define contrato V0 de arte do Character Studio. |
| 2026-09-29 15:47:37 | 2026-09-29 18:47:37 | City-horizon- · [`397eeef`](https://github.com/Softdown-prog/City-horizon-/commit/397eeef9e6a806bfae9bd563a46e41d4b6cdda0c) | Cria especificação, tarefa de CH Blender e CLI de composição/pintura. |
| 2026-09-29 16:23:23 | 2026-09-29 19:23:23 | City-horizon- · [`2b39ca8`](https://github.com/Softdown-prog/City-horizon-/commit/2b39ca884ea13e2a7270427fe2b89917d6e83f8c) | Adiciona bancos de máscaras e controles de objetos empunhados. |
| 2026-10-01 18:00:08 | 2026-10-01 21:00:08 | A7-forge-2D- · [`ecd77b1`](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836) | Extrai Forge 2D do City Horizon para repositório dedicado. |
| 2026-10-01 18:10:47 | 2026-10-01 21:10:47 | A7-forge-2D- · [`cdd6717`](https://github.com/Softdown-prog/A7-forge-2D-/commit/cdd6717b48e34c1cf25547286f9dae8b33523470) | Receita determinística de árvore com quatro vistas, semente, origem e câmera. |
| 2026-10-01 19:24:40 | 2026-10-01 22:24:40 | A7-forge-2D- · [`fd08f9e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/fd08f9e9981355842a5b688f9658976db5bf40a0) | Motor de pincéis V2 e grafo ordenado de nós para autoria reutilizável. |
| 2026-10-01 20:57:55 | 2026-10-01 23:57:55 | A7-forge-2D- · [`87c77eb`](https://github.com/Softdown-prog/A7-forge-2D-/commit/87c77eb4742173ae0de4bed70b8185b1739bbe4a) | Geometria contínua e distribuição espaçada de pincéis. |
| 2026-10-02 06:16:25 | 2026-10-02 09:16:25 | A7-forge-2D- · [`22da64a`](https://github.com/Softdown-prog/A7-forge-2D-/commit/22da64ac4e67901e90f6d57ed31f5bed06926754) | Dinâmica de pincel ao longo de caminhos. |
| 2026-10-02 06:16:53 | 2026-10-02 09:16:53 | A7-forge-2D- · [`5a2bf68`](https://github.com/Softdown-prog/A7-forge-2D-/commit/5a2bf68e12583b7233e40f5feb3759ababc28ff4) | Agregados hierárquicos com profundidade limitada a cinco. |
| 2026-10-02 06:18:17 | 2026-10-02 09:18:17 | A7-forge-2D- · [`23673a4`](https://github.com/Softdown-prog/A7-forge-2D-/commit/23673a48e27fa568b253d5b2ae3f7f329abb1c8a) | Nós de caminho/dispersão dinâmicos e dispersão por grupos. |
| 2026-10-02 06:47:40 | 2026-10-02 09:47:40 | A7-forge-2D- · [`23da69a`](https://github.com/Softdown-prog/A7-forge-2D-/commit/23da69a593b9fbcbf77e525dc4edd5196643cc3a) | Matriz de referências open-source, atribuições e avisos de licença. |
| 2026-10-02 11:11:50 | 2026-10-02 14:11:50 | A7-forge-2D- · [`cd3ec39`](https://github.com/Softdown-prog/A7-forge-2D-/commit/cd3ec398d48ac2f530bb4f5ac5ad435dc5dd5085) | Caminhos vetoriais move,line,quadratic,cubic,close; contornos distintos. |
| 2026-10-02 18:40:12 | 2026-10-02 21:40:12 | A7-forge-2D- · [`1762dc4`](https://github.com/Softdown-prog/A7-forge-2D-/commit/1762dc44b6ca26eeeeacf3deeb89c2854892ada3) | Geometria de galhos V2 com topologia e semente preservadas. |
| 2026-10-02 18:40:51 | 2026-10-02 21:40:51 | A7-forge-2D- · [`1dfd51b`](https://github.com/Softdown-prog/A7-forge-2D-/commit/1dfd51bd5c4d19a208025c3a811cd03fc8a8e172) | Portão do planejador vegetal para identidade dos galhos. |
| 2026-10-03 09:39:17 | 2026-10-03 12:39:17 | Ch_blender · [`76172a8`](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | Migra CH Blender do City Horizon para repositório dedicado. |
| 2026-10-03 10:46:16 | 2026-10-03 13:46:16 | A7-forge-2D- · [`6266aea`](https://github.com/Softdown-prog/A7-forge-2D-/commit/6266aea4412ce01ceba712b9f128d1e20a38ec37) | Compara mesma intenção de ipê em quatro direções; mede cor, margens e estrutura. |
| 2026-10-04 18:29:13 | 2026-10-04 21:29:13 | Ch_blender · [`1bcc091`](https://github.com/Softdown-prog/Ch_blender/commit/1bcc091196a6cf8fb4267ba7a60316a430dbc54c) | Núcleo CH Texture Forge procedural. |
| 2026-10-06 11:22:46 | 2026-10-06 14:22:46 | A7-forge-2D- · [`601ee80`](https://github.com/Softdown-prog/A7-forge-2D-/commit/601ee809288c8389de10b6821f126237a7275799) | Empacotador genérico de animação 2D. |
| 2026-10-06 11:52:46 | 2026-10-06 14:52:46 | A7-forge-2D- · [`78bbe70`](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb) | Gerador de animação pixel-native. |
| 2026-10-06 11:53:41 | 2026-10-06 14:53:41 | A7-forge-2D- · [`8414f83`](https://github.com/Softdown-prog/A7-forge-2D-/commit/8414f83b0f1056d976bb5b9356ee4acc24835bf5) | Receita 32×48 com âncora 16,46 e duração de 140 ms. |
| 2026-10-06 13:48:27 | 2026-10-06 16:48:27 | A7-forge-2D- · [`1b2cd0e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/1b2cd0e339828a32b9d04a04a79a50abf1458942) | Revisão 7 de árvore estruturada por referência fotográfica, sem copiar pixels. |
| 2026-10-07 05:02:42 | 2026-10-07 08:02:42 | A7-forge-2D- · [`a574865`](https://github.com/Softdown-prog/A7-forge-2D-/commit/a5748653cb5f8404d394258545461ce183f10a60) | Receita de mago: inicia revisão do personagem. |
| 2026-10-07 05:09:15 | 2026-10-07 08:09:15 | A7-forge-2D- · [`aa917a2`](https://github.com/Softdown-prog/A7-forge-2D-/commit/aa917a28e45b6bbfa482e8c1ca07c7444f55f29b) | Reformula silhueta completa e evita vazamento das características anteriores. |
| 2026-10-07 05:20:33 | 2026-10-07 08:20:33 | A7-forge-2D- · [`8d37424`](https://github.com/Softdown-prog/A7-forge-2D-/commit/8d3742479efff78c9bfdd615b7eaff0fcc586eb8) | Refina sombreamento e rosto do mago. |
| 2026-10-29 14:57:44 | 2026-10-29 17:57:44 | Terrania · [`7aedc09`](https://github.com/Softdown-prog/Terrania/commit/7aedc099cb1debadb0d730bf8b1c0998bfa80924) | Inicia Terrania Origins com Canvas 2D procedural e multiplayer experimental. |
| 2026-11-07 21:29:47 | 2026-11-08 00:29:47 | Terrania · [`fc4d579`](https://github.com/Softdown-prog/Terrania/commit/fc4d579df6c0e856d0059a36609986cb46ff90f5) | Reestrutura render Canvas: mundo, atores, animação, efeitos, cenário e terreno. |
| 2026-12-06 13:36:50 | 2026-12-06 16:36:50 | Ch_blender · [`5589b87`](https://github.com/Softdown-prog/Ch_blender/commit/5589b87509c1a923eaad37a5f36f164409a1df01) | Planeja lotes de tiles procedurais com limites, sem lançar Blender. |
| 2026-12-06 13:37:44 | 2026-12-06 16:37:44 | Ch_blender · [`935367e`](https://github.com/Softdown-prog/Ch_blender/commit/935367ee2c60a896b9e6d42398e400f774de6490) | Explicita estágios de conversão a partir do código-fonte real. |
| 2026-12-06 14:28:31 | 2026-12-06 17:28:31 | Ch_blender · [`8e2ad04`](https://github.com/Softdown-prog/Ch_blender/commit/8e2ad04d9a78eca1edfe5a5278890a4a4f7be8f3) | Integra planner procedural (PR #11). |
| 2026-12-06 22:04:37 | 2026-12-07 01:04:37 | Ch_blender · [`e1284a3`](https://github.com/Softdown-prog/Ch_blender/commit/e1284a3ae5e7a22d1e8dc963b57688e056a9becd) | Corrige exportação nativa de terreno e registra piloto de oito chunks. |
| 2026-12-10 22:13:16 | 2026-12-11 01:13:16 | A7-forge-2D- · [`d6f3d8e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/d6f3d8e94bd76dce2b323f24812fc4af55d8ed8a) | Verificação determinística do Lote 002 no núcleo Canvas. |
| 2026-12-11 01:47:29 | 2026-12-11 04:47:29 | A7-forge-2D- · [`ae60a3e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/ae60a3e0804110657cf65c4a453ea6da3ac79e51) | Grafo editável de partes compartilha intenção de autoria. |
| 2026-12-11 02:09:29 | 2026-12-11 05:09:29 | A7-forge-2D- · [`73cd31d`](https://github.com/Softdown-prog/A7-forge-2D-/commit/73cd31d92394f70f285e930e6946c9d3b30168a9) | Adaptadores de conjuntos e contornos articulados a partir do grafo. |
| 2026-12-11 19:55:52 | 2026-12-11 22:55:52 | A7-forge-2D- · [`821320e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/821320e3fa395317d18ce8c248d3b22b0d729232) | Roteamento de objetivos geométricos para autoria exata ou aprendida. |
| 2026-12-12 00:54:26 | 2026-12-12 03:54:26 | Ch_blender · [`499f103`](https://github.com/Softdown-prog/Ch_blender/commit/499f1031f34482027db1c598c24830302a766dc1) | Exporta GIF de revisão da caminhada e folha candidata V2. |
| 2026-12-15 21:13:16 | 2026-12-16 00:13:16 | A7-forge-2D- · [`bb8b6fc`](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) | Piloto CPU do operador A7 para propostas e revisão de NPCs CH Blender. |

## 6. Registro prospectivo de cada evolução

Formato para acrescentar ao diário quando houver mudança real, sem completar informações retrospectivas de memória:

```yaml
id: PIPE-AAAA-MM-DD-NNN
data_hora_brt: AAAA-MM-DDTHH:MM:SS-03:00
data_hora_utc: AAAA-MM-DDTHH:MM:SSZ
projeto: 
modulo:
decisao_do_desenvolvedor:
problema_e_motivo:
entrada_e_contrato:
como_foi_implementado:
arquivos_alterados:
commit_original:
link_do_commit:
testes_executados_e_resultados:
artefatos_e_sha256:
comparacao_antes_depois:
criterio_de_aprovacao:
status: candidato
limitacoes_ou_pendencias:
proxima_decisao:
```

Preservar fontes originais, atribuições e licenças, resultados positivos **e** negativos; distinguir datas de autoria, commit, publicação e revisão. Guardar históricos privados íntegros em local privado, com referência e data somente quando necessário. Não registrar tokens, credenciais ou dados de terceiros. Não iniciar testes nem renderizações apenas para preencher campos do passado.

**Escopo desta rodada:** leitura retrospectiva dos contratos e das revisões; não foram executados CI, builds ou renders novos. A trajetória do Antigravity encontra-se no capítulo 23; conversas locais ainda não recuperadas não foram representadas como consultadas.
