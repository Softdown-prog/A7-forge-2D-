# Conhecimento compartilhado — fronteira com projetos

O conhecimento reutilizável é o contrato de intenção e partes, geometria, relações, materiais e composição, não uma cópia das imagens ou receitas de um jogo. Use [grafo de assets](../../docs/A7_ASSET_GRAPH.md), [adaptadores](../../docs/A7_ASSET_GRAPH_ADAPTERS.md), [motor 2D](../../src/visitor_forge_2d/drawing_2d/README.md), [aprendizado](../../src/visitor_forge_2d/learning/README.md) e [inferência](../../src/visitor_forge_2d/inference/README.md). Esses são os originais; não criar outro executor ou modelo por categoria.

## Hipóteses de transferência

Derivação somente das tags manuais de [catalog.tsv](../../projects/terrania/references/unified_asset_study/catalog.tsv) (31 linhas de referência, 34 conceitos, 18 em mais de uma categoria). Não contém imagens, coordenadas de regiões, nomes de fontes ou targets. Contagens descrevem anotações correlacionadas, não amostras independentes nem evidência de generalização. Não é vocabulário congelado nem corpus treinável.

| Conceito | Categorias anotadas | Referências |
|---|---|---:|
| boundary_attachment | armor, creature, natural_object, weapon | 12 |
| branching | creature, effect, natural_object, weapon | 8 |
| crystal | armor, creature, effect, weapon | 8 |
| cutout | clothing, creature, weapon | 8 |
| emission | armor, creature, effect | 5 |
| facets | armor, creature, effect, weapon | 11 |
| foliage | armor, clothing, creature, natural_object, weapon | 9 |
| layering | armor, clothing, creature, effect, weapon | 30 |
| mass | creature, natural_object | 13 |
| metal | armor, clothing, creature, weapon | 12 |
| ornament | armor, clothing, creature, weapon | 15 |
| pattern | armor, clothing, creature, natural_object | 11 |
| pendant | clothing, weapon | 6 |
| scales | armor, creature, weapon | 6 |
| tapered_curve | creature, effect, natural_object, weapon | 17 |
| wear | armor, clothing, creature | 6 |
| wood | armor, creature, natural_object, weapon | 8 |
| wrap | armor, clothing, creature, effect, weapon | 12 |

Para adicionar capacidades, reutilizar o motor exato e aprender apenas decisões ausentes da intenção. Avaliar combinações retidas, baselines determinísticos, validade geométrica e revisão visual independente. O material específico do Terrania continua no projeto; não promover tags, imagens, recortes ou receitas para treino sem revisão de origem e autorização.
