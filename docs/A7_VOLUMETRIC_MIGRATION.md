# Migração do A7 Forge para autoria volumétrica

Status: proposta de execução aprovada pelo responsável em 06/12/2026.
Escopo: A7 Forge; não autoriza merge, publicação de assets ou mudança no Terrania.

## Direção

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
- [ ] P2: pirata completo como piloto: idle, seis quadros de caminhada e dois
  preparos de ataque por direção (contrato atual do Terrania, 32 quadros);
  validar arma na mesma mão, silhueta, pés, roupa, materiais, câmera e altura
  visível de aproximadamente 70 px a zoom 1. Revisão visual explícita.
- [ ] P3: contrato compartilhado versionado; importar receita no CH Blender,
  reconstruir geometria, hierarquia, materiais e poses; comparar malha, pivôs,
  câmera, escala e frames. OBJ/MTL estático não é suficiente para aprovação.
- [ ] P4: migrar ao menos um piloto de vegetação, um prop e uma construção;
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
