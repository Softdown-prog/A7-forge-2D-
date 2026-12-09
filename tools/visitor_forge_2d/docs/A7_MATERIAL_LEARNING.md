# V3.4 — aprendizado de aparência de materiais 2D

Piloto offline de paletas e reconhecimento de aparência, sem modelos
3D, GPU, novas dependências, steps neurais ou alteração de checkpoints.
Rótulos como madeira, metal, pedra, tecido e pele são explicitamente
anotados pelo operador; cor e textura não comprovam material físico.

## Amostra e corpus
```sh
python -m visitor_forge_2d.material_learning sample --form part.json --source source.png --annotation mask.png --part-sha HASH_S2 --material wood --output sample.json
```
Recalcula recibo S2, usa apenas pixels plenamente opacos dentro da
máscara revisada e do crop nativo (até 256 por eixo, mínimo 32 pixels,
três bandas e cobertura vertical >= .4). Extrai média RGB, dispersão
tonal e gradientes adjacentes X/Y pelo descritor reference_material_texture.
Oito bandas horizontais de RGB médio, posição Y e contagem.
Não retém textura raster. Operador revisa o rótulo e hash da amostra.

Manifesto A7_MATERIAL_LEARNING_MANIFEST_V1, projectId e examples
(1..128). Cada entrada tem family, split, form, source, annotation,
partReviewSha256, material, acceptedSampleSha256. Caminhos relativos
ao manifesto. Recalcula amostras; bloqueia duplicação do mesmo recibo,
fontes e famílias cruzando splits. Hashes não autenticam revisores;
variantes correlacionadas devem ser agrupadas manualmente.

```sh
python -m visitor_forge_2d.material_learning build samples.json --output materials.json
python -m visitor_forge_2d.material_learning fit --corpus materials.json --corpus-sha HASH --output model.json
python -m visitor_forge_2d.material_learning evaluate --corpus materials.json --corpus-sha HASH --output validation.json
```

Ajusta gradiente vertical RGB por mínimos quadrados ponderados nas
bandas, limita canais a 0..255 e agrega medianas com peso igual por
família. Exige duas famílias de treino por material. Compara em
validation/test erro absoluto RGB médio das bandas contra perfil
plano do mesmo material, ganho macro por família e classificação
cor versus cor+textura (prototípica, com abstenção). Métrica de banda
não mede textura pixel a pixel. --split test somente após congelar
escolhas. Modelo recomposto do corpus exato. Sem dados suficientes,
não inventa perfil. Não infere luz, sombra física, reflexo ou textura
procedural; gradiente é aproximação de aparência observada.

## Aplicação em componente
```sh
python -m visitor_forge_2d.material_learning recolor --corpus materials.json --corpus-sha HASH --form component-form.json --source source.png --component-sha HASH_COMPONENTE --slot wood --material wood --output recolor-dir
```
Revalida recibo de componente, muda somente fill da paleta solicitada,
renderiza antes/depois e exige alfa idêntico byte a byte. A paleta
do renderer atual interpola por Y do canvas inteiro; esta avaliação
é local ao componente, não prova resultado em uma composição de
outra escala/posição. Exporta novos formulário, recibo observado,
receita e PNGs antes/depois. Não aprova, não modifica original, não
escreve em banco, R2, Drive ou VPS. O resultado não é uma aprovação
de material; revisão visual e teste real continuam necessários.

Continuação: [executor integrado V3.5](A7_AUTONOMOUS_COMPOSITION.md).
