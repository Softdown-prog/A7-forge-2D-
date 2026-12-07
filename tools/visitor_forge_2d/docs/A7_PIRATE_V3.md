# Pirata V3 — cores vivas e materiais

Derivado da revisão 02. As 76 peças, todos os pivôs, a câmera, iluminação,
texturas e movimento geométrico permanecem; novas atribuições de material
separam chapéu, abas, punhos, faixa e dentes. A paleta passa de 11 a 16
materiais RGB8. Os tons foram escolhidos para preservar a identidade azul,
vermelha, dourada e óssea do personagem, com aço mais frio.

A ferramenta aceita qualquer RGB8; não há catálogo obrigatório de cores.
Cada material pode declarar `saturation` de 0 a 2 (padrão 1). Zero produz
cinza, um é identidade, valores acima de um intensificam o croma até o
limite do gamut RGB, sem alterar a luminância ponderada da cor base.
A transformação é aplicada antes da iluminação, também na exportação MTL.
Não altera alfa, profundidade ou geometria. O preview permanece uma
aproximação artística e não uma transformação colorimétrica física.
As receitas anteriores não são modificadas.

O CI gera a caminhada V3 e uma prancha CPU V2/V3 das quatro direções
em `a7-browser-review/palette/v2-v3.png`. A revisão visual é obrigatória;
não há aprovação automática nem alteração nos jogos. A importação
efetiva do MTL no CH Blender ainda não foi homologada.
