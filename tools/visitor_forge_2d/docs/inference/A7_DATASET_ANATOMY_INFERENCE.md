# V5.0 — inferência neural de anatomia, experimental

O Dataset Forge V0.6.2 disponibiliza A7_ANATOMY_MLP_V1 e seu
decodificador de rig, mas ainda não possui executor independente
de inferência. Este adaptador temporário do Asset Forge executa
somente a arquitetura publicada (5 → 128 → 128 → 128, GELU e
Tanh) em NumPy, reutilizando features, GELU, máscara e reconstruct
do checkout fixado V0.6.2. Não importa PyTorch nem duplica treino.
Quando o upstream publicar inferência equivalente, migrar após
teste de paridade; não manter duas implementações desnecessárias.

São 16 ossos × 8 campos; 126 ativos, dois offsets de centro da
raiz são inativos. Carrega apenas report.json e weights.npz
selecionados explicitamente e verifica os dois hashes originais,
contrato vetorial, shapes e dtype float32, finitude, membros e
tamanhos do ZIP, sem pickle. Não lê corpus nem referências-alvo.
O relatório precisa ser experimental, de avaliação
held_out_proportion_families, com identidades de treino/validação
distintas e famílias oficiais separadas. Não altera os checkpoints.

## Uso offline

attributes.json:
```json
{"kind":"anatomy","category":"balanced","canvas":96,"view":"front"}
```

```sh
python -m visitor_forge_2d.dataset_anatomy_inference --attributes attributes.json --dataset-checkout /caminho/dataset-v062 --model-run /caminho/anatomy-run --report-sha HASH_REPORT --weights-sha HASH_WEIGHTS --output anatomy-out
```

Por padrão, abstém-se de extrapolar para família não presente
no treino. Para pesquisa explícita, --allow-extrapolation permite
predição sem alvos, registrando o domínio da família; não equivale
a avaliação de teste nem autorização de treino. Famílias compact
e long_limbed continuam reservadas nos splits upstream.
O parâmetro não abre arquivos de validação/teste.

A previsão preserva vetor normalizado, rig e hashes do modelo.
A V4.5 valida o rig, produz diagrama e frames, aceita opcionalmente
--pose e --appearance nos contratos existentes. Aparência não é
aprendida. Sem aparência, rig_only indica resultado de esqueleto,
não sprite. Com aparência explícita, contatos/raster são validados
pelo renderer original; review_required não é aprovação. Poses
inválidas e rejeições não recebem PNG candidato. Erro de integridade
retorna 2, bloqueio/rejeição 3, rig ou candidato experimental 0.

## Validação

Testes do handoff com fixtures e hashes. Teste opcional do backend
real usa pesos sintéticos nulos, não pesos de produção:
```sh
A7_ANATOMY_CHECKOUT=/caminho/dataset-v062 python -m pytest -q tools/visitor_forge_2d/tests/test_dataset_anatomy_inference.py
```
Ainda necessários: paridade numérica NumPy/PyTorch sobre pesos
reais; avaliação de rig fora do treino com protocolo congelado;
homologação raster e revisão artística. Não declarar qualidade
por cobertura de rig. Nenhum deploy ou promoção automática.
Próximo V5.1: contrato de aparência, roupas e equipamentos separado
da anatomia; depois vistas reais e animações.

Continuação: [aparência V5.1](../A7_DATASET_CHARACTER_APPEARANCE.md).
