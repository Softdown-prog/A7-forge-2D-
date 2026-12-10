# V7.2 — composição por profundidade experimental

Consome a receita frontal congelada V7.1 e reutiliza world_parts,
camera, projected_primitive, fields e render do Dataset Forge
V0.7.4. Sem malha, novo treino ou transformação de PNG.
Cada parte mantém seu suporte e material projetado. A profundidade
por pixel é centro projetado + plano condicional da covariância
+ altura analítica escalada pela variância residual. Para cápsulas,
a superfície é aproximada, não interseção exata de raios com volume.
Empates determinísticos preservam a primeira parte na ordem anatômica.
O maior valor (mais próximo da câmera) vence por pixel.

Valida os mesmos limites de centros/âncoras, primitivas, clipping
e todos os 15 contatos via _contact original antes da composição.
Não altera a silhueta conjunta. Uma parte totalmente oculta é
admitida somente neste compositor experimental, após validar
geometria e contatos; torso totalmente oculto é rejeitado.
Não relaxa assemble nem altera a V7.1, que continua disponível.
Guarda PNG de ordem fixa como diagnóstico, PNG de profundidade,
contagens de visibilidade por parte, contatos e pixels alterados.
Mudança de pixels não comprova qualidade artística. Atlas apenas
com quatro vistas válidas, sem cópias ou espelhamentos exatos.

```sh
python -m visitor_forge_2d.dataset_directional_depth --recipe anatomy-recipe.json --recipe-sha HASH_CANONICO --dataset-checkout /checkout/v074 --output depth-out
```

Código 0 revisão requerida, 3 bloqueado, 2 erro de contrato.
O smoke testa a receita do viajante inferido pelo treino sintético
público; não usa checkpoints privados. Não é paridade com o
compositor anterior (a mudança é intencional), nem integração
com animação, equipamentos, runtime ou corpus. O atlas experimental
não é um job legado V5.2; não cadastrar no Terrania.
V7.3: detalhes de rosto, cabelo e roupa com oclusão consistente.

Continuação: [detalhes V7.3](A7_DATASET_DIRECTIONAL_DETAIL.md).
