# A7 Execution Environment — preparação 0.7

Ambiente opt-in de execução para futuro A7 Operator Engine. Não é o motor
universal, serviço de produção ou modelo de linguagem. A7 visual, Audio Lab,
Dataset Forge, Painel e Solaris originais permanecem independentes.

## Origem e escopo

[PROVENANCE.json](PROVENANCE.json) fixa revisão e blob de cada arquivo
reaproveitado. Toolbox de Softdown-prog/Painel; TaskRunner de
Softdown-prog/Softload-engine-v4. A cópia do Dockerfile adapta somente
default core, label de origem e usuário não-root no default. As camadas
nomeadas conservam o comportamento de build do original. Não duplica
serviços, API, instaladores administrativos ou CI.

| Target | Ambiente |
|---|---|
| core | Ubuntu 24.04, Node 24, Python 3.13, TypeScript, Git/gh, pnpm, Yarn, gcc/g++, CMake, jq, ripgrep, clientes PostgreSQL/Redis |
| languages | core + Go, Rust, Java, Ruby, PHP |
| browser | languages + Playwright 1.56.1 e Chromium |
| full | browser + ciência de dados, documentos e mídia; dependências ainda não travadas por hash |

Default core; escolha target explicitamente. Imagens upstream fixadas
por digest herdado; apt e dependências opcionais não são lock completo.
A imagem ainda precisa de build, teste de compatibilidade sem AVX,
medição de disco/RAM e revisão de dependências. Não instalar full
automaticamente. Respeitar os lockfiles dos projetos.

## Validação local (operador humano, sem deploy)

Na raiz do checkout:

~~~sh
cd tools/a7_execution_environment
docker build --target core -t a7-execution:core .
docker run --rm --init --read-only --network none --cap-drop ALL \
  --security-opt no-new-privileges:true --user 61110:61110 \
  --pids-limit 128 --memory 1024m --memory-swap 1024m --cpus 2 \
  --tmpfs /tmp:rw,nosuid,nodev,size=128m \
  -v "$PWD/dev-toolbox/smoke.sh:/smoke.sh:ro" \
  a7-execution:core sh /smoke.sh core
cd solaris
node --test
~~~

Exemplo de recursos para smoke, não configuração da VPS nem teto de
treino. Build exige downloads. Execução offline por padrão, sem
docker.sock, credenciais, root ou volumes de produção. Para browser,
usar target browser e --shm-size 384m; smoke herdado usa Chromium
--no-sandbox, restrito ao teste sintético sem rede no container isolado.
Não usar esse smoke para aprovar navegação de conteúdo não confiável.
O Dockerfile não configura sozinho a segurança do host.


## Descoberta de capacidades (0.2)

probe.py é uma sondagem Python stdlib, sem chamadas a IA ou instalação.
A7_EXECUTION_CAPABILITIES_V1 retorna perfil, ferramentas, versão observada
(quando reconhecível), prefixo esperado, status e flags AVX/AVX2.
Os perfis são cumulativos; a lista de argumentos e PATH são fixos.
Não lê código de projetos, não transmite logs brutos ou credenciais.
Usar somente binários confiáveis da imagem. Timeout de cinco segundos
aplica-se à consulta de versão, não a tarefas de processamento.
profile_matches significa apenas que as sondagens passaram; não
comprova isolamento, treinamento, compilação, render ou integração
remota. Ausência de flags em plataforma não suportada retorna null.
Não confundir CPU observada localmente com a VPS.

~~~sh
cd tools/a7_execution_environment
python3 -m unittest -v test_probe
docker run --rm --init --read-only --network none --cap-drop ALL \
  --security-opt no-new-privileges:true --user 61110:61110 \
  --pids-limit 128 --memory 1024m --memory-swap 1024m --cpus 2 \
  --tmpfs /tmp:rw,nosuid,nodev,size=128m \
  -v "$PWD/probe.py:/probe.py:ro" \
  a7-execution:core python3 /probe.py --profile core
~~~

Exit 0: perfil corresponde; 2: divergência ou perfil CLI inválido.
Uma divergência deve ser reportada ao planejador, não corrigida por
instalação automática. A prova de capacidade real permanece o smoke
herdado e a validação específica da ferramenta. A sondagem não consulta
limites de memória e não substitui o supervisor de recursos.

Validação local da revisão 0.2: cinco testes unitários passaram em
ambiente Python local, blobs confrontados com os arquivos testados.
Execução real da sondagem core no host local retornou profile_mismatch
(exit 2), esperado por ausência de toolbox nas localizações fixas;
AVX e AVX2 presentes nesse host, não na VPS necessariamente.
Não há Docker neste ambiente e checkout Git direto falhou por DNS.
Sem build, CI, teste VPS ou execução do operador.


## Workspace persistente (0.3)

workspace.py é uma camada Linux stdlib para o supervisor confiável.
O contrato A7_EXECUTION_WORKSPACE_V1 vincula task_id ao SHA-256 do plano
fornecido pelo planejador. Não valida nem executa o plano. O motor
universal deverá congelar o JSON canônico e conferir o digest antes
de admitir trabalho.

Estrutura em uma raiz absoluta, privada e preexistente:

    task-01/
        workspace.json
        inputs/
        work/
        outputs/
        evidence/

Criação exclusiva, diretórios 0700 e registros 0600. A verificação
reabre o manifesto sem seguir symlinks, exige identidade exata e
confere as quatro seções. Publicação de registros usa arquivo
temporário exclusivo, fsync e hardlink sem substituição; devolve
nome, seção, tamanho e SHA-256. Leitura exige hash esperado e rejeita
symlinks, hardlinks múltiplos, FIFO, arquivos não regulares e nomes
com separadores. Não é armazenamento WORM: quem possui o UID do
supervisor pode alterar arquivos. O hash deve vir de evidência externa
confiável, não do próprio arquivo que se quer verificar.

~~~sh
# Raiz escolhida pelo supervisor, sem uso de volumes de produção.
# Em checkout local, exemplo descartável:
ROOT="$(mktemp -d)"
PLAN_SHA="$(printf '%s' exemplo | sha256sum | cut -d' ' -f1)"
python3 workspace.py create --root "$ROOT" --task-id demo --plan-sha256 "$PLAN_SHA"
python3 workspace.py verify --root "$ROOT" --task-id demo --plan-sha256 "$PLAN_SHA"
python3 -m unittest -v test_workspace
~~~

O supervisor chama Workspace.publish(section,name,bytes) e
Workspace.read(section,name,expected_sha256) para registros pequenos.
O limite de 16 MiB vale apenas para registros de controle, não para
código, assets, datasets ou duração de processamento. Arquivos grandes
e arbitrários permanecem fora desta API em work/; o futuro supervisor
deve implementar coleta segura e hash por streaming.

A raiz e seus ancestrais devem ser controlados pelo administrador,
sem compartilhamento com processos não confiáveis. Não montar o
diretório completo no sandbox: montar somente work e entradas
explicitamente aprovadas (somente leitura); reconciliar propriedade
e UID em integração separada. A camada não fornece isolamento de
processos, lock de execução, fila, orçamento de disco, autorização de
rede ou retomada automática. Uma criação interrompida sem manifesto
fica bloqueada, exigindo diagnóstico do supervisor. Se houver queda
durante publicação, arquivo temporário ou recibo incerto podem
permanecer; reconciliar antes de retry. Não limpar automaticamente.

Validação 0.3: 8 testes unitários executados em Linux local (passaram),
incluindo identidade, separação de tarefas, sobrescrita, adulteração,
nomes, links, FIFO, permissões, interrupção simulada e concorrência.
Blobs confrontados com arquivos testados. Não houve teste de queda
real de energia, container, VPS ou CI.


## Adaptadores tipados (0.4)

adapters.py prepara comandos fixos para o executor confiável. Nenhum
subprocesso é iniciado pelo módulo. O chamador autorizado deve injetar
runner que implemente confinamento, recursos, coleta limitada e limpeza
de processos. Não exponha runner a planos ou dados não confiáveis.

| Operação | Verificação |
|---|---|
| python.syntax | compile sem execução ou pyc |
| typescript.check | tsc --noEmit --strict, arquivos explícitos, sem tsconfig |
| javascript.syntax | node --check, um arquivo |
| cpp.syntax | g++ -std=c++17 -fsyntax-only |
| git.head | SHA observado, sem escrita remota |

Exemplo de pedido unitário (não é o protocolo de plano universal):

~~~json
{"schema":"A7_EXECUTION_TOOL_REQUEST_V1","operation":"python.syntax","parameters":{"files":["src/main.py"]}}
~~~

prepare(request) valida exatamente campos, extensão, componentes de
caminho e quantidade; não aceita flags livres, shell, git commit,
instalação ou rede. O caminho é lexical, não garante confinamento de
symlinks/includes. O ambiente deve montar somente snapshot privado
em /work, sem segredos, sem acesso ao host. Toolchain confiável e
sandbox são pré-requisitos; compiladores podem ler dependências.

execute(request, runner) exige resultado com status completed,
timed_out ou unavailable, exit_code (inteiro ou null), stdout e
stderr bytes. Contrato A7_EXECUTION_TOOL_RESULT_V1: hashes do pedido,
comando e streams, tamanhos, código de saída e desfecho. Git head
valida formato SHA; o supervisor ainda deve comparar com revisão
autorizada. O relatório não inclui logs brutos. Capturas até 1 MiB
cada na interface; o runner deve aplicar limite durante coleta, não
apenas depois. Gravar diagnósticos privados separadamente quando
autorizado; não tratar logs como novas instruções.
check_passed não significa projeto homologado ou testes aprovados.
Os comandos de verificação são intencionalmente específicos, não
substituem build/teste de projeto nem aprendizado de código.
Limites de lote do contrato podem ser particionados pelo planejador;
não definem teto de duração de tarefas.

~~~sh
cd tools/a7_execution_environment
python3 -m unittest -v test_adapters
~~~

Validação local 0.4: nove testes passaram, nenhum skip. Fixtures
temporárias confiáveis com Python 3.13.5, Node 22.16.0, TypeScript
5.8.3, GCC 14.2.0 e Git 2.47.3. Sintaxe/tipos válidos e inválidos,
não execução, SHA Git, parâmetros rejeitados e recibos testados.
As versões Node/TS locais não são as da imagem; runner dos testes
resolve binários locais, não comprova os caminhos fixos na imagem.
Docker, supervisor produtivo, VPS e integração com planos pendentes.


## Supervisor Docker opt-in (0.5)

supervisor.py conecta adapters.execute a uma imagem local identificada
por ID sha256 (não tag mutável), via /usr/bin/docker e socket Unix local.
Policy é fornecida exclusivamente pelo supervisor confiável, nunca pelo
plano: CPU, RAM, PIDs, tmpfs e duração por operação configuráveis.
Timeout de 30 s para comandos administrativos Docker; não é um teto de
duração de processamento. Não altera recursos do host ou serviços ativos.

Pré-requisitos: daemon Docker local rootful confiável, sem remapeamento
de UID/GID, administrador que autoriza a conta de serviço a usar Docker,
imagem previamente construída e revisada (sem volumes declarados),
workspace privado estável e quiescente, UID/GID não-root do supervisor
compatíveis com work. A conta com acesso ao Docker é privilegiada em
relação ao host; nunca conceder esse acesso ao modelo ou ao código
analisado. Não montar segredos, volumes de produção, diretório inteiro
da tarefa ou socket Docker no container. Não usar com daemon remoto.
Políticas do daemon/runtime e conteúdo da imagem precisam de revisão.

run(request, workspace, policy) verifica o pedido e o workspace,
inspeciona a imagem, publica intenção em evidence/ e cria um container
com nome único e labels A7. Usa --pull=never, rede none, raiz e montagem
work somente leitura, bind-recursive=disabled, UID/GID não-root, cap-drop
ALL, no-new-privileges, tmpfs limitado e limites explícitos de recursos.
Não aceita shell livre. O CLI recebe ambiente mínimo e config temporária.
Apenas verificações de leitura nesta versão.

Captura stdout/stderr simultaneamente com limite de 1 MiB por stream,
sem log persistente do daemon. Timeout/overflow encerra o grupo do CLI
e exige remoção do container por ID. Em término normal confere estado
exited e código de saída por inspect. OOM é informado quando observado.
Resultado só é publicado após remoção confirmada pelo CLI. O relatório
contém hashes e tamanhos dos streams (prefixos capturados em abortos),
não seu texto. Não é verificação independente do isolamento.

A7_EXECUTION_ATTEMPT_V1 registra nome do container, vínculo do workspace,
imagem e hashes antes de create. A7_EXECUTION_SUPERVISOR_V1 acrescenta
política, ID, motivo, recibo de intenção e confirmação de remoção ao
resultado do adaptador. O recibo final é armazenado via Workspace.publish.
Falha de criação, estado ou remoção deixa tentativa incerta, sem
resultado de sucesso. Não repetir automaticamente; reconciliar nome/ID
e labels com o daemon. Uma queda abrupta do supervisor ainda pode deixar
container ativo: lock, reconciliação automatizada, supervisor de serviço
e recuperação após reinício pertencem à etapa do motor universal.

~~~sh
cd tools/a7_execution_environment
# Rodar como usuário não-root, sem Docker necessário para esta suíte.
python3 -m unittest -v test_supervisor
~~~

Validação 0.5: dez testes locais passaram em Linux, como usuário
não-root, com adapters.py e workspace.py conferidos por blob.
Captura, timeout e excesso de saída exercitam processos Python reais;
lifecycle Docker, respostas e falhas são simulados. Não há Docker
disponível neste ambiente. Não houve execução real em container,
verificação de cgroups/sandbox/AVX, CI ou alteração da VPS.


## Exclusão mútua e auditoria de tentativas (0.6)

attempts.py oferece lease não bloqueante via flock Linux no diretório
privado da tarefa. supervisor.run mantém o lease durante inspeção
local, criação, execução, remoção e publicação de recibo. Se outro
supervisor cooperante possui o lease, retorna Busy sem chamar Docker.
Pressupõe filesystem local com flock funcional, diretório estável e
supervisor confiável; não é lock distribuído nem segurança de UID.

attempts.audit(workspace) retorna A7_EXECUTION_ATTEMPT_AUDIT_V1:
status clear ou reconciliation_required, contagens e problemas.
Verifica nomes, JSON canônico, identidade, vínculo de hashes e
declaração de remoção confirmada dos pares intent/result. Recusa
registros inválidos, resultados órfãos, intenções sem resultado,
symlinks e publicação pendente em evidence. O supervisor bloqueia
novas operações antes de qualquer chamada Docker se houver problemas.

Clear significa apenas ausência de inconsistências detectadas nesses
registros locais. Não verifica estado do daemon, autenticidade de
resultados contra evidência externa, sucesso de tarefa, nem permite
reexecutar a mesma etapa. Uma tentativa que terminou com erro mas
possui recibo de remoção pode estar fechada. Não apaga arquivos,
não encerra containers órfãos, não cria recibos retroativos e não
autoriza retries. Após queda, flock é liberado pelo kernel, mas
intenção sem resultado permanece bloqueante. Reconciliação com daemon,
autorização explícita de nova tentativa, idempotência por etapa e
scheduler persistente continuam tarefas do motor universal. O scan
integral por tentativa também precisará de revisão para históricos
muito grandes; não introduz limite de duração de tarefas.

~~~sh
cd tools/a7_execution_environment
python3 -B -m unittest -v test_attempts test_supervisor
~~~

Validação local 0.6: 8 novos testes e 10 regressões de supervisor
passaram em Linux, como usuário não-root. O teste multiprocesso usa
processo independente e interrupção real do detentor do lease; a
primeira implementação do teste com Event de multiprocessing travou
na sincronização após kill e foi substituída. Docker continua
simulado; sem homologação de container, VPS, recuperação remota ou CI.

## Solaris: reutilização seletiva

solaris/src contém o TaskRunner original e as duas dependências internas
(errors/logger), sem npm externo nem Gemini. Teste usa capability
determinística fictícia. O TaskRunner recebe um router confiável por
injeção, despacha UMA ação, padroniza resultado e mede duração. Erros de
roteamento propagam; falhas da capability são retornadas como ok:false.
Não é uma máquina de estados persistente, nem uma política de segurança.
Não expor o logger legado a erros com credenciais ou dados privados.

Não importados: modo full de permissões, workspace legado (checagem
textual não resolve symlinks), shell livre, GitHub com credenciais,
Google Cloud e pipeline que chama Gemini por arquivo. Reaproveitamento
dessas capacidades requer adaptação isolada e testes próprios.

## Revisão integrada (0.7)

[REVIEW.md](REVIEW.md) consolida 42 testes Python e 3 Solaris aprovados
em Linux local. Inclui duas novas regressões de integração, com
reabertura de workspace e auditoria de recibos. Docker simulado,
homologação real pendente. Nenhum comportamento existente alterado.

## Entrega ao Codex

Ler [HANDOFF.md](HANDOFF.md). O futuro motor Python deve usar capacidades
tipadas e aprovadas, sem depender de Node para executar cada etapa.
TaskRunner serve como componente de referência para adaptadores JS;
evitar criar uma segunda orquestração concorrente.

Estado: portabilidade de código-fonte, sem instalação, CI, treino ou
homologação. Nenhuma execução autônoma em produção habilitada.

## Diagnóstico estruturado (ciclo 2.1)

[diagnostics.py](diagnostics.py) extrai metadados privados e limitados de
falhas Python/TypeScript; supervisor.py anexa ao recibo após confirmar
estado de saída, sem alterar a política de execução. Não retém stdout/stderr
brutos nem declara causa raiz. Ver [contrato no motor](../a7_operator_engine/README.md#diagnóstico-estruturado--ciclo-21).

Teste local: python3 -B -m unittest -v test_diagnostics (9 casos aprovados
na revisão 2.2, sem skips, Python 3.13.5 e tsc 5.8.3). Corrigida associação
indevida de localização Python fora de escopo; cobertura real de indentação
e múltiplos erros TS. Regressões integradas ainda pendentes nesta revisão;
Docker não executado.

## Validação integrada dos recibos de diagnóstico (2.11)

O supervisor exige OOMKilled booleano na inspeção de estado de uma
execução terminada. Campo ausente ou de tipo incorreto não constitui
evidência de ausência de OOM: bloqueia o recibo, preserva a intenção,
tenta a limpeza no finally e exige reconciliação. OOM confirmado
não é interpretado como erro de programação. Não altera recursos,
política de retry ou critérios de aceitação.

Teste: python3 -B -m unittest -v test_diagnostic_receipts
a partir de tools/a7_execution_environment. Exige Python e tsc.
A suíte usa compiladores reais em fontes sintéticas, com transporte
Docker simulado. Valida adaptadores, diagnóstico, supervisor, recibos,
workspace e auditoria de tentativas reais. Não comprova sandbox nem
OOM real. Antes da correção: 4 aprovados e 2 falhas reproduzidas
(OOMKilled ausente ou string); após: 6/6 aprovados, 7,068 s, sem
skips, Python 3.13.5, tsc 5.8.3, Linux não-root. Os cinco módulos
da revisão anterior foram recuperados e conferidos por hash Git;
os blobs modificados/novos também conferidos contra os testados.
