# Migração do A7 Forge para autoria volumétrica

Status: proposta de execução aprovada pelo responsável em 06/12/2026.
Escopo: A7 Forge; não autoriza merge, publicação de assets ou mudança no Terrania.

## Direção

O A7 Asset Forge é uma ferramenta de autoria procedural geral, reutilizável entre jogos, não um gerador exclusivo de personagens. Seu escopo inclui qualquer asset visual estático ou animado: personagens, criaturas, montarias, equipamentos, objetos, edifícios, vegetação, terrenos, água e efeitos.

A receita procedural volumétrica é a fonte de verdade para geometria, materiais,
roupas, acessórios, articulações, poses e animações. A prévia 2D será uma projeção
da mesma cena tridimensional pela CPU. O CH Blender consumirá a receita validada
para render final, não manterá uma segunda autoria independente.

O motor vetorial fica em manutenção de compatibilidade durante a transição,
sem novas funcionalidades de autoria. Retirada física apenas após os gates
abaixo; preservar histórico e licenças aplicáveis.

## Inventário inicial (README, CLI e pyproject)

| Dependência atual | Destino |
| --- | --- |
| Draw Engine V1/V2, draw-graph, draw-recipe, pincéis e catálogos | Descontinuar autoria vetorial após migração dos consumidores; preservar receitas históricas |
| Art Planner, plan-plant, art-author | Substituir por planejamento de geometria 3D determinística com identidade entre vistas |
| Character, pixel-character, concept-rig, directional-gait | Substituir por rig hierárquico, peças e animações volumétricas |
| Cercas, props e acabamento localizado | Migrar por família para malhas, materiais e controles de superfície |
| pack-animation, spritesheet, manifesto e GIF | Preservar como pós-processamento de frames renderizados; desacoplar do desenho |
| Auditorias, métricas de escala, revisão de quatro vistas | Preservar e adaptar para geometria e render volumétrico |
| a7-forge-2d, ch-visitor-forge-2d, ch-fence-2d | Manter compatibilidade até inventário de consumidores externos e substituição documentada |
| Wheel, CI, fixtures, pincéis PNG e aviso libmypaint | Revisar empacotamento, testes e licenças; remover somente dependências comprovadamente órfãs |

Inventário preliminar: antes de excluir qualquer módulo, mapear imports diretos e
transitivos, entrypoints, documentação, receitas, workflows e consumidores em
CH Blender, Terrania e City Horizon. A existência de integração ativa não está
comprovada por este documento.

## Etapas e gates

- [ ] P0: CI verde no PR #140; confirmar rasterização, profundidade, quatro vistas,
  materiais, sombras, transparência e exportação de malhas.
- [ ] P1: rig hierárquico determinístico com pivôs, transformações locais,
  associação de roupa e acessórios às juntas; validar poses e ausência de ciclos.
- [ ] P2: pirata completo como piloto: seis quadros de caminhada incluindo o quadro zero parado, e dois
  preparos de ataque por direção (contrato atual do Terrania, 32 quadros); validar também o ciclo completo de ataque na prévia de autoria, sem alterar o formato de exportação do jogo;
  validar arma na mesma mão, silhueta, pés, roupa, materiais, câmera e altura
  visível de aproximadamente 70 px a zoom 1. Revisão visual explícita.
- [ ] P3: contrato compartilhado versionado; importar receita no CH Blender,
  reconstruir geometria, hierarquia, materiais e poses; comparar malha, pivôs,
  câmera, escala e frames. OBJ/MTL estático não é suficiente para aprovação.
- [ ] P4: validar pilotos de todas as famílias abaixo, incluindo terreno, água e itens;
  testar exportação, empacotamento e determinismo. Inventariar demais receitas
  e consumidores, migrar ou registrar descontinuação acordada.
- [ ] P5: marcar interfaces de autoria vetorial como legadas; retirar
  dependências sem uso em PR separado após testes de regressão e instalação.
  Não apagar histórico Git, masters necessários ou avisos legais aplicáveis.
- [ ] P6: avaliar renomeação de produto para A7 Asset Forge, com aliases
  temporários e documentação de compatibilidade. Sem renomear repositório
  ou pacote automaticamente.

## Critérios transversais

Uma receita reproduz todas as direções sem espelhamento; CPU sem dependência
de Blender/GPU; arquivos e módulos com responsabilidades separadas; versões
fixadas; saídas com proveniência e aprovação explícita. Testes não substituem
a avaliação artística. Não promover assets ao runtime automaticamente.

## Estado inicial

PR #140 contém o protótipo estático com geometria, materiais e sombras.
Rig, animações, paridade do Blender e validação visual em gameplay estão
pendentes. CH Blender PR #14 é referência do piloto, não uma segunda fonte
canônica definitiva. Nenhum módulo vetorial foi removido.

## Famílias de assets: referências verificadas no Terrania

Os caminhos abaixo foram consultados na main do Terrania. São referências de
autoria e qualidade, não dependências do motor Forge nem autorização para
alterar o jogo.

| Família | Referência Terrania | Capacidade necessária no Forge | Gate do piloto |
| --- | --- | --- | --- |
| Personagens e criaturas | src/render/actors.ts; animation.ts e heroPose.ts (imports observados) | Rig, pivôs, poses, roupa, anexos, caminhada, ataque | Pirata animado, quatro vistas, sabre preso à mão |
| Montarias | docs/CONTRATO_ARTE_PROCEDURAL.md, ADRs 0091–0093 | Rig quadrúpede, cinemática inversa, pontos de sela, sincronização | Andar e apoio de pés, cavaleiro acompanha montaria |
| Construções | src/render/center/capital/buildings/inn.ts | Módulos de paredes, telhados, janelas, portas, chaminés e acessórios | Hospedaria com volume, escala e peças reaproveitáveis |
| Vegetação | src/render/north/trees/winterPine.ts | Ramificação, distribuição determinística, folhagem, neve, vento | Pinheiro com seis níveis e quatro variantes por seed |
| Terrenos | src/world/terrain.ts | Superfícies, malhas de altura, ruído, bordas e materiais por bioma | Tiles vizinhos sem costura, seed reproduzível; Terrania usa tiles de 32 px e chunks de 16 × 16 |
| Água e gelo | src/render/north/terrain/frozenLake/layer.ts | Superfície parametrizada, margem, ondas, transparência, reflexo aproximado, gelo | Lago e margem coerentes; quadros de ondas em loop e bordas sem costura |
| Objetos | src/render/reference/barrelReference.ts | Malha de revolução, componentes, madeira, metal, sombra de contato | Barril com aros e tábuas, acabamento legível |
| Itens e equipamentos | src/app/item-icon.component.ts | Receitas de armas, roupas, alimentos, moedas, poções; projeção para ícone e objeto equipado | Um mesmo item gera ícone, objeto e encaixe quando aplicável |
| Efeitos visuais | src/render/actors.ts (rastro de espada vinculado à mão) | Trilhas, partículas e curvas temporais determinísticas | Rastro acompanha a arma sem deslocamento |

O contrato visual do Terrania documenta nove camadas de acabamento; no Forge,
traduzir a intenção (silhueta, volume, material, oclusão, luz, contato, detalhes)
em geometria e renderização 3D, não reproduzir chamadas Canvas artificialmente.

## Arquitetura geral proposta

Núcleo compartilhado: grafo de cena, malhas, transformações hierárquicas,
instâncias, materiais, iluminação, câmera, seed e tempo explícitos. Bibliotecas
por família compõem esse núcleo. Uma receita por asset, componentes reutilizáveis
e módulos independentes; evitar dependência de regras específicas de um jogo.
Câmera 28 graus e 70 px são parâmetros do perfil Terrania, não limites globais.

O Forge cria e valida toda a geometria, aparência e animação pela CPU antes do
handoff. O exportador do CH Blender deve consumir os mesmos dados e não criar
movimentos ou peças ausentes. Colisão, regras de combate, geração autoritativa
do mundo, inventário e demais regras de gameplay permanecem nos jogos.
As famílias acima são metas de implementação e validação, não recursos já prontos.


## Limpeza incremental autorizada — 06/12/2026

O responsável autorizou remover ferramentas vetoriais sem utilidade, mantendo
o Lan House Simulator. A main anterior é `437a585ad08cf86fb92838d69a714429d997204c`.

- Removidos os workflows isolados de árvore V5 e vídeo do mago 2D, o gatilho
  de render V5, o montador de vídeo específico do mago, o gerador de prancha
  da galeria vetorial e um PNG de pinheiro duplicado na raiz. A prancha e seu
  relatório de demonstração ficam disponíveis na revisão histórica.
- O CI legado mantém a suíte completa e o smoke do wheel, mas deixa de executar
  os antigos renders de demonstração redundantes. Adiciona a receita real do
  Lan House como smoke de compatibilidade. O workflow volumétrico agora roda
  testes de contrato e navegador também nos pushes para main.
- O jogo, seus workflows, receitas e assets não são alterados. O worker
  `forge-art` em `.github/workflows/lan-house-simulator.yml` ainda utiliza
  `draw-recipe` e `authoring/recipes/vending_machine_study.json`.
- Os módulos 2D ainda ligados ao CLI, os testes de compatibilidade, o wheel,
  licenças, receitas e masters de referência permanecem. Busca de código não
  retornou referências externas conclusivas: não equivale a provar ausência
  de consumidores. A retirada física do restante requer inventário transitivo
  e migração do consumidor efetivo. Não apagar histórico Git.


## Segunda limpeza — retirada de autoria vetorial do pacote ativo

Base verde: `770d692498606cfeae6c708d6248893ec2505e3b`. O pacote mantém o núcleo volumétrico, o
empacotador genérico de frames e a cadeia mínima de `draw-recipe`
(shape_recipe, alpha_safe_resize) para o worker de arte do LHS. O jogo e seus
workflows não são modificados. A suíte de testes dos recursos retirados fica
na revisão anterior, sem exclusão de histórico; os testes dos contratos
mantidos continuam ativos. O smoke do wheel agora usa a receita volumétrica
real do pirata e a receita real do LHS, de fora do checkout. Não se trata
de migração visual da máquina de refrigerantes. Masters e receitas antigas
de referência permanecem por enquanto, sem executar os geradores retirados.
A busca externa não provou ausência de outros consumidores: comandos
descontinuados podem ser recuperados fixando a revisão histórica.
