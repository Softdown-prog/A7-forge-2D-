# CI independente do A7 Forge na VPS (#154)

O timer local consulta diretamente o Git da branch `main` e executa o A7 em um
contêiner descartável. Não usa runner, fila, despacho, token nem API do GitHub
Actions. Para obter commits novos, o GitHub Git precisa estar acessível. A opção
offline repete o SHA já no cache completo da máquina, sem fazer fetch. O
workflow do GitHub permanece complementar e este CI não altera suas proteções.

## Fronteira e recursos

- O coordenador **instalado de uma revisão aprovada** roda no host. Só ele
  atualiza Git, trava, evidências e último SHA verde. Não executa scripts
  baixados do repositório nem instala dependências do checkout no host.
- O Docker Compose sobe um único worker temporário por tentativa. Este tem
  rede desativada, raiz/toolchain e cache Git somente leitura, usuário 10001,
  capabilities removidas, sem portas, socket Docker, credenciais, volumes de
  produção ou diretório de resultados do host. O clone e a saída ficam em
  tmpfs limitada. Git lê um cache completo, permite diff com o último verde e
  recusa retrocesso inesperado da main. Não recebe branches ou forks pelo timer.
- Até 4 vCPUs, 3 GiB RAM sem swap, 256 MiB shm, 384 PIDs, três horas
  por tentativa. Quatro processos pytest-xdist por padrão; com menos de 3,1 GiB
  disponíveis, reduz para 2 GiB e no máximo dois processos. Uma trava global
  impede que teste manual e timer disputem o mesmo worker. Se faltarem
  2,1 GiB de RAM disponível ou 6 GiB de disco livre,
  ou se a imagem/daemon estiver indisponível, registra `deferred` e o timer
  pode tentar o mesmo SHA de novo. Não parar, recriar ou ajustar serviços de
  produção para liberar recursos.
- Testes: primeira execução/alteração não mapeada roda tudo. A seleção por
  arquivo usa o último SHA que passou na VPS; roda unitários, compatibilidade
  de wheel (no modo completo), navegador desktop e Pixel 7, inclusive a
  fixture histórica do LHS até remoção planejada em outro trabalho.

## Instalação a partir da revisão aprovada

Requer Docker Compose v2+, systemd, Git, Python 3 e utilitários GNU. A lista de
arquivos a seguir deve vir da revisão revisada deste PR, não de um checkout
mutável usado para rodar os testes. O worker reaproveita as camadas de
`panel-dev-toolbox:browser` já presentes no Docker da VPS. Não baixa, instala,
copia nem cria outra imagem-base do Chromium. Cada teste abre um processo
isolado próprio usando os mesmos binários em disco, nunca uma sessão já
aberta por outro serviço. O build com `--pull=false` usa uma referência local ao ID aprovado; instala só dependências Python do A7 pelo
PyPI. Se a base não existir, seu ID mudar, faltarem Git/CA/venv, ou o driver
não encontrar Chromium 141.0.7390.37/r1194, o build ou o worker recusa; não
há fallback para outro navegador.

```bash
# Em um checkout revisado, a partir de tools/visitor_forge_2d/ci/vps:
sudo ./a7-activate.sh stage sha256:<ID_LOCAL_APROVADO>
```

Antes de habilitar o timer ou aprovar o merge, executar o SHA exato revisado de
`refs/pull/<PR>/merge` (preferível, se GitHub o oferece) ou `head`:

```bash
sudo /opt/a7-ci-releases/<RELEASE_PREPARADA>/a7-verify-candidate.sh <PR> merge <SHA_COMPLETO>
```

Se o ref mudar, o comando recusa antes de rodar os testes. O teste sempre tem
estado independente em `/var/lib/a7-independent-ci-candidate/pr-…/`, usa
a suíte completa e nunca promove o candidato para cache ou último verde de
produção. Não habilitar o timer até verificar o recibo e o SHA reais, logs de
testes, browser e wheel, uso de recursos e a integridade dos serviços vizinhos.
A homologação retém as quatro tentativas manuais mais recentes, incluindo a
atual, e descarta um clone cuja busca ou identificação do SHA tenha falhado
antes de rodar. Guarde o recibo importante antes de novas tentativas. A trava
compartilhada protege o nome de worker reservado.

Depois do teste de promoção, a instalação pode rodar a main atual uma vez e
posteriormente instalar o timer; só habilitar se autorizado:

```bash
sudo ./a7-activate.sh select <RELEASE_PREPARADA>
systemctl is-enabled a7-independent-ci.timer
systemctl is-active a7-independent-ci.timer
```

O timer consulta main a cada dois minutos após a última execução. Não repete
uma falha determinística no mesmo commit; `--retry` força nova tentativa do
SHA consultado e `--offline` roda novamente o SHA já cacheado, sem Git remoto.

## Logs, recursos e rollback

```bash
sudo systemctl status a7-independent-ci.timer
sudo journalctl -u a7-independent-ci.service -n 60 --no-pager
sudo cat /var/lib/a7-independent-ci/status.json
sudo cat /var/lib/a7-independent-ci/last-green
sudo ls -lt /var/lib/a7-independent-ci/runs | head
sudo /opt/a7-ci-releases/current/a7-vps-ci.sh --offline
```

Para o Painel, a unidade grava uma projeção em `/var/lib/a7-ci-panel/status.json`
com `version`, `sha`, `status` e `observedAt`. Só esse diretório dedicado pode
ser montado para leitura na API autenticada do Painel. A projeção é atualizada
atomicamente no início e no fim de uma tentativa e passa a existir no próximo
teste que rodar com a unidade revisada. O início registrado é apenas um recibo.
O recibo privado do último
resultado informa SHA, base, código, duração, log e nomes opcionais no
diretório do run. `running.json` marca a tentativa em andamento; se o host
for interrompido, é um recibo que pode ficar antigo, não prova de execução
ativa. Conferir a unidade e a data. `metrics.json` informa a última amostra do
cgroup v2: pico de RAM e CPU acumulada naquele instante; se o worker terminar
antes da primeira amostra, o campo fica nulo. Ausência de amostra não implica
zero consumo. A falha ou mudança não fast-forward não sobrescreve o último
verde. Se a conexão de Git falhar, o último status concluído mantém seu SHA.

Cada tentativa guarda até 8 MiB de log e até 24 MiB de artefatos. O tar cru vem
do stdout do worker; o host verifica formato, caminhos e tipos, mas não
extrai nem executa o conteúdo. Se for inválido ou passar o limite, só o log
fica. Guarda 30 tentativas recentes e preserva a última evidência verde,
mesmo que ela fique mais antiga. O cache Git é distinto desses logs.

Para parar somente esse CI: `sudo systemctl disable --now a7-independent-ci.timer`,
deixar a tentativa atual finalizar ou parar só a respectiva unit se necessário.
Conservar os recibos e a revisão anterior da infraestrutura. Não executar
`docker system prune`, apagar serviços vizinhos ou restaurar dados de jogos.
Confirmar ausência do worker temporário antes de uma nova homologação.

Para regressões locais: `bash smoke-poller.sh && bash smoke-wrapper.sh && bash smoke-builder.sh`.
O primeiro usa Git descartável e um runner local simulado (via
`A7_CI_STATE`, `A7_CI_REPO`, `A7_CI_RUNNER`); o segundo simula o transporte
Docker, verificando limite, artefato e estado sem criar contêiner algum.
O terceiro simula o build com recusa para imagem ausente, trocada ou com volumes.
Nenhum smoke substitui a execução real na VPS.

### Tempos dos testes de navegador

A suíte de navegador registra as fases mais lentas no `test.log` e a
duração de cada caso em `out/browser-review/pytest-durations.xml`, dentro
do artefato da mesma tentativa. O XML também fica no artefato
`a7-browser-review` no GitHub. Compare o mesmo SHA, a mesma seleção e o
mesmo ambiente para avaliar ganho de desempenho.

Na VPS o script de checagem faz parte da imagem do worker. Depois de
mesclar, aplique na próxima janela o procedimento documentado de build e
homologação da imagem, reaproveitando o Chromium já instalado. Não
substitua a imagem durante uma rodada ativa.

### Paralelismo dos testes unitários

A imagem aprovada inclui pytest-xdist 3.8.0 e execnet 2.1.1. O worker usa
`--dist loadfile --max-worker-restart=0`, sem repetir silenciosamente falhas de
processo. O limite de CPU é compartilhado, não reserva exclusiva do host.
O coordenador registra o perfil escolhido em `resource-profile.json` e o
log; as durações unitárias ficam em `out/unit-review/pytest-durations.xml`.
Chromium, wheel e compatibilidade seguem sequenciais. O limite de 3 GiB
inclui tmpfs e outros processos do contêiner; o perfil reduzido preserva a
admissão anterior, sem liberar memória parando outros serviços.

Após homologar e instalar os arquivos desta revisão aprovada, refazer a
imagem via a7-build-worker.sh usando o ID local previamente aprovado.
O wrapper recusa imagem antiga sem a marca de paralelismo. Não é necessário
baixar outro Chromium. A aplicação no host exige janela sem worker ativo.
Para comparar a mesma revisão cacheada e suíte completa, usar a homologação
com o mesmo SHA e `sudo env A7_UNIT_WORKERS=1 ...`, depois 2 e 4. A opção
manual aceita somente 1..4, com teto de dois no perfil de memória reduzido.
Registrar duração, CPU acumulada e pico RAM de cada tentativa e conferir o
perfil escolhido; não comparar resultados com seleção ou perfil diferentes.
Não alterar o último verde de produção durante o benchmark de candidato.
Nenhuma aceleração é garantida sem medição na VPS.

### Retenção e reversão

Cada release em `/opt/a7-ci-releases` guarda os scripts revisados, o ID da imagem
e um arquivo Docker com SHA-256. A instalação usa a trava global e a do worker.
Repetir a instalação do mesmo commit e base seleciona a release existente.
Quando o ID falta, o próximo job valida e carrega o arquivo sob a trava, sem
acessar o registro. A falta de uma imagem válida adia o SHA (75). Consulte
`runs/<sha>.<tentativa>/test.log` e `status.json` mesmo se o painel estiver fora.

Use `sudo ./a7-activate.sh select NOME_DA_RELEASE_ANTERIOR` para reverter.
Na primeira migração os arquivos de unidade anteriores ficam em
`/opt/a7-ci-releases/legacy` e os scripts antigos em `/opt/a7-independent-ci`.
Para retornar à instalação antiga, com o CI ocioso, restaure os dois arquivos
de unidade de legacy para /etc/systemd/system e execute systemctl daemon-reload.
Confira a imagem da instalação anterior antes de reativá-la.
No perfil de navegador, dois processos compartilham o mesmo cgroup e gravam
saídas distintas por worker. Para execução serial, configure
`Environment=A7_BROWSER_WORKERS=1` em um drop-in da unidade.

## Projeção CI ao vivo (v2, candidata)

A mesma unidade/coordenador publica commits do cache local e um JSON por tentativa em `A7_CI_PANEL_STATUS_DIR` (diretório dedicado já existente). IDs `SHA.sufixo`, heartbeat a cada 2 s, fases explícitas, código e duração reais; atualização atômica, somente leitura pelo Painel. Sem fila adicional. Logs brutos não são projetados: apenas eventos fixos de etapas e resumos numéricos pytest em lista positiva (até 2000 linhas); nomes, comandos e texto livre omitidos. Etapas não observadas não são aprovadas; ausência de heartbeat não confirma cancelamento. Rotação acompanha diretórios privados; execuções anteriores à versão 2 não são retroativamente certificadas. A branch monitorada continua main; commits sem tentativa são identificáveis no histórico de 30 commits do cache. Implantação exige homologação da release e imagem revisadas com os marcadores; não ativar nesta tarefa. Smoke-poller usa Git real e worker simulado, não equivale à homologação Docker/VPS.

Teste isolado adicional: `python3 test-panel-live.py` usa processos filhos reais, mas não a imagem Docker real do A7. Confere fila/execução/finalização, falha, sequência de logs e ausência de texto livre. Homologação na VPS ainda obrigatória.

Validação local isolada: dois testes `python3 test-panel-live.py -v` passaram em 2,989 s; processo filho sincronizado via stdin para não depender da latência de startup. SHA dos blobs executados: projetor `609ce6241e684bb98a7314d7b03af448339d6755`, teste `5b5d3c85f50bc0ef55d8563ad4c75faac1556ce5`. Não houve execução Docker na VPS.
