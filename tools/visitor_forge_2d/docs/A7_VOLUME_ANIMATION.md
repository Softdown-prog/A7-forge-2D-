# Animações volumétricas por poses — V1

O motor de timeline aceita qualquer Rig e malha compatível. A CLI de prévia
usa por enquanto o adaptador rígido do pirata. O modelo V3 e a caminhada
anterior não são alterados. A receita de movimentos é independente da receita
de geometria, para que agentes possam editar poses sem redesenhar o asset.

Contrato A7_VOLUME_CLIP_V1: id ASCII, loop booleano, 4..32 quadros,
duração 20..1000 ms por quadro (múltiplos de 10), groundParts (IDs de peças
para apoio vertical), keyframes com tempo normalizado estritamente crescente
de 0 a 1 e rotações XYZ em graus. Juntas omitidas retornam à pose neutra.
Interpolação smoothstep por eixo, não quaternions. Loops exigem extremos
iguais e não duplicam o quadro final. Ações não cíclicas incluem ambos
os extremos. Não há fixação horizontal, IK, colisão, eventos de dano,
simulação física, rig genérico em JSON ou aprovação automática.

Piloto: idle (8 quadros, 150ms), attack (10, 90ms), defend (10, 110ms)
e death (10, 120ms). Defesa é pose visual de guarda com sabre, sem escudo.
Morte é queda rígida, não desmembramento. Ataque e defesa retornam ao repouso.

```sh
python -m visitor_forge_2d.volume_animation_preview --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json --clips tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.clips.json --output out/pirate-actions
```

Exporta PNGs transparentes, spritesheet com 4 linhas S/E/N/W e GIF de
revisão 2x2 sobre fundo opaco. Não espelha direções. Os quatro movimentos
são gerados no CI em a7-browser-review/actions-v3, a 72 px para revisão.
A caminhada V3 permanece no Playwright. O novo teste de exportação usa
o render CPU, não é um teste de interação de navegador dos novos movimentos.
A aprovação visual dos movimentos e integração CH Blender/Terrania
continuam pendentes. Paleta V3 aprovada pelo responsável, sem promoção automática.
