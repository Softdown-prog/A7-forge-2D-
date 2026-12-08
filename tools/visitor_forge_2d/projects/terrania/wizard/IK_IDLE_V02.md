# Mago V02 — piloto de repouso com IK

A V02 estática permanece intacta. A variante rigged possui 16 juntas,
quatro cadeias de IK, dois sleeves com skinning e 49 partes vinculadas.
A mão direita resolve um contato ativo no cajado fixado à pelve; a outra
mão usa FK. Apoio simultâneo dos dois pés no plano horizontal, raiz
estacionária. Seis quadros a 160ms, 24 sprites nas quatro vistas reais.
Pivôs, tempos e movimento são hipóteses autorais, não extração de movimento.
O cajado não se move neste idle; uma futura caminhada precisará de outro
controle de transporte do cajado, sem duplicar geometria. A túnica longa
não foi deformada neste piloto, e caminhada/ataque/dano/morte continuam
pendentes. Capa e vistas laterais ainda precisam de revisão de luz/arte.

O teste verifica bind pose, identidade de geometria, comprimentos, contato
ativo, apoio simultâneo e fechamento de loop. O navegador usa o pipeline
de entrega real, PNG RGBA8, escala de referência humanoide 96px, máscaras
e validação pixel a pixel desktop/Pixel 7. Artefato esperado:
a7-browser-review/terrania-wizard-idle-ik. Sem promoção ao jogo.

Evidência anterior: #180 merged, revisão real baseline IoU
0.46793042097356347 -> 0.5413314837517074 (+0.0734010627781439),
todos seis idle melhoraram, sem regressões. 407 testes gerais +38
subtestes, 24 browser. Artefato original 16130299937 da execução
47977302998. Métrica de silhueta não é aprovação artística.
