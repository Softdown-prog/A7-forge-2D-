# Treinador geométrico orgânico V1 — CPU

Consumidor exclusivo do corpus intra-domínio Dataset V0.8.0 [887f03f](https://github.com/Softdown-prog/A7-dataset-/tree/887f03f0b868ffcd46a42c69f5bc82c488b8119f). Não altera o Dataset, não mistura protocolo OOD e não lê famílias de teste. O input observado de família/canvas sozinho não identifica parâmetros individuais: o treinador usa uma máscara binária explicitamente fornecida, com descritor de ocupação 8×8. Não usa seed, receita alvo, albedo ou RGB como features. Verifica imagem RGBA apenas para conferir o alfa e hash. O corpus deve passar pelo verificador upstream; o consumidor valida cronograma, proveniência, hashes de manifesto, máscaras e imagens selecionadas, não re-renderiza todos os mapas.

Três perfis independentes, regressão ridge por família em NumPy; normalização por limites autorais. Acumula matrizes pequenas por amostra. Madeira: largura/comprimento. Folhagem: extensão, largura/comprimento da folha, contagem de ramos e folhas por ramo. Rocha: raios e irregularidade. Orientação, seed, luz, cores, profundidade e detalhes não inferidos. Parâmetros correlacionados, simetria e partes ocultas podem tornar estimação ambígua. Não recupera topologia exata nem gera a máscara. Contagens são arredondadas explicitamente; fora de domínio numérico há rejeição, não clamp.

```sh
python -m visitor_forge_2d.organic_geometry_training fit --profile foliage-v1 --corpus out/organic-domain --corpus-sha HASH --output geometry-foliage.json
python -m visitor_forge_2d.organic_geometry_training evaluate --model geometry-foliage.json --model-sha HASH_MODELO --corpus out/organic-domain --corpus-sha HASH --output geometry-validation.json
python -m visitor_forge_2d.organic_geometry_training predict --model geometry-foliage.json --model-sha HASH_MODELO --family rounded_shrub --mask source-mask.png --mask-sha HASH_MASCARA --size 96 --output proposal.json
```

Treino lê somente train/samples.jsonl; validação lê somente validation/samples.jsonl e exige mesma identidade do corpus, grupos disjuntos e IDs/raster sem duplicação com o treino. Relatório MAE normalizado bruto por família (inclui rejeições), baseline de média de treino por família, contagens aceitas/rejeitadas, MAE dos parâmetros decodificados aceitos e macro-MAE. Métricas não comprovam qualidade visual, desempenho OOD ou capacidade generativa. O modelo guarda IDs e hashes para bloqueio de vazamento, não imagens. Limite de 100 mil linhas por split e manifesto 512 MiB; sem carregamento de mapas em massa. A CLI exporta uma proposta parcial, não uma receita completa. Nenhum checkpoint promovido, treino executado, CI acionado ou alteração VPS nesta edição.

Próximo: compositor de receita com campos restantes autorais, validação no renderer 2D e comparação de IoU de silhueta em validação. O modelo não substitui o treinador de acabamento nem os contratos upstream. A geração sem máscara depende de condição mais informativa ou modelo gerativo explícito.

Continuação: [composição de receitas e renderização V1](../A7_ORGANIC_RECIPE_COMPOSITION.md).
