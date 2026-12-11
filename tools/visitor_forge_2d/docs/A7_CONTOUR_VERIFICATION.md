# Lote 007 — contornos anatômicos cúbicos

Consumidor de A7_ANATOMICAL_CONTOUR_CORPUS_V1 /
A7_ANATOMICAL_CONTOUR_SAMPLE_V1 / A7_ARTICULATED_CONTOURS_V1.
Referência: [Dataset d06853d](https://github.com/Softdown-prog/A7-dataset-/commit/d06853d2e60dbdc9ddc092e5657f56a3ede1bfaa),
a7_dataset/geometry_contours.py e workers/plans/curriculum-007.json.
Depende do PR #213 (Lote 006), não duplica FK.
Core anatomical_contours.solve recebe somente família, escala,
comprimentos, deltas articulares e multiplicadores de largura.
Gera tubos cúbicos afunilados por osso e discos de articulação;
raio = menor osso incidente vezes largura .18..34. Repouso e pose
mantêm IDs, raios e contatos. Verifica fechamento, tangentes G1,
limites do casco dos controles e raios positivos inferiores à metade
do comprimento. Saídas Canvas editáveis. Dez famílias do Lote 006.
Sem união booleana de contornos, colisão, oclusão, músculos, quatro
vistas, render, animação temporal, treino ou pesos. Geometria esquemática,
não sprites nem aprovação de arte.

Verificador em streaming, sem extrair ZIP nem carregar manifestos
inteiros; 256 MiB por split, 512 KiB por linha. Exige SHA256 de
corpus.json informado por fonte confiável, hashes de manifestos,
identidades, contrato, agenda e ausência de duplicatas. Default
calcula 200 validation; --audit-train também calcula 800 train em
relatório separado. Não aprende com nenhum split. Comparação numérica
absoluta 1e-9, estrutura exata. Não atesta origem oficial: o campo
official_artifact_verified permanece false, inclusive após verificação
de diretório; a autenticidade do ZIP deve ser conferida externamente.

## Evidência local (não oficial)

Não havia execução publicada do workflow curriculum-007 na consulta.
Corpus local de 1000 registros reconstruído pela agenda oficial,
com transcrição das rotinas de contorno do gerador e a FK já
validada do Lote 006 compartilhada pela referência. Não é execução
byte a byte do gerador oficial, nem uma validação independente da FK.
800/800 auditoria e 200/200 validation, zero diferença numérica contra
a referência local. 33.000 contornos fechados na pose (6.600 validation).
Cinco testes focados passaram em 0.076 s (todas as famílias, tangentes,
geometria inválida, alteração de pose, alvo adulterado). Verificação
adicional confirmou exatamente 200 chamadas de solver no default
e rejeição de SHA de corpus inválido. Ambiente isolado, inicializador
vazio, módulos 006 com blobs iguais aos do PR #213. Não suíte integral.

SHA256 locais (não usar como hashes do ZIP oficial):
- corpus: 963a2f4446a5f9ab431946a07f642afb622a18fd625c6860bf34e500ab1ef85c
- train: fda636460a31ba6929ff3dc7bd558837b90f50051822c4572e553c60f1f229dc
- validation: fe69070a57e11852388950a235215bdf18a2888b7ec3994c7d04dd8d871c1248
- core: 7a59c9c2fa13a5f3a4218fe5098d49f6e1e38e0d54183797195cb3df76041e9b
- verifier: 6146772a0edf882233e9f5fa7a78abf8f8d01b32545263963819dc795f3d8aec
- testes: 3304202a19b36d7df905e98ebe0377272ee730f5318295e99ac111c692a8a675
- relatório: 18f5d6d16b57e32db7f7c1b64a84e604e6dbed8d92347ae529e77d2a4352302d

## Homologação

Quando o Dataset publicar o ZIP, conferir digest do artifact, revisão
do gerador, recibo e hashes antes de extrair os membros esperados
em diretório novo. Se a revisão for outra, revisar compatibilidade
com o código fixado. Conferir replay de train e validation no
checkout confiável do Dataset, pelo comando oficial geometry_contours
verify --corpus CAMINHO --split train (e validation). Depois no Forge:
~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
CORPUS=/data/review/lote007/contours/corpus
EXPECTED_CORPUS_SHA=HASH_CONFERIDO_NO_RECIBO_OFICIAL
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_contour_verifier.py -v
python3 -m visitor_forge_2d.contour_verifier --corpus "$CORPUS" --corpus-sha "$EXPECTED_CORPUS_SHA" --report /data/review/lote007-validation.json
python3 -m visitor_forge_2d.contour_verifier --corpus "$CORPUS" --corpus-sha "$EXPECTED_CORPUS_SHA" --audit-train --report /data/review/lote007-full.json
~~~
Exit 0 passou, 1 divergência com relatório, 2 entrada recusada.
Não sobrescreve saída. Sem alteração de runtime, VPS ou Dataset.
PR empilhado em #213, retarget para main após integração do #213.
