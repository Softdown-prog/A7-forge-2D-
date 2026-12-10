# V7.0 — integração das propostas direcionais V0.7.4

O checkout Dataset Forge 42474dac1acdaf92342b33b0e270ef1dc72069f7 é fixado e verificado;
a inferência V6.0 e o render V0.6.2 permanecem disponíveis sem
migração implícita. Reutiliza directional_review.review e as
projeções ortográficas com priors de profundidade autorados,
18 graus de elevação. Não recupera profundidade de uma foto,
não é inferência neural multidirecional, não espelha PNG.
O compositor de ordem fixa ainda pode ocultar membros.

```sh
python -m visitor_forge_2d.dataset_directional_review --family balanced --seed 729 --size 96 --dataset-checkout /checkout/v074 --render-checkout /checkout/v062 --output direction-out
```

Preserva diagnósticos de cada osso (suporte/visibilidade, clipping,
contato e erro de âncora) e PNGs disponíveis, inclusive propostas
parciais. Sem seleção alternativa ou preenchimento de vistas.
Se houver job completo, verifica identidade, renderiza no executor
V5.2 e exige paridade RGBA em cada direção. Rejeição upstream ou
divergência bloqueia atlas candidato; os diagnósticos ficam.
Família long_limbed reservada ao teste não é consultada.
Sem treino, pesos, promoção, ou alteração do Terrania.
Código 0 review_required, 3 bloqueado, 2 falha de contrato.

Smoke dedicado executa uma condição procedural fixa em GitHub
hospedado e conserva o diagnóstico mesmo com projeção rejeitada.
Não é aprovação de quatro vistas. A V6.5 também corrige a
injeção de clipping: só desloca quando centros e âncoras
continuam no intervalo permitido pelo contrato original.

Direção artística futura: a referência de cenário do usuário
é apenas inspiração visual (vegetação orgânica, materiais,
sombreamento, terreno e coerência de escala), não benchmark,
dataset, alvo de treino ou asset publicado.
Próxima V7.1: melhorar propostas de quatro vistas a partir
de diagnósticos reais, sem substituir imagens rejeitadas.

Continuação: [projeções de receita frontal V7.1](A7_DATASET_DIRECTIONAL_SOURCE.md).
