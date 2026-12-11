# Treinador geométrico de primitivas 2D V1

Consumidor independente do A7_GEOMETRY_FIRST_CORPUS_V1 do Dataset V0.8.8 fixado em 47def8bd88581cc68616ea371b74d3767042c1f2. Somente perfil extended, seis famílias oficialmente train: ellipsoid (círculos/elipses), capsule, bevel (retângulos/quadrados de suporte), diamond, hexagon e cross. Não lê famílias reservadas cone/scallop/ring/crescent. Triângulos, arcos, formas livres, centros deslocados e montagem de objetos exigem etapa posterior. Não altera Dataset nem renderer de produção.

A entrada de ajuste é programa geométrico original, sem PNG/RGB; reproduz suporte binário 2D por fórmula correspondente ao upstream. A versão V1 aprende classificação por regressão ridge multiclasse e regressão por família sobre ocupação 12x12 e momentos de segunda ordem. Saídas raios e ângulo circular (cos 2a/sin 2a); famílias com simetria de troca de eixos usam representação canônica. Ambiguidade de rotação permanece em formas simétricas; medir IoU de suporte, não erro angular bruto. Profundidade não é recuperável de máscara binária e permanece fora do target. Classificador não é calibrado; regressão fora dos limites ou orientação degenerada abstém. Não é modelo de pixels, material, iluminação ou desenho autônomo de objetos.

Preparar checkout upstream confiável e limpo na revisão exata, dependências já instaladas. O executor chama verify upstream em subprocesso isolado (-I -B) no split solicitado e confere hashes, sem instalar ou clonar. Não é sandbox para código não confiável. Limite 20 mil registros por split, 64 MiB de manifesto. Mínimo oito exemplos por família no treino. Exemplo de piloto (executar manualmente, não iniciado):

```sh
# No checkout Dataset V0.8.8, com saída externa ao checkout:
python -m a7_dataset.geometry_first build --profiles extended --train-seeds 729 730 --validation-seeds 8101 --per-family-per-seed 16 --size 96 --output /data/geometry-extended
# No ambiente Forge, com hash exato de corpus.json:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m visitor_forge_2d.primitive_geometry_training fit --corpus /data/geometry-extended --corpus-sha HASH --dataset-checkout /checkout/dataset-v088 --output primitive-model.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m visitor_forge_2d.primitive_geometry_training evaluate --corpus /data/geometry-extended --corpus-sha HASH --dataset-checkout /checkout/dataset-v088 --model primitive-model.json --model-sha HASH_MODEL --output primitive-eval.json
python -m visitor_forge_2d.primitive_geometry_training predict --model primitive-model.json --model-sha HASH_MODEL --mask silhouette.png --mask-sha HASH_MASK --size 96 --output proposal.json
```

Ajuste usa somente train; avaliação somente validation, grupos seed disjuntos e IDs/receitas sem repetição. Baseline usa família verdadeira + raios médios + ângulo zero (oracle, vantagem de conhecer família). Métricas: acurácia, matriz de confusão por família, IoU incluindo rejeições como zero, macro por família. Sem test oficial. Não afirmar generalização a imagens reais ou qualidade visual. Proposta contém somente parâmetros de suporte, sem receita completa; sem aprovação nem promoção. Saídas JSON exclusivas. Testes sintéticos adicionados, não executados nesta edição. Próximo: validar paridade raster real com upstream, piloto CPU, aprendizagem de distribuição de programas sem máscara e montagem de objetos com contatos.
