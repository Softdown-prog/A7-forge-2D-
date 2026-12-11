# V4.3 — geração experimental por grafos de objetos

Usa ObjectModel (NumPy) do Dataset Forge V0.6.0, revisão
[d7c3c77](https://github.com/Softdown-prog/A7-dataset-/tree/d7c3c773793e11544a5a02f97c06ce45b6488c62).
A inferência de primitivas V4.1 mantém seu backend V0.5.7. A ponte
reconhece apenas esses dois pares explícitos de revisão/versão.
Não instala nada, não altera o outro repositório e não promove pesos.

## Plano e execução

```sh
python -m visitor_forge_2d.dataset_object_inference plan --text "Crie um asset 2D de baú com relevo e fundo transparente, em 96 px. Use a estrutura padrão. Materiais: madeira, metal." --output object-plan
python -m visitor_forge_2d.dataset_object_inference execute --plan object-plan/plan.json --plan-sha HASH_PLANO --dataset-checkout /caminho/dataset-v060 --model-run /caminho/object-run --report-sha HASH_REPORT --weights-sha HASH_WEIGHTS --output object-out
```

Seis categorias do contrato V2 (espada, escudo, árvore, casa, baú e torre),
canvas quadrado 64..256, variante e materiais explícitos. A gramática
reutiliza a interpretação V4.2; pedidos incompletos continuam bloqueados.
Reconhecer categoria não implica suporte no treino. Usar run
A7_OBJECT_MLP_V1 com training_support explícito, hashes originais e
protocolo seed_group_in_domain. Modelos legados sem suporte registrado
são recusados para evitar consultar corpus. Não usa target nem test.jsonl.

Rede upstream prevê 2..16 partes, formas, materiais, hierarquia, luz,
parâmetros numéricos e contatos. Política raw por padrão; topology
somente por opção explícita --policy topology, registrando escolhas
categóricas alteradas. Sem retry, busca de contatos, correção manual ou
template fallback. Decoder upstream valida materiais, contatos no
raster, clipping e oclusão. Rejeições preservadas sem PNG. Candidato
reexecuta os comandos pela ponte na mesma revisão e preserva a receita.
Saídas privadas: plano, inferência, handoff, bridge, comandos e PNG
quando válido. Código 0 significa review_required, 3 bloqueio/rejeição,
2 erro de artefato. Não prova originalidade perceptual, generalização
ou qualidade visual. O modelo real e os renders entre repositórios ainda
precisam de homologação. Testes locais de contrato usam fixtures.
Próximo passo V4.4: avaliação e autocrítica sem apagar rejeições.

Continuação: [autocrítica V4.4](../A7_DATASET_SELF_CRITIQUE.md).
