# Verificador determinístico — Lote 002

Este trabalho não treina modelos, não altera os treinadores ou o piloto do arco e não usa o corpus de fundamentos. Na main de referência o antigo motor 2D genérico completo não está ativo; foi acrescentada uma extensão vetorial pequena e independente ao core do A7, `core/canvas_geometry.py`. A função `solve(input)` aceita apenas a forma de origem e operação/parâmetros; não recebe alvo, medidas, seed, ID ou dados do treino. O verificador compara a saída somente depois do cálculo. Para receitas futuras, `transform_program(matrix, program)` preserva comandos explícitos moveTo, lineTo, quadraticCurveTo, bezierCurveTo e closePath; não suporta arc, ellipse, preenchimentos booleanos ou detecção de vãos.

## Reprodução CPU

Baixe o ZIP original [da execução 48683633438](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48683633438), artefato 16473068851, sem recomprimir. Alternativamente com GitHub CLI autenticado: `gh api repos/Softdown-prog/A7-dataset-/actions/artifacts/16473068851/zip > lote002.zip`. A partir da raiz de um checkout deste PR:

```sh
export PYTHONPATH=tools/visitor_forge_2d/src
export A7_TRANSFORM_ARTIFACT="$PWD/lote002.zip"
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_transform_verifier.py -v
python3 -m visitor_forge_2d.transform_verifier --artifact "$A7_TRANSFORM_ARTIFACT" --report lote002-report.json
```

O cálculo e verificação usam stdlib, sem GPU, NumPy, treino, render ou rede. Use o ambiente do pacote A7 com a dependência Pillow já existente (importada por core/__init__.py). Código de saída 0: todos passaram; 1: falhas geométricas com relatório por operação e ID; 2: corpus recusado/erro de entrada. O relatório não sobrescreve arquivo existente. Teste com ZIP é pulado explicitamente se a variável de ambiente não estiver presente; não equivale à homologação oficial.

Revisão geradora: 46a4f2d20388be705703b5682261e9d78aedd88b. SHA-256 ZIP ac994a1f13baaebe84169b9495f4ea75ce328cb5d6c6a91d856dc2f41ed0ed1a, corpus ca86099dc42d8e8a5246bd9acd8723e2f6a1818c242ec81c32bd08905abd9dd3. Verifica contrato A7_TRANSFORM_CORPUS_V1 e A7_TRANSFORM_SAMPLE_V1, revisão, hashes, request, flags, manifesto, contagem, agenda de famílias/seeds, proveniência e IDs canônicos. Os 800 registros de treino são lidos exclusivamente para integridade e deduplicação; somente os 200 de validação são calculados. Grupos 2001–2004 e 9201 disjuntos; 1000 IDs e 1000 entradas únicas. Sem alegar ausência de similaridade ou generalização OOD.

Matriz Canvas [a,b,c,d,e,f], coordenadas normalizadas Y para baixo, radianos. Composição second @ first; área orientada escala por determinante; inversa, comprimentos rígidos e reflexão involutiva. Subdivisão de Casteljau; verificação por Bernstein em sete valores de u por lado, junção e derivadas reparametrizadas por t e 1-t, também contra a derivada original. Tolerância absoluta por componente 1e-10 (inclui matriz, áreas, controles e medidas), estrutura e comandos exatos; determinante com módulo <= 1e-10 rejeitado. Nenhuma tolerância raster ou arredondamento artificial.

## Evidência real — Python 3.13.5 em CPU

ZIP baixado do artefato original, SHA-256 conferido; 200/200 aprovados, zero falhas. Seis testes locais aprovados em 0,292 s com os arquivos originais de inicialização do pacote e exporter (Pillow 12.3.0), incluindo execução integral, corrupção do ZIP, alvo alterado e injeção de erro de translação: 20 falhas atribuídas somente à translação e 200 chamadas ao solver (não 1000). Sem CI integral/manual A7 acionado. Blobs locais testados: core edbc1fdc9d9ff45e2666c56e4091f712ddc2d990, verificador 375bfef4070b4b9769ac4c4867286253c3602132, testes 6a2791d95ab97943628f1cbb24b68277e8f4de56.

| Operação | Aprovados | Maior erro absoluto contra alvo |
|---|---:|---:|
| translate | 20/20 | 0 |
| rotate | 20/20 | 0 |
| uniform_scale | 20/20 | 0 |
| anisotropic_scale | 20/20 | 0 |
| reflect | 20/20 | 2,7755575615628914e-16 |
| shear | 20/20 | 0 |
| compose | 20/20 | 0 |
| inverse | 20/20 | 2,220446049250313e-16 |
| quadratic_split | 20/20 | 1,1102230246251565e-16 |
| cubic_split | 20/20 | 2,220446049250313e-16 |

Maior erro em todos os checks: 1,4432899320127035e-15 (medidas da subdivisão quadrática); junção posicional 0 nos dois tipos, maior erro de tangente 1,27675647831893e-15. Hashes de splits: treino de9eb614787d1c434cf81425f577481234d5959c508dedff03f2a57a21e0e546, validação 063beaadca45c9fea75d9449416b54e269a490705f086fd05dc3ea00c8c09d68.

O resultado é equivalência numérica neste lote, não aprendizado nem aprovação visual. A verificação de componentes do arco, conectividade, vão livre e área de formas compostas exige adaptação posterior ao contrato do piloto. Sem deploy, alterações de VPS, promoção de pesos ou reativação de workflows.


## Consolidação do PR #209 (auditoria opcional do treino)

O PR #208 já entregou o core canônico e o verificador oficial do Lote 002.
O #209 havia desenvolvido um solver independente para o mesmo contrato,
com 1.000/1.000 cálculos aprovados e sete testes focados na revisão histórica
[395fdfb](https://github.com/Softdown-prog/A7-forge-2D-/tree/395fdfb8bc2d5bd720b108b2b759186002889161).
Essa evidência permanece no histórico, sem duplicar a implementação na main.
A integração preserva o default (somente 200 cálculos em validation);
a opção explícita abaixo acrescenta a auditoria matemática dos 800 registros
train e mantém métricas e falhas separadas em train_audit. Não há ajuste.
O resultado de validation continua nos campos passed/failed/operations.
O código de saída 1 também cobre falhas do treino se a opção for utilizada.

```sh
python3 -m visitor_forge_2d.transform_verifier --artifact "$A7_TRANSFORM_ARTIFACT" --audit-train --report lote002-full-audit.json
```

A execução histórica do #209 não homologa automaticamente esta consolidação.
Os testes adicionais e a auditoria consolidada devem ser executados com o
ZIP oficial antes da aprovação. Sem alteração de runtime ou Dataset.
