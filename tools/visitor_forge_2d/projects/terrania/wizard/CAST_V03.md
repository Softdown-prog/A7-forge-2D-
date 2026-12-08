# Mago V03 — ataque de projétil

Receita de 72 partes da V03 intacta. Clip não cíclico, oito quadros
de 100 ms, preparação, avanço do cajado, lançamento no índice 4
(quinto quadro, 400 ms), retorno à pose inicial. IK ativo da mão e
apoio simultâneo dos pés; todos os ornamentos permanecem ligados.
Animação autoral; timing e cor não são extraídos da referência.

Orbe turquesa de 32 px, 8 quadros de 80 ms, 8 direções, exportação
independente RGBA8/RGB565. Seu pivô central nasce no centro da caixa
do cristal já posado. Não é uma posição de pixel estimada à mão.
O módulo genérico volume_cast_event liga qualquer part ID de uma
receita rigged ao quadro de um clip não cíclico, usando a projeção
do motor e a escala do atlas exportado. Registra hashes, posição
na malha, âncora em pixels, deslocamento do chão e linha do efeito
por direção. Não embute o projétil no atlas do personagem.

Testes de integridade, IK, retorno à pose, rigidez de cajado,
transparência, contrato, exportação real e composição em Chromium
desktop/Pixel 7. O navegador mostra o disparo separado nas 4 vistas
do mago; movimento de demonstração 0.12 px/ms, não velocidade do jogo.
O efeito tem 8 direções, personagem 4. Dano, mana, colisão, alvo,
alcance e tempo de voo definitivo pertencem ao Terrania e não foram
implementados. Sem aprovação visual ou promoção. O CI gera pacote
terrania-wizard-cast com atlas, máscaras, orbe, evento e capturas.

## Transição de apoio

O clip não cíclico usa blend 0.0625 nas duas janelas de apoio.
O primeiro e último quadros são a pose neutra apoiada geometricamente,
sem driver IK de pé; os seis quadros internos têm apoio completo.
O teste exige os dois pés no chão inclusive nos extremos, em vez de
ignorar o contato por não haver driver ativo. O grip permanece ativo.
