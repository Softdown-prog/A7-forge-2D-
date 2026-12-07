# A7 Asset Forge

Ferramenta de autoria procedural volumétrica para assets estáticos e animados
de jogos. A geometria, os materiais e as animações são definidos em receitas;
a prévia CPU produz quatro vistas, sem depender do Blender. O CH Blender é
uma etapa posterior à validação procedural, não uma segunda autoria.

## Instalação e fluxo ativo

Python 3.11 ou posterior:

```sh
python -m pip install -e tools/visitor_forge_2d
python -m visitor_forge_2d.volume_worker capabilities
python -m visitor_forge_2d.volume_design_form template > ficha.json
python -m visitor_forge_2d.volume_design_form check --form ficha.json
python -m visitor_forge_2d.volume_design_form compile --form ficha.json > receita.json
```

O exemplo real do pirata pode ser renderizado sem preencher uma ficha nova:

```sh
python -m visitor_forge_2d.volumetric --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json --output out/pirate --size 112
python -m visitor_forge_2d.volume_walk_preview --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json --output out/walk
```

Guarde receitas reais e suas revisões no catálogo. Não crie uma biblioteca
paralela de componentes. O formulário humanoide, a tipagem, a validação,
o catálogo e os workers não certificam aprovação artística; revise as
quatro vistas e as animações antes de promover qualquer asset.

## Testes

```sh
python -m pip install pytest playwright==1.56.0
python -m pytest -q tools/visitor_forge_2d/tests/test_volume*.py
python -m playwright install chromium
python -m pytest -q tools/visitor_forge_2d/tests_browser
```

## Projeto preservado

[Lan House Simulator](games/lan_house_simulator/README.md) permanece intacto.
Seu worker de arte ainda executa `draw-recipe` com a receita da máquina de
refrigerantes. Somente o renderizador de formas necessário a esse fluxo e o empacotador
independente de frames permanecem no pacote. A autoria vetorial ampla foi
retirada da main; fontes antigas podem ser recuperadas no Git. Não adicionar
novos pilotos de autoria vetorial.

## Documentação

- [Motor volumétrico](tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md)
- [Ficha de autoria e tipagem](tools/visitor_forge_2d/docs/A7_DESIGN_FORM.md)
- [Workers e catálogo](docs/A7_WORKERS.md)
- [Migração e limpeza](docs/A7_VOLUMETRIC_MIGRATION.md)
- [Compatibilidade restrita ao LHS](tools/visitor_forge_2d/README.md)
