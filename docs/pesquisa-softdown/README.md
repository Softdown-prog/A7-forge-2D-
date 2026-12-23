# Como a Softdown desenvolveu as ferramentas de autoria para jogos

**Caderno de pesquisa · 22 de dezembro de 2026 · Softdown**

Como manter o mesmo personagem reconhecível quando mudam a câmera, a pose e o tamanho na tela? A pesquisa passou por três decisões que podem ser examinadas separadamente. O autor descreve partes e poses. O motor reproduz a receita em vistas comparáveis. A revisão verifica se o resultado funciona na escala do jogo.

## Primeiros registros e tentativa online

O [levantamento anterior a agosto](11-antes-de-agosto.md) começa em novembro de 2024 e inclui [51 revisões com links](12-revisoes-ate-julho.csv). A [pesquisa sobre Terranium Online](10-terranium-online.md) situa a tentativa de navegador entre o RPG nativo e City Horizon e distingue o que veio do chat do que está demonstrado no código.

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
