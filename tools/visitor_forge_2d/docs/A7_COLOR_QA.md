# QA #144 — profundidade de cores e desempenho

A7 já usa RGB de 8 bits por canal e PNG RGBA8 (32 bits por pixel,
incluindo alfa), sem paleta indexada. Os GIFs de revisão é que são
limitados a 256 cores por quadro. RGB565 permite 65.536 combinações RGB,
mas é uma redução frente ao RGB888 atual, não uma melhoria.
PNG não tem um modo nativo RGB565; a opção experimental quantiza
5/6/5 e mantém o contêiner RGBA8 e alfa original. PNG de 16 bits por canal
é outra coisa. Nenhum padrão de exportação existente é alterado.

O QA usa as mesmas poses, iluminação, câmera e materiais V3.
Para cada ação, gera três spritesheets com quatro linhas independentes:
PNG indexado (255 cores opacas + transparência), RGB565 em RGBA8,
e RGBA8888 original. Também exporta sete máscaras de slot sincronizadas
e valida a cobertura dos materiais e slots em cada quadro.
A resolução 112 é a dimensão do quadro, não altura do personagem.

```sh
python -m visitor_forge_2d.volume_color_qa --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.json --clips tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.clips.json --spec tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_03.masks.json --output out/color-qa
```

Playwright Chromium desktop e Pixel 7 emulado: decodifica PNG, verifica
alfa e máscaras, desenha os quadros via Canvas 2D e usa requestAnimationFrame
para observar a reprodução. Registra bytes reais, erro médio RGB comparado
ao original, cores visíveis distintas, tempos de fetch e decode, submissão
de drawImage e intervalos de apresentação. Não mede tempo de GPU, FPS do
Terrania, RAM real do dispositivo, nem rede CDN. Memória RGBA é estimativa
de tamanho decodificado; o emulador usa o hardware do runner.
Teto de 1.000.000 bytes por spritesheet é testado; soma por conjunto de cinco
ações também é reportada, separada dos arquivos de QA e das máscaras.
A decisão final sobre orçamento de um personagem completo deve considerar
a soma, e não cada folha isolada.

Artefato a7-browser-review/color-qa inclui JSON de métricas, PNGs reais e
screenshots das cinco ações. Não usa GIF para julgamento de cor.
Não altera iluminação, Blender ou jogos; valida o formato antes da etapa
de refinamento gráfico e da homologação no celular físico. Aprovação
visual do usuário continua necessária.
