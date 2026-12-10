# Composição orgânica V1 — geometria, receita e acabamento

Reúne os treinadores existentes, sem alterar o Dataset. Usa o modelo geométrico V0.8.0 e o renderer 2D de checkout fixado V0.7.8 (já aceito pelo bridge), mais o modelo de acabamento correspondente. Não é integração com renderer nativo independente nem gerador sem referência. Operador fornece máscara binária e parâmetros não estimados; a receita final é validada pelo renderer upstream. Sem recuperação silenciosa. Caso uma receita ou modelo seja recusado, a operação falha sem publicar saída parcial.

Formulário A7_ORGANIC_AUTHOR_INPUT_V1: exatamente schema, profile e authorFields. Exemplo madeira (a largura e o comprimento não podem constar do formulário):

```json
{"schema":"A7_ORGANIC_AUTHOR_INPUT_V1","profile":"wood-v1","authorFields":{"schema":"A7_ORGANIC_WOOD_RECIPE_V1","family":"branch_curved","size":96,"seed":42,"angle":0,"depth":0.3,"bend":0,"detail":0.4,"branches":4,"bark":[100,80,60],"cut":[140,120,90],"light":[0,0,1],"ambient":0.3}}
```

Para foliage-v1, fornecer schema A7_ORGANIC_FOLIAGE_RECIPE_V1, family,size,seed,angle,depth,detail,stem,leaf,vein,light,ambient. Para rock-v1, fornecer schema A7_ORGANIC_ROCK_RECIPE_V1, family,size,seed,angle,depth,roughness,moss_coverage,moss_relief,edge_softness,stone,moss,light,ambient. Campos estimados são exclusivamente os do modelo geométrico. Não derivar campos autorais da receita-alvo em avaliações; usar preset independente congelado. A seed é escolha autoral, não informação aprendida. Apenas famílias de treino oficiais, nunca teste.

```sh
python -m visitor_forge_2d.organic_recipe_composition --form author.json --form-sha HASH_FORM --geometry-model geometry.json --geometry-model-sha HASH_GEOM --surface-model wood-model.json --surface-model-sha HASH_SURFACE --mask reference-mask.png --mask-sha HASH_MASK --dataset-checkout /checkout/v078 --output review-composition
```

Duas receitas completas: learned (parâmetros estimados) e family-mean (média de treino por família). Mesmos campos autorais, renderer, modelo de acabamento e máscara de referência. Cada pasta guarda receita, mapas verificados, PNG candidato, PNG Lambert analítico e recibo. Relatório compara IoU da silhueta com referência, preserva hashes e diferença; não escolhe automaticamente vencedor, não lê RGB alvo, não altera originais. Métrica de um exemplo não é validação independente; avaliação de corpus com preset congelado e contabilidade de rejeições permanece pendente. Sem treinamento, deploy, CI ou promoção nesta alteração.

Continuação: [avaliação de render em lote V1](A7_ORGANIC_RENDER_VALIDATION.md).
