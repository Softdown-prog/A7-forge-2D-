# A7 — módulo de magias de área

O módulo effects.area_spells é independente dos personagens e dos projéteis.
Compartilha somente o exportador de efeitos e a conversão de cores.
Primeiros pilotos: onda de fogo, explosão de gelo e círculo arcano.
A rasterização analítica em CPU simula uma projeção elíptica no chão.
Não há malha 3D, Blender, colisão, dano ou integração com Terrania.

Contrato A7_AREA_SPELL_V1: assetId, kind (fire/frost/arcane), size (48–128),
frameCount (6–16), frameDurationMs (20–250), radius (.35–.82),
groundAspect (.45–.85), baseColor e accentColor (RGB8).
radius é uma fração do semitamanho do quadro; groundAspect comprime o eixo
vertical. A receita é imutável durante a renderização. Os efeitos são
centrados e isotrópicos em relação à direção do personagem: uma linha
center, pivô central, sem duplicar folhas por direção.
Primeiro e último quadros transparentes; loop=false.
A duração de reprodução é frameCount * frameDurationMs.
A escala em tiles e as regras de combate são responsabilidade do jogo.

Exportação PNG RGBA8888 e RGB565 simulado com alfa8 preservado,
limite de 1.000.000 bytes por folha visual e manifesto com âncora groundCenter.
O manifesto não representa área de dano. As três receitas iniciais
usam 96 px, 12 quadros e 75 ms por quadro.

```sh
python -m visitor_forge_2d.effects.area_spells --recipe tools/visitor_forge_2d/examples/area_spell_fire.json --output out/area-fire
```

Testes verificam independência de cor e cobertura, ausência de corte,
quadros inicial/final vazios, orçamento e decodificação real no Chromium.
As prévias serão publicadas pelo Playwright desktop e Pixel 7 emulado
em out/browser-review/area-spells. Aprovação visual permanece pendente.
Rastros de espada serão um terceiro módulo independente.
