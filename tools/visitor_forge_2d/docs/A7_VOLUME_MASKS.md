# Máscaras procedurais — V1

A receita de geometria não muda. O manifesto auxiliar A7_VOLUME_MASKS_V1
associa cada peça a exatamente uma região e um slot, e os materiais já
existentes definem uma terceira partição. Não utiliza reconhecimento de
cor, nem depende de criar uma máscara manual no Blender.

O piloto pirata V3 mapeia as 76 peças, 12 regiões, 8 slots (body, hat,
bandana, coat, sash, belt, boots, weapon) e 16 materiais.

```sh
python -m visitor_forge_2d.volume_masks --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json --masks tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.masks.json --output out/pirate-masks
```

Cada vista independente S/E/N/W produz beauty.png RGBA, part_ids.png RGB
(ID = R + 256*G, B=0, fundo=0), máscaras L8 por região/slot/material e
masks.json com nomes de objetos iguais aos IDs exportados pelo OBJ.
Apenas a superfície visível de cada peça entra na máscara: o mesmo teste
de profundidade do beauty decide a propriedade do pixel, inclusive quando
dois materiais possuem a mesma cor. Sem espelhamento.

A primeira versão usa rasterização 1x, máscaras binárias sem antialias.
Não deve ser misturada com beauty de resolução ou câmera diferente.
export_view aceita malha posada; a CLI e o piloto CI exportam pose estática.
Ainda não exporta todas as animações com máscara nem cria roupa alternativa,
não usa UV, e não executa importação ou renderização no CH Blender.
O consumidor Blender deverá usar objectNames/grupos para atribuir índices
ou materiais e renderizar seus próprios passes na mesma câmera; os PNGs
da CPU são referência, não garantia de correspondência pixel a pixel.
O próximo lote implementará variantes de materiais e integração em batch.
