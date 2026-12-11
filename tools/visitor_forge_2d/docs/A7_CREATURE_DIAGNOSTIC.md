# Diagnóstico de criaturas 2D — referências Terrania

## Experimento reproduzível

Base experimental PR #214 (depende do #213), não a main.
Compara as três referências apresentadas pelo proprietário: besouro de
cristal azul, aranha viscosa, fera quadrúpede de madeira/vinhas/flores.
Não inclui imagens originais no Git. Não usa modelo de imagem, Blender,
VPS, pesos ou geração automática de detalhes.

baseline: anatomical_contours.solve do Lote 007, famílias insect,
arachnid, quadruped, escala .45, multiplicadores de osso 1, deltas 0,
larguras .34. Render de caminhos Bézier reais por amostragem de 24 pontos
por segmento via Pillow. Sem normalização posterior de tamanho.
authored: composição de estudo com coordenadas, cores e ordem de camadas
escritas à mão; reutiliza disk/tube do Lote 007, adiciona polígonos e
elipses. Não é aprendizado, nem transferência de pose do rig para
os adornos. O clamp de raio a .44 do comprimento é apenas escolha da
receita diagnóstica, não correção de anatomia nem parte do solver.
As duas saídas são PNG RGBA 256x256 para inspeção, não sprites finais.

| Caso | Ossos | Contornos | Camadas autorais | Pixels alpha>0 baseline / autoral |
|---|---:|---:|---:|---:|
| besouro | 19 | 39 | 44 | 3194 / 17134 |
| aranha | 25 | 51 | 47 | 3428 / 17376 |
| fera vegetal | 17 | 35 | 44 | 3121 / 18851 |

Pixels não medem fidelidade. Execução local em cópia isolada com
inicializador vazio e Pillow 12.3.0 (pacote declara 13.0.0); duas
execuções, diff -qr sem diferenças. Não suíte integral. Aviso de
depreciação getdata em Pillow 12.3.0; homologar versão do pacote.
Blobs do rig e contorno coincidem com PR #214 (10ca69c e ac49f2b).
Nenhum peso carregado. Nenhuma arte aprovada. Os caminhos fechados
e contagem de ossos não implicam anatomia visual correta.

~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
python -m visitor_forge_2d.creature_diagnostic --output /data/review/creature-study-001
~~~

O diretório deve ser novo. Saídas: 6 PNG, 6 receitas JSON, report.json.
Não altera os geradores canônicos. Não promove nenhum asset.

## Roadmap de melhorias, em ordem

P0 — massa corporal e vista: o rig baseline parece um conjunto de
linhas grossas, sem cefalotórax, abdome ou tronco/cabeça lupinos.
Criar contrato genérico de massas vinculadas ao rig, pivôs e camadas
near/far; proporções editáveis; câmera 2D autoral. Testar 6/8/4 patas
identificadas, articulação sem perda de massa e silhueta legível a 96 px.
Não considerar membros ocultos como ausentes, nem espelhar vistas reais.

P1 — encaixes e contornos orgânicos: melhorar mandíbulas, garras,
placas, raízes, contornos afunilados e irregularidade controlada.
Contrato de socket/âncora local à parte, transformação junto com pose,
escala, oclusão e verificação de contato. Cristais no dorso, vinhas
envolvendo membros, flores/espinhos, gotas aderidas. Testar edição,
redimensionamento, movimento, interseções e clipping. Não colar adornos
em coordenadas absolutas de uma imagem.

P2 — materiais e acabamento 2D: reutilizar os treinadores de madeira,
folhagem, pedra onde compatíveis; acrescentar facetas e iluminação
coerente do cristal, placas de carapaça, brilho úmido e gotas,
casca com fibras e rachaduras orientadas pela forma. Separar máscara,
albedo, profundidade auxiliar, material e luz. Comparar analítico com
aprendido em dados separados, sem ganho presumido.

P3 — composição aprendida: dados com famílias e proporções retidas,
autoria parcial e saída Canvas editável; prever decisões realmente
ausentes (massa, layout, espaçamento e distribuição), nunca entregar
máscara-alvo, coordenadas completas ou seed como entrada. Baselines
procedural/linear; comparar encaixe, silhueta, diversidade, erro,
oclusão, rejeições. Se empatar, preservar regra padrão.

P4 — pipeline/revisão: render 2D integrado, quatro vistas reais,
consistência de paleta/partes e 2–3 frames quando aplicável; gate
visual humano a 96 px e exceções autorizadas. Sem promoção automática.
Repetir estes três casos em cada fase e registrar imagens/hash,
métricas e regressões. A montagem manual atual é somente referência
de capacidade das primitivas, não alvo de treino aprovado.

Prioridade imediata P0: sem anatomia de massa, um material melhor
só colore uma silhueta ruim. Coordenar contratos com Dataset Forge,
sem alterar o repositório do outro agente.
