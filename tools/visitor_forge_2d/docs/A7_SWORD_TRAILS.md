# A7 — módulo independente de rastros de espada

effects.sword_trails desenha arcos de corte em CPU, sem importar personagens,
projéteis ou magias de área. Usa somente o exportador comum e o conversor RGB565.
Pilotos: aço, fogo e energia. A aparência é procedural, não um render de malha
3D. Não altera Terrania, Lan House Simulator ou CH Blender.

Contrato A7_SWORD_TRAIL_V1: assetId, kind (steel/fire/energy), size (48–128),
frameCount (6–16), frameDurationMs (20–250), radius (.40–.72), thickness
(.06–.20), sweepDegrees (45–160), trailFraction (.25–.85), clockwise (bool),
baseColor/accentColor (RGB8). Radius e thickness são frações do semitamanho
do quadro. Sweep representa a abertura total do golpe; trailFraction é a
fração do arco que permanece visível atrás da ponta. Clockwise controla
o sentido do giro em coordenadas de tela (x direita, y baixo).
A receita controla geometria visual e cor, não o dano ou a colisão.

Oito linhas E/SE/S/SO/O/NO/N/NE, quadros da esquerda à direita. Pivô no centro
do ator; a escala e sincronização com a animação da arma ficam a cargo
do jogo. Primeiro e último quadros vazios, loop=false. Não é ainda um
rastro amostrado a partir da posição real da lâmina ou do rig.

Três pilotos com 80 px, 10 quadros, 55 ms por quadro (550 ms).
Exporta RGBA8888 e RGB565 simulado em PNG RGBA com alfa8, manifesto e
receita; até 1.000.000 bytes por folha visual. A troca de cores preserva
a cobertura alfa. O brilho, o perfil do arco e a dissipação são procedurais.

```sh
python -m visitor_forge_2d.effects.sword_trails --recipe tools/visitor_forge_2d/examples/sword_trail_steel.json --output out/sword-trail
```

Testes verificam contrato, pivô, direção, sentido do giro, transparência,
limites e reprodução única. Playwright compara RGBA/RGB565 no Chromium
desktop e Pixel 7 emulado e publica capturas em out/browser-review/sword-trails.
A aprovação artística e a integração em jogo permanecem pendentes.
