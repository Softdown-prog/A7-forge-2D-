# Treino experimental de decisões geométricas de cajado

O contrato de entrada é `A7_STAFF_EDIT_EXAMPLE_V1` do A7 Dataset Forge.
Não substitui o treinador de inventários de trajetórias nem o Neural Core.
Este experimento aprende **qual tipo de edição escolher**: manter, mover
ou redimensionar o ornamento. Os valores exatos da edição continuam
calculáveis pelo resolvedor geométrico. Não treina um gerador de pixels.

```sh
PYTHONPATH=tools/visitor_forge_2d/src python -m visitor_forge_2d.staff_edit_training \
  --corpus /diretorio/privado/corpus --audit /diretorio/privado/run-report.json \
  --report-sha256 HASH_DO_RELATORIO --steps 200 --output /diretorio/privado/rodada-nova
```

Use Python com NumPy em CPU. O relatório da geração deve ter auditoria
integral e hash conferido por quem inicia o treino. O módulo lê e
verifica somente blocos de treino e validação definidos no plano; não
abre arquivos do teste reservado. Ajuste de pesos e normalização
enxergam apenas o treino. Cada passo é uma atualização do classificador
linear softmax. Não usa caminho, identificação, família, split nem
receita corrigida como atributos do modelo.

A saída contém pesos JSON e relatório com acurácia, erro antes/depois,
contagem de passos, hash de origem e a regra geométrica como
comparador. As respostas do próprio gerador são definidas por
geometria; igualar a regra **não demonstra ganho artístico ou capacidade
de editar um objeto geral**. Nenhum resultado é promovido.
