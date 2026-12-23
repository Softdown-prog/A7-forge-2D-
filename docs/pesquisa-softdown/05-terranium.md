# Terranium, o RPG de agosto

[Índice](README.md) · [Sessões de pesquisa](06-sessoes.md) · [Animações](07-animacoes.md) · [Histórico por arquivo](09-historico-2d2.csv)

O repositório antigo chama-se [2d2](https://github.com/Softdown-prog/2d2/tree/a2ad28e6acec3e905d36a331c7b7a47dde54464c) e o [README](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/README.md) usa o título **worldgame**. A identificação por nome está no próprio GitHub. Em 29/10/2026, o [plano de migração de Terrania](https://github.com/Softdown-prog/Terrania/blob/7aedc099cb1debadb0d730bf8b1c0998bfa80924/docs/MIGRACAO_TERRANIUM.md) identifica expressamente o Terranium original como Softdown-prog/2d2. As conversas de agosto também usam a variante Terraniam. Buscar apenas pelo título do README esconde essa conexão.

## Todas as revisões alcançáveis pela main consultada

Horários de autoria em Brasília, agosto de 2026. Cada linha compara a árvore completa com a do único pai. A primeira parte de uma árvore vazia. As seis respostas recursivas do GitHub vieram sem truncamento.

| Data e hora | Commit | Adições | Alterações | Remoções | Arquivos presentes | PNGs presentes |
|---|---|---:|---:|---:|---:|---:|
| 26/08 22:06 | [658a4ca](https://github.com/Softdown-prog/2d2/commit/658a4ca211de13197039ec28b0b13394158d0251) | 1 | 0 | 0 | 1 | 0 |
| 26/08 22:33 | [bc813cd](https://github.com/Softdown-prog/2d2/commit/bc813cd4839067099af5aa4110a82b105a57e8fd) | 325 | 0 | 0 | 326 | 180 |
| 28/08 18:31 | [098ab91](https://github.com/Softdown-prog/2d2/commit/098ab91a53ee551137ce9e7dedca5463ff93fcb7) | 168 | 20 | 0 | 494 | 257 |
| 29/08 22:10 | [eb7db5d](https://github.com/Softdown-prog/2d2/commit/eb7db5d9d12d3a2757fd03c8abb479f73797e1ab) | 531 | 145 | 0 | 1025 | 535 |
| 30/08 10:41 | [bcfffb8](https://github.com/Softdown-prog/2d2/commit/bcfffb84c87e4bb270f7f7482754763e22f35403) | 0 | 1 | 0 | 1025 | 535 |
| 30/08 19:50 | [a2ad28e](https://github.com/Softdown-prog/2d2/commit/a2ad28e6acec3e905d36a331c7b7a47dde54464c) | 0 | 1 | 0 | 1025 | 535 |

O [histórico em CSV](09-historico-2d2.csv) contém 1192 mudanças por caminho. Cada linha traz revisão, horário, operação, caminho, identificadores antes e depois e tamanho final em bytes. Renomeações contam como remoção e adição. O tamanho é o do arquivo, sem relação direta com uso de memória ou esforço humano.

## O que cresceu entre as entregas

- **26/08.** [658a4ca](https://github.com/Softdown-prog/2d2/commit/658a4ca211de13197039ec28b0b13394158d0251) cria o arquivo inicial. Vinte e sete minutos depois, [bc813cd](https://github.com/Softdown-prog/2d2/commit/bc813cd4839067099af5aa4110a82b105a57e8fd) já contém 96 PNGs nos diretórios de caminhada e montaria. É uma importação de trabalho prévio. O intervalo entre commits não mede o tempo de criação da arte.
- **28/08.** [098ab91](https://github.com/Softdown-prog/2d2/commit/098ab91a53ee551137ce9e7dedca5463ff93fcb7) amplia o mundo e os assets. A contagem nesses diretórios permanece em 96, embora os manifestos do herói tenham mudado. Comparar apenas quantidades ocultaria revisões de configuração.
- **29/08.** [eb7db5d](https://github.com/Softdown-prog/2d2/commit/eb7db5d9d12d3a2757fd03c8abb479f73797e1ab) eleva o total desses PNGs a 136. O conjunto inclui Ferrúria. A caminhada norte do herói passa a declarar seis quadros. [Análise por direção](07-animacoes.md).
- **30/08.** [bcfffb8](https://github.com/Softdown-prog/2d2/commit/bcfffb84c87e4bb270f7f7482754763e22f35403) corrige a descrição da perspectiva e [a2ad28e](https://github.com/Softdown-prog/2d2/commit/a2ad28e6acec3e905d36a331c7b7a47dde54464c) atualiza a apresentação do projeto. Os registros de conversa continuam depois do último commit da linha consultada.

## Do motor ao personagem

O [jogo](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/src/game/Game.cpp) escolhe o estado a pé ou montado, busca os arquivos por direção e admite direções ausentes. Para uma diagonal nordeste há opções norte e leste. O [leitor](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/src/engine/animation/Animation.cpp) exige taxa positiva e uma sequência não vazia. O [animador](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/src/engine/animation/Animator.cpp) acumula o tempo, avança os quadros e reinicia o ciclo quando configurado.

Isso separa três causas possíveis de uma passada estranha. A seleção pode cair em outra direção, o manifesto pode omitir desenhos e a arte pode deslocar o pé dentro da célula. Para identificar qual delas afetou uma sessão específica seria necessário recuperar a versão executada e sua gravação.

O [mapa do projeto](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/README.md) também registra streaming de regiões, física a passo fixo, efeitos, regras de RPG, Lua e editor de mapas. O estado descrito ainda deixava combate, interface e rede completos em aberto.
