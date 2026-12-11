# a7_runtime — operação

O pacote executa a fila e os serviços; não é um modelo. CLI: [__main__.py](__main__.py).

- Fila e contrato: [queue.py](queue.py), [contract.py](contract.py).
- Worker e tarefas: [worker.py](worker.py), [tasks.py](tasks.py).
- Entrada e integração: [intake.py](intake.py), [github.py](github.py), [panel.py](panel.py).
- Artefatos e atualização: [artifact.py](artifact.py), [update.py](update.py).
- Drive: [drive/](drive/).
- IA: [neural_core/](neural_core/README.md), pasta física com nomes públicos preservados.

O worker ainda controla agenda, isolamento e subprocessos. A integração cruza a fronteira de código de propósito; esta reorganização não cria fila, contêiner ou serviço adicional. Estado, recibos, política de recursos e deployment não mudam. Consulte o [runbook operacional](../README.md).
