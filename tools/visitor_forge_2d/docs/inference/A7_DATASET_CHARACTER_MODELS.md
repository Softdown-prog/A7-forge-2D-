# V6.0 — inferência canônica de anatomia e aparência

Dataset Forge V0.7.0, revisão 66c7e9c630b285cf35d45beacfa5853171127e70,
publicou AnatomyModel e AppearanceModel em NumPy. O novo caminho
reutiliza ambos diretamente; o adaptador V5.0 permanece legado,
sem alterações de compatibilidade. Não copia arquitetura nem pesos.
Usa checkout V0.7.0 para inferência e V0.6.2 para renderização V5.1;
dois checkouts limpos e fixados, sem atualizar versões implicitamente.

Modelo de anatomia prevê rig frontal (128 campos); aparência prevê
30 valores e quatro classes (três materiais de roupa e um item),
condicionada ao rig fornecido e estilo traveler/guard/mage.
Roupas limitadas a torso e braços superiores, tecido/metal, zero
ou um escudo pequeno/cajado na mão direita. Não aprende corpo
oculto, cabelo, rosto, tecido volumétrico ou quatro vistas.
A aparência base das 16 partes ainda é fornecida explicitamente.
Não corrige nem substitui predições rejeitadas.

```sh
python -m visitor_forge_2d.dataset_character_models --attributes attributes.json --style mage --base-appearance appearance.json --dataset-checkout /checkout/v070 --render-checkout /checkout/v062 --anatomy-run /runs/anatomy/model --appearance-run /runs/appearance/model --anatomy-report-sha HASH --anatomy-weights-sha HASH --appearance-report-sha HASH --appearance-weights-sha HASH --output character-out
```

attributes.json é o contrato frontal V5.0. Ambos os modelos precisam
de hashes originais de report/weights, protocolo experimental e
split upstream. Não lê corpus/teste. Extrapolação desligada por
padrão, opt-in explícito --allow-extrapolation. Preserva recibos,
vetores, rig, outfit e resultados V5.1; nenhuma promoção.
Rejeição de anatomia impede aparência, rejeição de aparência impede
raster. Candidato passa todos os gates existentes, não comprova arte.

## Paridade real de render (não qualidade neural)

O teste opcional test_actual_cross_repository_raster_parity usa
três amostras procedurais originais de V0.7.0 (não fixtures PNG),
compara a composição RGBA pixel a pixel com V5.1/V0.6.2.
Workflow A7 Dataset Character Parity (manual ou push dos três arquivos de contrato) usa runner hospedado,
checkouts públicos fixados e NumPy/Pillow; não toca VPS.
Não treina nem usa pesos de produção. A paridade com pesos reais
e avaliação independente do personagem permanecem pendentes.

Continuação: [benchmark V6.1](../A7_CHARACTER_CHECKPOINT_BENCHMARK.md).
