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

## Extração em lote e comparação — V1

O script local `archive_review.py` lê os blobs Git da revisão fixa, não os arquivos
editáveis do checkout. Deduplica por SHA1 do blob e registra duplicatas de RGBA
decodificado, preservando todos os aliases. Usa Pillow, sem acesso ao banco,
MCP, rede, pesos ou jogo. Não copiar a saída massiva ao Git.

```sh
# A partir desta pasta, com Pillow já instalado e o repositório 2d2 local.
python archive_review.py extract --source /caminho/2d2 --output /caminho/review-rocks --group nature/rocks
# Sem --group, cobre o catálogo inteiro (535 caminhos, 521 blobs).
python archive_review.py extract --source /caminho/2d2 --output /caminho/review-all
python archive_review.py compare --reference pixel_evidence/rock.json --candidate /caminho/candidate.png --candidate-revision SHA_COMPLETO --output /caminho/comparison.json
python -m unittest test_archive_review.py
```

Resultados por blob incluem RLE, RGBA SHA256, cores e ocupação 24×24.
Falha de leitura/identidade interrompe; falhas de decodificação são registradas
e a CLI retorna 3 se incompleto. Comparação de ocupação normalizada usa apenas
bins comuns e não informa IoU para fundo opaco. Não interpretar como equivalência
artística: origem, escala absoluta, orientação e câmera podem divergir.
Não medir folhas isoladas contra arbustos completos como se fossem a mesma classe.

[Baseline procedural V0.7.5](procedural_baseline_v1.json): folha real do CI
48603255283, hash conferido, seis candidatos de treino. Pedras e folhas são
reconhecíveis, mas ainda simplificadas em relação às referências. A folha tem
fundo opaco; comparação quantitativa exige PNG original transparente individual.
Não houve execução do lote histórico completo nesta sessão; o conector forneceu
o artefato de CI, mas não um checkout local do 2d2. Testes adicionados,
execução local/CI pendente. Preservar política manual vigente.
