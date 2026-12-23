# A7 Asset Forge 2D · como uma ideia vira uma receita editável

[Índice](README.md) · [CH Blender](13-ch-blender.md) · [Experimentos do operador](04-operador.md)

## Por que o Forge surgiu

No City Horizon, mudar a passada de um visitante podia abrir frestas nas juntas. O desenho recortado não trazia pixels escondidos pela roupa. O [estudo de setembro](03-transferencia.md) preservou poses, imagens e um teste de articulação quando a ferramenta foi separada em outubro.

Na sessão de 06/10, a decisão foi manter a animação 2D diretamente no Forge. O [empacotador](https://github.com/Softdown-prog/A7-forge-2D-/commit/601ee809288c8389de10b6821f126237a7275799) recebeu quadros prontos. O [gerador de personagens](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb) calculou as poses na grade de pixels. Um arquivo exportado corretamente ainda podia ter uma passada visualmente ruim.

Outra falha apareceu nas árvores. O [estudo do Draw Engine V2](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/docs/A7_DRAW_ENGINE_V2.md) atribui a repetição do tronco a carimbos de casca colocados ao longo de um caminho. A copa parecia musgo porque milhares de folhas eram posicionadas sem distância mínima ou galho de referência. A revisão propôs operações de desenho reutilizáveis. Alterar a semente teria preservado a causa da repetição.

## Responsabilidades do motor

| Necessidade | Implementação e limite |
|---|---|
| Ler a referência | O [extrator de layout](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/reference_analysis/reference_extract.py) organiza informação visível no plano. A região escondida atrás de um braço continua desconhecida. |
| Preservar a intenção | Os [adaptadores do grafo](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/asset_graph_adapters.py) ligam resultado original, anotações, intenção e identificadores de conteúdo. A revisão de origem precisa ser conferida separadamente. |
| Compor a forma | Os [encaixes em massas orgânicas](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/organic_mass_attachments.py) tratam ligações locais. O [núcleo geométrico](https://github.com/Softdown-prog/A7-forge-2D-/tree/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/core) também permite verificar operações com resposta exata. |
| Separar aparência e pose | As [máscaras](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/materials_masks/volume_masks.py) identificam regiões editáveis. O [módulo de movimento](https://github.com/Softdown-prog/A7-forge-2D-/tree/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/motion_rig) reúne articulações e prévias para comparar mudanças de pose. |
| Inspecionar e renderizar | O [executor volumétrico](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/src/visitor_forge_2d/worker_tools/volume_worker.py) recebe um pedido estruturado. A operação inspect devolve o inventário. Render produz quatro PNGs, OBJ, MTL e manifesto por CPU. |
| Consultar o projeto | O [MCP de navegação](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/lhs-mcp/README.md) conserva o nome histórico lhs-mcp. O [Dev Pool](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_dev_pool/README.md) auxilia a localizar contexto de código. Nenhum dos dois desenha o personagem. |

## Estudo reproduzível · pirata abissal 04

O mesmo identificador reúne quatro arquivos. A [ficha humanoide](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.form.json) registra regiões, ordem das partes e objetivos de revisão. A [receita volumétrica](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.json) contém **107 partes**, câmera, materiais, iluminação e estrutura de articulação. A [especificação de máscaras](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.masks.json) organiza regiões e encaixes de equipamento. O [arquivo de movimentos](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.clips.json) descreve oito clipes.

| Clipes | Pergunta de revisão |
|---|---|
| idle, walk, run | O pé permanece no plano do chão? A última pose volta à primeira sem salto? |
| attack, defend, get_hit | O equipamento acompanha a mão? A silhueta distingue ação e reação? |
| interact, death | O deslocamento da raiz mantém a figura dentro do enquadramento? |

Para investigar uma arma flutuando, compare primeiro seu encaixe em repouso e em ataque com a câmera fixa. Se o erro acompanhar a rotação do braço, examine o vínculo da peça ao rig. Se só a cor escapar, examine a máscara. Essas perguntas orientam a revisão. A presença dos oito clipes não certifica a qualidade dos movimentos.

## Onde entram a IA e o CH Blender

O [contrato dos workers](../A7_WORKERS.md) dá ao agente a tarefa de interpretar o pedido e preparar JSON. O executor local recebe a receita completa. O [operador](04-operador.md) possui pilotos para escolher operações e propor correções. O [Operator Engine](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_operator_engine/README.md) registra planos e recibos. Esses componentes têm níveis distintos de autonomia.

No caminho volumétrico, a [prévia CPU](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md) e a malha exportada compartilham geometria. O OBJ/MTL estático não carrega o rig, os clipes nem todos os materiais procedurais. Uma passagem ao CH Blender exige conferir câmera, escala, materiais e movimento. A documentação da [revisão do Forge](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/README.md) também distingue a prévia volumétrica implementada da recuperação da autoria 2D genérica.

## Motor volumétrico independente · decisões de geometria e compatibilidade

**Recorte indicado pelo autor em 23/12/2026:** [Visitor Forge na revisão 790fb21](https://github.com/Softdown-prog/A7-forge-2D-/tree/790fb21ee5acbf5f0c2674cb878e082e102a234f/tools/visitor_forge_2d). A especificação [A7_VOLUMETRIC_V1](https://github.com/Softdown-prog/A7-forge-2D-/blob/790fb21ee5acbf5f0c2674cb878e082e102a234f/tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md) descreve uma prévia experimental por CPU, distinta do desenho procedural 2D e do render Blender. O registro de dezembro do [piloto do pirata](https://github.com/Softdown-prog/A7-forge-2D-/commit/39c24a19599c048a53f6191d063b0aaf27ca9209) é um marco anterior da evolução de partes e articulações.

| Decisão técnica | Problema que resolve / condição registrada |
|---|---|
| Uma geometria para as quatro câmeras e para exportação | Mesmas malhas são usadas pelo rasterizador de triângulos CPU e pelo OBJ; não criar perspectivas espelhando PNGs. Z para cima, frente em −Y, câmera ortográfica de 28° e supersampling padrão 2×. |
| Materiais e iluminação em coordenadas de mundo | Variação consistente de textura nas vistas, com padrões, rugosidade, metal, emissão e sombras aproximadas. Não equivale a path tracing; OBJ/MTL não transporta todos os padrões nem nós de shader. |
| Toro nativo | Preservar o furo de um anel: raio maior e menor positivos, segmentos limitados e malha fechada, sem trocar por disco sólido. |
| Perfil facetado radial | Representar partes de rochas e estruturas com anéis de amostras e triangulação determinística. Limitar o número de faces, em vez de aceitar malha arbitrária. |
| Cilindro e tronco de cone | Preservar raios, fase angular, escala e rotação; fechar extremidades e evitar triângulos degenerados. Ainda existem diferenças de orientação e suavização em relação ao Blender. |
| Icosfera e tubos Bézier | Compartilhar vértices, amostrar a trajetória e interpolar raios; rejeitar degenerações e orçamento superior a 300 mil triângulos em vez de reduzir parâmetros silenciosamente. |
| Sólido poligonal | Triangular por ear clipping e extrudar; rejeitar interseções, não planaridade e degeneração, sem inventar ou reparar geometria omitida. |
| Revisão no navegador | Visualizador de PNG/manifesto em vez de duplicar a malha em JavaScript. Desktop e emulação Android são verificações distintas de um teste em aparelho real. |

A especificação separa a geometria que consegue ser preservada dos aspectos que precisam ser verificados na passagem ao CH Blender: bounds, escala de 70 px, materiais, ângulo e animação. Essas limitações fazem parte da história de engenharia; o formato pode evoluir sem declarar paridade artística antecipadamente. A data do recorte não é a data inicial de cada primitiva. As etapas posteriores de rig e movimento estão no [capítulo de movimentação](movimentacao-personagens.md). Não houve novo benchmark, render ou teste nesta atualização.
