# A7 Asset Forge — interface determinística para agentes

A autoria continua no Forge. O agente interpreta o prompt e escreve uma receita
JSON; o executor não interpreta linguagem natural, não chama IA, não executa
shell e não depende do Blender.

## Uso atual

```sh
python -m visitor_forge_2d.volume_worker capabilities
python -m visitor_forge_2d.volume_worker execute --request job.json
python -m visitor_forge_2d.volume_worker execute --request render.json --output out/candidate
```

O pedido é um objeto com contract A7_WORKER_REQUEST_V1, operation inspect ou
render, recipe (objeto A7_VOLUMETRIC_V1 completo), size (32–256, padrão 112) e
supersample (1 ou 2, padrão 1). Inspect retorna inventário sem gravar arquivos;
render exige diretório novo ou vazio, usa a CPU e produz quatro PNGs, OBJ, MTL
e manifesto. Resultado compacto contém hash do pedido e, no render, hashes de
arquivos e alturas opacas. Hash do pedido não é uma chave de cache suficiente:
o cache futuro deverá incluir versão do motor, dependências e ambiente.

## Catálogo de receitas reais

O catálogo local guarda receitas completas usadas no trabalho diário, sem criar
uma biblioteca paralela de componentes. Cada versão tem hash do conteúdo,
referência explícita da versão do motor, título, tags, receita original
(inclusive seed quando fornecida), inspeção geométrica e vínculo à versão
anterior. Não representa aprovação artística nem validação de animação.

Registrar a receita real do pirata já existente (a partir da raiz do checkout,
com o pacote instalado):

```sh
python -m visitor_forge_2d.volume_recipe_catalog --catalog recipes/volumetric save --asset skeleton-pirate --recipe tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json --title "Pirata esqueleto" --engine-ref "$(git rev-parse HEAD)" --tag personagem --tag pirata
python -m visitor_forge_2d.volume_recipe_catalog --catalog recipes/volumetric search pirata
python -m visitor_forge_2d.volume_recipe_catalog --catalog recipes/volumetric history --asset skeleton-pirate
```

Use `show --asset skeleton-pirate --version HASH --recipe-only` para obter a
receita JSON original e editar uma cópia; registre a nova receita com
`save --parent HASH`. O executor existente aceita o JSON em seu campo
`recipe` para inspect/render. O catálogo não altera a receita de origem,
não sobrescreve versões e detecta adulteração pelo hash. Versione o diretório
escolhido no Git quando desejar compartilhar o catálogo com outros agentes.
A inspeção é automática; a revisão visual, o render e a aprovação são etapas
distintas. A referência do motor é declarada pelo agente, não verificada
automaticamente. Não há servidor, sincronização remota nem cache neste módulo.

## Próximos incrementos

1. Alimentar o catálogo de receitas conforme os assets reais forem produzidos;
   não criar biblioteca paralela de componentes nem assets especulativos.
2. Editor por operações explícitas, como modificar dimensão, pivô, cor e
   material, validando a receita inteira; manter histórico imutável de versões.
3. Worker de animação após homologar o rig do PR #141, com revisão em quatro vistas.
4. Auditoria geométrica e visual com métricas de clipping, escala, transparência,
   contato, continuidade e comparação de versões; integrar Playwright.
5. Reparos limitados por regras: propor, medir antes/depois, reverter regressões;
   não confundir métricas heurísticas com qualidade artística.
6. Cache e checkpoints por fingerprint de entradas e ambiente, verificar hashes
   antes de reutilizar; paralelismo com limite de CPU/memória, sem fila histórica.
7. Interface MCP inicialmente local, com catálogo e validação; execução de
   jobs somente com autorização e isolamento. Integração CH Blender opcional
   após validação do Forge independente.

Nenhuma operação aprova arte, publica assets, altera outro repositório ou
instala serviços. A V1 é um executor local de operações síncronas, não uma fila
distribuída nem um conjunto de processos residentes. CI e revisão visual
continuam necessários.
