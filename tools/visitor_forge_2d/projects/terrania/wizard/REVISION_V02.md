# Mago V02 — revisão de geometria estática

V01 preservada. A V02 foi desenhada manualmente após revisão do quadro
idle original (SHA256 79ada491a521e993e2c54123954423d16bfedd1dd317fb3ce20896aa54a03c09).
49 partes, incluindo todas as 20 IDs originais; ajustes em barba, rosto,
aba/copa, gola, dobras, orlas, punhos e cajado bifurcado. Não é reconstrução
3D automática. Cor da roupa/capa e chapéu continuam independentes; couro,
barba, olhos, acabamentos dourados e cajado ficam fixos. Sem rig neste lote.

O novo módulo genérico reference_review compara duas receitas com a mesma
câmera original, escala planejada a partir da V01 (96 px de altura de referência)
e iluminação Terrania. As duas malhas entram no planejamento de espaço para
não cortar nenhuma vista; não há zoom individual. Gera oito PNGs RGBA,
máscaras por slots, mapas de ID, prancha comparison.png e review.json com
hashes e pontuações dos seis idle, incluindo regressões por quadro.
A hipótese south continua aproximada; a fonte oblíqua não fornece vistas
ocultas. A métrica de silhueta não mede cor, detalhamento interno ou arte.
A V02 não é obrigada a melhorar IoU; resultados negativos ficam registrados.
A aprovação humana é independente e não há promoção ao jogo.

Teste de navegador usa o próprio motor e valida pixels em Chromium desktop
e Pixel 7. Artefato esperado a7-browser-review/terrania-wizard-v02.
Original binário permanece no pacote de referência entregue ao proprietário;
não foi versionado neste lote. Próximo passo: avaliação visual e, somente
depois, pivôs, pés e cajado com IK.
