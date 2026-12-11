# A7 — verificação determinística do Lote 002

Consumidor independente dos contratos A7_TRANSFORM_CORPUS_V1 e A7_TRANSFORM_SAMPLE_V1,
do Dataset Forge na revisão 46a4f2d20388be705703b5682261e9d78aedd88b.
O módulo geometry_transform_verifier implementa operações afins Canvas
[a,b,c,d,e,f] (composição aplica first antes de second) e subdivisão
quadrática/cúbica por De Casteljau. Não importa o gerador upstream.
solve recebe exclusivamente input; só depois compare confronta a resposta
com target, incluindo estrutura, comandos e parâmetros. Não usa medidas
ou seeds como features. Não treina, não cria pesos, não altera o motor de
produção, os treinadores de fundamentos/silhuetas/arco ou o Dataset.

Escopo: polígonos do lote (3–7 vértices, coordenadas normalizadas),
matrizes não singulares e curvas com 3/4 pontos de controle. Não é API
geral de transformação de qualquer receita ou prova formal para todos
os polígonos. A tolerância absoluta de comparação é 1e-10; comparação
estrutural exata, números finitos, controle de limites. Verifica hashes,
identidade de input/target, sequência de seed/família/índice e duplicatas
de inputs e relações em ambos os splits. Os hashes precisam ser
ancorados em fonte confiável; não provam autoria por si só.
Não há ajuste em train; os dois splits são verificados separadamente.
Exit 2 para corpus/contrato inválido; exit 3 para divergência numérica ou
de estrutura de alvo, com relatório preservado; exit 0 se todos passam.

## Evidência oficial

[Run 48683633438](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48683633438),
artefato 16473068851. SHA256 do ZIP conferido com API:
ac994a1f13baaebe84169b9495f4ea75ce328cb5d6c6a91d856dc2f41ed0ed1a.
generator-revision.txt e os três hashes do recibo transforms/receipt.json
conferidos localmente antes da verificação.

| Operação | Train | Validation |
|---|---:|---:|
| translate | 80/80 | 20/20 |
| rotate | 80/80 | 20/20 |
| uniform_scale | 80/80 | 20/20 |
| anisotropic_scale | 80/80 | 20/20 |
| reflect | 80/80 | 20/20 |
| shear | 80/80 | 20/20 |
| compose | 80/80 | 20/20 |
| inverse | 80/80 | 20/20 |
| quadratic_split | 80/80 | 20/20 |
| cubic_split | 80/80 | 20/20 |

1000/1000, maior erro absoluto 2.220446049250313e-16.
7 testes unitários focados passaram em 0.016 s em cópia local isolada.
Não é ganho de aprendizado nem aprovação de arte.

Hashes SHA256:
- corpus.json ca86099dc42d8e8a5246bd9acd8723e2f6a1818c242ec81c32bd08905abd9dd3
- train.jsonl de9eb614787d1c434cf81425f577481234d5959c508dedff03f2a57a21e0e546
- validation.jsonl 063beaadca45c9fea75d9449416b54e269a490705f086fd05dc3ea00c8c09d68
- geometry_transform_verifier.py def3c175044930d1d2e70f557aeee204e840f1571d1264b9e603ce5289d81811
- test_geometry_transform_verifier.py 88106ef0d5234d1e6a7c6aa78c4fc440af9bde4d04fe60119a7b70b1337666ca
- report.json cf91b7886bbbcecd3cb6f15a2af05bf2f35da11282d7fa5341d74e0b794dd0ca

## Homologação isolada

Verificar hash do ZIP oficial antes de extrair somente os membros
esperados em diretório novo. Conferir generator-revision.txt e receipt.
Em checkout do Forge com pacote instalado:
~~~sh
python -m unittest discover -s tools/visitor_forge_2d/tests -p test_geometry_transform_verifier.py -v
python -m visitor_forge_2d.geometry_transform_verifier \
  --corpus /data/review/lot002/transforms/corpus \
  --corpus-sha ca86099dc42d8e8a5246bd9acd8723e2f6a1818c242ec81c32bd08905abd9dd3 \
  --output /data/review/lot002-report.json
~~~
Sem dependências externas no módulo, GPU, treino, deploy, VPS ou
promoção. Suíte integral e instalação do pacote não homologadas aqui.
