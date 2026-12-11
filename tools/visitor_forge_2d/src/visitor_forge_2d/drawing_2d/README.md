# drawing_2d

Composição e empacotamento 2D preservados; a composição guiada por conhecimento usa o renderizador de formas ativo. O desenhador genérico histórico completo continua retirado.

## Módulos desta pasta

- [`animation.py`](animation.py) — importação pública `visitor_forge_2d.animation`.
- [`knowledge_composition.py`](knowledge_composition.py) — composição genérica de componentes 2D revisados via memória, com plano e render candidato.
- [`knowledge_correction.py`](knowledge_correction.py) — correção limitada por máscara-alvo e aprendizado explícito por feedback revisado.

- [`knowledge_component_review.py`](knowledge_component_review.py) — cadastro de partes 2D com fonte verificada e revisão explícita.

## Documentação relacionada

- [README.md](../../../README.md)
- [DESENHO_2D.md](../../../docs/DESENHO_2D.md)
- [A7_KNOWLEDGE_COMPOSITION.md](../../../docs/A7_KNOWLEDGE_COMPOSITION.md)
- [A7_KNOWLEDGE_COMPONENT_REVIEW.md](../../../docs/A7_KNOWLEDGE_COMPONENT_REVIEW.md)
- [A7_KNOWLEDGE_CORRECTION.md](../../../docs/A7_KNOWLEDGE_CORRECTION.md)
- [ACABAMENTO_RENDER_2D.md](../../../docs/ACABAMENTO_RENDER_2D.md)

Use os imports públicos acima; a pasta física não cria outro namespace de execução. Para comandos e testes, veja [índice de agentes](../../../../../docs/INDEX.md).

- [semantic_composition.py](semantic_composition.py) — composição guiada por máscaras e primitivas revisadas. [Contrato](../../../docs/A7_SEMANTIC_COMPOSITION.md).

- [semantic_critique.py](semantic_critique.py) — autocrítica geométrica e busca limitada. [Contrato](../../../docs/A7_SEMANTIC_CRITIQUE.md).

- [semantic_attachments.py](semantic_attachments.py) — soquetes 2D, alinhamento e restrições raster. [Contrato](../../../docs/A7_SEMANTIC_ATTACHMENTS.md).

- [primitive_authoring.py](primitive_authoring.py) — fitting de primitivas 2D com máscara revisada. [Contrato](../../../docs/A7_PRIMITIVE_AUTHORING.md).

- [correction_learning.py](correction_learning.py) — memória de correções revisadas, com retenção geométrica. [Contrato](../../../docs/A7_CORRECTION_LEARNING.md).

- [material_learning.py](material_learning.py) — aprendizado de aparência e paletas revisadas. [Contrato](../../../docs/A7_MATERIAL_LEARNING.md).

- [autonomous_composition.py](autonomous_composition.py) — executor integrado de composição 2D revisada. [Contrato](../../../docs/A7_AUTONOMOUS_COMPOSITION.md).

- [composition_benchmark.py](composition_benchmark.py) — homologação privada por famílias, com ablação e métricas. [Contrato](../../../docs/A7_COMPOSITION_BENCHMARK.md).

- [component_recovery.py](component_recovery.py) — propostas isoladas para lacunas de catálogo. [Contrato](../../../docs/A7_COMPONENT_RECOVERY.md).

- [primitive_optimization.py](primitive_optimization.py) — comparação de alternativas compactas e estabilidade multiescala. [Contrato](../../../docs/A7_PRIMITIVE_OPTIMIZATION.md).

- [experimental_composition.py](experimental_composition.py) — composição experimental isolada. [Contrato](../../../docs/A7_EXPERIMENTAL_COMPOSITION.md).

- [dataset_bridge.py](dataset_bridge.py) — interoperabilidade experimental com comandos Dataset Forge. [Contrato](../../../docs/A7_DATASET_BRIDGE.md).

- [dataset_inference.py](dataset_inference.py) — inferência NumPy experimental com pesos identificados e handoff V4.0. [Contrato](../../../docs/A7_DATASET_INFERENCE.md).

- [dataset_planner.py](dataset_planner.py) — gramática controlada PT-BR e plano verificável para inferência. [Contrato](../../../docs/A7_DATASET_PLANNER.md).

- [dataset_object_inference.py](dataset_object_inference.py) — geração experimental de objetos por grafos. [Contrato](../../../docs/A7_DATASET_OBJECT_INFERENCE.md).

- [dataset_self_critique.py](dataset_self_critique.py) — correção topológica experimental e avaliação congelada. [Contrato](../../../docs/A7_DATASET_SELF_CRITIQUE.md).

- [dataset_character_rig.py](dataset_character_rig.py) — ponte frontal de rig e aparência explícita. [Contrato](../../../docs/A7_DATASET_CHARACTER_RIG.md).

- [dataset_anatomy_inference.py](dataset_anatomy_inference.py) — inferência NumPy de rig anatômico. [Contrato](../../../docs/A7_DATASET_ANATOMY_INFERENCE.md).

- [dataset_character_appearance.py](dataset_character_appearance.py) — roupas e equipamento local ao rig. [Contrato](../../../docs/A7_DATASET_CHARACTER_APPEARANCE.md).

- [dataset_character_views.py](dataset_character_views.py) — quatro projeções 2D explícitas e atlas experimental. [Contrato](../../../docs/A7_DATASET_CHARACTER_VIEWS.md).

- [dataset_character_animation.py](dataset_character_animation.py) — clipes 2D interpolados e validação temporal. [Contrato](../../../docs/A7_DATASET_CHARACTER_ANIMATION.md).

- [dataset_character_motion_review.py](dataset_character_motion_review.py) — limites declarados e correção temporal conservadora. [Contrato](../../../docs/A7_DATASET_CHARACTER_MOTION_REVIEW.md).

- [terrania_character_preflight.py](terrania_character_preflight.py) — pré-homologação de atlas locomotor. [Contrato](../../../docs/A7_TERRANIA_CHARACTER_PREFLIGHT.md).

- [dataset_character_models.py](dataset_character_models.py) — inferência canônica de anatomia e aparência V0.7.0.

- [dataset_character_benchmark.py](dataset_character_benchmark.py) — comparação congelada de checkpoints de personagens.

- [dataset_character_pilot.py](dataset_character_pilot.py) — lote frontal fixo e folha diagnóstica.

- [dataset_character_visual_review.py](dataset_character_visual_review.py) — diagnóstico visual de lote piloto.

- [dataset_character_refinement.py](dataset_character_refinement.py) — refinamento geométrico experimental limitado.

- [dataset_character_qualification.py](dataset_character_qualification.py) — homologação técnica frontal integrada.

- [dataset_directional_review.py](dataset_directional_review.py) — integração de propostas e visibilidade V7.0.

- [dataset_directional_source.py](dataset_directional_source.py) — projeções de uma receita frontal explícita.

- [dataset_directional_depth.py](dataset_directional_depth.py) — composição experimental por profundidade.

- [dataset_directional_detail.py](dataset_directional_detail.py) — detalhes de superfície visível V7.3.

- [dataset_directional_finish.py](dataset_directional_finish.py) — contraste e microtextura V7.4.

- [organic_surface_training.py](organic_surface_training.py) — treinadores CPU independentes de acabamento para madeira, folhas e pedra. [Contrato](../../../docs/A7_ORGANIC_SURFACE_TRAINING.md).

- [organic_surface_application.py](organic_surface_application.py) — aplicação offline de acabamento treinado sobre mapas orgânicos, com baseline analítico e recibo de revisão.

- [organic_map_bridge.py](organic_map_bridge.py) — mapas 2D originais por checkout fixado do Dataset V0.7.8, sem alvo.

- [organic_geometry_training.py](organic_geometry_training.py) — regressão CPU de parâmetros geométricos a partir de máscara; corpus Dataset V0.8.0. [Contrato](../../../docs/A7_ORGANIC_GEOMETRY_TRAINING.md).

- [organic_recipe_composition.py](organic_recipe_composition.py) — composição autoral/geométrica e acabamento sobre mapas 2D. [Contrato](../../../docs/A7_ORGANIC_RECIPE_COMPOSITION.md).

- [organic_render_validation.py](organic_render_validation.py) — avaliação em lote da geometria, com presets congelados e penalização de abstenções. [Contrato](../../../docs/A7_ORGANIC_RENDER_VALIDATION.md).

- [organic_parameter_distribution.py](organic_parameter_distribution.py) — ajuste, avaliação e geração orgânica sem máscara em CPU. [Contrato](../../../docs/A7_ORGANIC_PARAMETER_DISTRIBUTION.md).

- [organic_tree_composition.py](organic_tree_composition.py) — montagem 2D de árvore, partes aprendidas, contatos e máscaras visíveis. [Contrato](../../../docs/A7_ORGANIC_TREE_COMPOSITION.md).

- [organic_training_campaign.py](organic_training_campaign.py) — executor local sequencial com checkpoints de etapa e logs. [Contrato](../../docs/A7_ORGANIC_TRAINING_CAMPAIGN.md).

- [primitive_geometry_training.py](primitive_geometry_training.py) — classificação e regressão de suporte geométrico 2D. [Contrato](../../docs/A7_PRIMITIVE_GEOMETRY_TRAINING.md).

- [foundation_geometry_training.py](foundation_geometry_training.py) — distribuição de fundamentos Canvas CPU, separada do treinador de silhuetas. [Contrato](../../../docs/A7_FOUNDATION_GEOMETRY_TRAINING.md).

- [arch_composition_training.py](arch_composition_training.py) — piloto CPU de composição do arco vazado; [contrato e homologação](../../../docs/A7_ARCH_COMPOSITION_TRAINING.md).
- [arch_preview.py](arch_preview.py) — prévia das receitas Canvas do arco.

- [transform_verifier.py](transform_verifier.py) — verificador do Lote 002 oficial. [Contrato](../../../docs/A7_TRANSFORM_VERIFICATION.md).

- [relation_verifier.py](relation_verifier.py) — validação determinística das relações do Lote 003; [contrato](../../../docs/A7_RELATION_VERIFICATION.md).

- [creature_diagnostic.py](creature_diagnostic.py) — [diagnóstico de criaturas 2D](../../../docs/A7_CREATURE_DIAGNOSTIC.md), sem promoção.

- [organic_mass_2d.py](organic_mass_2d.py) — [massas orgânicas 2D](../../../docs/A7_ORGANIC_MASS_2D.md), piloto P0.

- [organic_mass_attachments.py](organic_mass_attachments.py) — [encaixes locais em massas P1](../../../docs/A7_ORGANIC_MASS_ATTACHMENTS.md).

- [asset_graph.py](asset_graph.py) — [contrato compartilhado de intenção e partes](../../../docs/A7_ASSET_GRAPH.md), experimental.

- [asset_graph_adapters.py](asset_graph_adapters.py) — [adaptadores 005/007 com evidência preservada](../../../docs/A7_ASSET_GRAPH_ADAPTERS.md).
