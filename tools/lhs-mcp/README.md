# MCP de navegação do Asset Forge (compatibilidade lhs-mcp)

Servidor local stdio/JSON-RPC, sem dependências npm. O nome da pasta e o identificador do servidor são preservados para clientes antigos. Não é IA geradora, runtime de assets ou conector GitHub. O A7 não contém o jogo LHS nem seu workflow de indexação anterior.

## Começar

Na raiz do checkout, com Node.js 22+ e Git:
```sh
node tools/lhs-mcp/server.mjs
node tools/lhs-mcp/index.mjs --scope tools/visitor_forge_2d --output out/lhs-mcp-index/catalog.json
node tools/lhs-mcp/server.mjs --scope tools/visitor_forge_2d --index out/lhs-mcp-index/catalog.json
```
O servidor detecta o manifesto rastreado do Forge e usa seu diretório como escopo padrão. Em checkout histórico do LHS, o manifesto do jogo conserva o padrão antigo. Use `--scope .` explicitamente para incluir docs e ferramentas de todo o repositório; o indexador CLI mantém seu padrão histórico de raiz. Escrita exige `--allow-write`, `dry_run:false` e as verificações de hash existentes; não há commit remoto automático. Prefira o escopo mínimo.

## Responsabilidades

| Área | Entrada | Limites |
|---|---|---|
| Transporte e edição local | [server.mjs](server.mjs) | stdio, prévia por padrão |
| Catálogo e cache | [catalog.mjs](catalog.mjs), [incremental.mjs](incremental.mjs), [index.mjs](index.mjs) | arquivos rastreados, busca limitada |
| Busca | [context-search.mjs](context-search.mjs) | lexical; vocabulário legado LHS ainda presente |
| Dependências | [dependency-graph.mjs](dependency-graph.mjs), [feature-trace.mjs](feature-trace.mjs) | imports estáticos TS/JS; não inferir grafo Python |
| Planejamento/revisão LHS | [change-plan.mjs](change-plan.mjs), [diff-review.mjs](diff-review.mjs), [branch-review.mjs](branch-review.mjs) | exclusivamente LHS; recusam escopo A7 nas interfaces MCP/CLI |
| Contexto Python A7 | [Dev Pool](../a7_dev_pool/README.md) | snapshot Git e AST; testes candidatos, não executados |

Para IA, use o Dev Pool `/a7-dev context primitive_geometry_training` e o [mapa por responsabilidade](../../docs/domains/README.md). Busca de nomes e símbolos no MCP funciona também para Python; o grafo TS/JS não prova dependências do motor Python.

## Testes

```sh
node --test tools/lhs-mcp/*.test.mjs
node tools/lhs-mcp/a7-smoke.mjs
python3 -m unittest discover -s tools/a7_dev_pool -p 'test_*.py' -v
```
O smoke A7 consulta o checkout real, confere escopo padrão, bloqueios LHS e leitura fora do escopo. O smoke antigo, evaluate-real e benchmarks de domínio LHS permanecem como histórico, não como teste de qualidade do A7. Ver [documentação anterior](LHS_LEGACY.md).

Não há workflow lhs-mcp-index.yml ativo neste repositório. Nenhum novo serviço, deploy ou workflow foi criado nesta reorganização.
