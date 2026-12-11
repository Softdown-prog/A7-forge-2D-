# A7 Dev Pool — workers de apoio aos agentes

Esta ferramenta complementa (não substitui) os workers de render, treino e CI
já existentes. Workers determinísticos, sem modelo de IA, API paga, instalação,
rede ou serviços permanentes. Pool de até quatro threads; um snapshot Git
compartilhado e um índice AST, sem importar código de projeto. Somente leitura
da revisão commitada, escopo Forge/docs/workflows; sem conteúdo de referências,
assets, fixtures, arquivos não rastreados, variáveis de ambiente ou symlinks.
Relatórios têm limites, contagens e indicação de truncamento. Busca literal
retorna caminhos, linhas e nomes, não despeja conteúdo integral.

## Comandos

| Comando | Worker |
|---|---|
| /a7-dev map | mapa de módulos e contagens |
| /a7-dev find primitive_geometry_training | caminhos, símbolos e ocorrências |
| /a7-dev impact primitive_geometry_training | imports estáticos e consumidores diretos |
| /a7-dev contracts primitive_geometry_training | contratos A7/CH declarados no código |
| /a7-dev tests primitive_geometry_training | candidatos a testes, sem executá-los |
| /a7-dev context primitive_geometry_training | todos os cinco workers, até três em paralelo |

Na raiz do checkout:
```sh
python3 tools/a7_dev_pool/dev_pool.py "/a7-dev context primitive_geometry_training"
python3 -m unittest discover -s tools/a7_dev_pool -p 'test_*.py' -v
```

## Interface de chat / GitHub

O workflow A7 development worker pool aceita uma issue nova cujo corpo seja
somente o comando, ou um comentário novo com o comando em uma issue de
colaboração existente. Não é PR. Somente usuários humanos com permissão
admin/maintain/write, verificada pela API, em issues de membros/colaboradores.
Não interpolar texto do comando em shell. O workflow usa runner GitHub-hosted,
checkout imutável da revisão do evento e devolve o JSON na própria issue.
Não depende da VPS, não modifica o CI existente, não dispara treinamento,
não aplica patches nem publica pesos. A resposta não é instantânea:
o agente deve consultar os comentários quando houver resultado, sem presumir
execução bem-sucedida. Usar uma issue por fluxo ou aguardar a resposta antes
de enviar outro comando na mesma issue. Não há garantia de que a identidade
do conector de chat seja reconhecida como usuário humano autorizado, nem que
Actions/permissões estejam habilitadas: homologar a interface antes de depender
dela. Se indisponível, usar terminal local ou cliente autorizado; não abrir
permissões nem expor comandos arbitrários para contornar o bloqueio.

## Contrato para os agentes

Começar por context <nome-do-módulo>, ler somente caminhos relevantes
retornados e conferir a revisão do relatório contra a branch atual.
Relatório desatualizado não autoriza edição. Impact é aproximação
estática Python, testes são sugestão heurística, não confirmação de aprovação.
Escopo limitado a fontes rastreadas e tamanho; arquivos fora do orçamento são
omitidos e contabilizados. A próxima fase deve adicionar workers específicos
de contratos Dataset, diagnóstico de campanhas e revisão de diffs, reaproveitando
os executores existentes, com operações de escrita somente por aprovação separada.
Não há agentes autônomos geradores de código nesta versão.

Testes de contrato incluídos. Nenhum teste/CI, deploy ou serviço da VPS
acionado nesta edição.

## Organização fase 05

O mapa distingue `forge/learning`, `forge/inference`, `forge/runtime/neural_core`, `forge/runtime/drive`, `forge/runtime/tests`, `forge/tests` e `forge/tests_browser`. O worker de testes inclui candidatos Python de testes browser, ainda sem executá-los. A interface e a política de autorização permanecem iguais. Para navegação local por MCP veja [MCP do A7](../lhs-mcp/README.md); não usar os planos históricos de QA do LHS para o motor Python.
