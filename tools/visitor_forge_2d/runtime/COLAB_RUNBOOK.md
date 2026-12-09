# Handoff neural CPU — VPS ↔ Colab (H1)

O Colab é um ambiente experimental complementar; a VPS permanece dona da
campanha. Não copiar SQLite vivo, não compartilhar credenciais do PostgreSQL
ou R2, não instalar TensorFlow, não enviar fontes privadas ao GitHub.
O formato JSON usa os mesmos pesos, descritores e SGD do motor V2.
O hash verifica integridade e vínculo, não autentica o autor.

## 1. Exportação administrativa na VPS

Apenas após homologar a versão V2, drenar/parar o worker, preservar o volume
e conferir backup anterior. Usar ambiente administrativo da mesma imagem,
mesmo volume e credenciais já autorizadas. O comando usa o lock exclusivo
do worker e recusa trabalho em curso. Não modifica limites ou serviços.

```sh
python -m a7_runtime.neural_exchange export --steps 480 --output /private/base.json
```

Campanha vazia: captura somente descritores via SELECT e exige 15 fontes
distintas. Campanha existente: congela exatamente os dados e pesos locais.
O teto externo é o menor entre 480 passos adicionais e o teto local.
Copiar base.json para uma pasta privada dedicada no Drive, sem publicá-lo.
O arquivo contém descritores derivados e hashes de fontes, portanto precisa
do mesmo cuidado de acesso dos demais dados do projeto.

## 2. Colab CPU

Montar o Drive com a interface normal do Colab. Usar checkout da revisão
aprovada que contém o módulo, sem executar conteúdo de fontes desconhecidas.
O treinamento offline requer apenas Python 3.11+; NumPy 2.2.6 é opcional.
Definir no notebook a variável PYTHONPATH para o caminho absoluto
tools/visitor_forge_2d/runtime do checkout, e OPENBLAS_NUM_THREADS=1,
OMP_NUM_THREADS=1. Não precisa de credenciais do banco nem de R2.

```sh
python -m a7_runtime.neural_exchange train --base /private/base.json --steps 10 --output /private/step-010.json
python -m a7_runtime.neural_exchange train --base /private/base.json --resume /private/step-010.json --steps 10 --output /private/step-020.json
```

Substituir /private pelo diretório montado no Drive e nomes pelos passos
reais; salvar um arquivo novo por fatia. Nunca sobrescrever; se desconectar,
usar o último candidato íntegro. Cada comando treina no máximo 10 passos
e verifica o resultado. O conjunto congelado não recebe novas fontes.
Sessões dependem das regras e disponibilidade do Colab; não usar mecanismos
para evitar desconexões. O notebook atual do DOT só é compatível se usar
este contrato e o mesmo motor, não um modelo arbitrário de TensorFlow.

## 3. Validação e importação

A VPS pode seguir aprendendo enquanto Colab roda, mas um candidato de base
antiga será recusado. Para incorporar uma campanha externa, planejar uma
janela explícita sem avanço local ou exportar novamente. Não fazer média
de pesos de campanhas divergentes.

```sh
python -m a7_runtime.neural_exchange inspect --base /private/base.json --candidate /private/step-020.json
# Somente após revisão explícita, worker parado/drenado, mesmo volume:
python -m a7_runtime.neural_exchange accept --base /private/base.json --candidate /private/step-020.json --accept-sha HASH_EXATO_DO_CANDIDATO
```

A inspeção recalcula MSE no backend Python puro, preserva baseline e
retenção, recusa piora no conjunto congelado, formato incorreto ou passos
fora do orçamento. Não comprova que o Colab executou a trajetória SGD,
não é avaliação independente por famílias nem certificação artística.
O operador confere a origem e escolhe explicitamente o hash. A aceitação
reverifica a base SQLite e, se vazia, o dataset atual do banco. Não
substitui campanhas avançadas ou divergentes. Registra o novo checkpoint
atomicamente e conserva o backup anterior; o agendador existente arquiva
o checkpoint pendente no R2 antes de avançar. Não é aprovação artística.
Não há sync automático do Drive nem alterações na VPS pelo GitHub.

## 4. Homologação

- Repetir exportação → treino CPU → inspeção em ambiente descartável.
- Confirmar interrupção/retomada pelo último arquivo íntegro.
- Rejeitar candidato obsoleto e verificar que cursor e pesos não mudaram.
- Confirmar backup R2 e novo microtreino na VPS depois de importar.
- Revisar métricas em referências reais e famílias independentes antes
  de ligar o motor à autoria 2D.
