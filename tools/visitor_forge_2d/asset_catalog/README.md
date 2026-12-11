# Catálogo de assets e fronteiras de conhecimento

Inventário de navegação `A7_ASSET_INVENTORY_V1`, fase 06, baseado na árvore Git de `c03e5cafbea2c70fda379aa91472ea97258da34f`. **332 arquivos não Markdown** em nove raízes de dados, estudos e ferramentas de revisão. Não é um catálogo de sprites aprovadas nem manifesto de treinamento. Cada caminho aparece uma vez; nenhuma receita, imagem, perfil ou fixture foi copiada ou movida.

| Escopo | Arquivos |
|---|---:|
| historical | 78 |
| legacy_lhs | 1 |
| shared_candidate | 93 |
| terrania | 160 |

- [Conhecimento compartilhado](shared/README.md): contratos genéricos e mapa de conceitos, sem pixels.
- [Projetos](projects/README.md): perfil, receitas, referências e evidência específica do Terrania.
- [Exemplos e estudos](examples/README.md): candidatos, históricos, arte e fixtures.
- [Inventário TSV](inventory.tsv): path relativo à raiz Forge, scope, family, kind e use. Rótulos de navegação conservadores, não validade semântica, aprovação de treinamento ou condição de executor.
- [Verificador](check_inventory.py): somente leitura de caminhos rastreados; rejeita falta, duplicidade, classificação inválida e entradas de treino/produção. Não lê conteúdo de imagens nem valida contratos de receita.

## Atualização

Na raiz do repositório, após adicionar/remover arquivos rastreados:
```sh
python3 tools/visitor_forge_2d/asset_catalog/check_inventory.py
```
Atualizar a linha correspondente no TSV junto com o asset. A comparação usa o index Git, não arquivos ignorados ou não rastreados. Markdown e .gitignore não entram na cobertura. Não colocar acervos externos, pesos, saídas de render ou dados privados no catálogo. O manifesto lista caminhos e usos, não hashes de conteúdo: os catálogos originais preservam a proveniência e os hashes específicos.

Os caminhos antigos são contratos de consumidores (Docker, CLI, testes e referências relativas). Esta fase cria fronteiras e índices físicos novos, não realoca dados dependentes de caminhos. Antes de qualquer realocação, auditar consumidores e preservar hashes e recibos.
