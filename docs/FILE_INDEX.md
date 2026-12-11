# Inventário de arquivos do Asset Forge

Mapa dos arquivos versionados. Para decidir qual ferramenta utilizar, leia [INDEX.md](INDEX.md). Atualize este inventário quando adicionar, mover ou remover arquivos; dados gerados durante execução não entram aqui.

## .github/workflows

- [README.md](../.github/workflows/README.md)
- [a7-audio-lab-smoke.yml](../.github/workflows/a7-audio-lab-smoke.yml)
- [a7-forge-2d-windows.yml](../.github/workflows/a7-forge-2d-windows.yml)
- [a7-runtime-release.yml](../.github/workflows/a7-runtime-release.yml)
- [a7-runtime-request.yml](../.github/workflows/a7-runtime-request.yml)
- [a7-runtime-validation.yml](../.github/workflows/a7-runtime-validation.yml)
- [a7-terrania-inventory-inspect.yml](../.github/workflows/a7-terrania-inventory-inspect.yml)
- [a7-terrania-south-batch.yml](../.github/workflows/a7-terrania-south-batch.yml)
- [a7-volumetric-browser.yml](../.github/workflows/a7-volumetric-browser.yml)
- [a7-vps-parallel-validation.yml](../.github/workflows/a7-vps-parallel-validation.yml)
- [draw_engine_v1.yml](../.github/workflows/draw_engine_v1.yml)
- [lhs-runner-diagnostic.yml](../.github/workflows/lhs-runner-diagnostic.yml)
- [lhs-runner-route.yml](../.github/workflows/lhs-runner-route.yml)
- [lhs-runner-validation.yml](../.github/workflows/lhs-runner-validation.yml)

## Raiz

- [.gitignore](../.gitignore)
- [AGENTS.md](../AGENTS.md)
- [README.md](../README.md)

## docs

- [A7_DRAW_ENGINE_V1.md](A7_DRAW_ENGINE_V1.md)
- [A7_FLOWERING_REFERENCE.md](A7_FLOWERING_REFERENCE.md)
- [A7_HETEROGENEOUS_BATCH.md](A7_HETEROGENEOUS_BATCH.md)
- [A7_INVENTORY_REFERENCE_LAYERS.md](A7_INVENTORY_REFERENCE_LAYERS.md)
- [A7_QUALITY_IMPROVEMENTS.md](A7_QUALITY_IMPROVEMENTS.md)
- [A7_VOLUMETRIC_MIGRATION.md](A7_VOLUMETRIC_MIGRATION.md)
- [A7_WOOD_AND_REPAIR.md](A7_WOOD_AND_REPAIR.md)
- [A7_WORKERS.md](A7_WORKERS.md)
- [FILE_INDEX.md](FILE_INDEX.md)
- [INDEX.md](INDEX.md)
- [LHS_VPS_RUNNER.md](LHS_VPS_RUNNER.md)
- [WINDOWS_SELF_HOSTED_RUNNER.md](WINDOWS_SELF_HOSTED_RUNNER.md)

## docs/quality

- [ipe_comparison.json](quality/ipe_comparison.json)
- [ipe_comparison.png](quality/ipe_comparison.png)
- [ipe_wood_comparison.json](quality/ipe_wood_comparison.json)
- [ipe_wood_comparison.png](quality/ipe_wood_comparison.png)
- [lhs_characters_before_after.png](quality/lhs_characters_before_after.png)
- [lhs_characters_cycle3_before_after.png](quality/lhs_characters_cycle3_before_after.png)
- [lhs_counter_equipment_before_after.png](quality/lhs_counter_equipment_before_after.png)
- [lhs_counter_scene_before_after.png](quality/lhs_counter_scene_before_after.png)
- [lhs_graphics_before_after.png](quality/lhs_graphics_before_after.png)
- [lhs_monitor_night_series.png](quality/lhs_monitor_night_series.png)

## docs/vps-sprite-pilot

- [animation.json](vps-sprite-pilot/animation.json)
- [receipt.json](vps-sprite-pilot/receipt.json)
- [spritesheet.png](vps-sprite-pilot/spritesheet.png)

## scripts

- [README.md](../scripts/README.md)

## scripts/ci

- [README.md](../scripts/ci/README.md)
- [install-lhs-vps-runner.sh](../scripts/ci/install-lhs-vps-runner.sh)
- [lhs-vps-known-hosts](../scripts/ci/lhs-vps-known-hosts)
- [runner-admission.sh](../scripts/ci/runner-admission.sh)
- [runner-cleanup.sh](../scripts/ci/runner-cleanup.sh)
- [runner-entrypoint.sh](../scripts/ci/runner-entrypoint.sh)
- [runner-policy.py](../scripts/ci/runner-policy.py)
- [runner-policy.test.py](../scripts/ci/runner-policy.test.py)
- [runner-status-export.sh](../scripts/ci/runner-status-export.sh)
- [runner-status-update.py](../scripts/ci/runner-status-update.py)
- [runner.Dockerfile](../scripts/ci/runner.Dockerfile)
- [runner.compose.yaml](../scripts/ci/runner.compose.yaml)

## tools

- [README.md](../tools/README.md)

## tools/a7_audio_lab

- [README.md](../tools/a7_audio_lab/README.md)
- [audio_asset_worker.py](../tools/a7_audio_lab/audio_asset_worker.py)
- [audio_lab.py](../tools/a7_audio_lab/audio_lab.py)
- [vending_impacts.py](../tools/a7_audio_lab/vending_impacts.py)

## tools/a7_audio_lab/jobs

- [smoke_ui_click.json](../tools/a7_audio_lab/jobs/smoke_ui_click.json)

## tools/a7_audio_lab/providers

- [stability_audio.py](../tools/a7_audio_lab/providers/stability_audio.py)
- [stable_audio_local.py](../tools/a7_audio_lab/providers/stable_audio_local.py)

## tools/lhs-mcp

- [README.md](../tools/lhs-mcp/README.md)
- [benchmark-physical.mjs](../tools/lhs-mcp/benchmark-physical.mjs)
- [benchmark-physical.test.mjs](../tools/lhs-mcp/benchmark-physical.test.mjs)
- [benchmark.mjs](../tools/lhs-mcp/benchmark.mjs)
- [branch-review-cli.mjs](../tools/lhs-mcp/branch-review-cli.mjs)
- [branch-review.mjs](../tools/lhs-mcp/branch-review.mjs)
- [branch-review.test.mjs](../tools/lhs-mcp/branch-review.test.mjs)
- [catalog.mjs](../tools/lhs-mcp/catalog.mjs)
- [catalog.test.mjs](../tools/lhs-mcp/catalog.test.mjs)
- [change-plan.mjs](../tools/lhs-mcp/change-plan.mjs)
- [change-plan.test.mjs](../tools/lhs-mcp/change-plan.test.mjs)
- [context-search.mjs](../tools/lhs-mcp/context-search.mjs)
- [context-search.test.mjs](../tools/lhs-mcp/context-search.test.mjs)
- [dependency-graph.mjs](../tools/lhs-mcp/dependency-graph.mjs)
- [dependency-graph.test.mjs](../tools/lhs-mcp/dependency-graph.test.mjs)
- [diff-review-cli.mjs](../tools/lhs-mcp/diff-review-cli.mjs)
- [diff-review.mjs](../tools/lhs-mcp/diff-review.mjs)
- [diff-review.test.mjs](../tools/lhs-mcp/diff-review.test.mjs)
- [domain-lexicon.test.mjs](../tools/lhs-mcp/domain-lexicon.test.mjs)
- [evaluate-real.mjs](../tools/lhs-mcp/evaluate-real.mjs)
- [feature-trace.mjs](../tools/lhs-mcp/feature-trace.mjs)
- [feature-trace.test.mjs](../tools/lhs-mcp/feature-trace.test.mjs)
- [incremental.mjs](../tools/lhs-mcp/incremental.mjs)
- [index.mjs](../tools/lhs-mcp/index.mjs)
- [server.mjs](../tools/lhs-mcp/server.mjs)
- [smoke.mjs](../tools/lhs-mcp/smoke.mjs)

## tools/visitor_forge_2d

- [README.md](../tools/visitor_forge_2d/README.md)
- [pyproject.toml](../tools/visitor_forge_2d/pyproject.toml)

## tools/visitor_forge_2d/art

- [README.md](../tools/visitor_forge_2d/art/README.md)

## tools/visitor_forge_2d/art/concepts

- [visitor_male_01_directional_walk_preview.png](../tools/visitor_forge_2d/art/concepts/visitor_male_01_directional_walk_preview.png)
- [visitor_male_01_east_master.png](../tools/visitor_forge_2d/art/concepts/visitor_male_01_east_master.png)
- [visitor_male_01_north_master.png](../tools/visitor_forge_2d/art/concepts/visitor_male_01_north_master.png)
- [visitor_male_01_south_concept.png](../tools/visitor_forge_2d/art/concepts/visitor_male_01_south_concept.png)
- [visitor_male_01_south_master.png](../tools/visitor_forge_2d/art/concepts/visitor_male_01_south_master.png)

## tools/visitor_forge_2d/art/concepts/defined_leaves_v5

- [defined_leaves_four_views.png](../tools/visitor_forge_2d/art/concepts/defined_leaves_v5/defined_leaves_four_views.png)
- [v4_v5_leaf_comparison.png](../tools/visitor_forge_2d/art/concepts/defined_leaves_v5/v4_v5_leaf_comparison.png)

## tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1

- [README.md](../tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1/README.md)
- [candidate.png](../tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1/candidate.png)
- [review_1x_2x.png](../tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1/review_1x_2x.png)
- [review_4view.png](../tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1/review_4view.png)
- [review_grid.png](../tools/visitor_forge_2d/art/concepts/early_autumn_broadleaf_v1/review_grid.png)

## tools/visitor_forge_2d/art/concepts/mango_tree_v1

- [README.md](../tools/visitor_forge_2d/art/concepts/mango_tree_v1/README.md)
- [four_views_1x.png](../tools/visitor_forge_2d/art/concepts/mango_tree_v1/four_views_1x.png)
- [map_context_south.png](../tools/visitor_forge_2d/art/concepts/mango_tree_v1/map_context_south.png)

## tools/visitor_forge_2d/art/concepts/oiti_authored_v6_study

- [README.md](../tools/visitor_forge_2d/art/concepts/oiti_authored_v6_study/README.md)
- [four_views_1x.png](../tools/visitor_forge_2d/art/concepts/oiti_authored_v6_study/four_views_1x.png)
- [map_context_south.png](../tools/visitor_forge_2d/art/concepts/oiti_authored_v6_study/map_context_south.png)
- [v5_v6_comparison_1x.png](../tools/visitor_forge_2d/art/concepts/oiti_authored_v6_study/v5_v6_comparison_1x.png)

## tools/visitor_forge_2d/art/concepts/organic_species_v4

- [species_forest_variants.png](../tools/visitor_forge_2d/art/concepts/organic_species_v4/species_forest_variants.png)
- [species_four_views.png](../tools/visitor_forge_2d/art/concepts/organic_species_v4/species_four_views.png)

## tools/visitor_forge_2d/art/concepts/organic_styles_v2

- [organic_styles_v2_four_views.png](../tools/visitor_forge_2d/art/concepts/organic_styles_v2/organic_styles_v2_four_views.png)

## tools/visitor_forge_2d/art/concepts/pine_family_v1

- [README.md](../tools/visitor_forge_2d/art/concepts/pine_family_v1/README.md)
- [pine_family_v1_comparison.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_family_v1_comparison.png)
- [pine_robust_v1.json](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_robust_v1.json)
- [pine_robust_v1.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_robust_v1.png)
- [pine_robust_v1_isometric_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_robust_v1_isometric_review.png)
- [pine_robust_v1_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_robust_v1_review.png)
- [pine_small_v1.json](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_small_v1.json)
- [pine_small_v1.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_small_v1.png)
- [pine_small_v1_isometric_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_small_v1_isometric_review.png)
- [pine_small_v1_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_small_v1_review.png)
- [pine_tall_v1.json](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_tall_v1.json)
- [pine_tall_v1.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_tall_v1.png)
- [pine_tall_v1_isometric_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_tall_v1_isometric_review.png)
- [pine_tall_v1_review.png](../tools/visitor_forge_2d/art/concepts/pine_family_v1/pine_tall_v1_review.png)

## tools/visitor_forge_2d/art/sources/mango_tree_v1

- [east_foliage.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/east_foliage.png)
- [east_wood.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/east_wood.png)
- [north_foliage.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/north_foliage.png)
- [north_wood.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/north_wood.png)
- [south_foliage.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/south_foliage.png)
- [south_wood.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/south_wood.png)
- [west_foliage.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/west_foliage.png)
- [west_wood.png](../tools/visitor_forge_2d/art/sources/mango_tree_v1/west_wood.png)

## tools/visitor_forge_2d/art/sources/oiti_layered_v6_study

- [east_foliage.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/east_foliage.png)
- [east_wood.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/east_wood.png)
- [north_foliage.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/north_foliage.png)
- [north_wood.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/north_wood.png)
- [south_foliage.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/south_foliage.png)
- [south_wood.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/south_wood.png)
- [west_foliage.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/west_foliage.png)
- [west_wood.png](../tools/visitor_forge_2d/art/sources/oiti_layered_v6_study/west_wood.png)

## tools/visitor_forge_2d/ci

- [README.md](../tools/visitor_forge_2d/ci/README.md)
- [select_tests.py](../tools/visitor_forge_2d/ci/select_tests.py)

## tools/visitor_forge_2d/ci/vps

- [Dockerfile](../tools/visitor_forge_2d/ci/vps/Dockerfile)
- [README.md](../tools/visitor_forge_2d/ci/vps/README.md)
- [a7-activate.sh](../tools/visitor_forge_2d/ci/vps/a7-activate.sh)
- [a7-browser-check.py](../tools/visitor_forge_2d/ci/vps/a7-browser-check.py)
- [a7-build-worker.sh](../tools/visitor_forge_2d/ci/vps/a7-build-worker.sh)
- [a7-check.sh](../tools/visitor_forge_2d/ci/vps/a7-check.sh)
- [a7-image.sh](../tools/visitor_forge_2d/ci/vps/a7-image.sh)
- [a7-independent-ci.service](../tools/visitor_forge_2d/ci/vps/a7-independent-ci.service)
- [a7-independent-ci.timer](../tools/visitor_forge_2d/ci/vps/a7-independent-ci.timer)
- [a7-run-worker.sh](../tools/visitor_forge_2d/ci/vps/a7-run-worker.sh)
- [a7-verify-candidate.sh](../tools/visitor_forge_2d/ci/vps/a7-verify-candidate.sh)
- [a7-vps-ci.sh](../tools/visitor_forge_2d/ci/vps/a7-vps-ci.sh)
- [a7-worker.sh](../tools/visitor_forge_2d/ci/vps/a7-worker.sh)
- [a7_browser_workspace.py](../tools/visitor_forge_2d/ci/vps/a7_browser_workspace.py)
- [compose.yaml](../tools/visitor_forge_2d/ci/vps/compose.yaml)
- [smoke-browser-plugin.sh](../tools/visitor_forge_2d/ci/vps/smoke-browser-plugin.sh)
- [smoke-builder.sh](../tools/visitor_forge_2d/ci/vps/smoke-builder.sh)
- [smoke-image.sh](../tools/visitor_forge_2d/ci/vps/smoke-image.sh)
- [smoke-poller.sh](../tools/visitor_forge_2d/ci/vps/smoke-poller.sh)
- [smoke-wrapper.sh](../tools/visitor_forge_2d/ci/vps/smoke-wrapper.sh)

## tools/visitor_forge_2d/definitions

- [README.md](../tools/visitor_forge_2d/definitions/README.md)
- [visitor_male_01.south.json](../tools/visitor_forge_2d/definitions/visitor_male_01.south.json)

## tools/visitor_forge_2d/diagnostics

- [README.md](../tools/visitor_forge_2d/diagnostics/README.md)
- [capture_south.mjs](../tools/visitor_forge_2d/diagnostics/capture_south.mjs)
- [compare_south_layers.py](../tools/visitor_forge_2d/diagnostics/compare_south_layers.py)
- [inventory_layers.py](../tools/visitor_forge_2d/diagnostics/inventory_layers.py)
- [inventory_source.py](../tools/visitor_forge_2d/diagnostics/inventory_source.py)
- [source_layers.mjs](../tools/visitor_forge_2d/diagnostics/source_layers.mjs)
- [source_layers.test.mjs](../tools/visitor_forge_2d/diagnostics/source_layers.test.mjs)
- [south-source-layers.json](../tools/visitor_forge_2d/diagnostics/south-source-layers.json)
- [south_batch.py](../tools/visitor_forge_2d/diagnostics/south_batch.py)

## tools/visitor_forge_2d/docs

- [A7_ABYSSAL_PIRATE_V4.md](../tools/visitor_forge_2d/docs/A7_ABYSSAL_PIRATE_V4.md)
- [A7_AREA_SPELLS.md](../tools/visitor_forge_2d/docs/A7_AREA_SPELLS.md)
- [A7_ART_PLANNER_V1.md](../tools/visitor_forge_2d/docs/A7_ART_PLANNER_V1.md)
- [A7_ASSET_DELIVERY.md](../tools/visitor_forge_2d/docs/A7_ASSET_DELIVERY.md)
- [A7_CANVAS_DETAIL.md](../tools/visitor_forge_2d/docs/A7_CANVAS_DETAIL.md)
- [A7_COLOR_QA.md](../tools/visitor_forge_2d/docs/A7_COLOR_QA.md)
- [A7_DESIGN_FORM.md](../tools/visitor_forge_2d/docs/A7_DESIGN_FORM.md)
- [A7_DRAW_ENGINE_V2.md](../tools/visitor_forge_2d/docs/A7_DRAW_ENGINE_V2.md)
- [A7_GENERAL_DRAWING.md](../tools/visitor_forge_2d/docs/A7_GENERAL_DRAWING.md)
- [A7_KNOWLEDGE_COMPONENT_REVIEW.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPONENT_REVIEW.md)
- [A7_KNOWLEDGE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPOSITION.md)
- [A7_KNOWLEDGE_CORRECTION.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_CORRECTION.md)
- [A7_KNOWLEDGE_IMPORT.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_IMPORT.md)
- [A7_KNOWLEDGE_SERVICES.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_SERVICES.md)
- [A7_LOCALIZED_FINISH.md](../tools/visitor_forge_2d/docs/A7_LOCALIZED_FINISH.md)
- [A7_PIRATE_V2.md](../tools/visitor_forge_2d/docs/A7_PIRATE_V2.md)
- [A7_PIRATE_V3.md](../tools/visitor_forge_2d/docs/A7_PIRATE_V3.md)
- [A7_PIXEL_POLISH.md](../tools/visitor_forge_2d/docs/A7_PIXEL_POLISH.md)
- [A7_PROJECTILES.md](../tools/visitor_forge_2d/docs/A7_PROJECTILES.md)
- [A7_REFERENCE_EXTRACT.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_EXTRACT.md)
- [A7_REFERENCE_FIT.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_FIT.md)
- [A7_REFERENCE_KNOWLEDGE.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_KNOWLEDGE.md)
- [A7_REFERENCE_RECOGNITION.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_RECOGNITION.md)
- [A7_REFERENCE_STATIC.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_STATIC.md)
- [A7_SELECTIVE_CI.md](../tools/visitor_forge_2d/docs/A7_SELECTIVE_CI.md)
- [A7_SWORD_TRAILS.md](../tools/visitor_forge_2d/docs/A7_SWORD_TRAILS.md)
- [A7_VISUAL_KNOWLEDGE.md](../tools/visitor_forge_2d/docs/A7_VISUAL_KNOWLEDGE.md)
- [A7_VOLUMETRIC_V1.md](../tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md)
- [A7_VOLUME_ANIMATION.md](../tools/visitor_forge_2d/docs/A7_VOLUME_ANIMATION.md)
- [A7_VOLUME_IK.md](../tools/visitor_forge_2d/docs/A7_VOLUME_IK.md)
- [A7_VOLUME_MASKS.md](../tools/visitor_forge_2d/docs/A7_VOLUME_MASKS.md)
- [ACABAMENTO_RENDER_2D.md](../tools/visitor_forge_2d/docs/ACABAMENTO_RENDER_2D.md)
- [ANGICO_GOLDEN_V1.md](../tools/visitor_forge_2d/docs/ANGICO_GOLDEN_V1.md)
- [ARCHITECTURE.md](../tools/visitor_forge_2d/docs/ARCHITECTURE.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/history/ARCHITECTURE.md)
- [ART_AUTHOR.md](../tools/visitor_forge_2d/docs/ART_AUTHOR.md)
- [DESENHO_2D.md](../tools/visitor_forge_2d/docs/DESENHO_2D.md)
- [FENCE_SCENERY.md](../tools/visitor_forge_2d/docs/FENCE_SCENERY.md)
- [FLOWER_BEDS.md](../tools/visitor_forge_2d/docs/FLOWER_BEDS.md)
- [OPEN_SOURCE_REFERENCE_MATRIX.md](../tools/visitor_forge_2d/docs/OPEN_SOURCE_REFERENCE_MATRIX.md)
- [OPERACAO_VISUAL.md](../tools/visitor_forge_2d/docs/OPERACAO_VISUAL.md)
- [ORGANIC_SCENERY.md](../tools/visitor_forge_2d/docs/ORGANIC_SCENERY.md)
- [PROCEDURAL_LAB.md](../tools/visitor_forge_2d/docs/PROCEDURAL_LAB.md)
- [README.md](../tools/visitor_forge_2d/docs/README.md)
- [REUSABLE_COMPONENT_GALLERY.md](../tools/visitor_forge_2d/docs/REUSABLE_COMPONENT_GALLERY.md)
- [TREE_VISUAL_REFERENCE_V1.md](../tools/visitor_forge_2d/docs/TREE_VISUAL_REFERENCE_V1.md)
- [WORKERS.md](../tools/visitor_forge_2d/docs/WORKERS.md)

## tools/visitor_forge_2d/docs/ik-review

- [README.md](../tools/visitor_forge_2d/docs/ik-review/README.md)
- [attack.png](../tools/visitor_forge_2d/docs/ik-review/attack.png)
- [equipment-metrics.json](../tools/visitor_forge_2d/docs/ik-review/equipment-metrics.json)
- [equipment-playwright.json](../tools/visitor_forge_2d/docs/ik-review/equipment-playwright.json)
- [gait-metrics.json](../tools/visitor_forge_2d/docs/ik-review/gait-metrics.json)
- [run.png](../tools/visitor_forge_2d/docs/ik-review/run.png)
- [shield.png](../tools/visitor_forge_2d/docs/ik-review/shield.png)
- [walk.png](../tools/visitor_forge_2d/docs/ik-review/walk.png)

## tools/visitor_forge_2d/examples

- [README.md](../tools/visitor_forge_2d/examples/README.md)
- [area_spell_arcane.json](../tools/visitor_forge_2d/examples/area_spell_arcane.json)
- [area_spell_fire.json](../tools/visitor_forge_2d/examples/area_spell_fire.json)
- [area_spell_frost.json](../tools/visitor_forge_2d/examples/area_spell_frost.json)
- [draw_engine_cluster_pilot_01.json](../tools/visitor_forge_2d/examples/draw_engine_cluster_pilot_01.json)
- [draw_engine_field_tree_pilot_01.json](../tools/visitor_forge_2d/examples/draw_engine_field_tree_pilot_01.json)
- [flower_bed_01.json](../tools/visitor_forge_2d/examples/flower_bed_01.json)
- [flower_bed_daisy_v2.json](../tools/visitor_forge_2d/examples/flower_bed_daisy_v2.json)
- [flower_bed_groundcover_v2.json](../tools/visitor_forge_2d/examples/flower_bed_groundcover_v2.json)
- [flower_bed_wildflower_v2.json](../tools/visitor_forge_2d/examples/flower_bed_wildflower_v2.json)
- [legacy_vending_machine_study.json](../tools/visitor_forge_2d/examples/legacy_vending_machine_study.json)
- [localized_finish_mask_demo.json](../tools/visitor_forge_2d/examples/localized_finish_mask_demo.json)
- [park_chainlink_fence_01.json](../tools/visitor_forge_2d/examples/park_chainlink_fence_01.json)
- [park_clock_tower_sign_01.json](../tools/visitor_forge_2d/examples/park_clock_tower_sign_01.json)
- [park_furniture_palette.json](../tools/visitor_forge_2d/examples/park_furniture_palette.json)
- [park_iron_fence_01.json](../tools/visitor_forge_2d/examples/park_iron_fence_01.json)
- [park_tree_angico_leaves_v5.json](../tools/visitor_forge_2d/examples/park_tree_angico_leaves_v5.json)
- [park_tree_angico_species_v4.json](../tools/visitor_forge_2d/examples/park_tree_angico_species_v4.json)
- [park_tree_broadleaf_early_autumn_v1.json](../tools/visitor_forge_2d/examples/park_tree_broadleaf_early_autumn_v1.json)
- [park_tree_brush_graph_pilot_01.json](../tools/visitor_forge_2d/examples/park_tree_brush_graph_pilot_01.json)
- [park_tree_flowering_open_v1.json](../tools/visitor_forge_2d/examples/park_tree_flowering_open_v1.json)
- [park_tree_green_canopy_01.json](../tools/visitor_forge_2d/examples/park_tree_green_canopy_01.json)
- [park_tree_ipe_amarelo_01.json](../tools/visitor_forge_2d/examples/park_tree_ipe_amarelo_01.json)
- [park_tree_mango_01.json](../tools/visitor_forge_2d/examples/park_tree_mango_01.json)
- [park_tree_oiti_leaves_v5.json](../tools/visitor_forge_2d/examples/park_tree_oiti_leaves_v5.json)
- [park_tree_oiti_species_v4.json](../tools/visitor_forge_2d/examples/park_tree_oiti_species_v4.json)
- [park_tree_red_mapple_golden_v1.json](../tools/visitor_forge_2d/examples/park_tree_red_mapple_golden_v1.json)
- [park_tree_structured_green_02.json](../tools/visitor_forge_2d/examples/park_tree_structured_green_02.json)
- [park_wayfinding_palette_review.png](../tools/visitor_forge_2d/examples/park_wayfinding_palette_review.png)
- [park_wayfinding_sign.json](../tools/visitor_forge_2d/examples/park_wayfinding_sign.json)
- [park_wayfinding_sign_study.png](../tools/visitor_forge_2d/examples/park_wayfinding_sign_study.png)
- [park_wayfinding_sign_study_review.png](../tools/visitor_forge_2d/examples/park_wayfinding_sign_study_review.png)
- [park_wood_fence_01.json](../tools/visitor_forge_2d/examples/park_wood_fence_01.json)
- [pine_robust_v1.json](../tools/visitor_forge_2d/examples/pine_robust_v1.json)
- [pine_small_v1.json](../tools/visitor_forge_2d/examples/pine_small_v1.json)
- [pine_tall_v1.json](../tools/visitor_forge_2d/examples/pine_tall_v1.json)
- [pine_tree_organic_v1.json](../tools/visitor_forge_2d/examples/pine_tree_organic_v1.json)
- [pixel_character_adventurer_01.json](../tools/visitor_forge_2d/examples/pixel_character_adventurer_01.json)
- [pixel_character_wizard_mini_01.json](../tools/visitor_forge_2d/examples/pixel_character_wizard_mini_01.json)
- [pixel_character_wizard_reference_01.json](../tools/visitor_forge_2d/examples/pixel_character_wizard_reference_01.json)
- [plant_intent_ipe_planner_pilot_01.json](../tools/visitor_forge_2d/examples/plant_intent_ipe_planner_pilot_01.json)
- [plant_intent_ipe_reference_01.json](../tools/visitor_forge_2d/examples/plant_intent_ipe_reference_01.json)
- [projectile_arrow.json](../tools/visitor_forge_2d/examples/projectile_arrow.json)
- [projectile_orb.json](../tools/visitor_forge_2d/examples/projectile_orb.json)
- [projectile_shot.json](../tools/visitor_forge_2d/examples/projectile_shot.json)
- [prop_component_gallery_demo_v1.json](../tools/visitor_forge_2d/examples/prop_component_gallery_demo_v1.json)
- [prop_pier_scene_v4.json](../tools/visitor_forge_2d/examples/prop_pier_scene_v4.json)
- [prop_rowboat_scene_v3.json](../tools/visitor_forge_2d/examples/prop_rowboat_scene_v3.json)
- [prop_rowboat_scene_v4.json](../tools/visitor_forge_2d/examples/prop_rowboat_scene_v4.json)
- [prop_trash_bin_green_swing_scene_v1_east.json](../tools/visitor_forge_2d/examples/prop_trash_bin_green_swing_scene_v1_east.json)
- [prop_trash_bin_green_swing_scene_v1_north.json](../tools/visitor_forge_2d/examples/prop_trash_bin_green_swing_scene_v1_north.json)
- [prop_trash_bin_green_swing_scene_v1_south.json](../tools/visitor_forge_2d/examples/prop_trash_bin_green_swing_scene_v1_south.json)
- [prop_trash_bin_green_swing_scene_v1_west.json](../tools/visitor_forge_2d/examples/prop_trash_bin_green_swing_scene_v1_west.json)
- [street_tree_dense_lanceolate_01.json](../tools/visitor_forge_2d/examples/street_tree_dense_lanceolate_01.json)
- [sword_trail_energy.json](../tools/visitor_forge_2d/examples/sword_trail_energy.json)
- [sword_trail_fire.json](../tools/visitor_forge_2d/examples/sword_trail_fire.json)
- [sword_trail_steel.json](../tools/visitor_forge_2d/examples/sword_trail_steel.json)
- [volume_ik_pilot.py](../tools/visitor_forge_2d/examples/volume_ik_pilot.py)
- [volumetric_abyssal_pirate_04.clips.json](../tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.clips.json)
- [volumetric_abyssal_pirate_04.form.json](../tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.form.json)
- [volumetric_abyssal_pirate_04.json](../tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.json)
- [volumetric_abyssal_pirate_04.masks.json](../tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.masks.json)
- [volumetric_abyssal_pirate_04_material_study.json](../tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04_material_study.json)
- [volumetric_skeleton_pirate_01.form.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.form.json)
- [volumetric_skeleton_pirate_01.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json)
- [volumetric_skeleton_pirate_02.form.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_02.form.json)
- [volumetric_skeleton_pirate_02.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_02.json)
- [volumetric_skeleton_pirate_03.clips.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.clips.json)
- [volumetric_skeleton_pirate_03.colors.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.colors.json)
- [volumetric_skeleton_pirate_03.form.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.form.json)
- [volumetric_skeleton_pirate_03.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json)
- [volumetric_skeleton_pirate_03.masks.json](../tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.masks.json)

## tools/visitor_forge_2d/examples/Ipê_amarelo

- [file_00000000a020820eb84754a936d70bf5.png](../tools/visitor_forge_2d/examples/Ipê_amarelo/file_00000000a020820eb84754a936d70bf5.png)
- [park_tree_ipe_amarelo_01_east.png](../tools/visitor_forge_2d/examples/Ipê_amarelo/park_tree_ipe_amarelo_01_east.png)
- [park_tree_ipe_amarelo_01_south.png](../tools/visitor_forge_2d/examples/Ipê_amarelo/park_tree_ipe_amarelo_01_south.png)
- [park_tree_ipe_amarelo_01_west.png](../tools/visitor_forge_2d/examples/Ipê_amarelo/park_tree_ipe_amarelo_01_west.png)

## tools/visitor_forge_2d/examples/briefs

- [flower_bed_daisy_profile_v2.json](../tools/visitor_forge_2d/examples/briefs/flower_bed_daisy_profile_v2.json)
- [park_tree_angico_leaves_study_v5.json](../tools/visitor_forge_2d/examples/briefs/park_tree_angico_leaves_study_v5.json)
- [park_tree_early_autumn.json](../tools/visitor_forge_2d/examples/briefs/park_tree_early_autumn.json)
- [park_tree_flowering_reference_v1.json](../tools/visitor_forge_2d/examples/briefs/park_tree_flowering_reference_v1.json)
- [park_tree_oiti_leaves_study_v5.json](../tools/visitor_forge_2d/examples/briefs/park_tree_oiti_leaves_study_v5.json)
- [park_tree_red_mapple_01.json](../tools/visitor_forge_2d/examples/briefs/park_tree_red_mapple_01.json)

## tools/visitor_forge_2d/examples/component_gallery

- [reusable_components_v1.json](../tools/visitor_forge_2d/examples/component_gallery/reusable_components_v1.json)
- [reusable_components_v2.json](../tools/visitor_forge_2d/examples/component_gallery/reusable_components_v2.json)

## tools/visitor_forge_2d/examples/finish

- [park_tree_broadleaf_organic_02.json](../tools/visitor_forge_2d/examples/finish/park_tree_broadleaf_organic_02.json)

## tools/visitor_forge_2d/examples/palettes

- [organic_canopy_v1.json](../tools/visitor_forge_2d/examples/palettes/organic_canopy_v1.json)
- [organic_canopy_v2.json](../tools/visitor_forge_2d/examples/palettes/organic_canopy_v2.json)
- [organic_canopy_v3.json](../tools/visitor_forge_2d/examples/palettes/organic_canopy_v3.json)

## tools/visitor_forge_2d/examples/prop_briefs

- [bench_park_wood_used_v1.json](../tools/visitor_forge_2d/examples/prop_briefs/bench_park_wood_used_v1.json)
- [pier_long_weathered_v1.json](../tools/visitor_forge_2d/examples/prop_briefs/pier_long_weathered_v1.json)
- [planter_stone_used_v1.json](../tools/visitor_forge_2d/examples/prop_briefs/planter_stone_used_v1.json)
- [sign_metal_weathered_v1.json](../tools/visitor_forge_2d/examples/prop_briefs/sign_metal_weathered_v1.json)

## tools/visitor_forge_2d/examples/reference_profiles

- [flower_visual_profiles_v1.json](../tools/visitor_forge_2d/examples/reference_profiles/flower_visual_profiles_v1.json)
- [tree_visual_profiles_v1.json](../tools/visitor_forge_2d/examples/reference_profiles/tree_visual_profiles_v1.json)

## tools/visitor_forge_2d/poses

- [README.md](../tools/visitor_forge_2d/poses/README.md)
- [south_idle.json](../tools/visitor_forge_2d/poses/south_idle.json)
- [south_walk_a.json](../tools/visitor_forge_2d/poses/south_walk_a.json)
- [south_walk_b.json](../tools/visitor_forge_2d/poses/south_walk_b.json)

## tools/visitor_forge_2d/poses/concept

- [east_idle.json](../tools/visitor_forge_2d/poses/concept/east_idle.json)
- [east_walk_a.json](../tools/visitor_forge_2d/poses/concept/east_walk_a.json)
- [east_walk_b.json](../tools/visitor_forge_2d/poses/concept/east_walk_b.json)
- [north_idle.json](../tools/visitor_forge_2d/poses/concept/north_idle.json)
- [north_walk_a.json](../tools/visitor_forge_2d/poses/concept/north_walk_a.json)
- [north_walk_b.json](../tools/visitor_forge_2d/poses/concept/north_walk_b.json)
- [south_idle.json](../tools/visitor_forge_2d/poses/concept/south_idle.json)
- [south_walk_a.json](../tools/visitor_forge_2d/poses/concept/south_walk_a.json)
- [south_walk_b.json](../tools/visitor_forge_2d/poses/concept/south_walk_b.json)
- [west_idle.json](../tools/visitor_forge_2d/poses/concept/west_idle.json)
- [west_walk_a.json](../tools/visitor_forge_2d/poses/concept/west_walk_a.json)
- [west_walk_b.json](../tools/visitor_forge_2d/poses/concept/west_walk_b.json)

## tools/visitor_forge_2d/projects

- [.gitignore](../tools/visitor_forge_2d/projects/.gitignore)
- [README.md](../tools/visitor_forge_2d/projects/README.md)

## tools/visitor_forge_2d/projects/terrania

- [SPELL_REFERENCE_DATASETS.md](../tools/visitor_forge_2d/projects/terrania/SPELL_REFERENCE_DATASETS.md)
- [handoff.json](../tools/visitor_forge_2d/projects/terrania/handoff.json)
- [project.json](../tools/visitor_forge_2d/projects/terrania/project.json)

## tools/visitor_forge_2d/projects/terrania/east-coastal

- [batch.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/batch.json)
- [coral-reefs-01.blockout.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/coral-reefs-01.blockout.json)
- [coral-reefs-01.branch-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/coral-reefs-01.branch-form.json)
- [coral-reefs-03.organic-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/coral-reefs-03.organic-form.json)
- [coral-reefs-06.organic-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/coral-reefs-06.organic-form.json)
- [large-boulders-01.blockout.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/large-boulders-01.blockout.json)
- [large-boulders-01.moss-study.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/large-boulders-01.moss-study.json)
- [reference.evidence.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/reference.evidence.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/reference.layout.json)
- [wreck-debris-01.timber-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/wreck-debris-01.timber-form.json)
- [wreck-debris-02.nautical-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/wreck-debris-02.nautical-form.json)
- [wreck-debris-03.timber-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/wreck-debris-03.timber-form.json)
- [wreck-debris-06.nautical-form.json](../tools/visitor_forge_2d/projects/terrania/east-coastal/wreck-debris-06.nautical-form.json)

## tools/visitor_forge_2d/projects/terrania/hydra

- [README.md](../tools/visitor_forge_2d/projects/terrania/hydra/README.md)
- [hydra_v01.clips.json](../tools/visitor_forge_2d/projects/terrania/hydra/hydra_v01.clips.json)
- [hydra_v01.form.json](../tools/visitor_forge_2d/projects/terrania/hydra/hydra_v01.form.json)
- [reference.appearance.idle.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.appearance.idle.json)
- [reference.appearance.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.appearance.json)
- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.detail.json)
- [reference.graph.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.graph.json)
- [reference.landmarks.all.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.landmarks.all.json)
- [reference.landmarks.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.landmarks.json)
- [reference.landmarks.review.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.landmarks.review.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.layout.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/hydra/reference.summary.json)

## tools/visitor_forge_2d/projects/terrania/knight

- [BLOCKOUT_V01.md](../tools/visitor_forge_2d/projects/terrania/knight/BLOCKOUT_V01.md)
- [IK_V01.md](../tools/visitor_forge_2d/projects/terrania/knight/IK_V01.md)
- [README.md](../tools/visitor_forge_2d/projects/terrania/knight/README.md)
- [knight_v01.clips.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.clips.json)
- [knight_v01.form.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.form.json)
- [knight_v01.masks.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.masks.json)
- [knight_v01.recipe.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.recipe.json)
- [knight_v01.rigged.form.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.rigged.form.json)
- [knight_v01.rigged.recipe.json](../tools/visitor_forge_2d/projects/terrania/knight/knight_v01.rigged.recipe.json)
- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/knight/reference.detail.json)
- [reference.fit-groups.json](../tools/visitor_forge_2d/projects/terrania/knight/reference.fit-groups.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/knight/reference.layout.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/knight/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/knight/source.webp)

## tools/visitor_forge_2d/projects/terrania/references/legacy

- [README.md](../tools/visitor_forge_2d/projects/terrania/references/legacy/README.md)
- [catalog.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/catalog.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/creatures/woodland_beast

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/creatures/woodland_beast/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/mounts/mountain_griffin

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/mounts/mountain_griffin/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/mounts/royal_horse

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/mounts/royal_horse/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/objects/chests

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/objects/chests/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/scenes/swamp_composition

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/scenes/swamp_composition/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/cemetery

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/cemetery/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/forest_mixed

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/forest_mixed/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/grass_snow_gradients

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/grass_snow_gradients/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/mud

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/mud/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/paths_and_ground

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/paths_and_ground/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/peat

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/peat/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/seasonal_tiles

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/seasonal_tiles/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/shallow_water

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/shallow_water/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/swamp

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/terrain/swamp/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/vegetation/tree_variants

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/vegetation/tree_variants/evidence.json)

## tools/visitor_forge_2d/projects/terrania/references/legacy/vegetation/winter_objects

- [evidence.json](../tools/visitor_forge_2d/projects/terrania/references/legacy/vegetation/winter_objects/evidence.json)

## tools/visitor_forge_2d/projects/terrania/shipwreck

- [plank-short.component-form.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/plank-short.component-form.json)
- [reference.checker-evidence.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.checker-evidence.json)
- [reference.checker-policy.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.checker-policy.json)
- [reference.evidence.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.evidence.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.layout.json)
- [reference.material-evidence.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.material-evidence.json)
- [reference.material-policy.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.material-policy.json)
- [reference.material-texture-audit.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.material-texture-audit.json)
- [reference.structure-evidence.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.structure-evidence.json)
- [reference.structure-layout.json](../tools/visitor_forge_2d/projects/terrania/shipwreck/reference.structure-layout.json)

## tools/visitor_forge_2d/projects/terrania/wizard

- [CAST_V03.md](../tools/visitor_forge_2d/projects/terrania/wizard/CAST_V03.md)
- [IK_IDLE_V02.md](../tools/visitor_forge_2d/projects/terrania/wizard/IK_IDLE_V02.md)
- [README.md](../tools/visitor_forge_2d/projects/terrania/wizard/README.md)
- [REVISION_V02.md](../tools/visitor_forge_2d/projects/terrania/wizard/REVISION_V02.md)
- [REVISION_V03.md](../tools/visitor_forge_2d/projects/terrania/wizard/REVISION_V03.md)
- [WALK_V03.md](../tools/visitor_forge_2d/projects/terrania/wizard/WALK_V03.md)
- [reference.color-draft.json](../tools/visitor_forge_2d/projects/terrania/wizard/reference.color-draft.json)
- [reference.detail.idle.json](../tools/visitor_forge_2d/projects/terrania/wizard/reference.detail.idle.json)
- [reference.fit-groups.json](../tools/visitor_forge_2d/projects/terrania/wizard/reference.fit-groups.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard/reference.layout.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard/reference.summary.json)
- [wizard_arcane_orb.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_arcane_orb.json)
- [wizard_v01.form.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v01.form.json)
- [wizard_v01.masks.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v01.masks.json)
- [wizard_v01.recipe.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v01.recipe.json)
- [wizard_v02.clips.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.clips.json)
- [wizard_v02.form.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.form.json)
- [wizard_v02.masks.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.masks.json)
- [wizard_v02.recipe.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.recipe.json)
- [wizard_v02.rigged.form.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.rigged.form.json)
- [wizard_v02.rigged.recipe.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v02.rigged.recipe.json)
- [wizard_v03.attack.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.attack.json)
- [wizard_v03.cast-event.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.cast-event.json)
- [wizard_v03.clips.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.clips.json)
- [wizard_v03.form.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.form.json)
- [wizard_v03.masks.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.masks.json)
- [wizard_v03.recipe.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.recipe.json)
- [wizard_v03.rigged.form.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.rigged.form.json)
- [wizard_v03.rigged.recipe.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.rigged.recipe.json)
- [wizard_v03.walk.json](../tools/visitor_forge_2d/projects/terrania/wizard/wizard_v03.walk.json)

## tools/visitor_forge_2d/projects/terrania/wizard_fire_area

- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_area/reference.detail.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_area/reference.layout.json)
- [reference.review-notes.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_area/reference.review-notes.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_area/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/wizard_fire_area/source.webp)

## tools/visitor_forge_2d/projects/terrania/wizard_fire_reference

- [README.md](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/README.md)
- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/reference.detail.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/reference.layout.json)
- [reference.review-notes.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/reference.review-notes.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/wizard_fire_reference/source.webp)

## tools/visitor_forge_2d/projects/terrania/wizard_gold

- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/wizard_gold/reference.detail.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard_gold/reference.layout.json)
- [reference.review-notes.json](../tools/visitor_forge_2d/projects/terrania/wizard_gold/reference.review-notes.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard_gold/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/wizard_gold/source.webp)

## tools/visitor_forge_2d/projects/terrania/wizard_green

- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/wizard_green/reference.detail.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard_green/reference.layout.json)
- [reference.review-notes.json](../tools/visitor_forge_2d/projects/terrania/wizard_green/reference.review-notes.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard_green/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/wizard_green/source.webp)

## tools/visitor_forge_2d/projects/terrania/wizard_griffin

- [README.md](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/README.md)
- [reference.detail.json](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/reference.detail.json)
- [reference.layout.json](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/reference.layout.json)
- [reference.review-notes.json](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/reference.review-notes.json)
- [reference.summary.json](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/reference.summary.json)
- [source.webp](../tools/visitor_forge_2d/projects/terrania/wizard_griffin/source.webp)

## tools/visitor_forge_2d/review

- [README.md](../tools/visitor_forge_2d/review/README.md)
- [volume_walk.html](../tools/visitor_forge_2d/review/volume_walk.html)
- [volumetric.html](../tools/visitor_forge_2d/review/volumetric.html)

## tools/visitor_forge_2d/runtime

- [DRIVE_RUNBOOK.md](../tools/visitor_forge_2d/runtime/DRIVE_RUNBOOK.md)
- [compose.drive.yaml](../tools/visitor_forge_2d/runtime/compose.drive.yaml)
- [a7_runtime/drive/__init__.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/__init__.py)
- [a7_runtime/drive/client.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/client.py)
- [a7_runtime/drive/job.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/job.py)
- [a7_runtime/drive/state.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/state.py)
- [a7_runtime/drive/storage.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/storage.py)
- [tests/drive_smoke.py](../tools/visitor_forge_2d/runtime/tests/drive_smoke.py)
- [tests/test_drive_queue.py](../tools/visitor_forge_2d/runtime/tests/test_drive_queue.py)
- [Dockerfile](../tools/visitor_forge_2d/runtime/Dockerfile)
- [Dockerfile.dockerignore](../tools/visitor_forge_2d/runtime/Dockerfile.dockerignore)
- [README.md](../tools/visitor_forge_2d/runtime/README.md)
- [a7-runtime-intake.service](../tools/visitor_forge_2d/runtime/a7-runtime-intake.service)
- [a7-runtime-intake.timer](../tools/visitor_forge_2d/runtime/a7-runtime-intake.timer)
- [compose.production.yaml](../tools/visitor_forge_2d/runtime/compose.production.yaml)
- [compose.yaml](../tools/visitor_forge_2d/runtime/compose.yaml)
- [runtime.env.example](../tools/visitor_forge_2d/runtime/runtime.env.example)

## tools/visitor_forge_2d/runtime/a7_runtime

- [README.md](../tools/visitor_forge_2d/runtime/a7_runtime/README.md)
- [__init__.py](../tools/visitor_forge_2d/runtime/a7_runtime/__init__.py)
- [__main__.py](../tools/visitor_forge_2d/runtime/a7_runtime/__main__.py)
- [artifact.py](../tools/visitor_forge_2d/runtime/a7_runtime/artifact.py)
- [contract.py](../tools/visitor_forge_2d/runtime/a7_runtime/contract.py)
- [github.py](../tools/visitor_forge_2d/runtime/a7_runtime/github.py)
- [intake.py](../tools/visitor_forge_2d/runtime/a7_runtime/intake.py)
- [panel.py](../tools/visitor_forge_2d/runtime/a7_runtime/panel.py)
- [queue.py](../tools/visitor_forge_2d/runtime/a7_runtime/queue.py)
- [tasks.py](../tools/visitor_forge_2d/runtime/a7_runtime/tasks.py)
- [update.py](../tools/visitor_forge_2d/runtime/a7_runtime/update.py)
- [worker.py](../tools/visitor_forge_2d/runtime/a7_runtime/worker.py)

## tools/visitor_forge_2d/runtime/a7_runtime/drive

- [__init__.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/__init__.py)
- [client.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/client.py)
- [job.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/job.py)
- [state.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/state.py)
- [storage.py](../tools/visitor_forge_2d/runtime/a7_runtime/drive/storage.py)

## tools/visitor_forge_2d/runtime/a7_runtime/neural_core

- [README.md](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/README.md)
- [native_neural.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/native_neural.py)
- [neural.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural.py)
- [neural_backup.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_backup.py)
- [neural_engine.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_engine.py)
- [neural_exchange.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_exchange.py)
- [neural_incremental.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_incremental.py)
- [organic_campaign.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/organic_campaign.py)
- [part_classifier.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/part_classifier.py)

## tools/visitor_forge_2d/runtime/tests

- [drive_smoke.py](../tools/visitor_forge_2d/runtime/tests/drive_smoke.py)
- [neural_smoke.py](../tools/visitor_forge_2d/runtime/tests/neural_smoke.py)
- [part_classifier_smoke.py](../tools/visitor_forge_2d/runtime/tests/part_classifier_smoke.py)
- [service_probe.py](../tools/visitor_forge_2d/runtime/tests/service_probe.py)
- [smoke.sh](../tools/visitor_forge_2d/runtime/tests/smoke.sh)
- [test_drive_queue.py](../tools/visitor_forge_2d/runtime/tests/test_drive_queue.py)
- [test_native_neural.py](../tools/visitor_forge_2d/runtime/tests/test_native_neural.py)
- [test_neural_backup.py](../tools/visitor_forge_2d/runtime/tests/test_neural_backup.py)
- [test_neural_engine.py](../tools/visitor_forge_2d/runtime/tests/test_neural_engine.py)
- [test_neural_exchange.py](../tools/visitor_forge_2d/runtime/tests/test_neural_exchange.py)
- [test_neural_incremental.py](../tools/visitor_forge_2d/runtime/tests/test_neural_incremental.py)
- [test_neural_layout.py](../tools/visitor_forge_2d/runtime/tests/test_neural_layout.py)
- [test_organic_campaign.py](../tools/visitor_forge_2d/runtime/tests/test_organic_campaign.py)
- [test_runtime.py](../tools/visitor_forge_2d/runtime/tests/test_runtime.py)

## tools/visitor_forge_2d/runtime_preview

- [README.md](../tools/visitor_forge_2d/runtime_preview/README.md)
- [visitor_male_01.json](../tools/visitor_forge_2d/runtime_preview/visitor_male_01.json)
- [visitor_male_01_full_pose_east_candidate.json](../tools/visitor_forge_2d/runtime_preview/visitor_male_01_full_pose_east_candidate.json)
- [visitor_male_01_south_front_candidate.json](../tools/visitor_forge_2d/runtime_preview/visitor_male_01_south_front_candidate.json)
- [visitor_male_01_structural_gait_v2_candidate.json](../tools/visitor_forge_2d/runtime_preview/visitor_male_01_structural_gait_v2_candidate.json)

## tools/visitor_forge_2d/src/visitor_forge_2d

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/README.md)
- [__init__.py](../tools/visitor_forge_2d/src/visitor_forge_2d/__init__.py)
- [__main__.py](../tools/visitor_forge_2d/src/visitor_forge_2d/__main__.py)
- [cli.py](../tools/visitor_forge_2d/src/visitor_forge_2d/cli.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/core

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/core/README.md)
- [__init__.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/__init__.py)
- [exporter.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/exporter.py)
- [shape_recipe.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/shape_recipe.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/README.md)
- [animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/animation.py)
- [arch_preview.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/arch_preview.py)
- [autonomous_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/autonomous_composition.py)
- [component_recovery.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/component_recovery.py)
- [composition_benchmark.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/composition_benchmark.py)
- [dataset_character_animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_animation.py)
- [dataset_character_appearance.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_appearance.py)
- [dataset_character_benchmark.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_benchmark.py)
- [dataset_character_motion_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_motion_review.py)
- [dataset_character_pilot.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_pilot.py)
- [dataset_character_qualification.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_qualification.py)
- [dataset_character_refinement.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_refinement.py)
- [dataset_character_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_rig.py)
- [dataset_character_views.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_views.py)
- [dataset_character_visual_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_visual_review.py)
- [dataset_directional_depth.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_depth.py)
- [dataset_directional_detail.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_detail.py)
- [dataset_directional_finish.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_finish.py)
- [dataset_directional_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_review.py)
- [dataset_directional_source.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_source.py)
- [experimental_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/experimental_composition.py)
- [knowledge_component_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_component_review.py)
- [knowledge_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_composition.py)
- [knowledge_correction.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_correction.py)
- [organic_map_bridge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_map_bridge.py)
- [organic_parameter_distribution.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_parameter_distribution.py)
- [organic_recipe_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_recipe_composition.py)
- [organic_render_validation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_render_validation.py)
- [organic_surface_application.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_surface_application.py)
- [organic_tree_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_tree_composition.py)
- [primitive_authoring.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_authoring.py)
- [primitive_optimization.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_optimization.py)
- [semantic_attachments.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_attachments.py)
- [semantic_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_composition.py)
- [semantic_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_critique.py)
- [terrania_character_preflight.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/terrania_character_preflight.py)
- [transform_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/transform_verifier.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/learning

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/README.md)
- [arch_composition_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/arch_composition_training.py)
- [correction_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/correction_learning.py)
- [foundation_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/foundation_geometry_training.py)
- [material_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/material_learning.py)
- [organic_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_geometry_training.py)
- [organic_surface_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_surface_training.py)
- [organic_training_campaign.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_training_campaign.py)
- [primitive_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/primitive_geometry_training.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/inference

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/README.md)
- [dataset_anatomy_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_anatomy_inference.py)
- [dataset_bridge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_bridge.py)
- [dataset_character_models.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_character_models.py)
- [dataset_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_inference.py)
- [dataset_object_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_object_inference.py)
- [dataset_planner.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_planner.py)
- [dataset_self_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_self_critique.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/effects

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/README.md)
- [__init__.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/__init__.py)
- [area_spells.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/area_spells.py)
- [canvas_arrow.js](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_arrow.js)
- [canvas_common.js](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_common.js)
- [canvas_detail.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_detail.py)
- [canvas_frost.js](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_frost.js)
- [canvas_orb.js](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_orb.js)
- [canvas_shot.js](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/canvas_shot.js)
- [export.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/export.py)
- [projectiles.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/projectiles.py)
- [sword_trails.py](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/sword_trails.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/README.md)
- [volume_branching.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_branching.py)
- [volume_curved_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_curved_geometry.py)
- [volume_design_form.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_design_form.py)
- [volume_faceted.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_faceted.py)
- [volume_game_scale.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_game_scale.py)
- [volume_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_geometry.py)
- [orthographic_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/orthographic_geometry.py)
- [semantic_assembly.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/semantic_assembly.py)
- [assembly_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/assembly_verifier.py)
- [test_assembly_verifier.py](../tools/visitor_forge_2d/tests/test_assembly_verifier.py)
- [A7_ASSEMBLY_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ASSEMBLY_VERIFICATION.md)
- [orthographic_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/orthographic_verifier.py)
- [test_orthographic_verifier.py](../tools/visitor_forge_2d/tests/test_orthographic_verifier.py)
- [A7_ORTHOGRAPHIC_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ORTHOGRAPHIC_VERIFICATION.md)
- [volume_nautical.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_nautical.py)
- [volume_organic.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_organic.py)
- [volume_polygon_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_polygon_geometry.py)
- [volume_timber.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_timber.py)
- [volume_types.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_types.py)
- [volume_validation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_validation.py)
- [volumetric.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volumetric.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/README.md)
- [volume_color_batch.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_color_batch.py)
- [volume_color_depth.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_color_depth.py)
- [volume_color_qa.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_color_qa.py)
- [volume_masks.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_masks.py)
- [volume_materials.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_materials.py)
- [volume_stone.py](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_stone.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/README.md)
- [volume_abyssal_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_abyssal_rig.py)
- [planar_articulation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/planar_articulation.py)
- [anatomical_contours.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/anatomical_contours.py)
- [contour_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/contour_verifier.py)
- [test_contour_verifier.py](../tools/visitor_forge_2d/tests/test_contour_verifier.py)
- [A7_CONTOUR_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_CONTOUR_VERIFICATION.md)
- [articulation_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/articulation_verifier.py)
- [test_articulation_verifier.py](../tools/visitor_forge_2d/tests/test_articulation_verifier.py)
- [A7_ARTICULATION_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ARTICULATION_VERIFICATION.md)
- [volume_air_phase.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_air_phase.py)
- [volume_animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation.py)
- [volume_animation_diagnostics.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_diagnostics.py)
- [volume_animation_preview.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_preview.py)
- [volume_animation_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_animation_review.py)
- [volume_cast_event.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_cast_event.py)
- [volume_foot_contact.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_contact.py)
- [volume_foot_ik.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_foot_ik.py)
- [volume_ik.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik.py)
- [volume_ik_clip.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik_clip.py)
- [volume_ik_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_ik_rig.py)
- [volume_pirate_walk.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_pirate_walk.py)
- [volume_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_rig.py)
- [volume_rig_spec.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_rig_spec.py)
- [volume_skin.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_skin.py)
- [volume_walk_preview.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_walk_preview.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/project_tools

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/README.md)
- [project_animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_animation.py)
- [project_context.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_context.py)
- [project_contract.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_contract.py)
- [project_delivery.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_delivery.py)
- [project_render.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_render.py)
- [project_store.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_store.py)
- [project_workspace.py](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/project_workspace.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/README.md)
- [knowledge_import.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_import.py)
- [knowledge_services.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_services.py)
- [knowledge_services.sql](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_services.sql)
- [reference_anchors.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_anchors.py)
- [reference_appearance.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_appearance.py)
- [reference_catalog.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_catalog.py)
- [reference_checker.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_checker.py)
- [reference_deform.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_deform.py)
- [reference_detail.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_detail.py)
- [reference_effect_evidence.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_effect_evidence.py)
- [reference_extract.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_extract.py)
- [reference_fit.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_fit.py)
- [reference_graph.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_graph.py)
- [reference_grid.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_grid.py)
- [reference_guided.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_guided.py)
- [reference_knowledge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_knowledge.py)
- [reference_landmarks.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_landmarks.py)
- [reference_layers.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_layers.py)
- [reference_match.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_match.py)
- [reference_material_texture.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_material_texture.py)
- [reference_materials.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_materials.py)
- [reference_pixel_layers.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_pixel_layers.py)
- [reference_recognition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_recognition.py)
- [reference_region_appearance.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_region_appearance.py)
- [reference_region_tracks.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_region_tracks.py)
- [reference_regions.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_regions.py)
- [reference_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_review.py)
- [reference_shape.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_shape.py)
- [reference_static.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_static.py)
- [reference_static_structure.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_static_structure.py)
- [reference_temporal.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_temporal.py)
- [reference_topology.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_topology.py)
- [semantic_knowledge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/semantic_knowledge.py)
- [semantic_knowledge.sql](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/semantic_knowledge.sql)
- [drive_observations.sql](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/drive_observations.sql)
- [visual_observation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/visual_observation.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/README.md)
- [volume_batch.py](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_batch.py)
- [volume_recipe_catalog.py](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_recipe_catalog.py)
- [volume_rig_catalog.py](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_rig_catalog.py)
- [volume_source_inspection.py](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_source_inspection.py)
- [volume_worker.py](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_worker.py)

## tools/visitor_forge_2d/tests

- [README.md](../tools/visitor_forge_2d/tests/README.md)
- [test_animation.py](../tools/visitor_forge_2d/tests/test_animation.py)
- [test_ci_selection.py](../tools/visitor_forge_2d/tests/test_ci_selection.py)
- [test_coral_blockout.py](../tools/visitor_forge_2d/tests/test_coral_blockout.py)
- [test_effect_area_spells.py](../tools/visitor_forge_2d/tests/test_effect_area_spells.py)
- [test_effect_canvas_detail_contract.py](../tools/visitor_forge_2d/tests/test_effect_canvas_detail_contract.py)
- [test_effect_projectiles.py](../tools/visitor_forge_2d/tests/test_effect_projectiles.py)
- [test_effect_sword_trails.py](../tools/visitor_forge_2d/tests/test_effect_sword_trails.py)
- [test_faceted_geometry.py](../tools/visitor_forge_2d/tests/test_faceted_geometry.py)
- [test_knight_ik_pilot.py](../tools/visitor_forge_2d/tests/test_knight_ik_pilot.py)
- [test_knowledge_component_review.py](../tools/visitor_forge_2d/tests/test_knowledge_component_review.py)
- [test_knowledge_composition.py](../tools/visitor_forge_2d/tests/test_knowledge_composition.py)
- [test_knowledge_correction.py](../tools/visitor_forge_2d/tests/test_knowledge_correction.py)
- [test_knowledge_import.py](../tools/visitor_forge_2d/tests/test_knowledge_import.py)
- [test_knowledge_services.py](../tools/visitor_forge_2d/tests/test_knowledge_services.py)
- [test_nautical_blockout.py](../tools/visitor_forge_2d/tests/test_nautical_blockout.py)
- [test_organic_blockout.py](../tools/visitor_forge_2d/tests/test_organic_blockout.py)
- [test_project_animation.py](../tools/visitor_forge_2d/tests/test_project_animation.py)
- [test_project_delivery.py](../tools/visitor_forge_2d/tests/test_project_delivery.py)
- [test_project_hydra_draft.py](../tools/visitor_forge_2d/tests/test_project_hydra_draft.py)
- [test_project_render.py](../tools/visitor_forge_2d/tests/test_project_render.py)
- [test_project_workspace.py](../tools/visitor_forge_2d/tests/test_project_workspace.py)
- [test_reference_appearance.py](../tools/visitor_forge_2d/tests/test_reference_appearance.py)
- [test_reference_catalog.py](../tools/visitor_forge_2d/tests/test_reference_catalog.py)
- [test_reference_checker.py](../tools/visitor_forge_2d/tests/test_reference_checker.py)
- [test_reference_deform.py](../tools/visitor_forge_2d/tests/test_reference_deform.py)
- [test_reference_detail.py](../tools/visitor_forge_2d/tests/test_reference_detail.py)
- [test_reference_effect_evidence.py](../tools/visitor_forge_2d/tests/test_reference_effect_evidence.py)
- [test_reference_extract.py](../tools/visitor_forge_2d/tests/test_reference_extract.py)
- [test_reference_fit.py](../tools/visitor_forge_2d/tests/test_reference_fit.py)
- [test_reference_graph.py](../tools/visitor_forge_2d/tests/test_reference_graph.py)
- [test_reference_grid.py](../tools/visitor_forge_2d/tests/test_reference_grid.py)
- [test_reference_guided.py](../tools/visitor_forge_2d/tests/test_reference_guided.py)
- [test_reference_knight.py](../tools/visitor_forge_2d/tests/test_reference_knight.py)
- [test_reference_knight_blockout.py](../tools/visitor_forge_2d/tests/test_reference_knight_blockout.py)
- [test_reference_knowledge.py](../tools/visitor_forge_2d/tests/test_reference_knowledge.py)
- [test_reference_layers.py](../tools/visitor_forge_2d/tests/test_reference_layers.py)
- [test_reference_material_texture.py](../tools/visitor_forge_2d/tests/test_reference_material_texture.py)
- [test_reference_materials.py](../tools/visitor_forge_2d/tests/test_reference_materials.py)
- [test_reference_pixel_layers.py](../tools/visitor_forge_2d/tests/test_reference_pixel_layers.py)
- [test_reference_recognition.py](../tools/visitor_forge_2d/tests/test_reference_recognition.py)
- [test_reference_recovery.py](../tools/visitor_forge_2d/tests/test_reference_recovery.py)
- [test_reference_region_appearance.py](../tools/visitor_forge_2d/tests/test_reference_region_appearance.py)
- [test_reference_region_tracks.py](../tools/visitor_forge_2d/tests/test_reference_region_tracks.py)
- [test_reference_regions.py](../tools/visitor_forge_2d/tests/test_reference_regions.py)
- [test_reference_revision_review.py](../tools/visitor_forge_2d/tests/test_reference_revision_review.py)
- [test_reference_shape.py](../tools/visitor_forge_2d/tests/test_reference_shape.py)
- [test_reference_spell_variants.py](../tools/visitor_forge_2d/tests/test_reference_spell_variants.py)
- [test_reference_static.py](../tools/visitor_forge_2d/tests/test_reference_static.py)
- [test_reference_static_structure.py](../tools/visitor_forge_2d/tests/test_reference_static_structure.py)
- [test_reference_temporal.py](../tools/visitor_forge_2d/tests/test_reference_temporal.py)
- [test_reference_topology.py](../tools/visitor_forge_2d/tests/test_reference_topology.py)
- [test_reference_wizard_fire.py](../tools/visitor_forge_2d/tests/test_reference_wizard_fire.py)
- [test_reference_wizard_griffin.py](../tools/visitor_forge_2d/tests/test_reference_wizard_griffin.py)
- [test_repository_layout.py](../tools/visitor_forge_2d/tests/test_repository_layout.py)
- [test_semantic_knowledge.py](../tools/visitor_forge_2d/tests/test_semantic_knowledge.py)
- [test_shape_recipe.py](../tools/visitor_forge_2d/tests/test_shape_recipe.py)
- [test_source_layer_scope.py](../tools/visitor_forge_2d/tests/test_source_layer_scope.py)
- [test_stone_surface.py](../tools/visitor_forge_2d/tests/test_stone_surface.py)
- [test_timber_blockout.py](../tools/visitor_forge_2d/tests/test_timber_blockout.py)
- [test_volume_abyssal_anatomy.py](../tools/visitor_forge_2d/tests/test_volume_abyssal_anatomy.py)
- [test_volume_abyssal_animation.py](../tools/visitor_forge_2d/tests/test_volume_abyssal_animation.py)
- [test_volume_abyssal_detail.py](../tools/visitor_forge_2d/tests/test_volume_abyssal_detail.py)
- [test_volume_abyssal_materials.py](../tools/visitor_forge_2d/tests/test_volume_abyssal_materials.py)
- [test_volume_abyssal_skin.py](../tools/visitor_forge_2d/tests/test_volume_abyssal_skin.py)
- [test_volume_animated_batch.py](../tools/visitor_forge_2d/tests/test_volume_animated_batch.py)
- [test_volume_animation.py](../tools/visitor_forge_2d/tests/test_volume_animation.py)
- [test_volume_animation_diagnostics.py](../tools/visitor_forge_2d/tests/test_volume_animation_diagnostics.py)
- [test_volume_branching.py](../tools/visitor_forge_2d/tests/test_volume_branching.py)
- [test_volume_color_batch.py](../tools/visitor_forge_2d/tests/test_volume_color_batch.py)
- [test_volume_color_depth.py](../tools/visitor_forge_2d/tests/test_volume_color_depth.py)
- [test_volume_curved_geometry.py](../tools/visitor_forge_2d/tests/test_volume_curved_geometry.py)
- [test_volume_design_form.py](../tools/visitor_forge_2d/tests/test_volume_design_form.py)
- [test_volume_faceted.py](../tools/visitor_forge_2d/tests/test_volume_faceted.py)
- [test_volume_foot_contact.py](../tools/visitor_forge_2d/tests/test_volume_foot_contact.py)
- [test_volume_foot_ik.py](../tools/visitor_forge_2d/tests/test_volume_foot_ik.py)
- [test_volume_game_scale.py](../tools/visitor_forge_2d/tests/test_volume_game_scale.py)
- [test_volume_generic_creatures.py](../tools/visitor_forge_2d/tests/test_volume_generic_creatures.py)
- [test_volume_heterogeneous_batch.py](../tools/visitor_forge_2d/tests/test_volume_heterogeneous_batch.py)
- [test_volume_ik.py](../tools/visitor_forge_2d/tests/test_volume_ik.py)
- [test_volume_ik_integration.py](../tools/visitor_forge_2d/tests/test_volume_ik_integration.py)
- [test_volume_masks.py](../tools/visitor_forge_2d/tests/test_volume_masks.py)
- [test_volume_mesh_ground.py](../tools/visitor_forge_2d/tests/test_volume_mesh_ground.py)
- [test_volume_nautical.py](../tools/visitor_forge_2d/tests/test_volume_nautical.py)
- [test_volume_organic.py](../tools/visitor_forge_2d/tests/test_volume_organic.py)
- [test_volume_palette.py](../tools/visitor_forge_2d/tests/test_volume_palette.py)
- [test_volume_pirate_detail.py](../tools/visitor_forge_2d/tests/test_volume_pirate_detail.py)
- [test_volume_polygon_geometry.py](../tools/visitor_forge_2d/tests/test_volume_polygon_geometry.py)
- [test_volume_radial.py](../tools/visitor_forge_2d/tests/test_volume_radial.py)
- [test_volume_recipe_catalog.py](../tools/visitor_forge_2d/tests/test_volume_recipe_catalog.py)
- [test_volume_rig.py](../tools/visitor_forge_2d/tests/test_volume_rig.py)
- [test_volume_rig_spec.py](../tools/visitor_forge_2d/tests/test_volume_rig_spec.py)
- [test_volume_skin.py](../tools/visitor_forge_2d/tests/test_volume_skin.py)
- [test_volume_source_inspection.py](../tools/visitor_forge_2d/tests/test_volume_source_inspection.py)
- [test_volume_stone.py](../tools/visitor_forge_2d/tests/test_volume_stone.py)
- [test_volume_timber.py](../tools/visitor_forge_2d/tests/test_volume_timber.py)
- [test_volume_torus.py](../tools/visitor_forge_2d/tests/test_volume_torus.py)
- [test_volume_validation.py](../tools/visitor_forge_2d/tests/test_volume_validation.py)
- [test_volume_workers.py](../tools/visitor_forge_2d/tests/test_volume_workers.py)
- [test_volumetric.py](../tools/visitor_forge_2d/tests/test_volumetric.py)
- [test_wizard_cast_event.py](../tools/visitor_forge_2d/tests/test_wizard_cast_event.py)
- [test_wizard_idle_ik.py](../tools/visitor_forge_2d/tests/test_wizard_idle_ik.py)
- [test_wizard_v03_detail_ik.py](../tools/visitor_forge_2d/tests/test_wizard_v03_detail_ik.py)
- [test_wizard_walk_ik.py](../tools/visitor_forge_2d/tests/test_wizard_walk_ik.py)
- [wheel_smoke.py](../tools/visitor_forge_2d/tests/wheel_smoke.py)

## tools/visitor_forge_2d/tests_browser

- [README.md](../tools/visitor_forge_2d/tests_browser/README.md)
- [test_canvas_effect_detail_review.py](../tools/visitor_forge_2d/tests_browser/test_canvas_effect_detail_review.py)
- [test_effect_area_spells_review.py](../tools/visitor_forge_2d/tests_browser/test_effect_area_spells_review.py)
- [test_effect_projectiles.py](../tools/visitor_forge_2d/tests_browser/test_effect_projectiles.py)
- [test_effect_sword_trails_review.py](../tools/visitor_forge_2d/tests_browser/test_effect_sword_trails_review.py)
- [test_knight_ik_review.py](../tools/visitor_forge_2d/tests_browser/test_knight_ik_review.py)
- [test_volume_abyssal_actions_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_abyssal_actions_review.py)
- [test_volume_abyssal_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_abyssal_review.py)
- [test_volume_abyssal_skin_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_abyssal_skin_review.py)
- [test_volume_abyssal_walk_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_abyssal_walk_review.py)
- [test_volume_animation_export.py](../tools/visitor_forge_2d/tests_browser/test_volume_animation_export.py)
- [test_volume_color_qa.py](../tools/visitor_forge_2d/tests_browser/test_volume_color_qa.py)
- [test_volume_game_scale_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_game_scale_review.py)
- [test_volume_ik_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_ik_review.py)
- [test_volume_masks_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_masks_review.py)
- [test_volume_palette_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_palette_review.py)
- [test_volume_walk_review.py](../tools/visitor_forge_2d/tests_browser/test_volume_walk_review.py)
- [test_volumetric_review.py](../tools/visitor_forge_2d/tests_browser/test_volumetric_review.py)
- [test_wizard_cast_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_cast_review.py)
- [test_wizard_idle_ik_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_idle_ik_review.py)
- [test_wizard_revision_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_revision_review.py)
- [test_wizard_v03_detail_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_v03_detail_review.py)
- [test_wizard_v03_idle_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_v03_idle_review.py)
- [test_wizard_walk_review.py](../tools/visitor_forge_2d/tests_browser/test_wizard_walk_review.py)

## tools/visitor_forge_2d/third_party

- [README.md](../tools/visitor_forge_2d/third_party/README.md)

## tools/visitor_forge_2d/third_party/libmypaint

- [NOTICE.txt](../tools/visitor_forge_2d/third_party/libmypaint/NOTICE.txt)

## tools/visitor_forge_2d/worker_requests

- [README.md](../tools/visitor_forge_2d/worker_requests/README.md)
- [trash_bin_green_swing_v1.json](../tools/visitor_forge_2d/worker_requests/trash_bin_green_swing_v1.json)

## Complementos do runtime neural

- [neural.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural.py)
- [neural_smoke.py](../tools/visitor_forge_2d/runtime/tests/neural_smoke.py)
- [NEURAL_RUNBOOK.md](../tools/visitor_forge_2d/runtime/NEURAL_RUNBOOK.md)

## Backup neural

- [neural_backup.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_backup.py)
- [test_neural_backup.py](../tools/visitor_forge_2d/runtime/tests/test_neural_backup.py)

## Aprendizado incremental neural

- [neural_incremental.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_incremental.py)
- [test_neural_incremental.py](../tools/visitor_forge_2d/runtime/tests/test_neural_incremental.py)

## Corpus semântico de partes S1

- [semantic_parts.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/semantic_parts.py)
- [test_semantic_parts.py](../tools/visitor_forge_2d/tests/test_semantic_parts.py)
- [A7_SEMANTIC_PARTS.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_PARTS.md)

## Motor neural CPU V2

- [neural_engine.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_engine.py)
- [test_neural_engine.py](../tools/visitor_forge_2d/runtime/tests/test_neural_engine.py)

## Handoff neural H1

- [neural_exchange.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_exchange.py)
- [test_neural_exchange.py](../tools/visitor_forge_2d/runtime/tests/test_neural_exchange.py)
- [COLAB_RUNBOOK.md](../tools/visitor_forge_2d/runtime/COLAB_RUNBOOK.md)

## Piloto visual nativo V2

- [visual_observation_v2.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/visual_observation_v2.py)
- [test_visual_observation_v2.py](../tools/visitor_forge_2d/tests/test_visual_observation_v2.py)
- [A7_NATIVE_VISUAL_PILOT.md](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_PILOT.md)

## Revisão visual V2.4

- [native_visual_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/native_visual_review.py)
- [test_native_visual_review.py](../tools/visitor_forge_2d/tests/test_native_visual_review.py)
- [A7_NATIVE_VISUAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_REVIEW.md)

## Experimento neural nativo V2.5

- [native_neural.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/native_neural.py)
- [test_native_neural.py](../tools/visitor_forge_2d/runtime/tests/test_native_neural.py)
- [A7_NATIVE_NEURAL_RUNBOOK.md](../tools/visitor_forge_2d/runtime/A7_NATIVE_NEURAL_RUNBOOK.md)

## Partes semânticas S2/V2.6

- [source_semantic_parts.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/source_semantic_parts.py)
- [test_source_semantic_parts.py](../tools/visitor_forge_2d/tests/test_source_semantic_parts.py)
- [A7_SOURCE_SEMANTIC_PARTS.md](../tools/visitor_forge_2d/docs/A7_SOURCE_SEMANTIC_PARTS.md)

## Detector de partes V2.7

- [source_part_detector.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/source_part_detector.py)
- [test_source_part_detector.py](../tools/visitor_forge_2d/tests/test_source_part_detector.py)
- [A7_SOURCE_PART_DETECTOR.md](../tools/visitor_forge_2d/docs/A7_SOURCE_PART_DETECTOR.md)

## Classificador de partes V2.8

- [part_classifier.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/part_classifier.py)
- [part_classifier_smoke.py](../tools/visitor_forge_2d/runtime/tests/part_classifier_smoke.py)
- [A7_PART_CLASSIFIER_RUNBOOK.md](../tools/visitor_forge_2d/runtime/A7_PART_CLASSIFIER_RUNBOOK.md)

## Composição semântica 2D V2.9

- [semantic_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_composition.py)
- [test_semantic_composition.py](../tools/visitor_forge_2d/tests/test_semantic_composition.py)
- [A7_SEMANTIC_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_COMPOSITION.md)

## Autocrítica V3.0

- [semantic_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_critique.py)
- [A7_SEMANTIC_CRITIQUE.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_CRITIQUE.md)

## Encaixes V3.1

- [semantic_attachments.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_attachments.py)
- [A7_SEMANTIC_ATTACHMENTS.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_ATTACHMENTS.md)

## Autoria de primitivas V3.2

- [primitive_authoring.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_authoring.py)
- [test_primitive_authoring.py](../tools/visitor_forge_2d/tests/test_primitive_authoring.py)
- [A7_PRIMITIVE_AUTHORING.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_AUTHORING.md)

## Aprendizado de correções V3.3

- [correction_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/correction_learning.py)
- [test_correction_learning.py](../tools/visitor_forge_2d/tests/test_correction_learning.py)
- [A7_CORRECTION_LEARNING.md](../tools/visitor_forge_2d/docs/A7_CORRECTION_LEARNING.md)

## Materiais e tonalidades V3.4

- [material_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/material_learning.py)
- [test_material_learning.py](../tools/visitor_forge_2d/tests/test_material_learning.py)
- [A7_MATERIAL_LEARNING.md](../tools/visitor_forge_2d/docs/A7_MATERIAL_LEARNING.md)

## Composição autônoma V3.5

- [autonomous_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/autonomous_composition.py)
- [test_autonomous_composition.py](../tools/visitor_forge_2d/tests/test_autonomous_composition.py)
- [A7_AUTONOMOUS_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_AUTONOMOUS_COMPOSITION.md)

## Homologação V3.6

- [composition_benchmark.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/composition_benchmark.py)
- [test_composition_benchmark.py](../tools/visitor_forge_2d/tests/test_composition_benchmark.py)
- [A7_COMPOSITION_BENCHMARK.md](../tools/visitor_forge_2d/docs/A7_COMPOSITION_BENCHMARK.md)

## Recuperação V3.7

- [component_recovery.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/component_recovery.py)
- [test_component_recovery.py](../tools/visitor_forge_2d/tests/test_component_recovery.py)
- [A7_COMPONENT_RECOVERY.md](../tools/visitor_forge_2d/docs/A7_COMPONENT_RECOVERY.md)

## Otimização V3.8

- [primitive_optimization.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_optimization.py)
- [test_primitive_optimization.py](../tools/visitor_forge_2d/tests/test_primitive_optimization.py)
- [A7_PRIMITIVE_OPTIMIZATION.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_OPTIMIZATION.md)

## Composição experimental V3.9

- [experimental_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/experimental_composition.py)
- [test_experimental_composition.py](../tools/visitor_forge_2d/tests/test_experimental_composition.py)
- [A7_EXPERIMENTAL_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_EXPERIMENTAL_COMPOSITION.md)

## Ponte Dataset Forge V4.0

- [dataset_bridge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_bridge.py)
- [test_dataset_bridge.py](../tools/visitor_forge_2d/tests/test_dataset_bridge.py)
- [A7_DATASET_BRIDGE.md](../tools/visitor_forge_2d/docs/A7_DATASET_BRIDGE.md)

## Inferência Dataset Forge V4.1

- [dataset_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_inference.py)
- [test_dataset_inference.py](../tools/visitor_forge_2d/tests/test_dataset_inference.py)
- [A7_DATASET_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_INFERENCE.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/inference/A7_DATASET_INFERENCE.md)

## Planejador Dataset Forge V4.2

- [dataset_planner.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_planner.py)
- [test_dataset_planner.py](../tools/visitor_forge_2d/tests/test_dataset_planner.py)
- [A7_DATASET_PLANNER.md](../tools/visitor_forge_2d/docs/A7_DATASET_PLANNER.md)

## Geração composta V4.3

- [dataset_object_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_object_inference.py)
- [test_dataset_object_inference.py](../tools/visitor_forge_2d/tests/test_dataset_object_inference.py)
- [A7_DATASET_OBJECT_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_OBJECT_INFERENCE.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/inference/A7_DATASET_OBJECT_INFERENCE.md)

## Autocrítica V4.4

- [dataset_self_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_self_critique.py)
- [test_dataset_self_critique.py](../tools/visitor_forge_2d/tests/test_dataset_self_critique.py)
- [A7_DATASET_SELF_CRITIQUE.md](../tools/visitor_forge_2d/docs/A7_DATASET_SELF_CRITIQUE.md)

## Personagens V4.5

- [dataset_character_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_rig.py)
- [test_dataset_character_rig.py](../tools/visitor_forge_2d/tests/test_dataset_character_rig.py)
- [A7_DATASET_CHARACTER_RIG.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_RIG.md)

## Inferência anatômica V5.0

- [dataset_anatomy_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_anatomy_inference.py)
- [test_dataset_anatomy_inference.py](../tools/visitor_forge_2d/tests/test_dataset_anatomy_inference.py)
- [A7_DATASET_ANATOMY_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_ANATOMY_INFERENCE.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/inference/A7_DATASET_ANATOMY_INFERENCE.md)

## Aparência V5.1

- [dataset_character_appearance.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_appearance.py)
- [test_dataset_character_appearance.py](../tools/visitor_forge_2d/tests/test_dataset_character_appearance.py)
- [A7_DATASET_CHARACTER_APPEARANCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_APPEARANCE.md)

## Projeções direcionais V5.2

- [dataset_character_views.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_views.py)
- [test_dataset_character_views.py](../tools/visitor_forge_2d/tests/test_dataset_character_views.py)
- [A7_DATASET_CHARACTER_VIEWS.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_VIEWS.md)

## Animações V5.3

- [dataset_character_animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_animation.py)
- [test_dataset_character_animation.py](../tools/visitor_forge_2d/tests/test_dataset_character_animation.py)
- [A7_DATASET_CHARACTER_ANIMATION.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_ANIMATION.md)

## Revisão de movimento V5.4

- [dataset_character_motion_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_motion_review.py)
- [test_dataset_character_motion_review.py](../tools/visitor_forge_2d/tests/test_dataset_character_motion_review.py)
- [A7_DATASET_CHARACTER_MOTION_REVIEW.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MOTION_REVIEW.md)

## Pré-homologação Terrania V5.5

- [terrania_character_preflight.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/terrania_character_preflight.py)
- [test_terrania_character_preflight.py](../tools/visitor_forge_2d/tests/test_terrania_character_preflight.py)
- [A7_TERRANIA_CHARACTER_PREFLIGHT.md](../tools/visitor_forge_2d/docs/A7_TERRANIA_CHARACTER_PREFLIGHT.md)

## Modelos de personagem V6.0

- [dataset_character_models.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_character_models.py)
- [test_dataset_character_models.py](../tools/visitor_forge_2d/tests/test_dataset_character_models.py)
- [A7_DATASET_CHARACTER_MODELS.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MODELS.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/inference/A7_DATASET_CHARACTER_MODELS.md)

## Benchmark de checkpoints V6.1

- [dataset_character_benchmark.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_benchmark.py)
- [test_dataset_character_benchmark.py](../tools/visitor_forge_2d/tests/test_dataset_character_benchmark.py)
- [A7_CHARACTER_CHECKPOINT_BENCHMARK.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_CHECKPOINT_BENCHMARK.md)

## Lote piloto V6.2

- [dataset_character_pilot.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_pilot.py)
- [test_dataset_character_pilot.py](../tools/visitor_forge_2d/tests/test_dataset_character_pilot.py)
- [A7_CHARACTER_PILOT.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_PILOT.md)

## Diagnóstico visual V6.3

- [dataset_character_visual_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_visual_review.py)
- [test_dataset_character_visual_review.py](../tools/visitor_forge_2d/tests/test_dataset_character_visual_review.py)
- [A7_CHARACTER_VISUAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_VISUAL_REVIEW.md)

## Refinamento geométrico V6.4

- [dataset_character_refinement.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_refinement.py)
- [test_dataset_character_refinement.py](../tools/visitor_forge_2d/tests/test_dataset_character_refinement.py)
- [A7_CHARACTER_REFINEMENT.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_REFINEMENT.md)

## Homologação V6.5

- [dataset_character_qualification.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_character_qualification.py)
- [test_dataset_character_qualification.py](../tools/visitor_forge_2d/tests/test_dataset_character_qualification.py)
- [A7_CHARACTER_QUALIFICATION.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_QUALIFICATION.md)

## Integração direcional V7.0

- [dataset_directional_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_review.py)
- [test_dataset_directional_review.py](../tools/visitor_forge_2d/tests/test_dataset_directional_review.py)
- [A7_DATASET_DIRECTIONAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_REVIEW.md)

## Projeções de receita frontal V7.1

- [dataset_directional_source.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_source.py)
- [test_dataset_directional_source.py](../tools/visitor_forge_2d/tests/test_dataset_directional_source.py)
- [A7_DATASET_DIRECTIONAL_SOURCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_SOURCE.md)

## Profundidade V7.2

- [dataset_directional_depth.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_depth.py)
- [test_dataset_directional_depth.py](../tools/visitor_forge_2d/tests/test_dataset_directional_depth.py)
- [A7_DATASET_DIRECTIONAL_DEPTH.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DEPTH.md)

## Detalhes direcionais V7.3

- [dataset_directional_detail.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_detail.py)
- [test_dataset_directional_detail.py](../tools/visitor_forge_2d/tests/test_dataset_directional_detail.py)
- [A7_DATASET_DIRECTIONAL_DETAIL.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DETAIL.md)

## Acabamento direcional V7.4

- [dataset_directional_finish.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/dataset_directional_finish.py)
- [test_dataset_directional_finish.py](../tools/visitor_forge_2d/tests/test_dataset_directional_finish.py)
- [A7_DATASET_DIRECTIONAL_FINISH.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_FINISH.md)
- [A7_CI_MANUAL_TEMPORARY.md](A7_CI_MANUAL_TEMPORARY.md)

## Treinamento orgânico V1

- [organic_surface_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_surface_training.py)
- [test_organic_surface_training.py](../tools/visitor_forge_2d/tests/test_organic_surface_training.py)
- [A7_ORGANIC_SURFACE_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_SURFACE_TRAINING.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_SURFACE_TRAINING.md)

- [organic_surface_application.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_surface_application.py)
- [test_organic_surface_application.py](../tools/visitor_forge_2d/tests/test_organic_surface_application.py)

- [organic_map_bridge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_map_bridge.py)
- [test_organic_expanded_profiles.py](../tools/visitor_forge_2d/tests/test_organic_expanded_profiles.py)

- [organic_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_geometry_training.py)
- [test_organic_geometry_training.py](../tools/visitor_forge_2d/tests/test_organic_geometry_training.py)
- [A7_ORGANIC_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_GEOMETRY_TRAINING.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_GEOMETRY_TRAINING.md)

- [organic_recipe_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_recipe_composition.py)
- [test_organic_recipe_composition.py](../tools/visitor_forge_2d/tests/test_organic_recipe_composition.py)
- [A7_ORGANIC_RECIPE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_RECIPE_COMPOSITION.md)

- [organic_render_validation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_render_validation.py)
- [test_organic_render_validation.py](../tools/visitor_forge_2d/tests/test_organic_render_validation.py)
- [A7_ORGANIC_RENDER_VALIDATION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_RENDER_VALIDATION.md)

- [organic_parameter_distribution.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_parameter_distribution.py)
- [test_organic_parameter_distribution.py](../tools/visitor_forge_2d/tests/test_organic_parameter_distribution.py)
- [A7_ORGANIC_PARAMETER_DISTRIBUTION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_PARAMETER_DISTRIBUTION.md)

- [organic_tree_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_tree_composition.py)
- [test_organic_tree_composition.py](../tools/visitor_forge_2d/tests/test_organic_tree_composition.py)
- [A7_ORGANIC_TREE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_TREE_COMPOSITION.md)

- [organic_training_campaign.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_training_campaign.py)
- [test_organic_training_campaign.py](../tools/visitor_forge_2d/tests/test_organic_training_campaign.py)
- [A7_ORGANIC_TRAINING_CAMPAIGN.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_TRAINING_CAMPAIGN.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_TRAINING_CAMPAIGN.md)

- [organic_campaign.py](../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/organic_campaign.py)
- [ORGANIC_CAMPAIGN_RUNBOOK.md](../tools/visitor_forge_2d/runtime/ORGANIC_CAMPAIGN_RUNBOOK.md)
- [test_organic_campaign.py](../tools/visitor_forge_2d/runtime/tests/test_organic_campaign.py)

- [primitive_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/primitive_geometry_training.py)
- [A7_PRIMITIVE_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_GEOMETRY_TRAINING.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md)
- [test_primitive_geometry_training.py](../tools/visitor_forge_2d/tests/test_primitive_geometry_training.py)

- [dev_pool.py](../tools/a7_dev_pool/dev_pool.py)
- [test_dev_pool.py](../tools/a7_dev_pool/test_dev_pool.py)
- [A7 Dev Pool](../tools/a7_dev_pool/README.md)
- [a7-dev-pool.yml](../.github/workflows/a7-dev-pool.yml)

- [foundation_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/foundation_geometry_training.py)
- [test_foundation_geometry_training.py](../tools/visitor_forge_2d/tests/test_foundation_geometry_training.py)
- [A7_FOUNDATION_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_FOUNDATION_GEOMETRY_TRAINING.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_FOUNDATION_GEOMETRY_TRAINING.md)

- [arch_composition_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/arch_composition_training.py)
- [arch_preview.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/arch_preview.py)
- [test_arch_composition_training.py](../tools/visitor_forge_2d/tests/test_arch_composition_training.py)
- [A7_ARCH_COMPOSITION_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ARCH_COMPOSITION_TRAINING.md) — encaminhamento; [canônico](../tools/visitor_forge_2d/docs/learning/A7_ARCH_COMPOSITION_TRAINING.md)

## Lote 002 — verificação geométrica
- [canvas_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/canvas_geometry.py)
- [transform_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/transform_verifier.py)
- [test_transform_verifier.py](../tools/visitor_forge_2d/tests/test_transform_verifier.py)
- [A7_TRANSFORM_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_TRANSFORM_VERIFICATION.md)

## Lote 003 — regiões e interseções
- [region_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/region_geometry.py)
- [relation_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/relation_verifier.py)
- [test_relation_verifier.py](../tools/visitor_forge_2d/tests/test_relation_verifier.py)
- [A7_RELATION_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_RELATION_VERIFICATION.md)

## Diagnóstico de criaturas
- [creature_diagnostic.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/creature_diagnostic.py)
- [A7_CREATURE_DIAGNOSTIC.md](../tools/visitor_forge_2d/docs/A7_CREATURE_DIAGNOSTIC.md)

## Massas orgânicas P0
- [organic_mass_2d.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_mass_2d.py)
- [test_organic_mass_2d.py](../tools/visitor_forge_2d/tests/test_organic_mass_2d.py)
- [A7_ORGANIC_MASS_2D.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_MASS_2D.md)

## Encaixes orgânicos P1
- [organic_mass_attachments.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_mass_attachments.py)
- [test_organic_mass_attachments.py](../tools/visitor_forge_2d/tests/test_organic_mass_attachments.py)
- [A7_ORGANIC_MASS_ATTACHMENTS.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_MASS_ATTACHMENTS.md)

## Estudo unificado de assets Terrania
- [Catálogo e plano](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/README.md)
- [catalog.tsv](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/catalog.tsv)
- [reference_catalog.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/reference_catalog.py)
- [test_reference_catalog.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/test_reference_catalog.py)

## Representação compartilhada de assets
- [asset_graph.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/asset_graph.py)
- [test_asset_graph.py](../tools/visitor_forge_2d/tests/test_asset_graph.py)
- [A7_ASSET_GRAPH.md](../tools/visitor_forge_2d/docs/A7_ASSET_GRAPH.md)

## Adaptadores do grafo compartilhado
- [asset_graph_adapters.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/asset_graph_adapters.py)
- [test_asset_graph_adapters.py](../tools/visitor_forge_2d/tests/test_asset_graph_adapters.py)
- [A7_ASSET_GRAPH_ADAPTERS.md](../tools/visitor_forge_2d/docs/A7_ASSET_GRAPH_ADAPTERS.md)

## Regiões de referência de escudos e efeitos
- [components.tsv](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/components.tsv)
- [reference_components.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/reference_components.py)
- [test_reference_components.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/test_reference_components.py)

## docs/domains — navegação por responsabilidade

- [domains/MIGRATION.md](domains/MIGRATION.md)
- [domains/README.md](domains/README.md)
- [domains/ai/README.md](domains/ai/README.md)
- [domains/assets/README.md](domains/assets/README.md)
- [domains/documentation/README.md](domains/documentation/README.md)
- [domains/engine/README.md](domains/engine/README.md)
- [domains/mcp/README.md](domains/mcp/README.md)
- [domains/operations/README.md](domains/operations/README.md)

## Documentação técnica — grupos da fase 04

- [architecture/README.md](../tools/visitor_forge_2d/docs/architecture/README.md)
- [learning/README.md](../tools/visitor_forge_2d/docs/learning/README.md)
- [inference/README.md](../tools/visitor_forge_2d/docs/inference/README.md)
- [engine/README.md](../tools/visitor_forge_2d/docs/engine/README.md)
- [reference/README.md](../tools/visitor_forge_2d/docs/reference/README.md)
- [operations/README.md](../tools/visitor_forge_2d/docs/operations/README.md)
- [quality/README.md](../tools/visitor_forge_2d/docs/quality/README.md)
- [history/README.md](../tools/visitor_forge_2d/docs/history/README.md)

- [history/ARCHITECTURE.md](../tools/visitor_forge_2d/docs/history/ARCHITECTURE.md) — canônico
- [inference/A7_DATASET_ANATOMY_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_ANATOMY_INFERENCE.md) — canônico
- [inference/A7_DATASET_CHARACTER_MODELS.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_CHARACTER_MODELS.md) — canônico
- [inference/A7_DATASET_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_INFERENCE.md) — canônico
- [inference/A7_DATASET_OBJECT_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_OBJECT_INFERENCE.md) — canônico
- [learning/A7_ARCH_COMPOSITION_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ARCH_COMPOSITION_TRAINING.md) — canônico
- [learning/A7_FOUNDATION_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_FOUNDATION_GEOMETRY_TRAINING.md) — canônico
- [learning/A7_ORGANIC_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_GEOMETRY_TRAINING.md) — canônico
- [learning/A7_ORGANIC_SURFACE_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_SURFACE_TRAINING.md) — canônico
- [learning/A7_ORGANIC_TRAINING_CAMPAIGN.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_TRAINING_CAMPAIGN.md) — canônico
- [learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md) — canônico

## Catálogo de assets — fase 06

- [inventory.tsv](../tools/visitor_forge_2d/asset_catalog/inventory.tsv)
- [shared/README.md](../tools/visitor_forge_2d/asset_catalog/shared/README.md)
- [README.md](../tools/visitor_forge_2d/asset_catalog/README.md)
- [projects/README.md](../tools/visitor_forge_2d/asset_catalog/projects/README.md)
- [examples/README.md](../tools/visitor_forge_2d/asset_catalog/examples/README.md)
- [check_inventory.py](../tools/visitor_forge_2d/asset_catalog/check_inventory.py)
- [test_inventory.py](../tools/visitor_forge_2d/asset_catalog/test_inventory.py)

## Validação por responsabilidade — fase 07

- [ci/VALIDATION.md](../tools/visitor_forge_2d/ci/VALIDATION.md)
- [Catálogo completo de testes Forge](../tools/visitor_forge_2d/tests/README.md)
- [Mapa de workflows](../.github/workflows/README.md)
