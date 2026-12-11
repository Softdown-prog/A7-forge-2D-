# Lote 006 — cinemática direta planar

Contratos A7_ARTICULATION_CORPUS_V1 / A7_ARTICULATION_SAMPLE_V1 /
A7_PLANAR_ARTICULATION_V1; Dataset aba3bab391db6485631e8fd8e7480623027daa4f.
Core público visitor_forge_2d.planar_articulation. Topologias declaradas:
humanoid, heavy_humanoid, quadruped, winged_biped, winged_quadruped,
serpent, arachnid, insect, hydra, fish. Entrada exclusivamente família,
escala, multiplicadores de comprimento por osso e deltas locais em
radianos; sem alvo, seed ou medidas derivadas. Cinemática direta em XY
com Y para baixo, raiz (.5,.5), escala .34..45, proporções .9..1.1,
deltas -.18..+.18. Gera articulações de repouso/pose, hierarquia,
comprimentos e caminhos Canvas editáveis. Verifica limites do canvas e
preserva comprimentos. As topologias são regras registradas do currículo,
não aprendidas. Rig planar separado do rig 3D existente; não altera
cinemática inversa, skinning, colisão, anatomia de superfície, animação
temporal, quatro vistas ou renderização. Não depende dos PRs 210–212.
Próximo consumidor pode usar solve para construir contornos do Lote 007.

## Evidência oficial
[Run 48690964653](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48690964653),
artifact 16476309453. ZIP fixado, revisão, recibo e manifestos conferidos,
agenda de seed e duplicatas de input/amostra entre splits verificadas.
200/200 validation (default); 800/800 train com --audit-train, sem ajuste.
100/100 por família, maior diferença contra alvos e medições 0.0;
maior erro absoluto de comprimento 7.632783294297951e-17.
6/6 testes focados em 1.018 s: ZIP oficial, todas as famílias, propagação
parental, pose inválida, corrupção e alvo adulterado. Cópia isolada com
inicializador vazio (stdlib), não suíte integral nem smoke do pacote.
Sem evidência de ganho de aprendizado ou aprovação de arte.

SHA-256:
- ZIP d468c071a0cf5aae5c2e10295fd095c14b484d4e2efcc4706c8fb2fbb3958464
- corpus 13ba1088e69dce28242573b363dc3853c15eef60b5a1cfba1b8e038a77263c42
- train 5085774bbb080398dee0017763607d30209a388526da1f328bc200dd4cff6004
- validation eda46389dc96ba105ab5a0ebd4e9ae4edeb2857899db2a8e9ab9ef6ef91e7217
- core baf5b176550b3971a5674aa2dc2dc5afab24ffb76d4cc3c5ca298d2ef593bda4
- verifier f543fd91f246d15009c2425effa39c3bf212ab6163b654221be9b0d551c770a2
- testes 53bf635443e2d00106bd8f9088f57acfc52580f26fa19c719f2a873632b77d7
- relatório ef887bef2849213bb8cf434ab0e9c7476827c238d58df38512e1795746b65d8d

## Homologação manual

Checkout do PR e ambiente do pacote preparado, ZIP original sem recompressão:
~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
export A7_ARTICULATION_ARTIFACT=/data/review/lote006.zip
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_articulation_verifier.py -v
python3 -m visitor_forge_2d.articulation_verifier --artifact "$A7_ARTICULATION_ARTIFACT" --report /data/review/lote006-validation.json
python3 -m visitor_forge_2d.articulation_verifier --artifact "$A7_ARTICULATION_ARTIFACT" --audit-train --report /data/review/lote006-full.json
~~~
Exit 0 aprovado, 1 divergência com relatório, 2 entrada recusada.
Sem sobrescrever saída. Sem treino, deploy, alteração VPS ou Dataset.
