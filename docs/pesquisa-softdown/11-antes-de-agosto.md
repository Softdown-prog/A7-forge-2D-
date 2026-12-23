# Antes de agosto de 2026

[Índice](README.md) · [Registro de revisões](12-revisoes-ate-julho.csv) · [Terranium em agosto](05-terranium.md)

A fonte mais antiga localizada sobre jogos é uma configuração gráfica de novembro de 2024. Em abril de 2026 há código de gerenciamento de jogos DOS. Esses registros ampliam a história técnica da Softdown. A ligação direta dessas ferramentas com o desenvolvimento do Terranium permanece em aberto.

## 22 de novembro de 2024 · StartPCGame

Às 22h52 de Brasília, o [commit 411c087](https://github.com/Softdown-prog/StartPCGame-Scripts/commit/411c08733500f130f01def6c872c0c784e0bc988) registra um perfil de qualidade para Cities: Skylines 2. O arquivo declara resolução dinâmica com escala mínima 0,5 e filtro EdgeAdaptiveScaling. Também desliga o antialiasing e as nuvens volumétricas.

O registro permite identificar quais parâmetros foram ajustados. Faltam comparações de taxa de quadros, hardware e consumo para quantificar um eventual ganho. A data UTC aparece como 23/11, pois a gravação ocorreu às 01h52 UTC.

## 7 de junho de 2025 e 26 de abril de 2026 · DOSBox

O histórico do repositório Softdown-prog começa com [envios de junho](https://github.com/Softdown-prog/Softdown-prog/commit/41b81c2de8158102ce566f2f5372f8def2bbba43). Entre as sete revisões consultadas, a primeira árvore com [dosbox_manager.py](https://github.com/Softdown-prog/Softdown-prog/blob/7c35a9b4f19c9a32103bbfb7ea58e80bda570f7b/dosbox_manager.py) é a de 26/04 às 04h52. O módulo organiza perfis em JSON, inclui operações para cadastrar, alterar e remover jogos e contém uma função de execução por perfil.

Às 04h54, a [revisão seguinte](https://github.com/Softdown-prog/Softdown-prog/commit/f40691e9c4a6eabf73e2b77875fe6508d8b4fa52) removeu o ZIP do launcher. O módulo Python permaneceu com o mesmo identificador de conteúdo. Esse exemplo mostra por que é preciso consultar a árvore, além de ler o título do commit. Os horários registram envios, sem indicar quanto durou a sessão.

## Critério de seleção

O [registro de revisões](12-revisoes-ate-julho.csv) mantém os oito commits dos dois repositórios de jogos identificados neste recorte. A [consulta integral de 51 revisões](https://github.com/Softdown-prog/A7-forge-2D-/blob/59503a6e8d85216a65f4a2350809357ad9e073b1/docs/pesquisa-softdown/12-revisoes-ate-julho.csv) permanece no histórico para auditoria. As buscas não recuperaram sessões de chat contemporâneas anteriores a agosto.
