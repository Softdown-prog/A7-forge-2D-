# Importação de referências 2D — A7_REFERENCE_LAYOUT_V1

O extrator usa Pillow e processamento determinístico de pixels, sem modelos de IA.
É independente de jogo e não renderiza nem cria um rig 3D.

A partir de tools/visitor_forge_2d, com o pacote instalado:

```sh
python -m visitor_forge_2d.reference_extract --image /caminho/referencia.jpg --layout projects/terrania/hydra/reference.layout.json --output /caminho/novo-diretorio
```

O layout define as caixas em coordenadas absolutas (x0,y0,x1,y1 exclusivos à direita/baixo),
ações e índices explícitos, distância RGB mínima do fundo (threshold), área mínima por
componente conectado e margem para ignorar linhas de grade. Não detecta a grade automaticamente.
Imagens com transparência usam alfa >=128; imagens opacas usam a mediana RGB da borda interna.
O diretório de saída precisa não existir. A ferramenta arquiva os bytes originais em
source.image, o layout, máscaras PNG por quadro e reference.json com hash SHA-256,
dimensões, limites locais, área, paleta quantizada e assinatura 24x24 hexadecimal.
Bits da assinatura seguem ordem de linhas, do mais significativo ao menos significativo;
cada bit indica ocupação >=25% na redução BOX da máscara.

A paleta inclui iluminação/sombras da imagem e não é a cor base real do material 3D.
Sombras parecidas com o fundo, efeitos isolados e objetos encostados à borda podem ser perdidos.
As máscaras são aproximações, exigem inspeção, e não recuperam profundidade nem articulações ocultas.
Próximos passos: refinamento de máscara, marcação anatômica 2D explícita e comparação projetada
com as receitas; nunca inventar um rig como se tivesse sido medido.

## Piloto Hydra

reference.layout.json e reference.summary.json preservam o layout e as medições dos
32 quadros reais da imagem de 1536x864, com as 32 assinaturas de ocupação, uma por quadro.
O arquivo original e as máscaras completas foram extraídos localmente; não foram
publicados no Git nesta operação. O resumo não substitui a imagem original.
Não confundir as dimensões da referência com a escala final do jogo. Nenhuma renderização 3D.

## Contorno e esqueleto 2D

```sh
python -m visitor_forge_2d.reference_shape --report projects/terrania/hydra/reference.summary.json --output /tmp/hydra_shape.json
```

A análise aceita o relatório completo ou o resumo versionado, exige todas as assinaturas e gera A7_REFERENCE_SHAPE_V1 sem depender da imagem. Calcula contorno por vizinhança de quatro pixels, centroide, esqueleto por afinamento Zhang-Suen, terminais e candidatos a junção por vizinhança de oito pixels. Coordenadas na grade relativa da célula (24x24, X para direita, Y para baixo), não são pixels do jogo. Junções podem aparecer em grupos e ramos falsos podem surgir de buracos e da quantização; não são juntas anatômicas e não devem ser usados diretamente como rig. Próximo passo: pontos anatômicos explícitos, máscara em maior resolução e correspondência temporal.

## Máscaras detalhadas e marcos anatômicos

```sh
python -m visitor_forge_2d.reference_detail --directory /caminho/extracao --output /tmp/reference.detail.json
python -m visitor_forge_2d.reference_landmarks --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.json --output /tmp/reference.tracks.json
```

A7_REFERENCE_DETAIL_V1 conserva máscaras binárias de 64x64 (32 quadros no piloto), reamostradas das máscaras originais por BOX com ocupação mínima de 25%. Formato: bits por linha, MSB primeiro, zlib e base64, com SHA-256 da sequência descompactada e identidade dos quadros. A resolução não é a do jogo; a célula é normalizada em ambos os eixos. O pacote JSON da Hydra ocupa 8593 bytes; não contém o JPEG original nem cor por pixel. A validação limita a descompactação e confere o hash.

A7_REFERENCE_LANDMARKS_V1 registra sementes explícitas de autoria. As 11 posições iniciais da Hydra são estimativas visuais no primeiro idle, não juntas inferidas; a pata traseira oculta não foi marcada. Os rótulos left/right descrevem as posições visíveis na imagem. O rastreador genérico compara janelas locais por IoU, busca deslocamentos de até 5 células e exige escore >=0,65 e margem >=0,08 perante alternativas separadas. Estes limiares são heurísticos, não probabilidades. Perdas ou ambiguidades interrompem o seguimento; não há recuperação automática ou correspondência entre ações. O piloto idle gerou 11 observações manuais, 16 correspondências candidatas, 7 ambiguidades, 1 perda e 31 observações não rastreadas. Cabeças e pescoços ainda não são rastreados de modo confiável. Três patas visíveis mantiveram correspondências nos cinco passos, ainda sem validação visual independente.

Próxima etapa: pontos de ancoragem mais discriminativos (contornos, cor e textura local), revisão de correspondências, e comparação de proporções com o rig volumétrico. Não promover nem renderizar o modelo com base apenas nesses resultados.

## Aparência local — cor e textura

```sh
python -m visitor_forge_2d.reference_appearance --source /caminho/extracao/source.image --report /caminho/extracao/reference.json --detail projects/terrania/hydra/reference.detail.json --action idle --output /tmp/reference.appearance.idle.json
python -m visitor_forge_2d.reference_landmarks --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.json --appearance projects/terrania/hydra/reference.appearance.idle.json --output /tmp/reference.tracks.json
```

A7_REFERENCE_APPEARANCE_V1 preserva a aparência dos pixels de primeiro plano na grade 64x64 com uma paleta global de 16 cores sem dithering. A ordem dos índices é a ordem dos quadros e dos pixels (linha e coluna) das máscaras detalhadas. O pacote guarda hashes da fonte, máscaras e da concatenação paleta RGB + índices, com descompactação limitada. O arquivo versionado cobre seis frames idle e tem 6196 bytes; sem --action o extrator gera todos os quadros (32 no piloto). Não contém JPEG original nem resolução original.

O rastreador opcional pondera 35% IoU local, 45% diferença RGB e 20% diferenças de luminância entre vizinhos. A janela 9x9 busca +/-5 células; exige escore >=0,72, margem >=0,035 e verificação inversa com erro <=1 célula. Pesos e limiares experimentais; não são probabilidades. Regiões uniformes, oclusões, perdas e empates permanecem explícitos. O modo sem aparência continua disponível. Não há fallback silencioso se faltarem quadros de aparência.

Piloto idle (11 sementes manuais e 55 transições potenciais): máscara isolada 16 correspondências, 7 ambiguidades, 1 perda e 31 não rastreadas; aparência 41 correspondências, 2 ambiguidades, 1 perda e 11 não rastreadas. As três cabeças e três patas visíveis mantiveram correspondências nos cinco passos. Duas regiões do pescoço e a ponta da cauda ainda não completam o seguimento. Não há ground truth de trajetórias; os resultados são candidatos, não precisão anatômica. Seis testes locais (três novos e três anteriores) passaram. Nenhuma renderização. Antes de inferir rig, revisar manualmente os pontos e estender as sementes às demais ações.

## Recuperação limitada e cinco ações

```sh
python -m visitor_forge_2d.reference_landmarks --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.all.json --appearance projects/terrania/hydra/reference.appearance.json --max-gap 2 --output /tmp/hydra-tracks-all.json
```

O pacote de aparência completo (29251 bytes) contém os 32 quadros e preserva a paleta compartilhada, não o JPEG original. Foram marcadas 55 sementes (11 por ação, no primeiro quadro), estimativas visuais provisórias ajustadas à máscara, sem inferência anatômica. O modo opcional max-gap aceita 0..2 quadros perdidos, requer aparência e compara com a última correspondência válida usando o mesmo verificador inverso. Recuperações exigem escore >=0,80 e margem >=0,055, mantêm anchorIndex e status reacquired. Não preenche lacunas nem inventa pontos. O padrão 0 preserva interrupção após perda.

Resultados do piloto, sem recuperação versus com recuperação: idle 41 -> 51; walk 26 -> 45; attack 51 -> 58; hit 24 -> 26; death 2 -> 2. Total 144 -> 182 candidatos (165 correspondências consecutivas e 17 recuperações), em 297 observações potenciais além das 55 sementes. A morte segue limitada pela mudança brusca de pose e oclusão. A precisão anatômica não foi validada; não promover para rig nem renderizar a partir destes resultados. Oito testes locais dos módulos de detalhe, aparência e recuperação passaram; CI completo reservado para integração.

## Busca por similaridade e âncoras intermediárias

O modo experimental `--deform` requer aparência e mantém correspondências aceitas pelo rastreador anterior. Na falha, testa 12 hipóteses discretas de rotação/escala (0, +/-45, +/-90, 180 graus; escalas 0,8/1/1,25, subconjunto de combinações) e busca até 10 células na grade. Exige IoU >=0,60, escore >=0,80, margem >=0,055 e verificação inversa com erro <=1 célula. Não é deformação não rígida nem solver de oclusão. Os limiares são experimentais. A rotação de 90 graus com translação foi recuperada no teste sintético. Com as 55 sementes originais da Hydra, a busca adicional não aceitou nenhuma nova correspondência: 182 candidatos, sendo dois na morte, iguais ao modo anterior. Não afrouxar limiares para aumentar artificialmente a contagem.

`anchors` é um campo opcional de A7_REFERENCE_LANDMARKS_V1 (até 256 entradas). Cada entrada referencia uma semente existente e um quadro posterior da mesma ação, sem duplicatas. `status: manual` exige ponto dentro da máscara e reinicia o rastreamento. `status: unobservable` proíbe coordenadas e suspende o rastreamento até outra âncora manual. Não equivale à detecção automática de oclusão física.

```sh
python -m visitor_forge_2d.reference_landmarks --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.review.json --appearance projects/terrania/hydra/reference.appearance.json --max-gap 2 --deform --output /tmp/hydra-tracks-review.json
```

A revisão do piloto registra uma estimativa visual de âncora para o torso no segundo quadro de morte (índice 1), e seis identidades de cabeça/pescoço como não observáveis após a queda. São 30 observações explicitamente sem coordenadas. Na revisão, as duas correspondências automáticas anteriores da morte deixam de ser aceitas (zero novas correspondências automáticas); a âncora do torso não garante seguimento posterior. Mantém-se o arquivo original de sementes para comparação. Onze testes locais de detalhe, aparência, recuperação, similaridade e âncoras passaram. O CI completo, a validação anatômica independente e a reconstrução do rig continuam pendentes. Nenhuma renderização.

## Grafo de relações anatômicas 2D

`A7_REFERENCE_GRAPH_V1` define até 128 relações explícitas entre nomes de pontos. Cada relação usa a primeira observação manual simultânea dos dois pontos, por ação, como distância de referência. A faixa projetada é [max(0, distância*minRatio-slack), distância*maxRatio+slack]. Distâncias em células da grade normalizada 64x64, não comprimentos de ossos. Os limites são hipóteses do autor, não validação anatômica. Não há inferência de relações ocultas, ajuste de coordenadas, correção de rig ou realimentação do rastreador nesta etapa.

```sh
python -m visitor_forge_2d.reference_landmarks --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.review.json --appearance projects/terrania/hydra/reference.appearance.json --max-gap 2 --output /tmp/tracks-review.json
python -m visitor_forge_2d.reference_graph --tracks /tmp/tracks-review.json --graph projects/terrania/hydra/reference.graph.json --output /tmp/graph-review.json
```

O relatório A7_REFERENCE_GRAPH_REPORT_V1 classifica cada relação/quadro como within, outside ou unknown. Quando uma relação fica fora da faixa, sinaliza os dois extremos observados, separando candidatos automáticos de marcações manuais; não decide qual está errado. Um candidato não sinalizado não é um candidato aprovado: pode não ter nenhuma relação observável. Não preencher oclusões, não apagar entradas e não usar este relatório como autorização de promoção.

Piloto Hydra: 11 pontos, 10 relações declaradas manualmente (três pares cabeça/pescoço, três pescoços/tronco, tronco/cauda e três patas visíveis), 50 relações por ação e 320 verificações ao longo dos 32 quadros. Com as sementes revisadas, aparência e max-gap 2 (sem modo de similaridade), 147 verificações dentro dos limites, zero fora e 173 desconhecidas. Os 180 candidatos automáticos não foram sinalizados por estas regras, mas não foram validados visualmente. Três testes novos locais passaram, incluindo deslocamento sintético incompatível e ausência explícita de pontos. CI completo pendente. Próximo passo: usar relações observáveis para classificar hipóteses de correspondência antes de aceitar um ponto, com abstenção em ambiguidades. Nenhuma renderização.

## Refinamento guiado pelo grafo

```sh
python -m visitor_forge_2d.reference_guided --detail projects/terrania/hydra/reference.detail.json --annotations projects/terrania/hydra/reference.landmarks.review.json --appearance projects/terrania/hydra/reference.appearance.json --graph projects/terrania/hydra/reference.graph.json --output /tmp/guided.json
```

O módulo opcional aplica uma segunda passagem sobre o rastreamento original com aparência e max-gap 2. Procura apenas observações ausentes, ambíguas ou não rastreadas a até três quadros da última âncora original não sinalizada. Não altera marcações manuais, correspondências existentes nem intervalos não observáveis. Os vizinhos são observações originais disponíveis, não novas propostas; não há propagação recursiva. Filtra hipóteses de aparência pela faixa projetada de todas as relações disponíveis, exige ao menos um vizinho em cada sentido, escore >=0,80, margem >=0,055 e verificação inversa a até uma célula. A busca continua limitada a +/-5 células e não usa rotação/escala nesta etapa. Uma auditoria final rejeita propostas conflitantes; nenhuma coordenada é interpolada. O relatório A7_REFERENCE_GUIDANCE_V1 contabiliza propostas, rejeições e adições, sem aprovação artística.

No piloto Hydra, as 180 correspondências automáticas candidatas da referência revisada permanecem inalteradas; a busca não acrescentou nenhuma. As 147 relações dentro das faixas e 173 desconhecidas permanecem iguais. As tolerâncias projetadas são amplas e a ausência de vizinhos/ambiguidade visual limita a busca. Em teste sintético com duas regiões idênticas, a restrição anatômica resolveu a ambiguidade. Três novos testes locais passaram, incluindo proteção de oclusão e não mutação. O método não substitui anotação ou validação anatômica. CI completo e renderização pendentes.
