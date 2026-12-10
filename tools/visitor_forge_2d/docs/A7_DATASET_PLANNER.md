# V4.2 — planejador semântico experimental

Interpreta português por gramática controlada, sem LLM, rede ou custo de API.
Não é compreensão de linguagem livre. Compatível com o contrato de atributos
de primitivas do Dataset Forge fixado na V4.0/V4.1 (V0.5.7), não altera o
checkout fixado para acompanhar automaticamente a main V0.6.0.

## Planejar sem executar

```sh
python -m visitor_forge_2d.dataset_planner plan --text "Desenhe um elipsoide em 96 px, formato equilibrado, relevo médio, cor #785a46, material madeira." --output plan-out
```

Também aceita os enunciados completos de a7_dataset.supervised.condition
para primitivas: "Crie um asset 2D de domo elipsoidal com relevo e fundo
transparente, em 96 px. Formato equilibrado, relevo médio, cor RGB 120,
90, 70. Aparência de madeira." Acentos, caixa e espaços são normalizados;
pontuação e ordem fazem parte da gramática. Valores são explícitos:
32..256 px quadrados, RGB 0..255 ou hexadecimal de seis dígitos,
formato largo/alto/equilibrado, relevo baixo/médio/alto e material opcional
madeira/metal/pedra/couro/tecido. Ausência de material não implica
textura específica. Não preenche cor, tamanho, relevo ou formato omitidos.

Reconhece dez famílias geométricas do contrato. Isso não significa que
o modelo foi treinado em todas. O suporte real categoria/material é
verificado na inferência V4.1. Pedidos de espada, escudo, árvore, casa,
baú e torre nos formatos documentados registram intenção, mas bloqueiam
execução por falta de inferência de grafo integrada. Não inventa partes,
encaixes, pesos ou atributos. Instruções adicionais, ambiguidade e
pedidos fora da gramática bloqueiam em vez de serem ignorados.

## Executar plano explícito

Após revisar plan.json, fornecer o campo planSha256 original e os hashes
exatos dos arquivos do modelo:

```sh
python -m visitor_forge_2d.dataset_planner execute --plan plan-out/plan.json --plan-sha HASH_PLANO --dataset-checkout /caminho/dataset-forge --model-run /caminho/run --report-sha HASH_REPORT --weights-sha HASH_WEIGHTS --output planned-out
```

O plano é recomposto da descrição antes de qualquer inferência. Um plano
modificado não é aceito mesmo com novo hash. Planos bloqueados não leem
pesos e não renderizam. O handoff V4.1 conserva abstenções e origem do
modelo. Saída: plan.json, attributes.json quando válido, execution.json,
handoff e PNG/receitas apenas quando emitidos pelo backend. Status
ready_for_inference representa sintaxe válida, não suporte confirmado;
review_required representa candidato experimental, não aprovação.
Código 3 para bloqueio/rejeição; 2 para erro de entrada/artefato.
Nenhuma promoção, treinamento, deploy ou uso de target.

Próximo passo: V4.3, geração composta com grafo previsto e contrato de
inferência de objetos compatível. Não reutilizar templates como se fossem
previsões aprendidas. Os testes V4.2 usam fixtures, não pesos treinados.

Continuação: [geração composta V4.3](A7_DATASET_OBJECT_INFERENCE.md).
