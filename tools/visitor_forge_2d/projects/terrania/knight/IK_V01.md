# Cavaleiro V01 — primeiro piloto de animação com IK

A receita estática permanece intacta. A variante rigged adiciona
16 juntas, quatro cadeias de IK, vínculos rígidos de todas as 48
partes e dois pontos de observação de equipamento. A ficha compila a
mesma variante. O elmo, a pluma, a espada e o escudo mantêm IDs e
máscaras. A espada acompanha o punho direito; o escudo acompanha o
esquerdo. Os dois encaixes são passivos, não um solver ativo de duas
mãos. Não há deformação do metal nem alteração de escala.

Idle (6 quadros, 150 ms) usa apoio simultâneo e oscilação sutil da parte
superior. Walk (8 quadros, 120 ms) alterna apoio, transferência de peso e
balanço; ciclo de deslocamento proposto [0,-0.30,0] em unidades de malha.
Tempos, pivôs, pose e deslocamento são estimativas autorais, não medidas
da prancha. As mãos usam FK neste lote; cadeias de braço estão declaradas
para os próximos clipes. O plano de chão é horizontal. O jogo ainda
não consome esse deslocamento. Ataque, hit, morte e validação artística
permanecem pendentes.

O teste de rig verifica identidade do mesh, comprimentos, rigidez,
fechamento de loop e erro de encaixe; registra resíduo de apoio e
penetração sem mascarar resultados. Idle exige resíduo <1e-6.
O teste de navegador renderiza 14 quadros por quatro direções reais
(56 sprites), com escala do perfil 96 px, RGBA8, máscaras e ficha;
gera pacote para revisão em out/browser-review/terrania-knight-ik.
Chromium desktop e Pixel 7 comparam pixels nativos dos atlas.
Nenhuma aprovação artística nem integração automática ao Terrania.

Baseline do fitting estático #175: média IoU 0.5608403385, sem proposta
aceita em nove avaliações (6.292s no CI); 332 testes aprovados.
O rig não tenta resolver essa diferença geométrica.
