# V6.5 — homologação técnica frontal integrada

Consome a saída congelada V6.2, reexecuta auditoria V6.3 e
encaminha somente falhas explícitas de clipping à V6.4.
Candidatos sem flags são preservados byte a byte, sem re-render.
Falhas sem evidência, semânticas e operacionais permanecem
bloqueadas. A política integrada autoriza translação de até
3 px, 24 tentativas, sem mudança de raios (essa correção exige
job V6.4 separado com papéis explicitamente autorizados).
Exige reprodução exata do recibo inicial antes de aceitar reparo.
Reavalia margem, conectividade, diversidade RGB e duplicatas
exatas entre candidatos finais; não mede qualidade artística.
Mantém todos os casos no denominador e não altera a fonte.

```sh
python -m visitor_forge_2d.dataset_character_qualification --pilot-dir pilot-out --pilot-sha HASH_RESULTADO --dataset-checkout /checkout/v062 --output qualification-out
```

Saídas: qualification.json, visual-review.json, folha diagnóstica
qualification-board.png e recibos de refinamento por caso.
Código 0 technical_review_required: todos os casos sem flags
pendentes e sem duplicatas exatas; 3 bloqueado; 2 erro de entrada.
Nenhum resultado é aprovado ou promovido. Nenhum peso é copiado.

No smoke público, --probe-clipping provoca uma translação de um
rig válido sem equipamento até a borda mais próxima e executa
V6.4 com o backend real. O probe registra a recuperação ou falha
em relatório separado, sem alterar a cobertura natural. Falha
do probe bloqueia o smoke integrado. Não usa modelo da VPS.
As nove condições frontais são do corpus de treino, não teste
independente. Sem homologação de quatro vistas, animação, arte
ou runtime Terrania. Pesos reais ainda dependem de publicação
privada verificável. O Dataset Forge V0.7.4 tem propostas
direcionais e laboratório; novos contratos não foram migrados
automaticamente neste marco.

Continuação: [integração direcional V7.0](A7_DATASET_DIRECTIONAL_REVIEW.md).
