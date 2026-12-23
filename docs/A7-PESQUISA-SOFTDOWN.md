# A7 Forge 2D — pesquisa aplicada à criação de assets para jogos

**Responsável pelo projeto: Softdown** · Registro de 22 de dezembro de 2026

## Pergunta de pesquisa

Como transformar um pedido em linguagem natural em um personagem de jogo que possa ser revisado sem redesenhar cada versão?

No caso do Terrania, a ideia é descrever o personagem em uma receita JSON, traduzir essa receita por meio de um adaptador e usar o Blender para renderizar as vistas. O operador deve preparar o pedido e conferir o resultado. Separar a receita da renderização permite investigar quais mudanças preservam a identidade visual.

## Marcos documentados em dezembro de 2026

- **06/12** · [Proposta de arquitetura do Procedural Lab](https://github.com/Softdown-prog/A7-forge-2D-/commit/736b07794685ca99dd1b6f81fea51bd99d0c2594). A auditoria registra o desenho inicial do laboratório.
- **06/12** · [Catálogo de receitas](https://github.com/Softdown-prog/A7-forge-2D-/commit/d2a3a48a32d7321eb92cb498ddcd9da3204579b1). O worker anuncia aos agentes a possibilidade de consultar o catálogo.
- **07/12** · [Comparação de silhuetas](https://github.com/Softdown-prog/A7-forge-2D-/commit/8e2702d7cc6c2fc45af9871734b744c7421c8656). O histórico registra o ajuste de receitas estáticas com comparação de contornos.
- **10/12** · [Composição orgânica](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c86111e6105311177656b7c1eea856675e7b5f6). A receita combina geometria e superfície com uma silhueta de referência.
- **12/12** · [Operador e estúdio gráfico](https://github.com/Softdown-prog/A7-forge-2D-/commit/871b907bf95387550efb633d0a805b4819ba3aea). O projeto passa a encaminhar operações pelo estúdio gráfico.
- **15/12** · [Piloto em CPU](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8). O operador A7 propõe e revisa personagens não jogáveis do CH Blender.
- **15/12** · [Integração do piloto](https://github.com/Softdown-prog/A7-forge-2D-/commit/6d2dff7c7e056658b57a5ca34cf1951bcb87bebf). O PR #229 registra a preparação de pedidos de NPC e a conferência dos resultados do CH Blender.

## Exemplo de avaliação proposta

Pedir uma pirata em quatro direções e depois alterar somente o chapéu. Guardar os dois pedidos, a diferença entre as receitas e as imagens de cada direção. Comparar proporções, roupa e posição dos pés entre versões para identificar alterações indesejadas.

## Alcance do registro

As datas e descrições resumem o histórico de commits e merges. O exemplo acima é um teste proposto. A comprovação do fluxo completo exige uma execução reproduzível com entradas e saídas arquivadas.
