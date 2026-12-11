# Campanha orgânica CPU V1 — executor local

Orquestra os três modelos existentes por perfil (madeira, folhagem hierárquica, rocha): ajuste e avaliação do acabamento OOD em lote próprio, ajuste e avaliação da geometria intra-domínio e da distribuição paramétrica intra-domínio. Até 18 etapas sequenciais, um subprocesso por vez, BLAS/OMP com uma thread, timeout explícito por etapa (até 1800 s). Não usa GPU, rede, APIs ou outro worker. Não modifica SQLite, R2, Drive, serviços ou cron do runtime. Não envia dados/pesos ao Git. Nenhuma etapa renderiza árvore ou promove arte automaticamente.

Pré-requisitos: Python 3.11+ com pacote Visitor Forge e extra neural já instalado em ambiente autorizado, NumPy compatível com CPU da VPS, corpus intra-domínio V0.8.0 verificado pelo upstream e lotes OOD com mapas V0.7.8 compatíveis (wood-v1, foliage-v1, rock-v1). A versão upstream V0.8.5 (738c41d) possui experimentos adicionais não aceitos implicitamente. Os lotes OOD e corpus intra-domínio são protocolos separados; não agregar as métricas ou afirmar independência cruzada. Usar hashes SHA256 dos arquivos corpus.json e batch.json fornecidos por fonte confiável. Exemplo de configuração (substituir caminhos e hashes):

```json
{
  "schema":"A7_ORGANIC_CAMPAIGN_V1",
  "corpus":{"path":"/data/organic-domain","sha256":"HASH_CORPUS"},
  "surfaceBatches":{
    "wood-v1":{"path":"/data/wood-ood","sha256":"HASH_WOOD"},
    "foliage-v1":{"path":"/data/foliage-ood","sha256":"HASH_FOLIAGE"},
    "rock-v1":{"path":"/data/rock-ood","sha256":"HASH_ROCK"}
  },
  "profiles":["wood-v1","foliage-v1","rock-v1"],
  "evaluationSeed":8103,
  "timeoutSeconds":300
}
```

```sh
python -m visitor_forge_2d.organic_training_campaign --config campaign.json --config-sha HASH_CONFIG --output /data/review/campaign-001 --plan-only
python -m visitor_forge_2d.organic_training_campaign --config campaign.json --config-sha HASH_CONFIG --output /data/review/campaign-001
python -m visitor_forge_2d.organic_training_campaign --config campaign.json --config-sha HASH_CONFIG --output /data/review/campaign-001 --resume
```

Plan-only verifica cabeçalhos e configuração, não treina. Executar somente em janela de recursos aprovada e com limites existentes do host; timeout não equivale a cgroup nem garantia de RAM. Não executar simultaneamente com worker ocupado; este executor NÃO adquire a lease do worker, não é job remoto MCP e não deve ser ativado automaticamente. Para a primeira execução, usar piloto pequeno (por exemplo 10 exemplos/família/seed, 2 grupos train e 1 validation), medir RSS e tempo antes de escalar. Corpus exige mínimo 8 exemplos por família para distribuição. A campanha é local e experimental, nenhum treino iniciado nesta edição.

Cada etapa gera arquivo JSON exclusivo, log e progresso em stdout. state.json atômico registra plano, hashes e etapas concluídas; lock advisory Linux impede dois operadores na mesma pasta. Retomada verifica configuração, plano e hashes, reaproveita apenas prefixo confirmado e conserva arquivos órfãos com nome distinto. Não retoma dentro da regressão, apenas por etapa. Nenhum resultado positivo é presumido pelo status completed: significa somente que processos terminaram e arquivos foram registrados. Revisar métricas e baselines e executar geração/validação de render separadamente. Sem integração automática ao Painel/R2; futura adaptação precisa preservar lease, limites, evidência e aprovação manual. Não alterar runtime legado para contornar limites.

Integração opcional: [runbook do worker](../../runtime/ORGANIC_CAMPAIGN_RUNBOOK.md).
