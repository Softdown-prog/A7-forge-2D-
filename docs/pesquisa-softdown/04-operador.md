# O que cabe ao operador?

[Voltar ao caderno](README.md)

O pedido de setembro imaginava um agente que pudesse revisar o próprio desenho. Em dezembro, partes desse objetivo aparecem em módulos com responsabilidades diferentes. O exemplo abaixo acompanha uma forma fechada desde sua descrição até uma possível revisão. É uma leitura comparativa, sem execução de um fluxo integrado.

## 1. Descrever e verificar

Em 10/12, o Dataset [5044e88](https://github.com/Softdown-prog/A7-dataset-/commit/5044e8827dbe9de52a8a2e87367fb5bb2357cb64) registra fundamentos de geometria Canvas e um lote explícito de mil exemplos. Na mesma data, o Forge [d6f3d8e](https://github.com/Softdown-prog/A7-forge-2D-/commit/d6f3d8e94bd76dce2b323f24812fc4af55d8ed8a) introduz um verificador para **outro lote**, o de relações geométricas. A função de solução recebe a origem, a operação e os parâmetros. O alvo fica do lado da avaliação.

Esse limite evita um erro experimental. Se o executor puder ler a resposta esperada, acertar a comparação deixa de demonstrar que ele realizou a transformação. A correção da transformação também não mede o aprendizado do piloto do arco.

## 2. Escolher uma operação

Em 11/12, o Dataset [a18d3fa](https://github.com/Softdown-prog/A7-dataset-/commit/a18d3fa33e02ac624a836fe7705b3643c01c140c) conecta geometria fechada à extrusão volumétrica. No Forge [821320e](https://github.com/Softdown-prog/A7-forge-2D-/commit/821320e3fa395317d18ce8c248d3b22b0d729232), uma meta estruturada orienta a escolha da família geométrica e da fonte de parâmetros. A política de seleção é explícita. Assim, escolher uma rota que usa um modelo não significa que a própria escolha tenha sido aprendida.

## 3. Avaliar uma decisão aprendida

A revisão [718b5a4](https://github.com/Softdown-prog/A7-forge-2D-/commit/718b5a4ca05961db023fb39ac186c0cd803b9bba) verifica os artefatos congelados antes de medir decisões em validação e teste. A pergunta é se o modelo seleciona o campo de correção em casos reservados. Uma comparação útil precisa preservar a mesma divisão dos dados e medir as regras de referência nos mesmos casos.

## 4. Propor uma mudança no CH Blender

Em 15/12, o piloto de NPCs [bb8b6fc](https://github.com/Softdown-prog/A7-forge-2D-/commit/bb8b6fc274d400563ca364afefa3cfe8751dafe8) permite trabalhar com um checkout local do CH Blender e revisar PNGs. O identificador é fornecido separadamente da frase. A revisão documenta o limite entre sugerir uma alteração e executá-la no projeto externo.

## Evidência que ainda falta reunir

| Pergunta | Próximo documento ou artefato a localizar |
|---|---|
| Qual amostra foi consumida pelo verificador do Lote 002? | Manifesto do lote, revisão do gerador e registro de entrada do verificador. |
| A correção aprendida superou a regra? | Relatório com contagens, conjunto reservado e resultados por campo. |
| A sugestão chegou ao jogo? | Proposta, revisão aprovada, render correspondente e commit de integração do mesmo NPC. |

Essas três perguntas separam desempenho matemático, aprendizado e uso no jogo. Cada uma requer sua própria evidência.
