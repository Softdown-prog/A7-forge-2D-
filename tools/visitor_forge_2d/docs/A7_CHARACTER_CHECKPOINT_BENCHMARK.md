# V6.1 — comparação de checkpoints de personagens

Executor offline de avaliação operacional de dois pares de pesos:
baseline e candidate, cada qual com anatomia e aparência V6.0.
Não coleta pesos, não consulta R2, não modifica a VPS e não duplica
o MCP/observabilidade sob responsabilidade do Dot. O executor é
consumidor de checkpoints explícitos, já acessíveis localmente.
Não publicar saídas privadas no GitHub público.

## Entrada

A7_CHARACTER_CHECKPOINT_BENCHMARK_JOB_V1 contém checkpoints
(baseline e candidate; cada um anatomy e appearance, cada modelo
reportSha256 e weightsSha256) e cases (1..64 casos distintos).
Cada caso contém id, attributes (contrato V5.0 frontal), style,
baseAppearance (aparência explícita de 16 partes) e
allowExtrapolation (booleano, preferir false). Congelar
semantic_knowledge.digest(job) antes da execução.
Pelo menos um hash de pesos deve diferir. O mesmo caso é executado
com ambos os pares sem alvo, sem fallback e com gates V6.0 intactos.

```sh
python -m visitor_forge_2d.dataset_character_benchmark \
  --job benchmark-job.json --job-sha HASH_SEMANTICO \
  --dataset-checkout /checkout/v070 --render-checkout /checkout/v062 \
  --baseline-anatomy-run /runs/base-anatomy/model \
  --baseline-appearance-run /runs/base-appearance/model \
  --candidate-anatomy-run /runs/new-anatomy/model \
  --candidate-appearance-run /runs/new-appearance/model \
  --output benchmark-out
```

Verifica os recibos, identidades de modelos, rig, aparência, PNG,
backends e condição. Preserva cada previsão e imagem validada, bem
como motivos de rejeição, contagens, cobertura por par, casos
recuperados/regredidos, ambos válidos ou ambos inválidos e igualdade
RGBA nos pares válidos. Falhas de execução contam no denominador,
não são omitidas. Saída benchmark.json e pastas por par/caso.
Código 0 relatório sem erro operacional (mesmo com rejeições de
modelo), 3 relatório com erros operacionais, 2 contrato inválido.
Não copia pesos nas saídas. Sem rede e sem escrita em model-run.

Cobertura é a fração de casos com candidato que passa os gates,
não uma medida de qualidade visual nem generalização. Igualdade
RGBA não mede beleza; revisão humana continua necessária.
O benchmark não lê conjunto de teste reservado nem declara que
as condições são inéditas; registra domínio de cada previsão.
Não seleciona um vencedor nem promove. Para comparar novas
rodadas, congelar as mesmas condições, aparência e protocolo.
Os testes do executor usam recibos sintéticos; a paridade raster
real da V6.0 é separada. Homologação com checkpoints reais depende
da disponibilização pelo Dot e ainda não foi executada.

Continuação: [lote piloto V6.2](A7_CHARACTER_PILOT.md).
