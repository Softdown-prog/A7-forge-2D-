# Pesquisas que mudaram o projeto

[Voltar ao caderno](README.md) · Síntese das sessões técnicas recuperadas, sem transcrições. As datas identificam decisões e relatos. As fontes Git associadas podem ser anteriores ou posteriores à discussão.

## 16 a 29 de setembro · Como julgar uma árvore na tela do jogo?

Em 16/09, a revisão de um telhado no City Horizon separou duas variáveis. O acabamento melhorou com supersampling 2× e a geometria podia permanecer fixa enquanto se estudava a fachada. Essa decisão foi recuperada do chat. Falta localizar a revisão exata do telhado.

Na sessão de 26/09 à noite, o pedido para as árvores incluía três faixas de altura e a câmera usada no mapa. O registro da revisão relata exemplares de 136, 252 e 220 pixels. Mesmo dentro das dimensões esperadas, os galhos pareciam dispostos em andares. A altura media escala, mas deixava passar o defeito de silhueta.

Em 28/09, a proposta de um agente de autoria ampliou o problema para outras classes de arte 2D. Ele deveria editar receitas, receber crítica e corrigir o resultado em poucas tentativas. Na madrugada de 29/09, a revisão da copa pediu folhas sobrepostas, galhos aparentes e tronco orgânico. O estudo precisava ficar separado da arte do jogo até a revisão.

O Git registra o estudo de oiti com comparação entre versões e enquadramento no mapa em [bd4e1d1](https://github.com/Softdown-prog/City-horizon-/commit/bd4e1d1cf78e62dcde3dba4a01f268f19c91cff7). A escolha posterior de aproveitar o desenho como mangueira aparece como definição e quatro PNGs em [fb91d49](https://github.com/Softdown-prog/City-horizon-/commit/fb91d49161ffb57d6816f7112c4676761ecbac90). Os nomes diferentes são importantes para recuperar essa sequência. Para conferir se cada camada foi reaproveitada, ainda seria preciso comparar as fontes do estudo com a receita final.

## 6 de outubro · O que significa animar?

Os registros da sessão distinguem organizar quadros existentes de desenhar as poses do personagem. O primeiro problema levou a um empacotador com verificação da âncora [601ee809](https://github.com/Softdown-prog/A7-forge-2D-/commit/601ee809288c8389de10b6821f126237a7275799). O segundo levou a um gerador na grade de pixels [78bbe703](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb). Isso explica como uma folha de sprites pode estar tecnicamente correta e ainda mostrar uma passada ruim.

## 6 a 8 de dezembro · Como evitar perder detalhes na tradução?

A discussão sobre o pirata propôs reaproveitar o volume nas várias direções. A revisão [39c24a1](https://github.com/Softdown-prog/A7-forge-2D-/commit/39c24a19599c048a53f6191d063b0aaf27ca9209) conecta partes da malha a articulações. A qualidade da passada continuava sujeita à revisão visual.

No inventário de Terrania, em 07/12 à noite, a decisão foi preservar a receita original de cada item e registrar as operações que o Forge não conseguia representar. Um anel ilustra o problema. Substituir um toro por um disco pode conservar a cor e o diâmetro, mas fecha o furo. O [contrato volumétrico](../../tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md) descreve o toro nativo. Ainda falta comparar a silhueta com a do item de referência na escala de jogo.

## 10 e 11 de dezembro · O que valia a pena ensinar?

O pedido para o Lote 002 separou relações geométricas exatas do piloto de composição de um arco vazado. O verificador deveria operar sem alterar os treinadores. A revisão [d6f3d8e](https://github.com/Softdown-prog/A7-forge-2D-/commit/d6f3d8e94bd76dce2b323f24812fc4af55d8ed8a) permite verificar essa decisão no código. A comparação entre Forge e Dataset também discutiu transferir módulos em etapas. O capítulo sobre o [operador](04-operador.md) distingue as etapas encontradas no Git das intenções da sessão.
