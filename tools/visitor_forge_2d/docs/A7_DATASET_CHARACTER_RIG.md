# V4.5 — personagens: ponte frontal de anatomia e rig

Integra o contrato A7_ANATOMY_RIG_V1 do Dataset Forge V0.6.2,
[revisão 9f27cd7](https://github.com/Softdown-prog/A7-dataset-/tree/9f27cd70ac0d74fd352592f4e7908f6cc927b2bc).
Não altera as revisões fixadas para primitivas/objetos. Usa FK e
assemble originais; não duplica o treinador. O treino de anatomia
V0.6.2 ainda não disponibiliza inferência independente. Esta etapa
importa um rig fornecido explicitamente, não carrega pesos nem
gera anatomia neural. Não utilizar rigs de teste como dados de treino.

## Execução offline

Fornecer rig.json com schema, condition e 16 bones no contrato
original. Se o arquivo é uma previsão de avaliação do treinador,
extrair explicitamente somente o campo rig; manter a origem
separadamente. Informar o SHA-256 do JSON canônico (sort_keys=True,
separators=(',',':'), ensure_ascii padrão), não do arquivo indentado.

```sh
python -m visitor_forge_2d.dataset_character_rig --rig rig.json --rig-sha HASH_RIG --dataset-checkout /caminho/dataset-v062 --output rig-out
```

Sem aparência, emite rig-preview.png (diagrama diagnóstico), frames
de repouso e pose, verifica retenção de distâncias entre pivôs e
centros e reporta frames fora da tela. Não é sprite aprovado.
Opcional --pose pose.json, formato:
```json
{"schema":"A7_ANATOMY_POSE_V1","rotations":{"left_upper_arm":0.15,"right_thigh":-0.10}}
```
Rotações locais em radianos, dentro do contrato -pi..pi; não são
limites anatômicos individuais nem IK. A FK mantém comprimentos.

Opcional --appearance appearance.json com schema A7_ANATOMY_APPEARANCE_V1,
light XYZ unitário frontal, parts: mapa com todas as 16 IDs de ossos.
Cada parte precisa formula ellipsoid/capsule, color RGB, ambient e
specular; material opcional completo no contrato upstream. A aparência
é autoria explícita, não aprendida nem copiada de uma imagem-alvo.
Exemplo de campo parts.torso:
```json
{"formula":"ellipsoid","color":[90,120,80],"ambient":0.34,"specular":0.08}
```
O renderer original reaplica geometria da pose, localiza os contatos
pela regra upstream (até 3 px do anchor projetado) e valida todos
os 15 contatos, clipping e oclusão. Não busca novas poses, não
altera radii ou rotações e não substitui partes. Uma pose inválida
retorna rejected_pose, preserva diagrama e diagnóstico sem candidato.
Uma pose válida emite anatomy-recipe.json e candidate.png RGBA,
review_required; não é aprovação artística. Rigs e saídas privadas.

Testes de contrato usam fixtures do handoff. A execução integrada
com checkout e rigs reais ainda exige homologação. Sem alterações
na VPS, no catálogo, em datasets ou pesos. Não fornece quatro
direções, animações completas, IK, roupa aprendida ou geração
neural de personagem; essas capacidades dependem de contratos
posteriores. Não espelhar para simular direções reais.

Continuação: [inferência anatômica V5.0](A7_DATASET_ANATOMY_INFERENCE.md).
