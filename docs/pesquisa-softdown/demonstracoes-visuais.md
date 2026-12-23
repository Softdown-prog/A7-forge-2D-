# Demonstrações visuais e receitas originais

**22/12/2026** · Softdown

[Índice](README.md) · [Diário técnico](diario-dot.md) · [Ferramentas de movimentação](movimentacao-personagens.md) · [SoftVideo](softvideo.md)

Os exemplos abaixo permitem examinar resultados da pesquisa sem percorrer todos os arquivos. Links de imagens e código apontam para a revisão de integração, preservando a origem de cada asset. As prévias privadas entregues no chat não foram republicadas.

## 1. Caminhada em quatro direções · Verme da Areia Carniceiro

**13/12/2026, 18h07 de Brasília.** A caminhada foi renderizada no CH Blender em 12 quadros por direção, sem espelhamento, com ondulação da carapaça. A sessão registra visualização em GIF antes da integração e preservação de combate, escavação e saque.

- [Abrir a folha PNG original](https://github.com/Softdown-prog/Terrania/blob/10faeef21dc602739c255a07778e2d02002ac89c/public/creatures/carrion-sandworm.png)
- [Receita JSON](https://github.com/Softdown-prog/Terrania/blob/10faeef21dc602739c255a07778e2d02002ac89c/scripts/sprites3d/recipes/carrion-sandworm.recipe.json)
- [Modelo procedural Python](https://github.com/Softdown-prog/Terrania/blob/10faeef21dc602739c255a07778e2d02002ac89c/scripts/sprites3d/south/carrion_sandworm.py)
- [Commit de integração](https://github.com/Softdown-prog/Terrania/commit/10faeef21dc602739c255a07778e2d02002ac89c)

## 2. Personagem humanoide · Elfo Patrulheiro do Oásis

**14/12/2026, 23h35 de Brasília.** O relatório contemporâneo registra 12 quadros por direção, perfis independentes e leitura no tamanho real do jogo. A revisão entrou na main, mas o site inicialmente devolveu 404 para o sprite; a [publicação #285](https://github.com/Softdown-prog/Terrania/actions/runs/49451839470) foi registrada posteriormente como a rodada que resolveu essa diferença.

- [Folha PNG original](https://github.com/Softdown-prog/Terrania/blob/6f4938ea32bd351c59dd020ea3d6220163e7e4c0/public/creatures/oasis-elf.png)
- [Receita JSON](https://github.com/Softdown-prog/Terrania/blob/6f4938ea32bd351c59dd020ea3d6220163e7e4c0/scripts/sprites3d/recipes/oasis-elf.recipe.json)
- [Modelo procedural Python](https://github.com/Softdown-prog/Terrania/blob/6f4938ea32bd351c59dd020ea3d6220163e7e4c0/scripts/sprites3d/south/oasis_elf.py)
- [Commit de integração](https://github.com/Softdown-prog/Terrania/commit/6f4938ea32bd351c59dd020ea3d6220163e7e4c0)

## 3. Asset composto · Urso das Cavernas

**16/12/2026, 23h08 de Brasília.** Um ciclo de oito direções com repouso e doze fases por vista, 104 quadros; o cavaleiro permanece separado e alinhado à sela. O pacote é especialmente útil por ligar modelo, pedido, geometria, revisão, render e teste de navegador.

- [Spritesheet de 13 × 8 células](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/public/mounts/cavern-bear.png)
- [Modelo procedural](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/mounts/models/cavern-bear/cavern_bear.py) · [Receita](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/mounts/recipes/cavern-bear.recipe.json)
- [Relatório de produção com 104 quadros](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/mounts/provenance/cavern-bear.json) · [Revisão de prévia](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/scripts/sprites3d/mounts/reviews/cavern-bear.preview-002.json)
- [Teste de navegador](https://github.com/Softdown-prog/Terrania/blob/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6/tests/browser/mount-cavern-bear-sprites.spec.ts) · [Commit de integração](https://github.com/Softdown-prog/Terrania/commit/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6)

## 4. Vídeo de pesquisa · Do protótipo ao jogo

**12/12/2026, 17h37 de Brasília.** Entrega de vídeo de 38 segundos, formato vertical, textos em português e trilha original. Reúne os experimentos de Golem no Studio 2D, pirata no CH Blender, cenas do Terrania e Motion Lab, exportados via SoftVideo Engine. A mensagem original foi localizada; o anexo não apareceu disponível na Biblioteca na consulta de 22/12 depois da limpeza. A Softdown relata manter o MP4 salvo. O arquivo não foi reconstituído nem substituído por uma montagem fictícia.

[Histórico técnico do motor de vídeo](softvideo.md) · [Capítulo do diário](diario-dot.md#5-resultados-em-m%C3%ADdias)

## Observação

Os três commits e os respectivos caminhos de assets foram conferidos na consulta. Esta página é um índice visual dos arquivos originais, sem reexecutar renderizações ou testes.
