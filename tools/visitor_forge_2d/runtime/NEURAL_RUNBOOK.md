# A7 Neural Core V2 — microtreino próprio CPU

NumPy 2.2.6 no Docker existente, Python 3.11 e backend Python puro sem
biblioteca neural. TensorFlow foi removido devido a SIGILL na VPS sem AVX.
Sem modelos baixados, pesos externos ou APIs de IA. A rede
36→24→12→24→36 começa com pesos aleatórios (seed 729), usa SGD simples
sem momento e aprende reconstrução de descritores de silhueta, não pixels
ou texto. É um autoencoder experimental de características, não gerador de
imagens. O motor procedural continua independente. Não usar o embedding
latente na produção até avaliação separada.

## Execução permanente

A7_NEURAL_ENABLED=0 por padrão. Após autorização e medição na VPS,
A7_NEURAL_ENABLED=1 no ambiente protegido do Compose, A7_NEURAL_INTERVAL=3600,
A7_NEURAL_STEPS=10, A7_NEURAL_MAX_STEPS=480. O mesmo worker executa em
processo filho CPU-only, BLAS com uma thread, sem tarefas remotas
arbitrárias. Apenas quando não há tarefa/probe em execução; Drive e pedidos
regulares têm prioridade. Pausa/manutenção impedem novas admissões.
A lease conta em summary.running para o dreno de atualização.
A cada disparo, no máximo 10 passos de minibatch 8 e timeout de 120 s
(ou menor limite configurado do runtime). 480 passos correspondem a 48
blocos completos; não são promessa de conclusão em 48h, pois há esperas.
Falha/timeout conserva o último checkpoint e tenta no próximo intervalo.
Um restart recupera a lease; após 480 passos a campanha para. Aumentar
o teto retoma a mesma campanha; novas fontes podem entrar pelo mecanismo V1C.

O gate de admissão passa a exigir cgroup v2 limitado >=384 MiB e pelo
menos 256 MiB livres no cgroup. O padrão Docker continua 640 MiB.
Esses valores são orçamento inicial, não pico medido na VPS. O CI executa
smoke em 640 MiB, sem credenciais reais. Não altera os recursos do host.

A7_NEURAL_BACKEND=auto testa NumPy em subprocesso isolado, com multiplicação
e um passo SGD; erro de importação, SIGILL ou timeout seleciona Python puro.
A7_NEURAL_BACKEND=python evita qualquer importação do NumPy durante treino;
numpy exige sucesso do probe. Se houver falha nativa posterior ao probe,
o checkpoint anterior permanece e o operador pode escolher python.
O teste CI em CPU compatível não prova compatibilidade nativa na VPS.
Não é necessário AVX para o backend Python puro.

## Dados, checkpoints e qualidade

Leitura somente SELECT dos descritores do Drive (versão atual do extrator
e a7-shape-grid-v1); no máximo 512 fontes, um vetor por SHA, descarta
duplicatas exatas de vetor. Exige ao menos 15 fontes distintas após dedup.
Reserva 20% (mínimo 3) por SHA para validação. Não garante separação
de famílias semelhantes. Com pouca evidência, espera sem importar NumPy.

O snapshot inicial é congelado; V1C permite sucessores aditivos verificados. SQLite WAL
no volume já existente guarda snapshot, hash, pesos, passo, motor e backend,
taxa, seed e métricas em uma transação atômica. SGD não tem momento, então
pesos+cursor representam estado de treino. Não grava no Google Drive.
Não grava pesos no GitHub. Por padrão, A7_NEURAL_R2_BACKUP=1 arquiva
cada checkpoint em R2 após a transação local. O mecanismo V1C permite expansão aditiva do snapshot. Preservar volume e seu backup; não executar down -v.
Não descartar dataset/checkpoint para atualizar biblioteca. Motor V2 usa
float64, ReLU/sigmoid, MSE e SGD explícito; não promete igualdade bit a bit
com o TensorFlow float32. Backups V1 com TensorFlow 2.21.0 continuam legíveis.
Para retomar um checkpoint legado, configure A7_NEURAL_ALLOW_LEGACY=1
explicitamente após backup: pesos e cursor são reaproveitados, sem reset.
O próximo checkpoint usa a identificação V2. Voltar à imagem antiga não
permite treinar checkpoints V2; preserve snapshot anterior para rollback.
Os backends V2 compartilham pesos e aceitam troca sem reset; diferenças
numéricas mínimas são possíveis. Nenhum checkpoint é aprovação artística.

MSE de validação é diagnóstico, não garantia de qualidade artística.
Os checkpoints são candidatos mesmo se a perda piorar; nenhuma aprovação
ou promoção automática. Registrar também baseline, medir teste independente
por família e comparar com baseline não neural antes de usar o modelo
na composição. Futuras fases: aprendizagem de partes revisadas, rede
de planejamento procedural e avaliação independente de retenção em famílias reais.

O heartbeat exporta objeto neural com passos, próximo horário, estado,
contagens e MSE, sem dados sensíveis. Painel consumidor precisa adicionar
a leitura desses campos. Rodar smoke do runtime e homologar no host
com pasta piloto antes de habilitar. Para treinamento contínuo além do
primeiro snapshot, não considerar esta versão final.

## Backup e recuperação externa (V1B)

Usa o bucket existente, projeto lógico neural_checkpoints e objeto JSON
report content-addressed. Dataset, pesos, cursor e métricas ficam juntos.
A chave de origem é SHA256 do dataset; objectSha256 identifica os bytes
exatos do backup. Usa PUT condicional + leitura/hash e registro existente
object_refs (SELECT/INSERT), sem migração PostgreSQL. Não apaga objetos.
Uma coluna de passo e hash do backup é adicionada ao WAL de forma idempotente.
Se R2 falhar após o commit local, não avança o treino até repetir backup,
inclusive no último passo. Se a falha ocorrer após registrar no PostgreSQL,
a repetição é idempotente. A saída do Painel expõe backupStep e backupSha256.
O hash do dataset pode ser obtido do checkpoint administrativo local ou
pelo registro object_refs; não publicar dados/segredos.

Restaurar somente em volume de destino com campanha vazia, com worker parado
(e lock exclusivo), credenciais de aplicação e limite de passos compatível:

    python -m a7_runtime.neural_backup restore --dataset-sha SHA_DO_DATASET --backup-sha SHA_DO_OBJETO

A ferramenta verifica referência, bytes, hash, formato, dimensão de pesos,
identidade do motor, split e cursor antes da transação. Recusa sobrescrita de campanha.
Executar no ambiente administrativo com o mesmo volume, não via workflow remoto.
Não destrua volume antigo; use backup/snapshot do operador antes da recuperação.
O checkpoint continua candidato, não modelo aprovado. A opção 0 desabilita backup externo,
com risco de perda se o volume falhar; reativar envia o último checkpoint
pendente antes de novos passos. A operação real ainda exige homologação R2.

## V1C — aprendizado incremental com replay

A7_NEURAL_INCREMENTAL=1 (somente quando o treino está habilitado) consulta
fontes novas antes de cada fatia de treino. SELECT exclui todos os SHA já
presentes, limita candidatos a 512 e usa a versão original do extrator e
descritor. Exclui duplicatas exatas de fonte/vetor; grupos de 4..32 fontes
novas entram por revisão candidata até o teto acumulado de 512 fontes.
Não remove fontes antigas nem muda a validação inicial, que permanece fora
do treino. Não confundir esse holdout por SHA com famílias independentes.
A consulta limitada pode não descobrir todas as fontes em corpus muito grande.

Cada minibatch de 8 após a expansão usa 4 fontes do treino original e 4
das adições acumuladas, em sequência determinística. Reusa pesos e passo
anteriores; registra geração, hash do dataset pai e hash da validação.
A transação exige sucessor aditivo e preservação exata de pesos anteriores
em caso de rejeição. Backup pendente é resolvido antes de nova expansão.
O MSE do holdout original não pode exceder em .002 absoluto o valor
medido antes da primeira expansão, nem piorar além de .002 na expansão;
MSE de treino nas fontes novas não pode aumentar na primeira fatia.
As tolerâncias são política experimental, não garantia de ausência de
esquecimento, qualidade artística ou generalização. Se rejeitar expansão,
registra hash rejeitado para não repetir o mesmo snapshot no próximo job;
pode continuar treinando dados anteriores. Se uma fatia sem expansão
violar o limite de retenção, mantém checkpoint e cursor, sinalizando
retention_rejected (pode exigir ajuste/revisão). Não executa mais de 10
passos por fatia. Sem incremento além do teto de campanha (480 padrão);
aumentar teto explicitamente para continuar. Sem substituição automática
de fontes ao chegar a 512, nem treino de dados de outras versões.

O backup V1 continua compatível com datasets antigos e verifica linhagem
local e estrutura de snapshots expandidos. O histórico de objetos no R2
preserva revisões quando backup ativo; recuperação não apaga campanhas.
Painel exporta datasetGeneration e retentionBaselineMSE, sem imagens ou pesos.
O teste sintético não comprova retenção artística; homologar dados reais,
medir comparação independente por família e revisar antes de usar na arte.

## Preparação semântica S1 (offline)

Veja [corpus de partes revisadas](../docs/A7_SEMANTIC_PARTS.md). O baseline
usa alfa procedural, com famílias e recibos explícitos. Não altera a rede
V1C, seus checkpoints ou o agendamento e não aprova modelos automaticamente.

## Treino externo CPU

Veja [COLAB_RUNBOOK.md](COLAB_RUNBOOK.md) para handoff privado de snapshots e candidatos, sem sincronização automática.

## Experimento nativo V2.5

Veja [A7_NATIVE_NEURAL_RUNBOOK.md](A7_NATIVE_NEURAL_RUNBOOK.md): campanha offline separada, com teste por famílias.

## Classificador supervisionado de partes V2.8

[Runbook](A7_PART_CLASSIFIER_RUNBOOK.md) — CPU, forma e contexto explícito, offline.
