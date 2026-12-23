# Ferramentas de jogos por tarefa

[Índice](README.md) · [CH Blender](13-ch-blender.md) · [Forge 2D](14-asset-forge.md) · [Inventário dos módulos](16-modulos.csv)

## Montar um mapa jogável

O [editor SDL3 de Terranium](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/tools/map_editor/README.md) trabalha em chunks separados e exige publicação explícita. No City Horizon, o [Map Forge](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/map_forge/README.md) lê terrenos, objetos e cenários na árvore de execução. Ao exportar e ativar um cenário, o editor atualiza a escolha indicada em active_scenario.txt. Quando uma edição não aparece, confira primeiro qual cenário o jogo abriu.

| Etapa | Ferramenta e uso |
|---|---|
| Preparar piso | O [Tile Pipeline](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/tiles/README.md) reúne o trabalho de chão e caminhos. O [Terrain Blend](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/terrain_blend/run_terrain_blend_pipeline.py) aplica transições entre materiais. A [suíte em tools_python](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/terrain_blend/tests/test_terrain_blend.py) oferece uma referência de teste separada. |
| Variar edifícios | O [CH_MASK_V1](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/asset_masks/mask_contract.py) identifica regiões que podem receber paleta ou textura. O [validador](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/asset_masks/validate_mask_asset.py) permite inspecionar o material antes de compor o bairro. |
| Posicionar | O [CH Math Worker](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_math_worker/README.md) centraliza cálculos de geometria e projeção. As [regras de colocação](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/docs/map_forge/phase_e_placement_engine.md) orientam a integração no mapa. |
| Projetar estradas | O CH Blender registra contratos distintos para [conectividade](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/docs/CH_PROCEDURAL_ROAD_GRAPH_V1.md), [malha](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/docs/CH_PROCEDURAL_ROAD_MESH_V1.md) e [navegação](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/docs/CH_PROCEDURAL_ROAD_NAV_V1.md). Uma emenda visual correta ainda pode deixar uma rota sem conexão. |

## Escolher o personagem de referência

O [Character Forge](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_system_asset_visitor_walk_south.py) contém o estudo de caminhada sul. O [Visitor Forge 2D](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/visitor_forge_2d/README.md) investigou poses e receitas de arte. Na sessão de 27/09/2026 às 22h16 de Brasília, o autor indicou o CH Actor como referência de pedestre para o mapa. Usar o candidato antigo para julgar o pedestre atual misturaria duas experiências.

O [CH Actor Lab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/README.md) fixa a câmera ortográfica em 45° de rotação horizontal e 30° de elevação e gira o ator. O [CH Character Studio](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_character_studio/README.md) separa aparência, paletas, máscaras e objetos de mão do movimento aprovado. O quadro mede 48 × 64 px e o apoio fica em (24, 60). A caminhada usa oito quadros. Confira o sentido pelos nomes das linhas, pois os dois documentos listam as direções em ordens diferentes.

A [validação de caminhada](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/scripts/validate_rendered_walk.py) e os [estudos direcionais da personagem de limpeza](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/scripts/render_worker_cleaner_female_directions.py) registram outros experimentos. Para revisão, o [CH Animation Preview / Video Lab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/animation_preview/README.md) conserva PNGs individuais e deriva GIF, MP4 ou WebM. Se o vídeo parecer saltar um passo, compare os PNGs antes de modificar a receita.

## A7 Dataset Forge e Drawing Lab

O [Dataset Forge](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/README.md) reúne geração e estudo de exemplos. A passagem de módulos entre projetos está descrita na [migração da animação](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/docs/CHARACTER_ANIMATION_MIGRATION.md), que identifica a revisão de origem do Asset Forge. Ela preserva quatro trilhas independentes, interpolação de ângulos locais, cinemática direta e fechamento do ciclo. A exportação de PNG, GIF e manifesto também foi portada.

- O [Lote 006](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/docs/GEOMETRY_ARTICULATION.md) especifica dez topologias de articulação planar e uma divisão planejada de 800 exemplos para treino e 200 para validação. São metas do lote.
- O [Drawing Lab V1](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/docs/DRAWING_EFFECT_ANIMATION.md) anima fogo, fumaça, água, gosma e orbe por operadores determinísticos. A [extensão V2](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/docs/DRAWING_ORGANIC_MOTION.md) controla ciclos e intensidade. Compare o primeiro quadro com o reinício do clipe para avaliar a emenda.
- O [Graphics Core](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/docs/GRAPHICS_CORE.md) experimenta cenas vetoriais, gradientes e composição por CPU com Skia opcional. O [operador do Forge](04-operador.md) usa critérios de avaliação próprios.

## Produzir som e revisar no jogo

O [CH Audio Lab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_audio_lab/README.md) separa a geração da fonte e o tratamento para reprodução. A versão [A7 Audio Lab](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_audio_lab/README.md) preservou os contratos em uma cópia mantida separadamente. O orquestrador aceita arquivos e geradores. O worker pode limpar ruído, masterizar, exportar OGG Vorbis a 48 kHz e validar. Para comparar duas versões, guarde fonte e relatório de tratamento.

No Lan House Simulator, a [receita da máquina de vendas](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/authoring/recipes/vending_machine_study.json) e os [sons de teclado, mouse, dinheiro e venda](https://github.com/Softdown-prog/Lan-House-Simulator/tree/06129074dfeac10b560b5714438fc3f793212f4d/assets/audio) documentam necessidades reais do jogo. A presença dos OGG não identifica qual gerador produziu cada som. A [captura do ator Canvas](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/scripts/capture_actor_volume.mjs) permite comparar uma versão anterior com a atual, e a [verificação de sprites](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/scripts/verify_actor_sprites.mjs) cobre os arquivos de personagem.

Em Terrania, o [piloto do Gigante de Gelo](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/README.md) usa 24 quadros. Os formatos posteriores estão no [capítulo do CH Blender](13-ch-blender.md). O [piloto isolado de QA](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/qa-autonomous/README.md) reaproveita um cenário de jogo. A [ferramenta SAC da Data Library](https://github.com/Softdown-prog/Data_libray/blob/98ca6986b79fa81f6a1595fb8a6d4950c757fe86/scripts/sac_terrania_generated_build_evidence.mjs) inspeciona um artefato Angular gerado. São verificações complementares de comportamento e de compilação.

## A7 Audio Lab · da geração à revisão e integração sonora

**Recorte indicado em 23/12/2026:** [tools/a7_audio_lab](https://github.com/Softdown-prog/A7-forge-2D-/tree/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab). O [README](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/README.md) registra a origem no CH Audio Lab do City Horizon e a cópia mantida separadamente no A7. A migração preservou os contratos CH_AUDIO_GENERATION_V1, CH_AUDIO_LAB_REPORT_V1 e CH_AUDIO_ASSET_REPORT_V1.

### Migração e decisões datadas

| Data de Brasília | Revisão conferida | Etapa |
|---|---|---|
| 12/10/2026 08h02min14s | [512e375](https://github.com/Softdown-prog/A7-forge-2D-/commit/512e375bf0452dfb497bb51e68e3235a3a60fb78) | Migração do orquestrador `audio_lab.py`. |
| 12/10/2026 08h02min16s | [2b49b6a](https://github.com/Softdown-prog/A7-forge-2D-/commit/2b49b6a3a1c2d364d0c2f757abd65969edba43d9) | Migração do worker de masterização e validação. |
| 12/10/2026 08h02min19s | [cab08a5](https://github.com/Softdown-prog/A7-forge-2D-/commit/cab08a59356d8d38b64a9b59145f46474a02def8) | Adaptador opcional de API Stable Audio. |
| 12/10/2026 08h02min23s | [d2debe2](https://github.com/Softdown-prog/A7-forge-2D-/commit/d2debe2d6ed6bb5f09c0711fa6ea908a1e5b435e) | Adaptador de Stable Audio 3 local por CPU. |
| 13/10/2026 16h04 | [167940d](https://github.com/Softdown-prog/A7-forge-2D-/commit/167940d3b91e24e58365d99719799d2be75e98b4) | Integração do arquivo de clique mouse aprovado nos controles do Lan House Simulator. |
| 13/10/2026 21h30 | [b712550](https://github.com/Softdown-prog/A7-forge-2D-/commit/b712550b2e6469cd57881c0e76021436cd0e38e9) | Histórico de revisão de gravações reais de teclado. |
| 13/10/2026 21h49 | [c9513c4](https://github.com/Softdown-prog/A7-forge-2D-/commit/c9513c4c259c25c8066e834a36a9c32c11aa6555) | Revisão de gravações de refrigerante, com workflow e script específicos. |
| 15/10/2026 23h55 | [897bd2e](https://github.com/Softdown-prog/A7-forge-2D-/commit/897bd2ea2a8048ad4807f103776d00253f1ebcc5) | Histórico da seleção de candidato sonoro do correio, tratado pelo laboratório. |

Os seis commits da migração, clique e refrigerante foram abertos diretamente; teclado e correio são metadados localizados no histórico.

### Como a ferramenta funciona

| Arquivo | Decisão de implementação |
|---|---|
| [audio_lab.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/audio_lab.py) | Separar prompt/receita e provedor de geração do master WAV e da etapa de preparo para runtime. Aceita fontes existentes, geração sintética determinística para smoke e provedor externo por comando. |
| [audio_asset_worker.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/audio_asset_worker.py) | Limpeza opcional de ruído e graves, masterização por perfil de efeito/ambiente/música, fades e normalização; FFprobe confirma formato, duração e canais; exportação OGG Vorbis 48 kHz com hash e relatório. |
| [providers/stable_audio_local.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/providers/stable_audio_local.py) | Adaptador CPU para backend Stable Audio 3 TFLite/LiteRT de terceiros, com revisão upstream fixada, cache externo de pesos e modo de efeitos/música; não é modelo neural de áudio treinado pelo A7. |
| [providers/stability_audio.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/providers/stability_audio.py) | Alternativa de API de texto para áudio, produz master WAV para o mesmo pipeline. Credenciais externas ao JSON, sem exposição nos relatórios. |
| [vending_impacts.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/vending_impacts.py) | Filtrar componentes percussivos de gravações, reduzir ruído estacionário, identificar até seis impactos fortes e compactar os recortes. Não garante separar voz/fundo quando há sobreposição sonora. |
| [jobs/smoke_ui_click.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/629b3cf9ac61cc7263db211748377a2d47cdcb8f/tools/a7_audio_lab/jobs/smoke_ui_click.json) | Fixture de 0,45 s, seed 1234, canal mono, sem registro automático; valida funcionamento, não qualidade artística. |

**Decisão central:** preservar a fonte e o contrato, permitir trocar o gerador sem reimplementar masterização, validar o resultado e só registrar asset aprovado no jogo. As dependências/modelos externos e seus termos permanecem distintos dos scripts e contratos do projeto. Nenhum download, chamada de API, geração de áudio ou novo teste foi realizado nesta revisão.
