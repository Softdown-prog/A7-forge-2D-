# CI A7 independente — VPS (#154)

Este serviço não é um GitHub Actions runner. Não precisa de job de
roteamento, workflow_dispatch, token de registro, franquia ou fila de
Actions. Consulta o Git da main a cada 120 segundos e valida o SHA mais
recente. GitHub Git ainda é necessário para obter código novo; a opção
offline permite repetir o último commit já materializado no clone local.
Actions permanece como verificação complementar, não como iniciador.

## Instalação pelo painel da VPS

Criar um serviço Docker Compose **a7-independent-ci** separado, a partir
deste diretório (na revisão da infraestrutura aprovada). Não substituir
lhs-ci-runner, CH Blender, SoftVideo nem serviços de produção.

Comandos equivalentes no diretório deste arquivo:

    docker compose up -d --build
    docker compose logs -f ci
    docker compose exec -T ci cat /state/status.json

O build inicial precisa de acesso ao registro da imagem e ao PyPI.
O container baixa o repositório público em volume próprio; sem tokens,
socket Docker, diretório de produção ou portas publicadas. Executa como
UID 10001, sem capabilities, com limites iniciais de 2 CPUs / 2 GiB.
Ajustar limites pelo painel se a medição real indicar necessidade.
Não abrir a execução automática para PRs/forks. Confiança no código
revisado que chega à main; o isolamento não substitui essa revisão.

## Verificação e operação

A primeira execução usa a suíte integral. Depois, o seletor existente
compara o SHA atual com o último SHA aprovado pela VPS. Mudanças
desconhecidas/estruturais executam tudo; mudanças isoladas usam os testes
impactados. Unidade, wheel/compatibilidade (quando integral), Chromium
desktop/mobile em sequência. Sem dependência da instalação do runner LHS.

Cada tentativa guarda test.log, status.json e out/ (quando produzido)
em /state/runs/<sha>.<id>/. O status global é o último resultado concluído,
não um indicador de execução em andamento. Conferir sempre o SHA.
A falha mantém last-green intacto, e a execução não repete automaticamente
o mesmo SHA: não desperdiçar a VPS em um teste determinístico falho.

    docker compose exec -T ci /usr/local/bin/a7-vps-ci --retry
    docker compose exec -T ci /usr/local/bin/a7-vps-ci --offline

Se outra execução estiver ativa, a trava impede concorrência (exit 75).
O serviço é sequencial, timeout de três horas por tentativa. Resultados
de mais de sete dias são removidos após uma nova tentativa. Acompanhar
disco, RAM e duração no primeiro teste real. Se Git falhar, nenhum novo
resultado é marcado verde; o último status continua com seu SHA antigo.
Uma reescrita não fast-forward da main exige intervenção explícita.
Para parar apenas esse CI: docker compose stop ci. Preservar o volume.

## Aceite

- Teste isolado de infraestrutura: bash smoke-poller.sh (usa um repositório
  descartável e checker simulado, não equivale aos testes do A7).
- Construir a imagem na VPS, iniciar o serviço e verificar o status SHA
  real da main. Conferir logs de unidade, browser e wheel quando aplicável.
- Demonstrar uma execução real sem depender do GitHub Actions e guardar
  evidência por SHA; somente então marcar a instalação homologada.
- Não alterar jogos nem publicar assets neste serviço.

Limites conhecidos: build/imagem e suítes reais ainda não foram homologados
na VPS. O smoke local exercita apenas a orquestração. Esta infraestrutura
não publica checks no GitHub e não contorna proteções de branch; a evidência
fica no volume próprio. Após migração do LHS, adaptar a compatibilidade
legada junto com o workflow original, sem remover testes silenciosamente.
