# Mapa dos módulos Python

Ponto de entrada: [cli.py](cli.py), [__main__.py](__main__.py). A API pública e os comandos `python -m visitor_forge_2d.<módulo>` não mudam. As pastas são agrupamentos físicos explícitos, registrados no `__path__`; não importe pelo nome da pasta física, para evitar carregar o mesmo módulo duas vezes.

- [drawing_2d/](drawing_2d/README.md) — Composição e empacotamento 2D preservados; o desenhador 2D genérico histórico não está ativo nesta revisão. (37 módulos nesta revisão).
- [learning/](learning/README.md) — Treinamento, aprendizado supervisionado e campanhas CPU (8 módulos).
- [inference/](inference/README.md) — Inferência e integração com Dataset Forge, incluindo planejamento e correção (7 módulos).
- [geometry_volume/](geometry_volume/README.md) — Geometria e prévia volumétrica opcionais: não confundir com o desenhador procedural 2D solicitado pelo proprietário. (13 módulos).
- [materials_masks/](materials_masks/README.md) — Materiais, cores, máscaras e QA cromática do motor volumétrico. (6 módulos).
- [motion_rig/](motion_rig/README.md) — Rig, cinemática inversa, contato dos pés, skinning e animações volumétricas. (17 módulos).
- [reference_analysis/](reference_analysis/README.md) — Extração e comparação de referências 2D: formas, silhuetas, topologia, aparência, regiões e evidência de efeitos. (27 módulos).
- [project_tools/](project_tools/README.md) — Contratos, contexto, persistência, autoria, entrega e revisão de projetos. (7 módulos).
- [worker_tools/](worker_tools/README.md) — Workers, lote e catálogos de receitas e rigs; execução declarativa. (5 módulos).
- [core/](core/README.md) — desenho de formas legado e exportação.
- [effects/](effects/README.md) — efeitos 2D, Canvas, magias e projéteis.

[Índice geral](../../../../docs/INDEX.md)
