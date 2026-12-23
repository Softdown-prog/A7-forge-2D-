# Instruções para agentes — Asset Forge

**Autoria e uso externo:** consulte a [política de atribuição, autorização e participação comercial](docs/ATTRIBUTION_AND_COMMERCIAL_USE.md). Preserve créditos e licenças de terceiros; não conceda autorização comercial em nome do proprietário nem modifique os termos de licenciamento existentes.

## Objetivo e fronteiras

O proprietário esclareceu em 08/12/2026: o objetivo prioritário é desenhar assets procedurais **2D antes de enviá-los ao CH Blender**. Não tratar receitas 3D do Blender como se fossem receitas 2D de entrada, nem considerar malha/polígonos volumétricos requisito do desenho 2D. A análise de atlas pré-renderizado pode orientar formas, máscaras, silhuetas e tonalidade, mas não recupera por si só autoria 2D, sombras físicas ou propriedade semântica de cada pixel.

Estado desta revisão: a main anterior retirou a autoria genérica 2D do pacote ativo; veja [README do pacote](tools/visitor_forge_2d/README.md) e [revisão histórica 770d692](https://github.com/Softdown-prog/A7-forge-2D-/tree/770d692498606cfeae6c708d6248893ec2505e3b/tools/visitor_forge_2d/). Não confundir o estado implementado com o objetivo. A recuperação da capacidade 2D deve ser tarefa própria e validada. Os experimentos volumétricos do PR #185 foram integrados como diagnóstico auxiliar; não são requisito da autoria procedural 2D nem autorização de promoção de arte.

## Navegação obrigatória

Comece pelo [mapa curto por responsabilidade](docs/domains/README.md) e pelo [plano de migração](docs/domains/MIGRATION.md) antes de reorganizar arquivos. Em seguida consulte [docs/INDEX.md](docs/INDEX.md). Ele leva à pasta da ferramenta, README local, contratos, exemplos e testes. Para achar um arquivo específico, consulte [docs/FILE_INDEX.md](docs/FILE_INDEX.md).

- Código de desenho 2D preservado: core, effects e drawing_2d.
- Inteligência artificial: learning, inference e runtime/a7_runtime/neural_core; os imports públicos do runtime continuam `a7_runtime.<módulo>`; ver [mapa de IA](docs/domains/ai/README.md).
- Análise de referências: reference_analysis.
- Volumetria auxiliar: geometry_volume, materials_masks, motion_rig.
- Orquestração: project_tools e worker_tools.
- Áudio e MCP são ferramentas independentes, cada uma com sua pasta.

Os módulos Python estão fisicamente agrupados, mas a API pública histórica `visitor_forge_2d.<módulo>` e os comandos `python -m visitor_forge_2d.<módulo>` continuam canônicos. Não use a pasta física como namespace de importação. Não duplique implementações.

Para documentação, comece pelo [catálogo técnico por assunto](tools/visitor_forge_2d/docs/README.md). Não trate histórico como estado ativo; edite o documento canônico, nunca a página de encaminhamento.

## Regras de trabalho

O [relatório de consolidação](docs/domains/FINAL_REVIEW.md) registra a separação física e os bloqueios de homologação. Ao adicionar arquivos, atualize o inventário físico e o README local, sem criar uma segunda implementação. Não declarar homologação a partir de inspeção estática.

- Quando detectar limitação real, propor upgrade genérico, não simplificar receitas nem ocultar falhas.
- Preservar fonte e parâmetros, distinguir análise, renderização e aprovação visual. Não renderizar itens quando o pedido for apenas inspect.
- Manter arquivos e responsabilidades agrupados, README de cada ferramenta, índice atualizado; não despejar novos módulos na raiz.
- Não mover fixtures, arte, exemplos, docs históricos e arquivos de infraestrutura sem verificar links, imports, CI, packaging e consumidores.
- Usar testes de contrato, seletor e smoke do wheel; nunca desativar CI para encobrir regressões. PR pode ser rascunho enquanto validação pendente; não declarar aprovação inexistente.
- Não alterar a VPS, limites de recursos, serviços vizinhos ou promoção para jogo sem autorização explícita. Respeitar contratos existentes.


## Política temporária de CI manual (10/12/2026)

Por solicitação explícita do proprietário durante V7, os oito workflows A7
listados em [A7_CI_MANUAL_TEMPORARY.md](docs/A7_CI_MANUAL_TEMPORARY.md)
ficam somente manuais. Preservar os testes e gates; não aguardar CI
em cada commit. Não declarar aprovação inexistente. A política abaixo
é histórica e será restaurada antes da homologação/produção.

## Política anterior de CI rápido

Autorizada pelo proprietário para a fase de desenvolvimento V4.
Seguir [modo de desenvolvimento rápido](.github/workflows/README.md):
compileall e testes focados nos pushes/PRs, fallback completo em
alterações compartilhadas ou desconhecidas. Playwright, validação Docker
e homologação integral podem ser acionados manualmente. Não interpretar
um CI focado verde como homologação completa. Antes de uma versão de
produção, executar as suítes integrais; não alterar os gates de qualidade
nem dispensar os testes obrigatórios do release. Não remover testes.

## Validação por responsabilidade

Consulte a [matriz de testes](tools/visitor_forge_2d/ci/VALIDATION.md) antes de executar uma suíte. Testes de IA, motor, browser, runtime, MCP e infraestrutura têm executores distintos. Não converter relatório de navegação em aprovação de CI. Preservar a política manual e não usar release/deploy como teste.

## Pool de desenvolvimento (consulta primeiro)

Para exploração de módulos do Forge, comece por [A7 Dev Pool](tools/a7_dev_pool/README.md): `/a7-dev context NOME_DO_MODULO`. Se a interface remota estiver disponível, envie como corpo de issue ou comentário autorizado e leia a resposta compacta; confira SHA antes de editar. Não confundir workers de consulta com agentes autônomos ou CI. Se não houver resposta confirmada, use o índice e leitura direta do GitHub. Não disparar jobs de produção para simples navegação.

## Dados, receitas e referências

Antes de procurar assets, abra o [catálogo central](tools/visitor_forge_2d/asset_catalog/README.md). Separe exemplos históricos, candidatos reutilizáveis e dados específicos de projeto. Não transformar referência em corpus ou aprovação de arte. Atualizar inventory.tsv quando adicionar ou remover arquivos rastreados nas raízes cobertas.

## Direção unificada de aprendizado (11/12/2026)

O objetivo é uma IA geradora de assets de jogos, não geradores independentes por referência. Reutilizar representação de geometria, partes, relações, materiais e composição entre categorias; manter operações exatas determinísticas. Aprender decisões criativas ausentes da entrada, com comparação contra baselines, validação em combinações retidas e revisão artística. Ver [estudo unificado](tools/visitor_forge_2d/projects/terrania/references/unified_asset_study/README.md). Não tratar referências visuais como treinamento aprovado, nem limitar o modelo à estética do Terrania.
