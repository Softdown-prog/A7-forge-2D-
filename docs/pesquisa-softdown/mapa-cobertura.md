# Mapa de cobertura do inventário técnico

**22/12/2026** · Consolidação de caminhos do [inventário 16-modulos.csv](16-modulos.csv).

[Índice](README.md) · [CH Blender](13-ch-blender.md) · [Asset Forge](14-asset-forge.md) · [Ferramentas complementares](15-oficinas.md) · [SoftVideo](softvideo.md)

A conferência programática encontrou **1384 registros, 1384 chaves únicas (repositório + revisão + caminho)** e nenhuma linha fora do formato esperado. A tabela resume o inventário já coletado, não representa novas implementações ou execução de cada arquivo. Os dois repositórios com versões migradas podem conter conteúdo em comum; contar caminhos não é contar ferramentas independentes.

## Distribuição por repositório

| Repositório | Caminhos |
|---|---:|
| City-horizon- | 469 |
| Ch_blender | 327 |
| A7-forge-2D- | 240 |
| A7-dataset- | 194 |
| Terrania | 100 |
| tools_python | 41 |
| Lan-House-Simulator | 11 |
| Data_libray | 1 |
| 2d2 | 1 |
| **Total** | **1384** |

## Famílias de caminhos

| Repositório | Grupo | Caminhos | Fonte fixada (exemplo) |
|---|---|---:|---|
| 2d2 | `tools/map_editor` | 1 | [a2ad28e](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/tools/map_editor/src/MapEditor.cpp) |
| A7-dataset- | `a7_dataset` | 194 | [d54d10c](https://github.com/Softdown-prog/A7-dataset-/blob/d54d10c89fa156f969a5225e0bb08aa3cf60b4c6/a7_dataset/__init__.py) |
| A7-forge-2D- | `tools/a7_audio_lab` | 5 | [59503a6](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_audio_lab/audio_asset_worker.py) |
| A7-forge-2D- | `tools/a7_dev_pool` | 1 | [59503a6](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_dev_pool/dev_pool.py) |
| A7-forge-2D- | `tools/a7_operator_engine` | 27 | [59503a6](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_operator_engine/__main__.py) |
| A7-forge-2D- | `tools/lhs-mcp` | 28 | [59503a6](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/lhs-mcp/a7-smoke.mjs) |
| A7-forge-2D- | `tools/visitor_forge_2d` | 179 | [59503a6](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/__init__.py) |
| Ch_blender | `tools/blender_bake_runner.py` | 1 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/blender_bake_runner.py) |
| Ch_blender | `tools/ch_blender` | 38 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/ch_blender/agent_capabilities.py) |
| Ch_blender | `tools/ch_texture_forge` | 1 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/ch_texture_forge/ch_texture_forge.py) |
| Ch_blender | `tools/procedural` | 7 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/procedural/audit_ground.py) |
| Ch_blender | `tools/terrania` | 102 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/terrania/actor_job.py) |
| Ch_blender | `tools/tycoon_photo_studio` | 178 | [499f103](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/tycoon_photo_studio/attraction_entry_style_pass.py) |
| City-horizon- | `tools/animation_preview` | 9 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/animation_preview/capture_sequence.py) |
| City-horizon- | `tools/asset_calibration_tool.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/asset_calibration_tool.py) |
| City-horizon- | `tools/asset_catalog_ingest.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/asset_catalog_ingest.py) |
| City-horizon- | `tools/asset_masks` | 13 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/asset_masks/apply_mask_variant.py) |
| City-horizon- | `tools/audio_asset_worker.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/audio_asset_worker.py) |
| City-horizon- | `tools/blender_bake_runner.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_bake_runner.py) |
| City-horizon- | `tools/blender_sprite_factory` | 24 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/blender_sprite_factory/scripts/compatibility_render.py) |
| City-horizon- | `tools/carousel_production_gate.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/carousel_production_gate.py) |
| City-horizon- | `tools/ch_actor_lab` | 9 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/build_clothing_masks.py) |
| City-horizon- | `tools/ch_audio_lab` | 3 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_audio_lab/ch_audio_lab.py) |
| City-horizon- | `tools/ch_blender` | 39 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_blender/agent_worker.py) |
| City-horizon- | `tools/ch_character_studio` | 34 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_character_studio/blender_character_base.py) |
| City-horizon- | `tools/ch_math_worker` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_math_worker/worker.py) |
| City-horizon- | `tools/character_forge` | 8 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/character_forge/bootstrap_makehuman_assets.sh) |
| City-horizon- | `tools/clean_building_export_guides.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/clean_building_export_guides.py) |
| City-horizon- | `tools/coaster_sdl_proof` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/coaster_sdl_proof/coaster_sdl_visual_proof.cpp) |
| City-horizon- | `tools/crosswalk_runtime_integration.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/crosswalk_runtime_integration.py) |
| City-horizon- | `tools/extract_ground_tile_sheet.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/extract_ground_tile_sheet.py) |
| City-horizon- | `tools/extract_reference_tile_sheet.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/extract_reference_tile_sheet.py) |
| City-horizon- | `tools/extract_ui_icons.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/extract_ui_icons.py) |
| City-horizon- | `tools/fix_sidewalk_test_gate.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/fix_sidewalk_test_gate.py) |
| City-horizon- | `tools/generate_build_thumbnails.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_build_thumbnails.py) |
| City-horizon- | `tools/generate_dirt_paths.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_dirt_paths.py) |
| City-horizon- | `tools/generate_road_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_road_tiles.py) |
| City-horizon- | `tools/generate_sand_paths.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_sand_paths.py) |
| City-horizon- | `tools/generate_sidewalk_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_sidewalk_tiles.py) |
| City-horizon- | `tools/generate_stone_paths.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_stone_paths.py) |
| City-horizon- | `tools/generate_wood_paths.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/generate_wood_paths.py) |
| City-horizon- | `tools/ground_overlays_heightfield_patch.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ground_overlays_heightfield_patch.py) |
| City-horizon- | `tools/ground_tile_worker.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ground_tile_worker.py) |
| City-horizon- | `tools/inspect_water_surface_v2.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/inspect_water_surface_v2.py) |
| City-horizon- | `tools/install_tool_cursors.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/install_tool_cursors.py) |
| City-horizon- | `tools/integrate_money_spend_fx.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/integrate_money_spend_fx.py) |
| City-horizon- | `tools/make_pedestrian_clothing_variants.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/make_pedestrian_clothing_variants.py) |
| City-horizon- | `tools/map_forge` | 27 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/map_forge/__init__.py) |
| City-horizon- | `tools/normalize_atomic_path_tile.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/normalize_atomic_path_tile.py) |
| City-horizon- | `tools/polish_road_sprites.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/polish_road_sprites.py) |
| City-horizon- | `tools/prepare_building_sprite.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_building_sprite.py) |
| City-horizon- | `tools/prepare_coast_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_coast_tiles.py) |
| City-horizon- | `tools/prepare_crop_overlay.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_crop_overlay.py) |
| City-horizon- | `tools/prepare_four_wheel_vehicle_animation.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_four_wheel_vehicle_animation.py) |
| City-horizon- | `tools/prepare_grass_concrete_path.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_grass_concrete_path.py) |
| City-horizon- | `tools/prepare_pedestrian_animation.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_pedestrian_animation.py) |
| City-horizon- | `tools/prepare_seagull_flight.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_seagull_flight.py) |
| City-horizon- | `tools/prepare_seagull_south_variant.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_seagull_south_variant.py) |
| City-horizon- | `tools/prepare_sidewalk_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_sidewalk_tiles.py) |
| City-horizon- | `tools/prepare_ui_art.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_ui_art.py) |
| City-horizon- | `tools/prepare_ui_overlay_asset.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_ui_overlay_asset.py) |
| City-horizon- | `tools/prepare_ui_state_atlas.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_ui_state_atlas.py) |
| City-horizon- | `tools/prepare_water_layers_v2.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_water_layers_v2.py) |
| City-horizon- | `tools/prepare_water_surface_v2.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/prepare_water_surface_v2.py) |
| City-horizon- | `tools/process_decor_alpha_edges.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/process_decor_alpha_edges.py) |
| City-horizon- | `tools/promote_stone_floor_runtime.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/promote_stone_floor_runtime.py) |
| City-horizon- | `tools/promote_wood_path_runtime.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/promote_wood_path_runtime.py) |
| City-horizon- | `tools/rail_visual_proof` | 9 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/rail_visual_proof/audit_prerendered_scale.py) |
| City-horizon- | `tools/render_money_spend_fx_proof.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/render_money_spend_fx_proof.py) |
| City-horizon- | `tools/runtime_packaging` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/runtime_packaging/package_carousel_512_runtime.py) |
| City-horizon- | `tools/runtime_promotion_requests` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/runtime_promotion_requests/promote_classic_steel_body_v1.py) |
| City-horizon- | `tools/terrain_blend` | 4 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/terrain_blend/apply_terrain_blend.py) |
| City-horizon- | `tools/tile_geometry.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/tile_geometry.py) |
| City-horizon- | `tools/tiles` | 2 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/tiles/material_transition_worker.py) |
| City-horizon- | `tools/tycoon_photo_studio` | 183 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/tycoon_photo_studio/attraction_entry_style_pass.py) |
| City-horizon- | `tools/ui_capture` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ui_capture/weather_ui_capture_stub.cpp) |
| City-horizon- | `tools/validate_ground_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/validate_ground_tiles.py) |
| City-horizon- | `tools/validate_path_tiles.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/validate_path_tiles.py) |
| City-horizon- | `tools/visitor_forge_2d` | 52 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/visitor_forge_2d/build_rotation_bundle.py) |
| City-horizon- | `tools/visual_reference_gate.py` | 1 | [00d54ab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/visual_reference_gate.py) |
| Data_libray | `scripts` | 1 | [98ca698](https://github.com/Softdown-prog/Data_libray/blob/98ca6986b79fa81f6a1595fb8a6d4950c757fe86/scripts/sac_terrania_generated_build_evidence.mjs) |
| Lan-House-Simulator | `scripts` | 11 | [0612907](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/scripts/capture_actor_volume.mjs) |
| Terrania | `qa-autonomous` | 4 | [d636463](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/qa-autonomous/cli.mjs) |
| Terrania | `scripts` | 96 | [d636463](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/add_west.py) |
| tools_python | `asset_masks` | 13 | [01604c5](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/asset_masks/apply_mask_variant.py) |
| tools_python | `scripts` | 24 | [01604c5](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/scripts/compatibility_render.py) |
| tools_python | `terrain_blend` | 4 | [01604c5](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/terrain_blend/apply_terrain_blend.py) |

## Como usar o inventário

Para investigar uma ferramenta, filtrar o CSV pelo grupo desejado e abrir o arquivo na revisão fixada. A descrição da finalidade e dos experimentos está nos capítulos vinculados acima. Este recorte é de implementação: não inclui toda documentação, mídias, receitas, assets ou testes. A SoftVideo não faz parte das nove árvores deste inventário; seu histórico separado está em [softvideo.md](softvideo.md). As datas dos marcos estão na [linha do tempo](linha-do-tempo.md) e nos [prompts recuperados](origem-prompts-pipeline.md). Para verificar uma execução histórica, ligar a revisão ao log, relatório ou arquivo produzido, em vez de pressupor que o simples caminho comprova um teste bem-sucedido.
