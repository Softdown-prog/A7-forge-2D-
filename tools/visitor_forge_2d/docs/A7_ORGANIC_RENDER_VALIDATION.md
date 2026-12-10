# Avaliação de render orgânico em lote V1

Avalia o modelo geométrico existente sobre o corpus **intra-domínio V0.8.0** e o renderer analítico fixado V0.7.8. Não confundir com OOD ou avaliação de acabamento. Dataset V0.8.1 e refinamentos correlacionados observados na main upstream e0cfe28 ainda não são aceitos automaticamente: não misturar versões nem alterar pins silenciosamente.

Preparar antes de ver os resultados um JSON de contrato A7_ORGANIC_RENDER_VALIDATION_PRESET_V1 com schema, profile, perFamilyPerSeed (1..16) e forms (mapa família -> formulário A7_ORGANIC_AUTHOR_INPUT_V1 completo). Usar exatamente as famílias de treino oficiais e somente campos autorais, canvas do corpus. Exemplo de formulário em A7_ORGANIC_RECIPE_COMPOSITION.md. Seed, orientação, luz, materiais e parâmetros não estimados devem ser escolhidos independentemente dos alvos. O hash fixa os bytes, mas não prova essa independência.

```sh
python -m visitor_forge_2d.organic_render_validation --corpus out/organic-domain --corpus-sha HASH_CORPUS --model geometry-wood.json --model-sha HASH_MODELO --preset presets-wood.json --preset-sha HASH_PRESET --dataset-checkout /checkout/v078 --output validation-render.json
```

Lê apenas manifesto de validation e verifica os hashes e ausência de duplicatas com o treino. Seleciona primeiros N índices em **cada** grupo de seed e família, até 64 casos totais; percorre todo o split do perfil para integridade. Não seleciona por erro ou resultado. Não faz ajuste de pesos. Renderiza uma baseline média por família e até 64 candidatos com os mesmos campos autorais. IoU compara alfa binário ao alvo. O RGB do alvo só é lido pelo verificador para validar raster/alfa, não como feature. Não lê test, não grava imagens permanentes, remove temporários. Abstenções numéricas contam como IoU zero na métrica principal; média dos aceitos é diagnóstico. Erros de renderer, integridade ou infraestrutura abortam sem publicar resultado parcial. Relatório por família, por caso, macro IoU, contagem de rejeições, hashes de modelo, corpus, preset e renderer. O relatório não aprova arte e não certifica geração autônoma. Escolher parâmetros novamente após observar validação exige novo conjunto para medir generalização. Testes adicionados, não executados.

Próximo: campanha CPU integrada aos artefatos existentes e um gerador sem máscara por distribuição aprendida com comparação de diversidade/validade. Nenhum treino, CI ou deploy iniciado aqui.

Continuação: [geração sem máscara por distribuição paramétrica](A7_ORGANIC_PARAMETER_DISTRIBUTION.md).
