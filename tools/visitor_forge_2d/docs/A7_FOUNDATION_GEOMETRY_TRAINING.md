# Treinador CPU de fundamentos geométricos — V1

Consumidor separado de A7_FOUNDATION_CORPUS_V1 / A7_FOUNDATION_SAMPLE_V1 /
A7_CANVAS_GEOMETRY_V1. Referência do gerador: Dataset Forge
c0c5b13b935b3ea9a9673b776f4b3898dc4e7ddb, a7_dataset/foundation_geometry.py.
Não substitui primitive_geometry_training (A7_GEOMETRY_FIRST_CORPUS_V1).
Não altera nenhum gerador, runtime, serviço ou peso anterior.

Valida SHA256 do corpus e manifestos solicitados, contrato e comandos,
sequência de grupos/famílias/índices, duplicatas internas; fit não abre
validation. Evaluate reabre train como baseline e detecta duplicatas
entre os dois splits em todas as dez famílias. A V1 ajusta quatro famílias
(circle, ellipse, rectangle, cubic). Não aprende as outras seis ainda.
A leitura não prova por si só que o produtor foi a revisão indicada:
verificar o corpus com o gerador fixado antes da homologação real.
A coluna measurements e seeds de origem nunca entram no ajuste ou amostragem.

Distribuições beta marginais ajustadas por momentos em intervalos físicos
do gerador; quatro frequências de sinais dos controles cúbicos. A família
é a única condição; seed PCG64 é exclusivamente de amostragem. Não há rede
neural, imagem, máscara, render, profundidade ou cor. Não aprende correlações
arbitrárias nem topologias novas; o decoder conhece a estrutura das quatro
famílias. Os comandos Canvas são dados JSON editáveis.

## Homologação manual (não produção)

Usar checkout Forge da branch do PR, ambiente virtual com o extra neural
já instalado, checkout confiável e limpo do Dataset no SHA acima, e ZIP
autêntico. Extrair de forma segura numa pasta exclusiva e conferir o hash
do arquivo original fornecido pelo operador. CORPUS deve apontar para
a pasta contendo corpus.json, train.jsonl e validation.jsonl; não inferir
caminho de dentro do ZIP. Obter SHA256 esperado de corpus.json por fonte
confiável, não apenas calcular do arquivo recebido sem comparar.
O verificador upstream valida a sequência determinística exata.

~~~sh
set -euo pipefail
# Preencher quatro caminhos e hash esperado antes de executar.
FORGE=/checkout/Asset-Forge
DATASET=/checkout/Dataset-Forge
CORPUS=/data/foundation-10000
OUT=/data/review/foundation-v1-001
EXPECTED_CORPUS_SHA=HASH_CONFERIDO_PELO_OPERADOR
test "$(git -C "$DATASET" rev-parse HEAD)" = c0c5b13b935b3ea9a9673b776f4b3898dc4e7ddb
test -z "$(git -C "$DATASET" status --porcelain)"
test "$(sha256sum "$CORPUS/corpus.json" | cut -d' ' -f1)" = "$EXPECTED_CORPUS_SHA"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
(cd "$DATASET" && python -m a7_dataset.foundation_geometry verify --corpus "$CORPUS" --split train && python -m a7_dataset.foundation_geometry verify --corpus "$CORPUS" --split validation)
cd "$FORGE"
python -m unittest discover -s tools/visitor_forge_2d/tests -p 'test_foundation_geometry_training.py' -v
mkdir "$OUT"
git rev-parse HEAD > "$OUT/forge-revision.txt"
python -m visitor_forge_2d.foundation_geometry_training fit --corpus "$CORPUS" --corpus-sha "$EXPECTED_CORPUS_SHA" --output "$OUT/model.json"
MODEL_SHA=$(sha256sum "$OUT/model.json" | cut -d' ' -f1)
python -m visitor_forge_2d.foundation_geometry_training evaluate --corpus "$CORPUS" --corpus-sha "$EXPECTED_CORPUS_SHA" --model "$OUT/model.json" --model-sha "$MODEL_SHA" --seed 8103 --output "$OUT/evaluation.json"
for FAMILY in circle ellipse rectangle cubic; do
  python -m visitor_forge_2d.foundation_geometry_training sample --model "$OUT/model.json" --model-sha "$MODEL_SHA" --family "$FAMILY" --seed 2026 --count 8 --output "$OUT/$FAMILY.json"
done
(cd "$OUT" && sha256sum *.json forge-revision.txt > SHA256SUMS)
~~~

Registrar versões Python/NumPy; não comparar reproducibilidade byte a byte
entre versões diferentes sem teste. As saídas são exclusivas. Treino local,
sem deploy ou promoção. O hash interno do código do treinador é verificado
ao carregar modelo, além do hash externo do arquivo. Saídas de pesos
permanecem privadas e candidatas.

## Avaliação

Ajuste usa apenas train. Comparação em validation congelado: N amostras por
método/família igual a N de validação. Baseline analítico forte (uniforme
nos mesmos intervalos conhecidos, grupos cúbicos equiprováveis);
reamostragem com reposição do treino. Medir válidos, degenerados, fora
do canvas, únicos, coincidências exatas com treino, KS marginal,
MAE de 101 quantis e desvios-padrão, por escala/centro/aspecto/área,
curvatura de círculo/elipse e curvatura Bézier em 65 pontos paramétricos.
Retângulo não recebe curvatura contínua falsa. Orientação elíptica
avaliada por seno/cosseno do ângulo duplo. KS menor é mais próximo
marginalmente; não mede dependência conjunta nem qualidade artística.
Nenhum teste oficial, seleção de hiperparâmetros em validation, ou
aprovação automática.

## Piloto local (fixture sintética, não ZIP original)

ZIP de 10 mil não estava disponível nesta conversa. Fixture de teste
independente, construída com o envelope do corpus e intervalos das
quatro famílias; NÃO é replay oficial do gerador.
2.000 linhas train (200/família) + 500 validation (50/família).
Ajuste de 800 programas das quatro famílias; 7 testes unitários passaram.
Python/NumPy do ambiente local, NumPy 2.3.5; uma thread BLAS.

| Família | Válidos aprendidos | Únicos | KS médio aprendido | Analítico | Reamostragem |
|---|---:|---:|---:|---:|---:|
| circle | 50/50 | 50 | .2080 | .2160 | .2560 |
| ellipse | 50/50 | 50 | .1956 | .1933 | .2000 |
| rectangle | 50/50 | 50 | .1400 | .1280 | .1520 |
| cubic | 50/50 | 50 | .1300 | .1425 | .1675 |

200/200 válidos, sem coincidência exata com treino, mas baseline analítico
ganha em elipse e retângulo. Não declarar superioridade nem aprendizagem
artística. Métricas do piloto não comprovam compatibilidade byte a byte
com corpus original. Hashes do piloto local:
- corpus.json 8c59812f0e58afaf39d81549463b59e678ab01b6c2cd712bfbaf1ac30d5fc684
- train.jsonl d5f902dd01b6053fcaed9c438455d2c7c2bd018079da2a1d4422b7dc9d9aedaf
- validation.jsonl cd249451c7f7106ed3a2490c6e6f9b1bd537bd13a1457325a5deea2bca260388
- trainer.py 785e2443f6254c80b5fa4fa23eab213bc2d74eba3f9ec38c4153844502a584ac
- model.json 483acd9c9d263a828e617ef7cc3b874b8a8ce669bce8c650255bee471e60320e
- evaluation.json e7c36427726e85b6344c88d19277b3c61da6d4369c434a3ad8a675244abdb659

Reprodução do piloto local: importar fixture do arquivo de teste,
n=50, train=(729,730,731,732), validation=(8101,), executar os mesmos
comandos fit/evaluate/sample, sem usar o verificador upstream para
esta fixture sintética. Não enviar corpus ou pesos do operador ao GitHub.
