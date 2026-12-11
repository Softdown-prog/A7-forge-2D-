# Lote 003 — regiões e interseções

Core independente em core/region_geometry.py; verificador público
visitor_forge_2d.relation_verifier. Contratos A7_RELATION_CORPUS_V1 /
A7_RELATION_SAMPLE_V1, revisão Dataset 735dea194a48774d7755d979b77a4f90652f207c.
Usa exclusivamente operandos/operação no solve. Segmentos por frações
exatas, classificação de círculos por distância quadrática inteira,
pontos de círculo em float, partição de retângulos por células inteiras
de interiores disjuntos. Comandos Canvas rect em coordenadas normalizadas;
preencher a partição, não aplicar stroke às bordas internas.
Vão vazio tem commands=[]; não é erro. Não é booleana geral de curvas
Bézier, discos, polígonos arbitrários ou contorno externo. Não altera
o core de transformações do Lote 002, os treinadores ou runtime.
Sem treino, PNG, GPU ou novas dependências.

## Evidência oficial

[Run 48686377570](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48686377570),
artifact 16474032624. ZIP SHA-256
022d4e5fef593124b25a561c6551f89ee00c4ebbd1cfa7ba7d90efe9076e2108.
Verificador fixa ZIP, revisão, corpus, hashes de recibo e manifestos,
contrato, agenda e IDs, 1000 entradas e amostras únicas. Sem extração
de ZIP. Validação default 200; --audit-train calcula os 800 adicionais
e mantém relatório separado. A comparação de segmentos e regiões é
exata; círculos tolerância absoluta 1e-9 contra alvo; verifica incidência
em cada circunferência e área/disjunção das células nas booleanas.
Nenhum cenário ou seed entra no solver.

Resultado local com ZIP oficial: 200/200 validation e 800/800 train audit.
20/20 e 80/80 em cada família (segment_cross, segment_parallel,
segment_overlap, circle_cross, circle_tangent, circle_disjoint,
union, intersection, difference, xor). Desvio máximo contra alvo 0
em todos os casos. 8/8 testes em 0,176 s, incluindo ZIP real, alvo
alterado, casos degenerados, tangência interna, coincidência, recorte,
contato e 200 vs 1000 chamadas ao solver. Testes em cópia isolada dos
três arquivos com inicializadores vazios; não suíte completa, nem
smoke do pacote instalado. Não é evidência de aprendizado ou arte.

SHA-256:
- corpus.json 848bd2e82ca3862d7b4a50a2cf7273389a36f1861ae78c9314b8c6180dc58ada
- train.jsonl f6a5abac15938c33d53a4bf87e2cd45a6285b55f81e89f449fb389d0d9de667d
- validation.jsonl 1de59d4ae255a72b411fde94022d0cda5602c2814e3784cac15fd331cb3b5058
- core d28ef9c67dd3053c456ee89db242249ec58343375f422c0702d8b4ec8ae85d1f
- verifier a94b3e1c202f8549f9d2e84cecee1347ddf4bc45c5e059247fad94f20cf039e8
- testes 3c574e111bfe0d8087794eec90c0d04b1874558d7b3163163368c5f8b88ab8de
- relatório completo 7f58ebe1b397f4eda5eba75a373b446425661cac2980e811d8fec07560ec6305

## Homologação manual

No checkout Forge do PR, ambiente Python do pacote (dependências
existentes), ZIP original sem recompressão, diretório isolado:
~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
export A7_RELATION_ARTIFACT=/data/review/lote003.zip
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_relation_verifier.py -v
python3 -m visitor_forge_2d.relation_verifier --artifact "$A7_RELATION_ARTIFACT" --report /data/review/lote003-validation.json
python3 -m visitor_forge_2d.relation_verifier --artifact "$A7_RELATION_ARTIFACT" --audit-train --report /data/review/lote003-full.json
~~~

Exit 0: passou, 1: divergência com relatório preservado, 2: entrada
recusada. Sem sobrescrever relatório. Sem deploy, VPS, promoção ou
alteração do Dataset. Próximo lote: volume ortográfico.
