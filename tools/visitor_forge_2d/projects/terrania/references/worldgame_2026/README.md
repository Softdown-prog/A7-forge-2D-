# Terrania — Worldgame, acervo anterior ao navegador

Fonte: [Softdown-prog/2d2 @ a2ad28e](https://github.com/Softdown-prog/2d2/tree/a2ad28e6acec3e905d36a331c7b7a47dde54464c), 30/08/2026. O proprietário identificou esse projeto C++20/SDL3 como início do Terrania. Este catálogo é exclusivo do workspace Terrania. Não modifica fonte, motor genérico, Dataset Forge, CH Blender ou jogo atual.

## Inventário verificado

- 535 caminhos PNG, 521 blobs distintos, 14 caminhos redundantes por identidade exata do blob Git.
- 29 índices por subfamília, com caminho, tamanho em bytes, hash Git e metadado homônimo quando presente.
- 84 entradas do manifesto histórico, 12 referências no mundo, 17 arquivos de metadados de animação indexados. Foram lidos dois desses arquivos (herói a pé sul e montado leste), além de dois metadados estáticos (arbusto e ruína).
- Referências por caminho e revisão fixa, sem copiar PNGs. Hash Git não demonstra igualdade de pixels decodificados. Contagem de arquivos não equivale a exemplos independentes.

Arquivos: [catalog.json](catalog.json), [metadata.json](metadata.json), [calibration.json](calibration.json), índices em indexes/. O manifesto histórico é parcial. Preservar metadados declarados e não deduzir dados ausentes.

## Adaptação ao Terrania atual

README antigo declara visão 90°, perfil atual declara elevation 28°. Manter perfil atual, humanoides 96px, quatro direções, orçamento e aprovação visual. Não copiar câmera, frame ou grid antigos automaticamente. Os dados orientam proporções, âncoras, materiais, vegetação e alinhamento temporal. Diagonais montadas históricas não impõem oito vistas ao jogo atual.

Próximo ensaio: abrir PNGs fixados, confirmar transparência, calcular bounding boxes alpha, paletas, contornos e âncoras normalizadas. Medir bordas/encaixe de terrenos e continuidade de frames. Utilizar somente para calibração de receitas originais do Terrania. Não inferir profundidade oculta ou semântica de material como verdade. Não usar pixels históricos para treino genérico nem promover arte. Confirmar proveniência e autorização para futura reutilização. Nenhum PNG decodificado ou visualmente revisado nesta entrega; não houve render nem treino.

O [acervo legado de 16 referências](../legacy/README.md) permanece independente. Não somar contagens sem deduplicação.

## Primeira extração raster

Veja [pixel_evidence/README.md](pixel_evidence/README.md) e [índice](pixel_evidence/index.json): piloto com decodificação de PNGs e medidas reais. A declaração anterior de ausência de decodificação refere-se apenas ao commit de inventário.
