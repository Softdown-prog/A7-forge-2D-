# geometry_volume

Geometria e prévia volumétrica opcionais: não confundir com o desenhador procedural 2D solicitado pelo proprietário.

## Módulos desta pasta

- [`volume_branching.py`](volume_branching.py) — importação pública `visitor_forge_2d.volume_branching`.
- [`volume_curved_geometry.py`](volume_curved_geometry.py) — importação pública `visitor_forge_2d.volume_curved_geometry`.
- [`volume_design_form.py`](volume_design_form.py) — importação pública `visitor_forge_2d.volume_design_form`.
- [`volume_faceted.py`](volume_faceted.py) — importação pública `visitor_forge_2d.volume_faceted`.
- [`volume_game_scale.py`](volume_game_scale.py) — importação pública `visitor_forge_2d.volume_game_scale`.
- [`volume_geometry.py`](volume_geometry.py) — importação pública `visitor_forge_2d.volume_geometry`.
- [`volume_nautical.py`](volume_nautical.py) — importação pública `visitor_forge_2d.volume_nautical`.
- [`volume_organic.py`](volume_organic.py) — importação pública `visitor_forge_2d.volume_organic`.
- [`volume_polygon_geometry.py`](volume_polygon_geometry.py) — importação pública `visitor_forge_2d.volume_polygon_geometry`.
- [`volume_timber.py`](volume_timber.py) — importação pública `visitor_forge_2d.volume_timber`.
- [`volume_types.py`](volume_types.py) — importação pública `visitor_forge_2d.volume_types`.
- [`volume_validation.py`](volume_validation.py) — importação pública `visitor_forge_2d.volume_validation`.
- [`volumetric.py`](volumetric.py) — importação pública `visitor_forge_2d.volumetric`.

## Documentação relacionada

- [A7_VOLUMETRIC_V1.md](../../../docs/A7_VOLUMETRIC_V1.md)
- [A7_DESIGN_FORM.md](../../../docs/A7_DESIGN_FORM.md)

Use os imports públicos acima; a pasta física não cria outro namespace de execução. Para comandos e testes, veja [índice de agentes](../../../../../docs/INDEX.md).

- [orthographic_geometry.py](orthographic_geometry.py) e [orthographic_verifier.py](orthographic_verifier.py) — [Lote 004, projeção ortográfica](../../../docs/A7_ORTHOGRAPHIC_VERIFICATION.md), auxiliar 2D.

- [semantic_assembly.py](semantic_assembly.py) e [assembly_verifier.py](assembly_verifier.py) — [Lote 005, composição semântica](../../../docs/A7_ASSEMBLY_VERIFICATION.md), receitas 2D e projeção opcional.
