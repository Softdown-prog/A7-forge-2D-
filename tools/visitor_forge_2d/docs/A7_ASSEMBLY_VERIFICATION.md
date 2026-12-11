# Lote 005 — composição semântica

Consumidor do A7_ASSEMBLY_CORPUS_V1 / A7_ASSEMBLY_SAMPLE_V1 /
A7_SEMANTIC_ASSEMBLY_V1, Dataset 871aabbfd801f67ed718557fe8766ab69149d2fe.
Depende do Lote 004 (PR #211). Extrai project_mesh do core ortográfico,
sem alterar a matemática; usa orient/sides/area existentes. Não importa
o gerador Dataset. Templates geométricos registram a topologia e os
contatos do currículo. São regras declaradas, não pesos ou aprendizagem.
O solver recebe família, dimensões, câmera, detalhe, sem alvo ou seed.
Dez famílias: sword, shield, staff, helmet, house, arch, tower, bridge,
chest, lantern. Cada uma tem uma topologia fixa, não 100 designs.
front(family,width,height,detail_scale) fornece partes Canvas,
contatos e probes sem projetar ou extrudar. solve acrescenta extrusão
convexa individual, normais, projeção por parte e âncoras XYZ.
Hierarquia pai antes de filho, contorno convexo, limites e contato
em ambos os polígonos; arco/ponte verificam somente probes específicos,
não certificam a topologia inteira do vão. Não resolve oclusão global,
CSG, volume de união, aparência, iluminação ou sprites. O arco deste
currículo é poligonal e separado do piloto Bézier. Sem treino ou GPU.

## Evidência local

[Run 48689631721](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48689631721)
artifact 16476186223. ZIP/recibo/manifestos, revisão, contratos, agenda
e duplicatas conferidos. Default 200 validation; --audit-train verifica
800 train adicionalmente, sem ajuste. 1000/1000 passaram, 100 por
família, maior erro absoluto 1.1102230246251565e-16. 5 testes novos e
6 regressões do Lote 004 passaram em 8.581 s. Ambiente isolado com
inicializador vazio, duas funções cross/subtract copiadas literalmente
do motor existente. Suíte integral e instalação ainda pendentes.

SHA-256:
- ZIP 9e79186518817e395640b5f487aae9fd8f829016ec3ef067f0f137a0f080421f
- corpus eaa46846b769ec0350b2e9bcda4b8b13120c0820c513b392cb3c966b69816ce3
- train bff26e3e641c405437a488dc60f232842ad181a7398284cb4588d8ad306dc245
- validation 1666f26600109db9cea9ada89ad3ef1f5e711d49e71cbf19c9e5daaf4e9754f0
- orthographic_geometry 23a9681b0a2d80e90b6e02dd3064ca206bdf7b3d8291edf3fc40e866b284b35b
- semantic_assembly c6ec7a592fc6c0f212807cf367670543038f709da1d6b8a20ab262730d878e6b
- assembly_verifier 72c3a5e353539b02bf3c2624b1a9efa1f403736143c14c6f43862bcfd5d99316
- testes 390fbabeb6728c105d6e48e191e603d913e742ad25bcedf6446a72c6f5f411d8
- relatório 7336b55f6ba066ce1ebe7146def132ee94efe51710c9cda8408a6a7daf715121

## Homologação manual
~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
export A7_ASSEMBLY_ARTIFACT=/data/review/lote005.zip
export A7_VOLUME_ARTIFACT=/data/review/lote004.zip
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_assembly_verifier.py -v
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_orthographic_verifier.py -v
python3 -m visitor_forge_2d.assembly_verifier --artifact "$A7_ASSEMBLY_ARTIFACT" --audit-train --report /data/review/lote005-full.json
~~~
Checkout do PR, ZIPs oficiais intactos, ambiente privado preparado.
Saída exclusiva. Sem deploy, VPS, promoção, treino ou Dataset alterado.
PR empilhado em #211 enquanto ele estiver aberto, retarget para main
após integração de #211, preservando os commits. Próximo: Lote 006.
