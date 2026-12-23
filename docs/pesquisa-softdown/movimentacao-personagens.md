# Ferramentas Python para movimentação de personagens

**22/12/2026** · Softdown — documentação de pesquisa e desenvolvimento

[Índice](README.md) · [Origem dos prompts](origem-prompts-pipeline.md) · [Animação no Terranium](07-animacoes.md) · [Asset Forge](14-asset-forge.md) · [Inventário](16-modulos.csv)

## Problema e evolução datada

- **26–30/08/2026:** o Terranium original tem animações por direção em PNG e manifestos; os seis commits de 2d2 estão em [05-terranium.md](05-terranium.md). A caminhada precisou de revisão de amplitude, angulação, posição dos membros e tamanho.
- **30/08:** prompt recuperado para um intermediário manipulável 2D→3D→2D, com esqueleto, presets de caminhada e câmera fixa. O [capítulo dos prompts](origem-prompts-pipeline.md) registra a especificação daquela sessão.
- **12/09:** pilotagem da caminhada humana do City Horizon, primeiro em uma direção e quatro quadros, depois quatro direções. Problemas de T-pose, retarget e instalação do Unity foram documentados nas sessões. O Blender passou a ser empregado como ferramenta externa de produção.
- **24/09:** [candidato direcional do Visitor Forge](https://github.com/Softdown-prog/City-horizon-/commit/4a850511043015d8f85f634c89f4cc656a4eb284); **01/10:** [migração do Forge](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836) para estudo independente.
- **06/10:** [gerador de personagens em pixels](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb).
- **06/12:** [piloto procedural volumétrico do pirata](https://github.com/Softdown-prog/A7-forge-2D-/commit/39c24a19599c048a53f6191d063b0aaf27ca9209), partes vinculadas e animação. Entre 11 e 16/12 o [diário Dot](diario-dot.md) registra Mago, Golem, pirata, monstros e montarias, com revisão em escala de jogo.

## O que os scripts fazem

A revisão City Horizon `00d54ab69dec79f7c6d4ac00e66ec7a52396ebee` (14/10/2026) contém o [renderizador da caminhada canônica](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_canonical_walk_directions.py). Conferido diretamente: usa amostras biomecânicas 25, 1, 9 e 17, gira o modelo fisicamente em Z para SE/SW/NW/NE, usa RGBA 256×256 e remove somente a deriva progressiva do quadril na direção de avanço. O [validador de caminhada](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/validate_rendered_walk.py) mede translação do quadril e bounds das malhas avaliadas nos quatro quadros; não certifica por si só qualidade artística.

A revisão A7 `59503a6e8d85216a65f4a2350809357ad9e073b1` (22/12/2026, 22h26 de Brasília) contém o núcleo de articulação e movimento. O [contato horizontal](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_contact.py) valida intervalos ordenados, partes rígidas e transições suavizadas; não resolve IK da perna. O [foot IK](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_ik.py) trata alvos dos tornozelos, contato com chão, intervalos por perna e limites de deslocamento da pelve. É um mecanismo separado da simples ancoragem. O restante do núcleo inclui ligaduras, skinning, poses, diagnóstico, cinemática inversa, sequência de animação e prévia.

## Inventário de código para consulta

Os caminhos a seguir provêm do inventário de revisões fixadas. A data da revisão consultada não significa a data inicial de cada arquivo. O índice permite investigar cada um sem depender de uma descrição genérica. Alguns módulos de ferramentas também aparecem em mais de um repositório por migração.

### City Horizon · Blender Sprite Factory (24 arquivos no inventário)

- [`scripts/compatibility_render.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/compatibility_render.py)
- [`scripts/create_city_horizon_worker_female_v1.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/create_city_horizon_worker_female_v1.py)
- [`scripts/create_worker_cleaner_female_gp_v1.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/create_worker_cleaner_female_gp_v1.py)
- [`scripts/inspect_hips_curves.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/inspect_hips_curves.py)
- [`scripts/inspect_mixamo_fbx.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/inspect_mixamo_fbx.py)
- [`scripts/inspect_mixamo_materials.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/inspect_mixamo_materials.py)
- [`scripts/make_canonical_walk_runtime.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/make_canonical_walk_runtime.py)
- [`scripts/make_cleaner_female_runtime.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/make_cleaner_female_runtime.py)
- [`scripts/make_gait_previews.ps1`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/make_gait_previews.ps1)
- [`scripts/make_runtime_sizes.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/make_runtime_sizes.py)
- [`scripts/make_worker_cleaner_female_runtime.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/make_worker_cleaner_female_runtime.py)
- [`scripts/probe_mixamo_bounds.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/probe_mixamo_bounds.py)
- [`scripts/probe_mixamo_motion.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/probe_mixamo_motion.py)
- [`scripts/probe_render_anchor.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/probe_render_anchor.py)
- [`scripts/probe_walk_foot_poses.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/probe_walk_foot_poses.py)
- [`scripts/render_candidate_ch03_checkpoint.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_candidate_ch03_checkpoint.py)
- [`scripts/render_canonical_walk_directions.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_canonical_walk_directions.py)
- [`scripts/render_ch22_skin_on_canonical_checkpoint.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_ch22_skin_on_canonical_checkpoint.py)
- [`scripts/render_cleaner_female_canonical_walk.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_cleaner_female_canonical_walk.py)
- [`scripts/render_cleaner_female_visual_checkpoint.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_cleaner_female_visual_checkpoint.py)
- [`scripts/render_mixamo_walk_se.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_mixamo_walk_se.py)
- [`scripts/render_worker_cleaner_female_directions.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/render_worker_cleaner_female_directions.py)
- [`scripts/setup_worker_cleaner_custom_model.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/setup_worker_cleaner_custom_model.py)
- [`scripts/validate_rendered_walk.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/validate_rendered_walk.py)

### City Horizon · Character Forge (8 arquivos no inventário)

- [`bootstrap_makehuman_assets.sh`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/bootstrap_makehuman_assets.sh)
- [`bootstrap_mpfb.sh`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/bootstrap_mpfb.sh)
- [`mpfb_create_basic_human.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_basic_human.py)
- [`mpfb_create_stylized_visitor.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_stylized_visitor.py)
- [`mpfb_create_stylized_visitor_v2.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_stylized_visitor_v2.py)
- [`mpfb_create_system_asset_visitor.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_system_asset_visitor.py)
- [`mpfb_create_system_asset_visitor_walk_south.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_create_system_asset_visitor_walk_south.py)
- [`mpfb_probe.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/mpfb_probe.py)

### City Horizon · CH Actor Lab (9 arquivos no inventário)

- [`build_clothing_masks.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_clothing_masks.py)
- [`build_clown_costume.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_clown_costume.py)
- [`build_clown_release.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_clown_release.py)
- [`build_profession_equipment.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_profession_equipment.py)
- [`build_umbrella_overlays.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_umbrella_overlays.py)
- [`compose_blender_umbrella_final.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/compose_blender_umbrella_final.py)
- [`compose_blender_umbrella_study.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/compose_blender_umbrella_study.py)
- [`software_render.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/software_render.py)
- [`validate_clown_costume.py`](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/validate_clown_costume.py)

### A7 Forge · Motion Rig (21 arquivos no inventário)

- [`anatomical_contours.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/anatomical_contours.py)
- [`articulation_verifier.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/articulation_verifier.py)
- [`contour_verifier.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/contour_verifier.py)
- [`planar_articulation.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/planar_articulation.py)
- [`volume_abyssal_rig.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_abyssal_rig.py)
- [`volume_air_phase.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_air_phase.py)
- [`volume_animation.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation.py)
- [`volume_animation_diagnostics.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_diagnostics.py)
- [`volume_animation_preview.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_preview.py)
- [`volume_animation_review.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_review.py)
- [`volume_cast_event.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_cast_event.py)
- [`volume_foot_contact.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_contact.py)
- [`volume_foot_ik.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_ik.py)
- [`volume_ik.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik.py)
- [`volume_ik_clip.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik_clip.py)
- [`volume_ik_rig.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik_rig.py)
- [`volume_pirate_walk.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_pirate_walk.py)
- [`volume_rig.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_rig.py)
- [`volume_rig_spec.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_rig_spec.py)
- [`volume_skin.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_skin.py)
- [`volume_walk_preview.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_walk_preview.py)

## Critério de revisão

Uma caminhada convincente exige coerência da pose entre quadros e vistas, apoio e pivô estáveis, escala adequada, ciclos sem salto, concordância entre deslocamento no jogo e movimento visual, roupa e equipamento acompanhando o rig. A aprovação estrutural, a renderização bem-sucedida e a validação dentro do jogo são etapas distintas. Os testes não foram reexecutados nesta revisão; os quatro módulos explicados acima foram lidos diretamente.
