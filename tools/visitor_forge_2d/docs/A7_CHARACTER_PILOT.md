# V6.2 — lote piloto frontal

Suite fixa frontal-pilot-96-v1: 3 famílias de treino × 3 estilos
(traveler, guard, mage), 9 condições em 96 px. Opcionalmente 3
condições compact de validação com extrapolação explícita.
Não usa a família long_limbed reservada ao teste. A aparência base
é explicitamente autorada, comum a todos, sem referência-alvo.
Não são personagens definitivos do Terrania nem quatro vistas.

Fornecer identities.json com anatomy e appearance, cada um
reportSha256 e weightsSha256 (hashes originais), conforme V6.1.

```sh
python -m visitor_forge_2d.dataset_character_pilot plan --identities identities.json --output pilot-job.json
python -m visitor_forge_2d.dataset_character_pilot execute --job pilot-job.json --job-sha HASH_IMPRESSO --dataset-checkout /checkout/v070 --render-checkout /checkout/v062 --anatomy-run /runs/anatomy/model --appearance-run /runs/appearance/model --output pilot-out
```

Reaproveita o V6.0 e a auditoria de recibos V6.1, sem alterar os
modelos. Cada caso mantém o resultado e as imagens reais disponíveis.
review-board.png é painel diagnóstico RGB com PNGs RGBA nativos
sobre xadrez e NO CANDIDATE para falhas, sem fallback visual.
pilot.json registra identidades, hash fixo das condições,
cobertura e rejeições; os mesmos cases podem compor job V6.1.
Código 3 se algum erro operacional ou zero candidatos; 0 se
há candidatos e nenhum erro operacional; 2 contrato inválido.
Sem promoção automática. Não equivale a avaliação independente
de generalização nem qualidade artística.

## Smoke público isolado

O workflow A7 Character Pilot Smoke treina dois modelos pequenos
em corpus procedural sintético público no runner hospedado,
em checkouts fixados, depois executa o lote. Não usa os pesos
da VPS, o R2 ou os dados privados. Publica relatório e imagens
de diagnóstico do smoke, não os pesos. Um smoke com zero
candidatos não é aprovação de qualidade. O acesso aos pesos reais
continua sob responsabilidade da integração do Dot.

Continuação: [diagnóstico V6.3](A7_CHARACTER_VISUAL_REVIEW.md).
