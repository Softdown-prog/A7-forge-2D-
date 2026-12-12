# learning

Treinamento, ajuste supervisionado e campanhas CPU. Nenhum peso ou corpus privado deve ser versionado aqui.

A pasta é física, não um novo namespace público. Use `visitor_forge_2d.<módulo>` e `python -m visitor_forge_2d.<módulo>`; não importe pela pasta física. Os arquivos foram movidos sem alteração dos bytes para preservar hashes de treinadores e contratos de checkpoints.

## Módulos

- [correction_learning.py](correction_learning.py) — memória de correções revisadas, com retenção geométrica. [Contrato](../../../docs/A7_CORRECTION_LEARNING.md).

- [material_learning.py](material_learning.py) — aprendizado de aparência e paletas revisadas. [Contrato](../../../docs/A7_MATERIAL_LEARNING.md).

- [organic_surface_training.py](organic_surface_training.py) — treinadores CPU independentes de acabamento para madeira, folhas e pedra. [Contrato](../../../docs/learning/A7_ORGANIC_SURFACE_TRAINING.md).

- [organic_geometry_training.py](organic_geometry_training.py) — regressão CPU de parâmetros geométricos a partir de máscara; corpus Dataset V0.8.0. [Contrato](../../../docs/learning/A7_ORGANIC_GEOMETRY_TRAINING.md).

- [organic_training_campaign.py](organic_training_campaign.py) — executor local sequencial com checkpoints de etapa e logs. [Contrato](../../../docs/learning/A7_ORGANIC_TRAINING_CAMPAIGN.md).

- [primitive_geometry_training.py](primitive_geometry_training.py) — classificação e regressão de suporte geométrico 2D. [Contrato](../../../docs/learning/A7_PRIMITIVE_GEOMETRY_TRAINING.md).

- [foundation_geometry_training.py](foundation_geometry_training.py) — distribuição de fundamentos Canvas CPU, separada do treinador de silhuetas. [Contrato](../../../docs/learning/A7_FOUNDATION_GEOMETRY_TRAINING.md).

- [arch_composition_training.py](arch_composition_training.py) — piloto CPU de composição do arco vazado; [contrato e homologação](../../../docs/learning/A7_ARCH_COMPOSITION_TRAINING.md).

- [operator_experience_corpus.py](operator_experience_corpus.py) — inventário de experiências auditadas, partição por grupo e quarentena; [contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).
- [operator_refinement_memory.py](operator_refinement_memory.py) — replay offline de experiências de refinamento em quarentena; [contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

- [operator_decision_training.py](operator_decision_training.py) — aprendizado categórico CPU de decisões de correção, com revisão e baselines; [contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

- [operator_vps_campaign.py](operator_vps_campaign.py) — executor sequencial da campanha e treino revisado; [contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

- [operator_decision_evaluation.py](operator_decision_evaluation.py) — comparação do checkpoint congelado com baselines e teste retido; [contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

[Mapa de IA](../../../../../docs/domains/ai/README.md) · [Mapa do pacote](../README.md).
