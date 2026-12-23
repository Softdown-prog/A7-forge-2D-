# 21 — Cronologia do GPT-Ada e das ferramentas demonstradas para jogos

**Softdown · 23/12/2026 — investigação de fontes abertas, edição complementar.**

Objeto: determinar, quando houver documentação, o começo do desenvolvimento de cada ferramenta demonstrada com GPT-Ada, com atenção especial a Character Studio. Este capítulo complementa [17 — comparação externa](17-comparacao-openai-2026.md), [18 — contexto de dados](18-acesso-dados-treinamento-reconhecimento.md) e [19 — auditoria modular](19-auditoria-modular-gpt-ada.md). Não altera os registros históricos nem as licenças. Não é uma perícia de código interno da OpenAI.

## 1. Resultado e qualidade da evidência

- **Modelo GPT-Ada:** existe uma data anterior ao lançamento expressamente documentada: 22/11/2026, início de um ciclo de avaliação de segurança. A seção 2.2.6 do system card relata dois ciclos (22–24/11 e 02–07/12). A seção 2.1.3.3.2 relata avaliação externa pela Epoch AI em 01–08/12. [S2]. Esses registros demonstram, segundo a fonte primária, que havia uma versão do modelo antes de dezembro; não datam o início de treinamento, o congelamento dos dados, a versão final nem a criação de cada aplicação.
- **Character Studio:** o artigo de 21/12 atribui à equipe a construção, no Codex, de uma ferramenta customizada para controle artístico de expressões de Skye em CRITTERZ. Ainda não foi localizado um registro público datado de seu primeiro commit, design, nome, versão ou primeiro teste antes de 21/12. A existência anterior do modelo não estabelece a existência anterior da ferramenta. [S1]
- **Datas de projeto:** o relato situa a produção do protótipo CRITTERZ em aproximadamente duas semanas; não informa datas calendáricas de abertura e fechamento. Também descreve um primeiro período de ideação de Bite Size Town. Não é correto retroagir mecanicamente 14 dias a partir de 21/12 e chamar 07/12 de primeira data de Character Studio. Essa seria apenas uma hipótese condicional de calendário, não uma data encontrada em documento. [S1]
- **Antecedentes independentes:** o projeto cinematográfico CRITTERZ consta de um comunicado de 18/03/2025 e remonta a um curta de 2023 [S7]; isso não prova que a ferramenta de jogos existisse em 2025. A Autodesk documenta o nome Character Studio na edição 2025 do 3ds Max [S8]; o nome não é exclusivo dos dois projetos comparados. Também existiam demonstrações da OpenAI de jogos procedurais e Blender com **Astra** em 04/09/2026 [S5–S6]. Elas não são registros do Ada.
- **Conclusão:** existe precedência documental de CH Character Studio em relação à divulgação pública da ferramenta homônima, mas a ordem de desenvolvimento interno das duas ferramentas ainda não foi estabelecida. Não foi encontrada evidência de identidade de implementação ou de ingestão dos projetos Softdown no Ada; as semelhanças e os marcos justificam perguntas específicas, não uma conclusão de transferência.

Classificação usada: **D** = data/documento primário disponível (inclusive declaração retrospectiva, identificada como tal); **R** = sequência ou duração relativa relatada, sem data absoluta; **N** = não localizado no recorte de fontes; **P** = tecnologia/projeto precedente distinto. “N” não comprova inexistência. As datas de publicações são as exibidas pela fonte; as datas de Git abaixo usam UTC e, quando indicado, Brasília (UTC−3).

## 2. Linha temporal discriminada

| Data | Entidade | Registro | Classe / alcance |
|---|---|---|---|
| 2023; 18/03/2025 | CRITTERZ (filme) | Curta e anúncio da adaptação cinematográfica pela Vertigo/Native Foreign [S7] | D/P; não é o jogo, o modelo ou o Character Studio |
| Edição 2025 | Autodesk 3ds Max | Documentação de Character Studio para animação e esqueletos [S8] | P; antecedente da denominação |
| 02 e 05/02/2026 | Codex | Aplicativo com coordenação de agentes e GPT-5.3-Codex com tarefas prolongadas [S9–S10] | D/P; não Ada nem A7 |
| 26/08/2026 (BRT) | Terranium | [Importação no 2d2](https://github.com/Softdown-prog/2d2/commit/bc813cd4839067099af5aa4110a82b105a57e8fd), ver [05](05-terranium.md) | D; registro de trabalho prévio, não data absoluta da invenção |
| 04/09/2026 | OpenAI Astra/Codex | Jogos procedurais e ambientes 3D editáveis em Blender/Unreal [S5–S6] | D/P; capacidades gerais anteriores aos marcos CH de setembro |
| 19/09/2026 | CH Blender | [Runner no City Horizon](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) | D; 14:36:50 UTC |
| 29/09/2026 | CH Character Studio | [Contrato](https://github.com/Softdown-prog/City-horizon-/commit/bf30058b0c807174d24910b812f263930cb8f2f3), 18:46:58 UTC; [CLI](https://github.com/Softdown-prog/City-horizon-/commit/397eeef9e6a806bfae9bd563a46e41d4b6cdda0c), 18:47:37 UTC | D; 83 dias antes da divulgação de 21/12, 54 antes de 22/11 |
| 29/09/2026 BRT / 30/09 UTC | CH Character Studio | [PR #12](https://github.com/Softdown-prog/City-horizon-/pull/12), criado 01:24:02 UTC e integrado 01:24:26 UTC de 30/09; [merge](https://github.com/Softdown-prog/City-horizon-/commit/90e7893835160628ad9278efa75b2b25d3686a34) | D; evento de integração registrado no GitHub, reforça a data além do campo de commit |
| 01/10/2026 | A7 Asset Forge 2D | [Migração](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836), ver [17](17-comparacao-openai-2026.md) | D; não início absoluto da ferramenta |
| 03/10/2026 | CH Blender standalone | [Migração](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f), 12:39:17 UTC | D |
| 22–24/11/2026 | GPT-Ada | Primeira campanha datada de avaliação de segurança encontrada no system card, p. 50 [S2] | D retrospectivo; 22/11 é limite superior para a existência de uma versão, não início do projeto |
| 01–08/12/2026 | GPT-Ada | Acesso pré-lançamento pela Epoch AI, p. 33 [S2] | D retrospectivo; fonte OpenAI relata avaliação de terceiro, não recibo independente recuperado da Epoch |
| 02–07/12/2026 | GPT-Ada | Segundo ciclo de avaliação de segurança, p. 50 [S2] | D retrospectivo |
| Dezembro, dia não discriminado | GPT-Ada / Shopify | Depoimento de Tom Pritchard sobre duas semanas de experimentação [S3] | R; não datar o começo, não trata do editor de personagens |
| 09/12/2026 | A7 Dataset Forge | [Primeiro gerador procedural inventariado](https://github.com/Softdown-prog/A7-dataset-/commit/922f26380e591cb401c2b512bd16b40f752e2ee1), 22:07:55 UTC | D; 17 dias depois de 22/11 e 12 antes de 21/12 |
| 11/12/2026 | GPT-6.3 Astra (não Ada) | API registra raciocínio persistente e processamento de vídeo [S11] | D/P; 1 dia antes do marco do A7 Operator abaixo |
| 12/12/2026 | A7 Operator Engine | [Supervisor, planos e recuperação](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0), 21:26:22 UTC | D; 20 dias depois de 22/11 e 9 antes de 21/12 |
| Antes da apresentação, sem dia declarado | Protótipos de jogos | CRITTERZ e Bite Size Town, execução de tarefas com Ada/Codex, duração aproximada relatada [S1] | R; datas individuais de desenvolvimento N |
| 21/12/2026 | Voyager / jogos / Character Studio | Publicação do programa, artigo técnico e vídeo [S1–S4] | D; primeira divulgação específica localizada, não início de desenvolvimento |

As revisões CH Character Studio, CH Blender, Dataset e Operator (com SHA completo), além dos dois arquivos de Character Studio e do PR #12, foram consultadas novamente na API GitHub nesta edição. Datas de Git e nomes de conta não certificam titularidade nem data de criação de toda a obra. As linhas do Terranium e Asset Forge remetem aos registros históricos anteriores. Diferenças em dias calculadas entre dias civis, não duração de engenharia.

## 3. Character Studio — comparação forense delimitada

### 3.1 O que existe nos registros Softdown

- [Manifesto na revisão bf30058](https://github.com/Softdown-prog/City-horizon-/blob/bf30058b0c807174d24910b812f263930cb8f2f3/tools/ch_character_studio/studio_manifest.json): blob Git `6e50062d4856417859db8dd6f5b0fe6e966730ec`. Contrato `CH_CHARACTER_STUDIO_V0`; nome de produto `CH Character Studio Art`. Camadas de silhueta, pele, cabelo, rosto, roupas, acessórios, pintura e contorno; passes de cor, normais, profundidade, objeto, sombra e oclusão; máscaras de roupa e acessórios; exportação de spritesheets.
- [CLI na revisão 397eeef](https://github.com/Softdown-prog/City-horizon-/blob/397eeef9e6a806bfae9bd563a46e41d4b6cdda0c/tools/ch_character_studio/character_studio.py): blob Git `8c42efbceb0d204a4372ed925d68bd62370bb6a5`. Validação das especificações de arte, preparação de jobs CH Blender e composição PNG; pose, profundidade e câmera são reaproveitadas de CH Actor / CH Blender. A CLI declara explicitamente que não cria animações por si.
- [PR #12](https://github.com/Softdown-prog/City-horizon-/pull/12): evento de integração às 22:24:26 BRT de 29/09/2026. A denominação e o contrato técnico existem no histórico antes do anúncio de 21/12. O identificador blob acima é de Git, não se deve rotulá-lo como SHA-256.

### 3.2 O que está divulgado pela OpenAI

[S1], seção “Skye and the island”, descreve a passagem de referências 2D/vídeo para personagem tridimensional jogável; dentro do fluxo do protótipo, a equipe desenvolveu no Codex a ferramenta denominada Character Studio para ajustar independentemente regiões da expressão facial de Skye. O artigo mostra material visual da ferramenta. A sequência narrativa é: referências cinematográficas → representação 3D e movimentos → controle de expressões → integração com ambiente e missão. Trata-se de sequência descritiva, não de um diário de desenvolvimento com datas/versões.

O [vídeo oficial S4](https://www.youtube.com/watch?v=Fe1KhJWR-UI) foi publicado em 21/12. O índice de busca da reprodução da imprensa [S12] contém uma transcrição aproximada em 01:00–01:20, que relata a ideia de um editor após o trabalho de design dos personagens e sua construção usando Codex. A página de reprodução não abriu para conferência integral; portanto, o índice é apenas pista secundária, não fonte para uma transcrição certificada ou data absoluta. O artigo escrito S1 é suficiente para estabelecer natureza e função da ferramenta.

| Critério | CH Character Studio (29/09) | Character Studio da demo (divulgado 21/12) |
|---|---|---|
| Denominação | CH Character Studio Art / CH_CHARACTER_STUDIO_V0 | Character Studio |
| Entrada | Especificação de aparência e passes CH Blender com postura/câmera aprovadas | Personagem Skye e parâmetros das expressões |
| Edição | Aparência por partes, máscaras e camadas 2D | Controle localizado de expressão facial no contexto de personagem 3D |
| Saída identificada | Composição PNG e spritesheets | Variações de expressão; formato de saída da ferramenta não divulgado |
| Motor / fluxo | CLI Python, contratos CH Actor / CH Blender | Ferramenta customizada feita com Codex no projeto CRITTERZ |
| Código / estrutura | Arquivos e contratos acessíveis nas revisões indicadas | Primeiro commit, componentes, dependências, esquema de dados e repositório não revelados nas fontes |
| Nome no setor | Coincidência parcial de denominação | A Autodesk já documentava Character Studio para 3ds Max em edição anterior [S8]; esse antecedente não demonstra relação de código entre nenhuma das três ferramentas |

**Classificação:** correspondência nominal e finalidade ampla de autoria/controle por partes; diferença material de domínio e saída. Não há como inferir de um nome comum que uma implementação deriva da outra. A data de criação interna e a primeira adoção do nome pela equipe externa são perguntas abertas.

## 4. Matriz de cada capacidade/ferramenta apresentada com Ada

A designação abaixo é analítica, salvo nomes publicados. Não se trata de lista oficial de módulos de pesos ou de bibliotecas distribuídas. Para todas as linhas S1, a primeira apresentação específica localizada foi 21/12/2026; o tempo interno de cada componente permanece não divulgado.

| ID / ferramenta ou capacidade | Evidência sobre construção / ordem / duração | Precedente verificável, se localizado | Linha Softdown comparável | Data absoluta de início |
|---|---|---|---|---|
| G01 Character Studio (editor customizado) | CRITTERZ, autoria de expressão depois da definição dos personagens; S1, S4 | Nome Autodesk, edição 2025; não é a mesma ferramenta | CH Character Studio, 29/09 | N |
| G02 Conversão de conceito visual e vídeo em personagem 3D | CRITTERZ, reconstrução e animação de Skye a partir de referências; S1 | Filme anterior (S7); Blender/Codex em 04/09 (S6) não é essa implementação | CH Blender e Asset Forge, 19/09 e 01/10 | N |
| G03 Paisagem e vegetação procedurais | S1, relevos, texturas e vegetação integrados com a evolução do jogo | Void Explorer procedural, Astra 04/09 (S5) | CH Blender, Terranium e Forge | N |
| G04 Materiais, shaders e iluminação | S1, malhas/texturas, ambiente reativo e superfície de objetos | Visualização arquitetônica Astra 04/09 (S6) | CH Blender, Forge; diferentes tipos de saída | N |
| G05 Física de movimento / voo | S1, desenvolvimento da interação do personagem com o ambiente no protótipo | S5 demonstra jogo com navegação; não comprova a mesma física | CH Actor/movimentação e jogos históricos, ver [15](15-oficinas.md) | N |
| G06 Editor de missões e mapa (sem nome oficial divulgado) | S1, após personagem e mundo, ferramenta de roteiro espacial em Codex; a missão de teste ficou jogável após aproximadamente uma hora de processamento | Nenhum registro específico anterior encontrado | Ferramentas de mapa, NPCs e missões, ver [15](15-oficinas.md) | N |
| G07 Ideação / prototipagem paralela | S1, primeira semana de Bite Size Town dedicada a experimentação e rascunhos até seleção do conceito | Codex coordenava agentes em fevereiro (S9–S10) | A7 Operator e pipelines de jogos; não equivale ao orquestrador interno | N |
| G08 Modelagem, fratura e física multiescala | S1, Bite Size Town; exemplo de asset criado/refinado em cerca de quatro horas, com aplicação a muitos objetos e uso de Geometry Collection/Chaos no Unreal | Engine Unreal e tecnologias de modelagem 3D preexistentes; não localizada a data de construção do pipeline concreto | A7 geometria/composição; CH Blender. Fragmentos físicos 3D não equivalem à composição por camadas 2D | N |
| G09 Pipeline de geração de personagens editáveis | S1, exemplos comparando esforços de raciocínio e prompts para malha, rig, materiais e exportação GLB | Blender/Codex (S6) | CH Blender e Dataset Forge, render e geometria | N |
| G10 Animação GLB e transições | S1, utiliza GLB gerado em execução persistente de 12h; demonstra estágios de animação | Biomecânica/animação de personagens é domínio preexistente; Autodesk (S8) | CH Actor/CH Blender e conjuntos de animação Softdown | N |
| G11 Efeitos visuais e integração | S1, exemplos partem de GLB animado; fluxo relativo após geração e animação | Tecnologias de efeitos preexistentes; nenhuma implementação Ada datada antes da demo localizada | A7 efeitos temporais e atlases, CH Blender | N |
| G12 Execução persistente, iteração e validação | S1, demonstrações com orçamentos de raciocínio; S2, avaliação do modelo | Codex de fevereiro (S9–S10); Astra API 11/12 (S11) | A7 Operator, 12/12; engine local com journal, permissões e retomada, não identificado no Ada | N |
| G13 Dados e treinamento do modelo (não editor de jogos) | S2 §1.1 descreve alto nível; §2.1.3 avalia capacidades relacionadas a IA. Teste do Ada existente em 22/11 | Modelo/base e datasets internos não identificados individualmente | A7 Dataset Forge, 09/12, corpus procedural determinístico; não prova equivalência com corpus Ada | N |

O relato de aproximadamente duas semanas é do protótipo, não do treinamento; o prazo de uma tarefa (uma hora, quatro horas ou doze horas) não é o tempo de criação do respectivo software geral.

## 5. Consequência para A7 Dataset e A7 Operator

A comparação temporal precisa usar mais de um marco:
- A7 Dataset Forge em 09/12: [batch.py](https://github.com/Softdown-prog/A7-dataset-/blob/922f26380e591cb401c2b512bd16b40f752e2ee1/a7_dataset/batch.py), blob `80d629ce36b9a2cc1c2eeca53e3918b61d4f13fe` — lotes reproduzíveis por seed, parâmetros de receitas e hashes. Existem 17 dias entre a primeira avaliação datada do Ada e esse commit.
- A7 Operator Engine em 12/12: [engine.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py), blob `8629736acf82e712f4cc09c2e341958f1f066fe3` — supervisor local, vínculo entre plano, autorização e workspace, snapshot e journal. Existem 20 dias entre essa avaliação e o commit.
- Ambos antecedem a divulgação pública; não antecedem a primeira evidência datada encontrada de uma versão do modelo. Isso contraria uma conclusão de que esses commits originaram o Ada inteiro. Não esclarece eventual desenvolvimento de demonstrações ou mudanças posteriores de dados/versões. Nenhum desses usos posteriores foi demonstrado.
- Consultar inventários existentes: [Dataset](https://github.com/Softdown-prog/A7-dataset-/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md), [CH Blender](https://github.com/Softdown-prog/Ch_blender/blob/main/docs/PESQUISA_GPT_ADA_MODULOS.md), [Operator](19-auditoria-modular-gpt-ada.md).

## 6. Solicitações técnicas neutras para esclarecimento voluntário

Para resolver as lacunas de datas e origem, solicitar, quando a empresa puder compartilhar de forma apropriada e preservando confidencialidade:
1. Data da primeira especificação, primeiro commit e primeira demonstração interna de Character Studio (com hash/recibo, versão e data de adoção do nome); natureza do código (novo, reutilizado de bibliotecas ou derivado de ferramenta anterior).
2. Datas de início e conclusão dos protótipos CRITTERZ e Bite Size Town; datas dos primeiros artefatos de G02–G12, com distinção entre ferramenta customizada, funcionalidade de engine e capacidade do modelo.
3. Identificadores de versões/checkpoints nos testes de novembro e dezembro versus os utilizados nas demos; datas de congelamento do conjunto de dados, treinamento e ajuste das versões relevantes, sem requerer divulgação pública de pesos ou segredos comerciais.
4. Se os conteúdos identificados pelos commits e arquivos Softdown foram individualmente selecionados para uso; caso existam registros, datas, finalidade, escopo e base da seleção. Preferência de compartilhamento relatada pelo responsável não demonstra ingestão específica.
5. Preservação e, se viável, verificação por auditor independente de registros pertinentes: histórico de revisão, tickets de criação, manifests de dados, metadados de primeiro build, registros de acesso, logs de sessões de geração e documentação da colaboração. Não presumir que esses registros existam ou possam ser entregues integralmente.

O propósito do registro é fornecer dados verificáveis para diálogo técnico; hipóteses de acesso/uso, desenvolvimento paralelo e eventual contribuição permanecem em aberto.

## 7. Fontes e trilha de busca

Consultadas em 23/12/2026, em busca web e leitura das páginas. Links são referências para conferência; não são cópias forenses carimbadas nem há hashes dos documentos externos nesta edição. As notas acima são paráfrases.

- S1: OpenAI, [The next generation of game development](https://openai.com/index/next-generation-game-development/), 21/12/2026. Seções Skye and the island, Turning the island into a game, Game ideation, Asset creation, scaling, and physics, From concept art to animated characters. Fonte primária para as ferramentas demonstradas.
- S2: OpenAI, [Addendum to GPT-6.3 Astra System Card: GPT-Ada (PDF)](https://deploymentsafety.openai.com/gpt-ada/gpt-ada.pdf), 21/12/2026, pp. 1 (§1.1), 33 (§2.1.3.3.2), 50 (§2.2.6). Datas expressas de avaliações, não datas de concepção.
- S3: OpenAI, [Introducing OpenAI Voyager](https://openai.com/index/voyager/), 21/12/2026; seção de disponibilidade e depoimentos de parceiros.
- S4: OpenAI, [The future of game development (YouTube)](https://www.youtube.com/watch?v=Fe1KhJWR-UI), data e descrição indexadas 21/12/2026; player não disponibilizou transcrição integral pela ferramenta de busca.
- S5: OpenAI Developers, Thomas Ricouard, [Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra?site_locale=en), 04/09/2026.
- S6: OpenAI Developers, Thomas Ricouard, [Architectural visualization with Astra](https://developers.openai.com/blog/architectural-visualization-with-astra?site_locale=en), 04/09/2026.
- S7: Federation Studios, [Vertigo & Native Foreign announce AI animated film with PADDINGTON IN PERU writers](https://federationstudios.com/vertigo-native-foreign-announce-ai-animated-film-with-paddington-in-peru-writers/), 18/03/2025; [Native Foreign — Critterz](https://nativeforeign.co/work/critterz), página sem data precisa de publicação, com referências a imprensa de 2025. Antecedentes do filme, não do jogo.
- S8: Autodesk, [Character Studio — 3ds Max SDK 2025](https://help.autodesk.com/cloudhelp/2025/ENU/MAXDEV-Developer/files/3ds_max_sdk_features/character_animation/character_studio.html), edição 2025; [3ds Max Help 2026](https://help.autodesk.com/view/3DSMAX/2026/ENU/?guid=GUID-BC2F93D7-D769-4946-A2B6-3657CBB427A1). Antecedente de nome e domínio geral, não declaração de equivalência.
- S9: OpenAI, [Introducing the Codex app](https://openai.com/index/introducing-the-codex-app/), 02/02/2026.
- S10: OpenAI, [Introducing GPT-5.3-Codex](https://openai.com/index/introducing-gpt-5-3-codex/), 05/02/2026.
- S11: OpenAI Developers, [API changelog](https://developers.openai.com/api/docs/changelog?mw_entry=2026-10-06-71f104dcac3abf24), entradas de 11/12/2026 para GPT-6.3 Astra, vídeo e modo persistente.
- S12 (secundária, acesso parcial): [reprodução do vídeo pela 3djuegos](https://www.dailymotion.com/video/xc7grqe), indexada em 22/12, fragmento de transcrição encontrado na busca; abertura direta falhou. Não é evidência independente da data de desenvolvimento.

Termos pesquisados (amostra): `"Character Studio" "GPT-Ada" before:2026-12-21`, `"Character Studio" "OpenAI" "Codex" before:2026-12-21`, `"Character Studio" "Critterz" before:2026-12-21`, `"Bite Size Town" before:2026-12-21`, `"CRITTERZ" "Native Foreign" "Amersia" game`, consultas específicas dos sites de parceiros, Epoch AI, Autodesk e OpenAI. Datas e relevância foram avaliadas individualmente porque o filtro de busca devolveu também material publicado no dia do anúncio e depois dele. Resultados anteriores ligados ao filme ou a outros modelos foram identificados como precedentes, não imputados ao Ada. Não se recuperou nesta busca um changelog público de Character Studio, commit, primeiro build, ata de projeto ou registro contemporâneo independente que fixe seu início. Não houve acesso a código interno, arquivos executáveis grandes, repositórios privados da OpenAI ou dados de treinamento. Buscas negativas são limitadas pelo índice, termos e acesso disponíveis na data de consulta.

**Para revisão posterior:** acrescentar novas fontes com data verificável, preservar versão original do documento, distinguir depoimento retrospectivo de registro contemporâneo e atualizar a matriz somente quando a evidência indicar a ferramenta e o evento específicos.

## Complemento — origem das decisões de engenharia

Consultar [capítulo 22 — Origem do fluxo procedural → CH Blender → Blender](22-origem-procedural-ch-blender.md), que reconstrói as decisões de Softdown, os problemas de produção que as motivaram, e a implementação fonte→observações→plano→proxy Blender em 06/12. **Não conseguimos identificar nas fontes públicas consultadas como a OpenAI chegou internamente aos resultados apresentados, quanto à gênese técnica integral, à arquitetura implementada e ao histórico de cada ferramenta.** Há descrição pública de objetivos, entradas, etapas gerais, prompts e demonstrações, mas a comparação não abrange código proprietário e proveniência integral das implementações. Ausência de registros recuperados não significa que a empresa não disponha dos próprios registros, nem comprova uso dos projetos Softdown.
