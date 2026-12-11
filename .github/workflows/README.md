# workflows

Workflows GitHub Actions para motor, browser, áudio e runner. Preserve os contratos de seleção e segurança.

## Workflows por responsabilidade (18)

| Workflow | Responsabilidade |
|---|---|
| [a7-audio-lab-smoke.yml](a7-audio-lab-smoke.yml) | Áudio |
| [a7-character-pilot-smoke.yml](a7-character-pilot-smoke.yml) | Piloto de personagem e Dataset |
| [a7-dataset-character-parity.yml](a7-dataset-character-parity.yml) | Paridade de modelos Dataset |
| [a7-dev-pool.yml](a7-dev-pool.yml) | Consulta de contexto autorizada via issue |
| [a7-operator-vps.yml](a7-operator-vps.yml) | Coleta/treino do operador, manual, runner VPS existente |
| [a7-directional-review-smoke.yml](a7-directional-review-smoke.yml) | Revisão direcional Dataset |
| [a7-forge-2d-windows.yml](a7-forge-2d-windows.yml) | Diagnóstico Windows manual |
| [a7-runtime-release.yml](a7-runtime-release.yml) | Release autorizado, não validação geral |
| [a7-runtime-request.yml](a7-runtime-request.yml) | Solicitação operacional, não validação geral |
| [a7-runtime-validation.yml](a7-runtime-validation.yml) | Unittest e smoke Docker |
| [a7-terrania-inventory-inspect.yml](a7-terrania-inventory-inspect.yml) | Inspeção de fontes Terrania |
| [a7-terrania-south-batch.yml](a7-terrania-south-batch.yml) | Lote de diagnóstico Terrania |
| [a7-volumetric-browser.yml](a7-volumetric-browser.yml) | Playwright e preview volumétrico |
| [a7-vps-parallel-validation.yml](a7-vps-parallel-validation.yml) | Validação paralela de candidato |
| [draw_engine_v1.yml](draw_engine_v1.yml) | Suíte Forge e wheel |
| [lhs-runner-diagnostic.yml](lhs-runner-diagnostic.yml) | Diagnóstico runner |
| [lhs-runner-route.yml](lhs-runner-route.yml) | Roteamento reutilizável |
| [lhs-runner-validation.yml](lhs-runner-validation.yml) | Política runner |

[Validação por domínio](../../tools/visitor_forge_2d/ci/VALIDATION.md).

[Índice geral por responsabilidade](../../docs/INDEX.md) · [Inventário completo de arquivos](../../docs/FILE_INDEX.md)


## Pausa temporária de validação automática (10/12/2026)

Oito workflows A7 estão somente em workflow_dispatch por decisão do
proprietário. Testes e jobs preservados; a política anterior abaixo
não está ativa nesses workflows. Veja [restauração](../../docs/A7_CI_MANUAL_TEMPORARY.md).

## Modo de desenvolvimento rápido anterior (histórico)

- Draw Engine: push/PR executam compileall e testes selecionados. Módulos
  de composição 2D executam contratos da mesma família; novos módulos
  drawing_2d precisam de teste test_<módulo>.py para seleção reduzida.
  Alterações compartilhadas/desconhecidas ou testes ausentes conservam
  fallback para suíte completa. Documentação não amplia a seleção.
- Draw Engine manual (Actions > Validate A7 Draw Engine V2 > Run workflow):
  suíte completa, wheel portátil e compatibilidade legada.
- Browser preview: somente manual, suíte completa de Playwright e volumetria.
- Runtime validation: testes unitários automáticos apenas em alterações do
  runtime/workflow; build Docker e smoke instalado somente manual.
- Removidos os agendamentos semanais anteriores do motor e browser nesta
  fase temporária. Executar homologação completa em marcos relevantes
  e antes de liberar uma versão para uso; o workflow de release permanece
  inalterado, incluindo seus próprios testes e smoke Docker.
- Nenhum teste apagado; não alterar critérios científicos, runner ou VPS.
  Resultados focados não equivalem a homologação completa. Reavaliar
  tempos reais e reativar gatilhos completos após a fase experimental.
