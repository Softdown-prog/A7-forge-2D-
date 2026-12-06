# Procedural Lab — auditoria, arquitetura proposta e plano em etapas

Status: **proposta (somente documentação)**. Nenhum asset, receita ou código de motor foi alterado.
Data da auditoria: 2026-12-06 · base: `main` @ `107c5b3`.

Objetivo: transformar o A7 Forge 2D num laboratório independente onde receitas procedurais são
desenvolvidas, testadas, comparadas e **aprovadas** antes de irem ao CH Blender:

```text
A7 Forge 2D → Procedural Lab → Validação → Receita aprovada → CH Blender → 3D pré-renderizado em 2D → Jogo
```

---

## 1. Auditoria

### 1.1 O que existe (`tools/visitor_forge_2d`, ~3,9 mil linhas só na camada de CLI/workers, mais `core/`)

| Área | Módulos | Contrato | Observação |
|---|---|---|---|
| Cenário orgânico (árvores) | `core/organic_scenery.py` (1296 linhas), `structured_broadleaf_scenery_v3..v5`, `flowering_tree_scenery.py`, `red_mapple_scenery.py` | `CH_2D_ORGANIC_SCENERY_V1`, `CH_CAMERA_V1` | Receita JSON → 4 vistas (south/west/north/east) em câmera dimétrica 128×64, 256×320, âncora (128,311). Determinístico por `seed`. |
| Estrutura vegetal 3D | `core/plant_structure.py` (`Vec3`, `Branch3D`, `PlantStructure`, `generate_plant_structure(seed, profile)`) | `A7_PLANT_STRUCTURE_V2` | **Já existe uma árvore de galhos em coordenadas 3D** (id, pai, ordem, pontos, larguras, terminais). É a base natural do contrato CH Blender. |
| Planejador de intenção | `core/art_planner.py`, `plant_planner_worker.py` | `A7_ART_PLANNER_V1`, `A7_PLANT_INTENT_V1` | intenção → estrutura → projeção → receita Graph V2 em 4 vistas coerentes. Piloto do ipê: `examples/plant_intent_ipe_*`. |
| Crítica/reparo visual | `plant_visual_critic.py`, `plant_repair_policy.py`, `branch_geometry_v2.py` | `A7_PLANT_VISUAL_CRITIC_V1`, `A7_PLANT_REPAIR_LOOP_V1`, `A7_BRANCH_GEOMETRY_V2` | Já mede a renderização e propõe reparo. Base da "validação visual". |
| Motor de desenho | `brush_engine_v2/v3`, `mapped_brush_engine`, `cluster_engine`, `distribution_engine`, `field_*`, `node_graph.py`, `vector_path`, `geometry_engine` | `A7_DRAW_ENGINE_V2`, `A7_NODE_GRAPH_V1` | Grafo de nós determinístico. Pincéis de folha: `leaf_lanceolate_points`, `leaf_cluster_lanceolate`, `leaf_rosette_droop` (já descritos como "mangueira/tropical"). |
| Referências visuais | `docs/TREE_VISUAL_REFERENCE_V1.md`, `examples/reference_profiles/tree_visual_profiles_v1.json` | — | Perfil `drooping_lanceolate_tropical` = a mangueira, **já descrito como gramática**, mas só a título de referência. |
| Props/estruturas | `prop_grammar`, `prop_sign_grammar`, `prop_street_grammar`, `fence_scenery`, `shape_recipe.py` | `CH_2D_SHAPE_RECIPE_V1` | Base para construções/objetos de cenário. |
| Personagens | `character/`, `pixel_character.py`, `animation.py` | `A7_FORGE_2D_ANIMATION_V1` | Esqueleto 2D por recortes; base para personagens/criaturas. |
| Acabamento | `render_finish`, `localized_finish`, `pixel_polish` | — | Pós-processo; **não** deve entrar na validação geométrica. |
| Revisão | `isometric_board`, `review_board`, `technical_sheet`, `component_gallery` | — | Folhas de revisão em escala de jogo já existem. |

Linha de base: `tests/test_organic_scenery.py`, `test_flowering_tree.py`, `test_structured_broadleaf.py`,
`test_contracts.py` → **16 passaram** (≈100 s). 54 arquivos em `tests/`.

### 1.2 Os dois ativos do piloto

**Ipê-amarelo (`park_tree_ipe_amarelo_01.json`, revisão 5)** — `rotation.mode: derived_quarter_turns`.
Gramática procedural de verdade: `broadleafStructure` (layout `open_flowering_canopy`, `primaryForks 4`,
`secondaryForks 10`, `macroMasses 12`, `visibleWood .34`), `foliage` (pincéis, ritmo de borda, densidade,
faixa de cor) e `palette`. Renderizada por `flowering_tree_scenery.py` (258 linhas).
Ressalva: o renderizador exige `trunkBranches` **autorados** na receita (levanta erro se faltar) —
parte da estrutura ainda é desenhada à mão, não gerada. O caminho gerado existe separadamente em
`plant_structure.py` + `art_planner.py`.

**Mangueira (`park_tree_mango_01.json`, revisão 4)** — `rotation.mode: authored_quarter_turns`,
`layout: authored_layers`. A receita só carrega paleta + `sourceArt.layersByView` apontando para **8 PNGs**
(`art/sources/mango_tree_v1/{south,west,north,east}_{wood,foliage}.png`, 512×640, com `sha256`).
`_render_authored_view` apenas compõe e reduz esses PNGs; o próprio texto da receita diz
*"four authored directional sprites; source images, not geometric rotation"*.
Ou seja: **zero geração procedural hoje**; a mangueira é uma imagem embalada. O teste atual
(`test_authored_mango_has_four_stable_views_and_source_provenance`) comprova determinismo e a
**dependência** dos PNGs (troca de hash → erro) — o oposto do que a issue #138 pede.

### 1.3 Reaproveitável × lacunas

Reaproveitar (não reescrever):
- `plant_structure.py` — esqueleto 3D de galhos (vira a parte "geometria descritiva" do contrato).
- `art_planner.py` + `plant_planner_worker.py` — encadeamento intenção → estrutura → 4 vistas.
- `organic_scenery.py` / `structured_broadleaf_scenery_v5.py` — pintura e câmera `CH_CAMERA_V1`.
- `leaf_cluster_lanceolate`, `leaf_rosette_droop`, `_lanceolate_droop_mask`, `_paint_lanceolate_droop_leaves`
  — folhas lanceoladas pendentes já existem (usadas por `street_tree_dense_lanceolate_01`).
- `plant_visual_critic`, `isometric_board`, `technical_sheet` — validação e revisão visual.
- Padrão de contrato versionado (`CH_*_V1`, `A7_*_V1`) e determinismo por `seed`.

Lacunas (o que o Lab precisa de novo):
1. **Não há parâmetros declarados** (nome, faixa, passo, unidade) — hoje a "receita" é um dict sem esquema.
2. **Não há histórico de versões nem aprovação** (os campos `artApproved`/`runtimePromotion` saem sempre `False` no `meta`).
3. **Não há contrato de intercâmbio para 3D** — nenhuma menção ao CH Blender além de texto em docs; `plant_structure` tem 3D mas não é serializado como contrato.
4. **Não há visualizador interativo** — só PNGs de revisão geradas por CLI.
5. **Não há comparação entre versões** (apenas `*_comparison.png` pontuais de galerias).
6. **Mangueira dependente de PNG** (issue #138).
7. **Sem categorias além de árvores/props/personagem pixel** no mesmo formato de receita.

### 1.4 Regra "máx. 200 arquivos por pasta" — situação atual

Pasta com mais arquivos diretos: `games/lan_house_simulator/tests` (**295**, fora do escopo do Lab; é do outro projeto do repositório).
Dentro de `tools/visitor_forge_2d`, o maior diretório direto é `src/visitor_forge_2d/core` (**60**) e `tests` (**54**) — folga confortável.
O Lab deve incluir um teste de catraca que falha acima de 200 em qualquer pasta que ele criar.

---

## 2. Arquitetura proposta

Princípio: o Lab é uma **camada fina por cima do que existe**. Nenhum motor novo; ele *descreve*,
*parametriza*, *valida*, *versiona* e *exporta*; quem desenha continua sendo o `core/`.

```text
tools/visitor_forge_2d/
  src/visitor_forge_2d/lab/            ← novo (≤ 200 arquivos; cada módulo pequeno)
    schema.py        # A7_LAB_RECIPE_V1: carga, validação de campos e parâmetros
    registry.py      # descobre receitas por categoria; mapeia "engine.kind" → renderizador existente
    params.py        # aplica overrides (parâmetro → receita do motor), faixas e passo
    render.py        # 4 direções + folha de contato (usa organic_scenery/isometric_board)
    validate.py      # geométrica (determinística) + visual (reusa plant_visual_critic)
    compare.py       # versão A × B (diff de pixels, diff de parâmetros, lado a lado)
    history.py       # livro-razão JSON append-only: versões, hashes, estado, aprovação
    exchange.py      # A7_PROCEDURAL_EXCHANGE_V1 (exporta; valida contra JSON Schema)
    cli.py           # a7-forge-2d lab list|render|validate|compare|approve|export|serve
    viewer/          # página estática (HTML/JS sem build) + `lab serve` local
  lab_recipes/                         ← novo; UM asset por arquivo de receita
    vegetation/  ipe_amarelo.recipe.json  mangueira.recipe.json
    terrain/ buildings/ equipment/ creatures/ scenery/   (criadas só quando houver o 1º asset)
  lab_schema/
    a7_lab_recipe_v1.schema.json
    a7_procedural_exchange_v1.schema.json
  tests/lab/                           ← microtestes por módulo
```

Acoplamento: `lab/` **importa** `core/`; `core/` **nunca** importa `lab/`. O Lab só depende da API
pública de `render(recipe, view)`, de `plan_plant_four_views` e de `plant_visual_critic`.

### 2.1 Receita do Lab (`A7_LAB_RECIPE_V1`) — um asset por arquivo

```jsonc
{
  "contract": "A7_LAB_RECIPE_V1",
  "id": "mangueira",              "category": "vegetation",
  "version": "1.0.0",             "seed": 42139,
  "references": [ { "path": "art/concepts/mango_tree_v1/four_views_1x.png", "role": "visual_only" } ],
  "proportions": { "worldHeightM": 9.0, "crownWidthM": 8.0, "trunkHeightM": 1.8, "trunkDiameterM": 0.5 },
  "params": {                                     // ajustáveis, com faixa e passo
    "crown.droop":      { "value": 0.72, "min": 0.3, "max": 1.0, "step": 0.01 },
    "leaf.count":       { "value": 620,  "min": 280, "max": 980, "step": 10, "int": true },
    "fruit.count":      { "value": 5,    "min": 0,   "max": 12,  "step": 1,  "int": true }
  },
  "structure":  { "profile": "wide_umbrella", "primaryForks": 4, "secondaryForks": 9, "rootFlare": 0.35 },
  "materials":  { "bark": "...", "leaf": { "shape": "lanceolate", "length": [7.2,12.8], "width": [1.55,2.75] } },
  "palette":    { "…": "mesmas chaves do CH_2D_ORGANIC_SCENERY_V1" },
  "engine":     { "kind": "organic_scenery", "layout": "…" },   // aponta o renderizador EXISTENTE
  "validation": { "minimumOpaqueHeightPx": 260, "maximumOpaqueHeightPx": 310, "views": 4 },
  "approval":   { "state": "draft" }                            // draft → candidate → approved
}
```

`params` são *caminhos* para campos da receita do motor; `params.py` aplica os overrides e o resultado é
sempre uma receita do motor já aceita pelo `render()` atual — assim nada do núcleo é substituído.

### 2.2 Contrato de intercâmbio com o CH Blender (`A7_PROCEDURAL_EXCHANGE_V1`)

JSON versionado, **autocontido** (sem PNG obrigatório; referências visuais ficam em `references[]`
com `role: "visual_only"`). Separa explicitamente, como pede a issue #138:

- `geometryStatus: "descriptive"` — estrutura declarada (galhos, distribuições, formas de folha);
- `geometryStatus: "explicit"` — vértices/curvas efetivas (somente quando o Lab de fato as gera).

Conteúdo mínimo para árvores: unidades em metros (+Z para cima), `camera: CH_CAMERA_V1`,
`seed` e regra de determinismo, `trunk`/`roots`/`branches[]` (derivados de `Branch3D`: id, pai, ordem,
pontos 3D, largura inicial/final), `foliage[]` (instâncias: forma `lanceolate`, comprimento/largura,
caimento, volume de distribuição, contagem), `fruit[]`, `materials[]` semânticos (`bark`, `leaf_adaxial`,
`leaf_abaxial`, `fruit_green`) com cores da paleta, e `hash` do conteúdo. O CH Blender lê **só** esse JSON
e reconstrói a malha; a renderização 3D→2D usa as mesmas quatro yaws (45/135/225/315) e `CH_CAMERA_V1`.

Registro de versão: `exchangeVersion` com regra *adicionar campo = menor; mudar semântica = maior*.
O lado Blender (leitor) fica no repositório `Ch_blender`, em PR separado, com um exemplo de receita
no mesmo esquema (reaproveita o padrão que o Terrania já usa: receita JSON + script de kit).

### 2.3 Fluxo de aprovação

`draft` (editável) → `candidate` (passou na validação geométrica + visual) → `approved`
(decisão **humana** registrada em `history.py`, com hash da receita, hashes das 4 vistas e nota).
A aprovação é invalidada se o hash da receita mudar. Só `approved` pode ser exportado ao CH Blender.
Nenhuma etapa automática aprova arte.

### 2.4 Validação

- **Geométrica (determinística, automática):** reprodução byte-a-byte por seed; as 4 vistas distintas;
  contato com a âncora; bbox e altura opaca dentro da faixa; contagem de folhas/galhos dentro dos limites;
  topologia conectada (todo galho tem pai); nenhuma leitura de arquivo sob `art/sources/`.
- **Visual (assistida):** `plant_visual_critic` + folha em escala de jogo 1× e dimétrica.
  Testes **não** baixam a qualidade para passar: o limiar vem da referência, nunca o contrário; a
  comparação com a imagem original é só um *relatório* para o humano decidir.

### 2.5 Visualizador

1ª entrega: `lab render` gera uma página HTML estática (4 direções lado a lado, escala 1×/2×/4×,
fundo claro/escuro, lista de parâmetros, histórico). 2ª entrega: `lab serve` (servidor local,
biblioteca padrão) re-renderiza ao mover um parâmetro. O tempo por re-renderização ainda **não foi
medido**; se passar de ~1–2 s, o servidor usa `WORK_SCALE` reduzido na pré-visualização e só a revisão
final usa a escala cheia.

---

## 3. Plano em etapas (microtarefas, cada uma com teste de regressão)

| Etapa | Entrega | Testes |
|---|---|---|
| **E0** (este PR) | Auditoria + arquitetura + plano | — |
| **E1** | `lab/schema.py`, `registry.py`, JSON Schema; **ipê** embrulhado como `ipe_amarelo.recipe.json` apontando para o motor existente | receita do ipê renderiza **idêntica** (hash) ao `park_tree_ipe_amarelo_01`; catraca de 200 arquivos |
| **E2** | `params.py` + `lab render` (4 direções, escala, luz, folha de contato) | override de parâmetro muda só o previsto; determinismo; 4 vistas distintas |
| **E3** | `validate.py` + `history.py` (candidate/approved, hash que invalida) | aprovação cai se a receita muda; livro-razão append-only |
| **E4** | `exchange.py` + JSON Schema, exportando o ipê a partir de `plant_structure` | schema válido; export determinístico; `descriptive` vs `explicit` explícitos |
| **E5 — piloto mangueira** | ver 3.1 | independência dos PNGs; 4 vistas; comparação visual com a original |
| **E6** | `compare.py` + visualizador estático e `lab serve` | diff de versões; página gerada abre sem erro |
| **E7** (repo `Ch_blender`) | Leitor do contrato: reconstrói galhos/folhas/frutos e renderiza 4 direções | fixture JSON → malha com nº esperado de galhos; render de fumaça no CI |
| **E8+** | Novas categorias (rochas/terreno, construções via `prop_grammar`, equipamentos, criaturas) | um asset por receita, cada categoria com seu teste |

### 3.1 Piloto — mangueira 100% procedural (issue #138)

Microtarefas, todas em `lab_recipes/vegetation/mangueira.recipe.json` + módulos do Lab, **sem tocar** em
`park_tree_mango_01.json` nem em `art/` (versão antiga preservada até aprovação):

1. **M1** Perfil `wide_umbrella` em `plant_structure` (forquilhas primárias baixas, secundárias abertas, base com raízes expostas) — teste: topologia conectada, determinística, raízes presentes.
2. **M2** Copa em guarda-chuva irregular a partir da estrutura (massas de roseta nas pontas dos galhos, reaproveitando `leaf_rosette_droop` e `_lanceolate_droop_mask`) — teste: silhueta larga > alta, bordas inferiores pendentes.
3. **M3** Folhas lanceoladas pendentes parametrizadas (`leaf.count/length/width/droop`) por `leaf_cluster_lanceolate`.
4. **M4** Poucos frutos verdes (pendurados em pedúnculo, `fruit.count`) — teste: 0 ≤ n ≤ máx.; contagem visível nas 4 vistas.
5. **M5** Quatro vistas procedurais coerentes (yaw 45/135/225/315, luz relativa à tela, como o ipê) — teste: 4 hashes distintos; âncora; altura opaca 260–310 px.
6. **M6** **Teste de independência:** renderização com leitura de qualquer arquivo sob `art/sources/` bloqueada (falha se acessado) e receita sem `sourceArt`; reprodução idêntica em duas execuções.
7. **M7** **Relatório de comparação** nova × original em escala de jogo (lado a lado 1× e dimétrico, diferença de silhueta/paleta). **Não promove**: se a qualidade for pior, a receita fica `candidate` e a original continua em uso.
8. **M8** Exportar o contrato de intercâmbio (E4) da mangueira, documentando o que é `descriptive` × `explicit`.

Critério de saída do piloto: aprovação **humana** com a comparação em mãos.

### 3.2 Riscos e decisões que dependem do dono

- **Qualidade da mangueira procedural vs. a arte original** — a original é pintura feita à mão (512×640). Superar é o objetivo, mas igualar já exige iteração visual; por isso a promoção é humana e a versão antiga fica.
- **Tempo de render** para ajuste "em tempo real" — a medir na E2.
- **Onde fica o leitor 3D** — proposta: repositório `Ch_blender` (E7), PR separado e aprovado antes de qualquer fusão.
- **Escopo das categorias** — o Lab nasce com vegetação; as demais entram uma de cada vez (E8+), sem receita placeholder.
- Esta auditoria não executou o piloto nem rodou a suíte completa (54 arquivos de teste); só a amostra de 16 testes acima.
