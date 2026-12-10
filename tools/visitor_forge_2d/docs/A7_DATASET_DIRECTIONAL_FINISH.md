# V7.4 — acabamento de superfície experimental

Reutiliza a receita frontal e os detalhes V7.3, sem alvo de
imagem. Aplica contraste local por papel/material e microtextura
analítica suave em cabelo, tecido e couro/cinto. Sem ruído aleatório,
textura metálica inventada ou pintura por cima de membros ocultos.
Olhos e superfícies muito pequenas são preservados. O deslocamento
é igual em R/G/B, limitado a 12 níveis e sem saturação forçada.
Alpha e silhueta são idênticos; nenhum ajuste de geometria.
As coordenadas são locais da projeção, não UV compartilhado 3D.
Não é aprendizagem artística ou garantia de coerência de textura
durante animação. Preserva originais e registra as mudanças.

```sh
python -m visitor_forge_2d.dataset_directional_finish --recipe anatomy-recipe.json --recipe-sha HASH_CANONICO --dataset-checkout /checkout/v074 --output finish-out
```

Opcional --style utiliza o JSON de V7.3. Rejeição V7.3 não vira
aprovação no acabamento; quatro vistas distintas, PNG <=1 MiB
e nenhum gate relaxado. Sem exigir alteração cosmética se não
houver superfície elegível. Saídas por vista: detail.png,
surface-labels.png, finish.png, relatório de mudanças e atlas
experimental. Revisão humana obrigatória. Nenhum peso, runtime,
arte de produção ou referência enviada pelo usuário é alterado.

CI A7 temporariamente manual por decisão do proprietário;
testes de contrato preservados e smoke manual atualizado.
V7.4 não homologada enquanto esses testes não forem executados.
