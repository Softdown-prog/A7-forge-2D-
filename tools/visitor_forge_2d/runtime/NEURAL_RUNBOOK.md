# A7 Neural Core V1 — microtreino próprio CPU

TensorFlow CPU 2.21.0 incluído no Docker existente, Python 3.11. Sem CUDA,
modelos baixados, pesos externos, Keras applications ou APIs de IA. A rede
36→24→12→24→36 começa com pesos aleatórios (seed 729), usa SGD simples
sem momento e aprende reconstrução de descritores de silhueta, não pixels
ou texto. É um autoencoder experimental de características, não gerador de
imagens. O motor procedural continua independente. Não usar o embedding
latente na produção até avaliação separada.

## Execução permanente

A7_NEURAL_ENABLED=0 por padrão. Após autorização e medição na VPS,
A7_NEURAL_ENABLED=1 no ambiente protegido do Compose, A7_NEURAL_INTERVAL=3600,
A7_NEURAL_STEPS=10, A7_NEURAL_MAX_STEPS=480. O mesmo worker executa em
processo filho CPU-only, uma thread intra/inter-op, sem tarefas remotas
arbitrárias. Apenas quando não há tarefa/probe em execução; Drive e pedidos
regulares têm prioridade. Pausa/manutenção impedem novas admissões.
A lease conta em summary.running para o dreno de atualização.
A cada disparo, no máximo 10 passos de minibatch 8 e timeout de 120 s
(ou menor limite configurado do runtime). 480 passos correspondem a 48
blocos completos; não são promessa de conclusão em 48h, pois há esperas.
Falha/timeout conserva o último checkpoint e tenta no próximo intervalo.
Um restart recupera a lease; após 480 passos a campanha para. Aumentar
o teto retoma a mesma campanha, não adiciona dados automaticamente.

O limite atual de 640 MiB é insuficiente para autorizar treino. O gate exige
cgroup v2 com memória limitada >=1280 MiB e >=1 GiB disponível no cgroup.
Homologar AVX na CPU, memória física livre no host e concorrência dos
workers. Medir primeiro o smoke isolado; não aumentar limites em produção
sem aprovação. 1280 MiB é gate inicial, não garantia de pico. O CI usa
container descartável limitado; sem credenciais reais. Sem novo container
permanente ou mudança nos dois workers.

## Dados, checkpoints e qualidade

Leitura somente SELECT dos descritores do Drive (versão atual do extrator
e a7-shape-grid-v1); no máximo 512 fontes, um vetor por SHA, descarta
duplicatas exatas de vetor. Exige ao menos 15 fontes distintas após dedup.
Reserva 20% (mínimo 3) por SHA para validação. Não garante separação
de famílias semelhantes. Com pouca evidência, espera sem importar TF.

O snapshot de treino fica congelado no primeiro checkpoint. SQLite WAL
no volume já existente guarda snapshot, hash, pesos, passo, versão do TF,
taxa, seed e métricas em uma transação atômica. SGD não tem momento, então
pesos+cursor representam estado de treino. Não grava no Google Drive.
Não grava pesos no GitHub. R2 continua com a evidência original; backup
de checkpoints ao R2 e campanhas incrementais com novos snapshots são
etapas futuras. Preservar volume e seu backup; não executar down -v.
Não descartar dataset/checkpoint para atualizar biblioteca ou versão TF.
Uma versão incompatível deve falhar em vez de reiniciar silenciosamente.

MSE de validação é diagnóstico, não garantia de qualidade artística.
Os checkpoints são candidatos mesmo se a perda piorar; nenhuma aprovação
ou promoção automática. Registrar também baseline, medir teste independente
por família e comparar com baseline não neural antes de usar o modelo
na composição. Futuras fases: aprendizagem de partes revisadas, rede
de planejamento procedural e atualização de snapshots sem esquecer
conhecimento anterior.

O heartbeat exporta objeto neural com passos, próximo horário, estado,
contagens e MSE, sem dados sensíveis. Painel consumidor precisa adicionar
a leitura desses campos. Rodar smoke do runtime e homologar no host
com pasta piloto antes de habilitar. Para treinamento contínuo além do
primeiro snapshot e backup externo, não considerar esta versão final.
