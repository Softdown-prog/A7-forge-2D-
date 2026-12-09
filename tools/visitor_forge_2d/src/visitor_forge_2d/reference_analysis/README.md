# reference_analysis

Extração e comparação de referências 2D: formas, silhuetas, topologia, aparência, regiões e evidência de efeitos.

## Módulos desta pasta

- [`reference_anchors.py`](reference_anchors.py) — importação pública `visitor_forge_2d.reference_anchors`.
- [`reference_appearance.py`](reference_appearance.py) — importação pública `visitor_forge_2d.reference_appearance`.
- [`reference_catalog.py`](reference_catalog.py) — importação pública `visitor_forge_2d.reference_catalog`.
- [`reference_checker.py`](reference_checker.py) — importação pública `visitor_forge_2d.reference_checker`.
- [`reference_deform.py`](reference_deform.py) — importação pública `visitor_forge_2d.reference_deform`.
- [`reference_detail.py`](reference_detail.py) — importação pública `visitor_forge_2d.reference_detail`.
- [`reference_effect_evidence.py`](reference_effect_evidence.py) — importação pública `visitor_forge_2d.reference_effect_evidence`.
- [`reference_extract.py`](reference_extract.py) — importação pública `visitor_forge_2d.reference_extract`.
- [`reference_fit.py`](reference_fit.py) — importação pública `visitor_forge_2d.reference_fit`.
- [`reference_graph.py`](reference_graph.py) — importação pública `visitor_forge_2d.reference_graph`.
- [`reference_grid.py`](reference_grid.py) — importação pública `visitor_forge_2d.reference_grid`.
- [`reference_knowledge.py`](reference_knowledge.py) — evidência vetorial 2D por região; importação pública `visitor_forge_2d.reference_knowledge`.
- [`reference_guided.py`](reference_guided.py) — importação pública `visitor_forge_2d.reference_guided`.
- [`reference_landmarks.py`](reference_landmarks.py) — importação pública `visitor_forge_2d.reference_landmarks`.
- [`reference_layers.py`](reference_layers.py) — importação pública `visitor_forge_2d.reference_layers`.
- [`reference_match.py`](reference_match.py) — importação pública `visitor_forge_2d.reference_match`.
- [`reference_material_texture.py`](reference_material_texture.py) — importação pública `visitor_forge_2d.reference_material_texture`.
- [`reference_materials.py`](reference_materials.py) — importação pública `visitor_forge_2d.reference_materials`.
- [`reference_pixel_layers.py`](reference_pixel_layers.py) — importação pública `visitor_forge_2d.reference_pixel_layers`.
- [`reference_region_appearance.py`](reference_region_appearance.py) — importação pública `visitor_forge_2d.reference_region_appearance`.
- [`reference_region_tracks.py`](reference_region_tracks.py) — importação pública `visitor_forge_2d.reference_region_tracks`.
- [`reference_regions.py`](reference_regions.py) — importação pública `visitor_forge_2d.reference_regions`.
- [`reference_review.py`](reference_review.py) — importação pública `visitor_forge_2d.reference_review`.
- [`reference_shape.py`](reference_shape.py) — importação pública `visitor_forge_2d.reference_shape`.
- [`reference_static.py`](reference_static.py) — importação pública `visitor_forge_2d.reference_static`.
- [`reference_static_structure.py`](reference_static_structure.py) — importação pública `visitor_forge_2d.reference_static_structure`.
- [`reference_temporal.py`](reference_temporal.py) — importação pública `visitor_forge_2d.reference_temporal`.
- [`reference_topology.py`](reference_topology.py) — importação pública `visitor_forge_2d.reference_topology`.

- [`semantic_knowledge.py`](semantic_knowledge.py) — importação pública `visitor_forge_2d.semantic_knowledge`.
- [`semantic_knowledge.sql`](semantic_knowledge.sql) — migração explícita PostgreSQL/pgvector.

## Documentação relacionada

- [A7_REFERENCE_EXTRACT.md](../../../docs/A7_REFERENCE_EXTRACT.md)
- [A7_REFERENCE_KNOWLEDGE.md](../../../docs/A7_REFERENCE_KNOWLEDGE.md)
- [A7_REFERENCE_FIT.md](../../../docs/A7_REFERENCE_FIT.md)
- [A7_REFERENCE_STATIC.md](../../../docs/A7_REFERENCE_STATIC.md)

Use os imports públicos acima; a pasta física não cria outro namespace de execução. Para comandos e testes, veja [índice de agentes](../../../../../docs/INDEX.md).

## Banco de conhecimento visual

`visitor_forge_2d.semantic_knowledge`: índice de evidências e busca lexical vetorial opcional com PostgreSQL/pgvector. Veja [contrato e implantação](../../../docs/A7_VISUAL_KNOWLEDGE.md). Não é um extrator geométrico nem substitui o catálogo de receitas.

`reference_knowledge` complementa `semantic_knowledge`: geometria de máscaras 24×24 por região, revisão manual e armazenamento opcional de embeddings fornecidos externamente. Os módulos compartilham o banco e o schema `a7_knowledge`, mas usam tabelas distintas; a busca lexical não equivale à aprovação de evidência geométrica.

## Integração de serviços

- [`knowledge_services.py`](knowledge_services.py) — cliente R2, metadados SQL e diagnóstico.
- [`knowledge_services.sql`](knowledge_services.sql) — tabela de referências de objetos.
- [Operação e implantação](../../../docs/A7_KNOWLEDGE_SERVICES.md)

## Importação do acervo

- [`knowledge_import.py`](knowledge_import.py) — plano offline, importação explícita por fonte e recibos.
- [Contrato e operação](../../../docs/A7_KNOWLEDGE_IMPORT.md)

## Reconhecimento visual por exemplares

- [`reference_recognition.py`](reference_recognition.py) — medidas 2D, descritor visual versionado, classificação candidata com validação por família e opção de indexar no pgvector.
- [Contrato e testes](../../../docs/A7_REFERENCE_RECOGNITION.md)

A análise genérica sem layout em [visual_observation.py](visual_observation.py) é usada pela [ingestão de Drive](../../../runtime/DRIVE_RUNBOOK.md). Registra limites de cobertura e distingue geometria de vetores de similaridade.

## Corpus semântico S1

- [semantic_parts.py](semantic_parts.py) — corpus offline de partes explicitamente revisadas e baseline de reconhecimento. [Contrato](../../../docs/A7_SEMANTIC_PARTS.md).

## Piloto visual nativo V2

- [visual_observation_v2.py](visual_observation_v2.py) — recortes em resolução original, candidatos offline. [Contrato](../../../docs/A7_NATIVE_VISUAL_PILOT.md).

- [native_visual_review.py](native_visual_review.py) — revisão de máscara e corpus por famílias. [Contrato](../../../docs/A7_NATIVE_VISUAL_REVIEW.md).

- [source_semantic_parts.py](source_semantic_parts.py) — anotação e reconhecimento de partes originais. [Contrato](../../../docs/A7_SOURCE_SEMANTIC_PARTS.md).

- [source_part_detector.py](source_part_detector.py) — propostas nativas por conectividade e cor. [Contrato](../../../docs/A7_SOURCE_PART_DETECTOR.md).
