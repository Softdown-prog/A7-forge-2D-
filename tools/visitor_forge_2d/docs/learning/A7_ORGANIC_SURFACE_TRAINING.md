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

## Aplicação experimental V1

O consumidor de inferência offline é `visitor_forge_2d.organic_surface_application`. Usa um modelo exportado pelo fit e um manifesto de mapas originais, sem imagem-alvo. O manifesto A7_ORGANIC_SURFACE_INPUT_V1 contém exatamente schema, recipe, recipeSha256 (JSON canônico do Dataset) e maps, com chaves mask, depth, normal, materials, albedo, cada qual contendo path relativo e sha256 dos bytes. Resolução 64..256, mesmos eixos, semântica, tipos PNG e materiais do perfil V0.7.6. Pode ser fornecido por outro renderer apenas quando ele produzir mapas equivalentes; não converter máscaras de partes em materiais ou alturas sem validação.

```sh
python -m visitor_forge_2d.organic_surface_application --model wood-model.json --model-sha HASH_MODELO --input input.json --input-sha HASH_MANIFESTO --output review-wood
```

Saída: candidate.png, analytic-baseline.png e report.json (hashes, alfa preservado e diferença RGB em relação ao baseline). Diferença não é ganho nem critério de promoção. Não há target, ajuste automático, treino, deploy ou escrita na VPS. A integração do renderer nativo permanece pendente até existir um produtor de mapas compatível; não reativar módulos históricos ou duplicar o gerador do Dataset. Testes de contrato adicionados, não executados.

## Sincronização V0.7.8

Dataset [0f047f1](https://github.com/Softdown-prog/A7-dataset-/tree/0f047f14b868db324ab60c18585eefb96d73847d) fornece dois perfis adicionais. Os domínios anteriores mantêm contrato e identificação dos pesos. Novos domínios de ajuste independente: `canopy` (folhagem hierárquica, ramos/folhas/nervuras; validação fern_fronds) e `weathered-rock` (pedra/musgo contínuo; validação stratified_rock). Ambos têm famílias de teste reservadas. O mapa parts é validado como ID de parte visível, nunca tratado como material; nervura ganha dois termos próprios. Blend é peso contínuo de musgo, não ID. Os modelos novos registram revisão V0.7.8 e nomes de atributos específicos. Não mesclar perfis ou pesos.

O comando `organic_map_bridge` executa somente o renderer original 2D de um checkout limpo e fixado V0.7.8 (ambiente CPU NumPy/Pillow preparado pelo operador). Não usa o render volumétrico, não clona, instala ou inicia treinamento; não exporta a imagem-alvo nem permite família reservada. Checkout confiável é pré-requisito, subprocesso não é sandbox. Gera input.json, mapas com hashes e receipt.json. Use o SHA inputSha256 do recibo no comando de aplicação existente.

```sh
python -m visitor_forge_2d.organic_surface_training fit --domain canopy --batch out/foliage --batch-sha HASH --output canopy-model.json
python -m visitor_forge_2d.organic_surface_training fit --domain weathered-rock --batch out/rock --batch-sha HASH --output rock-model.json
python -m visitor_forge_2d.organic_map_bridge --recipe recipe.json --recipe-sha HASH_CANONICO --dataset-checkout /checkout/v078 --output maps-out
```

A aplicação aceita os mapas específicos adicionais (parts/blend), mantém o alfa e compara Lambert. Ainda é acabamento condicionado a geometria autoral, não treinador de hierarquia ou de formas. A integração nativa 2D independente do renderer externo continua pendente; aguardar contrato do exportador supervisionado upstream para a inferência de receitas. Nenhum teste, CI, deploy ou treino executado nesta mudança.

Continuação: [treinador geométrico intra-domínio V1](A7_ORGANIC_GEOMETRY_TRAINING.md), separado dos modelos de acabamento.
