# Adaptadores para o grafo de assets

API visitor_forge_2d.asset_graph_adapters. Complementa asset_graph
e não exige instalação dos PRs #212/#214 para consumir resultados.
A7_ASSET_GRAPH_ADAPTATION_V1 contém o resultado original completo,
anotações explícitas, intenção, grafo e hashes canônicos. A revisão
informada deve ser SHA Git de 40 hex; sua autenticidade é externa.
O SHA da fonte é o digest JSON canônico de asset_graph, não o SHA
dos bytes do ZIP nem aprovação do corpus. O chamador deve confirmar
revisão, manifesto, split e origem. Recibo não é entrada de modelo:
somente intent poderá ser entrada; source, styles, graph são
evidência/alvo, nunca fornecer esses campos ao preditor.
Não autoriza treino nem misturar splits.

- A7_SEMANTIC_ASSEMBLY_V1: caminhos front_program, contatos e
  front_layer_order (somente front); projeção auxiliar, dimensões
  e opening_probes_xy permanecem no original dentro do recibo.
- A7_ARTICULATED_CONTOURS_V1: pose ou repouso, raiz articular,
  hierarquia joint -> bone -> joint, IDs ':' normalizados para '_';
  camadas mantêm tubos antes de discos, independentemente da ordem
  topológica. Contatos declarados e âncoras correspondem ao esqueleto.
  Rest usa posições de repouso. Como a fonte não certifica vista,
  apenas intent.view=icon (esquema), não quatro vistas reais.

role, material, pattern, color obrigatórios para cada ID original.
Não inferimos categoria/família/material do alvo; a intenção é
autoral e o adaptador não verifica correspondência semântica.
Não certifica geometria, contato físico, área, oclusão, arte ou
autenticidade da fonte. A validação é estrutural e preserva os
dados; o verificador específico de cada lote continua necessário.
O adaptador P0/P1 existente permanece intacto.

~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
python -m unittest discover -s tools/visitor_forge_2d/tests -p 'test_asset_graph*.py' -v
python -m visitor_forge_2d.asset_graph_adapters --intent intent.json --source result.json --styles styles.json --revision REVISAO_GIT_VERIFICADA --source-sha HASH_CANONICO_CONFERIDO --output receipt.json
~~~
Para contornos em repouso, adicionar --rest. Saída nova, não sobrescreve.

## Evidência local

11/11 testes (4 novos, 7 regressões), 0,008 s. Cópia isolada
com inicializador vazio e blobs de asset_graph, canvas_geometry,
planar_articulation e anatomical_contours conferidos. Não é suíte
integral nem smoke de wheel.

| Fonte | Conversões | Partes | Comandos | Contatos |
|---|---:|---:|---:|---:|
| Lote 005 validation | 200 | 1080 | 5460 | 880 |
| Lote 007 replay local, pose+repouso | 400 | 13200 | 92000 | 12800 |

005: alvos arquivados do ZIP oficial, 200 registros, manifesto
1666f26600109db9cea9ada89ad3ef1f5e711d49e71cbf19c9e5daaf4e9754f0
e corpus eaa46846b769ec0350b2e9bcda4b8b13120c0820c513b392cb3c966b69816ce3
conferidos, revisão Dataset 871aabbfd801f67ed718557fe8766ab69149d2fe.
Não houve nova execução do solver 005 neste teste.
007: 200 entradas da reprodução local anterior, manifesto
fe69070a57e11852388950a235215bdf18a2888b7ec3994c7d04dd8d871c1248,
solver Forge #214 (0c50393c17cc3accbe3c53b3ab2d5f5c0813529c)
executado novamente, igualdade com alvo local, não artefato oficial.
Conversões preservaram caminhos, IDs (normalização explícita para
contornos) e ordem de pintura. Materiais/cores autorais simplificados,
não inferidos. Nenhum treino, pesos, promoção, deploy ou alteração
de Dataset/VPS. Não se contabilizam essas conversões como exemplos
independentes de treino, especialmente duas poses da mesma fonte.

Próxima etapa: adaptar vegetação/material e definir corpus cruzado
com vocabulário congelado e grupos independentes. Dataset consultado
em 7d5cdf20c3ce788a45cf01401542bac5d9f75d36: planos até 016
(fantasy_bows no 016), módulos de cajados e refinamento presentes.
Não implica artefatos homologados. Aguardar integração dos PRs
existentes antes de ativar consumidores de produção.
