# Softdown · ferramentas de desenvolvimento de jogos

**22 de dezembro de 2026** · Caderno técnico e histórico

| O que quero investigar | Onde começar |
|---|---|
| Como transformar uma receita em sprites para o jogo? | [CH Blender, materiais, câmera e produção do Urso das Cavernas](13-ch-blender.md) |
| Como criar e editar um personagem por partes? | [A7 Asset Forge 2D, Draw Engine e pirata abissal](14-asset-forge.md) |
| Como montar cenários, animar pedestres, criar efeitos e som? | [Map Forge, CH Actor, Character Studio, Dataset Forge, Drawing Lab e Audio Lab](15-oficinas.md) |
| Como conferir o código de uma ferramenta? | [Inventário de 1384 arquivos de implementação em nove repositórios](16-modulos.csv) |
| Como o operador escolhe e revisa uma correção? | [Geometria, decisões e avaliação](04-operador.md) |

O inventário fixa cada revisão e caminho para pesquisa. Cobre os diretórios de ferramentas de City Horizon e CH Blender, o núcleo do Visitor Forge e ferramentas auxiliares do A7, o pacote Dataset, os scripts gráficos e de QA selecionados dos jogos, SAC Terrania, tools_python e o editor de 2d2. Inclui fontes e scripts históricos. Exclui mídia, receitas, documentação e caminhos de testes identificados pelo prefixo. Um arquivo listado não equivale a uma ferramenta de produção aprovada.

## Comparação externa · 23/12/2026

- [Comparação cronológica auditável: Softdown × anúncios da OpenAI](17-comparacao-openai-2026.md) — 114 revisões selecionadas em oito repositórios (três passagens), publicações primárias, datas em BRT/UTC, diferença em dias até GPT-Ada e matriz de correspondências/diferenças (incluindo Character Studio, CH Blender, mapas, animação, QA, Dataset Forge e operador).

- [Acesso ao conteúdo, treinamento e proposta de reconhecimento](18-acesso-dados-treinamento-reconhecimento.md) — preferência relatada pelo responsável, fontes oficiais, titularidade, limites probatórios e proposta voluntária.

- [Titularidade, licenças e preservação de evidências](21-titularidade-licencas-preservacao.md) — conferência de dez repositórios, licenças históricas, índice probatório, roteiro privado de preservação e demonstrativo de investimentos.

## Complementos históricos · 22/12/2026

- [Linha do tempo da pesquisa Softdown](linha-do-tempo.md) — 16 marcos datados, com os commits originais.
- [Diário técnico das sessões com o Dot](diario-dot.md) — 53 registros datados de testes, renders, dificuldades, correções e vídeos, mais 15 registros horários de treinamento e avaliação em 20/12.
- [Origem dos prompts e decisões de arquitetura](origem-prompts-pipeline.md) — instruções de agosto para animação 2D→3D→2D, pilotos Unity/Blender em setembro, prompt mestre do CH Blender em outubro e evolução do núcleo gráfico em dezembro.
- [SoftVideo Engine](softvideo.md) — criação do motor audiovisual, commits de dezembro, captura, MCP, benchmarks, Motion Lab e demonstrações dos jogos.

- [Mapa de cobertura dos módulos](mapa-cobertura.md) — conferência dos 1.384 caminhos únicos em nove repositórios, agrupados por família.
- [Ferramentas Python de movimentação de personagens](movimentacao-personagens.md) — rig, cinemática inversa, contato dos pés, caminhada e validação, com 62 links de arquivos.

- [Demonstrações e receitas originais](demonstracoes-visuais.md) — registros datados e links dos arquivos publicados de três personagens do Terrania; o vídeo de 38 s é referenciado por texto, sem novo upload.

## Primeiros registros e tentativa online

O [levantamento anterior a agosto](11-antes-de-agosto.md) começa em novembro de 2024 e inclui [oito revisões ligadas a jogos](12-revisoes-ate-julho.csv). A [pesquisa sobre Terranium Online](10-terranium-online.md) situa a tentativa de navegador entre o RPG nativo e City Horizon e distingue o que veio do chat do que está demonstrado no código.

## Antes do Forge · Terranium (2d2)

Comece pela [origem do RPG](05-terranium.md) e pelo [diário das sessões](06-sessoes.md). Consulte a [auditoria das animações](07-animacoes.md), a [migração para Terrania](08-migracao.md) e o [histórico por arquivo das seis revisões](09-historico-2d2.csv). O recorte de agosto amplia o levantamento original sem alterar a contagem anterior.

## Roteiro de leitura

1. [Pesquisas e decisões do chat](01-pesquisas.md) — o que motivou cada tentativa e o que levou a rever o resultado.
2. [Comparação entre repositórios](02-repositorios.md) — da árvore no parque à montaria de Terrania, com os limites de cada evidência.
3. [Arquivos comuns a City Horizon e Forge](03-transferencia.md) — comparação por caminho e identificador do conteúdo.
4. [Operador e geometria](04-operador.md) — o que o programa calcula, o que o modelo tenta aprender e como avaliar.
5. [Levantamento original](A7-PESQUISA-SOFTDOWN.md) — recorte preservado com 930 entradas de sete repositórios. As revisões adicionais estão nos estudos acima. O total original permanece congelado.

## Como interpretar e ampliar o caderno

As datas dos estudos seguem Brasília (UTC−3), pela data de autoria no Git. Uma data de autoria pode preceder a integração na main. Os links de commit permitem localizar alterações mesmo depois de uma reorganização.

As notas de conversa são sínteses técnicas dos registros recuperados. Registram objetivos, rejeições e critérios. Uma alteração de código comprova o que mudou naquela revisão. Para afirmar que um teste passou ou que houve aprovação artística, registre também o resultado específico. Os estudos desta edição foram feitos por leitura de código e documentação, sem nova execução.

Para acrescentar um caso, registre a pergunta, a alternativa tentada, o critério de aceitação, a revisão antes e depois, o resultado observado e o que falta verificar. Mantenha as conversas privadas fora do repositório. Ao comparar produtos externos, identifique a fonte publicada de cada capacidade. Semelhança funcional e proximidade de datas não demonstram transferência de código ou uso de dados de treinamento.

## Auditoria modular complementar — 23/12/2026

- [19 — Auditoria modular de GPT-Ada](19-auditoria-modular-gpt-ada.md): 538 arquivos com cabeçalhos fixados, 100 históricos e 77 revisões distintas nos três repositórios; estudo integrado e análise módulo a módulo do A7 Operator.
- [20 — Inventário do A7 Operator (CSV)](20-inventario-operador-gpt-ada.csv): 27 arquivos e históricos.
- [Dataset Forge — estudo](https://github.com/Softdown-prog/A7-dataset-/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md) · [CSV](https://github.com/Softdown-prog/A7-dataset-/blob/main/docs/PESQUISA_GPT_ADA_INVENTARIO.csv): 197 arquivos, 42 históricos.
- [CH Blender — estudo](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md) · [CSV](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/PESQUISA_GPT_ADA_INVENTARIO.csv): 314 arquivos, 31 históricos.

## Cronologia interna e ferramentas específicas do GPT-Ada — 23/12/2026

- [21 — Investigação de datas de desenvolvimento do GPT-Ada e Character Studio](21-cronologia-desenvolvimento-gpt-ada.md): versões pré-lançamento documentadas, 13 capacidades e ferramentas analíticas, PR de integração de CH Character Studio, precedentes do filme e do nome, fontes públicas, lacunas de datas internas e perguntas para esclarecimento. Distingue início de avaliação (22/11) de início de desenvolvimento e anúncio (21/12).

## Origem da decisão procedural — 23/12/2026

- [22 — Origem do fluxo procedural → CH Blender → Blender → asset final](22-origem-procedural-ch-blender.md): trajetória de agosto a dezembro, erros e decisões, conversão orientada à fonte real do Terrania em 06/12, código e contratos, limites dos resultados e constatação de que a gênese técnica integral do método da OpenAI não foi identificada nas fontes públicas consultadas.

## Histórico técnico do Antigravity — 23/12/2026

- [23 — Raspagem da sessão de Terrania e CH Blender](23-antigravity-terrania-ch-blender.md): 2.069 etapas carregadas, 94 blocos de conversa (47 pares), dez commits confirmados, decisões de render, máscaras, equipamentos, falhas e índice de SHA-256 relatados; transcrição bruta mantida privadamente.

## Pipelines integrados da Softdown — 23/12/2026

- [24 — Pipelines de criação: procedural, Asset Forge 2D e CH Blender](24-pipelines-integrados-softdown.md): arquitetura, contratos, entradas/saídas, motivos e 54 revisões históricas com horários BRT/UTC, além de modelo para registrar futuras decisões e resultados.

## Motion Lab, Voyager e registros do Claude Code — 23/12/2026

- [25 — Comparação Motion Lab/Voyager e referências Claude](25-voyager-motion-lab-claude.md): análise visual de dois vídeos com hashes, cronologia, Void Explorer como controle separado, seis correspondências técnicas e cinco registros GitHub de assistência Claude.

## Recuperação do Codex local — 23/12/2026

- [26 — Histórico local do Codex](26-codex-historico-local.md): sete sessões, 555 turnos, Sprite Tool desde 26/08, protótipo 2.5D e proposta Blender headless em 30/08, renders de 05/09, evolução City Horizon, CH Blender Legacy, Terrania e IK A7. Dez commits e oito PRs conferidos.
- [27 — Inventário cronológico de 555 turnos (CSV)](27-codex-inventario-local.csv): horários BRT/UTC e marcadores técnicos; sem transcrição privada, anexos ou credenciais.
- [28 — CH Blender Legacy: adaptação de SSE4.2 a SSE2](28-ch-blender-legacy-sse2.md): especificação de 03/10; 18 patches, 22 arquivos upstream, oito commits verificados, 6.243 comandos, 159 binários revisados, 32 testes registrados e render real de quatro vistas; distinção entre validação técnica e produção.
- [29 — Codex na nuvem: animação, máscaras, terrenos e Forge 2D](29-codex-nuvem-animacao-mascaras-terrenos.md): 277 turnos em cinco sessões de agosto a outubro, 24 commits em três repositórios e três execuções históricas verificadas; dossiê de caminhada, máscaras RGB, água 3D pré-renderizada e autotiles.

## Originalidade e assets de City Horizon — 23/12/2026

- [30 — Roda-gigante, barca, estação e cidade litorânea](30-city-horizon-originalidade-assets.md): receitas, builders, manifestos, datas, política explícita de não copiar desenho proprietário e escopo da comparação externa.

## Histórico das manifestações sobre contribuições técnicas — 23/12/2026

- [31 — Manifestações anteriores sobre aproveitamento de contribuições técnicas e feedback](31-manifestacoes-anteriores-contribuicoes.md): 14 registros ou grupos datados entre setembro e dezembro; diferencia feedback, hipótese de aproveitamento e contexto, com sínteses das respostas contemporâneas e limites da busca.

## Proveniência e estado de pesquisa pré-anúncio — 23/12/2026

- [32 — Proveniência dos datasets e estado técnico anterior ao anúncio](32-proveniencia-datasets-e-estado-pre-anuncio.md): decisões de 29/09 e 09/12, dez revisões verificadas, sete arquivos históricos, sete registros de evolução técnica e matriz de pontos verificados e pendentes.

## Referências externas sobre direitos autorais e uso justo — 23/12/2026

- [33 — Suchir Balaji: direitos autorais, treinamento e uso justo](33-suchir-balaji-uso-justo.md): análise original de 23/10/2024, quatro critérios de fair use, cronologia, referências públicas e roteiro de questões para assessoria jurídica.

## Antigravity local: gráficos procedurais e animações — 23/12/2026

- [34 — Antigravity local: gráficos e animações procedurais do Terrania](34-antigravity-local-terrania-procedural.md): sete sessões identificadas; correspondência do painel de revisão com commit de 07/11, 11 módulos (2.687 linhas), seis revisões, dois PRs e quatro execuções históricas; restante da sessão de 743 entradas pendente de acesso.

## Três sessões Codex: MapForge2 e A7 Operator — 23/12/2026

- [35 — Codex: Building Composer, escultura de terreno e evolução do A7 Operator](35-codex-building-composer-terreno-a7-operator.md): 13 turnos e 1.234 itens estruturados em três sessões paginadas, 25 revisões Git, oito arquivos históricos, dois PRs e 15 runs de terreno; resultados arquivados de 15 campanhas neurais e benchmark operacional.

## Histórico Claude Code — 23/12/2026

- [36 — Claude Code: histórico de commits e marcos técnicos](36-historico-claude-code.md): 417 objetos Git distintos em sete repositórios públicos, 387 com coautoria e sessão, 30 com branch/merge; 44 objetos conferidos diretamente, 49 já referenciados e 368 novos para o acervo.
- [37 — Inventário dos 417 commits (CSV)](37-inventario-commits-claude.csv): datas UTC/BRT, SHAs, marcadores, assuntos, links públicos, nível de verificação e referências anteriores para deduplicação.

## Revisão cruzada entre assistentes e motor de geometria — 23/12/2026

- [38 — Claude Code, ChatGPT, Codex e motor de geometria](38-revisao-cruzada-claude-codex-chatgpt.md): nove objetos Claude do inventário conferidos por diff (53/417), quatro janelas ChatGPT, 23 turnos/1.317 itens Codex em três sessões (duas parciais), oito contratos Visitor Forge versionados, três revisões City Horizon e seis dos contratos sem referência anterior encontrada; cinco runs e registros PR/Issue públicos verificados. Antigravity: confirmação cruzada, leitura direta restante pendente.

- [39 — Visitor Forge para modelos menores, pedestres e cadeia de máscaras](39-codex-visitor-forge-modelos-menores-pedestres.md): 20 turnos e 1.411 itens adicionais de Codex; pedido de 24/09 para ferramentas de desenho por modelos menores, dez objetos Git conferidos (oito sem referência anterior encontrada), sequência de clima, máscaras de roupa e guarda-chuva CH Blender.

## Voyager, Animating Worlds e ferramentas Softdown — 23/12/2026

- [40 — Comparação por demonstração e aprofundamento técnico](40-voyager-demonstracoes-ferramentas-softdown.md): 12 revisões históricas adicionais com horários BRT/UTC, 16 arquivos-fonte/manifestos fixados por blob Git, três posições visuais do comparador ferroviário, análise de sete estudos complementares pelos excertos e descrições oficiais, sincronização de chuva/áudio e matriz das áreas do Voyager. Distingue evidência visual direta, descrição externa e limites da comparação.

## Conclusão dos históricos Codex de setembro — 23/12/2026

- [41 — Histórico de duas sessões Codex: workers 2D/3D, caminhada e promoção](41-codex-historico-integral-workers-assets.md): 94 turnos, 9.617 itens estruturados e paginação esgotada (54 turnos/6.951 itens adicionais sobre capítulos 38–39); 24 objetos Git diretamente conferidos, 11 sem referência anterior encontrada; cinco workers determinísticos em 27/09 e execução histórica 7/7 jobs aprovada.

## Física, colisões e composição procedural — 24/12/2026

- [42 — Física, colisões, hierarquia volumétrica e composição procedural](42-fisica-colisoes-hierarquia-composicao.md): oito commits históricos adicionais em cinco repositórios, oito arquivos e blobs Git, datas BRT/UTC, excertos de código e comparação com as descrições oficiais de CRITTERZ e Bite Size Town; separa correspondências funcionais e diferenças de implementação.

## Materiais, texturas, iluminação e animação mecânica — 24/12/2026

- [43 — Materiais, texturas, iluminação e animação mecânica](43-materiais-texturas-iluminacao-mecanica.md): 14 revisões históricas adicionais em quatro repositórios, 14 fontes fixadas por commit e blob, datas UTC/BRT, excertos técnicos e matriz por oito estudos/demonstrações; comparação dos materiais e desgaste editáveis, projeção de texturas, sombras e movimento por pivô com os excertos oficiais. Nenhuma nova minutagem de vídeo afirmada.

## Comparador visual da galeria Voyager — 24/12/2026

- [44 — A Summer in One Turn e The dragon in the wind](44-comparador-visual-summer-dragon.md): 11 posições visuais identificadas diretamente no comparador render/malha de dois filmes, nove revisões históricas adicionais em três repositórios, dez fontes e blobs Git; conexões com articulação, objetos manipulados e água procedural. Amostragem por instante, não extração exaustiva de frames nativos.

## Matemática, física e cálculo computacional — 24/12/2026

- [45 — Matemática, física e cálculo computacional: Softdown e GPT-Ada Physics](45-matematica-fisica-gpt-ada.md): comparação com os dois preprints científicos, 57 arquivos documentais/inventários consultados, oito revisões históricas adicionais com diffs e excertos originais, currículo STEM, conservação de energia, gravidade, validação numérica, geometria, cinemática, sequência de Sturm e validação racional de contornos; separa correspondências metodológicas de equivalência científica e registra antecedentes externos.

## Arquitetura de agentes e execução supervisionada — 24/12/2026

- [46 — Arquitetura de agentes e execução supervisionada](46-arquitetura-agentes-execucao.md): histórico de 26 revisões do Operator Engine, seis diffs selecionados, fontes e horários UTC/BRT; comparação de planos, persistência, recuperação, limites, validação e correções com Astra, Voyager e os testes públicos do interpretador jillclimb. Distingue persistência de tarefas de estado de execução ECMAScript. Complemento §6: 11 fontes do jillclimb/willclimb e 10 fontes da Softdown fixadas por SHA e blob, oito pontos técnicos de comparação e quatro grupos de testes inspecionados; inclui revisão pública de 21/12 e comparação de oito blobs com a de 22/12. Complemento §7 (24/12): 10 fontes externas e 11 Softdown adicionais, quatro revisões históricas próprias e sete pares técnicos sobre compilação, AST, cache, diagnósticos, recuperação de checkpoints e controle de recursos. Complemento §9: REPL navegável e ramificado, comparação de histórico, checkpoints e alternativas com sessões NPC e Operator; 12 versões de arquivos e cronologia de 15–21/12. Complementos §§11–12: antecedentes CH Blender, Painel e Data Library; §13: Solaris Code, rastreamento de planos, Worker HTTP, compilação, correção, validação e controles de autorização em 25–28/10, com commits, issue e PR fixados. §14: revisão histórica de 10/08 do Softload-engine-v4 com Worker Solaris, loop Programador–Validador, build e execução supervisionada por tarefas. §15: nome Solaris em 24/07 e código do Worker em 09/08, com identidade de quatro blobs entre as revisões de 09 e 10/08.

- Complemento §11 (24/12): quatro commits verificados de 31/10–01/11 (BRT) em Painel e Data_libray — persistência de tarefas SSH, reconciliação após falhas, fila JSON retomável e supervisor autônomo na VPS, anteriores ao marco Git inicial do jillclimb.

## Inventário complementar de revisões históricas — 25/12/2026

- [47 — Inventário complementar de revisões históricas da Softdown](47-inventario-complementar-revisoes.md): 17 revisões confirmadas em nove repositórios; 130 ocorrências de arquivos, metadados UTC/BRT, SHA completo e natureza de cada alteração. Três referências indisponíveis ficaram fora da contagem. Sem publicação de conversas privadas.
