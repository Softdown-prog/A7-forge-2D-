# workflows

Workflows GitHub Actions para motor, browser, áudio e runner. Preserve os contratos de seleção e segurança.

## Arquivos desta pasta

- [a7-audio-lab-smoke.yml](a7-audio-lab-smoke.yml)
- [a7-forge-2d-windows.yml](a7-forge-2d-windows.yml)
- [a7-runtime-release.yml](a7-runtime-release.yml)
- [a7-runtime-request.yml](a7-runtime-request.yml)
- [a7-runtime-validation.yml](a7-runtime-validation.yml)
- [a7-terrania-south-batch.yml](a7-terrania-south-batch.yml)
- [a7-volumetric-browser.yml](a7-volumetric-browser.yml)
- [a7-vps-parallel-validation.yml](a7-vps-parallel-validation.yml)
- [draw_engine_v1.yml](draw_engine_v1.yml)
- [lhs-runner-diagnostic.yml](lhs-runner-diagnostic.yml)
- [lhs-runner-route.yml](lhs-runner-route.yml)
- [lhs-runner-validation.yml](lhs-runner-validation.yml)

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
