# Pirata Abissal V4 — estudo de materiais (#150)

Referência do proprietário: spritesheet Gemini com tricórnio, casaco escuro,
tentáculos, braço ciano luminoso e sabre; shader Blender com AO, Fresnel,
ColorRamp constante e emissão. Usada como direção artística, não como
atlas de produção. O arquivo fornecido não contém quatro vistas completas
nem transparência útil para integração direta.

Iteração 1: `volumetric_abyssal_pirate_04_material_study.json` reaproveita
a geometria V3 de 76 peças, com uma paleta independente. Ainda não é a
anatomia final do V4. A iluminação é opt-in por material:

- rimStrength (0..1), rimPower (1..8, default 3): termo aditivo
  colorido pela base, dependente de 1 − N·V; efeito de borda estilo
  Fresnel, não equação física de refração.
- shadowAmbient (0..1): reduz a luz ambiente pela visibilidade do mapa
  de sombras direcional existente. É aproximação artística, não AO
  hemisférica; não tem efeito com visibilidade 1.
- toneSteps (inteiro 2..16): quantiza a iluminação difusa+ambiente
  em faixas uniformes; especular, textura e emissão continuam separados.
  Não é uma ColorRamp de cores arbitrárias nem conversão RGB565.

Campos ausentes mantêm o comportamento antigo. O OBJ/MTL não transfere
esses parâmetros como nós Blender. Nenhuma alteração nas receitas V3,
rig, máscaras, efeitos, jogos ou CH Blender. O estudo não possui clips
ou máscaras V4 próprios; a próxima etapa redesenha anatomia e silhueta.

```sh
python -m visitor_forge_2d.volumetric --recipe tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04_material_study.json --output out/abyssal-study --size 96
python -m pytest -q tools/visitor_forge_2d/tests/test_volume_abyssal_materials.py
```

A regressão compara geometria e alfa nas quatro direções e valida
os limites dos parâmetros. Aprovação visual e orçamento completo de
animações ficam para etapas posteriores. RGB565 permanece no exportador
existente, com alfa8 independente.

## Iteração 2 — anatomia e silhueta

Receita independente `volumetric_abyssal_pirate_04.json` (83 peças; estudo anterior 76) e formulário humanoide correspondente. Tórax fechado, calças, seis tentáculos tubulares, braço direito abissal, tricórnio de abas e dobra traseira, lapelas e casaco longo. Preserva câmera e solas. O sabre permanece provisório. O CI gera comparação V3 / estudo de materiais / anatomia V4 em quatro direções, RGB565, no artefato `abyssal-v4`. Escamas, rig e máscaras V4 ainda não implementados; revisão artística pendente. Nenhuma alteração no motor nesta iteração.
