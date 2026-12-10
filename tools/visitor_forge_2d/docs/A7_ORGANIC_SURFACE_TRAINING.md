# A7 — treinadores CPU de acabamento orgânico V1

Contrato de consumo observado no Dataset Forge V0.7.6, [d96ee6c](https://github.com/Softdown-prog/A7-dataset-/tree/d96ee6c0d17bf4a4521eee50896676f6ce35ac24). Este módulo pertence ao Forge, não gera nem modifica corpus, não replica o gerador ou o futuro treinador de receitas do Dataset. Não altera pins dos adaptadores existentes. Não usa GPU ou PyTorch; utiliza o extra neural NumPy já existente.

Três modelos independentes: **wood** (ramos, casca e toco com raízes; log cortado na validação), **foliage** (folhas simples; outra família de folha na validação) e **stone** (pedra arredondada; pedra facetada está reservada para teste, portanto não há família de validação). Raízes isoladas root_fork pertencem ao teste e não entram no fit. Não há ainda corpus de copas completas, nem modelo de geometria, hierarquia de ramos, raízes isoladas ou desenho a partir de texto.

O ajuste aprende coeficientes RGB por mínimos quadrados regularizados, usando albedo, normal, iluminação autoral, relevo relativo e rótulo de material. A matriz é acumulada por sprite (peso igual por sprite). O resultado é um acabamento condicionado aos mapas fornecidos, não uma rede generativa. A função predict aceita mapas sem imagem-alvo e preserva a máscara alfa binária. Não é integrada automaticamente ao renderer nativo ou ao runtime. Não aprende a gerar máscaras, profundidade ou albedo.

## Operação explícita e offline

Instalar o extra neural do pacote (já disponível no pyproject). Gerar/obter lotes com mapas completos no Dataset separadamente. Fixar externamente SHA-256 dos bytes de batch.json; usar apenas fonte confiável. O leitor valida hash de manifesto, IDs de receita, hashes de PNGs, raster RGBA, dimensões, modalidades e família/split. Não reexecuta o renderer upstream; a auditoria de geração permanece no Dataset. Hash não é aprovação humana nem prova de origem. Limites: 4096 linhas por split, PNG até 2 MiB, manifesto até 32 MiB, canvas 64..256.

```sh
python -m visitor_forge_2d.organic_surface_training fit --domain wood --batch out/wood --batch-sha HASH_BATCH --output wood-model.json
python -m visitor_forge_2d.organic_surface_training fit --domain foliage --batch out/organic --batch-sha HASH_BATCH --output foliage-model.json
python -m visitor_forge_2d.organic_surface_training fit --domain stone --batch out/organic --batch-sha HASH_BATCH --output stone-model.json
python -m visitor_forge_2d.organic_surface_training evaluate --model wood-model.json --model-sha HASH_ARQUIVO_MODELO --batch out/wood --batch-sha HASH_BATCH --output wood-validation.json
```

Fit abre somente train.jsonl. Evaluate abre somente validation.jsonl; não há comando para teste. Reporta MAE RGB em [0,1] por sprite, contra albedo plano e iluminação Lambert analítica. O alvo atual já é analítico; um modelo pode não superar Lambert, e mesmo melhora não comprova qualidade artística. Sem validação retorna no_validation_family com métricas nulas. Não alterar splits para fabricar métricas. Os hashes de treino bloqueiam duplicatas exatas na validação. Arquivos de saída novos, sem sobrescrever. Não publicar pesos, promover sprites, alterar VPS ou iniciar treino por push.

Próximos: homologar lotes reais com agente Dataset, exportador/decoder de receitas orgânicas e corpus hierárquico versionado; só então construir treinadores de forma/composição, adaptar mapas do renderer nativo e avaliar transferência visual. Testes de contrato adicionados, ainda não executados (política manual do proprietário).
