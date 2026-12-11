# MCP e ferramentas para agentes

- [MCP local do A7](../../../tools/lhs-mcp/README.md): servidor Node stdio, catálogo, leitura e edição local controlada; escopo padrão detecta o Forge. O caminho histórico lhs-mcp permanece por compatibilidade.
- [A7 Dev Pool](../../../tools/a7_dev_pool/README.md): workers determinísticos para snapshot Git, AST Python, contratos, candidatos a testes e mapa por módulos. Use `/a7-dev context NOME_DO_MODULO` antes de editar.
- [Histórico LHS](../../../tools/lhs-mcp/LHS_LEGACY.md): benchmarks, ferramentas e workflows antigos; não é manual vigente do A7.

MCP e Dev Pool não são modelos de IA. O grafo do MCP é TS/JS estático; para Python use Dev Pool. Os comandos plan_change, review_diff e review_branch são específicos de LHS e recusam o A7 em vez de sugerir npm test inexistente. Não alterar serviços, permissões ou CI para simples navegação.

Fase 05: atualização independente do PR #222 de documentação. Testes de escopo, smoke A7 e mapa Dev Pool incluídos; homologar antes de depender dos novos comportamentos.
