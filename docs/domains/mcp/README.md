# MCP e ferramentas para agentes

## Implementações independentes

- [LHS Repository MCP](../../../tools/lhs-mcp/README.md) — servidor stdio/JSON-RPC Node, indexação e edição controlada. Não é modelo de IA nem runtime de geração.
- [Servidor MCP](../../../tools/lhs-mcp/server.mjs); [indexador](../../../tools/lhs-mcp/index.mjs); [grafo](../../../tools/lhs-mcp/dependency-graph.mjs); [busca lexical](../../../tools/lhs-mcp/context-search.mjs).
- [A7 Dev Pool](../../../tools/a7_dev_pool/README.md) — consulta determinística ao snapshot Git/AST Python, não servidor MCP e não executor de treinamento.

## Atenção à migração do LHS

A raiz desta revisão não possui `games/lan_house_simulator` nem o workflow `lhs-mcp-index.yml`. O README do MCP ainda os cita. Para exploração do A7, o README documenta `--scope .`; validar antes de usar. Não alterar default, remover MCP ou mover para outro repo sem verificar consumidores e contratos. O conector GitHub é distinto do MCP local.

Testes e avaliação do MCP permanecem no diretório da ferramenta. A fase dedicada tratará escopo, vocabulário, testes e documentação histórica.
