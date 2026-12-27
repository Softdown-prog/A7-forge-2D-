# A7 Asset Forge

> **Autoria e utilização:** criação e desenvolvimento original por Softdown. O uso de material protegido que dependa de autorização da Softdown exige crédito ao criador; a exploração comercial que dependa dessa autorização requer acordo prévio por escrito, com participação nos lucros ou remuneração expressamente acordada. Consulte a [política de atribuição e uso comercial](docs/ATTRIBUTION_AND_COMMERCIAL_USE.md). As licenças existentes, os direitos de terceiros e as exceções legais permanecem respeitados.

**Agentes:** comece pelo [AGENTS.md](AGENTS.md) e pelo [mapa por responsabilidade](docs/domains/README.md). Consulte o [índice de ferramentas](docs/INDEX.md), [inventário completo](docs/FILE_INDEX.md) e [relatório de reorganização](docs/domains/FINAL_REVIEW.md).

**Direção do produto:** autoria procedural 2D antes do CH Blender. O texto abaixo descreve o estado implementado da revisão atual (motor volumétrico ativo e desenho 2D legado). A recuperação da autoria 2D genérica é uma tarefa separada; não confundir a prévia volumétrica com o objetivo do desenhador 2D.

Ferramenta de autoria procedural volumétrica para assets estáticos e animados
de jogos. A geometria, os materiais e as animações são definidos em receitas;
a prévia CPU produz quatro vistas, sem depender do Blender. O CH Blender é
uma etapa posterior à validação procedural, não uma segunda autoria.

## Organização do repositório

| Domínio | Entrada |
|---|---|
| IA e treino CPU | [learning, inference e núcleo neural](docs/domains/ai/README.md) |
| Motor e composição 2D | [motor](docs/domains/engine/README.md) |
| Projetos, referências e receitas | [catálogo de assets](tools/visitor_forge_2d/asset_catalog/README.md) |
| MCP e Dev Pool | [navegação de agentes](docs/domains/mcp/README.md) |
| Runtime e infraestrutura | [operação](docs/domains/operations/README.md) |
| Contratos e documentação | [catálogo técnico](tools/visitor_forge_2d/docs/README.md) |
| Testes e CI | [matriz de validação](tools/visitor_forge_2d/ci/VALIDATION.md) |

A composição 2D guiada por conhecimento, os efeitos e os contratos experimentais existentes são entradas do motor; não confundir com recuperação integral da autoria 2D histórica. A organização não altera os imports públicos.

## Instalação e fluxo volumétrico ativo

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

Os comandos abaixo cobrem volumetria e browser, não a suíte completa do modelo. Para homologação, use a [matriz de validação](tools/visitor_forge_2d/ci/VALIDATION.md). O extra neural instala NumPy para os testes de treinamento.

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

## Pesquisa comparativa documentada

- [Auditoria modular de A7 Operator Engine e GPT-Ada](docs/pesquisa-softdown/19-auditoria-modular-gpt-ada.md) — código e histórico fixados por revisão, capacidades públicas e limites da comparação.
- [Inventário rastreável por arquivo](docs/pesquisa-softdown/20-inventario-operador-gpt-ada.csv).

## Contato para licenciamento

Para consultas sobre licenciamento de materiais de titularidade da Softdown, escreva para **softloady@gmail.com**. As licenças e permissões existentes permanecem inalteradas.
