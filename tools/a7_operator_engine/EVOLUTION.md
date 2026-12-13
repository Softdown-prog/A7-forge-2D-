# Próximas fronteiras do operador

Atualização de 13/12/2026. O [núcleo de aprendizado](../a7_code_learning/README.md)
implementa os contratos abaixo e pilotos locais. O backlog histórico registra
o escopo original. Consulte as issues para os critérios ainda em validação.

Especificações propostas. O primeiro ciclo não implementa estes importadores,
treinadores, adaptadores de escrita ou serviços.

## A7_CODE_SAMPLE_V1

| Campo obrigatório | Valor e validação na futura ingestão |
|---|---|
| schema, sample_id | A7_CODE_SAMPLE_V1 e identificador estável |
| origin, project_family, revision, path | URI sem credenciais, família incluindo forks e derivados, versão imutável e caminho relativo |
| license, license_evidence | Expressão SPDX revisada e referência ao texto válido na revisão e no arquivo |
| language, category | Primeiro Python e TypeScript. Categorias de código válido ou inválido, função, classe, algoritmo, estrutura, biblioteca, projeto, teste, bug, refatoração, diagnóstico, chamada ou trajetória |
| sha256, artifacts | Digest do manifesto canônico de artefatos com papel, SHA-256 dos bytes e referência privada por conteúdo |
| validation | Ferramentas, versões, imagem, política, resultados observados, evidências e erros esperados para exemplos negativos |
| privacy_review, approval | Revisão de segredos, dados pessoais e material impróprio, revisor e decisão explícita |
| group_id, split | Grupo de parentesco e partição train, validation ou test |
| inputs, targets | Papéis de entrada e alvo separados. Patches de referência e testes ocultos nunca entram na entrada do algoritmo |

Mantenha em quarentena material sem licença confirmada, revisão, hashes ou
permissão. Remova ou descarte dados sensíveis antes de gerar artefatos de
treino e recalcule hashes. Una projetos relacionados e duplicatas exatas ou
aproximadas por tokens e estrutura antes da divisão. Reserve grupos inteiros
e congele o manifesto de teste antes de ajustar a estratégia. Não importar
automaticamente a memória operacional. A atribuição à Microsoft e a estimativa
de 40 mil exemplos de TypeScript continuam sem confirmação.

## Experimento e campanhas

Primeiro compare um seletor por extensão e contrato com recuperação por
ferramenta e classe de erro e, posteriormente, um classificador treinado.
Inclua projetos inéditos, entradas incompatíveis e casos que exigem abstenção.
Separe a escolha da ferramenta, o diagnóstico e a proposta de patch. Avalie
em cópias isoladas e pareadas com a mesma revisão, limites e testes. Registre
seleção correta, cobertura, abstenções, calibração, sintaxe, compilação,
testes, correções válidas, regressões, tempo, memória e intervenções humanas.
Só conte uma correção quando a falha original desaparecer sem regressão.

Uma campanha A7_OPERATOR_CAMPAIGN_V1 deverá fixar hashes dos manifestos,
versão do código, configuração e arquitetura, hiperparâmetros, seeds,
dispositivo, orçamento e métricas por partição. Cada checkpoint atômico
incluirá pesos, otimizador, estado dos geradores, posição no conjunto,
histórico e consumo. Verificar hashes na retomada e medir a equivalência
com execução contínua. Começar em CPU, preservando seleção de backend.
Aprovação de modelo exige revisão independente dos relatórios de generalização.

## Integração posterior

Expor status e páginas com autorização por tarefa no Painel ou MCP.
O ciclo 2.1 iniciou diagnósticos privados limitados no recibo, sem guardar
mensagens brutas. O ciclo 2.3 acrescenta consulta administrativa por
grant, snapshot e recibo fixado (A7_OPERATOR_DIAGNOSTIC_CONTEXT_V1).
O ciclo 2.4 acrescenta a baseline pura A7_OPERATOR_REPAIR_PROPOSAL_V1,
com regras restritas de Python e TypeScript e abstenção. O ciclo 2.5 vincula bytes
reais ao snapshot auditado sob lease e permite preparar um artefato
privado de arquivo candidato com grant separado. Nem o contexto nem
a proposta são autorizações. O ciclo 2.6 materializa a árvore candidata com autorização própria,
manifesto de delta exato e recibo privado. O ciclo 2.7 acrescenta comparação de recibos auditados de duas tarefas
com critérios, imagem e política equivalentes, explicitando cobertura
parcial e regressões. O ciclo 2.8 arquiva experiências pareadas por
conteúdo exato e declarações independentes de revisão em quarentena,
sem aprovação de treino. O ciclo 2.9 recupera experiências de pares
explicitamente autorizados por ferramenta/código de diagnóstico, com
prioridade de regra, reauditoria e veto conservador de revisão.
O ciclo 2.10 corrige a identidade de workspace do transporte de teste,
com regressões locais, e registra o gate de aceite no README. Ainda
não há homologação integrada completa. Próximo: executar esse gate,
medir a baseline de recuperação em benchmark independente e avaliar
índice persistente se necessário; ampliar cobertura
com verificações independentes e testes comportamentais autorizados.
Antes da exportação, definir revisão autenticada e revogável, licença,
privacidade e divisão por família de projeto. Comparar com futuras
propostas aprendidas, sem promoção automática.
Para escrita futura, separar a identidade de publicação do processo de
análise. O adaptador autorizado precisa de chave idempotente, alvo, revisão
base, hash da mudança, recibo verificável e consulta do efeito remoto após
resposta perdida. Se essa consulta for inconclusiva, bloquear nova escrita.
A permissão de verificar sintaxe jamais concede acesso a GitHub, SAC,
Docker administrativo ou segredos.

## Backlog de treinadores por linguagem (12/12/2026)

Tarefas registradas a pedido do proprietário, ainda não implementadas:

- [ ] [#225 — Núcleo compartilhado de treinamento](https://github.com/Softdown-prog/A7-forge-2D-/issues/225): corpus, representação, campanhas, checkpoints, recuperação, baselines e avaliação.
- [ ] [#226 — Treinador Python](https://github.com/Softdown-prog/A7-forge-2D-/issues/226): tokenização/AST, diagnóstico, seleção de ferramentas e, em experimento separado, geração/correção de código.
- [ ] [#227 — Treinador TypeScript](https://github.com/Softdown-prog/A7-forge-2D-/issues/227): representação de tipos/AST, módulos, diagnóstico, seleção e geração/correção. Confirmar dataset atribuído à Microsoft antes de importar.
- [ ] Após os pilotos, ampliar para JavaScript, C, C++, Rust, Go, Java, C#, SQL, PHP e Ruby (expansão rastreada em #225).

Separar infraestrutura comum de componentes especializados; avaliar se
modelos separados ou compartilhados generalizam melhor, sem fixar uma
arquitetura neural antes de medir baselines. Primeiro concluir o ciclo 2
(diagnóstico, patches autorizados e avaliação antes/depois), depois
aprovar corpus e executar pilotos curtos em CPU. Não misturar pesos,
datasets ou checkpoints do operador com os modelos visuais. Nenhum
download massivo, campanha ou promoção automática autorizado nesta revisão.

Revisão 2.11: seis regressões do supervisor e recibos de diagnóstico
passaram com módulos reais e transporte Docker simulado; inspeção
OOMKilled agora exige booleano explícito. Gate integral ainda pendente.
