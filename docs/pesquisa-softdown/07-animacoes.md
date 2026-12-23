# Terranium por dentro de cada ciclo

[Índice](README.md) · [História de 2d2](05-terranium.md)

Na revisão `a2ad28e6acec3e905d36a331c7b7a47dde54464c`, os diretórios walk e ride contêm **136 PNGs e 17 manifestos**. Os 17 arquivos JSON apontam para 134 quadros. Todos os caminhos referenciados existem. Contando uma vez cada conteúdo Git, aparecem 126 imagens distintas entre as referências.

| Manifesto na revisão estudada | Quadros | FPS | Ciclo nominal (ms) | Escala inicial |
|---|---:|---:|---:|---:|
| [hero_01_mounted_ride_e.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/e/hero_01_mounted_ride_e.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_n.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/n/hero_01_mounted_ride_n.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_ne.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/ne/hero_01_mounted_ride_ne.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_nw.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/nw/hero_01_mounted_ride_nw.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_s.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/s/hero_01_mounted_ride_s.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_se.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/se/hero_01_mounted_ride_se.json) | 8 | 10 | 800 | 1 |
| [hero_01_mounted_ride_sw.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw.json) | 8 | 8 | 1000 | 1 |
| [hero_01_mounted_ride_w.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w.json) | 8 | 8 | 1000 | 1 |
| [hero_01_on_foot_walk_e.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/on_foot/walk/e/hero_01_on_foot_walk_e.json) | 8 | 8 | 1000 | 0.25 |
| [hero_01_on_foot_walk_n.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/on_foot/walk/n/hero_01_on_foot_walk_n.json) | 6 | 8 | 750 | 0.25 |
| [hero_01_on_foot_walk_s.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/on_foot/walk/s/hero_01_on_foot_walk_s.json) | 8 | 8 | 1000 | 0.25 |
| [hero_01_on_foot_walk_w.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/on_foot/walk/w/hero_01_on_foot_walk_w.json) | 8 | 8 | 1000 | 0.25 |
| [giants_01_ferruria_01_walk_e.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/creatures/giants/ferruria_01/walk/e/giants_01_ferruria_01_walk_e.json) | 8 | 8 | 1000 | 0.15 |
| [giants_01_ferruria_01_walk_n.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/creatures/giants/ferruria_01/walk/n/giants_01_ferruria_01_walk_n.json) | 8 | 8 | 1000 | 0.15 |
| [giants_01_ferruria_01_walk_s.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/creatures/giants/ferruria_01/walk/s/giants_01_ferruria_01_walk_s.json) | 8 | 8 | 1000 | 0.15 |
| [giants_01_ferruria_walk_s.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/creatures/giants/ferruria_01/walk/s/giants_01_ferruria_walk_s.json) | 8 | 8 | 1000 | 0.15 |
| [giants_01_ferruria_01_walk_w.json](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/creatures/giants/ferruria_01/walk/w/giants_01_ferruria_01_walk_w.json) | 8 | 8 | 1000 | 0.15 |

## Por que os três totais diferem?

1. **Norte a pé.** Os [dados de 26/08](https://github.com/Softdown-prog/2d2/blob/bc813cd4839067099af5aa4110a82b105a57e8fd/assets/characters/hero_01/on_foot/walk/n/hero_01_on_foot_walk_n.json) e os [de 28/08](https://github.com/Softdown-prog/2d2/blob/098ab91a53ee551137ce9e7dedca5463ff93fcb7/assets/characters/hero_01/on_foot/walk/n/hero_01_on_foot_walk_n.json) declaram oito quadros a 8 fps. A partir de 29/08, a lista termina no sexto, embora 07 e 08 permaneçam na pasta. À velocidade base, a volta passa de 1.000 para 750 ms. A causa da edição permanece aberta.
2. **Oeste e sudoeste montados.** Os oito pares de arquivos têm o mesmo identificador de conteúdo na mesma ordem. Há dois caminhos para cada imagem. Isso explica a diferença entre 134 referências e 126 conteúdos. Apenas uma revisão visual poderia dizer se o reaproveitamento atende ao objetivo artístico.
3. **Ferrúria.** Existem duas séries sul, uma com e outra sem o sufixo 01 após ferruria no nome do arquivo. Os oito pares correspondentes diferem. A tabela inclui ambas e não presume qual foi escolhida no jogo.
4. **Sudeste montado.** O manifesto indica 10 fps desde a primeira importação. Seus oito quadros percorrem o ciclo nominal em 800 ms. É possível testar a transição para leste, onde a duração é de 1.000 ms, mantendo a velocidade de reprodução fixa.

## Conferência quadro a quadro da montaria

| Quadro | Oeste | Sudoeste | Blob comum |
|---|---|---|---|
| 1 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_01.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_01.png) | `58a780cf8a2a734e554531a0cde7e43c73b6d289` |
| 2 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_02.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_02.png) | `effaa99eb62a221e022baf9ce215ece9adeb60b4` |
| 3 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_03.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_03.png) | `58fdac0b48ff7788f893a6b2cde6b85f376b3dd5` |
| 4 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_04.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_04.png) | `831322b3835d58d01893404b9c4c31f3d36c58c6` |
| 5 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_05.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_05.png) | `99eb7492977ccac3a58101c2daff97e00751cceb` |
| 6 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_06.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_06.png) | `a2c99af07562fa816746cebfc905edb480c96502` |
| 7 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_07.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_07.png) | `37e37d4f30d787d09e5b0c4c785203c92eb4ae3f` |
| 8 | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/w/hero_01_mounted_ride_w_08.png) | [PNG](https://github.com/Softdown-prog/2d2/blob/a2ad28e6acec3e905d36a331c7b7a47dde54464c/assets/characters/hero_01/mounted/ride/sw/hero_01_mounted_ride_sw_08.png) | `99ebac0880a55f345c22bcc63d2f44ac551eb50d` |

Para reproduzir a contagem, filtre os blobs JSON em diretórios walk e ride, resolva cada campo file em relação ao diretório do manifesto e compare o SHA de cada PNG na árvore. O ciclo nominal usa quadros divididos por fps. O animador também aplica uma taxa de reprodução. Os valores acima não são medições de desempenho do PC.
