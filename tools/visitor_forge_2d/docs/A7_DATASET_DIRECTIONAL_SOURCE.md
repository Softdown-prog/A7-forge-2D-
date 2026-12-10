# V7.1 — projeções a partir de receita frontal real

A V7.0 validou quatro vistas para uma receita procedural fixa.
A V7.1 aceita uma receita frontal de qualquer origem compatível,
incluindo anatomy-recipe.json do resultado de anatomia e aparência
V6.0, com hash canônico do dressed-handoff.json (recipeSha256).
Não gera outra anatomia nem troca a seed. Usa a mesma geometria
de projeção ortográfica e os priors de profundidade do Dataset
Forge V0.7.4, sem malha ou transformação de PNG. O corpo vestido
mantém materiais, cores e identidade das partes. Equipamentos
externos não integram a receita de corpo e não são projetados;
o relatório deixa essa restrição explícita. Não é um personagem
completo equipado nem uma inferência neural de profundidade.

```sh
python -m visitor_forge_2d.dataset_directional_source --recipe anatomy-recipe.json --recipe-sha HASH_CANONICO --dataset-checkout /checkout/v074 --render-checkout /checkout/v062 --output source-out
```

Valida a receita no assemble original, projeta 16 partes por vista,
registra visibilidade/contato e conserva PNGs válidos. A V7.0
revalida o job completo e exige paridade pixel a pixel com V5.2.
Qualquer falha bloqueia o atlas; sem substituição de vista.
Receita, diagnósticos e recibos preservados. A família de teste
long_limbed permanece excluída. Código 0 review_required, 3
bloqueado, 2 falha de contrato. O smoke de personagens testa a
receita frontal realmente inferida pelo piloto sintético treinado,
não os pesos da VPS. Um bloqueio de projeção é resultado
diagnóstico válido, não aprovação do atlas.

V7.2 deve melhorar a oclusão dependente de profundidade e distinguir
oclusão legítima de defeito geométrico. A referência artística
do Terrania permanece inspiração, sem benchmark neste marco.

Continuação: [profundidade V7.2](A7_DATASET_DIRECTIONAL_DEPTH.md).
