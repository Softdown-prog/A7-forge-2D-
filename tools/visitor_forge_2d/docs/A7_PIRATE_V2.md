# Pirata volumétrico — revisão 02

A receita e a ficha 01 são preservadas integralmente. A revisão 02 é uma
derivação explícita da ficha existente, não uma biblioteca de componentes.

- 50 → 76 peças; mesma câmera, paleta original preservada.
- Coxas e canelas separadas, pivôs de joelho, solas, pescoço, cotovelos,
  três detalhes de dedos por mão, punhos, fivelas, costuras e frisos do chapéu.
- Novos materiais de junta óssea, costura e sola; mesmos parâmetros de luz.
- O ciclo V2 flexiona o joelho da perna que avança e compensa o tornozelo;
  ajusta a altura pelo ponto mais baixo da geometria das botas/solas.
  Isso não garante fixação horizontal de pés nem cinemática inversa.
- O rig mantém compatibilidade com a receita 01 e a mesma empunhadura.
  A receita 02 não substitui assets em jogo nem aprova arte.

```sh
python -m visitor_forge_2d.volume_design_form check --form tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_02.form.json
python -m visitor_forge_2d.volume_walk_preview --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_02.json --output out/pirate-v2 --size 112
```

O Playwright usa a revisão 02, gera PNGs e GIFs reais no artefato
a7-browser-review/walk-v2. Os testes unitários também preservam a caminhada
da revisão 01. A aprovação visual, cinemática inversa, ataque e exportação
do rig para CH Blender são etapas distintas ainda pendentes.
