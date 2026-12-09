# V2.7 — propostas de componentes em referências 2D

Piloto offline: usa o extrator nativo V2 e suas caixas, incluindo layout
explícito quando necessário. Dentro de cada região observada, gera
propostas por conectividade 4-vizinhos do primeiro plano e por
componentes conectados de cor (quantização RGB fixa de 48 unidades).
Mede geometria pelo descritor existente. A máscara PNG mantém resolução
original, sem preencher buracos ou incorporar pixels fora do suporte.
Cada proposta guarda coordenadas absolutas, área, método, SHA da máscara,
descritor e overlay para revisão.

```sh
python -m visitor_forge_2d.source_part_detector sheet.png --output proposals
# opcional: --layout layout.json --corpus parts.json --corpus-sha HASH
```

Com corpus S2 revisado, compara a forma de cada proposta com protótipos
aprendidos no treino; preserva a abstenção. Não usa o teste para aprender.
Sem corpus, não inventa rótulo. Cor semelhante não demonstra propriedade
semântica: sombras, roupa e equipamento podem fragmentar um componente;
partes adjacentes de mesma cor podem ficar unidas. Não é segmentador
neural nem detector de articulações. Uma proposta de primeiro plano
inteiro pode coexistir com partes menores. Não é classificação calibrada.

Limites: folha 4 MP, região 1 MP, até 16 regiões, 12 maiores componentes
por método/região, mínimo 12 pixels, 48 propostas totais e 32 MiB de
artefatos derivados. Seleção determinística por área; duplicatas exatas
da mesma região são agrupadas. Registra descartes e limitações, não
interpreta fundo ambíguo. Custo de CPU/memória ainda exige homologação
real. A fila permanente e os contratos anteriores ficam intactos.

## Medição

A API `evaluate(report, assets, annotations)` recebe o relatório e os
bytes dos artefatos retornados por inspect, e uma sequência de tuplas
(formulário S2, bytes da fonte, bytes da máscara anotada).
Confere hash e fonte e mede a melhor IoU nativa de cada anotação contra
as propostas. Reporta recall de propostas em IoU .50/.75/.90.
Não mede precisão sem um inventário completo das partes, não confirma
rótulos e não autentica anotações. Usar folhas/famílias não usadas no
treino do reconhecimento. Medir também falsos positivos manualmente,
tempo, RSS e partes omitidas; comparar parâmetros só na validação.

Revisar overlay, corrigir máscara e criar recibo S2 antes de alimentar
qualquer corpus. Nenhuma proposta é automaticamente aceita ou gravada
no banco/R2; não altera fonte nem campanha neural. Próximo passo:
classificador supervisionado e detector com contexto espacial, após
medir cobertura em referências reais.

Continuação: [classificador supervisionado V2.8](../runtime/A7_PART_CLASSIFIER_RUNBOOK.md).
