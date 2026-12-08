# Animações volumétricas por poses — V1

O motor usa a declaração de rig da receita, quando presente. A receita de
movimentos é separada da geometria.

O contrato `A7_VOLUME_CLIP_V1` usa ID ASCII, `loop` booleano, 4 a 32 quadros,
duração de 20 a 1.000 ms por quadro em múltiplos de 10, `groundParts` com os IDs
das peças de apoio e chaves com tempo normalizado de 0 a 1 e rotações XYZ em graus.
Juntas omitidas retornam à pose neutra. Rotações FK são interpoladas por eixo com
smoothstep. Loops exigem extremos iguais e exportam todos os quadros até, mas sem
incluir, a fase 1. Ações não cíclicas incluem ambos os extremos.

Os recursos opcionais de cadeias, apoio dos pés, encaixes de equipamentos e
validação técnica estão no [contrato de IK e contatos](A7_VOLUME_IK.md).

Piloto: idle (8 quadros, 150ms), attack (10, 90ms), defend (10, 110ms)
e death (10, 120ms). Defesa é pose visual de guarda com sabre, sem escudo.
Morte é queda rígida, não desmembramento. Ataque e defesa retornam ao repouso.

```sh
python -m visitor_forge_2d.volume_animation_preview --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json --clips tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.clips.json --output out/pirate-actions
```

O render CPU exporta PNGs transparentes, quatro linhas S/E/N/W projetadas
individualmente e um GIF de revisão 2×2. O CI gera as quatro ações V3 a 72 px
em `a7-browser-review/actions-v3`. A caminhada V3 e a revisão comparativa
de caminhada e corrida V4 têm cenários em Playwright. A aprovação visual
dos movimentos e a integração CH Blender/Terrania continuam pendentes.
