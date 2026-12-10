# V5.1 — roupas, materiais e equipamentos procedurais

Camada frontal experimental sobre V4.5/V5.0. Recebe rig explícito,
aparência original e A7_CHARACTER_OUTFIT_V1. Pode usar rig previsto
pela V5.0, mas não executa ou modifica pesos. Roupas iniciais são
alterações de cor, brilho e material de partes existentes; não
mudam a silhueta do corpo, não simulam tecido nem são aprendidas.

Equipamento usa primitivas analíticas em coordenadas locais de um
osso (unidades normalizadas do canvas, não pixels). Cada item tem
1..8 peças, até 8 itens/32 peças no contrato. A posição e rotação
acompanham o pivô e a orientação local; dimensões são explícitas.
Camada behind/front em relação ao corpo, ordem de itens e peças
é a ordem declarada. Não há profundidade 3D ou oclusão por membros
individualmente. A geometria e iluminação usam o backend V0.6.2.

```json
{"schema":"A7_CHARACTER_OUTFIT_V1","wardrobe":{"torso":{"color":[40,90,160]}},"equipment":[{"id":"staff","bone":"right_hand","layer":"front","contact":[0,0],"minVisible":0.1,"pieces":[{"formula":"capsule","center":[0,0.15],"radii":[0.035,0.25],"depth":0.08,"angle":0,"color":[120,80,40],"ambient":0.34,"specular":0.08}]}]}
```

Contato local deve estar dentro da máscara integral do osso e da
união das peças no pixel projetado. Peças devem conectar por
sobreposição e não tocar borda do canvas; visibilidade mínima
explícita por item, medida após composição. Nenhuma busca de
contato, ajuste automático ou fallback. Se falhar, registra motivo
e diagnóstico; não emite candidate.png. Materiais opcionais usam
contrato upstream completo; null no patch remove material.
Troca de roupa exige receita geométrica, frames, contatos e alpha
do corpo exatamente iguais antes/depois.

```sh
python -m visitor_forge_2d.dataset_character_appearance --rig rig.json --rig-sha HASH_CANONICO --appearance appearance.json --outfit outfit.json --dataset-checkout /caminho/dataset-v062 --output outfit-out
```

Opcional --pose pose.json da V4.5. Saídas: base/dressed PNG,
receitas, poses, outfit e recibos, candidate.png apenas quando
todos os gates passam. review_required não é aprovação artística.
Código 3 rejeição, 2 erro de contrato, 0 candidato experimental.
Sem deploy, treinamento, alteração de catálogo ou promoção.
Testes de composição raster usam imagens sintéticas; homologação
real do backend e qualidade visual continuam pendentes. A próxima
V5.2 exige vistas reais, não espelhamento da frente.

Continuação: [projeções direcionais V5.2](A7_DATASET_CHARACTER_VIEWS.md).
