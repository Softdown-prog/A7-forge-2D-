# Pirata Abissal V4 — estudo de materiais (#150)

Referência do proprietário: spritesheet Gemini com tricórnio, casaco escuro,
tentáculos, braço ciano luminoso e sabre; shader Blender com AO, Fresnel,
ColorRamp constante e emissão. Usada como direção artística, não como
atlas de produção. O arquivo fornecido não contém quatro vistas completas
nem transparência útil para integração direta.

Iteração 1: `volumetric_abyssal_pirate_04_material_study.json` reaproveita
a geometria V3 de 76 peças, com uma paleta independente. Ainda não é a
anatomia final do V4. A iluminação é opt-in por material:

- rimStrength (0..1), rimPower (1..8, default 3): termo aditivo
  colorido pela base, dependente de 1 − N·V; efeito de borda estilo
  Fresnel, não equação física de refração.
- shadowAmbient (0..1): reduz a luz ambiente pela visibilidade do mapa
  de sombras direcional existente. É aproximação artística, não AO
  hemisférica; não tem efeito com visibilidade 1.
- toneSteps (inteiro 2..16): quantiza a iluminação difusa+ambiente
  em faixas uniformes; especular, textura e emissão continuam separados.
  Não é uma ColorRamp de cores arbitrárias nem conversão RGB565.

Campos ausentes mantêm o comportamento antigo. O OBJ/MTL não transfere
esses parâmetros como nós Blender. Nenhuma alteração nas receitas V3,
rig, máscaras, efeitos, jogos ou CH Blender. O estudo não possui clips
ou máscaras V4 próprios; a próxima etapa redesenha anatomia e silhueta.

```sh
python -m visitor_forge_2d.volumetric --recipe tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04_material_study.json --output out/abyssal-study --size 96
python -m pytest -q tools/visitor_forge_2d/tests/test_volume_abyssal_materials.py
```

A regressão compara geometria e alfa nas quatro direções e valida
os limites dos parâmetros. Aprovação visual e orçamento completo de
animações ficam para etapas posteriores. RGB565 permanece no exportador
existente, com alfa8 independente.

## Iteração 2 — anatomia e silhueta

Receita independente `volumetric_abyssal_pirate_04.json` (83 peças; estudo anterior 76) e formulário humanoide correspondente. Tórax fechado, calças, seis tentáculos tubulares, braço direito abissal, tricórnio de abas e dobra traseira, lapelas e casaco longo. Preserva câmera e solas. O sabre permanece provisório. O CI gera comparação V3 / estudo de materiais / anatomia V4 em quatro direções, RGB565, no artefato `abyssal-v4`. Escamas, rig e máscaras V4 ainda não implementados; revisão artística pendente. Nenhuma alteração no motor nesta iteração.

## Iteração 3 — detalhamento e preparação de animação

V4 agora contém 107 peças, incluindo 16 escamas em relevo, três pontos de luz, desgaste de casaco e pátina no sabre. Emissão é localizada, não iluminação de outros objetos. Máscaras `volumetric_abyssal_pirate_04.masks.json`: part IDs e quatro famílias, incluindo slot bioluminescence. Rig exclusivo `volume_abyssal_rig.abyssal_rig(recipe, triangles)`: seis tentáculos com pivôs próprios, escamas e luzes ligadas ao cotovelo direito, pátina à mão armada e abas ao casaco. Os tentáculos são rígidos por peça, ainda sem deformação segmentada. O exportador genérico de animações continua usando o rig anterior; integração V4 e clips próprios são a próxima iteração. Testes verificam pose neutra, vínculos e cobertura de máscaras em poses. Sem alterações no V3 ou no motor.

## Iteração 4 — integração de animação (primeiro lote)

Seleção compartilhada de rig em `volume_rig_catalog` para exportadores de prévia e QA de cores. Clips V4 próprios: idle, walk, attack, defend e death; movimento secundário rígido dos seis tentáculos, apoio das botas e morte com apoio da malha completa. QA aceita caminhada explícita; V3 mantém a caminhada procedural quando não fornecida. A nova caminhada usa interpolação de chaves, não IK; os tentáculos ainda não deformam por segmentos. Melhorias de motor a acompanhar: cadeias flexíveis com pesos por vértice, controle de apoio horizontal dos pés e contrato declarativo de rigs (o catálogo atual ainda é registro por asset). Aprovação visual e orçamento final pendentes.

## Iteração 4 — segundo lote: rig declarativo (#151)

Contrato opcional `recipe.rig` / `A7_VOLUME_RIG_V1`: lista de joints com name, pivot XYZ de repouso e parent (null para raiz), e mapa bindings de ID de peça para joint. Validação estrita de campos, tipos, limites, duplicatas, ciclos, pais, vínculos desconhecidos e cobertura exata das peças; formulário preserva a declaração. V4 passa a declarar 23 articulações e 107 vínculos, mantendo as poses anteriores. O catálogo dá prioridade ao rig declarado, com fallback legado para receitas antigas. QA de cores com rig explícito exporta apenas os clips fornecidos (sem caminhada de pirata implícita); V3 mantém o comportamento anterior. Testes de rig arbitrário e equivalência de todos os quadros V4. Este lote não implementa pesos de vértices nem foot locking; permanecem na #151. Não muda a geometria, materiais ou clips.

## Iteração 4 — terceiro lote: base flexível reutilizável (#151)

O rig declarativo aceita `skinChains` opcional: mapa de ID de peça para lista ordenada de 2..64 joints, começando no joint de bindings e seguindo pais diretos. Segmentos com pivôs coincidentes, partes/joints desconhecidos e cadeias inválidas são rejeitados. Cada vértice de repouso recebe pesos lineares normalizados dos dois pivôs do segmento mais próximo, e a pose mistura as transformações hierárquicas completas. IDs, materiais, topologia e vértices compartilhados são preservados; pose neutra exata e caminho rígido legado intactos. Não é simulação física, IK, nem solução de colisão; em curvaturas extremas, cruzamentos e perda de volume podem ocorrer. Testes incluem tubo genérico em quatro vistas com máscaras e ensaio opt-in de um tentáculo V4 em memória. Receita V4 e clips de produção permanecem iguais neste lote: aplicar as seis cadeias e revisar artisticamente em commit posterior, após CI verde. Foot locking permanece pendente.

## Iteração 4 — quarto lote: seis tentáculos flexíveis

Após CI verde da base de skinning, V4 ativa seis cadeias de três joints (base, meio, ponta), total de 35 articulações e 107 peças sem mudança de malha, material ou part IDs. Cinco clips existentes ganham chaves de curvatura secundária: amplitude moderada, contraflexão intermediária e movimento de ponta. Testes verificam continuidade, isolamento de cada cadeia e movimento em todos os clips; o teste de paridade rígida continua verificando a parte legada sem a extensão opt-in. O navegador gera prévia idle real em quatro vistas, spritesheet RGB565, GIF e capturas em `abyssal-v4-flexible-idle`. A prévia usa quadro de 96 px, não equalização da altura do personagem em 70 px. Revisão artística, colisões, conservação de volume e apoio horizontal dos pés ainda não homologados. Não altera V3 ou motor nesta etapa.

## Iteração 4 — quinto lote: ancoragem horizontal de apoio (#151)

O contrato de clips aceita `footContacts` opcional, lista ordenada de intervalos sem sobreposição com `part` (parte rígida de groundParts), `start`, `end`, `anchor` e `blend` em fase normalizada 0..1. O ponto de contato é o centróide XY dos vértices únicos da peça. No intervalo de apoio pleno, o motor desloca a malha inteira para manter esse centróide na posição amostrada em anchor; nas bordas, a correção usa smoothstep até zero, preservando transições e a costura do loop. O ajuste Z de groundParts continua intacto. Clips sem contatos mantêm as poses anteriores. Testes incluem suporte sintético, validação, transições, determinismo e dois apoios alternados no V4 em memória. Ainda não é IK: não fixa orientação do pé, não resolve apoio simultâneo, não garante ausência de deslizamento na transição nem sincronização com deslocamento real do jogo. A receita e os clips V4 publicados permanecem iguais até calibração visual e novo CI verde.

## Iteração 4 — sexto lote: apoio horizontal aplicado à caminhada

Após CI verde de footContacts, apenas o clip walk ativa apoio alternado nas solas direita (fase 0..0.5, âncora .25) e esquerda (.5..1, âncora .75), com blend .0625. As chaves originais, duração de 120 ms, oito quadros, materiais e malha não mudam. Os demais clips permanecem intactos. O teste de produção verifica a posição XY do centróide nas fases plenas e preservação dos quadros de passagem. A revisão Playwright gera spritesheets e GIF comparativos antes/depois em quatro direções, 96 px por quadro, além de métricas de deriva em unidades da malha e bytes RGB565/RGBA. A medida não é deslocamento em pixels nem validação de sincronização no jogo. O ajuste move o personagem inteiro; a continuidade visual do tronco e a orientação do pé ainda exigem revisão humana. IK, apoio simultâneo e conservação de volume continuam limitações documentadas; sem integração Terrania/CH Blender.

## Iteração 5 — corrida, interação e reação ao dano

Oito clips no V4 (limite atual do exportador): run (8 x 80 ms, loop, passada ampliada, inclinação à frente, contatos alternados mais curtos), interact (8 x 110 ms, gesto com mão livre, retorno à pose neutra) e get_hit (6 x 80 ms, recuo e recuperação sem loop), além dos cinco anteriores intactos. As três novas ações usam o skinning dos seis tentáculos. A corrida é um ciclo rápido em lugar, com ajuste Z existente; não simula fase aérea real nem deslocamento no mundo. Registrar evolução genérica de trajetória vertical e sincronização de velocidade antes de integrar em jogo. O CI exporta as três ações em quatro direções, 96 px por quadro, GIFs, RGB565/RGBA e captura desktop/mobile emulado. Aprovação artística, altura final de 70 px e orçamento combinado são da iteração 6. Não altera o motor, V3, Terrania ou CH Blender neste lote.
