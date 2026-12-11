# V4.1 — inferência neural experimental no Asset Forge

A ponte V4.0 aceita comandos. V4.1 invoca o PrimitiveModel do Dataset
Forge V0.5.7 no checkout fixado pela ponte, com NumPy CPU e decoder
estrito original. Não implementa uma segunda rede, nem usa PyTorch,
texto livre, target, seed, treino ou fallback. Aceita somente atributos
estruturados de primitivas, não grafos de objetos: o treinador de
objetos V0.5.7 ainda não tem inferência integrada neste contrato.

## Avaliação manual autorizada

Usar apenas um run experimental confiável, com report.json e
weights.npz, de avaliação seed_group_in_domain. O operador deve
selecionar explicitamente o run e informar os hashes dos dois arquivos
(ex.: sha256sum report.json weights.npz). O relatório precisa vincular
os pesos; a ponte copia os bytes verificados para uma pasta temporária
e o modelo upstream valida arquitetura, arrays NPZ sem pickle,
suporte e parâmetros. Não lê corpus nem arquivos de teste.
O subprocesso não é sandbox; usar somente checkout conhecido.

Exemplo de attributes.json (categoria/material precisam estar no treino):
```json
{"kind":"primitive","category":"ellipsoid","canvas":96,"aspect":"balanced","relief":"medium","color":[120,90,70]}
```

```sh
python -m visitor_forge_2d.dataset_inference --attributes attributes.json --dataset-checkout /caminho/dataset-forge --model-run /caminho/run --report-sha HASH_REPORT --weights-sha HASH_WEIGHTS --output inference-out
```

Resultado rejeitado: preservar motivo upstream e saída numérica
quando disponível, sem renderização (exit 3). Candidato: preservar
inferência, comandos e receita integrais, invocar bridge V4.0 e
verificar identidade da receita decodificada. Exportar PNG e recibo
com hashes do modelo, pedido, previsão, comandos/receita e render.
Status review_required (exit 0) indica execução, não aprovação. Não
há referência-alvo, logo não declarar IoU ou paridade independente.
Entrada/artefatos inválidos retornam 2. Sem alterações no catálogo,
pesos ou treinamento. Guardar saídas privadas; não versionar pesos.

## Próximas etapas

V4.2: planejador semântico com atributos explícitos, sem inventar
categorias suportadas. V4.3: composições novas; depende de contrato
de inferência de grafos e sua validação. V4.4: autocrítica e
comparação em corpus congelado; rejeições continuam no denominador.
Os testes de handoff usam fixtures controladas, não pesos reais.
A execução com pesos treinados e a paridade de render entre
repositórios precisam de homologação real. Nenhuma autorização de
promoção de modelo ou deploy é implícita.

Continuação: [planejador semântico V4.2](../A7_DATASET_PLANNER.md).
