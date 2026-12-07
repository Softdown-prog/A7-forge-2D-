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
