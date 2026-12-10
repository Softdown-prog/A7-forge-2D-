# V4.0 — ponte de comandos Dataset Forge (experimental)

Compatibilidade inicial com A7_DRAW_COMMANDS_V1 do
[Dataset Forge V0.5.7](https://github.com/Softdown-prog/A7-dataset-/tree/07c21aedf68b0a136d6801fcc7b87812a4a19e72).
Aceita comandos de superfície ou objeto V1/V2 e delega validação
geométrica, materiais, contatos e renderização ao codec original.
Não transforma silenciosamente o campo de altura e a iluminação em
um gradiente CH_2D_SHAPE_RECIPE_V1: isso perderia informação. O
envelope A7_DATASET_BRIDGE_V1 mantém comandos e receita completos,
hashes e identidade do renderer. É um contrato experimental
externo, ainda não um componente nativo do catálogo.

## Uso CPU, offline

Preparar explicitamente um checkout confiável e limpo da revisão
acima, instalar requirements.txt do Dataset Forge no mesmo ambiente
Python que o Asset Forge. Não é necessário PyTorch. O bridge não
clona, instala dependências, executa treino ou lê pesos. A execução
usa subprocesso Python isolado de PYTHONPATH, mas NÃO é sandbox de
segurança; só usar checkout confiável. A revisão é verificada antes
e depois da renderização; não aceitar branch móvel nem arquivos
locais modificados.

Obter commands.json do exportador/inferência V0.5.6+ ou gerar
explicitamente com a7_dataset.commands.encode(receita).
```sh
python -m visitor_forge_2d.dataset_bridge --commands commands.json --dataset-checkout /caminho/dataset-forge --output bridge-out
```
Para comparar com PNG original independente, fornecer ambos
--reference prediction.png --reference-sha HASH_SHA256_DO_PNG.
Comparar pixels RGBA exatos, igualdade dos bytes comprimidos e
métricas de silhueta. Uma diferença de cores é falha mesmo com IoU
1. Sem PNG externo, não declarar paridade. Se pixels diferirem,
status reference_mismatch, diagnóstico e código 3, sem candidate.png.
Outros erros retornam 2. Saída em diretório novo.

O roundtrip decode/encode exige comandos canônicos sem perdas;
a validação upstream rejeita operações inválidas, partes
desconectadas e contatos inconsistentes. Não há clamp, fallback ou
adaptação manual. PNG é renderizado novamente, não copiado.

## Testes e limites

O CI rápido testa o contrato da ponte e paridade/erros com fixtures
sintéticas sem dependência externa. Para executar o teste integrado
real, disponibilizar checkout fixado e dependências:
```sh
A7_DATASET_CHECKOUT=/caminho/dataset-forge python -m pytest -q tools/visitor_forge_2d/tests/test_dataset_bridge.py
```
A repetição do renderer mede reprodutibilidade, não valida
independentemente aprendizado, qualidade artística ou transferência
para assets reais. Nenhum dado de teste é adicionado ao treino.
O bridge não recebe pesos nem exporta para o runtime de produção.
Próximo passo V4.1: consumir o resultado de inferência versionado,
preservar proveniência do modelo e rejeições, com autorização
explícita de avaliação; conversão para primitivas nativas exige
comparação de render e não pode perder parâmetros silenciosamente.

Continuação: [inferência neural V4.1](A7_DATASET_INFERENCE.md).
