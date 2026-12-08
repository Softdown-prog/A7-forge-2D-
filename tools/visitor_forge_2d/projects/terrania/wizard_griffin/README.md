# Mago montado no grifo — referência de animação composta

Original WEBP 1536×864, 115682 bytes, preservado byte a byte.
SHA256 4ed8bf9838cc0d731cb14d4d940508f59255528b3614bef5c6a26025a55343bd.
40 células extraídas: idle 6, walk 8, run 8, attack 8, get_hit 4, death 6.
As três primeiras linhas (22 células) mostram cavaleiro e montaria juntos;
são candidatas à revisão de locomoção composta. Não são dados de rig.
A prancha apresenta somente uma vista oblíqua voltada para a direita;
não atribuir automaticamente quatro ou oito direções.

A máscara de ocupação contém tudo que passa pela segmentação, incluindo
mago, grifo, equipamento, chama e sombra eventualmente retida.
Seis células tocam a margem interna e precisam de revisão.
As linhas rotuladas como ataque/dano/morte montados têm incoerências
visuais: ataque 0,1,6,7 mostra grifo sem mago; 2–5 mostra mago sem grifo.
Não usar essas linhas como verdade de movimento montado, nem inferir
voo ou rig de asas a partir da corrida. Índices zero-based.

## Capacidades futuras

- Rig independente da montaria e do cavaleiro, com encaixe na sela.
- Contatos de quatro patas, fase aérea e asas articuladas.
- Máscaras independentes de cavaleiro, montaria, sela, rédeas, cajado e VFX.
- Estados desmontado/montado, dano e morte com acessórios separados.

O extrator existente produz relatório 24×24 e máscaras compactadas 64×64.
Teste reproduz a extração integral a partir dos bytes versionados.
Não há treinamento de rede neural, geração de rig, aprovação de arte,
alteração de receitas ou integração ao Terrania. Relacionado a #192 e #164.
