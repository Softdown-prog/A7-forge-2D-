# A7 Execution Environment — preparação 0.3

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

## Entrega ao Codex

Ler [HANDOFF.md](HANDOFF.md). O futuro motor Python deve usar capacidades
tipadas e aprovadas, sem depender de Node para executar cada etapa.
TaskRunner serve como componente de referência para adaptadores JS;
evitar criar uma segunda orquestração concorrente.

Estado: portabilidade de código-fonte, sem instalação, CI, treino ou
homologação. Nenhuma execução autônoma em produção habilitada.
