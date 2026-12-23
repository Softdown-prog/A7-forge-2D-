# Origem dos requisitos e decisões de arquitetura · Terranium, CH Blender e A7

[Índice](README.md) · [Linha do tempo](linha-do-tempo.md) · [Diário Dot](diario-dot.md) · [CH Blender](13-ch-blender.md) · [Asset Forge](14-asset-forge.md)

**Pesquisa e direção: Softdown.** Complemento histórico elaborado a partir de sessões antigas de ChatGPT e referências ao GitHub. Horários de Brasília (UTC−3). Os prompts abaixo são sínteses técnicas de instruções recuperadas, não transcrições integrais. Propostas, resultados relatados e código versionado são distinguíveis. Nenhuma conversa pessoal ou link privado é republicado.

## 1. Agosto: o problema original do Terranium

**30/08/2026, 16h56 — sessão “Separar Frames Sul”.** O autor pediu uma instrução para o Codex construir uma ferramenta de animação que importasse PNGs 2D, usasse uma representação intermediária manipulável de profundidade/volume somente para dar movimentos e controlar câmera, e voltasse a renderizar PNGs. O objetivo não era reconstruir o Blender nem migrar o jogo para 3D. O problema observado era a dificuldade de manter pernas, braços, proporções e ângulo constantes entre quadros.

### Prompt de desenvolvimento recuperado (síntese)

- Importar PNG RGBA, preservar a referência e criar projeto próprio.
- Marcar cabeça, pescoço, ombros, cotovelos, mãos, quadril, joelhos e pés; montar rig simples editável com pivôs.
- Usar bibliotecas existentes em vez de escrever um renderizador, skinning ou modelador completo; isolar backend da engine SDL3.
- Experimentar planos, camadas, profundidade e malhas simples como representação 2.5D/3D; primeiro obter forma manipulável, não exigir reconstrução volumétrica perfeita.
- Biblioteca pequena de poses paramétricas de braços e pernas, com cerca de dez movimentos básicos por grupo; primeira caminhada de oito fases, contatos alternados, passagem e transferência de peso.
- Controlar amplitude da passada, balanço dos braços, rotação do corpo, elevação e velocidade. Deslocamento vertical pequeno para não parecer que o corpo muda de tamanho.
- Quatro direções reais (norte, sul, leste, oeste). Orientação do personagem independente da câmera ortográfica; testar a visão superior entre 80° e 90°, com geometria e escala fixas.
- Interface de preparação, rig, timeline e comparação da referência com a saída; exportar PNG transparente com canvas, pivô, câmera, luz e enquadramento idênticos em todos os quadros.
- Encaminhar os quadros ao Sprite Tool existente, gerar spritesheet/JSON e manter o jogo em C++/SDL3 2D.

Esse é um requisito explícito de agosto para autoria intermediária, não a implementação final do CH Blender naquela data. A árvore preservada do [Worldgame](https://github.com/Softdown-prog/2d2/tree/a2ad28e6acec3e905d36a331c7b7a47dde54464c) e a [auditoria de ciclos](07-animacoes.md) mostram os PNG e manifestos existentes. As limitações da tentativa online continuam descritas em [10-terranium-online.md](10-terranium-online.md).

## 2. Setembro: do teste de personagem à fábrica de sprites

**05/09, 10h32 — “Definir contrato do projeto”.** A proposta para o Terranium usa personagem 3D, esqueleto, caminhada animada no Blender, câmera fixa, render de cada pose e spritesheet PNG, mantendo o jogo em SDL/C++. A técnica atacava inconsistências de escala, pernas e perspectiva.

**12/09, 11h27 — mesma sessão.** O prompt para o Codex agora restringe o primeiro piloto do City Horizon a um humano genérico, andamento neutro in place, uma única direção SE, quatro quadros e câmera ortográfica. A folha final seria transparente e o ponto de contato dos pés permaneceria fixo. O movimento no mundo continuaria em NavigationNetwork/MobileEntity, não no rig; a animação visual precisaria ser calibrada à velocidade real para evitar patinação. Critérios de reprovação: corpo flutuando/pulando, deslizamento e alteração de escala.

**12/09, 13h11 — tentativa Unity encerrada.** O autor relatou que o Unity Hub encontrou o instalador 2021.3.45f1, mas o download travou com EPIPE e a tentativa direta falhou em TLS (SEC_E_NO_CREDENTIALS). Não houve instalação concluída nem criação do projeto Sprite Factory. O plano de fallback orientou testar Blender 2.90 portátil, compatibilidade/headless, render mínimo RGBA e só então um FBX animado. O jogo SDL3 permaneceu separado. O prompt propunha automação futura por scripts em modo sem interface, sem gastar mais rodadas com o instalador Unity.

**12/09, 13h53 — análise de FBX.** O registro de sessão explica que os seis arquivos Mixamo continham esqueleto e movimento, mas não malha nem materiais. A necessidade de uma base com skin trouxe uma hipótese distinta de simplesmente aplicar mais quadros.

**12/09, 17h39 — impedimento Ch22.** Uma personagem visualmente adequada foi reprovada tecnicamente: os braços ficavam em T ao copiar a Action do rig canônico. O autor relatou três sessões do Codex esgotadas sem o personagem animado pretendido. O diagnóstico na conversa distingue nomes/número de ossos de orientação local e rest pose. A proposta de mudança restringia o novo teste a quatro quadros SE, permitindo retarget ou reutilizar o rig que já funcionava, sem redesenhar o jogo ou a caminhada.

**12/09, 18h17 — revisão de estratégia.** O relatório da sessão descreve Ch22 como skin sobre rig e Action já funcionais; roupa acompanha as articulações, sem o braço preso em T. É um resultado relatado na conversa, não uma reexecução aqui.

**13/09, 08h02 — estratégia própria.** A sessão propõe modelar corpo, malha, esqueleto, roupa, pesos, caminhada, câmera e paleta no mesmo processo Blender, para reduzir incompatibilidade de rigs externos. Em vez de alterar todos os personagens, validar uma base e reutilizar os contratos. 

**19/09, 08h56 — fábrica de asset em quatro rotações.** O relato contemporâneo registra resultado de um quiosque a partir de uma fonte Blender: gira o AssetRoot, preserva câmera/luz globais, fixa pivot (128,177), gera quatro PNGs, atlas, manifesto de footprint e pranchas de revisão. A execução de referência é [35441167022](https://github.com/Softdown-prog/City-horizon-/actions/runs/35441167022); a [revisão f8b89d8](https://github.com/Softdown-prog/City-horizon-/commit/f8b89d81eb4e987a5e25cbeb368b54c3157fc501) ajustou filtros do workflow. No mesmo dia, [d1c3c8a](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) cria o orquestrador genérico de bake em Python, com contrato JSON, etapas de validação e relatório. Esse é o marco versionado de abstrair a execução do Blender para produção.

**29–30/09 — Character Studio.** A [revisão de turntable relatada](15-oficinas.md) passou em quatro orientações, mas continuar com microgeometria de rosto não resolvia todos os problemas. Em 29/09 22h40 a preocupação era o volume de infraestrutura produzindo ainda visual de protótipo. Em 30/09 00h07 a V16 foi relatada com cabelo e expressões melhores em 192 × 256, mas detalhes finos desapareciam no tamanho real 48 × 64. A decisão foi separar aparência e acabamento 2D da pose já aprovada. Ver [código do CH Character Studio](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_character_studio/README.md).

## 3. Outubro: especificação do CH Blender como ferramenta para agentes

**03/10 — migração para repositório independente.** O [commit 76172a8](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) registra a transferência do núcleo de produção, CLI, workers, contratos, receitas, testes e documentos a partir do City Horizon. O relato da sessão “Configurar Runner Local” registra a necessidade de transferir dependências além da primeira migração; não bastava copiar os scripts. O mesmo dia contém a tentativa de runner Windows que clona o projeto mas encontra política de execução PowerShell bloqueando o job. Outra tarefa pede compatibilidade com CPU antiga, preservando a versão usada pelo perfil gráfico.

**03/10, 22h48 — “Configurar Runner Local”, prompt mestre recuperado.** A solicitação evolui para fábrica de assets especializada, com Blender 4.2.3 como dependência/renderizador. Não se pede reimplementar o Blender. O modelo de autoria proposto é:

```text
Pedido humano ou de agente
→ contrato de intenção
→ compilador de receita
→ biblioteca de componentes
→ geração geométrica/animação
→ preflight da cena
→ render proxy
→ revisão visual
→ correção localizada
→ bake final
→ validação de pacote
→ entrega ao motor do jogo
```

Pontos inéditos desse prompt, em relação ao resumo da migração:

- **CH_ASSET_INTENT_V1:** descrição, família, footprint, altura, paleta e materiais, partes semânticas, intenção de silhueta/movimento, direções, quadros, política de referência e orçamento de processamento como dados estruturados. O agente converte texto em contrato; o Blender não interpreta prosa.
- **CH_ASSET_RECIPE_V2:** DSL proposta com primitivas, curvas, extrusão, transformações e modificadores para reduzir scripts Python específicos por asset, utilizando componentes reutilizáveis.
- **CH_ASSET_LINEAGE_V1:** revisão, origem, componentes usados, dependências particulares e fingerprints. Diferenciar asset novo, revisão, variante e derivação.
- **freshBuild:** evitar que uma geração originalmente nova importe um builder de uma atração antiga ou preserve a identidade específica por engano. Reutilizar matemática, materiais e componentes genéricos é aceitável; registrar derivação quando houver.
- **Preflight e proxy antes do final:** validar geometria, escala, enquadramento, espaço e materiais sem render custoso; aprovar pranchas por hash; modificar apenas a parte rejeitada; preservar resultados aprovados.
- **Um contrato visual compartilhado:** câmera, perspectiva, luz global e RGBA; quatro orientações canônicas; atlas, máscaras e pacote auditado. Separar camadas estáticas e móveis e controlar worker pool.
- **Backend substituível:** manter a inteligência do pipeline no adaptador/compiler; não duplicar regras em builders de cada objeto. Usar Blender como backend escolhido.

O prompt chama expressamente o CH Blender de fábrica de assets/compilador especializado. Ele detalha uma arquitetura pretendida. Para distinguir o que foi efetivamente implementado, o [capítulo 13](13-ch-blender.md) liga as rotinas existentes aos commits do projeto. O [BAKE.md de dezembro](https://github.com/Softdown-prog/Ch_blender/blob/499f1031f34482027db1c598c24830302a766dc1/tools/terrania/BAKE.md) documenta pedidos versionados, worker isolado, validação de geometria, cache e auditoria visual reais. Não atribuir todos os contratos propostos a uma versão integralmente pronta em outubro.

## 4. Dezembro: desenho procedural, Flask e composição de efeitos

Decisões recuperadas de “Criar personagem pirata” (06–07/12) e das sessões de consolidação gráfica de 13/12:

- O Asset Forge deve produzir geometria, materiais, roupas, articulações e movimento como receitas e prévias CPU. Blender entra como backend de acabamento posterior à aprovação. Ficha de autoria por regiões, máscaras e variações devem manter identidade do personagem sem redesenhar cada cor.
- O Dataset Forge agrega exemplos, desenho procedural, Drawing Lab e um núcleo gráfico para superfícies e efeitos. O Flask é interface de autoria/controle e não o próprio motor físico de renderização. Os estudos de exportação separam geometria, composição RGBA, máscaras, mapas e validação.
- Registro de 13/12 09h39: [515ee71](https://github.com/Softdown-prog/A7-dataset-/commit/515ee711ab4ea3a0db671a6ef94ecd005e419b86) cria ponte Graphics Core/Drawing Lab e arquivos separados para base, efeitos, composição e cobertura. Oito verificações isoladas relatadas. Não fabricar mapas físicos para fumaça translúcida.
- Registro 13/12 18h38: [0c0f388](https://github.com/Softdown-prog/A7-dataset-/commit/0c0f3884720c97fa6a2ac97fd835e98830eb5111) modifica parâmetros temporais dos cinco efeitos reais. 120 quadros antes/depois; quadros únicos de 40 para 60, sem aumentar a diferença no fechamento do ciclo. GIF de 1,2 s e prancha de 60 quadros apresentados. Movimento orgânico visual ainda podia melhorar.
- Registro 13/12 18h42: [78bec68](https://github.com/Softdown-prog/A7-dataset-/commit/78bec689f27d2976230f87b76cedd6af753fe0cd) otimiza composição de gradientes na região realmente ocupada e reaproveita máscaras consecutivas. 140 comparações relatadas (100 cenas e 40 adversariais), sem alteração de pixels; quatro testes locais. Não houve medição de pico de RAM na VPS.
- Registro 13/12 18h56: [35b0bf6](https://github.com/Softdown-prog/A7-dataset-/commit/35b0bf65d40346f7de843d78929c84ae00bba0dc) audita semanticamente dez canais, mesmo se o hash de um arquivo alterado for recalculado. Relato: 40/40 composições, 36/36 corrupções detectadas, 5/5 metadados inválidos rejeitados; 32/96/256/512 px. Homologação completa do Skia, Flask e iluminação ainda pendente na ocasião.

Os quatro commits de dezembro foram abertos diretamente e apresentam os módulos e testes correspondentes. Os números vêm dos relatos contemporâneos; esta revisão não reexecutou os testes. O [diário Dot](diario-dot.md) complementa o capítulo com Mago, Golem, Pirata, montarias e a produção de vídeos.

## 5. Registro público anterior ao primeiro commit encontrado

A busca do domínio antigo do StartPCGame encontrou uma discussão na [comunidade oficial do Blogger, 15/03/2024](https://support.google.com/blogger/thread/264141879/estou-enfrentando-o-seguinte-problema-na-p%C3%A1gina-inicial-do-meu-bloggererr-too-many-accept-ch-restar?hl=en). O tópico menciona o domínio www.startpcgame.com. Isso situa a presença do antigo site naquela data; o conteúdo editorial e a data inicial de criação ainda dependem de arquivos contemporâneos ou captura arquivada. Não foi recuperada a página original nesta consulta. O [commit de novembro de 2024](https://github.com/Softdown-prog/StartPCGame-Scripts/commit/411c08733500f130f01def6c872c0c784e0bc988) registra separadamente um ajuste gráfico de jogo.

## Nota de cobertura

Este complemento registra os requisitos e a evolução técnica de ferramentas da Softdown. A cobertura histórica depende das conversas recuperáveis e das revisões preservadas. Um prompt de desenvolvimento é evidência de uma decisão/proposta anterior; uma revisão, de implementação registrada; um teste, do comportamento medido sob certas condições. Preservar essas diferenças é o que permite utilizar o caderno como portfólio técnico e registro histórico.

## 6. Registro consolidado das decisões de engenharia

**Consolidação: 23/12/2026 (Brasília).** Esta matriz relaciona decisões anteriores aos problemas que as motivaram, às alternativas experimentadas e aos resultados documentados. Não cria novos eventos históricos: remete aos registros primários e aos relatos datados nos capítulos indicados.

| Data do registro | Problema e alternativas | Decisão e consequência | Evidência |
|---|---|---|---|
| 30/08/2026 | Inconsistência de membros, escala e câmera em quadros 2D isolados; reconstrução 3D integral seria mais complexa. | Usar volume intermediário manipulável e renderizar novamente para sprites 2D, mantendo SDL3. | Seção 1; [Terranium](05-terranium.md), [animações](07-animacoes.md). |
| 12/09/2026 | Unity Hub não terminou a instalação; TLS e EPIPE impediram o piloto. | Experimentar Blender portátil e headless, inicialmente com um humano, quatro quadros e uma direção. | Seção 2, registros 11h27–13h11. |
| 12–13/09/2026 | FBX de movimento sem malha; rig Ch22 em T mesmo com quantidade de ossos semelhante. | Separar animação, skin e compatibilidade do rig; experimentar rig canônico e, em seguida, construção própria de corpo e esqueleto. | Seção 2, registros 13h53–18h17 e 13/09 08h02. |
| 19/09/2026 | Repetir enquadramento e iluminação manualmente para cada lado dificulta a uniformidade. | Rotacionar AssetRoot com câmera/luz fixas, registrar pivô e automatizar bake por contrato JSON. | [d1c3c8a](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997), [execução](https://github.com/Softdown-prog/City-horizon-/actions/runs/35441167022). |
| 24/09–06/10/2026 | Caminhada direcional e geração de personagem exigem ferramentas reaproveitáveis fora do jogo. | Separar Visitor Forge e construir geradores especializados; distinguir locomoção visual de deslocamento no motor do jogo. | [Movimentação](movimentacao-personagens.md), [ecd77b1](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836). |
| 29–30/09/2026 | Detalhe facial aprovado em 192×256 desaparecia em 48×64. | Priorizar legibilidade na escala de jogo e separar aparência/mascaras da pose aprovada. | Seção 2; [Character Studio](15-oficinas.md). |
| 03/10/2026 | Scripts acoplados ao City Horizon e dependências dispersas dificultavam reutilização. | Extrair CH Blender para repositório independente, com CLI, worker e contratos de entrada/saída. | [76172a8](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f). |
| 03/10/2026, 22h48 | Pedidos textuais não são uma cena pronta; mudanças globais podem destruir partes aprovadas. | Propor compilador de receitas, intenção, preflight, proxy, linhagem, correção localizada e validação; Blender permanece backend. | Seção 3 (prompt mestre), [CH Blender](13-ch-blender.md). |
| 04–05/12/2026 | Edição manual de demonstrações exige repetir seleção, montagem e exportação. | SoftVideo recebe timeline JSON por API/MCP; FFmpeg executa, Playwright captura, relatórios e miniaturas apoiam a revisão. | [SoftVideo](softvideo.md), [e4dcf50](https://github.com/Softdown-prog/SoftVideo-Engine/commit/e4dcf500071253dc960114e36b156e33152f355b). |
| 05–07/12/2026 | Render consome RAM; transferência HTTP 502 pode falhar após o cálculo. | Isolar a execução em contêiner temporário, preservar o resultado e separar transferência de nova renderização. | [Diário Dot](diario-dot.md), seção 1; [execução](https://github.com/Softdown-prog/Ch_blender/actions/runs/47556322480). |
| 06–13/12/2026 | Modelagem volumétrica necessita identidade estável, movimento e materiais; imagens translúcidas não justificam mapas físicos fictícios. | Usar partes, máscaras, receitas editáveis, prévia CPU e canais de composição distintos; comparar continuidade temporal e equivalência de pixels. | [Asset Forge](14-asset-forge.md), [515ee71](https://github.com/Softdown-prog/A7-dataset-/commit/515ee711ab4ea3a0db671a6ef94ecd005e419b86), [78bec68](https://github.com/Softdown-prog/A7-dataset-/commit/78bec689f27d2976230f87b76cedd6af753fe0cd). |
| 11/12/2026 | Túnica/capa ocultavam botas; cajado precisava acompanhar a mão. | Alterar o comprimento da roupa, preservar contato dos pés e encaixe do equipamento; repouso discreto e disparo sincronizado com o quadro. | [Diário Dot](diario-dot.md), seção 2, revisões do Mago. |
| 12/12/2026 | Phaser 4.3 apresentou inicialização Android emulada mais lenta e JS acima do orçamento. | Manter Phaser 3; experimento comparativo não alterou a produção. | [Diário Dot](diario-dot.md), seção 1. |
| 12–16/12/2026 | Espelhamento não preservava todos os detalhes; referência de escala variava; NPCs não atingiam a qualidade desejada. | Renderizar direções reais, usar Cavaleiro como referência de escala, revisar encaixe de montaria, preservar mecânicas e reprovar candidatos antes de integrar. | [Diário Dot](diario-dot.md), seção 3; [demonstrações](demonstracoes-visuais.md). |
| 13/12/2026 | Efeitos repetiam quadros e podiam apresentar inconsistências semânticas mesmo com hash recalculado. | Comparar quadros únicos e fechamento do ciclo; validar canais, metadados e corrupções intencionais. | [0c0f388](https://github.com/Softdown-prog/A7-dataset-/commit/0c0f3884720c97fa6a2ac97fd835e98830eb5111), [35b0bf6](https://github.com/Softdown-prog/A7-dataset-/commit/35b0bf65d40346f7de843d78929c84ae00bba0dc). |
| 16–21/12/2026 | Queda de perda no treino não demonstrava generalização; ambiente interrompia experimentos. | Separar geração de corpus, homologação, checkpoints, avaliação inédita e promoção; preservar pesos sem publicar candidato não aprovado. | [Diário Dot](diario-dot.md), seção 4 e registros horários de 20/12; [operador](04-operador.md). |

### Leitura por camada

- **Autoria:** descrição e referência visual, requisitos semânticos, escala e critérios de movimento.
- **Representação:** receitas JSON, componentes, geometria, rig, máscaras, iluminação e animação.
- **Execução:** worker, CLI ou API, backend gráfico ou audiovisual, processamento isolado e artefatos persistentes.
- **Revisão:** prévia, métricas, comparação visual em escala real, correção localizada e homologação.
- **Entrega:** PNG/atlas, manifesto, exportação e integração somente após aprovação.

As alternativas e decisões acima são atribuídas ao projeto Softdown e às respectivas datas documentadas. A existência de uma especificação não equivale à homologação de todos os requisitos; os links preservam quais resultados foram relatados e quais arquivos foram versionados.

### Decisões complementares · oficinas de jogos e operador

| Data ou revisão de referência | Problema ou motivação | Decisão registrada | Fonte |
|---|---|---|---|
| 16/09/2026 | Avaliar acabamento do telhado sem confundir resolução com geometria. | Conservar geometria e testar supersampling 2× separadamente. A revisão exata do telhado ainda não foi localizada. | [Pesquisas](01-pesquisas.md), registro de 16/09. |
| 26–29/09/2026 | Árvores dentro das alturas desejadas ainda apresentavam galhos em andares e silhueta artificial. | Avaliar câmera do mapa, sobreposição de folhas, visibilidade de galhos e organicidade do tronco. Preservar estudos separados da arte de produção; revisar receitas em lugar de aceitar a medida de altura como único critério. | [Estudo de oiti](https://github.com/Softdown-prog/City-horizon-/commit/bd4e1d1cf78e62dcde3dba4a01f268f19c91cff7), [mangueira](https://github.com/Softdown-prog/City-horizon-/commit/fb91d49161ffb57d6816f7112c4676761ecbac90), [relatos](01-pesquisas.md). |
| 27/09/2026, 22h16 | Diferentes candidatos de pedestre dificultavam a comparação. | Escolher CH Actor como referência do mapa; fixar câmera ortográfica, girar ator e não confundir candidato anterior com o atual. | [CH Actor Lab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_actor_lab/README.md), [oficinas](15-oficinas.md). |
| 06/10/2026 | Spritesheet bem empacotada não garante poses corretas. | Separar empacotador com verificação de âncora e gerador das poses em grade de pixels. | [601ee809](https://github.com/Softdown-prog/A7-forge-2D-/commit/601ee809288c8389de10b6821f126237a7275799), [78bbe703](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb). |
| Revisão de 14/10/2026 | Edição de cenário precisa preservar escolha do mapa ativo, posição e transições de materiais. | Map Forge exporta cenário e explicita ativação; Terrain Blend trata transições, Math Worker centraliza projeção e regras de colocação. | [Map Forge](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/map_forge/README.md), [Placement Engine](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/docs/map_forge/phase_e_placement_engine.md). |
| Revisão de 14/10/2026 | Sons de origens distintas exigem tratamento e compatibilidade na reprodução. | CH Audio Lab separa obtenção da fonte do processamento/validação, mantendo formatos e relatórios; a cópia A7 conserva os contratos. | [CH Audio Lab](https://github.com/Softdown-prog/City-horizon-/blob/00d54ab69dec79f7c6d4ac00e66ec7a52396ebee/tools/ch_audio_lab/README.md), [A7 Audio Lab](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/tools/a7_audio_lab/README.md). |
| 07/12/2026 | Traduzir o item de referência para outra geometria pode fechar o furo de um anel ou deformar sua silhueta. | Preservar receita original, registrar operações não representáveis e usar primitiva toro quando exigida; verificar em escala de jogo. | [Pesquisas](01-pesquisas.md), [contrato volumétrico](../../tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md). |
| 10/12/2026 | Um modelo não é necessário para toda operação geométrica; acesso ao alvo compromete a avaliação. | Verificador do Lote 002 separado do piloto de arco e dos treinadores, com origem/operação/parâmetros como entrada e alvo reservado à avaliação. | [5044e88](https://github.com/Softdown-prog/A7-dataset-/commit/5044e8827dbe9de52a8a2e87367fb5bb2357cb64), [d6f3d8e](https://github.com/Softdown-prog/A7-forge-2D-/commit/d6f3d8e94bd76dce2b323f24812fc4af55d8ed8a). |
| 11/12/2026 | Uma política de seleção de operações pode ser confundida com uma decisão aprendida. | Separar família geométrica, fonte de parâmetros e execução; avaliar a política em casos reservados, comparando com regras na mesma divisão. | [a18d3fa](https://github.com/Softdown-prog/A7-dataset-/commit/a18d3fa33e02ac624a836fe7705b3643c01c140c), [821320e](https://github.com/Softdown-prog/A7-forge-2D-/commit/821320e3fa395317d18ce8c248d3b22b0d729232), [operador](04-operador.md). |
| 15/12/2026 | Propor correção de NPC não equivale a executá-la em outro projeto. | Definir identificador à parte da frase, trabalhar com checkout local do CH Blender e separar revisão de PNG, alteração da receita e integração. | [bb8b6fc](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8). |

As linhas denominadas “revisão de referência” identificam a versão na qual a arquitetura foi constatada, não uma data inferida de criação. A matriz complementa os capítulos de [pesquisas](01-pesquisas.md), [operador](04-operador.md) e [oficinas](15-oficinas.md), sem substituir suas fontes.

## 7. Casos recuperados de recorte, geração de imagens e validação visual

**Consolidação: 23/12/2026.** Quatro episódios de sessões antigas complementam as decisões anteriores. Os horários são de Brasília; as conversas são resumidas tecnicamente, sem expor links privados.

### 26/09/2026, 17h09–17h29 — “Melhorar caminhada do personagem”

O piloto da direção leste separou pernas e braços de um visitante existente. Em 56 px, as pernas ficaram rígidas, a roupa perdeu acabamento e os quadros gerados individualmente não alternaram de fato o pé dianteiro. A consulta daquele dia encontrou quatro PNGs do visitante e não encontrou sua fonte Blender ou camadas equivalentes; usar outros FBX mudaria a identidade. Às 17h16, o autor autorizou reconstruir a partir dos PNGs.

A tentativa relatada às 17h25, reconstruindo o passo e espelhando a vista oeste, não revelou as partes ocultas da anatomia. Outra revisão, às 17h29, apresentou bordas e sobreposições na calça e sapatos. A folha que já tinha sido rejeitada não foi reaproveitada. **Decisão:** desenhar poses completas ou reconstruir uma fonte articulável, com câmera fixa, validar antes de integrar. O relato informa que o repositório não foi alterado nestes pilotos rejeitados. Este caso explica por que uma operação de recorte não bastava para resolver o movimento.

### 04/10/2026, 17h41–18h00 — “Aprendizados Para City Horizon”

Uma captura do carrossel passou no workflow, mas a inspeção mostrou quatro carrosséis lado a lado, separados do footprint 4×4. O job tinha carregado a spritesheet de 48 quadros de 256×256 como uma imagem estática. O autor perguntou se o problema era no mapa, Map Forge, construção ou asset. A resposta separou o erro de validação do asset e pediu corrigir o job, extraindo o quadro zero antes de posicionar o objeto.

Dois commits foram verificados diretamente: [54ef5e6, workflow de recorte](https://github.com/Softdown-prog/City-horizon-/commit/54ef5e6799fd5476cbaa27fef961d9e62910ab7b) e [f04c770, configuração do teste](https://github.com/Softdown-prog/City-horizon-/commit/f04c7705804aa6d0e4fafcf188e7021db45d9a0c). O relato informa os parâmetros `mapforgeFrameIndex: 0`, largura e altura de 256 px. **Decisão:** o recorte correto precede a homologação de escala e âncora. O resultado verde anterior não basta; não alterar asset ou construção por um erro no teste.

### 08/12/2026, 18h05–18h10 — “Conversa casual PT-BR”

O autor discutiu reaproveitar referências de um projeto Windows anterior para extrair conhecimento visual, e testou uma folha de arqueiro com movimentos. A avaliação reconheceu coerência do layout e leitura da classe, mas constatou apenas uma direção, espaços vazios no ataque/reação e efeitos incompatíveis com o padrão pretendido. **Decisão:** distinguir referência de treinamento ou estudo de um sprite homologado para o Terrania, que exige quatro direções reais e identidade consistente. A folha não foi apresentada como asset final pronto para integração.

### 09/12/2026, 00h43 — “Resumo do repositório”

O autor compartilhou o relatório de um piloto de extração visual A7 em cinco imagens reais. A revisão [7b5f670](https://github.com/Softdown-prog/A7-forge-2D-/commit/7b5f6702d181f18a8010cefc8985144a56af26a7) foi conferida; inclui cliente/worker de ingestão, fila, armazenamento, análise visual e testes. As seguintes medições são do relatório contemporâneo, não uma nova execução:

| Referência | Resultado observado |
|---|---|
| Ficha ilustrada 1536×1024 | Original excedeu limite; a cópia menor não isolou arte de texto e ornamentos. |
| Spritesheet 1280×853 | Cópia reduzida produziu oito máscaras/SVGs candidatos; furos indevidos e ordem não homologada. |
| Barco PNG 512×512 | Máscara coincidiu com o alfa no limiar testado (IoU 1,0). |
| Casa isométrica 1254×1254 | Silhueta geral extraída da cópia reduzida, com falhas internas. |
| Cena 1408×768 | Fundo indeterminado; o extrator não forçou recorte. |

Quatro originais excederam o teto de 1 MP, três imagens geraram máscaras contando as cópias reduzidas, e o pico local relatado foi 99,1 MiB. Não eram testes na VPS. **Decisão proposta naquele momento:** classificar sprite isolado, folha, ficha e cena; recortar células na resolução original quando a grade for confiável; limitar memória por folha e quadro; preservar o original e pedir revisão em caso ambíguo; avaliar o extrator antes de admitir material para aprendizado. A sequência mostra que ingestão de imagem, extração útil e treinamento são etapas diferentes.

Esses quatro registros descrevem resultados negativos e critérios de decisão que complementam o [diário](diario-dot.md), a [movimentação](movimentacao-personagens.md) e a matriz da seção 6.

## 8. Decisões recuperadas do Codex Cloud · execução e terrenos

**06/12/2026, 19h22–19h26 BRT — teste isolado do CH Blender na VPS.** Para evitar que um teste de render alterasse a infraestrutura de produção, o piloto introduziu uma operação restrita de verificação e reutilização de contêiner existente, com identificação da imagem, trava exclusiva e recibo específico da execução, incluindo resultado e hash da imagem. O [commit 4d7c724](https://github.com/Softdown-prog/Painel/commit/4d7c7245a0b6b53cfef832da446a5682478ea149) foi confirmado na revisão, cujo relatório registra 70 testes do CH Blender, 19 do broker e seis de manutenção, todos offline. O piloto não despachou workflow, não fez deploy nem acessou a VPS. Faltava revisar a configuração do contêiner e a trava comum ao atualizador. **Decisão de engenharia:** separar preparação, admissão, execução e confirmação do resultado; não confundir testes simulados com validação real.

**06/12/2026, 22h01–22h07 BRT — validação dos oito chunks procedurais.** O exportador apresentava incompatibilidade de importação do módulo de proxy. O [commit e1284a3](https://github.com/Softdown-prog/Ch_blender/commit/e1284a3ae5e7a22d1e8dc963b57688e056a9becd) corrige o exportador e preserva a matriz do planner. No relatório da [execução 47726597078](https://github.com/Softdown-prog/Ch_blender/actions/runs/47726597078), todos os oito chunks do piloto passaram em runners hospedados Ubuntu 24.04; não eram renders na VPS. A verificação relatou:

| Medida | Resultado |
|---|---:|
| Terrenos | 8 PNGs RGB, 512×512 |
| Seed do manifesto | 842136 |
| Erro máximo de borda (limite 8) | 1 |
| Erro médio RGB máximo (limite 3) | 0,16489 |
| Maior PNG (limite 524.288 bytes) | 335.079 bytes |
| Escala de heróis na prancha | Cavaleiro, Mago e Druida 70 px; Arqueiro 71 px |

O relatório registra hashes SHA-256 dos arquivos, oito testes locais do módulo procedural e revisão visual de três chunks. **Decisão de engenharia:** corrigir exportação na branch de teste, preservar a matriz original e validar continuidade de borda, material, memória de saída e escala dos personagens antes de integrar. Não houve alteração da main do CH Blender, do Terrania ou da VPS nesse piloto.

Os dois commits foram conferidos diretamente no GitHub. As métricas são do relatório contemporâneo do Codex Cloud; não foram reexecutadas nesta consolidação. A decisão anterior de compatibilidade com CPU antiga consta da seção 3; a conversa local específica sobre adaptação ao processador não foi recuperada nesta consulta.

## 9. City Horizon · dos trilhos modelados no CH Blender à geometria procedural do Map Forge

Quatro commits originais foram abertos e seus diffs conferidos. A criação gráfica dos trilhos precede as revisões do despachante ferroviário de outubro. Datas de Brasília.

**29/09/2026, 23h23 — receita modular:** [8ff6cad](https://github.com/Softdown-prog/City-horizon-/commit/8ff6cad7a25d36f6c363495bc0c59e5635babac5) introduz `tools/tycoon_photo_studio/assets/rail_track_classic_01.track.json`, contrato `CITY_HORIZON_RAIL_TRACK_V1`, representação RGBA 2D para o runtime e estilo pré-renderizado de tycoon. O módulo reto 1×1 usa dimensão lógica 3,0, bitola 1,28, oito dormentes, aço escuro, madeira envelhecida e lastro compacto. O plano prevê encaixe contínuo em bordas, topologia reutilizada de estradas, colocação por arraste, curvas, desvios e cruzamentos.

**29/09/2026, 23h24 — construção Blender:** [f3372e5](https://github.com/Softdown-prog/City-horizon-/commit/f3372e5aaa26e0a2593e3e4f7a98da4032547a49) cria `tools/tycoon_photo_studio/build_rail_track_guarded.py` em Python, usando `bpy`. A função de construção lê dimensões da receita, configura materiais com Principled BSDF, cria leito contínuo até os limites do tile, distribui oito dormentes espaçados sem duplicá-los na emenda e modela as duas barras de aço. Há estágios preflight, proxy e final. **Decisão:** descrever o asset como dados, gerar sua geometria no Blender sob contrato de cena, preservar o alinhamento modular e separar prévia da entrega final.

**29/09/2026, 23h39 — malha procedural no Map Forge:** [32d0f15](https://github.com/Softdown-prog/City-horizon-/commit/32d0f15074cfdbe12de95131d758b36a8c8ff04e) introduz `src/rail_system.cpp`. O código C++ verifica dimensões, valores finitos, limites espaciais, raio de curva, subdivisões, vértices e índices; contém operações de geometria tridimensional e cálculo de orientação ao longo do caminho. **Decisão:** produzir a malha parametrizada do traçado no próprio sistema de mapas, sem depender de um PNG estático para representar toda curva.

**01/10/2026, 04h42 — revisão independente da geometria:** [67ad375](https://github.com/Softdown-prog/City-horizon-/commit/67ad375f319d1f58b97d675dea071872e2c38aae) introduz `tools/rail_visual_proof/render_rail_proof.py`. O script Python lê vértices e triângulos do contrato `CH_RAIL_VISUAL_PROOF_V1`, projeta a geometria isometricamente, ordena triângulos por profundidade e desenha a prancha com PIL. Separa cores de lastro, dormentes e barras de aço. **Decisão:** gerar demonstrações PNG/GIF para conferir a geometria exportada sem confundir o diagnóstico visual com a simulação dos trens.

A cadeia documentada é receita JSON, autoria Blender, malha procedural C++ e prova visual em Python. Ela complementa os módulos de mapa e estradas de [15-oficinas.md](15-oficinas.md). Os commits atestam a presença da implementação; esta revisão não fez novo render nem reexecutou testes.
