# V2.8 — classificação supervisionada offline de componentes

O corpus S2 de máscaras originais revisadas é a entrada. Aprende pesos
de regressão logística multiclasse (softmax, entropia cruzada, SGD e L2)
em CPU, sem TensorFlow. Backend NumPy ou Python puro, com o probe
existente. Nenhum treino neural V1/V2.5 é modificado. Até 32 rótulos,
512 partes, 240 passos, minibatch de 16. Seed e hiperparâmetros fixos.
Exige dois rótulos ou mais, duas famílias de treino por rótulo e dois
rótulos compartilhados em cada holdout. Não significa que haja corpus
real suficiente; o operador precisa coletar e revisar exemplos.

## Contexto espacial opcional

A variante shape usa os 36 descritores existentes. A variante context
acrescenta seis características relativas a uma caixa pai fornecida
explicitamente: centro XY, largura, altura, área relativa e proporção
do pai. Não usa posição absoluta na folha. As caixas devem conter a
parte e estar dentro da imagem original. Contexto deve cobrir todos
os exemplos, vinculado ao hash do corpus e dos recibos.

Formato de arquivo privado, antes de adicionar contextSha256:
```json
{"contract":"A7_PART_PARENT_CONTEXT_V1","corpusSha256":"HASH_CORPUS",
 "entries":[{"reviewSha256":"HASH_REVISAO","parentBox":[0,0,200,250]}]}
```
Calcular contextSha256 com semantic_knowledge.digest do objeto sem esse
campo. Conferir manualmente que pai é personagem/objeto inteiro, não
a folha ou uma caixa inventada; o hash não autentica a anotação.
Sem contexto, só treina shape. Com contexto, treina ambos para comparar.

## Execução

No runtime instalado, ou checkout com pacote Forge instalado e
PYTHONPATH apontando para runtime. Limitar threads BLAS a 1 antes
de executar. A7_NEURAL_BACKEND=auto/python/numpy.

```sh
python -m a7_runtime.part_classifier train --corpus parts.json --corpus-sha HASH --output model.json
python -m a7_runtime.part_classifier evaluate --corpus parts.json --corpus-sha HASH --model model.json --model-sha HASH_MODEL --output validation.json
```

Adicionar --context context.json --context-sha HASH_CONTEXT aos dois
comandos se houver contexto. Artefatos exclusivos, sem sobrescrever.
A avaliação compara nearest, prototype, supervised_shape e (se houver)
supervised_context com cobertura, acurácia total, acurácia entre decisões,
macro por família e abstenções de rótulos desconhecidos. Usar --split test
somente depois de congelar a escolha de modelo e parâmetros. O código
não treina nos holdouts, mas o corpus contém seus vetores; isolamento
não é controle de acesso. Resultados sintéticos não comprovam qualidade.

Para uma proposta V2.7:
```sh
python -m a7_runtime.part_classifier predict --corpus parts.json --corpus-sha HASH --model model.json --model-sha HASH_MODEL --report proposals/report.json --proposal-id part-000 --output prediction.json
```
Com modelo contextual, informar também os argumentos de contexto
e --parent-box X Y R B, explicitamente conferido na referência de
inferência. Sem parent-box usa a variante shape. O modelo não localiza
partes: recebe proposta existente. Verifica hash do relatório e
recalcula vetor da assinatura, não reabre o original.
Abstém se softmax < .60, margem < .15 ou similaridade de forma a
exemplar do rótulo < .90. São gates experimentais não calibrados,
não probabilidades confiáveis de acerto. Pode errar rótulos inéditos.
Não promove, não aprova máscaras nem gera desenhos. Não grava SQLite,
PostgreSQL, R2 ou Drive. Próximo: revisão de desempenho real e composição
procedural usando componentes revisados.

Testes com Pillow executam no container instalado (part_classifier_smoke.py), não no unittest sem dependências do host.
