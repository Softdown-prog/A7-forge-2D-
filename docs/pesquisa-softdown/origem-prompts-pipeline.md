# Origem dos requisitos e decisões de arquitetura · Terranium, CH Blender e A7

[Índice](README.md) · [Linha do tempo](linha-do-tempo.md) · [Diário Dot](diario-dot.md) · [CH Blender](13-ch-blender.md) · [Asset Forge](14-asset-forge.md)

**Pesquisa e direção: Softdown.** Complemento histórico elaborado a partir de sessões antigas de ChatGPT e referências ao GitHub. Horários de Brasília (UTC−3). Os prompts abaixo são sínteses técnicas de instruções recuperadas, não transcrições integrais. Propostas, resultados relatados e código versionado são distinguíveis. Nenhuma conversa pessoal ou link privado é republicado.

## 1. Agosto: o problema original do Terranium

**24/08/2026, 22h59–23h00 — antecedentes no G2d.** O [README original](https://github.com/Softdown-prog/G2d/blob/5df5b1b095d6de18f1e6ed2a48a90fdc5b6363a9/README.md) e a [bíblia de arte](https://github.com/Softdown-prog/G2d/blob/ce25a6815694bf9a66754d71ca0880df2627f476/docs/ART-BIBLE.md) já fixavam perspectiva, câmera, luz, escala, regras de consistência e PNG como formato de produção. A [seção 12](#12-g2d--pesquisa-de-consistência-gráfica-e-cliente-2d-anterior-ao-terranium) detalha o projeto e seus 29 commits. São requisitos antecedentes, não uma implementação identificada de Blender.

**26/08/2026, 22h33 — Sprite Tool externa já citada no Terranium.** O [README da revisão bc813cd](https://github.com/Softdown-prog/2d2/blob/bc813cd4839067099af5aa4110a82b105a57e8fd/README.md) e o [README de tools](https://github.com/Softdown-prog/2d2/blob/bc813cd4839067099af5aa4110a82b105a57e8fd/tools/README.md) distinguem o jogo C++/SDL3 e uma Sprite Tool Python existente, externa ao executável. O primeiro especifica que seus JSONs de animação são lidos por `Animation::fromJsonFile`. Em [28/08, 18h31](https://github.com/Softdown-prog/2d2/commit/098ab91a53ee551137ce9e7dedca5463ff93fcb7), os dois documentos mantêm essa separação. Isso comprova a referência versionada à ferramenta auxiliar, mas não recupera seu código externo nem demonstra uso do Blender.

**30/08/2026, 16h52 e 16h56 — sessão “Separar Frames Sul”.** A mensagem das 16h52 registra a proposta inicial da conversão 2D→3D intermediário→2D; às 16h56, o autor pediu uma instrução para o Codex construir uma ferramenta de animação que importasse PNGs 2D, usasse uma representação intermediária manipulável de profundidade/volume somente para dar movimentos e controlar câmera, e voltasse a renderizar PNGs. O objetivo não era reconstruir o Blender nem migrar o jogo para 3D. O problema observado era a dificuldade de manter pernas, braços, proporções e ângulo constantes entre quadros.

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

**30/08/2026, 21h48 — retorno sobre a tentativa.** O autor relatou que a conversão para 3D não estava funcionando bem e que a alternativa seria abandonada naquele momento. O relato aponta uma tentativa anterior à formalização do CH Blender, mas não identifica qual software executou a conversão nem permite confirmar que o Blender já foi executado naquele dia. A busca nas conversas não encontrou, nesta revisão, um registro anterior a 30/08 que identifique nominalmente o Blender.

**Escopo da busca complementar de 23/12:** buscas de conversas anteriores a 30/08 não retornaram mensagens contemporâneas relevantes. Foram consultados commits anteriores a 06/09 nas branches padrão de 2d2, G2d, ch-si, City-horizon-, tools_python, Ch_blender, pngya e nos dois repositórios de nome A7 Forge; apenas 2d2, G2d e pngya retornaram commits nesse recorte. Nas árvores consultadas de G2d (25/08), 2d2 (26, 28 e 30/08) não foram localizados caminhos identificáveis de projetos Blender, arquivos `.blend` ou `.fbx`. A Sprite Tool externa é citada, mas pode estar fora das árvores. O resultado delimita a busca realizada; não é prova de inexistência de arquivos locais, branches não examinadas ou sessões de outras plataformas.

## 2. Setembro: do teste de personagem à fábrica de sprites

**05/09/2026, 10h03 e 10h13 — Blender explicitamente identificado.** O autor perguntou se o Codex poderia utilizar o Blender para produzir prédios e assets PNG e solicitou uma instrução de avaliação do ambiente, instalação e produção com autorização prévia. A orientação registrada propunha automatizar Blender por Python, fixar câmera ortográfica e exportar PNG RGBA para integração ao jogo C++/SDL3.

**05/09/2026, 10h18 e 10h28 — avaliação do ambiente Windows local.** A conversa registra inicialmente a viabilidade técnica de scripts Python e render em modo headless, sem instalação ou alterações. Às 10h28, a inspeção reportada indicava ausência de instalação detectável do Blender, executável conhecido, PATH ou registro de instalação nesse PC. A sequência inclui proposta de instalação e comando em modo background, não um recibo de execução. O registro não permite excluir experiências anteriores em outras máquinas, ambientes portáteis ou instalações não detectadas.

**05/09, 10h32 — “Definir contrato do projeto”.** A proposta para o Terranium usa personagem 3D, esqueleto, caminhada animada no Blender, câmera fixa, render de cada pose e spritesheet PNG, mantendo o jogo em SDL/C++. A técnica atacava inconsistências de escala, pernas e perspectiva.

**05/09/2026, 11h39 e 12h37 — primeiros renders explicitamente relatados na busca atual.** Às 11h39, uma resposta contemporânea avaliava um primeiro render de cafeteria reconhecível, com perspectiva isométrica controlada e aspecto low-poly. A resposta contemporânea registra a avaliação de três renders de uma cafeteria e aponta consistência de câmera, geometria, escala e iluminação, mas qualidade artística insuficiente. O episódio demonstra que a conversa já tratava de resultados de testes Blender, não só de um plano. Os arquivos originais do render, logs e projeto `.blend` ainda precisam ser associados à sessão para verificação independente; não foram recuperados nesta revisão. A versão efetivamente usada, comandos executados, origem dos arquivos e instante de instalação permanecem pendentes. Esta é a primeira execução relatada encontrada, não necessariamente a primeira execução real do autor.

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

## 10. City Horizon · atrações animadas e autoria procedural no CH Blender

A sequência seguinte recupera contratos e alterações de autoria gráfica em três atrações do parque. Foram abertos seis commits; os eventos adicionais da fila são localizados pelos seus títulos no histórico. Datas de Brasília.

### 21/09/2026 — roda-gigante

- **20h39:** [929243e](https://github.com/Softdown-prog/City-horizon-/commit/929243ed5661c1ffdbc42d63a6df91981309f64d) introduz `CITY_HORIZON_FERRIS_WHEEL_V1` em `tools/tycoon_photo_studio/assets/park_ferris_wheel_3x2.ferris.json`. Footprint 3×2, 12 gôndolas, raio 2,65, materiais configuráveis, ciclo de 12 quadros a 8 fps, giro em Y e regra de conservar gôndolas verticais.
- **20h40–21h11:** o histórico registra protótipo Blender [2d91f0b](https://github.com/Softdown-prog/City-horizon-/commit/2d91f0b25b3c025c84e26b262eb250ada534c7db), gate de autoria [fe8942f](https://github.com/Softdown-prog/City-horizon-/commit/fe8942f51e8bb81dc823a0d8d8378ebe6f6ea675) e primeira prévia sul [a2d3218](https://github.com/Softdown-prog/City-horizon-/commit/a2d3218c4546586b6a81e53ae9314bf3dc3c9b08).
- **22h02:** [65f4bd6](https://github.com/Softdown-prog/City-horizon-/commit/65f4bd6ddff6ba5cd04f6a22a3c84af720585958) revisa `build_ferris_wheel.py` para melhorar gôndolas e base. O código e a descrição deixam explícito o emprego do Blender como produção determinística de RGBA, sem transformar o jogo em 3D. Mais tarde o histórico registra um passe de detalhes para legibilidade 2D [4e73f1e](https://github.com/Softdown-prog/City-horizon-/commit/4e73f1eead3266ba7857109c2689cdc44a91f2c0).

**Decisão:** separar parâmetros mecânicos e artísticos, movimento das cabines e rotação da roda; revisar gôndolas, base e legibilidade antes de produzir sprites finais.

### 27–28/09/2026 — montanha-russa

- **27/09, 20h50:** [9cf61e1](https://github.com/Softdown-prog/City-horizon-/commit/9cf61e168b73d6e24525383bf6cbbfe08c96618f) introduz `CH_COASTER_TRACK_V0`, explicitamente protótipo. Define módulo reto, curva esquerda/direita, subida e descida; 3 unidades Blender por tile, passo vertical de 0,75, entradas/saídas com altura e orientação. Define representação visual por sprites pré-renderizados e modelo lógico de grafo mais linha central amostrada em 3D. Movimento do trem por distância ao longo da trajetória; ocupação, folgas e blocos são requisitos futuros no contrato.
- **20h50–21h15:** o histórico registra o protótipo procedural [68f71af](https://github.com/Softdown-prog/City-horizon-/commit/68f71afaa930c5c2fa93f69d28da38553082f081) e prévia reta [7cc74d5](https://github.com/Softdown-prog/City-horizon-/commit/7cc74d5ba8456fe3d5e2df00167b4503721ba3c8).
- **21h43:** [24b9ef2](https://github.com/Softdown-prog/City-horizon-/commit/24b9ef2b9c7329c5ece722441bffde4de55ef875) refina `build_coaster_track_guarded.py`, alterando raio da barra de 0,08 para 0,06; dormentes orientados pela tangente e inclinação; pórticos de apoio com vigas e pés dos dois lados da trajetória.
- **28/09:** fila de preflight de [curva esquerda](https://github.com/Softdown-prog/City-horizon-/commit/ebc1b2226d33bf1cd890efb6cf6b1c9be5aa5c81), [curva direita](https://github.com/Softdown-prog/City-horizon-/commit/efd1f6b0c296fea747a770e68095575a980d1224), [subida](https://github.com/Softdown-prog/City-horizon-/commit/6c4312056c1693c80c277aa7afb356ab11ddf0ca) e [descida](https://github.com/Softdown-prog/City-horizon-/commit/02c20a9823124307b379744ed50ca8860c4051db).

**Decisão:** compor o percurso com peças que conhecem o encaixe e a altura, em lugar de girar imagens estáticas; alinhar dormentes e suportes à geometria; manter simulação de movimento distinta da apresentação 2D. A fila não garante homologação de todos os módulos.

### 03/10/2026 — barca viking

- **08h10:** [6a2f86c](https://github.com/Softdown-prog/City-horizon-/commit/6a2f86c74f89c1199cbf345c1be145e1b517f197) introduz `CH_PIRATE_SHIP_CLEAN_SHEET_V1`, `pirate_ship_ride_clean_7x6.json`. Autoriza construção nova com base em fotografias de parques fornecidas pelo desenvolvedor, sem reaproveitar a geometria anterior da barca viking. Footprint 7×6, plataforma, torre, eixo de oscilação, casco, doze fileiras de assentos e materiais.
- **08h12–08h35:** histórico do [builder novo](https://github.com/Softdown-prog/City-horizon-/commit/77fed495378f89136b82f86d01b42037ce9ac6b6), prévia [691a732](https://github.com/Softdown-prog/City-horizon-/commit/691a732de9fe1947d2ea2b49c8563ff8cf02bd65), revisão da gôndola aberta [0ea04fc](https://github.com/Softdown-prog/City-horizon-/commit/0ea04fc2a21afaad243e7088f188d56226bc2a47) e ampliação da margem de câmera [1f25631](https://github.com/Softdown-prog/City-horizon-/commit/1f256318f2a5fe8c53af5059b6d1819e21ec0a46).
- **09h02:** [e3441e5](https://github.com/Softdown-prog/City-horizon-/commit/e3441e5e70924485d125582ce9135e4120df1efe) cria `build_pirate_ship_reference_driven.py`, contrato V2. Recebe JSON, utiliza bpy para gerar peças, vigas e casco parametrizado, aplica materiais e integra os estágios de revisão.

**Decisão:** reconstruir uma atração por referência, sem herdar automaticamente a geometria antiga; ajustar gôndola e margem de câmera em ciclos de prévia. O builder V2 representa a passagem para autoria por receita da nova solução.

O caso do carrossel é registrado na seção 7 (recorte e validação Map Forge). Estes casos complementam o estudo dos trilhos na seção 9. Não houve nova renderização ou homologação nesta consulta.

## 11. Índice ampliado de revisões do repositório CH Blender

**Consulta em 23/12/2026.** Combinação das 96 referências do [levantamento histórico](A7-PESQUISA-SOFTDOWN.md) com as 100 revisões recentes retornadas pelo GitHub, deduplicadas pela SHA completa: 35 registros em comum, **161 revisões distintas**, incluindo 65 não indexadas no levantamento anterior. O recorte começa em 03/10 e termina em 12/12/2026. A consulta recente foi limitada pelo serviço a 100 resultados; esta união não afirma cobertura de todo o histórico. Os registros antigos conservam a data já registrada; horários adicionais correspondem a Brasília. Os títulos são metadados Git, não resultados de nova execução ou inspeção de cada diff. Os capítulos anteriores detalham as implementações verificadas.

| Data | Commit | Mensagem registrada | Origem do índice |
|---|---|---|---|
| 2026-10-03 | [adc8d42](https://github.com/Softdown-prog/Ch_blender/commit/adc8d426916060cde6f9fe9ff0bff783595a1b63) | chore: add CH Blender migration workflow | histórico |
| 2026-10-03 | [76172a8](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | Migrate CH Blender from City Horizon | histórico |
| 2026-10-03 | [564ec96](https://github.com/Softdown-prog/Ch_blender/commit/564ec96d490f8f065bb19db72e5bd81b68fbec1c) | Migrate required CH Blender render dependencies | histórico |
| 2026-10-03 | [e47d93a](https://github.com/Softdown-prog/Ch_blender/commit/e47d93a9d2dce463338031b0f3618150432c93b7) | ci: configure CH Blender Windows self-hosted runner | histórico |
| 2026-10-03 | [fbed0d4](https://github.com/Softdown-prog/Ch_blender/commit/fbed0d403257c3c3a22d9e730debf7e6aa834e2f) | Add reproducible Blender 4.2.3 legacy CPU build and backend | histórico |
| 2026-10-03 | [1f7536d](https://github.com/Softdown-prog/Ch_blender/commit/1f7536d9b3c1450276edced61dab7a719773fa0d) | Merge branch 'ch-blender-423-legacy-cpu' | histórico |
| 2026-10-03 | [b07159f](https://github.com/Softdown-prog/Ch_blender/commit/b07159fe52388a23339ee7ba82d9031bbb89089a) | Sync CH Blender worker-pool improvements from City Horizon | histórico |
| 2026-10-03 | [624f8b1](https://github.com/Softdown-prog/Ch_blender/commit/624f8b1253bc0d23fc190053c5177584374064a9) | Merge CH Blender worker-pool improvements into main | histórico |
| 2026-10-03 | [dd45d9d](https://github.com/Softdown-prog/Ch_blender/commit/dd45d9d5fbe83ef659f8a1327319d95c1842f8a2) | test(ch-blender): queue first Phenom procedural tree render | histórico |
| 2026-10-03 | [9de75de](https://github.com/Softdown-prog/Ch_blender/commit/9de75deb6506af079804b21edca836990066e42c) | test(ch-blender): add lightweight procedural tree smoke builder | histórico |
| 2026-10-03 | [b923861](https://github.com/Softdown-prog/Ch_blender/commit/b9238613995df649e7b0cb2970d516c2585d06c2) | test(ch-blender): queue fast procedural tree smoke render | histórico |
| 2026-10-03 | [362eff1](https://github.com/Softdown-prog/Ch_blender/commit/362eff133f2f3ae87b14a8494a4ea669b163c5b1) | Fix native packaging and remove disabled OpenColorIO ISA units | histórico |
| 2026-10-03 | [91aeac2](https://github.com/Softdown-prog/Ch_blender/commit/91aeac263891fb800349a6577a02e7dbeb0d29eb) | Fix Windows build paths and Cycles chrono compatibility | histórico |
| 2026-10-04 | [6bb5a19](https://github.com/Softdown-prog/Ch_blender/commit/6bb5a199d72e163df4eb35bbc4a3bdf345941f5e) | fix(ci): do not cancel active CH Blender renders on new pushes | histórico |
| 2026-10-04 | [1bcc091](https://github.com/Softdown-prog/Ch_blender/commit/1bcc091196a6cf8fb4267ba7a60316a430dbc54c) | feat(texture): add procedural CH Texture Forge core | histórico |
| 2026-10-04 | [504a940](https://github.com/Softdown-prog/Ch_blender/commit/504a940c8f957437525c4d1f5d1388173a9de72b) | docs(texture): document CH Texture Forge v1 | histórico |
| 2026-10-04 | [17642de](https://github.com/Softdown-prog/Ch_blender/commit/17642de235c1e99c06dadb639e15c9c5e0f3dd18) | feat(vegetation): test CH Texture Forge bark on pink tree | histórico |
| 2026-10-04 | [384e3fa](https://github.com/Softdown-prog/Ch_blender/commit/384e3faa92fb62ef8ffeed1b3d0fe121e5443040) | fix(carousel): let worker own proxy stage | histórico |
| 2026-10-04 | [0483609](https://github.com/Softdown-prog/Ch_blender/commit/0483609c461fb8fbc57cb2acce54059e1abb0b8e) | fix(carousel): declare canonical 7x7 footprint keys | histórico |
| 2026-10-04 | [c5abe12](https://github.com/Softdown-prog/Ch_blender/commit/c5abe122709d5599e9934ba413f3cfdac457ebaa) | ci(carousel): rerun proxy after footprint fix | histórico |
| 2026-10-04 | [5eafdfe](https://github.com/Softdown-prog/Ch_blender/commit/5eafdfe331da7b33860b79dd6bd5f5183a00e593) | fix(carousel): add camera headroom for 5x5 proxy | histórico |
| 2026-10-04 | [2dff37d](https://github.com/Softdown-prog/Ch_blender/commit/2dff37d8a2b8849dd492e6976830cbf23048b936) | fix(camera): add orthographic depth guard for large assets | histórico |
| 2026-10-04 | [55d89ad](https://github.com/Softdown-prog/Ch_blender/commit/55d89ad2c9f39df31e4aed441e5e3672a58e2b86) | fix(carousel): keep 5x5 proxy in front of camera | histórico |
| 2026-10-04 | [536503c](https://github.com/Softdown-prog/Ch_blender/commit/536503c03de81592cf0207fb96b77aeef38f1ac6) | fix(carousel): keep guarded south proxy contract for four-dir bake | histórico |
| 2026-10-04 | [b024ba9](https://github.com/Softdown-prog/Ch_blender/commit/b024ba9715512c5aa0113c3abd6f98a567bc7beb) | fix(carousel): add fast animation proxy wrapper | histórico |
| 2026-10-04 | [2244577](https://github.com/Softdown-prog/Ch_blender/commit/224457785b00a46757b2a69f8331f1394c8938dd) | fix(carousel): add guarded fast primary-mask proxy wrapper | histórico |
| 2026-10-04 | [165481d](https://github.com/Softdown-prog/Ch_blender/commit/165481db164da55525d670d01d019432ffae95d7) | ci(carousel): rerun primary canopy masks with drift fix | histórico |
| 2026-10-04 | [d75a5ea](https://github.com/Softdown-prog/Ch_blender/commit/d75a5eaf5fd6cea27fde69139bedb7fcf646bc35) | ci(carousel): render fresh carousel SOUTH proxy | histórico |
| 2026-10-04 | [e589bfe](https://github.com/Softdown-prog/Ch_blender/commit/e589bfe053888fd5fc0eb3763547ede26f72d27c) | ci(carousel): render 5x5 scale proxy | histórico |
| 2026-10-04 | [176f792](https://github.com/Softdown-prog/Ch_blender/commit/176f7923471d31d3e25fdd50500415691e1aba9f) | ci(carousel): render 5x5 proxy after depth guard | histórico |
| 2026-10-04 | [2bcd009](https://github.com/Softdown-prog/Ch_blender/commit/2bcd009b07d1605b00626c25b7998618b3d92c52) | ci(carousel): render refinement proxy 006 | histórico |
| 2026-10-04 | [c7831b6](https://github.com/Softdown-prog/Ch_blender/commit/c7831b64dbc3aa435e76d445e995528260c9e17f) | ci(carousel): render compact 4x4 proxy | histórico |
| 2026-10-04 | [06bf957](https://github.com/Softdown-prog/Ch_blender/commit/06bf957c73438b7c8ccdfada1b60893cb2dc4387) | ci(carousel): render sculpted 4x4 refinement proxy 009 | histórico |
| 2026-10-04 | [be469bd](https://github.com/Softdown-prog/Ch_blender/commit/be469bd239d1243313da590e2ad00588a312b8ec) | ci(carousel): render widened canopy refinement proxy 010 | histórico |
| 2026-10-04 | [acf0953](https://github.com/Softdown-prog/Ch_blender/commit/acf0953e3a3e8b3120792851e181eaf6e052ae1c) | ci(carousel): render refinement proxy 011 | histórico |
| 2026-10-04 | [a0fb1cb](https://github.com/Softdown-prog/Ch_blender/commit/a0fb1cb7ff1fd2eb5f444db658007704bf7e37fe) | ci(props): render soda machine 60px proxy 001 | histórico |
| 2026-10-04 | [f673724](https://github.com/Softdown-prog/Ch_blender/commit/f6737242a4eb5b9113dedbf4d1f992abc951a329) | ci(carousel): render closed silhouette proxy 014 | histórico |
| 2026-10-04 | [f8d972a](https://github.com/Softdown-prog/Ch_blender/commit/f8d972a0a7d7074817521916d9efb1541762afc2) | ci(carousel): render four canonical directions proxy 015 | histórico |
| 2026-10-04 | [b0f8a6a](https://github.com/Softdown-prog/Ch_blender/commit/b0f8a6a40715ca89f38b796352087a1d4a2946c8) | ci(props): render soda machine v2 proxy 001 | histórico |
| 2026-10-04 | [96e9da0](https://github.com/Softdown-prog/Ch_blender/commit/96e9da024727a2e6e77af24b29dd1d22abc66774) | ci(carousel): render 48-frame four-direction animation proxy | histórico |
| 2026-10-04 | [71f8b63](https://github.com/Softdown-prog/Ch_blender/commit/71f8b6322d200d0ef70e543d0eaf62234d091ae5) | ci(vegetation): render pink flowering tree proxy 001 | histórico |
| 2026-10-04 | [25f9d38](https://github.com/Softdown-prog/Ch_blender/commit/25f9d38574980e11a4a081813ba0b67bf525d2af) | ci(vegetation): render smoother pink flowering tree proxy 002 | histórico |
| 2026-10-04 | [751ea9e](https://github.com/Softdown-prog/Ch_blender/commit/751ea9ee220f42e704729375851a582323178624) | ci(vegetation): render pink defined-leaf tree proxy 003 | histórico |
| 2026-10-04 | [91ec065](https://github.com/Softdown-prog/Ch_blender/commit/91ec065a2aff32183da8d6e507aa4d12d4267667) | ci(vegetation): render gameplay-scale pink tree proxy 004 | histórico |
| 2026-10-04 | [076734e](https://github.com/Softdown-prog/Ch_blender/commit/076734e5f31c9688920ef459f3779b38c6e0303f) | ci(vegetation): render dense pink tree proxy 005 | histórico |
| 2026-10-04 | [a3f18f9](https://github.com/Softdown-prog/Ch_blender/commit/a3f18f9c4e70b6db2ddea9e6dbd8f7e3d7bd3dd9) | ci(vegetation): render refined pink tree proxy 006 | histórico |
| 2026-10-04 | [59358d9](https://github.com/Softdown-prog/Ch_blender/commit/59358d94613ade1b8973f954bcd7bc23f868e6d3) | ci(vegetation): render pink tree four canonical directions | histórico |
| 2026-10-04 | [be53d9f](https://github.com/Softdown-prog/Ch_blender/commit/be53d9f83a71c67851126dafd152af3692c006bd) | feat(carousel): enable 48-frame ride animation plan | histórico |
| 2026-10-04 | [24aa33b](https://github.com/Softdown-prog/Ch_blender/commit/24aa33bce92cff37e7785de49a135ab8b7b09c7e) | feat(carousel): add guarded 48-frame animation baker | histórico |
| 2026-10-04 | [8ea90fb](https://github.com/Softdown-prog/Ch_blender/commit/8ea90fb588321c065644262455bc91bf80cd981a) | ci(carousel): rerun animation with fast proxy frames | histórico |
| 2026-10-04 | [116de40](https://github.com/Softdown-prog/Ch_blender/commit/116de40da23a4d5d2fd77cbbd260311b8356e538) | ci(carousel): batch animation and primary-mask proxy 003 | histórico |
| 2026-12-05 | [82a7e06](https://github.com/Softdown-prog/Ch_blender/commit/82a7e06b910ca8a242e419c0f3c8747158f7ef4e) | feat(terrania): isolate sprite profile and atlas export contract | histórico |
| 2026-12-05 | [f493c4a](https://github.com/Softdown-prog/Ch_blender/commit/f493c4a6cc279300269098ceba756826c2e60fff) | ci(terrania): export verified crab sprite bytes for game handoff | histórico |
| 2026-12-05 | [242456a](https://github.com/Softdown-prog/Ch_blender/commit/242456aaf9623cd04aee5f3ff1c62f46ddc4d8dd) | feat(terrania): model and bake storm serpent directional sprites | histórico |
| 2026-12-05 | [b82cefb](https://github.com/Softdown-prog/Ch_blender/commit/b82cefbe06c63afe0fb08d130de0a72d7537d6c6) | fix(terrania): explicitly apply canonical AgX on preview | histórico |
| 2026-12-05 | [92a61ec](https://github.com/Softdown-prog/Ch_blender/commit/92a61eca6e5b54ebf19483501bf4f02863af755a) | fix(terrania): use one model path for serpent bake | histórico |
| 2026-12-05 | [63ad52c](https://github.com/Softdown-prog/Ch_blender/commit/63ad52cd03be156d4033e71eed6a54013aaae6e6) | feat(terrania): prepare isolated VPS CPU render capacity probe | histórico |
| 2026-12-05 | [a5c4ee8](https://github.com/Softdown-prog/Ch_blender/commit/a5c4ee8a3ac1ec3427eda401ce689b48aa4e1cf0) | ci(terrania): validate bounded CPU render on hosted runner | histórico |
| 2026-12-05 | [2e271ce](https://github.com/Softdown-prog/Ch_blender/commit/2e271ce31b8fc676ab4de7f2fa6cc36b65fa3244) | ci(terrania): render actual coral crab preview with canonical kit | histórico |
| 2026-12-05 | [59d3cde](https://github.com/Softdown-prog/Ch_blender/commit/59d3cde668bce7274faeabb310db3567bde5c775) | ci(terrania): render full coral crab directional candidate sheet | histórico |
| 2026-12-05 | [0773b00](https://github.com/Softdown-prog/Ch_blender/commit/0773b0064f169654c02ac774ebd1488aac24c270) | feat(terrania): validate geometry and every sampled animation pose | histórico |
| 2026-12-05 14:14 | [2baa8bf](https://github.com/Softdown-prog/Ch_blender/commit/2baa8bff67d7525f2d8417b1f4e7926f08bfc9cd) | feat(agent): add compact project-scoped capabilities and discovery guide | consulta recente |
| 2026-12-05 14:16 | [1a89f94](https://github.com/Softdown-prog/Ch_blender/commit/1a89f94874b89f0ebd41513f152092a27376a006) | fix(queue): preserve 15 invalid historical jobs outside active execution | consulta recente |
| 2026-12-05 14:30 | [b901a24](https://github.com/Softdown-prog/Ch_blender/commit/b901a24dee720b0076b8b74d42c87e742198e916) | refactor(terrania): unify canonical sprite bake behind explicit validated requests | consulta recente |
| 2026-12-05 14:30 | [bfd0c75](https://github.com/Softdown-prog/Ch_blender/commit/bfd0c75b67ae98a498c1687a6ea91df65f80ba7a) | test(terrania): request one real shared executor crab regression bake | consulta recente |
| 2026-12-05 14:41 | [2809aeb](https://github.com/Softdown-prog/Ch_blender/commit/2809aebe2b3dfa01ba179d330424c4ad2cef3798) | feat(terrania): structured bake results and verified artifact handoff | consulta recente |
| 2026-12-05 14:51 | [4421275](https://github.com/Softdown-prog/Ch_blender/commit/44212753c9e2e96dcc21e5414f3af7dd1cfe7544) | feat(terrania): content-addressed frame checkpoints and verified resume | consulta recente |
| 2026-12-05 14:52 | [38a6b96](https://github.com/Softdown-prog/Ch_blender/commit/38a6b961471c143a16fdccaf24f95fec6bbecbdb) | test(terrania): request one checkpoint-enabled regression bake | consulta recente |
| 2026-12-05 14:55 | [5ffd607](https://github.com/Softdown-prog/Ch_blender/commit/5ffd6078fdfa2949b16f11ed1705de32d8b89fcd) | feat(terrania): reference material library and explicit linear RGB conversion | consulta recente |
| 2026-12-05 14:56 | [433ad8b](https://github.com/Softdown-prog/Ch_blender/commit/433ad8bdb382b30793ddb513369798df85acfbfa) | test(terrania): record cache evidence and request exact-input recovery check | consulta recente |
| 2026-12-05 14:59 | [183556e](https://github.com/Softdown-prog/Ch_blender/commit/183556e91bfd1b54c5d1cb1a4a736da99576be47) | feat(terrania): calibrate reference materials under canonical AgX studio | consulta recente |
| 2026-12-05 15:07 | [2b22ceb](https://github.com/Softdown-prog/Ch_blender/commit/2b22ceb74e08f2694159053fefea45ef6dd5bbc5) | feat(terrania): read-only visual sprite diagnostics and real artifact audit | consulta recente |
| 2026-12-05 15:15 | [4008adc](https://github.com/Softdown-prog/Ch_blender/commit/4008adc72c8be4f592ddb2f8f2e3d4733d38b35a) | feat(terrania): preflight 24 evaluated poses and attach visual evidence | consulta recente |
| 2026-12-05 15:16 | [446bbf0](https://github.com/Softdown-prog/Ch_blender/commit/446bbf02e8c9b3dd81bb96a66419fd982dd86602) | test(terrania): validate geometry preflight and visual evidence in a real bake | consulta recente |
| 2026-12-05 15:21 | [5f1a17a](https://github.com/Softdown-prog/Ch_blender/commit/5f1a17a00edcc55b4b23e721410ba2dc2fce23cd) | fix(terrania): measure evaluated instances in geometry preflight | consulta recente |
| 2026-12-05 15:21 | [9d944a3](https://github.com/Softdown-prog/Ch_blender/commit/9d944a3b386b0d4ed80152bcb161fb39876f5475) | Merge pull request #6 from Softdown-prog/claude/terrania-lote2-ref · Terrania: atualiza referência para a main com o lote 2 do Norte | consulta recente |
| 2026-12-05 15:24 | [f329adc](https://github.com/Softdown-prog/Ch_blender/commit/f329adcec1789e58acf01a1055943c201fffbc34) | refactor(queue): categorize 351 jobs and skip relocation-only renders | consulta recente |
| 2026-12-05 15:37 | [a625397](https://github.com/Softdown-prog/Ch_blender/commit/a62539708d4d5c185b4de23618cc15c3431f657d) | feat(mcp): add read-only CH Blender stdio server and protocol tests | consulta recente |
| 2026-12-05 15:50 | [71ecab5](https://github.com/Softdown-prog/Ch_blender/commit/71ecab56ab68e22add628975b3e92c0bf3cb7bed) | ci: prepare tested CH Blender image publication from main | consulta recente |
| 2026-12-05 15:52 | [5db3ad8](https://github.com/Softdown-prog/Ch_blender/commit/5db3ad87b1a584d4b3945c9cf810173e2981048d) | feat(vps): update only the stopped CH Blender worker from verified CI | consulta recente |
| 2026-12-05 19:34 | [29d76c9](https://github.com/Softdown-prog/Ch_blender/commit/29d76c94cc15cf76b2f41771e046fe675a523028) | docs(terrania): require four independently rendered sprite directions in V2 | consulta recente |
| 2026-12-05 20:53 | [212b98d](https://github.com/Softdown-prog/Ch_blender/commit/212b98dabfdf1a823ab1aaa7ce2c3cf8c7b0ddc9) | feat(terrania): validate and audit explicit four-view sprite candidates | consulta recente |
| 2026-12-05 21:03 | [af2f4f9](https://github.com/Softdown-prog/Ch_blender/commit/af2f4f903d07e1832ab743f5cc2d8d300af49587) | feat(terrania): share four-view pose plan and isolate V2 frame checkpoints | consulta recente |
| 2026-12-05 21:19 | [bd97ce0](https://github.com/Softdown-prog/Ch_blender/commit/bd97ce0afe4b143d183bf7bb931202383e080b6e) | feat(terrania): route explicit V2 bake requests and verify four-view artifacts | consulta recente |
| 2026-12-05 21:20 | [25aaa5c](https://github.com/Softdown-prog/Ch_blender/commit/25aaa5ce7c4b41affa9848d06d7699ad0344a0f8) | test(terrania): request one full four-direction coral crab candidate | consulta recente |
| 2026-12-05 21:31 | [86d75f2](https://github.com/Softdown-prog/Ch_blender/commit/86d75f2d6bbaab00406bb39bf6c82c00ffaaa5b4) | docs(terrania): record verified full V2 coral crab bake evidence | consulta recente |
| 2026-12-05 21:33 | [1bb2d11](https://github.com/Softdown-prog/Ch_blender/commit/1bb2d11d30d404751c5f0cec79c5d69d121b6e03) | fix(mcp): audit explicit Terrania V2 sprite layouts and provisional budgets | consulta recente |
| 2026-12-05 21:37 | [4f0a298](https://github.com/Softdown-prog/Ch_blender/commit/4f0a298505c3ccc1595f2f76146fe0873b285c5d) | fix(terrania): preserve resolved V2 contract on executor failures | consulta recente |
| 2026-12-05 21:41 | [049a0e5](https://github.com/Softdown-prog/Ch_blender/commit/049a0e513aba9664b0994fee292039a2c61d04bc) | fix(terrania): validate V2 candidate resource evidence before transfer | consulta recente |
| 2026-12-05 21:46 | [4258e2e](https://github.com/Softdown-prog/Ch_blender/commit/4258e2edc583f29ea79842f601b4df82d96238b4) | docs(terrania): record offline inspection of actual V2 pilot artifact | consulta recente |
| 2026-12-05 22:06 | [6327381](https://github.com/Softdown-prog/Ch_blender/commit/6327381f36c836216a63e9e87b79da21c80c0194) | test(terrania): request full V2 asymmetric storm serpent pilot | consulta recente |
| 2026-12-05 22:08 | [dcd6330](https://github.com/Softdown-prog/Ch_blender/commit/dcd6330709ac024fabb102fcd64edef21da724c2) | feat(terrania): run pinned V2 inventory and isolated game pilot review | consulta recente |
| 2026-12-05 22:10 | [8495641](https://github.com/Softdown-prog/Ch_blender/commit/8495641f909c97bfd1288c9890ecd8de74511998) | test(terrania): benchmark real V2 sprite loading and renderer in Chromium | consulta recente |
| 2026-12-05 22:11 | [e2b2db1](https://github.com/Softdown-prog/Ch_blender/commit/e2b2db10059eee23f44656e13e8f69daa44c8afe) | fix(ci): stop entire isolated Angular capture process group before Playwright | consulta recente |
| 2026-12-05 22:14 | [d370c3a](https://github.com/Softdown-prog/Ch_blender/commit/d370c3a8044173f2dbb7e94787d032feb7d2d0f1) | docs(terrania): record second full V2 bake and measured budget blockers | consulta recente |
| 2026-12-05 22:21 | [a16ec6e](https://github.com/Softdown-prog/Ch_blender/commit/a16ec6e5777e62d8aeae6ace74373a1cff7b99b6) | test(terrania): target natural serpent with browser QA and reframe legacy giant | consulta recente |
| 2026-12-06 00:18 | [37687bc](https://github.com/Softdown-prog/Ch_blender/commit/37687bc2f00702c2951ff13a23e9f092349c7c69) | fix(qa): verify exact regional defeat instead of slime counter; isolate giant bake | consulta recente |
| 2026-12-06 01:11 | [5edd69e](https://github.com/Softdown-prog/Ch_blender/commit/5edd69e81e5af12ced981221cd63a71f29f6a6f0) | terrania: workflow de bake dos icones 3D dos itens de monstro (#9) · Disparo manual com kit do Terrania fixado por commit (lista em tools/terrania/loot/kit_refs.txt), · Blender 5.3 sem rede, empacotamento igual ao do jogo e artefato com SHA-256 e comparacao com a · folha publicada. Nao grava no Terrania. Nenhum bake e disparado por este commit. · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW · Co-authored-by: Claude <noreply@anthropic.com> | consulta recente |
| 2026-12-06 01:17 | [c448887](https://github.com/Softdown-prog/Ch_blender/commit/c44888742d817f04f813cfcd98d3d1595a9d0624) | terrania-loot-icons: validar o PNG sem PIL (o runner nao tem a biblioteca) (#10) · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW · Co-authored-by: Claude <noreply@anthropic.com> | consulta recente |
| 2026-12-06 12:28 | [d469615](https://github.com/Softdown-prog/Ch_blender/commit/d469615e8342bc391780536911baf317b36e02cf) | test(terrania): run natural monster combat QA batches across desktop and Android | consulta recente |
| 2026-12-06 13:32 | [4b32457](https://github.com/Softdown-prog/Ch_blender/commit/4b324575db29ac22412f847ae9fb756a32a0aa5d) | fix:calibrate-west-silhouettes-against-game | consulta recente |
| 2026-12-06 13:32 | [b90dca8](https://github.com/Softdown-prog/Ch_blender/commit/b90dca894a6d154e1de6c8098a4e39b480bdd63e) | fix:guard-west-walk-variation-and-golem-framing | consulta recente |
| 2026-12-06 13:32 | [c43df6d](https://github.com/Softdown-prog/Ch_blender/commit/c43df6dd412fa882f827560e8f966e9306fe1dbf) | fix:match-west-proxy-widths-to-procedural-measurements | consulta recente |
| 2026-12-06 13:32 | [ad6d0dc](https://github.com/Softdown-prog/Ch_blender/commit/ad6d0dc5c56e42ab66f2e44e06bdce96ba2d7c70) | fix:keep-luminous-fissures-visible-and-weather-rock-materials | consulta recente |
| 2026-12-06 13:32 | [f67d6e6](https://github.com/Softdown-prog/Ch_blender/commit/f67d6e6b9e778abfef5d4c08cd80bb8111d79bc6) | fix:give-griffin-feathers-curved-volume | consulta recente |
| 2026-12-06 13:32 | [b6362c4](https://github.com/Softdown-prog/Ch_blender/commit/b6362c4a98904136d3c11fb93bacfefe080f7b7e) | fix:embed-magma-fissures-in-the-crust-surface | consulta recente |
| 2026-12-06 13:32 | [7c924b2](https://github.com/Softdown-prog/Ch_blender/commit/7c924b253e2506803a6e748f435972c02855f042) | fix:keep-surface-cracks-within-tapered-crust | consulta recente |
| 2026-12-06 13:32 | [dc228fe](https://github.com/Softdown-prog/Ch_blender/commit/dc228fe3fd14ef0e8d1e6c863068da2c09406f69) | feat:record-owner-approval-and-bake-west-v2-sheets | consulta recente |
| 2026-12-06 13:32 | [24715a7](https://github.com/Softdown-prog/Ch_blender/commit/24715a7d836dd596d159c2382dfcfffa18d1b6bf) | feat:refine-west-creature-colors-and-surface-detail | consulta recente |
| 2026-12-06 13:32 | [34ec2b2](https://github.com/Softdown-prog/Ch_blender/commit/34ec2b27a539148ef44be5acab3f3e384363db07) | docs:align-west-preview-gate-with-canonical-v2 | consulta recente |
| 2026-12-06 13:32 | [aa4292f](https://github.com/Softdown-prog/Ch_blender/commit/aa4292fd2a94cf4df23a358e60db8599665dca1c) | feat:prepare-reviewed-west-v2-final-workflow | consulta recente |
| 2026-12-06 13:32 | [82448a5](https://github.com/Softdown-prog/Ch_blender/commit/82448a5024fc5584a50dd1730a59d2faa17abdb4) | feat:west-v2-review-candidates | consulta recente |
| 2026-12-06 13:33 | [0e88902](https://github.com/Softdown-prog/Ch_blender/commit/0e88902f50aee2d1a0591ac89e51aa350640d0e3) | fix: seleciona aprovacoes do Oeste apos rebase sem repetir renders · Busca o SHA anterior exato quando ausente no checkout. Push sem nova · aprovacao produz fila vazia; nao substitui base nem aprova por inferencia. · Seis regressoes e 108 testes Terrania verdes. Fontes aprovadas preservadas. | consulta recente |
| 2026-12-06 13:33 | [4f01f9b](https://github.com/Softdown-prog/Ch_blender/commit/4f01f9b087fd2d635dd72ad577c2af94896465eb) | docs: concilia Oeste com main e reserva ADR 0243 | consulta recente |
| 2026-12-06 13:33 | [d7820e4](https://github.com/Softdown-prog/Ch_blender/commit/d7820e4d51f8266f848a8706b530f7d18dc4f9e6) | feat: exporta folhas aprovadas do Oeste dentro do contrato · Paleta canonica, compressao sem perda adicional e tratamento limitado de ringing. · Registra a falha original de orcamento e a validacao separada da exportacao. | consulta recente |
| 2026-12-06 13:36 | [5589b87](https://github.com/Softdown-prog/Ch_blender/commit/5589b87509c1a923eaad37a5f36f164409a1df01) | feat: plan bounded procedural tile batches without launching Blender | consulta recente |
| 2026-12-06 13:37 | [b69352d](https://github.com/Softdown-prog/Ch_blender/commit/b69352db40cd5914f9f3d679486e12cd806ba5a6) | ci: validate procedural planner independently of Blender | consulta recente |
| 2026-12-06 13:37 | [935367e](https://github.com/Softdown-prog/Ch_blender/commit/935367ee2c60a896b9e6d42398e400f774de6490) | docs: define source-driven procedural conversion stages | consulta recente |
| 2026-12-06 13:37 | [8291df0](https://github.com/Softdown-prog/Ch_blender/commit/8291df001bfd54cd404986662baa8b7bb43b0531) | test: cover procedural inventory, determinism and invalid batches | consulta recente |
| 2026-12-06 13:37 | [b5fcb2c](https://github.com/Softdown-prog/Ch_blender/commit/b5fcb2c7d2b640181b0fa6f259b34e497bbac274) | feat: sample actual Terrania terrain with its original generator | consulta recente |
| 2026-12-06 13:46 | [4031496](https://github.com/Softdown-prog/Ch_blender/commit/4031496b2151db2b317513ee1199b8684c845453) | ci: sample eight real Terrania chunks and verify procedural inventory | consulta recente |
| 2026-12-06 14:06 | [358b5f6](https://github.com/Softdown-prog/Ch_blender/commit/358b5f6b351c06d6ee513b3ba3f9d9c5fddd314c) | docs: atualiza ADR do Oeste apos arvore publicada | consulta recente |
| 2026-12-06 14:14 | [8a7637c](https://github.com/Softdown-prog/Ch_blender/commit/8a7637c6a01c0247517d7359845b23778b21cad9) | feat: capture real terrain painter and render bounded Blender review proxies | consulta recente |
| 2026-12-06 14:17 | [0f6bb61](https://github.com/Softdown-prog/Ch_blender/commit/0f6bb61ab370e86d70988c2e24635d1c05760ae4) | Merge pull request #7 from Softdown-prog/feat/west-creatures-v2 · feat: monstros do Oeste V2 aprovados e exportação dentro do contrato | consulta recente |
| 2026-12-06 14:20 | [d82c6e3](https://github.com/Softdown-prog/Ch_blender/commit/d82c6e3a2be7cc05cdf4ef7026d52fd353f66c7b) | fix: initialize Blender world explicitly for empty procedural preview scenes | consulta recente |
| 2026-12-06 14:28 | [8e2ad04](https://github.com/Softdown-prog/Ch_blender/commit/8e2ad04d9a78eca1edfe5a5278890a4a4f7be8f3) | Merge pull request #11 from Softdown-prog/feat/procedural-batch-planner-v1 · Feat/procedural batch planner v1 | consulta recente |
| 2026-12-06 14:32 | [92d3618](https://github.com/Softdown-prog/Ch_blender/commit/92d36188c59eac3dedfa69e6e24d89a9054d6849) | feat: add registered ground pixel diagnostics and source/proxy review board | consulta recente |
| 2026-12-06 14:45 | [2f2d485](https://github.com/Softdown-prog/Ch_blender/commit/2f2d4859d675b8710fa2c723a9d01317d2e5fd70) | feat: compare new hero sprites in original and Blender terrain context | consulta recente |
| 2026-12-06 14:50 | [76fe6ed](https://github.com/Softdown-prog/Ch_blender/commit/76fe6ed04e53627e29a19825abc221fcfff8df73) | fix: ancora joelhos equinos sem duplicar a origem aplicada · Move a malha pelo delta e verifica centros nas 104 poses. · Regressao real no Blender rejeita o deslocamento absoluto anterior. · Postura neutra com ossos ajustados e quadris fixos como no painter. | consulta recente |
| 2026-12-06 14:50 | [2368064](https://github.com/Softdown-prog/Ch_blender/commit/2368064399ad5998b937f6a85e4d37a822862f9f) | fix: divide final equino em quatro partes completas e auditadas · O run integral atingiu 1200 s com 75/104 frames e nao e promovido. · 26 frames por parte, ate duas em paralelo; mesmos 2 CPUs e 1536 MiB. · Coletor exige 104 frames das mesmas fontes, amostras, poses e aceite. · 18 testes puros e duas fixtures de pixels passam; fontes aceitas preservadas. | consulta recente |
| 2026-12-06 14:50 | [b649169](https://github.com/Softdown-prog/Ch_blender/commit/b6491692604a262d84e8147dde05d38f1ff842c9) | feat: prepara previa propria do Alce Imperial em oito direcoes | consulta recente |
| 2026-12-06 14:50 | [2e09c49](https://github.com/Softdown-prog/Ch_blender/commit/2e09c49e87e29646b83d9e482c558581a0067b3c) | docs: registra final caprino validado e revisao futura dos herois | consulta recente |
| 2026-12-06 14:50 | [37e0705](https://github.com/Softdown-prog/Ch_blender/commit/37e0705a72b24d369d51fdc54b77f8239ee4d6c9) | feat: assa Bode Montanhes aprovado em 104 quadros auditados | consulta recente |
| 2026-12-06 14:50 | [96e8a91](https://github.com/Softdown-prog/Ch_blender/commit/96e8a9159812928331186bf080eb3e6e65d4c32c) | feat: prepara previa do Bode Montanhes Gigante com autoria propria · Proxima montaria autorizada pelo dono: caprino com chifres anelados, · barba, pupila horizontal e cascos fendidos, na escala do painter medido. · 27 testes puros de montarias passam; mantem fontes aceitas do cavalo. · Fluxo isolado renderiza apenas a previa; aceite visual ainda pendente. | consulta recente |
| 2026-12-06 14:50 | [ded9923](https://github.com/Softdown-prog/Ch_blender/commit/ded9923fbe09d5cabf0013f48f6dbdd7a46b6ed9) | feat: renderiza piloto equino completo apos aceite da previa · Aceite explicito do dono ligado ao fingerprint e aos PNGs revistos. · Final de 104 quadros a 64 amostras, com atlas, preflight e soquetes. · Fontes aceitas preservadas, 12 testes Python verdes. Admissao no jogo separada. | consulta recente |
| 2026-12-06 14:50 | [ecea26c](https://github.com/Softdown-prog/Ch_blender/commit/ecea26c6551b7f41aca2f241ed34b7c8a18678e1) | feat: renderiza piloto equino com oito vistas reais · Preflight de 104 poses e IK apos calibracao; previa de 16 amostras, · com receita propria, hashes e soquetes de sela. Sem bake final automatico. | consulta recente |
| 2026-12-06 15:00 | [64549e2](https://github.com/Softdown-prog/Ch_blender/commit/64549e2c0fb93160927929649c9263ce65750b3f) | feat: renderiza final do Alce Imperial apos aceite da previa | consulta recente |
| 2026-12-06 15:11 | [60b5077](https://github.com/Softdown-prog/Ch_blender/commit/60b5077ebc1c3d6153b5f2f1bd49996597eacda0) | feat: start bounded regional terrain migration candidate batches | consulta recente |
| 2026-12-06 17:37 | [a1f4e0a](https://github.com/Softdown-prog/Ch_blender/commit/a1f4e0a0749d65632c28595ecea5f1e312ec36ed) | feat(terrania): add procedural skeleton pirate model candidate | consulta recente |
| 2026-12-06 17:38 | [263c015](https://github.com/Softdown-prog/Ch_blender/commit/263c015235dd9d93f8e06c357da4874dd92b8c60) | fix(terrania): preserve reference sword handedness in all four views | consulta recente |
| 2026-12-06 17:38 | [06b8ffd](https://github.com/Softdown-prog/Ch_blender/commit/06b8ffdc93ee9fcf7add6d21c050d15a7902de10) | docs(terrania): document pirate four-view candidate and review gates | consulta recente |
| 2026-12-06 17:38 | [b0faa81](https://github.com/Softdown-prog/Ch_blender/commit/b0faa815245d8afcde3208dcf7e7b02ac8e05c5a) | feat(terrania): add canonical pirate recipe and calibrated pivot | consulta recente |
| 2026-12-06 20:11 | [f793ab2](https://github.com/Softdown-prog/Ch_blender/commit/f793ab2c8ee04db5a6d1cdb924084ad0ff0e5d2c) | docs: registra final aprovado do Alce e verificacao de transporte | consulta recente |
| 2026-12-06 20:29 | [5ec0299](https://github.com/Softdown-prog/Ch_blender/commit/5ec02996a9d3de32fb092dbaac41768a6fb111da) | docs: registra final aprovado do Alce e verificacao de transporte | consulta recente |
| 2026-12-06 21:16 | [f463f52](https://github.com/Softdown-prog/Ch_blender/commit/f463f52bdbbd34f1b06d1182dfd0bf636cdc57bd) | feat: export native ground-only chunks with provenance and border validation | consulta recente |
| 2026-12-06 22:04 | [e1284a3](https://github.com/Softdown-prog/Ch_blender/commit/e1284a3ae5e7a22d1e8dc963b57688e056a9becd) | Fix native terrain export and validate the eight-chunk pilot | consulta recente |
| 2026-12-06 22:45 | [647d367](https://github.com/Softdown-prog/Ch_blender/commit/647d36727ee839f57730a525ef374ff2cd404737) | docs(terrania): copia de referencia das receitas 3D do jogo (43 criaturas + moradores) · Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW | consulta recente |
| 2026-12-06 22:49 | [4a7b13a](https://github.com/Softdown-prog/Ch_blender/commit/4a7b13afdea3239240c7f74a6152c3d4c411b025) | Merge pull request #14 from Softdown-prog/feat/terrania-skeleton-pirate-recipe · feat(terrania): procedural skeleton pirate candidate | consulta recente |
| 2026-12-06 22:49 | [4032a1a](https://github.com/Softdown-prog/Ch_blender/commit/4032a1a7dfeaa694daff9c344aa4c28887ed4044) | Merge pull request #12 from Softdown-prog/feat/terrania-mounts-followup · Montarias 3D: dependências aprovadas e final do Alce Imperial | consulta recente |
| 2026-12-06 22:50 | [d820fc9](https://github.com/Softdown-prog/Ch_blender/commit/d820fc9adac83439581aa0652dd7dc4e47f2fab4) | Merge pull request #16 from Softdown-prog/claude/terrania-game-recipes · docs(terrania): cópia de referência das receitas 3D do jogo | consulta recente |
| 2026-12-06 22:51 | [7a6ebac](https://github.com/Softdown-prog/Ch_blender/commit/7a6ebac0fa9ce83d0dc7c5c83dfd1a41c3bd21cd) | Merge pull request #17 from Softdown-prog/test/native-ground-pilot-eight · Test/native ground pilot eight | consulta recente |
| 2026-12-06 23:28 | [c7f0a97](https://github.com/Softdown-prog/Ch_blender/commit/c7f0a97b835b63929ef21efc649d132d25069d85) | terrania: 33 moradores no CH Blender — invólucros, receitas, pedidos V2, lote sequencial e publicação da folha verificada em branch · Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW | consulta recente |
| 2026-12-06 23:29 | [40e3341](https://github.com/Softdown-prog/Ch_blender/commit/40e33414cb883085b0c56be1c7db74c3bb00dd9d) | feat(terrania): paleta viva opcional por material · Introduz perfis vivo-natural e vivo-fantasia com intensidade ajustável; gera candidatos separados, preserva estúdio e renders existentes. Testes do PR #18 concluídos com sucesso. | consulta recente |
| 2026-12-06 23:32 | [c0d79ae](https://github.com/Softdown-prog/Ch_blender/commit/c0d79ae67f4f2a99759dc8503f879a88c50bfb40) | terrania: kit com cajado/chapéu no quadro e Gorrak ajustado (piloto mostrou corte de 1 px no topo) · Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW | consulta recente |
| 2026-12-06 23:37 | [7925d17](https://github.com/Softdown-prog/Ch_blender/commit/7925d17259761c321528a41ffaf8dbce1d4077ef) | terrania: script de lote sequencial dos moradores e nota no BAKE.md · Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW | consulta recente |
| 2026-12-07 00:05 | [e1b9935](https://github.com/Softdown-prog/Ch_blender/commit/e1b9935008b1e88ec6ddb4928151b7ff305c8673) | fix(test): report missing artifact PNG as invalid source | consulta recente |
| 2026-12-07 00:05 | [6817694](https://github.com/Softdown-prog/Ch_blender/commit/681769497154cce99445783ed8815bc0ada46b85) | test(terrania): piloto de fidelidade 160/256/RGBA com métricas reais | consulta recente |
| 2026-12-07 00:40 | [934abb5](https://github.com/Softdown-prog/Ch_blender/commit/934abb5f54f449b1dbd2e5fd14b099fb0e71dbd0) | terrania: tira os 33 pedidos do PR (regenerar com write-jobs) e registra a rodada · Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com> · Claude-Session: https://claude.ai/code/session_018xWjVnpYfkzYhWLmKVn5DW | consulta recente |
| 2026-12-07 08:02 | [0a28521](https://github.com/Softdown-prog/Ch_blender/commit/0a285214f64d6e9b6dce521d05974f4f8d7975f3) | Merge pull request #19 from Softdown-prog/experiment/terrania-color-depth-pilot-20261207 · Terrania: piloto de fidelidade 160/256 cores vs RGBA em três sprites reais | consulta recente |
| 2026-12-07 08:02 | [0dc197e](https://github.com/Softdown-prog/Ch_blender/commit/0dc197e1f689c5ef19085a960a88a95634850f83) | Merge pull request #20 from Softdown-prog/claude/terrania-npc-bakes · terrania: 33 moradores no executor canônico V2 (lote verificado, 33 de 33) | consulta recente |
| 2026-12-12 00:54 | [499f103](https://github.com/Softdown-prog/Ch_blender/commit/499f1031f34482027db1c598c24830302a766dc1) | Export Terrania V2 walking review GIF with candidate sheet [skip ci] | consulta recente |

## 12. G2d · pesquisa de consistência gráfica e cliente 2D anterior ao Terranium

Repositório [Softdown-prog/G2d](https://github.com/Softdown-prog/G2d), indicado pelo desenvolvedor em 23/12/2026. A consulta retornou 29 revisões, de 24–25/08/2026 (Brasília), anteriores aos seis commits do Terranium já estudados. O projeto é um jogo de estratégia próprio, não uma versão do adaptador CH Blender.

- **24/08, 22h59:** [conceito inicial](https://github.com/Softdown-prog/G2d/commit/5df5b1b095d6de18f1e6ed2a48a90fdc5b6363a9), jogo de estratégia inicialmente de navegador, produção por timestamps e preferência por PNG.
- **24/08, 23h00:** [bíblia visual ce25a68](https://github.com/Softdown-prog/G2d/commit/ce25a6815694bf9a66754d71ca0880df2627f476). O diff de 173 linhas especifica câmera isométrica consistente, ângulo, inclinação, distância, escala relativa e sombra estáveis. A evolução de edifícios deveria manter base e posição, adicionando detalhes em vez de redesenhar identidades. O escopo inicial admitia unidades representadas por cartões PNG. **Decisão:** definir consistência visual antes de gerar assets em massa.
- **25/08, 01h59:** [40efeb8](https://github.com/Softdown-prog/G2d/commit/40efeb8dc84319c892df4ced156b940bc7a1b95c) troca um espaço gráfico provisório pelo PNG isométrico de Aurora, mantendo regiões clicáveis de edifícios. Outro commit ajusta a imagem sob os pontos interativos. **Decisão:** usar imagem de cidade separada da lógica do jogo.
- **25/08, 12h09–12h10:** [implementação nativa 1851bdf](https://github.com/Softdown-prog/G2d/commit/1851bdf15ec6d0829a456453697136bdc169af43) carrega o mesmo PNG em janela raylib redimensionável e ajusta a textura proporcionalmente. [Arquitetura 35053ff](https://github.com/Softdown-prog/G2d/commit/35053ff4a6c99474883854b8e2bedf628ef495a4) registra a troca do cliente principal React/Vite por Windows C++20/raylib, motivada pela intenção de cidade viva com barcos, trabalhadores, fumaça, água e animação local, controle de memória e desempenho. O protótipo React é mantido como referência e laboratório visual. Esta mudança é uma decisão registrada, não comprovação de que todas as animações planejadas tenham sido implementadas.

Este documento acrescenta um antecedente técnico verificável da preocupação com câmera, luz, escala e consistência entre imagens. Não pressupõe transferência de código do G2d a projetos posteriores; a trilha dessa transferência, se houver, depende dos respectivos arquivos e revisões.

### 29 revisões retornadas

| Data de Brasília | Commit | Mensagem registrada |
|---|---|---|
| 2026-08-24 22:49 | [4a78f84](https://github.com/Softdown-prog/G2d/commit/4a78f84333341d89401ea8c1603dc3e8d4944f80) | Add new file N with initial content |
| 2026-08-24 22:59 | [5df5b1b](https://github.com/Softdown-prog/G2d/commit/5df5b1b095d6de18f1e6ed2a48a90fdc5b6363a9) | docs: initialize G2d game concept |
| 2026-08-24 23:00 | [3e273e0](https://github.com/Softdown-prog/G2d/commit/3e273e0e46c9f091c7043ecf1ef0f96696011c36) | docs: add initial game design document |
| 2026-08-24 23:00 | [ce25a68](https://github.com/Softdown-prog/G2d/commit/ce25a6815694bf9a66754d71ca0880df2627f476) | docs: add initial visual art bible |
| 2026-08-24 23:00 | [313c21c](https://github.com/Softdown-prog/G2d/commit/313c21ca72f5b485ce1ac8d52c49222b7c84b7f0) | docs: add initial MVP roadmap |
| 2026-08-24 23:14 | [0ab4e72](https://github.com/Softdown-prog/G2d/commit/0ab4e72281057878f35a4d565c0e2c4ddbb1ab3c) | docs: define landing and game frontend architecture |
| 2026-08-25 00:10 | [9abe511](https://github.com/Softdown-prog/G2d/commit/9abe5116143418d465f48a008298456873c105e5) | chore: bootstrap G2d monorepo structure |
| 2026-08-25 00:13 | [8b434ea](https://github.com/Softdown-prog/G2d/commit/8b434ea6e23e54a8f82dc46fd52f3116fa4194d3) | feat(game): build first city interface shell |
| 2026-08-25 00:14 | [33ef62a](https://github.com/Softdown-prog/G2d/commit/33ef62a7a9f6ae5b77cf7e3036dfe630e7008567) | style(game): add responsive strategy game layout |
| 2026-08-25 00:28 | [51dde05](https://github.com/Softdown-prog/G2d/commit/51dde05c50286f0013185d5144853c4103993be3) | build(server): add static asset serving |
| 2026-08-25 00:28 | [042224d](https://github.com/Softdown-prog/G2d/commit/042224d0674b238c8a1114e7083141286c164e33) | build(game): set base path for unified deploy |
| 2026-08-25 00:28 | [8ec6d92](https://github.com/Softdown-prog/G2d/commit/8ec6d926b36a932d516012fc5f223b9ca3f38ee0) | fix(site): point CTA to deployed game route |
| 2026-08-25 00:28 | [979ce4e](https://github.com/Softdown-prog/G2d/commit/979ce4e13345e5c023490a2a4fa2631b32391ddc) | feat(server): serve landing and game from Fastify |
| 2026-08-25 00:28 | [28e607c](https://github.com/Softdown-prog/G2d/commit/28e607c26cf0a37f684e9ef7418eaec6d75a347b) | build: add unified Cloud Run container |
| 2026-08-25 01:17 | [8073367](https://github.com/Softdown-prog/G2d/commit/80733679e01bae56c0963e2ae9df19f37ee90827) | fix: declare Vite client asset imports |
| 2026-08-25 01:32 | [b830af6](https://github.com/Softdown-prog/G2d/commit/b830af6727a557601a1d8c1a4537fdf2ea559e13) | fix: avoid duplicate root static route |
| 2026-08-25 01:51 | [1ab0e3f](https://github.com/Softdown-prog/G2d/commit/1ab0e3f9ed45b466071bd39b3816fea85db0ba94) | Create city-base |
| 2026-08-25 01:52 | [a522802](https://github.com/Softdown-prog/G2d/commit/a5228023ff1dc242a72f28b42206394fbda5d0fd) | Add files via upload |
| 2026-08-25 01:56 | [a41a7d4](https://github.com/Softdown-prog/G2d/commit/a41a7d4ae019ed59725776dfc1909386da0b774c) | chore(assets): fix duplicated city base path |
| 2026-08-25 01:59 | [7050f76](https://github.com/Softdown-prog/G2d/commit/7050f76790087b0d89f0e33049c24149f1fc25da) | feat(server): serve shared game assets |
| 2026-08-25 01:59 | [b6f2fcd](https://github.com/Softdown-prog/G2d/commit/b6f2fcdbce8812ae2d537c8848265923854ca80c) | build: include shared assets in Cloud Run image |
| 2026-08-25 01:59 | [40efeb8](https://github.com/Softdown-prog/G2d/commit/40efeb8dc84319c892df4ced156b940bc7a1b95c) | feat(game): show Aurora city base PNG |
| 2026-08-25 02:00 | [b3c7acb](https://github.com/Softdown-prog/G2d/commit/b3c7acbe55a7ecaaf22f29f0bfa2273a2d00e50c) | style(game): fit Aurora PNG beneath building hotspots |
| 2026-08-25 12:09 | [65d4275](https://github.com/Softdown-prog/G2d/commit/65d427565cf39d0795a091b788787bfd78fcefce) | feat(client): add native Windows raylib client base |
| 2026-08-25 12:09 | [1851bdf](https://github.com/Softdown-prog/G2d/commit/1851bdf15ec6d0829a456453697136bdc169af43) | feat(client): render Aurora base in native window |
| 2026-08-25 12:09 | [a0c1b3e](https://github.com/Softdown-prog/G2d/commit/a0c1b3e790776857bb80405191eb1236e1aa450d) | docs(client): add Windows build instructions |
| 2026-08-25 12:09 | [75e64de](https://github.com/Softdown-prog/G2d/commit/75e64de1914926cbaaf9ea097ad19816aaf6e0ba) | chore: ignore native client build artifacts |
| 2026-08-25 12:10 | [35053ff](https://github.com/Softdown-prog/G2d/commit/35053ff4a6c99474883854b8e2bedf628ef495a4) | docs: adopt native Windows client architecture |
| 2026-08-25 12:15 | [43fefe5](https://github.com/Softdown-prog/G2d/commit/43fefe5c4a9a3c40542836f15bce7242651adb03) | refactor: isolate native Windows client and assets |

Quatro diffs centrais foram abertos diretamente: bíblia visual, exibição PNG, cliente nativo e arquitetura. Os demais itens são metadados do índice de commits. Não houve execução ou nova alteração no G2d.
