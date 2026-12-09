# V2.9 — composição procedural 2D guiada por partes revisadas

Ponte entre S2 (máscara original anotada) e o motor de composição
`knowledge_composition` existente. Não recupera autoria a partir de
malhas 3D, não copia pixels das referências, não gera primitivas por
uma rede neural. Reutiliza primitivas 2D explicitamente desenhadas
e revisadas no contrato A7_COMPONENT_REVIEW_FORM_V1.

## Entradas

Corpus S2 privado com SHA conhecido; manifesto de composição com:
- contract: A7_SEMANTIC_COMPOSITION_V1
- corpusSha256: hash exato do corpus S2
- request: A7_COMPOSITION_REQUEST_V1 (canvas, anchor, palette, slots),
  cada slot inclui targetReviewSha256 de uma parte do mesmo corpus
- components: até 32 entradas com form, source (caminhos relativos),
  partReviewSha256 e acceptedComponentReceiptSha256.

Cada componente precisa corresponder a uma anotação do split train,
com mesma fonte, caixa original, tamanho, projeto, categoria e papel.
Recalcula a revisão das primitivas e verifica o hash do recorte original.
Compara a silhueta renderizada com a anotação vinculada, em grade 24×24:
cosine >= .90 e IoU >= .65. Aplica os mesmos critérios contra a parte
alvo; rank é a média de cosine e IoU. Se houver alternativas com
diferença inferior a .035, bloqueia (ou exige pin explícito de
knowledgeId/revision no slot). Os limiares são experimentais, não
calibrados. Só seleciona componentes cuja paleta pedida seja compatível.

O alvo é uma parte já anotada, inclusive de validation/test; não
usar esses alvos para ajustar parâmetros depois do teste final. O
catálogo usa apenas train. A caixa de destino, ordem das camadas,
âncora e paleta são fornecidas explicitamente. Ainda não prevê
articulações, pose, encaixes nem gera receitas novas de componentes.
O classificador V2.8 não autoriza uma geometria: sugestões continuam
separadas dos recibos de revisão.

## Execução offline

```sh
python -m visitor_forge_2d.semantic_composition plan manifest.json --corpus parts.json --output plan-dir
python -m visitor_forge_2d.semantic_composition render manifest.json --corpus parts.json --output render-dir
```

O plano recalcula previews dos componentes para verificar seus recibos
e medir fidelidade; não renderiza a composição final. A opção render
usa o motor nativo de primitivas, transformações proporcionais e
alpha-safe resize. Produz recipe.json editável, candidate.png RGBA e
receipt.json com hashes. Se qualquer slot estiver bloqueado, só
escreve o plano diagnóstico e retorna 2; nunca gera uma receita parcial.
Não publica nem grava R2, PostgreSQL, Drive ou runtime. Arte não aprovada.

## Homologação

Os testes sintéticos incluem composição de corpo/tampa de baú,
determinismo, alteração de recibo, componente ausente, edição de plano
e rejeição de biblioteca holdout. Não comprovam qualidade real.
Revisar visualmente componentes, medir contornos e encaixes, testar
com referências não usadas no catálogo. Próxima fase: autocrítica
geométrica e correção bounded de composição; autoria procedural de
componentes novos ainda requer tarefa própria.

Continuação: [autocrítica geométrica V3.0](A7_SEMANTIC_CRITIQUE.md).
