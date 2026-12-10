# V7.3 — detalhes de superfície visível

Modo experimental de detalhes autorados sobre a composição V7.2.
Exporta os rótulos vencedores de profundidade e limites completos
de cada parte na mesma execução. Confere SHA do PNG de rótulos,
silhueta, contagens de visibilidade e limites. Nunca desenha em
uma parte oculta. Usa coordenadas locais normalizadas, cabelo,
olhos, cinto, gola e acabamento de mangas; sem nova geometria,
sem alterar alpha ou o rig. Cabeça pequena não recebe olhos.
Na vista norte não há olhos; o perfil usa a convenção da câmera
de V0.7.4 (east: frente à esquerda, west: frente à direita).
A paleta explícita é autorada, não aprendida; preserva parte da
luminosidade anterior por mistura de cores. Cabelo não cresce
fora da silhueta; não há nariz, boca, penteados volumétricos
ou roupa nova. Equipamentos externos ainda não são projetados.

```sh
python -m visitor_forge_2d.dataset_directional_detail --recipe anatomy-recipe.json --recipe-sha HASH_CANONICO --dataset-checkout /checkout/v074 --output detail-out
```

Opcional --style aponta para JSON A7_DIRECTIONAL_DETAIL_STYLE_V1
com hair, eyes, belt, trim, cada um RGB inteiro de 0 a 255.
Preserva PNG de profundidade, rótulos e PNG detalhado por vista,
contagem de pixels por motivo e hashes. Atlas experimental só
com quatro vistas distintas, alteração em todas e PNG <=1 MiB.
Código 0 review_required, 3 bloqueado, 2 contrato inválido.
O smoke usa o viajante do treinamento sintético, não VPS.
Não mede qualidade estética, não treina, não aprova arte, não
altera runtime nem cria benchmark da referência Terrania.

Continuação: [acabamento V7.4](A7_DATASET_DIRECTIONAL_FINISH.md).
