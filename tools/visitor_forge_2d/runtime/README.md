# Runtime permanente do Asset Forge

O serviço `a7-forge-runtime` roda um worker CPU no Compose, com política
`unless-stopped`. A imagem contém o pacote distribuído do Forge em um venv
Python 3.11, Pillow e o extra `knowledge` com psycopg e boto3. Os entrypoints
de imagem e geometria usam o código do pacote. A execução dispensa Chromium.
O console e o Painel usam a infraestrutura de acesso já existente.

## Organização do código

- [Núcleo neural e campanhas](a7_runtime/neural_core/README.md): treino CPU, modelos, checkpoints, intercâmbio e classificação.
- [Fila e execução](a7_runtime/README.md): agendamento operacional, tarefas, worker, intake, atualização e publicação.
- [Drive](a7_runtime/drive/): ingestão e estado.
- [Mapa de IA](../../../docs/domains/ai/README.md) e [operação](../../../docs/domains/operations/README.md).

A organização física não altera a API `a7_runtime.<módulo>`, os comandos `python -m a7_runtime.<módulo>` ou o conteúdo do volume de estado. O worker continua orquestrando treino; não foi criado outro serviço.

## Tarefas permitidas

Todos os pedidos têm `version: 1`, `key`, `operation` e `preset`.
A chave aceita de 1 a 64 letras ASCII, dígitos, hífens ou underscores e
começa com letra ou dígito. Repetir o mesmo pedido normalizado retorna
o mesmo ID. Reutilizar uma chave com outro pedido gera erro.

| Operação | Presets | Resultado |
|---|---|---|
| `generate` | `lhs-vending`, `orb` | Receita legada do LHS por `draw-recipe` ou efeito 2D procedural do módulo `effects.projectiles` |
| `spritesheet` | `orb` | Oito frames do efeito para leste, empacotados por `pack-animation` em PNG, manifesto e GIF |
| `masks` | `pirate` | Máscaras renderizadas a 64 px pelo `volume_masks`, com manifesto e geometria auxiliar |
| `vectorize` | `knight` | Caminhos das silhuetas 24×24 versionadas, via `reference_knowledge` |
| `import-plan` | `terrania` | Plano e originais ausentes conforme `knowledge_import`; nenhum upload ou registro SQL |
| `search` | `terrania-local`, `terrania-db` | Busca lexical vetorial existente, pelo catálogo versionado ou catálogo PostgreSQL, respectivamente |

A busca exige `query` com 1 a 120 caracteres entre letras, dígitos, espaço
e hífen, e aceita `limit` inteiro de 1 a 20, com padrão 10. Use termos que
o vocabulário lexical do Forge reconheça. Os vetores são lexicais, e a busca
não gera embeddings visuais nem infere partes semânticas. A geração 2D
genérica saiu da `main`; a fila oferece os presets implementados acima.
A carga real permanece um procedimento explícito separado, condicionado
à homologação, à autorização do acervo e à disponibilidade dos originais.
Veja [importação de conhecimento](../docs/A7_KNOWLEDGE_IMPORT.md).

A fila usa SQLite WAL num volume dedicado e admite um processo por vez.
Cada tarefa recebe diretório e processo próprios, com código e insumos
da imagem somente para leitura. Nenhum campo representa um arquivo,
URL, comando, script, branch ou SHA de execução. Os logs de tarefa guardam
transições e motivos operacionais curtos. Resultados publicam em
`/var/lib/a7-runtime/results/<ID>/`, confirmados no recibo da fila.
Em reinício abrupto, a tarefa interrompida volta à fila uma vez com o
mesmo ID; a segunda interrupção registra falha. As operações da fila
são somente de leitura em serviços externos.

## Validação local sem credenciais

No diretório deste runbook, execute:

```sh
python3 -m unittest discover -s tests -v
docker build --platform linux/amd64 -f Dockerfile -t a7-runtime:local ..
bash tests/smoke.sh a7-runtime:local
```

O smoke testa a CLI e a imagem instalada, seis operações, recriação do
contêiner com volume preservado, healthcheck em falha, PostgreSQL 18
descartável com pgvector, roles separadas e busca. O R2 usa o Stubber do
botocore, com credenciais sintéticas. O teste do atualizador cobre gate,
dreno ocupado, falha de saúde, retorno à versão saudável e recuperação
do diário com Docker simulado. A coleta remota verifica artefatos e
aprovações de uma API simulada, inclusive por socket Unix real.

Para execução local sem GitHub, depois do teste, ainda neste diretório:

```sh
export A7_RUNTIME_IMAGE=a7-runtime:local
docker compose up -d --wait
printf '%s' '{"version":1,"key":"vending-01","operation":"generate","preset":"lhs-vending"}' |
  docker compose exec -T runtime python -m a7_runtime submit
docker compose exec -T runtime python -m a7_runtime status --key vending-01
```

Use `status --id <ID>` ou `status --key <CHAVE>` para consultar estado,
eventos, SHA que produziu os resultados e arquivos publicados. Com a
tarefa em `succeeded`, um operador com acesso local pode copiar os
arquivos listados:

```sh
docker cp "a7-forge-runtime:/var/lib/a7-runtime/results/${ID_DA_TAREFA}" ./resultado
```

## Bootstrap na VPS, depois da aprovação do PR

1. Confirme Docker Compose com `--wait`, Python do host ≥ 3.11, arquitetura
   linux/amd64, espaço para duas imagens e fila. Inspecione CPU e memória
   disponíveis antes de instalar. Os padrões do novo serviço são 0,75
   vCPU, 640 MiB de RAM sem swap adicional, 48 PIDs, 120 s por tarefa,
   24 tarefas pendentes/em execução e 128 recibos. Cada resultado pode
   ocupar até 8 MiB. Configure limites pelo arquivo `runtime.env` e
   reserve espaço para volume, WAL, logs e backup. A configuração dos
   dois workers de teste e do CI autônomo é independente.
2. Proteja `main` com revisão obrigatória e o check `A7 runtime validation`
   antes de merge. Em GitHub Environments configure `a7-runtime-release`
   e `a7-runtime-request`, limite a `main`, habilite revisor obrigatório
   independente, impeça autoaprovação e desabilite bypass administrativo.
   O atualizador e a coleta exigem histórico de aprovação na API.
3. Instale este diretório da revisão aprovada em `/opt/a7-runtime` com
   dono root e leitura/execução para a conta de coleta. Copie
   `runtime.env.example` para `/etc/a7-runtime/runtime.env` e informe a
   rede Docker existente do PostgreSQL. A sobreposição de produção usa
   a rede existente, com saída HTTPS para R2 pela rede padrão do serviço.
   Nenhuma porta Docker é publicada.
4. Prepare os diretórios de host abaixo. O exemplo assume Docker rootful
   sem remapeamento de UID; se houver remapeamento, confirme o UID/GID
   efetivo de leitura/escrita dos bind mounts antes de subir. Confira a
   disponibilidade de GID 10001 e use um grupo dedicado a este socket.

   ```sh
   sudo groupadd --gid 10001 a7-runtime-socket
   sudo useradd --system --no-create-home --shell /usr/sbin/nologin a7-runtime-intake
   sudo install -d -o 10001 -g 10001 -m 2750 /var/lib/a7-runtime-inbox
   sudo install -d -o 10001 -g 10001 -m 0755 /var/lib/a7-runtime-panel
   sudo install -d -o root -g root -m 0700 /etc/a7-runtime/secrets /var/lib/a7-runtime-admin
   ```

5. Instale os arquivos de segredo conforme a política local. O diretório
   pode ficar inacessível ao processo de coleta. No Docker rootful,
   use dono root, grupo 10001 e modo 0440 nos arquivos que o UID 10001
   lê pelos mounts. Não use valores em linhas de comando, logs ou no
   `runtime.env`. Monte `A7_KNOWLEDGE_DSN` com a role da aplicação e
   `A7_KNOWLEDGE_MIGRATION_DSN` com a role de migração. Use somente
   `a7_forge` no PostgreSQL 18 e o pgvector em `public`. Monte
   `A7_R2_ENDPOINT`, `A7_R2_ACCESS_KEY_ID` e `A7_R2_SECRET_ACCESS_KEY`
   para o bucket privado `a7-forge-knowledge`. O runtime monta só a
   credencial de aplicação; o contêiner de migração monta só o DSN de
   migração e sai após executar. Confirme TLS e acesso privado seguindo
   [serviços de conhecimento](../docs/A7_KNOWLEDGE_SERVICES.md).
6. Configure `/etc/a7-runtime/github-read` com token de leitura restrito
   a este repositório, com Actions e Contents em leitura (mais Metadata
   implícito), protegido para o processo autorizado. Ele só é usado no
   host. Se GHCR for privado, configure também autenticação local de
   leitura do pacote com a operação Docker normal. O workflow de release
   publica com o token efêmero do GitHub e permissão apenas de leitura de
   código e escrita no pacote.
7. Em Actions, despache `A7 approved runtime release` para a `main` e
   obtenha a aprovação independente. Use o ID numérico da execução
   concluída com sucesso. O artefato de release associa SHA e digest
   GHCR ao run aprovado e ao build efetivamente testado. O atualizador
   só aceita primeiro despacho aprovado, do workflow esperado, commit
   na história atual de `main`, artefato íntegro e imagem AMD64 com a
   revisão correspondente no rótulo.

Backup e grants precedem a primeira ativação. Se o schema estiver
incompleto, execute a migração explícita do bootstrap. Se as tabelas ainda
não existirem, a primeira subida pode falhar aguardando os grants da
aplicação; aplique os grants após a criação e repita o bootstrap com o
mesmo run aprovado. A role app requer `CONNECT`, `USAGE` em
`a7_knowledge` e `SELECT, INSERT` em `visual_evidence` e `object_refs`.
A homologação geométrica pode testar `SELECT, INSERT` em `evidence`
em transação revertida, com permissão específica. Use grants por tabela
e omita DDL, UPDATE de revisão e funções administrativas.

```sh
cd /opt/a7-runtime
sudo python3 -m a7_runtime.update apply "$RUN_ID" --bootstrap-migrate
sudo python3 -m a7_runtime.update status
sudo docker exec a7-forge-runtime python -m a7_runtime service-check
```

Quando o schema já estiver pronto, omita `--bootstrap-migrate`. A opção
executa apenas a migração de schemas existentes da aplicação e requer
backup e autorização prévios.

## Coleta de pedidos remotos

Use o workflow `A7 runtime request` com `main`, escolhendo operação,
preset e chave. Um revisor do ambiente aprova o pedido. O sucesso em
Actions indica que o pedido está disponível para coleta. Como o
repositório é público, use apenas termos e identificadores não sensíveis
nos inputs. O resultado da tarefa e seus eventos ficam na VPS.

O processo de coleta só usa HTTPS de saída e o socket Unix `submit.sock`.
A permissão local do socket admite pedidos tipados e retorna o ID; o
processo de coleta não precisa do grupo Docker, de acesso ao volume da
fila nem dos segredos de banco/R2. Restrinja a associação ao grupo
`a7-runtime-socket` à conta de coleta. O revisor verifica escopo e quota.
Uma execução pode ser recebida manualmente para validar a instalação:

```sh
cd /opt/a7-runtime
sudo -u a7-runtime-intake -g a7-runtime-socket \
  env A7_RUNTIME_RECEIPTS=/var/lib/a7-runtime-intake python3 -m a7_runtime.intake "$RUN_DE_TAREFA"
sudo docker exec a7-forge-runtime python -m a7_runtime status --key "$CHAVE"
```

Antes do teste manual, crie `/var/lib/a7-runtime-intake` com dono da conta
`a7-runtime-intake` e modo 0700. Para operação recorrente, instale as
unidades `a7-runtime-intake.service` e `a7-runtime-intake.timer` após
homologar o caminho manual. O timer novo consulta apenas o workflow de
pedidos. Coloca no journal os IDs/rejeições, guarda recibos de entrega e
repete admissões pendentes quando a fila volta a aceitar. Pedidos expiram
em sete dias. Uma repetição deve usar o mesmo conteúdo e chave em um novo
despacho. Para parar a coleta, use `systemctl disable --now
a7-runtime-intake.timer` e, se necessário, espere terminar a coleta ativa.

## Pausa, atualização e rollback

```sh
sudo docker exec a7-forge-runtime python -m a7_runtime pause
sudo docker exec a7-forge-runtime python -m a7_runtime summary
sudo docker exec a7-forge-runtime python -m a7_runtime resume
sudo python3 -m a7_runtime.update apply "$OUTRO_RUN_APROVADO"
sudo python3 -m a7_runtime.update rollback
sudo python3 -m a7_runtime.update recover
```

`pause` bloqueia novas admissões e novas execuções e deixa a tarefa
atual finalizar. O atualizador usa um bloqueio de manutenção separado
e persistente, preservando a pausa manual. Primeiro baixa a imagem por
digest e compara revisão e plataforma. O Docker reutiliza camadas
presentes. Depois fecha admissões e aguarda o dreno por até 45 segundos
por padrão (`A7_RUNTIME_DRAIN_SECONDS` no ambiente do atualizador, de
0 a 300). Se expirar, encerra a manutenção e informa que a troca foi
adiada. O container saudável mantém sua versão e o trabalho continua.

A versão candidata deve passar o healthcheck com PostgreSQL, pgvector,
schema de geometria e HeadBucket antes que o gate seja liberado. Uma
falha restaura a referência da última imagem saudável, sem baixar a
anterior. As referências ficam no diário protegido em
`/var/lib/a7-runtime-admin/release.json`; guarde o diário e as imagens
locais de rollback. Em falha dupla ou interrupção, inspecione o diário e
rode `recover` depois de restaurar as dependências. `recover` restaura a
versão anterior quando a troca ficou incompleta, ou finaliza a abertura
do gate quando a nova já foi registrada saudável. Atualize o próprio
runbook, código de host e arquivos Compose apenas por revisão aprovada.
A reversão é de imagem; mudanças futuras de schema precisam manter
compatibilidade de rollback e ter procedimento de dados próprio.

## Ingestão visual privada do Drive

O worker existente pode descobrir e analisar imagens em uma raiz privada do
Google Drive. A função vem desligada e é configurada somente no canal
administrativo. O [runbook de ingestão](DRIVE_RUNBOOK.md) descreve a fila,
as evidências, o contrato do Painel e a homologação após autorização.

## Painel e recuperação de fila

Aponte a leitura do Painel existente para o comando fixo
`/usr/bin/python3 -m a7_runtime.panel` com diretório de trabalho
`/opt/a7-runtime`. Alternativamente, leia o contrato JSON em
`/var/lib/a7-runtime-panel/status.json` no host; `time` é epoch UTC e
o status com mais de 15 s ou ausente equivale a indisponível. Use o
canal de leitura atual do Painel. O exportador fornece versão, heartbeat,
saúde das dependências, gates e contagens. A conta do Painel só precisa
ler o arquivo de status, sem acesso ao socket, Docker ou segredos.
`healthy` e `paused` podem coexistir. Falha de dependências bloqueia
execução até a próxima sondagem saudável. Logs de contêiner têm rotação.

Após desligamento inesperado, consulte `summary` e o status por ID. Um
recibo com falha terminal pode ser reexecutado conscientemente sob nova
chave. Não edite a fila durante execução. Para backup consistente, pause,
aguarde `running: 0`, pare somente este serviço e copie o volume
`a7-forge-runtime_queue` inteiro, inclusive WAL e resultados, preservando
permissões. Faça backup do diário separadamente. Para restaurar, mantenha
o runtime parado e restaure o volume nomeado compatível no schema 1.
Confira pausa, saúde e recibos antes de retomar. Nunca use `down -v`
no ambiente de produção. Exporte resultados importantes e use
`python -m a7_runtime prune` no contêiner para remover só recibos e
resultados terminais com mais de 30 dias. A chave deixa de reservar a
tarefa correspondente após esta limpeza. Uma fila lotada rejeita novos
pedidos até liberar capacidade.

## Homologação por Sol

- [ ] Conferir revisão aprovada, SHA, digest, plataforma, checks e configurações de aprovação.
- [ ] Conferir presença dos dois workers de teste e do CI autônomo, cotas atuais, margem de CPU/RAM e ausência de portas novas.
- [ ] Fazer backup, conferir rede/roles/grants, montar arquivos e verificar instalação, restart policy e saúde pelo Painel.
- [ ] Rodar `service-check` e, quando autorizado, `service-smoke`. O segundo grava e remove apenas objeto sintético em `v1/probes/` e reverte as linhas SQL. Conferir cleanup e verificar geometria com uma evidência sintética em transação revertida.
- [ ] Submeter tarefas locais e um pedido remoto aprovado com dados de teste. Conferir confiança do workflow, recibo, idempotência, logs e saída. Usar `import-plan` para referências e conferir busca com os dados já permitidos.
- [ ] Ensaiar pausa, dreno ocupado, reinício, troca de versão e rollback num horário aprovado. Conferir continuidade da fila e que o Painel sinaliza queda e restauração.

## Núcleo neural experimental

Consulte [NEURAL_RUNBOOK.md](NEURAL_RUNBOOK.md). NumPy e backend Python puro, treino desativado por padrão e checkpoints no WAL existente.

- [Campanha orgânica CPU no worker](ORGANIC_CAMPAIGN_RUNBOOK.md) — opt-in, uma etapa por lease.
