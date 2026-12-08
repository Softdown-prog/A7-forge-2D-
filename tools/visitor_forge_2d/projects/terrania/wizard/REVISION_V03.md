# Mago V03 — detalhamento autoral

Pedido do proprietário: aproximar de 70 peças, sem tornar isso regra
obrigatória. 72 partes (49 anteriores intactas +23):
5 chapéu (2 listras, friso, engaste e gema), 4 punhos, 4 ombreiras,
2 colar, 4 cajado e 4 pregas/bordados inferiores. Mantém 2 áreas de
recoloração; acabamentos, gema, cajado e colar são fixos. As ombreiras,
punhos de tecido e pregas acompanham a cor da túnica. Escolha autoral:
gema turquesa e metal dourado, sem aura. Nenhuma geometria anterior
é removida ou deslocada. Todas as peças novas possuem bindings;
juntas, cadeias, sockets e clip idle copiados da V02 testada (#182).
A versão estática permite comparação sob câmera/luz comuns; a variante
rigged mantém skinning das mangas. Saia ainda acompanha pelve, sem
simulação de tecido, caminhada não implementada neste lote.

Comparação V02/V03, quatro vistas, 96px de referência da V02 e seis
quadros idle originais; relatório inclui pixels de cada nova parte por
vista, invisíveis e detalhes abaixo de dois pixels. Medição não equivale
a aprovação visual. A contagem não é critério universal. Browser valida
PNG RGBA e atlas idle, entrega/IDs/máscaras, desktop e Pixel 7. Verificar
orçamento de beleza de 1MB e registrar bytes de máscaras separados.
CI e revisão visual necessários; não promover ao Terrania.

Dependência histórica: #182 (43722575a79244760ef475886d9944ace575154c) forneceu rig/clip com 412 testes
e 26 browser aprovados. V03 é independente na main e não modifica arquivos
V02; se #182 continuar aberto, ambos podem ser integrados sem conflito.
Artefatos esperados: terrania-wizard-v03 e terrania-wizard-v03-idle-ik
no a7-browser-review.
