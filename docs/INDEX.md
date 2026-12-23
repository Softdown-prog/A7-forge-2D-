# Asset Forge — índice de navegação para agentes

[Política de atribuição, autorização e participação comercial](ATTRIBUTION_AND_COMMERCIAL_USE.md)

[Pesquisa da Softdown — decisões, comparações e histórico](pesquisa-softdown/README.md)

Leia primeiro [AGENTS.md](../AGENTS.md). Este mapa descreve a estrutura efetivamente existente; não confunda documentos históricos com ferramentas instaladas.

Para triagem rápida, use o [mapa por responsabilidade](domains/README.md). A [migração incremental](domains/MIGRATION.md) preserva contratos e caminhos durante a transição.

Documentação técnica: [catálogo de oito áreas](../tools/visitor_forge_2d/docs/README.md). [Matriz de validação](../tools/visitor_forge_2d/ci/VALIDATION.md) e [relatório de consolidação](domains/FINAL_REVIEW.md).

## Qual ferramenta usar

| Tarefa | Entrada de código | Documentação |
|---|---|---|
| Desenho 2D procedural original, antes do Blender | [Histórico 770d692](https://github.com/Softdown-prog/A7-forge-2D-/tree/770d692498606cfeae6c708d6248893ec2505e3b/tools/visitor_forge_2d/src/visitor_forge_2d) — o motor genérico foi retirado da main atual | [Estado e escopo 2D](../AGENTS.md) |
| Formas 2D existentes e exportação | [core](../tools/visitor_forge_2d/src/visitor_forge_2d/core/README.md), [drawing_2d](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/README.md) | [Compatibilidade](../tools/visitor_forge_2d/README.md) |
| Efeitos 2D | [effects](../tools/visitor_forge_2d/src/visitor_forge_2d/effects/README.md) | [Magias](../tools/visitor_forge_2d/docs/A7_AREA_SPELLS.md), [projéteis](../tools/visitor_forge_2d/docs/A7_PROJECTILES.md), [Canvas](../tools/visitor_forge_2d/docs/A7_CANVAS_DETAIL.md) |
| Formas, máscaras e silhuetas de referência | [reference_analysis](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/README.md) | [Extração](../tools/visitor_forge_2d/docs/A7_REFERENCE_EXTRACT.md), [referência estática](../tools/visitor_forge_2d/docs/A7_REFERENCE_STATIC.md) |
| Geometria e prévia volumétrica | [geometry_volume](../tools/visitor_forge_2d/src/visitor_forge_2d/geometry_volume/README.md) | [Volumetria](../tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md) |
| Materiais, máscaras volumétricas e cores | [materials_masks](../tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/README.md) | [Máscaras](../tools/visitor_forge_2d/docs/A7_VOLUME_MASKS.md), [QA](../tools/visitor_forge_2d/docs/A7_COLOR_QA.md) |
| Rig e animação | [motion_rig](../tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig/README.md) | [IK](../tools/visitor_forge_2d/docs/A7_VOLUME_IK.md), [Animação](../tools/visitor_forge_2d/docs/A7_VOLUME_ANIMATION.md) |
| Projetos e entrega | [project_tools](../tools/visitor_forge_2d/src/visitor_forge_2d/project_tools/README.md) | [Projetos](../tools/visitor_forge_2d/projects/README.md), [entrega](../tools/visitor_forge_2d/docs/A7_ASSET_DELIVERY.md) |
| Lotes e catálogos | [worker_tools](../tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/README.md) | [Workers](A7_WORKERS.md), [lote heterogêneo](A7_HETEROGENEOUS_BATCH.md) |
| Treino de programação | [A7 Code Learning](../tools/a7_code_learning/README.md) | [Corpus](../tools/a7_code_learning/corpus.py) |
| Currículo para projetos completos | [Currículo pt-BR](../tools/a7_code_learning/README.md) | [Plano de expansão e critérios de aceite](A7_CURRICULO_PROJETOS_COMPLETOS.md) |
| Produção procedural de datasets de código | [Code Dataset Forge](../tools/a7_code_learning/README.md#code-dataset-forge--primeiro-produtor-procedural-13122026) | [Gerador](../tools/a7_code_learning/dataset_forge.py) |
| Planos e checkpoints do operador | [a7_operator_engine](../tools/a7_operator_engine/README.md) | [Piloto de cinco etapas](../tools/a7_operator_engine/tests/pilot.json) |
| Ambiente de execução do operador (opt-in) | [a7_execution_environment](../tools/a7_execution_environment/README.md) | [Handoff](../tools/a7_execution_environment/HANDOFF.md) |
| Áudio | [a7_audio_lab](../tools/a7_audio_lab/README.md) | README da ferramenta |
| MCP local do A7 (nome histórico lhs-mcp) | [lhs-mcp](../tools/lhs-mcp/README.md) | README da ferramenta |
| Infraestrutura e CI | [scripts/ci](../scripts/ci/README.md), [CI do Forge](../tools/visitor_forge_2d/ci/README.md), [workflows](../.github/workflows/README.md) | [VPS](../tools/visitor_forge_2d/ci/vps/README.md) |
| Banco de conhecimento visual (opt-in PostgreSQL) | [reference_analysis](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/README.md) | [Conhecimento visual](../tools/visitor_forge_2d/docs/A7_VISUAL_KNOWLEDGE.md) |
| Geometria vetorial de referência 2D (máscara 24×24) | [reference_knowledge.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_knowledge.py) | [Evidência vetorial](../tools/visitor_forge_2d/docs/A7_REFERENCE_KNOWLEDGE.md) |
| Integração PostgreSQL/R2 e diagnóstico | [knowledge_services.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_services.py) | [Serviços de conhecimento](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_SERVICES.md) |
| Importação do acervo de conhecimento | [knowledge_import.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/knowledge_import.py) | [Importação em lote](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_IMPORT.md) |
| Reconhecimento visual por exemplares revisados | [reference_recognition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_recognition.py) | [Descritores e validação](../tools/visitor_forge_2d/docs/A7_REFERENCE_RECOGNITION.md) |
| Composição procedural 2D guiada por conhecimento | [knowledge_composition.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_composition.py) | [Composição e revisão](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPOSITION.md) |
| Autocorreção 2D e memória de revisão | [knowledge_correction.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_correction.py) | [Correção e aprendizado](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_CORRECTION.md) |
| Runtime permanente e fila de tarefas | [Runtime do Asset Forge](../tools/visitor_forge_2d/runtime/README.md) | [Instalação e homologação](../tools/visitor_forge_2d/runtime/README.md#bootstrap-na-vps-depois-da-aprovação-do-pr) |
| Ingestão visual privada do Drive | [Ingestão no runtime](../tools/visitor_forge_2d/runtime/a7_runtime/drive/job.py) | [Runbook, Painel e homologação](../tools/visitor_forge_2d/runtime/DRIVE_RUNBOOK.md) |

| Cadastro revisável de partes 2D | [knowledge_component_review.py](../tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/knowledge_component_review.py) | [Proveniência e revisão](../tools/visitor_forge_2d/docs/A7_KNOWLEDGE_COMPONENT_REVIEW.md) |

## Dados, testes e arte

- [Catálogo central de assets](../tools/visitor_forge_2d/asset_catalog/README.md) — conhecimento compartilhado, projetos, referências e exemplos.

- [Mapa de módulos](../tools/visitor_forge_2d/src/visitor_forge_2d/README.md)
- [Exemplos](../tools/visitor_forge_2d/examples/README.md), [arte](../tools/visitor_forge_2d/art/README.md), [projetos](../tools/visitor_forge_2d/projects/README.md), [poses](../tools/visitor_forge_2d/poses/README.md), [definições](../tools/visitor_forge_2d/definitions/README.md)
- [Diagnósticos](../tools/visitor_forge_2d/diagnostics/README.md), [testes unitários](../tools/visitor_forge_2d/tests/README.md), [browser](../tools/visitor_forge_2d/tests_browser/README.md), [revisão](../tools/visitor_forge_2d/review/README.md)
- [Inventário completo de arquivos](FILE_INDEX.md) — caminhos exatos, agrupados por diretório. Não substitui a documentação de contrato.

## Fluxo

1. Identifique a ferramenta e a fase (2D antes do Blender, referência 2D, ou volumetria auxiliar).
2. Leia o README local e o contrato correspondente. Verifique se a capacidade está ativa antes de reutilizar uma receita histórica.
3. Procure testes no inventário e execute a seleção aplicável; alterações de layout exigem regressão completa e smoke do wheel.
4. Atualize este índice e os READMEs quando criar/mover ferramentas. Não altere paths de fixtures, serviços ou workflows sem revisar seus consumidores.

### Treinamento neural experimental

- [A7 Neural Core V1](../tools/visitor_forge_2d/runtime/NEURAL_RUNBOOK.md) — microtreino CPU no runtime existente.

### Corpus semântico de partes (S1)

- [Aprendizado semântico offline](../tools/visitor_forge_2d/docs/A7_SEMANTIC_PARTS.md) — exemplos revisados, separação por famílias e baseline não neural.

- [Handoff neural VPS/Colab](../tools/visitor_forge_2d/runtime/COLAB_RUNBOOK.md) — treino externo CPU com base congelada e importação explícita.

- [Piloto visual nativo V2](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_PILOT.md) — recortes originais, máscaras e revisão antes de treino.

- [Revisão visual nativa V2.4](../tools/visitor_forge_2d/docs/A7_NATIVE_VISUAL_REVIEW.md) — métricas e corpus offline.

- [Treinador nativo V2.5](../tools/visitor_forge_2d/runtime/A7_NATIVE_NEURAL_RUNBOOK.md) — baseline e teste por família.

- [Partes semânticas S2/V2.6](../tools/visitor_forge_2d/docs/A7_SOURCE_SEMANTIC_PARTS.md) — máscaras originais revisadas, protótipos e abstenção.

- [Detector de partes V2.7](../tools/visitor_forge_2d/docs/A7_SOURCE_PART_DETECTOR.md) — propostas nativas e recall de máscaras anotadas.

- [Classificador de partes V2.8](../tools/visitor_forge_2d/runtime/A7_PART_CLASSIFIER_RUNBOOK.md) — reconhecimento supervisionado CPU.

- [Composição semântica 2D V2.9](../tools/visitor_forge_2d/docs/A7_SEMANTIC_COMPOSITION.md) — seleção de primitivas revisadas por forma.

- [Autocrítica V3.0](../tools/visitor_forge_2d/docs/A7_SEMANTIC_CRITIQUE.md) — correções limitadas com retenção geométrica.

- [Encaixes V3.1](../tools/visitor_forge_2d/docs/A7_SEMANTIC_ATTACHMENTS.md) — soquetes e verificação raster.

- [Autoria de primitivas V3.2](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_AUTHORING.md) — geração de receitas editáveis com gates nativos.

- [Aprendizado de correções V3.3](../tools/visitor_forge_2d/docs/A7_CORRECTION_LEARNING.md) — memória supervisionada por famílias e revalidação raster.

- [Materiais e tonalidades V3.4](../tools/visitor_forge_2d/docs/A7_MATERIAL_LEARNING.md) — paletas supervisionadas e comparação por família.

- [Composição autônoma V3.5](../tools/visitor_forge_2d/docs/A7_AUTONOMOUS_COMPOSITION.md) — orquestração offline com gates conjuntos.

- [Homologação V3.6](../tools/visitor_forge_2d/docs/A7_COMPOSITION_BENCHMARK.md) — comparação de composição por famílias inéditas.

- [Recuperação de componentes V3.7](../tools/visitor_forge_2d/docs/A7_COMPONENT_RECOVERY.md) — autoria condicionada sem promoção.

- [Otimização V3.8](../tools/visitor_forge_2d/docs/A7_PRIMITIVE_OPTIMIZATION.md) — receitas compactas com retenção multiescala.

- [Composição experimental V3.9](../tools/visitor_forge_2d/docs/A7_EXPERIMENTAL_COMPOSITION.md) — recuperação isolada com diagnóstico do asset completo.

- [Ponte Dataset Forge V4.0](../tools/visitor_forge_2d/docs/A7_DATASET_BRIDGE.md) — handoff íntegro de comandos analíticos.

- [Inferência Dataset Forge V4.1](../tools/visitor_forge_2d/docs/inference/A7_DATASET_INFERENCE.md) — previsão experimental de primitivas sem promoção.

- [Planejador Dataset Forge V4.2](../tools/visitor_forge_2d/docs/A7_DATASET_PLANNER.md) — interpretação controlada de pedidos em português.

- [Geração composta V4.3](../tools/visitor_forge_2d/docs/inference/A7_DATASET_OBJECT_INFERENCE.md) — inferência de grafos com contatos validados.

- [Autocrítica V4.4](../tools/visitor_forge_2d/docs/A7_DATASET_SELF_CRITIQUE.md) — correção topológica sem alvo e avaliação posterior.

- [Personagens V4.5](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_RIG.md) — rig frontal e contatos verificados.

- [Inferência anatômica V5.0](../tools/visitor_forge_2d/docs/inference/A7_DATASET_ANATOMY_INFERENCE.md) — previsão experimental de rig por pesos.

- [Aparência V5.1](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_APPEARANCE.md) — roupas e equipamentos procedurais.

- [Projeções direcionais V5.2](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_VIEWS.md) — quatro vistas 2D independentes.

- [Animações V5.3](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_ANIMATION.md) — clipes 2D com quatro direções.

- [Revisão de movimento V5.4](../tools/visitor_forge_2d/docs/A7_DATASET_CHARACTER_MOTION_REVIEW.md) — diagnóstico anatômico e subdivisão temporal.

- [Pré-homologação Terrania V5.5](../tools/visitor_forge_2d/docs/A7_TERRANIA_CHARACTER_PREFLIGHT.md) — contrato de atlas e bloqueios de integração.

- [Modelos de personagem V6.0](../tools/visitor_forge_2d/docs/inference/A7_DATASET_CHARACTER_MODELS.md) — integração canônica e paridade raster.

- [Benchmark V6.1](../tools/visitor_forge_2d/docs/A7_CHARACTER_CHECKPOINT_BENCHMARK.md) — comparação operacional de checkpoints.

- [Lote piloto V6.2](../tools/visitor_forge_2d/docs/A7_CHARACTER_PILOT.md) — geração de personagens e painel de revisão.

- [Diagnóstico visual V6.3](../tools/visitor_forge_2d/docs/A7_CHARACTER_VISUAL_REVIEW.md) — métricas de raster e conformidade de estilo.

- [Refinamento V6.4](../tools/visitor_forge_2d/docs/A7_CHARACTER_REFINEMENT.md) — correções limitadas, sem alterar pesos.

- [Homologação V6.5](../tools/visitor_forge_2d/docs/A7_CHARACTER_QUALIFICATION.md) — diagnóstico, refinamento e verificação integrada.

- [Integração direcional V7.0](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_REVIEW.md).

- [Projeções de receita frontal V7.1](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_SOURCE.md).

- [Profundidade V7.2](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DEPTH.md).

- [Detalhes V7.3](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_DETAIL.md).

- [Acabamento V7.4](../tools/visitor_forge_2d/docs/A7_DATASET_DIRECTIONAL_FINISH.md).
- [Pausa temporária do CI](A7_CI_MANUAL_TEMPORARY.md).

## Treinadores orgânicos (CPU)

- [Acabamento de madeira, folhas e pedra](../tools/visitor_forge_2d/docs/learning/A7_ORGANIC_SURFACE_TRAINING.md) — treinamento explícito e consumo versionado do Dataset Forge; sem promoção automática.

## Worker pool de desenvolvimento

[A7 Dev Pool](../tools/a7_dev_pool/README.md) — mapa, busca de símbolos, análise de impacto, contratos e seleção de testes via comando local ou issue GitHub.

- [Verificador determinístico do Lote 002](../tools/visitor_forge_2d/docs/A7_TRANSFORM_VERIFICATION.md) — operações afins e Bézier, CPU, sem treino.

- [Automação permanente de pilotos CPU](../tools/a7_code_learning/automation/README.md) — fila durável, checkpoints, logs e recuperação.

## Pesquisa comparativa GPT-Ada

- [Auditoria modular dos três projetos](pesquisa-softdown/19-auditoria-modular-gpt-ada.md).
- [Inventário do operador](pesquisa-softdown/20-inventario-operador-gpt-ada.csv).
