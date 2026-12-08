# Cavaleiro V01 — blockout estático procedural

Primeira receita autoral inspirada na prancha original source.webp, usando
somente as primitivas existentes do motor. Não é reconstrução 3D inferida.
48 partes agrupadas em 11 regiões: elmo, rosto,
pluma, tronco, braços, mãos, tabardo, pernas, pés, espada e escudo.
A pose é de guarda; profundidade, traseira e dimensões são hipóteses.
Não foram criadas animações ou rigs para não conflitar com o trabalho de IK
da issue #151. A geometria não foi homologada visualmente.

Os slots de máscara são uma partição exata dos IDs de partes: armor,
cloth (pluma e tabardo), sword, shield, fixed. São máscaras de revisão,
não decisão de personalização do jogador. Armas e escudo independentes
facilitam a evolução posterior, mas não implementam troca de equipamentos.
As famílias regions e materials ajudam a conferir oclusão.
A receita compilada da ficha deve ser idêntica ao JSON salvo.

## Piloto de fitting

```sh
python -m visitor_forge_2d.reference_fit --recipe projects/terrania/knight/knight_v01.recipe.json \
 --report projects/terrania/knight/reference.summary.json \
 --detail projects/terrania/knight/reference.detail.json \
 --groups projects/terrania/knight/reference.fit-groups.json \
 --action idle --index 0 --additional-indices 1 2 3 4 5 --direction south \
 --height 96 --rounds 3 --output /tmp/knight-fit.json
```

South é hipótese aproximada para a vista oblíqua da referência.
Mesma câmera e escala fixas; até 25 avaliações com quatro grupos.
Ajustes são propostas, não alterações na receita original.
Teste renderiza quatro direções reais com luz do perfil Terrania e altura
visível de referência 96 px; verifica partições exatas de alfa e emite
A7_KNIGHT_FIT_METRICS. Não compara a pose estática a ataques ou mortes.
Não exigir ganho artificial no teste. Sem aprovação visual, sem integração
ao jogo. Medir IoU e tempo reais somente após execução do CI.
