# inference

Inferência experimental e adaptadores Dataset Forge. Planejador, ponte e autocrítica não são necessariamente redes neurais.

A pasta é física, não um novo namespace público. Use `visitor_forge_2d.<módulo>` e `python -m visitor_forge_2d.<módulo>`; não importe pela pasta física. Os arquivos foram movidos sem alteração dos bytes para preservar hashes de treinadores e contratos de checkpoints.

## Módulos

- [dataset_bridge.py](dataset_bridge.py) — interoperabilidade experimental com comandos Dataset Forge. [Contrato](../../../docs/A7_DATASET_BRIDGE.md).

- [dataset_inference.py](dataset_inference.py) — inferência NumPy experimental com pesos identificados e handoff V4.0. [Contrato](../../../docs/inference/A7_DATASET_INFERENCE.md).

- [dataset_operator.py](dataset_operator.py) — execução experimental de planos pela API Dataset Forge. [Contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

- [operator_mask_inspection.py](operator_mask_inspection.py) — inspeção de ocupação e relações rasterizadas por camada. [Contrato](../../../docs/inference/A7_DATASET_OPERATOR.md).

- [dataset_planner.py](dataset_planner.py) — gramática controlada PT-BR e plano verificável para inferência. [Contrato](../../../docs/A7_DATASET_PLANNER.md).

- [dataset_object_inference.py](dataset_object_inference.py) — geração experimental de objetos por grafos. [Contrato](../../../docs/inference/A7_DATASET_OBJECT_INFERENCE.md).

- [dataset_self_critique.py](dataset_self_critique.py) — correção topológica experimental e avaliação congelada. [Contrato](../../../docs/A7_DATASET_SELF_CRITIQUE.md).

- [dataset_anatomy_inference.py](dataset_anatomy_inference.py) — inferência NumPy de rig anatômico. [Contrato](../../../docs/inference/A7_DATASET_ANATOMY_INFERENCE.md).

- [dataset_character_models.py](dataset_character_models.py) — inferência canônica de anatomia e aparência V0.7.0.

[Mapa de IA](../../../../../docs/domains/ai/README.md) · [Mapa do pacote](../README.md).
