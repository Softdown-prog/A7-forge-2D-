# Runtime, CI e infraestrutura

Código operacional, não modelo de IA. O [núcleo neural](../../../tools/visitor_forge_2d/runtime/a7_runtime/neural_core/README.md) está em uma pasta física separada, ainda no mesmo runtime e descrito no [mapa de IA](../ai/README.md). Consulte o [mapa operacional do pacote](../../../tools/visitor_forge_2d/runtime/a7_runtime/README.md).

## Serviço e runbooks

- [README.md](../../../tools/visitor_forge_2d/runtime/README.md)
- [DRIVE_RUNBOOK.md](../../../tools/visitor_forge_2d/runtime/DRIVE_RUNBOOK.md)
- [Dockerfile](../../../tools/visitor_forge_2d/runtime/Dockerfile)
- [compose.yaml](../../../tools/visitor_forge_2d/runtime/compose.yaml)
- [compose.production.yaml](../../../tools/visitor_forge_2d/runtime/compose.production.yaml)
- [compose.drive.yaml](../../../tools/visitor_forge_2d/runtime/compose.drive.yaml)
- [runtime.env.example](../../../tools/visitor_forge_2d/runtime/runtime.env.example)

## Fila, tarefas e integração

- [__init__.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/__init__.py)
- [__main__.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/__main__.py)
- [artifact.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/artifact.py)
- [contract.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/contract.py)
- [github.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/github.py)
- [intake.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/intake.py)
- [panel.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/panel.py)
- [queue.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/queue.py)
- [tasks.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/tasks.py)
- [update.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/update.py)
- [worker.py](../../../tools/visitor_forge_2d/runtime/a7_runtime/worker.py)

## CI e ferramentas de operação

- [README.md](../../../.github/workflows/README.md)
- [A7_CI_MANUAL_TEMPORARY.md](../../A7_CI_MANUAL_TEMPORARY.md)
- [README.md](../../../scripts/ci/README.md)
- [README.md](../../../tools/visitor_forge_2d/ci/README.md)
- [README.md](../../../tools/visitor_forge_2d/ci/vps/README.md)
- [README.md](../../../tools/a7_dev_pool/README.md)
- [README.md](../../../tools/a7_audio_lab/README.md)

Não mudar VPS, credenciais, workflows, limites, volumes, caminhos de release ou política de CI como efeito colateral de reorganização. Testar imagem e serviço antes de mover código operacional.
