# Máscaras procedurais A7 — V1

A especificação A7_VOLUME_MASK_SPEC_V1 é um JSON separado da receita,
com slots semânticos e IDs de peças. Todo objeto pertence a exatamente
um slot. Os grupos de material são derivados automaticamente da receita,
independentemente dos slots. O piloto usa 7 slots e 16 materiais do pirata V3.
Nenhuma cor, geometria ou animação original é alterada.

```sh
python -m visitor_forge_2d.volume_masks --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json --spec tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.masks.json --output out/pirate-masks
```

Cada direção tem beauty RGBA, mapa de IDs RGB (R+256*G, B=0,
0=fundo), máscaras PNG L de 8 bits (0=fundo, 255=peça visível) por
slot e material. Os pixels vêm do mesmo teste de profundidade da beauty,
logo regiões ocultas não entram. Cada família particiona o alfa da imagem
nativa. O mapa de IDs é categórico: não interpolar, aplicar conversão de cor
ou suavizar. V1 exige supersample=1, sem cobertura subpixel.

masks.json mapeia códigos, IDs de objetos, materiais e grupos; model.obj e
model.mtl mantêm nomes. O CH Blender poderá reconstruir máscaras na câmera
final usando esses IDs e grupos, sem desenhá-las manualmente. Os PNGs da
CPU são referência, não uma máscara universal para câmeras diferentes.
Não foi implementada a importação no CH Blender nem a exportação automática
de todos os quadros animados; view_masks aceita uma malha já posada.
Troca real de roupas requer geometria de roupa alternativa, não só máscaras.
A nomenclatura de slots é provisória e ainda deve ser mapeada ao Terrania.

A suíte valida oclusão, partição do alfa, código 256, entradas inválidas e
exportação em quatro direções. O CI inclui os PNGs em
a7-browser-review/masks-v3. Nenhuma promoção automática para jogo.

## Consolidação do PR #143

O contrato existente A7_VOLUME_MASK_SPEC_V1 permanece compatível.
Campos opcionais: assetId (deve coincidir com a receita), regions (partição
anatômica) e equipmentSlots (partição de equipamento). Cada família adicional
deve cobrir todas as peças exatamente uma vez, independentemente das demais.
O piloto V3 preserva os sete slots originais e 16 materiais; acrescenta 12
regiões e oito grupos de equipamento, incluindo chapéu, bandana, casaco,
faixa, cinto, botas, corpo e arma. São 43 máscaras por direção, 172 no total.
Os novos PNGs ficam nas pastas regions/ e equipmentSlots/ de cada direção;
o manifesto mantém os caminhos e grupos existentes. O mesmo mapa de IDs
é usado por todas as famílias, inclusive quando materiais têm RGB idêntico.
O QA de animação existente valida todas as partições presentes, mas ainda
exporta apenas as folhas de slots originais. O batch estático reutiliza
automaticamente todas as novas famílias. Não há nova integração Blender.

Atualização: `volume_color_qa` agora exporta todas as famílias e o mapa de IDs por ação; `volume_color_batch --clips` usa a mesma exportação e verifica a identidade das máscaras entre variantes. A limitação anterior de exportar apenas os slots no QA foi removida.
