# Piloto A7 — composição de arco vazado em Canvas 2D

Escopo independente: A7_ARCH_CORPUS_V1, A7_ARCH_SAMPLE_V1,
A7_ARCH_CANVAS_RECIPE_V1 e A7_ARCH_LAYOUT_MODEL_V1. Não consome nem
altera os 10 mil fundamentos Canvas, GEOMETRY_FIRST de silhuetas,
Dataset Forge, runtime ou outros pesos. CPU NumPy, sem imagens
como entrada, sem rede neural nem serviço externo.

Entrada: largura/altura normalizadas (.28..80), aspecto .65..1.65,
estilo round/pointed/flat (classe de curvatura); pierHint opcional,
preferência autoral de espessura relativa .13..22, sorteada antes do
target e nunca extraída da resposta. Sem seed, coordenadas completas,
máscara ou medidas do alvo nas features. Saída: dois rect e um caminho
fechado com quatro curvas Bézier, linha e closePath, partes identificadas.
O vão é a região não preenchida ligada à base, não uma peça pintada.
O decoder conhece a topologia, centraliza e ancora na base .90.
O modelo não aprende a inventar topologias.

## Protocolo

Professor sintético = regra base + termos não lineares de proporção,
interação estilo/aspecto e ruído independente em cinco parâmetros.
Não é corpus de autoria real. Os três métodos recebem as mesmas entradas:
rules (constantes por estilo e hint), linear (ridge em features lineares),
nonlinear (ridge com termos quadráticos, seno e interações de estilo).
O último aprende pesos, não é uma rede. Baseline linear tem 8 features,
não linear 16, cinco saídas. Ambos ajustam exclusivamente train com
penalidade fixa .001, sem seleção de hiperparâmetros em validation.
O professor usa termos conhecidos, por isso a aproximação é uma
demonstração controlada, não evidência de superar regras otimizadas.

Quatro faixas de aspecto [.65,.90), [.90,1.15), [1.15,1.40), [1.40,1.65]
cruzadas com três classes de curvatura. Células disjuntas (índice 0..3):
- train: (0,round), (1,pointed), (1,flat), (2,pointed), (2,flat), (3,round).
- validation: (0,pointed), (2,round), (3,flat).
- test: (0,flat), (1,round), (3,pointed).
Separação combinatória de classes, não de toda curvatura contínua.
Seeds 729/8101/9913 só no gerador. Fit não lê validation/test; evaluate
não lê test; o CLI deliberadamente não permite avaliação final nesta
versão. A geração verifica a geometria do test, mas não prediz nem avalia
modelos nesse split. Homologação final requer protocolo congelado e
autorização à parte. Hashes da manifestação e do código vinculam pesos.

Mesmas verificações para todos os métodos: coordenadas e limites, contato
positivo dos dois pilares com o topo, abertura à base, largura útil >=20%
da largura externa, área livre >=18% da caixa, separação interna/externa
e monotonicidade, dimensões exatas até 1e-6. Integração por amostragem
de Bézier (65 pontos por segmento) e interpolação; não é certificação CAD.
Rejeições contam como falhas no denominador; erro de abertura 1 em rejeições,
dimensões/área de contato reportadas apenas para válidos (com cobertura).
MAE dos parâmetros é das previsões brutas, antes das regras.
Diversidade = tuplas latentes distintas arredondadas a 4 casas e dispersão
por campo; mede variação entre entradas, não diversidade estocástica
condicional. Topologia/conexões/dimensões são regras do decoder, não
aprendizado. Não afirmar qualidade artística.

## Reproduzir manualmente na VPS (ambiente isolado)

Checkout do PR, Python com NumPy >=2.2 e Pillow já instalados
(extra neural do Forge), sem habilitar worker ou escrever no runtime.
Saída nova e privada; não usar pastas de produção.

~~~sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
OUT=/data/review/arch-pilot-001
mkdir "$OUT"
git rev-parse HEAD > "$OUT/forge-revision.txt"
python -m unittest discover -s tools/visitor_forge_2d/tests -p 'test_arch_composition_training.py' -v
MOD=visitor_forge_2d.arch_composition_training
python -m "$MOD" build --per-cell 80 --output "$OUT/corpus"
C=$(sha256sum "$OUT/corpus/corpus.json" | cut -d' ' -f1)
python -m "$MOD" fit --corpus "$OUT/corpus" --corpus-sha "$C" --output "$OUT/model.json"
M=$(sha256sum "$OUT/model.json" | cut -d' ' -f1)
python -m "$MOD" evaluate --corpus "$OUT/corpus" --corpus-sha "$C" --model "$OUT/model.json" --model-sha "$M" --output "$OUT/evaluation.json"
for METHOD in rules linear nonlinear; do
  python -m "$MOD" sequence --model "$OUT/model.json" --model-sha "$M" --method "$METHOD" --output "$OUT/sequence-$METHOD.json"
  python -m visitor_forge_2d.arch_preview --sequence "$OUT/sequence-$METHOD.json" --output "$OUT/preview-$METHOD.png"
done
python -m "$MOD" compose --model "$OUT/model.json" --model-sha "$M" --method nonlinear --width .64 --height .60 --style pointed --pier-hint .18 --output "$OUT/pointed.json"
(cd "$OUT" && sha256sum *.json *.png forge-revision.txt corpus/corpus.json corpus/train.jsonl corpus/validation.jsonl > SHA256SUMS)
~~~

sequence compara edição com os cinco parâmetros fixos e adaptação
recalculada; base .56x.56, largo .72x.56, estreito .42x.56, alto .56x.72.
Default rules. Nenhum peso promovido, nenhum deploy, não altera VPS.
A execução inicial de build foi rejeitada por limites insuficientes do
professor; os limites foram corrigidos antes do corpus congelado.
O test final recebeu seed distinta e não foi avaliado. Um build que falha
pode deixar diretório parcial: preservar, usar outro caminho, não retomar
automaticamente. A verificação de hashes detecta corrupção, não autoria.
Rodar no ambiente do pacote instalado ainda requer homologação.

## Piloto local efetivamente executado

Python 3.13.5, NumPy 2.3.5, CPU (1 thread BLAS); 7/7 testes em 0,142 s
em cópia isolada dos módulos, não suíte integral. 480 train, 240 validation,
240 test gerados e reservados. 240/240 válidos por método; zero rejeições.
Área de abertura média da referência 52,51%.

| Método | MAE normalizado dos 5 parâmetros | MAE abertura (pontos percentuais) | Abertura média | Tuplas distintas |
|---|---:|---:|---:|---:|
| rules | .071676 | 2.455 | 53.25% | 113 |
| linear | .044192 | 1.775 | 52.73% | 240 |
| nonlinear | .036912 | 1.872 | 52.20% | 240 |

Contato mínimo entre pares, média: .002159/.002301/.002334 da área
normalizada do canvas. Erros médios de largura e altura <1e-9 nos três.
Todos os 24 casos de edição (3 métodos x 4 entradas x 2 modos) válidos.
Não houve vantagem em validade, linear ganhou no erro do vão,
não linear ganhou no erro dos parâmetros sintéticos. Preservar rules
como padrão; avaliar topologias e dados independentes antes de escalar.

SHA256 (artefatos locais, bytes):
- trainer a6c147e2df49f2d7a5cb1264791e1d5222f3add87ad11dc2b6246b1f74f3e4d5
- corpus.json 63cf730d589d7a4e05cd8a117699a534c4c1e95268d171ff6ee163854a0a02e7
- train.jsonl f1e81c97fdb57f9e9c7d4acb989e58f4acec4643435a4c9a663cbaf5c10f6706
- validation.jsonl 24292053cc88b8b96d7f0fcc85f2d7a06e49355a2799518071f0d3c6e94e525f
- test.jsonl (hash registrado na geração, não avaliado) 195ae7c646e19f8f569f3192548fa34fee991be1efdeb010db0a9dc33cd94132
- model.json dd7625f2da05cb942a40c87ec74901ca409d7c2f17234bd70c3c5971212f369f
- evaluation.json d8ad63f625199bb597d95fa03fd0f1c5640c5245f97809b99bf12e3c5a8f2a33
- sequence-nonlinear.json 006e360c3088bb2a8c47402dd7679aba20588d62df59bff63a138eb845ea9302

Hashes de modelo podem variar com versão NumPy/BLAS; comparar métricas
e receitas, não exigir paridade de bytes entre ambientes diferentes.
