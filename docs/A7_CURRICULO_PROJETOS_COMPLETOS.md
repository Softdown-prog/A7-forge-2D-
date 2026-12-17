# Currículo do A7 para projetos completos

Objetivo: sair de exemplos isolados e medir se o A7 entrega mudanças que
cumprem requisitos, preservam contratos e podem ser retomadas. Uma habilidade
no currículo, um gerador disponível e uma capacidade comprovada são coisas
diferentes. Só marque **homologado** com manifesto, dados e avaliação no
ambiente definido. Nenhuma campanha é iniciada por este plano.

## Ponto de partida

- [Forge de código](../tools/a7_code_learning/README.md) já tem geradores
  de linguagens, HTML/CSS e cinco perfis de frameworks. Não confundir um
  perfil de SQL com cobertura de PostgreSQL real, ou exemplos de Bash
  com operações avançadas de infraestrutura.
- [Projects](../tools/a7_code_learning/dataset_projects.py) já verifica
  projetos de **dois arquivos**; [chains](../tools/a7_code_learning/dataset_chains.py)
  já cobre **três arquivos** com importações, falhas e evidências isoladas.
  São bases para evoluir, não um gerador de sistemas completos.
- [Operador](../tools/a7_operator_engine/README.md) já tem contratos,
  checkpoints, diário, propostas e memória em fluxos supervisionados.
  Precisamos medir as decisões em projetos novos; existir em código
  não implica executar autonomamente.
- [Currículo pt-BR](../tools/a7_code_learning/README.md) preserva os perfis
  de matemática e computação. As trilhas de navegação web e criptografia
  defensiva entram como perfis separados; não alteram lotes já fixados.

## Cobertura a completar

| Trilha | Primeiro investimento | Expansões depois que o teste de ponta a ponta funcionar |
| --- | --- | --- |
| Programação e frameworks | TypeScript avançado, contratos REST, HTML/CSS e dados com SQL/PostgreSQL; mapear o que os geradores atuais já cobrem | Redis/cache, WebSocket/SSE, ORM/migrações, JSON/XML/YAML/TOML; GraphQL e WebAssembly depois |
| Engenharia de software | Arquitetura, requisitos, plano, dependências entre arquivos, refatoração e correções verificadas; testes de unidade e integração | E2E, padrões de projeto, documentação técnica, dependências e desempenho |
| Inteligência operacional | Divisão de tarefas, escolha de ferramentas, verificação de requisitos e autocorreção a partir de testes; estado persistente, recuperação de contexto e retomada | Diagnóstico/logs, pesquisa com fontes, coordenação de agentes quando um executor não bastar |
| Infraestrutura e DevOps | Linux/Bash, Docker/Compose, Git/GitHub/CI, redes e processos, observabilidade, backup e recuperação em ambiente controlado | Caddy/Nginx; Kubernetes só quando houver necessidade prática |
| Segurança defensiva | Authn/Authz, validação de entradas, menor privilégio, segredos, criptografia por bibliotecas e revisão/correção de código com testes de regressão | OAuth 2.0, JWT e contratos defensivos de API. Sem exploração, invasão ou acesso a sistemas externos |
| Matemática e IA | Álgebra linear, cálculo, estatística, métodos numéricos e tensores | Treino neural, Transformers, otimizadores, tokenização e quantização medida |

A mistura **35% programação/frameworks, 25% engenharia, 20% operação,
10% infraestrutura, 5% segurança e 5% matemática/IA** é uma hipótese de
planejamento por **tokens úteis de treino**, não uma distribuição aprovada.
Meça cobertura, desempenho por trilha e retenção antes de fixá-la.
Não aumente volume repetindo o mesmo cenário com constantes diferentes.

## Primeiro projeto verificável: cinco arquivos

O perfil inicial [project5](../tools/a7_code_learning/dataset_project5.py)
já formaliza três famílias de inventário. O [ensaio de retomada](../tools/a7_code_learning/project5_rehearsal.py)
verifica um reparo conhecido; avaliação do A7 em projetos inéditos ainda está pendente.

Comece com um serviço local de inventário, sem rede externa e sem banco
de produção. Conte cinco arquivos de entrada: requisitos do projeto,
um módulo de domínio, um módulo de persistência local, um adaptador e
uma suíte de testes. O manifesto e as evidências são metadados, não
arquivos usados para inflar o tamanho do projeto.

1. Registre requisito, versão inicial, mapa de dependências, plano e
   os testes de aceite que existiam antes da intervenção.
2. Use uma falha funcional reproduzível, como total incorreto após
   operação válida, que exija compreender o fluxo entre arquivos.
   Mantenha o oráculo num ambiente de verificação separado. Não
   inclua a correção ou os resultados finais no enunciado do teste.
3. Peça uma entrega: alteração restrita ao requisito e resultado
   verificado. Reavalie unidade, integração e restrições do projeto.
4. Interrompa após um checkpoint e confirme que a retomada preserva
   o requisito, o progresso e as evidências, sem repetir ações já feitas.
5. Compare A7 com um baseline de regras e com o checkpoint anterior
   em **famílias inteiras retidas**, não apenas variantes do mesmo
   projeto. Meça aceite completo, regressões, tentativas, tempo,
   memória, retomada e retenção em tarefas antigas.

Passe de 5 para 10 arquivos quando esse primeiro ciclo se sustentar em
projetos novos. Depois, avance para 25, 50 e 100 à medida que aumentem
as dependências e os requisitos reais, não por tamanho isolado. Os
primeiros lotes experimentais podem continuar separados; só agregue
novos dados depois de checar licença, privacidade, manifesto e vazamento
entre partições. Pesos candidatos não são ativados automaticamente.
