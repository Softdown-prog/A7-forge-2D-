# O que saiu do City Horizon e chegou ao Forge?

[Voltar ao caderno](README.md)

Na revisão de 24/09 [4a85051](https://github.com/Softdown-prog/City-horizon-/commit/4a850511043015d8f85f634c89f4cc656a4eb284), o City Horizon registra uma caminhada candidata em quatro direções. Em 01/10 [ecd77b1](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836), a cópia do Forge abre um caminho de desenvolvimento independente. O que atravessou essa separação?

Comparei as listas de arquivos alterados nesses dois commits (31 e 226 entradas). Encontrei **14 arquivos com o mesmo caminho e o mesmo blob Git**. O conjunto inclui nove poses, duas imagens mestre, uma prévia, o esquema do personagem e um teste do rig. A transferência preservou tanto material visual quanto regras para trabalhar com ele.

| Arquivo sob tools/visitor_forge_2d/ | Blob nas duas revisões |
|---|---|
| [art/concepts/visitor_male_01_directional_walk_preview.png](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/art/concepts/visitor_male_01_directional_walk_preview.png) | `d455e121cf8e2dcd95e7052927a0744e1f2f1b83` |
| [art/concepts/visitor_male_01_east_master.png](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/art/concepts/visitor_male_01_east_master.png) | `eec05e083b2331c33d411fafbf3f1259c81ee900` |
| [art/concepts/visitor_male_01_north_master.png](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/art/concepts/visitor_male_01_north_master.png) | `91d0f20cdfa726ef67e7dbb7e5e404b5aa896a6d` |
| [poses/concept/east_idle.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/east_idle.json) | `101a50c0a03823ca3d23e761e7c6b4fab7d235ba` |
| [poses/concept/east_walk_a.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/east_walk_a.json) | `125fa0fbd876e213e582f96867381728dcd04414` |
| [poses/concept/east_walk_b.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/east_walk_b.json) | `6929b2893c2791041dbf49e4e4797304ea55972b` |
| [poses/concept/north_idle.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/north_idle.json) | `5bfbf73f99ae38717aed5f0fe0fa20ef6dbba1b0` |
| [poses/concept/north_walk_a.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/north_walk_a.json) | `58af754ea9d02cfeb7cf42da0b7c33ef15798a77` |
| [poses/concept/north_walk_b.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/north_walk_b.json) | `ea2b8eea3485ba08b5098e03550a3482b9ae0fd4` |
| [poses/concept/west_idle.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/west_idle.json) | `d1659a9bfde64c3f1dbee659b3d6078120dfc1fc` |
| [poses/concept/west_walk_a.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/west_walk_a.json) | `6b75122e77c9f4d94f673d2519990ceeeae8412b` |
| [poses/concept/west_walk_b.json](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/poses/concept/west_walk_b.json) | `d94f69d5cbe414dfbc83c1535f22ec65475c30f1` |
| [src/](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/src/visitor_forge_2d/character/schema.py) | `d50148996889d79644e0e51b3117b4afc0cc42bf` |
| [tests/test_concept_rig.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/tests/test_concept_rig.py) | `21788309700f2ffb343192b2bf24ca896b5b9c53` |

## Como reproduzir

Consulte cada commit pela API GitHub em `GET /repos/{owner}/{repo}/commits/{sha}`. Percorra as páginas de arquivos, exclua remoções e compare os pares `(filename, sha)` de cada lista. Confira os caminhos na árvore da revisão para investigar renomeações ou alterações posteriores.

O recorte mede a interseção dos dois conjuntos de alterações. Arquivos intocados no primeiro commit ficam fora da conta. A ausência de poses sul nesta tabela, por exemplo, nada diz sobre a existência delas no projeto completo.
