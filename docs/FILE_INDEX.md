# Inventário de arquivos do Asset Forge

Mapa físico inicial de 1181 arquivos versionados, um link por caminho, incluindo este índice e o relatório de consolidação. Gerado na fase 08 a partir da árvore Git auditada e dos arquivos desta alteração. Para escolher ferramenta ou assunto, use [INDEX.md](INDEX.md) e [mapa por responsabilidade](domains/README.md); para evidência da auditoria, [FINAL_REVIEW.md](domains/FINAL_REVIEW.md). Atualizar ao adicionar, mover ou remover arquivos. Dados de execução não entram aqui.

## Raiz

- [.gitignore](../.gitignore)
- [AGENTS.md](../AGENTS.md)
- [README.md](../README.md)

## .github/workflows

- [a7-advanced-112.yml](../.github/workflows/a7-advanced-112.yml)
- [README.md](../.github/workflows/README.md)
- [a7-audio-lab-smoke.yml](../.github/workflows/a7-audio-lab-smoke.yml)
- [a7-character-pilot-smoke.yml](../.github/workflows/a7-character-pilot-smoke.yml)
- [a7-dataset-character-parity.yml](../.github/workflows/a7-dataset-character-parity.yml)
- [a7-dev-pool.yml](../.github/workflows/a7-dev-pool.yml)
- [a7-npc-supervised.yml](../.github/workflows/a7-npc-supervised.yml)
- [a7-operator-vps.yml](../.github/workflows/a7-operator-vps.yml)
- [a7-directional-review-smoke.yml](../.github/workflows/a7-directional-review-smoke.yml)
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

## docs

- [ATTRIBUTION_AND_COMMERCIAL_USE.md](ATTRIBUTION_AND_COMMERCIAL_USE.md)

- [A7_CURRICULO_PROJETOS_COMPLETOS.md](A7_CURRICULO_PROJETOS_COMPLETOS.md)

- [A7_CI_MANUAL_TEMPORARY.md](A7_CI_MANUAL_TEMPORARY.md)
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

## docs/domains

- [FINAL_REVIEW.md](domains/FINAL_REVIEW.md)
- [MIGRATION.md](domains/MIGRATION.md)
- [README.md](domains/README.md)

## docs/domains/ai

- [README.md](domains/ai/README.md)

## docs/domains/assets

- [README.md](domains/assets/README.md)

## docs/domains/documentation

- [README.md](domains/documentation/README.md)

## docs/domains/engine

- [README.md](domains/engine/README.md)

## docs/domains/mcp

- [README.md](domains/mcp/README.md)

## docs/domains/operations

- [README.md](domains/operations/README.md)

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

## tools/a7_dev_pool

- [README.md](../tools/a7_dev_pool/README.md)
- [dev_pool.py](../tools/a7_dev_pool/dev_pool.py)
- [test_dev_pool.py](../tools/a7_dev_pool/test_dev_pool.py)

## tools/lhs-mcp

- [LHS_LEGACY.md](../tools/lhs-mcp/LHS_LEGACY.md)
- [README.md](../tools/lhs-mcp/README.md)
- [a7-smoke.mjs](../tools/lhs-mcp/a7-smoke.mjs)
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
- [scope-policy.mjs](../tools/lhs-mcp/scope-policy.mjs)
- [scope-policy.test.mjs](../tools/lhs-mcp/scope-policy.test.mjs)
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

## tools/visitor_forge_2d/asset_catalog

- [README.md](../tools/visitor_forge_2d/asset_catalog/README.md)
- [check_inventory.py](../tools/visitor_forge_2d/asset_catalog/check_inventory.py)
- [inventory.tsv](../tools/visitor_forge_2d/asset_catalog/inventory.tsv)
- [test_inventory.py](../tools/visitor_forge_2d/asset_catalog/test_inventory.py)

## tools/visitor_forge_2d/asset_catalog/examples

- [README.md](../tools/visitor_forge_2d/asset_catalog/examples/README.md)

## tools/visitor_forge_2d/asset_catalog/projects

- [README.md](../tools/visitor_forge_2d/asset_catalog/projects/README.md)

## tools/visitor_forge_2d/asset_catalog/shared

- [README.md](../tools/visitor_forge_2d/asset_catalog/shared/README.md)

## tools/visitor_forge_2d/ci

- [README.md](../tools/visitor_forge_2d/ci/README.md)
- [VALIDATION.md](../tools/visitor_forge_2d/ci/VALIDATION.md)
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
- [a7-panel-live.py](../tools/visitor_forge_2d/ci/vps/a7-panel-live.py)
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
- [test-panel-live.py](../tools/visitor_forge_2d/ci/vps/test-panel-live.py)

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
- [A7_ARCH_COMPOSITION_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ARCH_COMPOSITION_TRAINING.md)
- [A7_AREA_SPELLS.md](../tools/visitor_forge_2d/docs/A7_AREA_SPELLS.md)
- [A7_ARTICULATION_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ARTICULATION_VERIFICATION.md)
- [A7_ART_PLANNER_V1.md](../tools/visitor_forge_2d/docs/A7_ART_PLANNER_V1.md)
- [A7_ASSEMBLY_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ASSEMBLY_VERIFICATION.md)
- [A7_ASSET_DELIVERY.md](../tools/visitor_forge_2d/docs/A7_ASSET_DELIVERY.md)
- [A7_ASSET_GRAPH.md](../tools/visitor_forge_2d/docs/A7_ASSET_GRAPH.md)
- [A7_ASSET_GRAPH_ADAPTERS.md](../tools/visitor_forge_2d/docs/A7_ASSET_GRAPH_ADAPTERS.md)
- [A7_AUTONOMOUS_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_AUTONOMOUS_COMPOSITION.md)
- [A7_CANVAS_DETAIL.md](../tools/visitor_forge_2d/docs/A7_CANVAS_DETAIL.md)
- [A7_CHARACTER_CHECKPOINT_BENCHMARK.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_CHECKPOINT_BENCHMARK.md)
- [A7_CHARACTER_PILOT.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_PILOT.md)
- [A7_CHARACTER_QUALIFICATION.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_QUALIFICATION.md)
- [A7_CHARACTER_REFINEMENT.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_REFINEMENT.md)
- [A7_CHARACTER_VISUAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_CHARACTER_VISUAL_REVIEW.md)
- [A7_COLOR_QA.md](../tools/visitor_forge_2d/docs/A7_COLOR_QA.md)
- [A7_COMPONENT_RECOVERY.md](../tools/visitor_forge_2d/docs/A7_COMPONENT_RECOVERY.md)
- [A7_COMPOSITION_BENCHMARK.md](../tools/visitor_forge_2d/docs/A7_COMPOSITION_BENCHMARK.md)
- [A7_CONTOUR_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_CONTOUR_VERIFICATION.md)
- [A7_CORRECTION_LEARNING.md](../tools/visitor_forge_2d/docs/A7_CORRECTION_LEARNING.md)
- [A7_CREATURE_DIAGNOSTIC.md](../tools/visitor_forge_2d/docs/A7_CREATURE_DIAGNOSTIC.md)
- [A7_DATASET_ANATOMY_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_ANATOMY_INFERENCE.md)
- [A7_DATASET_BRIDGE.md](../tools/visitor_forge_2d/docs/A7_DATASET_BRIDGE.md)
- [A7_DATASET_CHARACTER_ANIMATION.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_ANIMATION.md)
- [A7_DATASET_CHARACTER_APPEARANCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_APPEARANCE.md)
- [A7_DATASET_CHARACTER_MODELS.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MODELS.md)
- [A7_DATASET_CHARACTER_MOTION_REVIEW.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MOTION_REVIEW.md)
- [A7_DATASET_CHARACTER_RIG.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_RIG.md)
- [A7_DATASET_CHARACTER_VIEWS.md](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_VIEWS.md)
- [A7_DATASET_DIRECTIONAL_DEPTH.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DEPTH.md)
- [A7_DATASET_DIRECTIONAL_DETAIL.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DETAIL.md)
- [A7_DATASET_DIRECTIONAL_FINISH.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_FINISH.md)
- [A7_DATASET_DIRECTIONAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_REVIEW.md)
- [A7_DATASET_DIRECTIONAL_SOURCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_SOURCE.md)
- [A7_DATASET_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_INFERENCE.md)
- [A7_DATASET_OBJECT_INFERENCE.md](../tools/visitor_forge_2d/docs/A7_DATASET_OBJECT_INFERENCE.md)
- [A7_DATASET_PLANNER.md](../tools/visitor_forge_2d/docs/A7_DATASET_PLANNER.md)
- [A7_DATASET_SELF_CRITIQUE.md](../tools/visitor_forge_2d/docs/A7_DATASET_SELF_CRITIQUE.md)
- [A7_DESIGN_FORM.md](../tools/visitor_forge_2d/docs/A7_DESIGN_FORM.md)
- [A7_DRAW_ENGINE_V2.md](../tools/visitor_forge_2d/docs/A7_DRAW_ENGINE_V2.md)
- [A7_EXPERIMENTAL_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_EXPERIMENTAL_COMPOSITION.md)
- [A7_FOUNDATION_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_FOUNDATION_GEOMETRY_TRAINING.md)
- [A7_GENERAL_DRAWING.md](../tools/visitor_forge_2d/docs/A7_GENERAL_DRAWING.md)
- [A7_KNOWLEDGE_COMPONENT_REVIEW.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPONENT_REVIEW.md)
- [A7_KNOWLEDGE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPOSITION.md)
- [A7_KNOWLEDGE_CORRECTION.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_CORRECTION.md)
- [A7_KNOWLEDGE_IMPORT.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_IMPORT.md)
- [A7_KNOWLEDGE_SERVICES.md](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_SERVICES.md)
- [A7_LOCALIZED_FINISH.md](../tools/visitor_forge_2d/docs/A7_LOCALIZED_FINISH.md)
- [A7_MATERIAL_LEARNING.md](../tools/visitor_forge_2d/docs/A7_MATERIAL_LEARNING.md)
- [A7_NATIVE_VISUAL_PILOT.md](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_PILOT.md)
- [A7_NATIVE_VISUAL_REVIEW.md](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_REVIEW.md)
- [A7_ORGANIC_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_GEOMETRY_TRAINING.md)
- [A7_ORGANIC_MASS_2D.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_MASS_2D.md)
- [A7_ORGANIC_MASS_ATTACHMENTS.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_MASS_ATTACHMENTS.md)
- [A7_ORGANIC_PARAMETER_DISTRIBUTION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_PARAMETER_DISTRIBUTION.md)
- [A7_ORGANIC_RECIPE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_RECIPE_COMPOSITION.md)
- [A7_ORGANIC_RENDER_VALIDATION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_RENDER_VALIDATION.md)
- [A7_ORGANIC_SURFACE_TRAINING.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_SURFACE_TRAINING.md)
- [A7_ORGANIC_TRAINING_CAMPAIGN.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_TRAINING_CAMPAIGN.md)
- [A7_ORGANIC_TREE_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_ORGANIC_TREE_COMPOSITION.md)
- [A7_ORTHOGRAPHIC_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_ORTHOGRAPHIC_VERIFICATION.md)
- [A7_PIRATE_V2.md](../tools/visitor_forge_2d/docs/A7_PIRATE_V2.md)
- [A7_PIRATE_V3.md](../tools/visitor_forge_2d/docs/A7_PIRATE_V3.md)
- [A7_PIXEL_POLISH.md](../tools/visitor_forge_2d/docs/A7_PIXEL_POLISH.md)
- [A7_PRIMITIVE_AUTHORING.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_AUTHORING.md)
- [A7_PRIMITIVE_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_GEOMETRY_TRAINING.md)
- [A7_PRIMITIVE_OPTIMIZATION.md](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_OPTIMIZATION.md)
- [A7_PROJECTILES.md](../tools/visitor_forge_2d/docs/A7_PROJECTILES.md)
- [A7_REFERENCE_EXTRACT.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_EXTRACT.md)
- [A7_REFERENCE_FIT.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_FIT.md)
- [A7_REFERENCE_KNOWLEDGE.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_KNOWLEDGE.md)
- [A7_REFERENCE_RECOGNITION.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_RECOGNITION.md)
- [A7_REFERENCE_STATIC.md](../tools/visitor_forge_2d/docs/A7_REFERENCE_STATIC.md)
- [A7_RELATION_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_RELATION_VERIFICATION.md)
- [A7_SELECTIVE_CI.md](../tools/visitor_forge_2d/docs/A7_SELECTIVE_CI.md)
- [A7_SEMANTIC_ATTACHMENTS.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_ATTACHMENTS.md)
- [A7_SEMANTIC_COMPOSITION.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_COMPOSITION.md)
- [A7_SEMANTIC_CRITIQUE.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_CRITIQUE.md)
- [A7_SEMANTIC_PARTS.md](../tools/visitor_forge_2d/docs/A7_SEMANTIC_PARTS.md)
- [A7_SOURCE_PART_DETECTOR.md](../tools/visitor_forge_2d/docs/A7_SOURCE_PART_DETECTOR.md)
- [A7_SOURCE_SEMANTIC_PARTS.md](../tools/visitor_forge_2d/docs/A7_SOURCE_SEMANTIC_PARTS.md)
- [A7_SWORD_TRAILS.md](../tools/visitor_forge_2d/docs/A7_SWORD_TRAILS.md)
- [A7_TERRANIA_CHARACTER_PREFLIGHT.md](../tools/visitor_forge_2d/docs/A7_TERRANIA_CHARACTER_PREFLIGHT.md)
- [A7_TRANSFORM_VERIFICATION.md](../tools/visitor_forge_2d/docs/A7_TRANSFORM_VERIFICATION.md)
- [A7_VISUAL_KNOWLEDGE.md](../tools/visitor_forge_2d/docs/A7_VISUAL_KNOWLEDGE.md)
- [A7_VOLUMETRIC_V1.md](../tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md)
- [A7_VOLUME_ANIMATION.md](../tools/visitor_forge_2d/docs/A7_VOLUME_ANIMATION.md)
- [A7_VOLUME_IK.md](../tools/visitor_forge_2d/docs/A7_VOLUME_IK.md)
- [A7_VOLUME_MASKS.md](../tools/visitor_forge_2d/docs/A7_VOLUME_MASKS.md)
- [ACABAMENTO_RENDER_2D.md](../tools/visitor_forge_2d/docs/ACABAMENTO_RENDER_2D.md)
- [ANGICO_GOLDEN_V1.md](../tools/visitor_forge_2d/docs/ANGICO_GOLDEN_V1.md)
- [ARCHITECTURE.md](../tools/visitor_forge_2d/docs/ARCHITECTURE.md)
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

## tools/visitor_forge_2d/docs/architecture

- [README.md](../tools/visitor_forge_2d/docs/architecture/README.md)

## tools/visitor_forge_2d/docs/engine

- [README.md](../tools/visitor_forge_2d/docs/engine/README.md)

## tools/visitor_forge_2d/docs/history

- [ARCHITECTURE.md](../tools/visitor_forge_2d/docs/history/ARCHITECTURE.md)
- [README.md](../tools/visitor_forge_2d/docs/history/README.md)

## tools/visitor_forge_2d/docs/ik-review

- [README.md](../tools/visitor_forge_2d/docs/ik-review/README.md)
- [attack.png](../tools/visitor_forge_2d/docs/ik-review/attack.png)
- [equipment-metrics.json](../tools/visitor_forge_2d/docs/ik-review/equipment-metrics.json)
- [equipment-playwright.json](../tools/visitor_forge_2d/docs/ik-review/equipment-playwright.json)
- [gait-metrics.json](../tools/visitor_forge_2d/docs/ik-review/gait-metrics.json)
- [run.png](../tools/visitor_forge_2d/docs/ik-review/run.png)
- [shield.png](../tools/visitor_forge_2d/docs/ik-review/shield.png)
- [walk.png](../tools/visitor_forge_2d/docs/ik-review/walk.png)

## tools/visitor_forge_2d/docs/inference

- [A7_DATASET_ANATOMY_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_ANATOMY_INFERENCE.md)
- [A7_DATASET_CHARACTER_MODELS.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_CHARACTER_MODELS.md)
- [A7_DATASET_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_INFERENCE.md)
- [A7_DATASET_OBJECT_INFERENCE.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_OBJECT_INFERENCE.md)
- [A7_DATASET_OPERATOR.md](../tools/visitor_forge_2d/docs/inference/A7_DATASET_OPERATOR.md)
- [README.md](../tools/visitor_forge_2d/docs/inference/README.md)

## tools/visitor_forge_2d/docs/learning

- [A7_ARCH_COMPOSITION_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ARCH_COMPOSITION_TRAINING.md)
- [A7_FOUNDATION_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_FOUNDATION_GEOMETRY_TRAINING.md)
- [A7_ORGANIC_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_GEOMETRY_TRAINING.md)
- [A7_ORGANIC_SURFACE_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_SURFACE_TRAINING.md)
- [A7_ORGANIC_TRAINING_CAMPAIGN.md](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_TRAINING_CAMPAIGN.md)
- [A7_PRIMITIVE_GEOMETRY_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md)
- [A7_STAFF_EDIT_TRAINING.md](../tools/visitor_forge_2d/docs/learning/A7_STAFF_EDIT_TRAINING.md)
- [README.md](../tools/visitor_forge_2d/docs/learning/README.md)

## tools/visitor_forge_2d/docs/operations

- [README.md](../tools/visitor_forge_2d/docs/operations/README.md)

## tools/visitor_forge_2d/docs/quality

- [README.md](../tools/visitor_forge_2d/docs/quality/README.md)

## tools/visitor_forge_2d/docs/reference

- [README.md](../tools/visitor_forge_2d/docs/reference/README.md)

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

## tools/visitor_forge_2d/projects/terrania/references

- [README.md](../tools/visitor_forge_2d/projects/terrania/references/README.md)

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

## tools/visitor_forge_2d/projects/terrania/references/unified_asset_study

- [README.md](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/README.md)
- [catalog.tsv](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/catalog.tsv)
- [components.tsv](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/components.tsv)
- [reference_catalog.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/reference_catalog.py)
- [reference_components.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/reference_components.py)
- [test_reference_catalog.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/test_reference_catalog.py)
- [test_reference_components.py](../tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/test_reference_components.py)

## tools/visitor_forge_2d/projects/terrania/references/worldgame_2026

- [README.md](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/README.md)
- [archive_review.py](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/archive_review.py)
- [calibration.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/calibration.json)
- [catalog.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/catalog.json)
- [metadata.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/metadata.json)
- [procedural_baseline_v1.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/procedural_baseline_v1.json)
- [test_archive_review.py](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/test_archive_review.py)

## tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes

- [buildings-special.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/buildings-special.json)
- [characters-hero_01.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/characters-hero_01.json)
- [creatures-giants.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/creatures-giants.json)
- [nature-bushes.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-bushes.json)
- [nature-flowers.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-flowers.json)
- [nature-logs.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-logs.json)
- [nature-plants.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-plants.json)
- [nature-rocks.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-rocks.json)
- [nature-stumps.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-stumps.json)
- [nature-trees.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/nature-trees.json)
- [objects-decorations.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/objects-decorations.json)
- [objects-detected.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/objects-detected.json)
- [objects-fences.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/objects-fences.json)
- [objects-miscellaneous.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/objects-miscellaneous.json)
- [structures-fences.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/structures-fences.json)
- [terrain-bridge.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-bridge.json)
- [terrain-cracked.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-cracked.json)
- [terrain-crops.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-crops.json)
- [terrain-dirt.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-dirt.json)
- [terrain-grass.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-grass.json)
- [terrain-grass_detail.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-grass_detail.json)
- [terrain-path.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-path.json)
- [terrain-rocky.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-rocky.json)
- [terrain-ruins.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-ruins.json)
- [terrain-sand.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-sand.json)
- [terrain-sand_detail.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-sand_detail.json)
- [terrain-shore.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-shore.json)
- [terrain-transition.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-transition.json)
- [terrain-water.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/indexes/terrain-water.json)

## tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence

- [README.md](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/README.md)
- [fern.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/fern.json)
- [index.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/index.json)
- [rock-small.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/rock-small.json)
- [rock.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/rock.json)
- [stump.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/stump.json)
- [tree.json](../tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/pixel_evidence/tree.json)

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

- [A7_NATIVE_NEURAL_RUNBOOK.md](../tools/visitor_forge_2d/runtime/A7_NATIVE_NEURAL_RUNBOOK.md)
- [A7_PART_CLASSIFIER_RUNBOOK.md](../tools/visitor_forge_2d/runtime/A7_PART_CLASSIFIER_RUNBOOK.md)
- [COLAB_RUNBOOK.md](../tools/visitor_forge_2d/runtime/COLAB_RUNBOOK.md)
- [DRIVE_RUNBOOK.md](../tools/visitor_forge_2d/runtime/DRIVE_RUNBOOK.md)
- [Dockerfile](../tools/visitor_forge_2d/runtime/Dockerfile)
- [Dockerfile.dockerignore](../tools/visitor_forge_2d/runtime/Dockerfile.dockerignore)
- [NEURAL_RUNBOOK.md](../tools/visitor_forge_2d/runtime/NEURAL_RUNBOOK.md)
- [ORGANIC_CAMPAIGN_RUNBOOK.md](../tools/visitor_forge_2d/runtime/ORGANIC_CAMPAIGN_RUNBOOK.md)
- [README.md](../tools/visitor_forge_2d/runtime/README.md)
- [a7-runtime-intake.service](../tools/visitor_forge_2d/runtime/a7-runtime-intake.service)
- [a7-runtime-intake.timer](../tools/visitor_forge_2d/runtime/a7-runtime-intake.timer)
- [compose.drive.yaml](../tools/visitor_forge_2d/runtime/compose.drive.yaml)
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
- [canvas_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/canvas_geometry.py)
- [exporter.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/exporter.py)
- [region_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/region_geometry.py)
- [shape_recipe.py](../tools/visitor_forge_2d/src/visitor_forge_2d/core/shape_recipe.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/README.md)
- [animation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/animation.py)
- [arch_preview.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/arch_preview.py)
- [asset_graph.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/asset_graph.py)
- [asset_graph_adapters.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/asset_graph_adapters.py)
- [autonomous_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/autonomous_composition.py)
- [component_recovery.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/component_recovery.py)
- [composition_benchmark.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/composition_benchmark.py)
- [creature_diagnostic.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/creature_diagnostic.py)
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
- [organic_mass_2d.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_mass_2d.py)
- [organic_mass_attachments.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_mass_attachments.py)
- [organic_parameter_distribution.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_parameter_distribution.py)
- [organic_recipe_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_recipe_composition.py)
- [organic_render_validation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_render_validation.py)
- [organic_surface_application.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_surface_application.py)
- [organic_tree_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_tree_composition.py)
- [primitive_authoring.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_authoring.py)
- [primitive_optimization.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/primitive_optimization.py)
- [relation_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/relation_verifier.py)
- [semantic_attachments.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_attachments.py)
- [semantic_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_composition.py)
- [semantic_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_critique.py)
- [terrania_character_preflight.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/terrania_character_preflight.py)
- [transform_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/transform_verifier.py)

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
- [assembly_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/assembly_verifier.py)
- [orthographic_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/orthographic_geometry.py)
- [orthographic_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/orthographic_verifier.py)
- [semantic_assembly.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/semantic_assembly.py)
- [volume_branching.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_branching.py)
- [volume_curved_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_curved_geometry.py)
- [volume_design_form.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_design_form.py)
- [volume_faceted.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_faceted.py)
- [volume_game_scale.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_game_scale.py)
- [volume_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_geometry.py)
- [volume_nautical.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_nautical.py)
- [volume_organic.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_organic.py)
- [volume_polygon_geometry.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_polygon_geometry.py)
- [volume_timber.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_timber.py)
- [volume_types.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_types.py)
- [volume_validation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volume_validation.py)
- [volumetric.py](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/volumetric.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/inference

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/README.md)
- [dataset_anatomy_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_anatomy_inference.py)
- [dataset_bridge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_bridge.py)
- [dataset_character_models.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_character_models.py)
- [dataset_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_inference.py)
- [dataset_object_inference.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_object_inference.py)
- [dataset_operator.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_operator.py)
- [operator_mask_inspection.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/operator_mask_inspection.py)
- [dataset_planner.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_planner.py)
- [dataset_self_critique.py](../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_self_critique.py)

## tools/visitor_forge_2d/src/visitor_forge_2d/learning

- [README.md](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/README.md)
- [arch_composition_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/arch_composition_training.py)
- [correction_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/correction_learning.py)
- [foundation_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/foundation_geometry_training.py)
- [operator_experience_corpus.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_experience_corpus.py)
- [operator_refinement_memory.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_refinement_memory.py)
- [operator_decision_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_decision_training.py)
- [staff_edit_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/staff_edit_training.py)
- [operator_decision_evaluation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_decision_evaluation.py)
- [operator_vps_campaign.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_vps_campaign.py)
- [material_learning.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/material_learning.py)
- [organic_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_geometry_training.py)
- [organic_surface_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_surface_training.py)
- [organic_training_campaign.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_training_campaign.py)
- [primitive_geometry_training.py](../tools/visitor_forge_2d/src/visitor_forge_2d/learning/primitive_geometry_training.py)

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
- [anatomical_contours.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/anatomical_contours.py)
- [articulation_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/articulation_verifier.py)
- [contour_verifier.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/contour_verifier.py)
- [planar_articulation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/planar_articulation.py)
- [volume_abyssal_rig.py](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/volume_abyssal_rig.py)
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
- [drive_observations.sql](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/drive_observations.sql)
- [knowledge_import.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_import.py)
- [knowledge_services.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_services.py)
- [knowledge_services.sql](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_services.sql)
- [native_visual_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/native_visual_review.py)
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
- [semantic_parts.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/semantic_parts.py)
- [source_part_detector.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/source_part_detector.py)
- [source_semantic_parts.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/source_semantic_parts.py)
- [visual_observation.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/visual_observation.py)
- [visual_observation_v2.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/visual_observation_v2.py)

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
- [test_arch_composition_training.py](../tools/visitor_forge_2d/tests/test_arch_composition_training.py)
- [test_articulation_verifier.py](../tools/visitor_forge_2d/tests/test_articulation_verifier.py)
- [test_assembly_verifier.py](../tools/visitor_forge_2d/tests/test_assembly_verifier.py)
- [test_asset_graph.py](../tools/visitor_forge_2d/tests/test_asset_graph.py)
- [test_asset_graph_adapters.py](../tools/visitor_forge_2d/tests/test_asset_graph_adapters.py)
- [test_autonomous_composition.py](../tools/visitor_forge_2d/tests/test_autonomous_composition.py)
- [test_ci_selection.py](../tools/visitor_forge_2d/tests/test_ci_selection.py)
- [test_component_recovery.py](../tools/visitor_forge_2d/tests/test_component_recovery.py)
- [test_composition_benchmark.py](../tools/visitor_forge_2d/tests/test_composition_benchmark.py)
- [test_contour_verifier.py](../tools/visitor_forge_2d/tests/test_contour_verifier.py)
- [test_coral_blockout.py](../tools/visitor_forge_2d/tests/test_coral_blockout.py)
- [test_correction_learning.py](../tools/visitor_forge_2d/tests/test_correction_learning.py)
- [test_dataset_anatomy_inference.py](../tools/visitor_forge_2d/tests/test_dataset_anatomy_inference.py)
- [test_dataset_bridge.py](../tools/visitor_forge_2d/tests/test_dataset_bridge.py)
- [test_dataset_character_animation.py](../tools/visitor_forge_2d/tests/test_dataset_character_animation.py)
- [test_dataset_character_appearance.py](../tools/visitor_forge_2d/tests/test_dataset_character_appearance.py)
- [test_dataset_character_benchmark.py](../tools/visitor_forge_2d/tests/test_dataset_character_benchmark.py)
- [test_dataset_character_models.py](../tools/visitor_forge_2d/tests/test_dataset_character_models.py)
- [test_dataset_character_motion_review.py](../tools/visitor_forge_2d/tests/test_dataset_character_motion_review.py)
- [test_dataset_character_pilot.py](../tools/visitor_forge_2d/tests/test_dataset_character_pilot.py)
- [test_dataset_character_qualification.py](../tools/visitor_forge_2d/tests/test_dataset_character_qualification.py)
- [test_dataset_character_refinement.py](../tools/visitor_forge_2d/tests/test_dataset_character_refinement.py)
- [test_dataset_character_rig.py](../tools/visitor_forge_2d/tests/test_dataset_character_rig.py)
- [test_dataset_character_views.py](../tools/visitor_forge_2d/tests/test_dataset_character_views.py)
- [test_dataset_character_visual_review.py](../tools/visitor_forge_2d/tests/test_dataset_character_visual_review.py)
- [test_dataset_directional_depth.py](../tools/visitor_forge_2d/tests/test_dataset_directional_depth.py)
- [test_dataset_directional_detail.py](../tools/visitor_forge_2d/tests/test_dataset_directional_detail.py)
- [test_dataset_directional_finish.py](../tools/visitor_forge_2d/tests/test_dataset_directional_finish.py)
- [test_dataset_directional_review.py](../tools/visitor_forge_2d/tests/test_dataset_directional_review.py)
- [test_dataset_directional_source.py](../tools/visitor_forge_2d/tests/test_dataset_directional_source.py)
- [test_dataset_inference.py](../tools/visitor_forge_2d/tests/test_dataset_inference.py)
- [test_dataset_object_inference.py](../tools/visitor_forge_2d/tests/test_dataset_object_inference.py)
- [test_dataset_operator.py](../tools/visitor_forge_2d/tests/test_dataset_operator.py)
- [test_operator_mask_inspection.py](../tools/visitor_forge_2d/tests/test_operator_mask_inspection.py)
- [test_dataset_planner.py](../tools/visitor_forge_2d/tests/test_dataset_planner.py)
- [test_dataset_self_critique.py](../tools/visitor_forge_2d/tests/test_dataset_self_critique.py)
- [test_effect_area_spells.py](../tools/visitor_forge_2d/tests/test_effect_area_spells.py)
- [test_effect_canvas_detail_contract.py](../tools/visitor_forge_2d/tests/test_effect_canvas_detail_contract.py)
- [test_effect_projectiles.py](../tools/visitor_forge_2d/tests/test_effect_projectiles.py)
- [test_effect_sword_trails.py](../tools/visitor_forge_2d/tests/test_effect_sword_trails.py)
- [test_experimental_composition.py](../tools/visitor_forge_2d/tests/test_experimental_composition.py)
- [test_faceted_geometry.py](../tools/visitor_forge_2d/tests/test_faceted_geometry.py)
- [test_foundation_geometry_training.py](../tools/visitor_forge_2d/tests/test_foundation_geometry_training.py)
- [test_operator_experience_corpus.py](../tools/visitor_forge_2d/tests/test_operator_experience_corpus.py)
- [test_operator_decision_training.py](../tools/visitor_forge_2d/tests/test_operator_decision_training.py)
- [test_staff_edit_training.py](../tools/visitor_forge_2d/tests/test_staff_edit_training.py)
- [test_operator_decision_evaluation.py](../tools/visitor_forge_2d/tests/test_operator_decision_evaluation.py)
- [test_operator_vps_campaign.py](../tools/visitor_forge_2d/tests/test_operator_vps_campaign.py)
- [test_knight_ik_pilot.py](../tools/visitor_forge_2d/tests/test_knight_ik_pilot.py)
- [test_knowledge_component_review.py](../tools/visitor_forge_2d/tests/test_knowledge_component_review.py)
- [test_knowledge_composition.py](../tools/visitor_forge_2d/tests/test_knowledge_composition.py)
- [test_knowledge_correction.py](../tools/visitor_forge_2d/tests/test_knowledge_correction.py)
- [test_knowledge_import.py](../tools/visitor_forge_2d/tests/test_knowledge_import.py)
- [test_knowledge_services.py](../tools/visitor_forge_2d/tests/test_knowledge_services.py)
- [test_material_learning.py](../tools/visitor_forge_2d/tests/test_material_learning.py)
- [test_native_visual_review.py](../tools/visitor_forge_2d/tests/test_native_visual_review.py)
- [test_nautical_blockout.py](../tools/visitor_forge_2d/tests/test_nautical_blockout.py)
- [test_organic_blockout.py](../tools/visitor_forge_2d/tests/test_organic_blockout.py)
- [test_organic_expanded_profiles.py](../tools/visitor_forge_2d/tests/test_organic_expanded_profiles.py)
- [test_organic_geometry_training.py](../tools/visitor_forge_2d/tests/test_organic_geometry_training.py)
- [test_organic_mass_2d.py](../tools/visitor_forge_2d/tests/test_organic_mass_2d.py)
- [test_organic_mass_attachments.py](../tools/visitor_forge_2d/tests/test_organic_mass_attachments.py)
- [test_organic_parameter_distribution.py](../tools/visitor_forge_2d/tests/test_organic_parameter_distribution.py)
- [test_organic_recipe_composition.py](../tools/visitor_forge_2d/tests/test_organic_recipe_composition.py)
- [test_organic_render_validation.py](../tools/visitor_forge_2d/tests/test_organic_render_validation.py)
- [test_organic_surface_application.py](../tools/visitor_forge_2d/tests/test_organic_surface_application.py)
- [test_organic_surface_training.py](../tools/visitor_forge_2d/tests/test_organic_surface_training.py)
- [test_organic_training_campaign.py](../tools/visitor_forge_2d/tests/test_organic_training_campaign.py)
- [test_organic_tree_composition.py](../tools/visitor_forge_2d/tests/test_organic_tree_composition.py)
- [test_orthographic_verifier.py](../tools/visitor_forge_2d/tests/test_orthographic_verifier.py)
- [test_primitive_authoring.py](../tools/visitor_forge_2d/tests/test_primitive_authoring.py)
- [test_primitive_geometry_training.py](../tools/visitor_forge_2d/tests/test_primitive_geometry_training.py)
- [test_primitive_optimization.py](../tools/visitor_forge_2d/tests/test_primitive_optimization.py)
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
- [test_relation_verifier.py](../tools/visitor_forge_2d/tests/test_relation_verifier.py)
- [test_repository_layout.py](../tools/visitor_forge_2d/tests/test_repository_layout.py)
- [test_semantic_composition.py](../tools/visitor_forge_2d/tests/test_semantic_composition.py)
- [test_semantic_knowledge.py](../tools/visitor_forge_2d/tests/test_semantic_knowledge.py)
- [test_semantic_parts.py](../tools/visitor_forge_2d/tests/test_semantic_parts.py)
- [test_shape_recipe.py](../tools/visitor_forge_2d/tests/test_shape_recipe.py)
- [test_source_layer_scope.py](../tools/visitor_forge_2d/tests/test_source_layer_scope.py)
- [test_source_part_detector.py](../tools/visitor_forge_2d/tests/test_source_part_detector.py)
- [test_source_semantic_parts.py](../tools/visitor_forge_2d/tests/test_source_semantic_parts.py)
- [test_stone_surface.py](../tools/visitor_forge_2d/tests/test_stone_surface.py)
- [test_terrania_character_preflight.py](../tools/visitor_forge_2d/tests/test_terrania_character_preflight.py)
- [test_timber_blockout.py](../tools/visitor_forge_2d/tests/test_timber_blockout.py)
- [test_transform_verifier.py](../tools/visitor_forge_2d/tests/test_transform_verifier.py)
- [test_visual_observation_v2.py](../tools/visitor_forge_2d/tests/test_visual_observation_v2.py)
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

## tools/a7_execution_environment

- [Dockerfile](../tools/a7_execution_environment/Dockerfile)
- [HANDOFF.md](../tools/a7_execution_environment/HANDOFF.md)
- [PROVENANCE.json](../tools/a7_execution_environment/PROVENANCE.json)
- [README.md](../tools/a7_execution_environment/README.md)
- [dev-toolbox/python-requirements.in](../tools/a7_execution_environment/dev-toolbox/python-requirements.in)
- [dev-toolbox/smoke.sh](../tools/a7_execution_environment/dev-toolbox/smoke.sh)
- [solaris/package.json](../tools/a7_execution_environment/solaris/package.json)
- [solaris/src/core/task-runner.js](../tools/a7_execution_environment/solaris/src/core/task-runner.js)
- [solaris/src/utils/errors.js](../tools/a7_execution_environment/solaris/src/utils/errors.js)
- [solaris/src/utils/logger.js](../tools/a7_execution_environment/solaris/src/utils/logger.js)
- [solaris/test/task-runner.test.js](../tools/a7_execution_environment/solaris/test/task-runner.test.js)

- [probe.py](../tools/a7_execution_environment/probe.py)
- [test_probe.py](../tools/a7_execution_environment/test_probe.py)

- [workspace.py](../tools/a7_execution_environment/workspace.py)
- [test_workspace.py](../tools/a7_execution_environment/test_workspace.py)

- [adapters.py](../tools/a7_execution_environment/adapters.py)
- [test_adapters.py](../tools/a7_execution_environment/test_adapters.py)

- [supervisor.py](../tools/a7_execution_environment/supervisor.py)
- [test_supervisor.py](../tools/a7_execution_environment/test_supervisor.py)

- [attempts.py](../tools/a7_execution_environment/attempts.py)
- [test_attempts.py](../tools/a7_execution_environment/test_attempts.py)

- [REVIEW.md](../tools/a7_execution_environment/REVIEW.md)
- [test_integration.py](../tools/a7_execution_environment/test_integration.py)

- [diagnostics.py](../tools/a7_execution_environment/diagnostics.py)
- [test_diagnostic_receipts.py](../tools/a7_execution_environment/test_diagnostic_receipts.py)
- [test_diagnostics.py](../tools/a7_execution_environment/test_diagnostics.py)

## tools/a7_operator_engine

- [EVOLUTION.md](../tools/a7_operator_engine/EVOLUTION.md)
- [README.md](../tools/a7_operator_engine/README.md)
- [__main__.py](../tools/a7_operator_engine/__main__.py)
- [comparison.py](../tools/a7_operator_engine/comparison.py)
- [diagnostic_query.py](../tools/a7_operator_engine/diagnostic_query.py)
- [engine.py](../tools/a7_operator_engine/engine.py)
- [evidence.py](../tools/a7_operator_engine/evidence.py)
- [journal.py](../tools/a7_operator_engine/journal.py)
- [memory.py](../tools/a7_operator_engine/memory.py)
- [npc_bridge.py](../tools/a7_operator_engine/npc_bridge.py)
- [npc_context.py](../tools/a7_operator_engine/npc_context.py)
- [npc_dataset.py](../tools/a7_operator_engine/npc_dataset.py)
- [npc_intents.py](../tools/a7_operator_engine/npc_intents.py)
- [fault_lab.py](../tools/a7_operator_engine/fault_lab.py)
- [npc_lab.py](../tools/a7_operator_engine/npc_lab.py)
- [npc_learning.py](../tools/a7_operator_engine/npc_learning.py)
- [npc_operator.py](../tools/a7_operator_engine/npc_operator.py)
- [npc_pins.json](../tools/a7_operator_engine/npc_pins.json)
- [npc_session.py](../tools/a7_operator_engine/npc_session.py)
- [patch_batch.py](../tools/a7_operator_engine/patch_batch.py)
- [proposals.py](../tools/a7_operator_engine/proposals.py)
- [protocol.py](../tools/a7_operator_engine/protocol.py)
- [repair_evaluation.py](../tools/a7_operator_engine/repair_evaluation.py)
- [repair_memory.py](../tools/a7_operator_engine/repair_memory.py)
- [repair_recall.py](../tools/a7_operator_engine/repair_recall.py)
- [repair_tree.py](../tools/a7_operator_engine/repair_tree.py)
- [repair_workspace.py](../tools/a7_operator_engine/repair_workspace.py)
- [snapshot.py](../tools/a7_operator_engine/snapshot.py)
- [supervised_patch.py](../tools/a7_operator_engine/supervised_patch.py)
- [tests/fixture.py](../tools/a7_operator_engine/tests/fixture.py)
- [tests/pilot.json](../tools/a7_operator_engine/tests/pilot.json)
- [tests/test_comparison.py](../tools/a7_operator_engine/tests/test_comparison.py)
- [tests/test_diagnostic_query.py](../tools/a7_operator_engine/tests/test_diagnostic_query.py)
- [tests/test_engine.py](../tools/a7_operator_engine/tests/test_engine.py)
- [tests/test_fixture_binding.py](../tools/a7_operator_engine/tests/test_fixture_binding.py)
- [tests/test_npc_bridge.py](../tools/a7_operator_engine/tests/test_npc_bridge.py)
- [tests/test_npc_context.py](../tools/a7_operator_engine/tests/test_npc_context.py)
- [tests/test_npc_dataset.py](../tools/a7_operator_engine/tests/test_npc_dataset.py)
- [tests/test_fault_lab.py](../tools/a7_operator_engine/tests/test_fault_lab.py)
- [tests/test_npc_lab.py](../tools/a7_operator_engine/tests/test_npc_lab.py)
- [tests/test_npc_learning.py](../tools/a7_operator_engine/tests/test_npc_learning.py)
- [tests/test_npc_operator.py](../tools/a7_operator_engine/tests/test_npc_operator.py)
- [tests/test_npc_session.py](../tools/a7_operator_engine/tests/test_npc_session.py)
- [tests/test_patch_batch.py](../tools/a7_operator_engine/tests/test_patch_batch.py)
- [tests/test_proposals.py](../tools/a7_operator_engine/tests/test_proposals.py)
- [tests/test_repair_memory.py](../tools/a7_operator_engine/tests/test_repair_memory.py)
- [tests/test_repair_recall.py](../tools/a7_operator_engine/tests/test_repair_recall.py)
- [tests/test_repair_tree.py](../tools/a7_operator_engine/tests/test_repair_tree.py)
- [tests/test_repair_workspace.py](../tools/a7_operator_engine/tests/test_repair_workspace.py)
- [tests/test_supervised_patch.py](../tools/a7_operator_engine/tests/test_supervised_patch.py)

## tools/a7_code_learning

- [a7_code_learning/README.md](../tools/a7_code_learning/README.md)
- [a7_code_learning/RESULTS.md](../tools/a7_code_learning/RESULTS.md)
- [a7_code_learning/__main__.py](../tools/a7_code_learning/__main__.py)
- [a7_code_learning/advice.py](../tools/a7_code_learning/advice.py)
- [a7_code_learning/benchmark.py](../tools/a7_code_learning/benchmark.py)
- [a7_code_learning/campaign.py](../tools/a7_code_learning/campaign.py)
- [a7_code_learning/compiler_gate.py](../tools/a7_code_learning/compiler_gate.py)
- [a7_code_learning/corpus.py](../tools/a7_code_learning/corpus.py)
- [a7_code_learning/cpu_engine.py](../tools/a7_code_learning/cpu_engine.py)
- [a7_code_learning/dataset_advanced.py](../tools/a7_code_learning/dataset_advanced.py)
- [a7_code_learning/dataset_chains.py](../tools/a7_code_learning/dataset_chains.py)
- [a7_code_learning/dataset_families.py](../tools/a7_code_learning/dataset_families.py)
- [a7_code_learning/dataset_forge.py](../tools/a7_code_learning/dataset_forge.py)
- [a7_code_learning/dataset_projects.py](../tools/a7_code_learning/dataset_projects.py)
- [a7_code_learning/evidence/benchmark.json](../tools/a7_code_learning/evidence/benchmark.json)
- [a7_code_learning/evidence/compiler-gate.json](../tools/a7_code_learning/evidence/compiler-gate.json)
- [a7_code_learning/evidence/pilots.json](../tools/a7_code_learning/evidence/pilots.json)
- [a7_code_learning/experience.py](../tools/a7_code_learning/experience.py)
- [a7_code_learning/file_localizer.py](../tools/a7_code_learning/file_localizer.py)
- [a7_code_learning/languages.py](../tools/a7_code_learning/languages.py)
- [a7_code_learning/network.py](../tools/a7_code_learning/network.py)
- [a7_code_learning/pilot.py](../tools/a7_code_learning/pilot.py)
- [a7_code_learning/project_checks.py](../tools/a7_code_learning/project_checks.py)
- [a7_code_learning/structure.cjs](../tools/a7_code_learning/structure.cjs)
- [a7_code_learning/tests/test_advanced_families.py](../tools/a7_code_learning/tests/test_advanced_families.py)
- [a7_code_learning/tests/test_candidates.py](../tools/a7_code_learning/tests/test_candidates.py)
- [a7_code_learning/tests/test_chain_profile.py](../tools/a7_code_learning/tests/test_chain_profile.py)
- [a7_code_learning/tests/test_cpu_backend.py](../tools/a7_code_learning/tests/test_cpu_backend.py)
- [a7_code_learning/tests/test_cpu_engine.py](../tools/a7_code_learning/tests/test_cpu_engine.py)
- [a7_code_learning/tests/test_dataset_chains.py](../tools/a7_code_learning/tests/test_dataset_chains.py)
- [a7_code_learning/tests/test_dataset_families.py](../tools/a7_code_learning/tests/test_dataset_families.py)
- [a7_code_learning/tests/test_dataset_forge.py](../tools/a7_code_learning/tests/test_dataset_forge.py)
- [a7_code_learning/tests/test_dataset_projects.py](../tools/a7_code_learning/tests/test_dataset_projects.py)
- [a7_code_learning/tests/test_experience.py](../tools/a7_code_learning/tests/test_experience.py)
- [a7_code_learning/tests/test_file_localizer.py](../tools/a7_code_learning/tests/test_file_localizer.py)
- [a7_code_learning/tests/test_learning.py](../tools/a7_code_learning/tests/test_learning.py)
- [a7_code_learning/tests/test_project_profile.py](../tools/a7_code_learning/tests/test_project_profile.py)
- [a7_code_learning/validation.py](../tools/a7_code_learning/validation.py)

- [a7_code_learning/dataset_angular.py](../tools/a7_code_learning/dataset_angular.py)
- [a7_code_learning/dataset_flask_jinja.py](../tools/a7_code_learning/dataset_flask_jinja.py)
- [a7_code_learning/dataset_node_rest.py](../tools/a7_code_learning/dataset_node_rest.py)
- [a7_code_learning/framework_checks.py](../tools/a7_code_learning/framework_checks.py)
- [a7_code_learning/framework_image/Dockerfile](../tools/a7_code_learning/framework_image/Dockerfile)
- [a7_code_learning/framework_image/package-lock.json](../tools/a7_code_learning/framework_image/package-lock.json)
- [a7_code_learning/framework_image/package.json](../tools/a7_code_learning/framework_image/package.json)
- [a7_code_learning/framework_image/requirements.txt](../tools/a7_code_learning/framework_image/requirements.txt)
- [a7_code_learning/tests/test_framework_angular.py](../tools/a7_code_learning/tests/test_framework_angular.py)
- [a7_code_learning/tests/test_framework_forge.py](../tools/a7_code_learning/tests/test_framework_forge.py)
- [a7_code_learning/tests/test_framework_node.py](../tools/a7_code_learning/tests/test_framework_node.py)
- [a7_code_learning/tests/test_framework_python.py](../tools/a7_code_learning/tests/test_framework_python.py)

- [a7_code_learning/curriculum_web_navigation.py](../tools/a7_code_learning/curriculum_web_navigation.py)
- [a7_code_learning/curriculum_cryptography.py](../tools/a7_code_learning/curriculum_cryptography.py)
- [a7_code_learning/operational_eval.py](../tools/a7_code_learning/operational_eval.py)
- [a7_code_learning/tests/test_curriculum_cryptography.py](../tools/a7_code_learning/tests/test_curriculum_cryptography.py)
- [a7_code_learning/tests/test_curriculum_operational.py](../tools/a7_code_learning/tests/test_curriculum_operational.py)
- [a7_code_learning/tests/test_curriculum_web_navigation.py](../tools/a7_code_learning/tests/test_curriculum_web_navigation.py)

- [a7_code_learning/dataset_project5.py](../tools/a7_code_learning/dataset_project5.py)

- [a7_code_learning/project5_rehearsal.py](../tools/a7_code_learning/project5_rehearsal.py)

- [a7_code_learning/tests/test_project5.py](../tools/a7_code_learning/tests/test_project5.py)

## tools/a7_operator_engine · análise de alternativas

- [a7_operator_engine/alternatives.py](../tools/a7_operator_engine/alternatives.py)

## tools/a7_advanced_112

- [README.md](../tools/a7_advanced_112/README.md)
- [preparar.sh](../tools/a7_advanced_112/preparar.sh)
- [panel.py](../tools/a7_advanced_112/panel.py)
- [preflight.py](../tools/a7_advanced_112/preflight.py)
- [test_panel.py](../tools/a7_advanced_112/test_panel.py)
- [validate.py](../tools/a7_advanced_112/validate.py)
- [test_validate.py](../tools/a7_advanced_112/test_validate.py)

- `tools/a7_code_learning/dataset_javascript.py` — famílias JavaScript sintéticas e oráculos sem execução; usar perfil `javascript`.
- `tools/a7_code_learning/tests/test_dataset_javascript.py` — smoke com Node real, splits, mutações e exportação.
- `.github/workflows/a7-javascript-dataset-smoke.yml` — validação de PR sem VPS ou treinamento.

- `tools/a7_code_learning/dataset_c.py` — gerador sintético C17 e oráculos próprios, perfil `c`.
- `tools/a7_code_learning/dataset_cpp.py` — gerador C++17 com seis famílias e testes de comportamento.
- `tools/a7_code_learning/dataset_multilang.py` — geradores Rust, Go e Java com referências comuns.
- `tools/a7_code_learning/dataset_extra.py` — geradores C#, PHP, Ruby e SQLite.
- `tools/a7_code_learning/dataset_pascal.py` — Pascal e Object Pascal, seis famílias, oráculos e perfil `pascal`.
- `tools/a7_code_learning/tests/test_dataset_pascal.py` — regressão FPC real, capacidade e manifesto.
- `tools/a7_code_learning/tests/test_dataset_multilang.py` — testes de compilação, comportamento e exportação dos três perfis.
- `tools/a7_code_learning/tests/test_dataset_cpp.py` — regressão com G++ e GCC.
- `tools/a7_code_learning/tests/test_dataset_c.py` — regressão GCC real, separação dos splits, hashes e exportação.
- `.github/workflows/a7-c-dataset-smoke.yml` — teste GCC em GitHub Actions sem VPS ou treinamento.

- `tools/a7_code_learning/dataset_shell.py` — perfis geradores de Bash e PowerShell.
- `tools/a7_code_learning/tests/test_dataset_shell.py` — regressão de sintaxe, comportamento e exportação.

- `tools/a7_code_learning/dataset_lua.py` — gerador Lua 5.4 com closures, tabelas, strings, metatables, laços e oráculos.
- `tools/a7_code_learning/tests/test_dataset_lua.py` — capacidade, isolamento, diagnóstico, comportamento e exportação do perfil Lua.

- `tools/a7_code_learning/dataset_web.py` — perfis HTML e CSS, mutações e oráculos JSON por família.
- `tools/a7_code_learning/web_checks.py` — validação restrita de estrutura, semântica HTML via lxml e CSSOM/layout via Chromium.
- `tools/a7_code_learning/tests/test_dataset_web.py` — capacidade, escopo, semântica, layout e exportação.

- `tools/a7_code_learning/dataset_native.py` — perfis Swift e Assembly GNU x86-64, famílias, mutações e oráculos.
- `tools/a7_code_learning/tests/test_dataset_native.py` — capacidade, compilação/montagem, comportamento e exportação.


- `tools/a7_code_learning/tensor.py` — tensores NumPy CPU e diferenciação automática reversa.
- `tools/a7_code_learning/tensor_losses.py` — perdas diferenciáveis Cross-Entropy e MSE.
- `tools/a7_code_learning/tests/test_tensor.py` — diferenças finitas, estabilidade, contratos e autograd.


- `tools/a7_code_learning/tensor_layers.py` — parâmetros, inicialização, Dense, ativações e Sequential.
- `tools/a7_code_learning/tensor_optimizers.py` — SGD, Adam, clipping global e estado serializável.
- `tools/a7_code_learning/tests/test_tensor_layers.py` — gradientes de camadas, snapshots e inferência.
- `tools/a7_code_learning/tests/test_tensor_optimizers.py` — atualizações independentes, clipping, falhas e retomada.
- `tools/a7_code_learning/tensor_training.py` — lotes determinísticos e checkpoint conjunto do motor NumPy.
- `tools/a7_code_learning/tests/test_tensor_training.py` — interrupção, retomada exata, limites e integridade.
- `tools/a7_code_learning/forge_training.py` — ingestão de lotes Forge fixados, classificação/diagnóstico/ferramenta e checkpoints.
- `tools/a7_code_learning/tests/test_forge_training.py` — 20 linguagens, integridade, seleção, CLI e retomada.
- `tools/a7_code_learning/tokenizer.py` — tokenizador UTF-8 reversível, janelas next-token e padding.
- `tools/a7_code_learning/tensor_sequence.py` — operações sequenciais diferenciáveis, embeddings e atenção causal multi-head.
- `tools/a7_code_learning/tests/test_tensor_sequence.py` — round-trip em 20 linguagens, gradientes, causalidade, padding, limites e atualização sintética.
- `tools/a7_code_learning/transformer.py` — Transformer decoder-only CPU, LayerNorm, MLP, blocos residuais, logits next-token e orçamento configurável.
- `tools/a7_code_learning/tests/test_transformer.py` — validação numérica, causalidade, padding, limites, estado e smoke de otimização sintética.
- `tools/a7_code_learning/forge_lm_training.py` — treino next-token opt-in em lotes Forge aprovados, índice SQLite, métricas e checkpoints retomáveis.
- `tools/a7_code_learning/tests/test_forge_lm_training.py` — fixtures das 20 linguagens, seleção clean, permutação, retomada, limites e CLI.
- `tools/a7_code_learning/forge_lm_inference.py` — carregamento de checkpoints com pin, amostragem causal, máscara UTF-8, CLI de continuação e diálogo experimental.
- `tools/a7_code_learning/tests/test_forge_lm_inference.py` — distribuição, UTF-8, orçamento, histórico e carregamento de checkpoint sintético.
- `tools/a7_code_learning/curriculum.py` — corpus pt-BR didático separado, fórmulas exatas, famílias/splits, manifesto pinado e gate de revisão humana.
- `tools/a7_code_learning/curriculum_knowledge.py` — lições originais introdutórias de português, Git, GitHub, Windows e ferramentas.
- `tools/a7_code_learning/instruction_data.py` — janelas causais de diálogo e perda supervisionada somente em respostas.
- `tools/a7_code_learning/tests/test_curriculum.py` — capacidade, oráculos, cobertura, integridade, revisão e máscara de respostas.
- `tools/a7_code_learning/curriculum_math_advanced.py` — 32 habilidades exatas de álgebra, funções, matrizes, vetores e coordenadas 2D.
- `tools/a7_code_learning/tests/test_curriculum_advanced.py` — oráculos independentes, convenções de coordenadas, perfis e janelas supervisionadas.
- `tools/a7_code_learning/curriculum_math_applied.py` — 32 habilidades de probabilidade, estatística, cálculo, física, geometria computacional e animação.
- `tools/a7_code_learning/tests/test_curriculum_applied.py` — oráculos independentes, fronteiras geométricas, Bézier, perfis e máscaras de resposta.
- `tools/a7_code_learning/curriculum_computing.py` — exercícios offline verificáveis de sistemas, Git, Docker, IPv4, SQLite e algoritmos.
- `tools/a7_code_learning/curriculum_computing_knowledge.py` — lições originais e diálogos curados de informática operacional.
- `tools/a7_code_learning/tests/test_curriculum_computing.py` — oráculos independentes, Git/SQLite isolados, perfis, revisão e máscaras de resposta.

- `tools/a7_code_learning/instruction_training.py` — instruction tuning pt-BR opt-in, índice de currículos aprovados, balanceamento por matéria, transferência de pesos Forge, retomada e avaliação reservada.
- `tools/a7_code_learning/tests/test_instruction_training.py` — 24 matérias, revisão, máscara, permutação, retomada, transferência e CLI em fixtures sintéticas.

- `tools/a7_code_learning/benchmark_questions.py` — 68 canários públicos originais, 24 matérias e 20 linguagens, separados do currículo.
- `tools/a7_code_learning/multidisciplinary_eval.py` — diagnóstico comparativo de checkpoints pinados, respostas exatas, perda de código reservado, alertas e relatório imutável.
- `tools/a7_code_learning/tests/test_multidisciplinary_eval.py` — cobertura, pontuação, retenção, identidade do índice, comparação e CLI com fixtures.

- `tools/a7_code_learning/learning_health.py` — telemetria de gradientes e clipping em memória constante.
- `tools/a7_code_learning/learning_probe.py` — ensaio sintético de absorção, seleção de LR e avaliação autoregressiva separada.
- `tools/a7_code_learning/training_readiness.py` — preflight de runtime, espaço, lotes pinados, checkpoint e forward sem update.
- `tools/a7_code_learning/tests/test_learning_readiness.py` — regressão do ensaio, readiness, gates e transferência.
- `tools/a7_code_learning/model_growth.py` — expansão de blocos e neurônios internos com migração do Adam e verificação de logits.
- `tools/a7_code_learning/tests/test_model_growth.py` — retenção inicial, novos gradientes, retomada Forge e conversacional, limites e integridade.
- `tools/a7_code_learning/family_validation.py` — seleção determinística de janelas e cobertura por família.
- `tools/a7_code_learning/validation_control.py` — controle da taxa de aprendizado, parada e seleção de checkpoint por validação.
- `tools/a7_code_learning/tests/test_validation_control.py` — testes de cobertura, telemetria e decisões simuladas sem treino.
- `tools/a7_code_learning/million_training.py` — ampliação direta para cerca de 2 milhões de parâmetros e continuação da campanha original em CPU.
- `tools/a7_code_learning/tests/test_million_training.py` — perfil completo, preservação das previsões e atualização dos novos pesos.

## Automação de pilotos Code Learning

- [tools/a7_code_learning/automation/worker.py](../tools/a7_code_learning/automation/worker.py)
- [tools/a7_code_learning/automation/test_worker.py](../tools/a7_code_learning/automation/test_worker.py)
- [tools/a7_code_learning/automation/a7-training.service](../tools/a7_code_learning/automation/a7-training.service)
- [tools/a7_code_learning/automation/README.md](../tools/a7_code_learning/automation/README.md)
- [.github/workflows/a7-persistent-pilot-smoke.yml](../.github/workflows/a7-persistent-pilot-smoke.yml)

## Lote diverso v1

- [tools/a7_code_learning/diversidade/README.md](../tools/a7_code_learning/diversidade/README.md)
- [tools/a7_code_learning/diversidade/gerar.py](../tools/a7_code_learning/diversidade/gerar.py)
- [tools/a7_code_learning/diversidade/auditar.py](../tools/a7_code_learning/diversidade/auditar.py)
- [tools/a7_code_learning/diversidade/test_lote.py](../tools/a7_code_learning/diversidade/test_lote.py)
- [tools/a7_code_learning/diversidade/conversas.txt](../tools/a7_code_learning/diversidade/conversas.txt)
- [tools/a7_code_learning/diversidade/matematica.txt](../tools/a7_code_learning/diversidade/matematica.txt)
- [tools/a7_code_learning/diversidade/autoria.txt](../tools/a7_code_learning/diversidade/autoria.txt)
- [tools/a7_code_learning/diversidade/requisitos.txt](../tools/a7_code_learning/diversidade/requisitos.txt)

## Expansão A7 1B

- [tools/a7_code_learning/billion.py](../tools/a7_code_learning/billion.py)
- [tools/a7_code_learning/tests/test_billion.py](../tools/a7_code_learning/tests/test_billion.py)

## Expansão A7 25M

- [tools/a7_code_learning/twenty_five_million.py](../tools/a7_code_learning/twenty_five_million.py)
- [tools/a7_code_learning/tests/test_twenty_five_million.py](../tools/a7_code_learning/tests/test_twenty_five_million.py)

## docs/pesquisa-softdown

- [01-pesquisas.md](pesquisa-softdown/01-pesquisas.md)
- [02-repositorios.md](pesquisa-softdown/02-repositorios.md)
- [03-transferencia.md](pesquisa-softdown/03-transferencia.md)
- [04-operador.md](pesquisa-softdown/04-operador.md)
- [05-terranium.md](pesquisa-softdown/05-terranium.md)
- [06-sessoes.md](pesquisa-softdown/06-sessoes.md)
- [07-animacoes.md](pesquisa-softdown/07-animacoes.md)
- [08-migracao.md](pesquisa-softdown/08-migracao.md)
- [09-historico-2d2.csv](pesquisa-softdown/09-historico-2d2.csv)
- [10-terranium-online.md](pesquisa-softdown/10-terranium-online.md)
- [11-antes-de-agosto.md](pesquisa-softdown/11-antes-de-agosto.md)
- [12-revisoes-ate-julho.csv](pesquisa-softdown/12-revisoes-ate-julho.csv)
- [13-ch-blender.md](pesquisa-softdown/13-ch-blender.md)
- [14-asset-forge.md](pesquisa-softdown/14-asset-forge.md)
- [15-oficinas.md](pesquisa-softdown/15-oficinas.md)
- [16-modulos.csv](pesquisa-softdown/16-modulos.csv)
- [A7-PESQUISA-SOFTDOWN.md](pesquisa-softdown/A7-PESQUISA-SOFTDOWN.md)
- [README.md](pesquisa-softdown/README.md)
- [17-comparacao-openai-2026.md](pesquisa-softdown/17-comparacao-openai-2026.md)
- [18-acesso-dados-treinamento-reconhecimento.md](pesquisa-softdown/18-acesso-dados-treinamento-reconhecimento.md)
- [19-auditoria-modular-gpt-ada.md](pesquisa-softdown/19-auditoria-modular-gpt-ada.md)
- [20-inventario-operador-gpt-ada.csv](pesquisa-softdown/20-inventario-operador-gpt-ada.csv)
