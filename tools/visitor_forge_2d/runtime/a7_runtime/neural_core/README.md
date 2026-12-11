# Núcleo neural do runtime

Separação física de aprendizado e operações. Módulos mantêm o conteúdo original, os formatos de dados, os nomes de importação e os comandos de subprocesso. Não usar `a7_runtime.neural_core.<módulo>` como API: o grupo não tem __init__.py e a raiz pública estende __path__.

- [native_neural.py](native_neural.py) — Treino visual nativo offline.
- [neural.py](neural.py) — Treino e agenda neural, integração com fila existente.
- [neural_backup.py](neural_backup.py) — Backup e validação de checkpoints.
- [neural_engine.py](neural_engine.py) — Backend numérico CPU.
- [neural_exchange.py](neural_exchange.py) — Intercâmbio de checkpoints e handoff Colab.
- [neural_incremental.py](neural_incremental.py) — Aprendizado incremental.
- [organic_campaign.py](organic_campaign.py) — Agenda de campanhas orgânicas no worker existente.
- [part_classifier.py](part_classifier.py) — Classificador supervisionado de partes.

## Operação e contratos

- [Microtreino CPU](../../NEURAL_RUNBOOK.md), [treino nativo](../../A7_NATIVE_NEURAL_RUNBOOK.md), [classificação](../../A7_PART_CLASSIFIER_RUNBOOK.md).
- [Handoff Colab](../../COLAB_RUNBOOK.md), [campanha orgânica](../../ORGANIC_CAMPAIGN_RUNBOOK.md).
- [Runtime operacional](../README.md), [testes](../../tests/).

Checkpoints, SQLite, backups, corpus e volumes não são movidos. O worker usa os entrypoints públicos existentes. Docker precisa incluir este grupo via Dockerfile.dockerignore; o smoke da imagem verifica os oito caminhos antes do treino. Não alterar a política de CI ou implantar a imagem sem validação.
