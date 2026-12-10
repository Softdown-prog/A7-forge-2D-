# V4.4 — autocrítica e correção topológica experimental

A correção utiliza as duas políticas já implementadas no ObjectModel
V0.6.0. Não treina novamente, não consulta templates nem alvos, não
corrige coordenadas ou busca novos contatos. Executa raw primeiro.
Se válido, preserva a saída original. Se rejeitado com grafo disponível,
executa topology uma vez com os mesmos pesos e atributos. Verifica
que luz, quantidade de partes, formas, vetores numéricos e contatos
não mudaram. Só aceita candidato validado pelo decoder/renderer original
e com mudanças categóricas verificadas (papel, pai ou material).
Rejeições sem grafo não são repetidas. Erros de infraestrutura e
rejeições não desaparecem do denominador. Nenhum resultado é aprovado.

## Job explícito

```json
{"contract":"A7_DATASET_CRITIQUE_JOB_V1","reportSha256":"HASH_REPORT","weightsSha256":"HASH_WEIGHTS","cases":[{"id":"espada01","attributes":{"kind":"composition","category":"sword","canvas":96,"variant":"standard","materials":["leather","metal"]}}]}
```

Usar hashes SHA-256 reais e o digest canônico semantic_knowledge.digest
do job (não hash do arquivo formatado). Condições duplicadas são recusadas,
pois o modelo é determinístico. Informar checkout V0.6.0 fixado e run de
objetos com training_support explícito. Não utiliza corpus ou test.jsonl.

```sh
python -m visitor_forge_2d.dataset_self_critique run --job job.json --job-sha HASH_JOB --dataset-checkout /caminho/dataset-v060 --model-run /caminho/object-run --output critique-out
```

Saídas separadas por caso e política, com inferência, recibos e PNG
quando disponível. critique.json registra cobertura bruta, recuperações,
rejeições, erros e cobertura após correção. Os arquivos topology
podem ser diagnósticos não selecionados; seguir selectedPolicy e
selectedPngSha256 do recibo. Não usar um candidato não selecionado.

## Avaliação posterior e congelada

Opcional: criar targets.json com mapa de ID para {"path":"mask.png",
"sha256":"HASH_DO_PNG"} para **todos** os casos. Máscaras L binárias
na resolução nativa, revisadas independentemente. Seleção e pesos
devem estar congelados antes de abrir os alvos; não usar teste
para escolher política ou ajustar hiperparâmetros.

```sh
python -m visitor_forge_2d.dataset_self_critique evaluate --result critique-out/critique.json --result-sha HASH_RESULTADO --targets targets.json --output evaluation.json
```

A avaliação não invoca inferência. Revalida hashes, mede IoU, F1 de
contorno, pixels faltantes/excedentes e regiões fechadas com V3.
Gate IoU/F1 >= .90 e diferença de regiões fechadas zero. Casos não
emitidos contribuem zero nas médias e falham no gate. Não é avaliação
de qualidade artística nem validação independente do split: operador
deve manter a origem/split das máscaras no protocolo externo. Não
afirma melhora visual da correção; compara cobertura e mede apenas
a saída congelada, sem ajustar por referência. Não implementa
correção numérica, recuperação de contatos ou atualização dos pesos.
Testes de contrato usam fixtures, não pesos reais. Próximo passo
V4.5: anatomia, rig e personagens, preservando os contratos separados.

Continuação: [personagens V4.5](A7_DATASET_CHARACTER_RIG.md).
