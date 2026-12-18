# Fila permanente de pilotos A7 (CPU)

Este supervisor é do Code Learning, não da fila de geração de imagens do
Dataset Forge. Reutiliza `training_readiness`, `LanguageTrainer` e
`InstructionTrainer`. O Painel continua separado: não precisa de HTTP,
Dot, browser, API paga, Docker ou GitHub Actions durante a execução.

## Contrato operacional

- Uma fila por host: arquivos JSON locais, administrados em
  `/etc/a7-training/jobs`, nome igual ao ID. Ordem lexicográfica, um job por
  vez. O serviço tem lock exclusivo. Definir IDs de ordem como 001-python.
- Cada job autoriza **somente piloto limitado**, fixa revisão do Forge, lotes
  aprovados por SHA-256, seleção, arquitetura, seed, LR e gate de validação.
  Não cria lote, não sobrescreve checkpoint, não promove modelo.
- O worker verifica RAM disponível (2,5 GiB), disco livre (2 GiB), e readiness
  real antes de cada segmento. Uma indisponibilidade de RAM/disco espera,
  sem consumir tentativas. Limites do systemd: 2 CPU, 2 GiB RAM, 1 thread BLAS,
  sem swap; outras aplicações preservam capacidade.
- Segmentos de 25 updates, checkpoint imutável, avaliação de validação
  amostrada (até 8 batches por grupo) e recibo durável. Cada tentativa tem
  log separado. Em caso de queda, reconcilia recibo completo e verifica
  digest do checkpoint; se não houver recibo válido, repete somente o último
  segmento a partir do último checkpoint confirmado. Até três tentativas
  consecutivas sem avanço. Não apaga resultados antigos.
- Estado `candidate` significa exclusivamente que loss de validação atingiu
  limite absoluto, melhoria relativa e nenhum grupo regrediu no conjunto
  amostrado. Teste reservado é medido uma vez no fim, não usado na seleção.
  Reprovação termina aquele job; demais IDs continuam. Não prova qualidade
  linguística, execução de código ou raciocínio. Promoção exige avaliação
  funcional separada e autorização explícita.
- Configuração mudou? Novo ID. Revisão mudou? Instale o checkout pinado
  compatível ou crie outro job. O supervisor não faz git pull.
- Primeira fase suporta partida do zero e retomada de seu próprio checkpoint;
  transferência de checkpoint externo e ajuste automático de hiperparâmetros
  não estão habilitados. Para comparar LRs, o operador enfileira pilotos
  separados com o mesmo corpus/seed/shape; não usa o teste para escolher LR.

## Instalação única (administrador da VPS)

Executar após homologar o serviço no runner/host. Usar checkout Git do Forge
fixado no commit que contém esta automação, em
`/opt/a7-training/forge`, propriedade root, legível por a7train.
Usar ambiente Python 3.11+ com NumPy comprovadamente compatível com CPU sem
AVX, instalado em `/opt/a7-training/venv`. Não reinstalar nem atualizar
o NumPy da VPS às cegas. Checar `git rev-parse HEAD` neste checkout.
Não reutilizar uma pasta de serviço existente sem revisar seu proprietário
e configuração. O exemplo abaixo não inicia treinamento porque a fila fica vazia.

```sh
sudo useradd --system --home-dir /var/lib/a7-training --shell /usr/sbin/nologin a7train
sudo install -d -m 0755 -o root -g root /etc/a7-training/jobs
sudo install -m 0644 /opt/a7-training/forge/tools/a7_code_learning/automation/a7-training.service /etc/systemd/system/a7-training.service
sudo systemctl daemon-reload
sudo systemctl enable --now a7-training.service
sudo systemctl status a7-training.service
```

Se o usuário de serviço já existir, não recriá-lo. Conceder somente leitura
aos lotes aprovados (incluindo travessia dos diretórios pais); não mudar
recursivamente permissões do acervo. O checkout deve estar legível e ser
reconhecido como seguro pelo Git para a conta de serviço (configuração
`safe.directory` específica pelo administrador, nunca wildcard).
Não colocar senhas, tokens ou dados privados no GitHub.

## Enfileirar após autorizar o piloto

Exemplo de formato, **substituir** todos os pins/caminhos pelos dados reais
homologados; não enviar este exemplo literalmente. Revisão é SHA do checkout.
O lote deve ser compatível com o treinador selecionado (Forge code export
ou currículo instruction), não um lote de geometria do Dataset Forge.

```json
{
  "schema": "A7_AUTOMATED_PILOT_V1",
  "id": "001-ptbr",
  "authorization": "bounded_pilot_only",
  "revision": "0000000000000000000000000000000000000000",
  "stage": "instruction",
  "batches": [["/srv/a7/approved/ptbr", "0000000000000000000000000000000000000000000000000000000000000000"]],
  "selection": ["portugues"],
  "steps": 100,
  "shape": {"context": 32, "width": 16, "heads": 2, "hidden": 32, "layers": 2, "batch_size": 2},
  "seed": 42,
  "lr": 0.001,
  "max_validation_loss": 3.5,
  "min_improvement": 0.05
}
```

Os limites de loss são exemplos, não resultados homologados. Usar `stage:
forge` e seleção de linguagens para pré-treino de código. Publicar arquivo
com proprietário root e extensão final .json por rename atômico no mesmo
diretório, somente após aprovação do conteúdo. Nunca editar um job iniciado.

## Monitoramento e recuperação

```sh
sudo systemctl status a7-training.service
sudo journalctl -u a7-training.service -n 100 --no-pager
sudo cat /var/lib/a7-training/001-ptbr/state.json
sudo ls -l /var/lib/a7-training/001-ptbr/attempt-*/worker.log
```

Cada tentativa contém input.json, worker.log e, quando concluída,
output/step-XXXXXXXXXXXX.json e output/receipt.json. Status, métricas e
checkpoint pinado permanecem no state.json. O operador pode parar o serviço
com `systemctl stop` e retomar com `systemctl start`, sem apagar arquivos.
Para falha definitiva, consultar o log e enfileirar novo ID autorizado.
O Painel existente ainda não exibe essa fila separada; leitura via SSH ou
terminal autorizado. Não conceder socket Docker nem execução arbitrária ao
Painel.

## Teste

Na raiz do Forge, com NumPy disponível:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest tools.a7_code_learning.automation.test_worker
```

A suíte usa lotes sintéticos descartáveis, inclui treinamento real de código e
instruction em duas partes de 25 steps, recuperação, limite de falhas e
validação. O workflow manual A7 persistent pilot smoke usa runner existente
e não instala/ativa serviço ou inicia produção. A instalação real, reboot,
CPU sem AVX, acesso aos pins privados e desempenho sustentado precisam de
verificação independente na VPS.
