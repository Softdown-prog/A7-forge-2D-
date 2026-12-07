# A7 — módulo independente de projéteis

O pacote effects.projectiles usa rasterização analítica em CPU, com silhuetas,
iluminação de superfícies arredondadas e transparência parcial. Não é uma
malha 3D nem uma simulação de física; não importa o motor de personagens.
Os três pilotos são flecha, tiro estilizado e orbe mágico, em receitas
independentes. A arte ainda precisa de aprovação.

Contrato A7_PROJECTILE_V1: assetId, kind (arrow/shot/orb), size (32–128),
frameCount (4–16), frameDurationMs (20–250), baseColor e accentColor (RGB8).
As folhas usam oito direções em ordem E, SE, S, SO, O, NO, N, NE,
quadros da esquerda à direita e pivô central. A posição no mundo é responsabilidade
do jogo. Não há colisão, dano ou alteração em Terrania.

Exportação RGBA8888 e RGB565 simulado em PNG RGBA com alfa8 preservado,
até 1.000.000 bytes por folha visual, manifesto e cópia da receita.
O compartilhamento limita-se ao conversor de cor e ao exportador de efeitos.
Magias de área e rastros de espada serão outros módulos, não tipos de personagem.

Exemplo na raiz do repositório (pacote instalado):

```sh
python -m visitor_forge_2d.effects.projectiles --recipe tools/visitor_forge_2d/examples/projectile_orb.json --output out/projectile-orb
```

Testes de contrato, transparência, direções, animação e orçamento; Playwright
desktop e Pixel 7 emulado publica folhas e capturas em a7-browser-review.
Não depende de CH Blender.
