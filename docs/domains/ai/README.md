# Inteligência artificial e aprendizado

Mapa de navegação atualizado na fase 03. Treinamento, inferência e núcleo neural do runtime têm pastas físicas separadas; a classificação é de responsabilidade principal para triagem, não uma prova de que cada módulo seja neural. Leia o contrato e o fonte antes de editar. Treino, inferência, avaliação e autoria determinística têm responsabilidades diferentes. Não criar uma segunda implementação.

## Treinamento e aprendizado supervisionado / por feedback

- [arch_composition_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/arch_composition_training.py)
- [correction_learning.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/correction_learning.py)
- [foundation_geometry_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/foundation_geometry_training.py)
- [operator_experience_corpus.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_experience_corpus.py) — curadoria de trajetórias, sem treino ou promoção.
- [operator_refinement_memory.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_refinement_memory.py) — memória experimental de refinamentos com replay offline.
- [operator_decision_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_decision_training.py) — piloto CPU de seleção de campo de correção; exige revisão explícita.
- [operator_decision_evaluation.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_decision_evaluation.py) — avaliação retida do checkpoint, sem promoção.
- [operator_vps_campaign.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/operator_vps_campaign.py) — coleta controlada e treino revisado na VPS.
- [material_learning.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/material_learning.py)
- [organic_geometry_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_geometry_training.py)
- [organic_surface_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_surface_training.py)
- [organic_training_campaign.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/organic_training_campaign.py)
- [primitive_geometry_training.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/learning/primitive_geometry_training.py)

## Inferência, planejamento e integração com Dataset Forge (nem todos são redes neurais)

- [dataset_anatomy_inference.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_anatomy_inference.py)
- [dataset_bridge.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_bridge.py)
- [dataset_character_models.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_character_models.py)
- [dataset_inference.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_inference.py)
- [dataset_object_inference.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_object_inference.py)
- [dataset_operator.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_operator.py) — operador por API, política explícita.
- [operator_mask_inspection.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/operator_mask_inspection.py) — inspeção de máscaras isoladas via renderer Dataset.
- [dataset_planner.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_planner.py)
- [dataset_self_critique.py](../../../tools/visitor_forge_2d/src/visitor_forge_2d/inference/dataset_self_critique.py)

## Runtime de treino, pesos, intercâmbio e campanhas

[README do núcleo neural](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/README.md).

- [native_neural.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/native_neural.py)
- [neural.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural.py)
- [neural_backup.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_backup.py)
- [neural_engine.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_engine.py)
- [neural_exchange.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_exchange.py)
- [neural_incremental.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/neural_incremental.py)
- [organic_campaign.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/organic_campaign.py)
- [part_classifier.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/part_classifier.py)

## Operação de treino CPU, VPS e Colab

- [A7_NATIVE_NEURAL_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/A7_NATIVE_NEURAL_RUNBOOK.md)
- [A7_PART_CLASSIFIER_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/A7_PART_CLASSIFIER_RUNBOOK.md)
- [COLAB_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/COLAB_RUNBOOK.md)
- [NEURAL_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/NEURAL_RUNBOOK.md)
- [ORGANIC_CAMPAIGN_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/ORGANIC_CAMPAIGN_RUNBOOK.md)

## Contratos e relatórios relacionados

Catálogos por tema: [treinamento](../../../tools/visitor_forge_2d/docs/learning/README.md) e [inferência](../../../tools/visitor_forge_2d/docs/inference/README.md).

- [A7_ARCH_COMPOSITION_TRAINING.md](../../../tools/visitor_forge_2d/docs/learning/A7_ARCH_COMPOSITION_TRAINING.md)
- [A7_AUTONOMOUS_COMPOSITION.md](../../../tools/visitor_forge_2d/docs/A7_AUTONOMOUS_COMPOSITION.md)
- [A7_CHARACTER_CHECKPOINT_BENCHMARK.md](../../../tools/visitor_forge_2d/docs/A7_CHARACTER_CHECKPOINT_BENCHMARK.md)
- [A7_CHARACTER_PILOT.md](../../../tools/visitor_forge_2d/docs/A7_CHARACTER_PILOT.md)
- [A7_CHARACTER_QUALIFICATION.md](../../../tools/visitor_forge_2d/docs/A7_CHARACTER_QUALIFICATION.md)
- [A7_CHARACTER_REFINEMENT.md](../../../tools/visitor_forge_2d/docs/A7_CHARACTER_REFINEMENT.md)
- [A7_CHARACTER_VISUAL_REVIEW.md](../../../tools/visitor_forge_2d/docs/A7_CHARACTER_VISUAL_REVIEW.md)
- [A7_COMPONENT_RECOVERY.md](../../../tools/visitor_forge_2d/docs/A7_COMPONENT_RECOVERY.md)
- [A7_COMPOSITION_BENCHMARK.md](../../../tools/visitor_forge_2d/docs/A7_COMPOSITION_BENCHMARK.md)
- [A7_CORRECTION_LEARNING.md](../../../tools/visitor_forge_2d/docs/A7_CORRECTION_LEARNING.md)
- [A7_DATASET_ANATOMY_INFERENCE.md](../../../tools/visitor_forge_2d/docs/inference/A7_DATASET_ANATOMY_INFERENCE.md)
- [A7_DATASET_BRIDGE.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_BRIDGE.md)
- [A7_DATASET_CHARACTER_ANIMATION.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_ANIMATION.md)
- [A7_DATASET_CHARACTER_APPEARANCE.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_APPEARANCE.md)
- [A7_DATASET_CHARACTER_MODELS.md](../../../tools/visitor_forge_2d/docs/inference/A7_DATASET_CHARACTER_MODELS.md)
- [A7_DATASET_CHARACTER_MOTION_REVIEW.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MOTION_REVIEW.md)
- [A7_DATASET_CHARACTER_RIG.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_RIG.md)
- [A7_DATASET_CHARACTER_VIEWS.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_VIEWS.md)
- [A7_DATASET_DIRECTIONAL_DEPTH.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DEPTH.md)
- [A7_DATASET_DIRECTIONAL_DETAIL.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DETAIL.md)
- [A7_DATASET_DIRECTIONAL_FINISH.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_FINISH.md)
- [A7_DATASET_DIRECTIONAL_REVIEW.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_REVIEW.md)
- [A7_DATASET_DIRECTIONAL_SOURCE.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_SOURCE.md)
- [A7_DATASET_INFERENCE.md](../../../tools/visitor_forge_2d/docs/inference/A7_DATASET_INFERENCE.md)
- [A7_DATASET_OBJECT_INFERENCE.md](../../../tools/visitor_forge_2d/docs/inference/A7_DATASET_OBJECT_INFERENCE.md)
- [A7_DATASET_OPERATOR.md](../../../tools/visitor_forge_2d/docs/inference/A7_DATASET_OPERATOR.md)
- [A7_DATASET_PLANNER.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_PLANNER.md)
- [A7_DATASET_SELF_CRITIQUE.md](../../../tools/visitor_forge_2d/docs/A7_DATASET_SELF_CRITIQUE.md)
- [A7_EXPERIMENTAL_COMPOSITION.md](../../../tools/visitor_forge_2d/docs/A7_EXPERIMENTAL_COMPOSITION.md)
- [A7_FOUNDATION_GEOMETRY_TRAINING.md](../../../tools/visitor_forge_2d/docs/learning/A7_FOUNDATION_GEOMETRY_TRAINING.md)
- [A7_KNOWLEDGE_COMPONENT_REVIEW.md](../../../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPONENT_REVIEW.md)
- [A7_KNOWLEDGE_COMPOSITION.md](../../../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPOSITION.md)
- [A7_KNOWLEDGE_CORRECTION.md](../../../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_CORRECTION.md)
- [A7_KNOWLEDGE_IMPORT.md](../../../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_IMPORT.md)
- [A7_KNOWLEDGE_SERVICES.md](../../../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_SERVICES.md)
- [A7_MATERIAL_LEARNING.md](../../../tools/visitor_forge_2d/docs/A7_MATERIAL_LEARNING.md)
- [A7_NATIVE_VISUAL_PILOT.md](../../../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_PILOT.md)
- [A7_NATIVE_VISUAL_REVIEW.md](../../../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_REVIEW.md)
- [A7_ORGANIC_GEOMETRY_TRAINING.md](../../../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_GEOMETRY_TRAINING.md)
- [A7_ORGANIC_SURFACE_TRAINING.md](../../../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_SURFACE_TRAINING.md)
- [A7_ORGANIC_TRAINING_CAMPAIGN.md](../../../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_TRAINING_CAMPAIGN.md)
- [A7_PRIMITIVE_AUTHORING.md](../../../tools/visitor_forge_2d/docs/A7_PRIMITIVE_AUTHORING.md)
- [A7_PRIMITIVE_GEOMETRY_TRAINING.md](../../../tools/visitor_forge_2d/docs/learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md)
- [A7_PRIMITIVE_OPTIMIZATION.md](../../../tools/visitor_forge_2d/docs/A7_PRIMITIVE_OPTIMIZATION.md)
- [A7_SEMANTIC_ATTACHMENTS.md](../../../tools/visitor_forge_2d/docs/A7_SEMANTIC_ATTACHMENTS.md)
- [A7_SEMANTIC_COMPOSITION.md](../../../tools/visitor_forge_2d/docs/A7_SEMANTIC_COMPOSITION.md)
- [A7_SEMANTIC_CRITIQUE.md](../../../tools/visitor_forge_2d/docs/A7_SEMANTIC_CRITIQUE.md)
- [A7_SEMANTIC_PARTS.md](../../../tools/visitor_forge_2d/docs/A7_SEMANTIC_PARTS.md)
- [A7_SOURCE_SEMANTIC_PARTS.md](../../../tools/visitor_forge_2d/docs/A7_SOURCE_SEMANTIC_PARTS.md)

## Limites

- Checkpoint, peso, corpus e saída de avaliação não são código-fonte; manter proveniência, hashes e splits. Não incluir dados privados ou segredos no Git.
- Não promover resultados experimentais para jogos nem confundir erro de descritor com aprovação de sprite.
- Para composição, validação raster e geometria exata, consultar [motor 2D](../engine/README.md); para execução, [runtime e infraestrutura](../operations/README.md).
