# Diário técnico da Softdown · sessões com Sol (Dot)

[Índice](README.md) · [Linha do tempo](linha-do-tempo.md) · [CH Blender](13-ch-blender.md) · [Asset Forge](14-asset-forge.md)

**Pesquisa e direção criativa: Softdown.** Registro retrospectivo das atividades técnicas realizadas com o Dot, a partir de mensagens contemporâneas recuperadas, arquivos e referências ao GitHub. Esta edição cobre principalmente 01–21/12/2026, a janela recuperada até agora. Horários e datas abaixo usam Brasília (UTC−3). As mensagens documentam o resultado relatado na ocasião; não houve nova execução dos experimentos nesta revisão. Preservamos a distinção entre proposta, teste técnico, revisão visual, integração na main e publicação. Conversas privadas, links de arquivos privados e credenciais ficam fora do repositório.

## 1. Validação de jogos e automação da infraestrutura

| Data | Atividade, tentativa e resultado |
|---|---|
| 01/12 | Auditoria de Terrania: a pasta de testes alcançava o limite de 200 arquivos diretos, enquanto o comando ainda descobria testes apenas na raiz. A análise separou a organização dos testes da jogabilidade. [Revisão](https://github.com/Softdown-prog/Terrania/commit/69934e1333426a6bc5d2663e5b2c492685f18a94). |
| 02/12 | CI com Playwright e publicação do site e API confirmados para [380dd99](https://github.com/Softdown-prog/Terrania/commit/380dd99ec69f10405303768f01daad460873a1e8). |
| 03/12 | Perfil opcional do Cavaleiro nível 100: sem alterar jogabilidade e sem acionar publicação da API; [a6f2dd3](https://github.com/Softdown-prog/Terrania/commit/a6f2dd35094e55993ff1f70e3f51ad9509aa3532). |
| 04/12 | Validação de montarias na caverna e na torre: espera do lado de fora; retorno vivo conserva fôlego; derrota conserva montaria e sela, mas renasce a pé. Seis testes unitários e seis de navegador relatados. [ADR e commit](https://github.com/Softdown-prog/Terrania/commit/477b005a3ffd3f711ed02dc36c28ed244f686b46). |
| 05/12 | Vídeo de 17 s, 30 fps, do Gigante de Gelo: revisão apontou volume, peso da caminhada e ataque legível. Proposto comparar o mesmo cenário em condições iguais para medir desempenho; a gravação por si não comprovava ganho de FPS. |
| 05/12 | Primeiro render isolado na VPS: PNG 480 × 480 em 29 s, pico de 498 MiB com limite de 1,5 GiB. Contêiner terminou depois do render, sem serviço gráfico permanente. |
| 05/12 | Automação da imagem do CH Blender: dez testes relatados antes do cadastro; troca por imagem validada, aguardando o render terminar. [Execução](https://github.com/Softdown-prog/Ch_blender/actions/runs/47556322480). |
| 05/12 | SoftVideo Engine homologado em contêiner separado; verificação de saúde e codificação curta passaram. A troca automática teve falha HTTP 502 na transferência. A versão testada foi preservada. [Execução de referência](https://github.com/Softdown-prog/SoftVideo-Engine/actions/runs/47555619489). |
| 05–06/12 | Revisão da passagem de três para quatro vistas reais. No lote do Sul, 15 de 17 monstros tinham resultado na leitura do momento. Orc Nômade: perfis distintos, mas perda de detalhe do rosto e ombreiras; limite de 350 mil bytes ainda era experimental. |
| 06/12 | Ipê-amarelo: execução [47687203247](https://github.com/Softdown-prog/Ch_blender/actions/runs/47687203247/job/146201311112) era no runner hospedado do GitHub, não na VPS. A investigação evitou atribuir a execução à infraestrutura errada. |
| 06–07/12 | Ícones 3D do inventário, regra PNG RGBA, moradores, montarias e QA isolado passaram por revisões distintas. [PR 176](https://github.com/Softdown-prog/Terrania/pull/176), [177](https://github.com/Softdown-prog/Terrania/pull/177), [178](https://github.com/Softdown-prog/Terrania/pull/178) e [169](https://github.com/Softdown-prog/Terrania/pull/169). |
| 07/12 | Lan House Simulator separado do Asset Forge, com 1.927 commits históricos preservados segundo o relatório da sessão. Sete checks do [PR 1](https://github.com/Softdown-prog/Lan-House-Simulator/pull/1) passaram. A API antiga ainda devolvia 500; por isso a separação de código não foi confundida com migração da produção. |
| 07/12 | Alternativa PostgreSQL para contas e progresso do Lan House: 40 testes de backend locais relatados e depois seis testes isolados com PostgreSQL real. [PR 2](https://github.com/Softdown-prog/Lan-House-Simulator/pull/2). |
| 07/12 | Primeiro render do pirata do Asset Forge na VPS: 86 s, 8 quadros em cada uma das quatro direções, usando Python em Docker. O PNG ficou salvo, mas a transferência falhou com 502. Não era necessário refazer o render para recuperar a saída. |
| 08/12 | Pesquisa de armazenamento de gravações: transferência de teste de mídia ao armazenamento privado e verificação de retorno. Sem automatizar a promoção de vídeos inválidos. |
| 09/12 | QA Terrania: primeiro contêiner abriu o jogo e gravou 10 min 20 s, mas ficou travado na seleção do herói; encerrou sem processos remanescentes. |
| 09/12 | Segundo QA: selecionou Cavaleiro, gravou 1 min 20 s; três cliques no mapa expiraram. Pico 407 MiB. Não houve deslocamento, mas gravação e encerramento funcionaram. |
| 10/12 | Terceiro QA: controles por teclado e sem gravação, mais de seis minutos de caminhada, 384 casas de deslocamento acumulado, 383 MiB de pico. Como duas variáveis foram modificadas, o teste não isolou a gravação como causa. |
| 12/12 | Experimento Phaser 3 versus 4.3 separado da produção: caminhada e Cripta em ambos; desktop cerca de 4 s nas duas versões, Android emulado 7,4 s versus 10,4 s; JavaScript comprimido 831 versus 925 KiB (orçamento 850 KiB). Mantido Phaser 3. WebGL por software não representa medição em celular real. |
| 12/12 | Piloto de processamento independente: cliente solicitou prévia, desconectou e outro cliente recuperou o PNG pelo mesmo ID com hash confirmado; reenvio do ID não repetiu o render. Piloto local, não chamada externa à VPS. |

## 2. Asset Forge, Dataset Forge e Drawing Lab: revisão artística

| Data | Estudo ou entrega | Decisão técnica |
|---|---|---|
| 11/12 | Mago: estudo frontal com geometria montada em camadas no Flask. | Mão e cajado precisavam manter encaixe. Não copiar os pixels da referência. |
| 11/12 | Mago V03: 32 quadros (8 por direção), produzidos pelo motor novo, sem recorte manual. | Mesma pega do cajado no ciclo; observar a oclusão do cajado no perfil oeste. |
| 11/12 | Exportador de spritesheet do Dataset Forge. | PNG RGBA em quatro direções, 49 testes do motor relatados. [Commit 84037ee](https://github.com/Softdown-prog/A7-dataset-/commit/84037eeecf208df02811ce334594cbbbee4a94eb). |
| 11/12 | Revisão da caminhada de costas. | Encurtar túnica e capa para revelar botas; luz separa dobras; pé de apoio permanece firme; preservar identidade e ritmo. GIF antes/depois e JSON editável entregues. |
| 11/12 | Repouso do Mago. | 2 quadros por direção, respiração discreta, pé sem deslizar. GIF e prancha transparente. |
| 11/12 | Projétil roxo. | 8 quadros transparentes, núcleo magenta e rastro violeta. Avaliar de perto e em escala de jogo, separado da animação do personagem. |
| 11/12 | Lançamento de magia do Mago. | 8 quadros por direção; recuo do cajado, energia e disparo no quarto quadro. JSON de origem do projétil por direção. Prévia independente do Terrania. |
| 11/12 | Golem Mineiro: protótipo procedural no Flask. | Lanterna, ombro de barril e picareta legíveis; metal inicialmente plano. A receita de geometria, não pixels copiados, produz a imagem. |
| 11/12 | Golem: quatro vistas de repouso, revisões V2 a V4. | Perfis independentes; ferrugem, madeira, luz âmbar, cobertura do quadril pelas chapas e relevo do peito/botas. PNG e receitas editáveis. |
| 12/12 | Golem no Drawing Lab: cena com gradientes. | Produção de faces laterais e profundidade pela geometria do worker. Prévia de três quartos, distinta de sprite em quatro direções. |
| 12/12 | Golem caminhando no Drawing Lab. | 16 quadros em 1,2 s; tronco desce na pisada e picareta acompanha mão. Revisão em quatro vistas, apoio alternado, sombra do pé e transferência de peso. |
| 12/12 | Golem no Studio 2D: cena vazia, render Skia pelo Flask. | Estudo separado do Drawing Lab; melhor luz de lanterna e desgaste das chapas. Acabamento ainda não integrado à animação. |
| 12/12 | Cajado com meia-lua vazada e cristal suspenso. | A descrição que o modelo ainda não conseguiu interpretar foi convertida em receita procedural editável e PNG. 18 combinações previstas passaram no renderizador; [commit](https://github.com/Softdown-prog/A7-dataset-/commit/7f5dce38ed6103b4e32d92e4077c17771ad8c3e8). |
| 13/12 | Guardião de Madeira: primeiro ciclo no Drawing Lab. | 12 quadros na vista de três quartos, peso alternado, raízes levantando e braços contrabalançando. Textura de casca preservada. |
| 13/12 | Guardião de Madeira no CH Blender. | Modelo construído com a prancha como referência; 12 quadros em cada direção, perfis separados. Prévia, sem integrar automaticamente. |

## 3. CH Blender e Terrania: estudos de locomoção em escala de jogo

| Data | Asset ou estudo | Resultado e condição na ocasião |
|---|---|---|
| 12/12 | Rato das Dunas | 32 quadros, quatro direções, 68 s de render e PNG de 69 KiB; GIF de seis quadros apenas da caminhada. |
| 12/12 | Víbora-de-Chifre | Primeiro candidato: frente baixa, chifres e pescoço ocultos. Revisão abriu a curva do pescoço antes da integração: [f4aa5b3](https://github.com/Softdown-prog/Terrania/commit/f4aa5b321487ed8c29ea5981e46a6c09da334cda), 3.346 testes locais e build relatados. |
| 12/12 | Pirata Esqueleto | Luz extra somente nas costas; oito quadros da vista traseira alterados no repouso, demais vistas preservadas. GIF e prancha 48 × 48 com oito quadros por direção. Redução visual de 15%, 71→61 px na frente, sem achatar. Prévia, não publicação. |
| 12/12 | Besouro da Areia | GIF nas quatro direções e comparação em escala de jogo; candidato 19% maior ao lado do Cavaleiro. |
| 12/12 | Brotinho de Cacto | Integração visual sem alterar ataque. [75bd28d](https://github.com/Softdown-prog/Terrania/commit/75bd28d6d7fb878b40576a7cb9de2b5cb6fdbe24), 3.354 testes e build relatados. |
| 12/12 | Escorpião das Dunas | Oito patas em apoio alternado e movimento do ferrão; comparação prévia com Cavaleiro e sprite anterior. |
| 12/12 | Abutre Carniceiro | Repouso, decolagem, duas batidas de asa e retorno ao galho; quatro direções sem espelhamento. [a0dcd09](https://github.com/Softdown-prog/Terrania/commit/a0dcd09a5b21722dc57d94709741abedca8ec8a3); 3.362 testes e navegador desktop/Android emulado relatados. |
| 13/12 | Verme da Areia Carniceiro | 12 quadros/vista; ondulação dos anéis da carapaça. [10faeef](https://github.com/Softdown-prog/Terrania/commit/10faeef21dc602739c255a07778e2d02002ac89c); 3.366 testes relatados, combate/escavação/saque preservados. |
| 13/12 | Troll de Barro Seco | Alteração apenas visual; [3cafed2](https://github.com/Softdown-prog/Terrania/commit/3cafed2a448ae5a68c4d1ca944ca64d182986c46), 3.374 testes relatados; regeneração, arremesso e saque preservados. |
| 13/12 | Diabrete de Miragem | 16 quadros/vista: cauda acompanha flutuação; faíscas sobem. Avaliação em escala de jogo separada da publicação. |
| 13/12 | Escaravelho Solar e Orc Nômade | Orc: passada e balanço do porrete, 12 quadros/vista; ambos relatados publicados com a arte aprovada. |
| 14–15/12 | Elfo Patrulheiro do Oásis | 12 quadros/vista, leste e oeste independentes; [6f4938e](https://github.com/Softdown-prog/Terrania/commit/6f4938ea32bd351c59dd020ea3d6220163e7e4c0). Sprite inicialmente retornou 404 no site apesar de estar na main. [Publicação #285](https://github.com/Softdown-prog/Terrania/actions/runs/49451839470) resolveu a diferença. |
| 15/12 | Serpente da Tempestade | Silhueta mais alongada, cristais azuis e roxos, ondulação em 12 quadros por direção, ataque elétrico preservado. Publicação relatada depois da prévia. |
| 15/12 | Polvo Abissal | Apoio alternado dos braços, quatro direções; GIF e comparação com Cavaleiro como prévia de locomoção. |
| 15/12 | Tritão Caçador das Marés | 12 quadros/vista, cauda ondula, tridente na mesma mão. [6b486d4](https://github.com/Softdown-prog/Terrania/commit/6b486d46b93be577e0ec5b1577f2a9f1c307cdb1), 3.407 testes relatados, efeito elétrico preservado. |
| 15/12 | Leão do Fogo | [4aa8ef2](https://github.com/Softdown-prog/Terrania/commit/4aa8ef241791686b582c9bf80e1daf8d0d2737f5); 3.409 testes locais e 18 de navegador relatados; doma/ataque/Crina Ardente preservados. |
| 15–16/12 | Lagarto das Areias | GIF com Cavaleiro em oito direções, encaixe da sela e movimento da cauda revisados. Checagem interrompida por login expirado; publicação posteriormente confirmada no jogo. |
| 16/12 | Urso das Cavernas | Prévia corrigida nas oito direções; revisão do encaixe do Cavaleiro; render final sequencial de 104 quadros. Seis contêineres já encerrados foram removidos sem apagar os resultados. [Receita, relatório e integração](13-ch-blender.md). |
| 16/12 | Moradores e Mira | Prévia nova mexia na iluminação sem melhorar leitura do pergaminho/aceno; a existente foi mantida. O autor pediu refazer do zero, não retocar a velha, comparando escala com Cavaleiro e caminhada nova. Fila uma por vez, avaliação antes da integração. |
| 21/12 | Experimento independente com operador e Blender | Um personagem original explorador de farol foi gerado com 4 direções × 4 poses, identidade e posição da bolsa preservadas. Mais simples que o padrão do Terrania e formato 16 quadros incompatível com V2 de 32; não promovido. |

## 4. Aprendizado, avaliação e limitações reais

- **08–09/12:** integração de replay e retenção no [A7 a080d16](https://github.com/Softdown-prog/A7-forge-2D-/commit/a080d163da2dec0d6807d5ea03acbabeeedc18b4); treinador [V2.5](https://github.com/Softdown-prog/A7-forge-2D-/commit/f8c2878b4debc1fbd851d7705ffc7505811f5254) separa famílias; não admitir candidatos automaticamente.
- **09/12:** inventário relatado de 207 imagens; exclusões por tamanho, formatos, duplicatas de pixels/descritores e falta de descritor. Apenas 34 válidas para o piloto (28 treino, 6 validação), sem teste separado. A conclusão foi melhorar dados, não contar toda imagem como amostra independente.
- **09/12:** painel teve erro de sessão e HTTP 409/502. Falha de admissão de comando não comprova que o treinador chegou a executar. Optou-se por separar contêiner de treino e interface de acompanhamento.
- **10/12:** outro lote de 46 arquivos representava somente duas identidades, herói e Ferrúria. Proposta de enriquecer silhuetas independentes, humanoides, quadrúpedes e criaturas diferentes, mantendo câmera e recorte comparáveis.
- **16–17/12:** separação entre lote multilíngue de geração, readiness, treino e promoção. O Dataset Forge e Drawing Lab foram relatados acessíveis na hospedagem; o chat chegou à [main do Dataset Forge](https://github.com/Softdown-prog/A7-dataset-/commit/ea1eba9af3de2e62cb556b7ef253f5a9a95956ea), publicação era etapa distinta.
- **18/12:** teste controlado de retomada com modelo de cerca de 2 milhões de parâmetros: pesos finais idênticos após pausa/reabertura no piloto. Exportação de pesos do passo 1.525, 19,3 MB contra 59,8 MB do checkpoint completo; rodada distinta chegou a 6.850 passos no Colab. São resultados de persistência, não demonstração de aprendizado. Estado do otimizador necessário para continuação exata.
- **18–21/12:** reavaliação do currículo e inferência com exemplos inéditos. Os pilotos de português mostraram perda menor sem respostas coerentes: checkpoint 100, 0 de 12 continuações inéditas com sentido, perda 3,01→2,97. O bloco foi encerrado sem promover pesos. A causa específica da falha não foi estabelecida. Versões experimentais de parâmetros e conjuntos diferentes não devem ser misturadas como se fossem um único treino.

## 5. Resultados em mídias

O processo não terminou nas receitas: foram entregues GIFs, PNGs, pranchas de comparação e vídeos editados. As mídias privadas permanecem nos arquivos originais e não são republicadas neste documento.

| Data | Mídia relatada e finalidade |
|---|---|
| 05/12 | Gravação de 17 s do Gigante de Gelo no jogo, analisada quanto à legibilidade do ataque e peso da passada. |
| 09–10/12 | Vídeos de QA do Terrania, inclusive os que falharam em mostrar deslocamento; úteis como diagnóstico, não como demonstração bem-sucedida. |
| 11–12/12 | Conjuntos de Mago V03, projétil e lançamento do cajado: GIF, PNG RGBA e receitas; Golem Mineiro, repouso, caminhada e protótipo separado do Studio. |
| 12/12 | **Do protótipo ao jogo**: vídeo vertical de 38 s, trilha original, texto português; edição com mídias do Golem no Estúdio 2D, do pirata no CH Blender, do Terrania e Motion Lab. Montagem final exportada pelo próprio SoftVideo e entregue à Softdown, sem publicação externa pelo assistente. |
| 12–16/12 | Pranchas e GIFs de monstros e montarias listados na seção 3; comparações em 1×, vistas independentes, devolução de candidatos para revisão e integração após testes. |
| 20–21/12 | Demonstrações verticais da Softload: capturas reais de editor, templates e exportação XML. Durações relatadas de 26, 24 e 27 s em cortes distintos. XML exportado inspecionado com Bootstrap 5.3.3. Embora o produto não seja jogo, os vídeos documentam o uso do SoftVideo e da renderização/captura no fluxo de produção. |

## Escopo e continuidade

A experiência de criar ativos gráficos exigiu revisar proporção, perspectiva, iluminação, silhueta, máscara, encaixe de equipamento, apoio dos pés, fases da caminhada, formato de exportação e desempenho no jogo. As falhas de infraestrutura foram preservadas como problemas distintos da qualidade artística e do treinamento. Este capítulo registra o trabalho técnico recuperado das sessões com o Dot, não uma transcrição integral de todas as conversas. Os commits e arquivos dos demais capítulos complementam o histórico; resultados relatados no chat que não têm link público devem ser identificados como tais, em vez de inventar evidência ou divulgar arquivos privados.

## Complemento · domingo, 20/12/2026: persistência e avaliação do modelo A7

O autor relatou ter dedicado o domingo das 06h às 22h às tentativas de treino. Essa duração é um relato do esforço, não uma medição contínua de uso do computador ou energia. Os horários verificáveis abaixo foram recuperados de mensagens técnicas contemporâneas, convertidas para Brasília. O trabalho prosseguiu com checagens na madrugada de 21/12.

| Horário | Registro técnico |
|---|---|
| 08h27 | Corpus de português brasileiro preparado: 1.191 frases, 318 blocos de prosa e 20 diálogos; avaliação com 18 questões separada. Pacote com fontes e licenças. |
| 08h49 | Fila adaptada no Debian: checkpoint 25, retomada em outro processo, passo 50 e parada para revisão. Resultado da prova: 0/18. |
| 10h29 | Rodada de 193 passos e 480 exemplos: melhora na previsão de prosa e português contemporâneo, porém 0/40 continuações inéditas com sentido; uma resposta foi apenas ponto final. |
| 13h31 | Rodada de 828 passos interrompida; último checkpoint observado no passo 125, mas o ambiente retornou sem o arquivo. Não presumir resultado nem treinar novamente sem recuperação. |
| 15h09 | Outra rodada interrompida: checkpoint 728 recuperado e reaberto. Avaliação sem novo treino: 0/12 trechos inéditos coerentes; repetições. |
| 16h03 | Notebook Colab CPU preparado com corpus, prova separada e persistência no Drive; dados e leitura pelo modelo conferidos, treino ainda não iniciado no Colab. |
| 17h20–17h31 | Sessão CPU conectada e execução iniciada; persistência ainda dependia da autorização do Google Drive. |
| 18h57–19h01 | Nova sessão Colab e solicitação de acesso ao Drive. Checkpoint 1 salvo e reaberto com pesos e estado do treino; continuação limitada ao passo 25. |
| 19h35 | Passo 25 terminou no limite configurado; checkpoint de aproximadamente 596 MB reabriu. Perda da prova 6,45→3,34; 0/12 continuações com sentido. |
| 20h40 | Passo 50 salvo e reaberto. Perda 3,34→3,15; 0/12. |
| 21h06 | Passo 75 salvo e reaberto. Perda 3,15→3,01; 0/12. |
| 21h12 | Controle em cópia do checkpoint 75: 20 passos repetindo um parágrafo. O modelo completou a frase de treino “O quintal cheirava a terra molhada.” Checkpoint anterior intocado. A comparação separa capacidade de memorizar um texto da generalização para material inédito. |
| 22h53 | Reconexão do Colab pediu novamente autorização para persistência. Nenhum treino confirmado iniciado nesse momento. |
| 23h17 | Passo 100 salvo sem sobrescrever 75. Perda 3,01→2,97; 0/12. No primeiro relatório, reabertura do checkpoint 100 ainda não confirmada. |
| 21/12, 00h03 | Checkpoint 100 reaberto. Diagnóstico sem treino: 35/144 posições corretas com entrada guiada (texto correto a cada passo), contra 20/144 em geração livre. Divergência geralmente até o segundo byte e saídas repetitivas. O teste não isolou a causa entre quantidade de treino, configuração ou arquitetura. |

O registro preserva separadamente interrupções de ambiente, salvamentos, os testes de controle que funcionaram e a ausência de generalização. A queda da perda e a reprodução de uma frase conhecida não constituem prova de aprendizado conversacional. Nenhum peso foi promovido por esses ensaios. Os resultados não fundamentam uma atribuição de causa externa; a falha de generalização permaneceu sem diagnóstico definitivo. Os dados de acesso e os links privados dos checkpoints foram omitidos.
