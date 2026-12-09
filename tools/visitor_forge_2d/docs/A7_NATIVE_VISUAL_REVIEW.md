# V2.4 — revisão nativa e corpus por famílias

O piloto V2 continua imutável. A revisão recalcula a extração do original
e vincula o recibo ao SHA da fonte, relatório, região, máscara e anotação.
A aprovação exige inspeção humana e inclusão explícita do hash do recibo
no manifesto. Um hash sozinho não autentica a identidade do revisor.

## Revisar

```sh
python -m visitor_forge_2d.native_visual_review review source.png --region 0 --output receipt.json
# Para imagens opacas, incluir --annotation mask-human.png
# Se o piloto usou layout explícito, incluir --layout layout.json
```

Anotação é máscara manual PNG L de valores 0/255, no tamanho exato do
recorte nativo. Alfa sem anotação é comparado ao alfa original limiar 128.
Com anotação, os gates iniciais são IoU >= .90, F1 de contorno >= .90
(tolerância de 2 pixels nativos), diferença zero nas regiões internas
fechadas. São parâmetros experimentais conservadores, não calibração em
dados reais. A comparação de buracos não resolve aberturas ao exterior.
Não corrige nem preenche o original; candidatos reprovados precisam de
nova extração/correção em fase separada. Métricas não substituem revisão
da categoria, texto, ornamentos, contorno ou semântica do sprite.

## Montar corpus

Manifesto privado com 15..512 fontes; campos por exemplo:

```json
{
  "contract":"A7_NATIVE_REVIEW_MANIFEST_V1",
  "examples":[
    {"source":"sheet.png","layout":null,"region":0,"annotation":null,
     "family":"wizard-a","split":"train","acceptedReceiptSha256":"HASH_REAL_DO_RECIBO"}
  ]
}
```

Exemplo ilustrativo de uma linha; completar pelo menos 9 fontes de treino,
3 de validação e 3 de teste, distribuindo famílias inteiras manualmente.
Usar um quadro representativo por fonte, sem duplicar folha ou descritor.
Não atribuir família automaticamente pelo nome do arquivo.
Cópias e variantes quase iguais com famílias erroneamente diferentes
ainda podem vazar; revisar a curadoria. O teste fica fora do ajuste.

```sh
python -m visitor_forge_2d.native_visual_review corpus manifest.json --output corpus-v2.json
```

A saída é um novo contrato offline A7_NATIVE_REVIEWED_CORPUS_V1, com
36 características e origem V2. Não é um snapshot V1 do agendador nem
entrada direta do handoff Colab existente. Não importar, mesclar pesos
ou iniciar treino automático. O próximo passo é um treinador isolado
para este contrato, que preserve o conjunto de teste e permita comparar
baseline, NumPy e Python puro. Não publicar os JSONs privados no GitHub.
Não grava no Drive, PostgreSQL, R2 ou SQLite. O CI usa imagens sintéticas;
a homologação com referências reais continua necessária.

Treinador offline: [V2.5](../runtime/A7_NATIVE_NEURAL_RUNBOOK.md).
