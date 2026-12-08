# A7 Asset Forge

**Agentes:** comece pelo [AGENTS.md](AGENTS.md) e pelo [índice de ferramentas](docs/INDEX.md).

**Direção do produto:** autoria procedural 2D antes do CH Blender. O texto abaixo descreve o estado implementado da revisão atual (motor volumétrico ativo e desenho 2D legado). A recuperação da autoria 2D genérica é uma tarefa separada; não confundir a prévia volumétrica com o objetivo do desenhador 2D.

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

## Lan House Simulator

O jogo agora é mantido no [repositório independente](https://github.com/Softdown-prog/Lan-House-Simulator). O A7 mantém apenas um exemplo independente para testar a compatibilidade do renderizador legado. O espelho de publicação antigo não é alterado por esta separação.

## Documentação

- [Motor volumétrico](tools/visitor_forge_2d/docs/A7_VOLUMETRIC_V1.md)
- [Ficha de autoria e tipagem](tools/visitor_forge_2d/docs/A7_DESIGN_FORM.md)
- [Workers e catálogo](docs/A7_WORKERS.md)
- [Migração e limpeza](docs/A7_VOLUMETRIC_MIGRATION.md)
- [Compatibilidade do renderizador legado](tools/visitor_forge_2d/README.md)
