# A7 Execution Environment — preparação 0.2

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
