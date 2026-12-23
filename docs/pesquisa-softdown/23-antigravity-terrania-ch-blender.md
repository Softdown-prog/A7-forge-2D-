# 23 — Raspagem técnica do Google Antigravity: Terrania e CH Blender

**Coleta: 23/12/2026 (BRT). Sessão remota: 05–06/12/2026, aproximadamente.**

## 1. Escopo, preservação e níveis de evidência

Este capítulo registra o percurso de uma sessão remota de desenvolvimento com Google Antigravity, no período anterior à apresentação pública de GPT-Ada em 21/12/2026. A sessão foi aberta diretamente pela interface autenticada; a paginação terminou em `2069 de 2069` etapas. Foram recuperados **94 blocos de conversa (47 pedidos do responsável e 47 respostas do agente)**, incluindo blocos sem texto final visível. As 2.069 etapas não representam 2.069 mensagens, arquivos ou comandos independentes verificados. A transcrição textual da interface (cerca de 265 mil caracteres de conteúdo) está preservada separadamente, sob acesso privado do titular; os 94 marcadores numerados foram conferidos na cópia.

- **A:** revisão recuperada e validada diretamente no GitHub, com SHA e data do objeto.
- **B:** registro contemporâneo exibido na sessão remota: instrução, resultado, falha, decisão ou hash declarado. Suas alegações de execução não substituem a verificação independente do arquivo.
- **C:** materiais ainda não coletados: logs expandidos da execução, arquivos e ZIPs originais de ambiente pausado, histórias locais e demais sessões.

As datas relativas da interface (18 e 17 dias antes da coleta) situam os blocos aproximadamente em 5 e 6 de dezembro. As datas dos commits abaixo são exatas, em UTC, tal como retornadas pelo GitHub. Não se confundem com a data de início de cada ferramenta, com a publicação do documento atual ou com a criação interna de produtos externos. Não foram iniciados renders, jobs, alterações do jogo ou exportações de anexos nesta coleta.

## 2. Referências independentes do GitHub (A)

Dez revisões localizadas e confirmadas, incluindo sete verificadas na coleta inicial e três adicionais. É um recorte distinto; não somar automaticamente às 114 revisões do capítulo 17.

| Repositório | Commit original | Data UTC | Evento |
|---|---|---|---|
| Terrania | [`2140e99a05e6`](https://github.com/Softdown-prog/Terrania/commit/2140e99a05e6e4fa91ba907c9366908c0cbd678d) | 2026-12-05 17:05:38 | Merge pull request #151 from Softdown-prog/ccr-1b343d13-kx2jtb |
| Terrania | [`9d17d25f8852`](https://github.com/Softdown-prog/Terrania/commit/9d17d25f885218c6c3930a4d8aa4922df6394ed5) | 2026-12-05 18:24:11 | Mescla PR #152: lote 4 do Norte em 3D (Golem de Neve, Fantasma da Montanha, Espectro do Nevoeiro) |
| Ch_blender | [`5db3ad87b1a5`](https://github.com/Softdown-prog/Ch_blender/commit/5db3ad87b1a584d4b3945c9cf810173e2981048d) | 2026-12-05 18:52:57 | feat(vps): update only the stopped CH Blender worker from verified CI |
| Terrania | [`4dda657debb0`](https://github.com/Softdown-prog/Terrania/commit/4dda657debb0d3e0fc1d72854186382a99df367f) | 2026-12-05 21:59:05 | Merge pull request #154 from Softdown-prog/ccr-1b343d13-kx2jtb |
| Ch_blender | [`29d76c94cc15`](https://github.com/Softdown-prog/Ch_blender/commit/29d76c94cc15cf76b2f41771e046fe675a523028) | 2026-12-05 22:34:42 | docs(terrania): require four independently rendered sprite directions in V2 |
| Terrania | [`fdcaca5b5f9c`](https://github.com/Softdown-prog/Terrania/commit/fdcaca5b5f9c49c500ce16ee97c6372c9382f993) | 2026-12-05 23:50:53 | 3D: Centro lote 1 (ADR 0235) e direção oeste de verdade nas 28 criaturas (ADR 0236) (#155) |
| Ch_blender | [`86d75f2d6bba`](https://github.com/Softdown-prog/Ch_blender/commit/86d75f2d6bbaab00406bb39bf6c82c00ffaaa5b4) | 2026-12-06 00:31:57 | docs(terrania): record verified full V2 coral crab bake evidence |
| Terrania | [`675b3f4cb85e`](https://github.com/Softdown-prog/Terrania/commit/675b3f4cb85ecb6e2e1c5e21ff41d5aa9722fb2a) | 2026-12-06 16:39:21 | feat(render): integrar árvore verde Blender 3D aprovada ao jogo (#162) |
| Ch_blender | [`8e2ad04d9a78`](https://github.com/Softdown-prog/Ch_blender/commit/8e2ad04d9a78eca1edfe5a5278890a4a4f7be8f3) | 2026-12-06 17:28:31 | Merge pull request #11 from Softdown-prog/feat/procedural-batch-planner-v1 |
| Terrania | [`28120c503172`](https://github.com/Softdown-prog/Terrania/commit/28120c503172584a43865b7456f079f72b25e5a1) | 2026-12-06 22:19:40 | 3D: lote do pântano do Sul — Sapo Batedor Venenoso, Hidra de Lodo e Ent Apodrecido (#170) |

O [contrato `tools/terrania/bake_request.py`](https://github.com/Softdown-prog/Ch_blender/blob/5db3ad87b1a584d4b3945c9cf810173e2981048d/tools/terrania/bake_request.py#L9-L15) lista explicitamente as revisões de kit `fcf46d2efde4c8b6a37fc62d58a0019ae914f3d5` e `b14bdcdd94a40a6081cc00de6802f7dfd9397ea0`. Elas foram verificadas como literais no código dessa revisão; os objetos de commit correspondentes não foram resolvidos diretamente nesse repositório. A imagem de execução citada reiteradamente pela sessão é `ghcr.io/softdown-prog/ch_blender-terrania-probe@sha256:1070dfd8e919ba10fc05262b64bcb01a2a34d6f24df7e75bf3ba63c28f09f9dd` (Blender 5.3.0, segundo os registros). Não se atribui a execução desta imagem à presente auditoria.

## 3. Diário técnico completo dos 47 pares recuperados (B)

A numeração local é a mesma da cópia privada: cada par identifica um bloco do responsável e o bloco de resposta seguinte. O campo de etapas é o primeiro e último índice de texto visível da resposta; os intervalos podem conter atividades colapsadas que não foram expandidas na extração. Os resultados abaixo são sínteses técnicas, não transcrição de conversa.

| Par | Blocos | Data BRT aproximada | Etapas de resposta | Objetivo | Resultado registrado |
|---|---|---|---|---|---|
| 1 | 1–2 | 05/12 aprox. | 1–1 | Validador isolado JS | Exemplo de validação de índices/contagem de quadros, sem ferramentas, terminando em código de teste. |
| 2 | 3–4 | 05/12 aprox. | 75–93 | Diagnóstico comparativo do desempenho das cavernas | Checkout descartável do Terrania, inventário local e diagnóstico sem alterar o jogo. |
| 3 | 5–6 | 05/12 aprox. | —–— | Piloto do Besouro da Areia | Registro de início, sem texto final recuperado neste bloco. |
| 4 | 7–8 | 05/12 aprox. | 147–147 | Corrigir o piloto para o contrato canônico | Validação de requisição/receita V1; repos e ambiente de produção intactos. |
| 5 | 9–10 | 05/12 aprox. | 165–178 | Executar o CH Blender oficial | Pull por digest, host check, staging homologado e folha piloto com hash declarado. |
| 6 | 11–12 | 05/12 aprox. | 269–289 | Autorizar fila Sul de candidatos | Consulta da main, identificação de criaturas e fila de execução, relatório técnico separado. |
| 7 | 13–14 | 05/12 aprox. | 293–323 | Revisão visual do Besouro | Não aprovado para integração; frente precisava de revisão; decisão registrada. |
| 8 | 15–16 | 05/12 aprox. | 367–411 | Exportar candidatos sem interromper fila | Pacote V1 com recibos, hashes e exclusão de cinco candidatos acima do teto de 250 KB. |
| 9 | 17–18 | 05/12 aprox. | 470–481 | Redesenhar 17 candidatos preservando versões | 17 modelos/receitas V2 de maior detalhe, orientados pelo procedural. |
| 10 | 19–20 | 05/12 aprox. | —–— | Exigir quatro linhas e vista Oeste própria | Bloco de atividade sem resposta textual recuperada. |
| 11 | 21–22 | 05/12 aprox. | 525–675 | Atualizar contratos do CH Blender | Atualização do checkout para 29d76c9; folhas 8×4 e quatro vistas reais, sem espelhar. |
| 12 | 23–24 | 05/12 aprox. | —–— | Revisão qualitativa do Orc Nômade | Sem texto de resposta recuperado neste bloco. |
| 13 | 25–26 | 05/12 aprox. | 693–693 | Repetir parecer visual do Orc | 15/17 passaram tecnicamente; 2 excederam 350 KB; Orc não aprovado visualmente. |
| 14 | 27–28 | 05/12 aprox. | 697–697 | Piloto Hidra e Orc com outro modelo | Limite de uso interrompeu a tentativa; nenhum resultado técnico declarado. |
| 15 | 29–30 | 05/12 aprox. | 749–813 | Retomar piloto de qualidade | Preflight de 32 poses aprovado; folhas de Hidra e Orc excederam teto V2 provisório. |
| 16 | 31–32 | 05/12 aprox. | 820–829 | Comparar true-color e palette256 sem rerender | Reempacotamento dos mesmos 32 quadros em 256 cores e auditoria de alfa. |
| 17 | 33–34 | 05/12 aprox. | 853–861 | Piloto Cavaleiro em camadas e máscara | Preflight 32 poses e render isolado de seis camadas. |
| 18 | 35–36 | 05/12 aprox. | 867–867 | Adicionar critérios de avaliação | Pivôs de pés e de mão/cabo, procedural em 1×/1,65×/3×, fundos claro e escuro. |
| 19 | 37–38 | 05/12 aprox. | 941–1014 | Cavaleiro e Mago pré-renderizados | Ajuste de enquadramento compartilhado, animações e testes em baixa/alta amostragem. |
| 20 | 39–40 | 05/12 aprox. | 1048–1092 | Druida pré-renderizado | Auditoria de ADR 0129 e módulos do procedural; desenvolvimento experimental separado. |
| 21 | 41–42 | 05/12 aprox. | 1118–1158 | Arqueiro pré-renderizado | Auditoria ADRs 0114/0116 e módulos; branch experimental local separada. |
| 22 | 43–44 | 05/12 aprox. | 1166–1166 | Revisar provas e separar entregas | 6/6 camadas auditadas; machado recortado na célula Oeste:7 explicitamente reprovado. |
| 23 | 45–46 | 05/12 aprox. | 1183–1295 | Revisão visual dos quatro heróis | Correções de materiais, contraste, rosto/visor, tons e proporções de Cavaleiro e Mago. |
| 24 | 47–48 | 05/12 aprox. | 1353–1386 | Ampliar leitura de Arqueiro e Druida | Preflight de 64/80 poses e ajuste de contraste/silhueta; render definitivo. |
| 25 | 49–50 | 05/12 aprox. | 1397–1427 | Fechar V2 | Visualizador caminhada→ação→caminhada; folhas V2 e avaliação em escala real. |
| 26 | 51–52 | 05/12 aprox. | 1437–1453 | Reabrir somente revisão experimental | Prova de quatro combinações do piloto 9×4; correção de máscara do Druida; ZIP V2. |
| 27 | 53–54 | 06/12 aprox. | 1474–1491 | Revisão independente e Mago V3 | Inclinação da aba corrigida de +11° para −10°, cristal roxo, escala preservada e folhas V3. |
| 28 | 55–56 | 06/12 aprox. | 1493–1493 | Habilitar exportação do Mago V3 | Sessão reaberta apenas para acesso ao ZIP e comparativos existentes. |
| 29 | 57–58 | 06/12 aprox. | —–— | Solicitar imagens ausentes | Sem texto de resposta recuperado neste bloco. |
| 30 | 59–60 | 06/12 aprox. | 1497–1561 | Piloto isolado de máscaras de cor | Sete folhas (Mago V3, Druida V2 e Cavaleiro V2) verificadas; folhas-base preservadas. |
| 31 | 61–62 | 06/12 aprox. | 1563–1640 | Ajuste exclusivo do Arqueiro | Auditoria Arqueiro V2, arma/aljava, duas folhas de quatro direções e máscara; execução em curso. |
| 32 | 63–64 | 06/12 aprox. | 1659–1659 | Continuar Arqueiro V3 | Entrega experimental de locomoção/tiro/máscaras e comparativos; sem push. |
| 33 | 65–66 | 06/12 aprox. | 1665–1665 | Imagens ainda não apareciam | Galeria visual montada em artefato separado, em vez de links locais. |
| 34 | 67–68 | 06/12 aprox. | 1667–1667 | Reabrir sessão para exportar ZIP V3 | Arquivos já existentes disponibilizados; nenhuma regeneração. |
| 35 | 69–70 | 06/12 aprox. | 1671–1671 | Aprovar revisão do Arqueiro e preparar Codex | ZIP original relatado intacto, receita e metadados para integração posterior. |
| 36 | 71–72 | 06/12 aprox. | 1675–1675 | Corrigir apenas empacotamento do Arqueiro | Retirar hash circular; preservar 29 ativos e verificar 31/31 hashes; ZIP corrigido. |
| 37 | 73–74 | 06/12 aprox. | 1679–1757 | Lote 01: Arco de Caça | Checkout da main, render por imagem fixada e prova de camada equipada em quatro direções. |
| 38 | 75–76 | 06/12 aprox. | 1761–1761 | Habilitar ZIP do Arco de Caça | Confirmação do ZIP original sem recriar nem iniciar outros itens. |
| 39 | 77–78 | 06/12 aprox. | 1763–1833 | Lote 01: espada e bordão | Fila sequencial por item; produção experimental de espada curta e bordão. |
| 40 | 79–80 | 06/12 aprox. | 1839–1869 | Revisão pontual da espada | Ajuste do pulso em dois quadros Leste; oclusão real preservada; ZIP com 10/10 hashes. |
| 41 | 81–82 | 06/12 aprox. | 1871–1987 | Lote 02: dois cajados do Mago | Cajados aprendiz e brasa, sequência única, pacote por item e validações. |
| 42 | 83–84 | 06/12 aprox. | 2026–2054 | Lote 03: Arco de Chifre | Receita, ícone, quatro direções reais, camadas de locomoção/tiro, regra da flecha e 20/20 hashes. |
| 43 | 85–86 | 06/12 aprox. | 2058–2058 | Habilitar exportação do Arco de Chifre | ZIP original relatado intacto (sem iniciar novo item). |
| 44 | 87–88 | 06/12 aprox. | 2060–2060 | Conferir origem do CH Blender | O agente informou checkout do GitHub em VM isolada, não do PC Windows. |
| 45 | 89–90 | 06/12 aprox. | 2062–2062 | Confirmar CH Blender usado | Reafirmou commit 8e2ad04 e imagem oficial por digest. |
| 46 | 91–92 | 06/12 aprox. | 2064–2064 | Encerrar sem novo pedido | Nenhuma nova execução técnica. |
| 47 | 93–94 | 06/12 aprox. | 2068–2068 | Preservar receitas JSON dos heróis | Agente identificou quatro receitas no Terrania e distinguiu equipamentos experimentais nos ZIPs. |

## 4. Decisões de engenharia e falhas relevantes (B)

- **Procedural como fonte, não template pronto:** os desenhos do Terrania e IDs já existentes orientam geometria, silhueta, elementos e escala; o agente consulta os arquivos do jogo, transforma as referências em modelos/receitas e manda ao executor CH Blender. Este fluxo está ligado ao [capítulo 22](22-origem-procedural-ch-blender.md).
- **Quatro direções reais:** V2 estabelece 8×4 (32 quadros), sem usar Leste espelhado para Oeste. Foram atualizadas receitas, render e atlas. O commit Terrania `fdcaca5` registra também o uso de Claude no desenvolvimento dessa etapa; a revisão do Antigravity é uma fonte adicional, não atribuição exclusiva ao Antigravity.
- **Contratos e validação sem contorno:** a execução V1 registrava teto de 250.000 bytes. O novo orçamento V2 de 350.000 bytes era provisório; as folhas de cacto e sapo de 379.529 e 369.285 B excederam esse teto. Pilotos Hidra e Orc em maior qualidade excederam 350.000 B (371.503 e 371.092 B), embora o preflight geométrico tivesse passado. A opção de paleta foi testada sobre os quadros já renderizados.
- **Qualidade além do validador:** o Orc tecnicamente aprovado não recebeu aprovação visual. Houve revisão de proporções, contraste (fundo claro e caverna), visor, chapéu e cristal, pivôs de pés e mãos, oclusão, armas e leitura em escala real.
- **Reuso e máscaras:** camadas e máscaras experimentais permitiram variação visual sem renderizar o personagem inteiro novamente. A ponta do machado recortada no quadro Oeste e a máscara V1 desalinhada sobre silhueta V2 do Druida foram registradas como defeitos, não como aprovação.
- **Separação entre prova e produção:** os lotes de equipamentos foram experimentais, sem alterações de produção ou push na sessão. O Arco de Chifre teve referência canônica de Arqueiro V3 de 70 px (folhas base e escala citadas), uma camada isolada de 640×160, folhas 1280×640 em 8×4 e retirada da flecha de `q4` após `q1..q3`. A lacuna de contrato oficial de camada equipada foi explicitamente preservada.
- **Empacotamento e correção:** o ZIP do Arqueiro V3 apresentava referência circular de hash no manifesto, corrigida sem re-render; o agente relatou preservação byte a byte de 29 ativos e verificação dos 31 arquivos da lista final.
- **Receitas dos heróis:** a sessão informou que as quatro receitas (`archer.recipe.json`, `druid.recipe.json`, `knight.recipe.json`, `mage.recipe.json`) estavam no diretório `scripts/sprites3d/heroes/recipes/` do Terrania, na revisão `28120c5`. Os equipamentos experimentais foram distinguidos das receitas já integradas.

## 5. Índice de arquivos e hashes relatados (B)

Os hashes reproduzem o registro técnico da sessão; servem para identificar futuros arquivos obtidos. Não foram recalculados em arquivos originais durante esta coleta (ambiente de execução pausado). O ZIP de revisão e seu hash podem mudar quando o pacote é corrigido; preservam-se ambas as referências.

| Bloco | Artefato ou revisão | SHA-256 informado | Observação |
|---|---|---|---|
| 10 | sand-beetle.png, piloto | `a62827136844e04e552320893d3b6099b2fedbbbba79525ba4e7eb338925b14b` | folha original preservada no relato |
| 16 | south-batch-passed-candidates.zip, snapshot | `e7ab9be652e1896cbe7a22c3e386ccefa58822634d3ee31b5c5b00d89ad96e00` | oito candidatos PASS |
| 16 | pacote final V1 | `0aff9f46976b4d50cc7e78cb76b056358e5e8acefb4fd0b29bcaa555bb1e2bdd` | fila 16/16; cinco excederam o teto |
| 26 | south-batch-v2-8x4-candidates.zip | `21f4c4704de429955673db50f8914ba59038975dad79c9dd88720d08fea9e7ab` | 182 arquivos; 10.551.818 B |
| 30 | quality-pilot-v2-mire-hydra-desert-orc.zip | `05f04b0b7c5a7594d3226d836389a05f67f2c5d4597b8198a2c804b1a4af9d03` | 20 arquivos; 2.204.761 B; piloto, não homologação |
| 70 | terrania-archer-3d-v3-pack.zip, original | `4696ea850a6216640415b7de0d193789c0342f3ca5a212ef463ed8d30ebbfef1` | 13.834.981 B |
| 72 | terrania-archer-3d-v3-pack.zip, corrigido | `d83a51ec2972d519becd9824a8e3fdf903ff8e3f7df66b1933a9911428af67ac` | 13.832.802 B; 31/31 hashes relatados |
| 74/76 | terrania-equip-pilot-01-bow-hunting-pack.zip | `7883e2feef0d2a104163b3ed86fda878413a6b927f332dea342c2f49ab16513c` | 3.577.492 B |
| 78 | terrania-equip-pilot-01-sword-forge-pack.zip | `32412a587d42c2f5d416a35c9294f624139737aa9a67d9bd47ae8031d679d317` | 4.339.249 B |
| 78 | terrania-equip-pilot-01-crook-branch-pack.zip | `4d078f4f5af1d8a6e80a34481caad6bad08227772ece459b544efa2618f1113e` | 7.794.127 B |
| 80 | terrania-equip-pilot-01-sword-forge-east-fix-pack.zip | `b43d504e93c890f8b84a012f8e085111aae9b5161564d8f83f9089c543e98126` | 1.127.493 B; original V1 + V2 |
| 82 | terrania-equip-pilot-02-staff-apprentice-pack.zip | `456e2ddfebc3d1ce9fc1aefae7aa351788f008c924d4f21fde3a4e34453e2e5f` | 5.417.365 B |
| 82 | terrania-equip-pilot-02-staff-ember-pack.zip | `5c2110b78914b59be46e542f3798a754ccbded588a2640f67b6e83de709e1c49` | 5.990.737 B |
| 84/86 | terrania-equip-pilot-03-bow-horn-pack.zip | `ff986afce4507c80749185432ebaca012d826d2846c6b2dfe3a0fd79019672f2` | 5.937.317 B; 20/20 hashes relatados |

## 6. Conclusão e próximo recorte

A sessão fornece uma sequência de especificação, tentativa, validação, falha, reaproveitamento e correção de ferramentas e ativos próprios, em paralelo a commits públicos do mesmo período. Ela documenta a execução de um fluxo particular de desenvolvimento e a participação de diferentes agentes, sem inferir autoria exclusiva de cada linha de código. Relaciona-se aos [capítulos 13](13-ch-blender.md), [17](17-comparacao-openai-2026.md) e [22](22-origem-procedural-ch-blender.md). Não acrescenta uma conclusão quanto à origem interna de ferramentas externas.

A próxima etapa de preservação é abrir as sessões locais e recuperar os logs relevantes antes de qualquer reorganização, exportar os ZIPs originais, calcular hashes independentes e comparar com os manifestos relatados. Manter os dados brutos privados; publicar apenas referências técnicas necessárias, evitando credenciais, caminhos pessoais e identificadores de conta.
