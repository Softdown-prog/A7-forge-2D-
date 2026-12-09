# V2.6 / S2 — reconhecimento de componentes nas fontes originais

Continua S1 (alfa de candidatos procedurais) sem misturar os dois domínios.
A unidade é uma parte **anotada manualmente** na fonte 2D original; o
descritor de 36 características é medido na máscara binária nativa.
Nenhum pixel original é reutilizado automaticamente na autoria procedural.
Não é segmentação automática, treinamento de gerador ou classificador neural.

## Anotação e revisão

Crie um formulário por parte (cabeça, braço, espada, escudo, tronco etc.).
Exemplo de campos, com hash e coordenadas reais a preencher:

```json
{"contract":"A7_SOURCE_PART_FORM_V1","projectId":"terrania",
 "sourceSha256":"HASH_REAL","sourceSize":[1400,1000],"box":[10,20,110,220],
 "partId":"arm-left-01","category":"characters","role":"arm"}
```

PNG L binário 0/255 no tamanho nativo do box. A máscara pode conter
buracos, mas não pode marcar alfa original abaixo de 128. Em fundos
opacos o operador é responsável por separar parte, ornamentos e fundo.
Orçamento: 8 MiB por entrada, 4 MP/4096 por eixo na folha, 1 MP por parte.
O recibo vincula formulário, fonte, crop, máscara, rótulo e descritor.
A prévia overlay.png mostra a anotação sobre o original para revisão.

```sh
python -m visitor_forge_2d.source_semantic_parts review --form arm.json --source sheet.png --annotation arm-mask.png --output review-arm
```

Conferir visualmente o overlay e só então incluir receiptSha256 no
manifesto. O hash não autentica o operador nem mede acerto semântico.

## Corpus e reconhecimento

```json
{"contract":"A7_SOURCE_PART_MANIFEST_V1","projectId":"terrania","examples":[
 {"family":"wizard-a","split":"train","form":"arm.json","source":"sheet.png",
  "annotation":"arm-mask.png","acceptedReceiptSha256":"HASH_REAL_DO_RECIBO"}
]}
```

Caminhos relativos ao manifesto. Até 512 partes. Uma folha pode fornecer
várias partes, mas todas devem pertencer à mesma família e split.
Rejeita repetição de parte/máscara ou vetor idêntico; selecionar exemplos
diversos. Variantes próximas precisam da mesma família explicitamente.
Roles são identificadores livres, categorias usam o catálogo existente.
Não é possível distinguir sempre objetos visualmente semelhantes só
pela forma; registrar dúvidas, não inventar rótulos.

```sh
python -m visitor_forge_2d.source_semantic_parts corpus manifest.json --output parts.json
python -m visitor_forge_2d.source_semantic_parts benchmark --corpus parts.json --corpus-sha HASH --output validation.json
python -m visitor_forge_2d.source_semantic_parts predict --corpus parts.json --corpus-sha HASH --mask unknown-part.png --output prediction.json
```

O reconhecimento recebe uma máscara de parte já fornecida, não procura
partes automaticamente em uma folha. Compara vizinho mais próximo e
protótipo médio por categoria/papel, aprendidos exclusivamente no train.
Usa cosine >= .92 e margem >= .035 entre dois rótulos, senão abstém.
São limiares iniciais não calibrados, não probabilidades. Mede cobertura,
acurácia total e entre decisões, contagens por papel; status measured
requer dois papéis presentes no treino e holdout. Usar --split test
apenas após congelar parâmetros; não ajustar a partir do teste.
A validação do corpus recompõe descritores a partir de assinaturas,
mas não reabre fontes no reconhecimento; usar somente corpus confiável.
Não há alteração de banco, R2, VPS, Colab ou checkpoints. Sem promoção
automática. Próxima etapa: detector de regiões candidatas e classificador
supervisionado com contexto e avaliação em famílias reais.

Continuação V2.7: [detector de regiões candidatas](A7_SOURCE_PART_DETECTOR.md).

Composição: [V2.9](A7_SEMANTIC_COMPOSITION.md).
