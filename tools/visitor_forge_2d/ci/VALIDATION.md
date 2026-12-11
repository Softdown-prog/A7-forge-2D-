# Matriz de validação por responsabilidade — fase 07

Inventário da árvore Git 0aba165e8c8e8cbf4c3a8ebf44b26dd12cdb0b44. Quantidades são arquivos de teste, não resultados executados. O modo manual continua vigente; nenhuma mudança de gatilhos, permissões, runners ou critérios de aprovação. Os comandos abaixo são para checkout isolado, não serviços de produção.

| Suíte | Arquivos / entrada | Executor |
|---|---|---|
| Forge (IA, motor, referências, projetos, layout) | [162 arquivos](../tests/README.md) | pytest + extra neural |
| Browser | [23 arquivos](../tests_browser/README.md) | pytest + Playwright/Chromium |
| Runtime | 9 arquivos unittest + 4 scripts Python auxiliares e [smoke Docker](../runtime/tests/smoke.sh) | unittest, imagem instalada |
| Catálogo de assets | [test_inventory.py](../asset_catalog/test_inventory.py), [check_inventory.py](../asset_catalog/check_inventory.py) | unittest + Git |
| MCP | [manual e smoke A7](../../lhs-mcp/README.md) | Node 22+, node:test |
| Dev Pool | [test_dev_pool.py](../../a7_dev_pool/test_dev_pool.py) | unittest |
| Infraestrutura VPS | [runbook](vps/README.md) | shell, regressões fake-Docker, candidato isolado |
| Runner | [política e scripts](../../../scripts/ci/README.md) | runner isolado |
| Áudio | [Audio Lab](../../a7_audio_lab/README.md) | workflow próprio |

## Comandos locais (raiz do repositório)

```sh
python -m pip install -e 'tools/visitor_forge_2d[neural]' pytest
python -m pytest -q tools/visitor_forge_2d/tests
python -m unittest discover -s tools/visitor_forge_2d/asset_catalog -p 'test_*.py' -v
python tools/visitor_forge_2d/asset_catalog/check_inventory.py
node --test tools/lhs-mcp/*.test.mjs
node tools/lhs-mcp/a7-smoke.mjs
python -m unittest discover -s tools/a7_dev_pool -p 'test_*.py' -v
(cd tools/visitor_forge_2d/runtime && python -m unittest discover -s tests -v)
```

Browser, wheel, smoke Docker e ensaios de Dataset têm dependências e comandos próprios nos workflows. Não confundir teste com fixture sintética, revisão artística, treino, validação do corpus oficial ou aprovação de release. Não rodar workflow de release/request para homologar código.

## Runtime — arquivos
- [drive_smoke.py](../runtime/tests/drive_smoke.py)
- [neural_smoke.py](../runtime/tests/neural_smoke.py)
- [part_classifier_smoke.py](../runtime/tests/part_classifier_smoke.py)
- [service_probe.py](../runtime/tests/service_probe.py)
- [test_drive_queue.py](../runtime/tests/test_drive_queue.py)
- [test_native_neural.py](../runtime/tests/test_native_neural.py)
- [test_neural_backup.py](../runtime/tests/test_neural_backup.py)
- [test_neural_engine.py](../runtime/tests/test_neural_engine.py)
- [test_neural_exchange.py](../runtime/tests/test_neural_exchange.py)
- [test_neural_incremental.py](../runtime/tests/test_neural_incremental.py)
- [test_neural_layout.py](../runtime/tests/test_neural_layout.py)
- [test_organic_campaign.py](../runtime/tests/test_organic_campaign.py)
- [test_runtime.py](../runtime/tests/test_runtime.py)

## Seletor e dependências

- [select_tests.py](select_tests.py): grupos históricos explícitos; mudanças em learning/inference/catalog, desconhecidas, removidas ou compartilhadas mantêm fallback completo. Desenvolvimento focado não significa aprovação do browser, wheel ou runtime. O modo manual seleciona suíte completa.
- O pacote fixa Pillow 13.0.0 e extra neural NumPy 2.2.6. As suítes completas GitHub instalam o extra; a imagem candidata VPS inclui NumPy (precisa ser construída/homologada separadamente). Não atualizar imagem ativa ou rodar deploy por esta alteração.
- Catálogo de assets é validado explicitamente na suíte manual Forge e no caminho completo do script VPS, pois está fora da pasta tests/.
- [Política de CI manual](../../../docs/A7_CI_MANUAL_TEMPORARY.md) continua em vigor.

## Critério para fase 08

Registrar SHA testado, comando, exit code, contagens e limitações. Rodar suítes integrais, wheel fora do checkout, runtime Docker e smoke MCP. Não reativar gatilhos sem verificar a política do proprietário. Esta fase não afirma execução ou aprovação.
