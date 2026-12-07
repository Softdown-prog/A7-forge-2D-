# A7 — piloto de detalhamento Canvas 2D

O módulo opcional effects.canvas_detail usa CanvasRenderingContext2D real
no Chromium por meio do Playwright. É uma etapa de authoring offline,
não uma dependência do jogo, do CH Blender ou do renderizador volumétrico.
Os módulos Python existentes e suas receitas permanecem intactos.

Pilotos: flecha com madeira, penas, amarrações, aço facetado e reflexo
animado; gelo com cristais facetados, crescimento escalonado, fragmentos
e onda de choque elíptica. Iteração inicial #147: tiro estilizado com
corpo sombreado, brilho e rastro; orbe mágico com núcleo luminoso,
filamentos orbitais e partículas periódicas. Iteração 2 (#147): contraste
metálico, brilho localizado, profundidade do núcleo e filamentos internos
recortados no orbe, sem alterar o tamanho, pivô ou direção. O teste no
Chromium compara também uma variante de cor e preservação do alfa.
Iteração 3 (#147): partículas com vidas escalonadas, dissipação progressiva,
trilhas orbitais curvas e intensidade por profundidade. O teste compara
as diferenças de alfa entre quadros e na transição final/inicial do loop.
A geometria e as partículas são determinísticas
por quadro, sem relógio ou aleatoriedade. Desenho em resolução linear 4x
e redução ao tamanho final. Iteração 4 (#147): tiros e orbes usam média
4x4 em luz linear ponderada pela cobertura alfa, evitando que cores de
pixels transparentes contaminem as bordas e preservando realces luminosos.
Flecha e gelo mantêm o filtro Canvas de alta qualidade anterior. O teste
Chromium cobre mistura de cores, transparência e limite de erro RGB565;
a qualidade artística ainda depende de aprovação humana.
Iteração 5 (#147): a redução de tiros e orbes ignora amostras com alfa
zero e calcula o deslocamento por linha. Testes com amostras opacas,
transparentes e semitransparentes comparam byte a byte com a versão 4.
O artefato de cada tiro/orbe inclui performance.json (tempo de geração,
bytes PNG, contagem alfa, estimativa dos buffers RGBA) e relatórios
performance-desktop.json e performance-mobile.json (decodificação,
submissão de desenho, quadros exibidos). Os tempos são informativos,
sem limiar instável de CI; não representam RAM real ou tempo de GPU.
O Pixel 7 é emulado. Mantidos o orçamento e a resolução, sem alterar
materiais, geometria, conversor RGB565 ou filtros da flecha e do gelo.

Reutiliza as receitas originais A7_PROJECTILE_V1 (arrow, shot, orb) e
A7_AREA_SPELL_V1 (frost). Mantém tamanho, duração, quantidade de quadros,
pivô e ordem de direções. A cobertura alfa pode mudar em relação à versão
Python (é uma nova arte), mas é idêntica entre RGBA e RGB565 da mesma versão.
O limite continua em 1 MB por spritesheet visual; RGB565 é uma simulação
de cores armazenada em PNG RGBA com alfa8. Não há promoção para runtime.
O mesmo navegador/versão deve ser usado para reproduzir os pixels; não se
promete identidade byte a byte entre plataformas distintas.

Instalação opcional na raiz do repo:

```sh
python -m pip install -e 'tools/visitor_forge_2d[canvas]'
python -m playwright install chromium
python -m visitor_forge_2d.effects.canvas_detail --recipe tools/visitor_forge_2d/examples/projectile_arrow.json --output out/arrow-canvas
python -m visitor_forge_2d.effects.canvas_detail --recipe tools/visitor_forge_2d/examples/area_spell_frost.json --output out/frost-canvas
```

CI: testes sem browser verificam o contrato; Playwright gera os quatro
pilotos, compara dimensões e transparência, valida o teto, decodifica e
reproduz os sprites em desktop e Pixel 7 emulado. Artefato
a7-browser-review/canvas-detail contém original, Canvas, PNG de comparação
e WebP animado (original à esquerda, Canvas à direita; primeira direção).
A aprovação artística é manual. A revisão visual detalhada e os refinamentos iterativos da issue #147
continuam pendentes. Não integrar com CH Blender nesta etapa.
