# Mapa de gênese Softdown — como cada ferramenta chegou, por quê, quando e de que jeito

Releitura integral, a pedido de Rodrigo em 23/12/2026, do dossiê
`docs/pesquisa-softdown` do repositório A7-forge-2D- no commit `0ec73aa`
(28 arquivos .md, ~3.663 linhas, mais 4 CSVs). Cada afirmação cita o capítulo
de origem. Formato por marco, no padrão do diário de
`CONTRIBUICOES_MUSE.md`: dia e hora quando o dossiê registra (senão, "hora
não consta"), o que foi feito, como, por quê, o que Rodrigo pediu, o que foi
entregue, como se chegou àquilo e as decisões. Nada foi inventado: pedido,
hora ou resultado ausentes estão marcados como lacuna.

**Regras de leitura do próprio dossiê** [README, linha-do-tempo]: datas em
Brasília (UTC−3) pela data de autoria no Git, que pode preceder a integração
na `main`; notas de conversa são sínteses técnicas de registros recuperados,
não transcrições literais; alteração de código prova o que mudou naquela
revisão, não teste aprovado nem aprovação artística; estudos por leitura, sem
reexecutar testes/renderizações. Limite central declarado: "Semelhança
funcional e proximidade de datas não demonstram transferência de código ou
uso de dados de treinamento" [README].

**Linha-mestra** [origem-prompts-pipeline, A7-PESQUISA-SOFTDOWN]: 24–25/08
G2d (consistência gráfica, cliente 2D) → 30/08 Terranium e o volume
intermediário para animação 2D → 05–13/09 contrato, piloto mínimo, Unity
falha, FBX sem malha, Ch22 em T-pose, estratégia própria com Blender →
18–19/09 variação procedural controlada e bake genérico (AssetRoot, pivô,
JSON) → 21–30/09 CH Blender agent-first dentro do City Horizon, Visitor
Forge 2D, Character Studio, Audio Lab → 01/10 Forge 2D vira A7 → 03/10 CH
Blender repositório independente e, às 22h48, o prompt mestre
(intenção/receita/linhagem/freshBuild) → outubro: A7 Audio Lab, Lan House,
Terrania Canvas procedural → dezembro: Terrania pré-renderizado, Asset Forge
por receitas CPU, Dataset Forge, Drawing Lab, Operador com recibos/reparo/
NPC, SoftVideo. A decisão repetida em todos os saltos: separar autoria,
representação, execução, revisão e entrega; validar em escala real e por
contrato/hash; preservar o aprovado; corrigir localmente; só integrar após
aprovação; registrar o negativo (rejeitado, não homologado, não reexecutado)
junto do positivo.

---

## 1. Terranium / 2d2 e as ferramentas procedurais — o problema original

- **Problema original** [05-terranium, 07-animacoes, origem-prompts §1]:
  RPG nativo C++20/SDL3/Lua com sprites e animações PNG por direção; a
  dificuldade concreta era manter pernas, braços, proporções, passada e
  ângulo constantes entre quadros e direções. Meta de 8 quadros, norte com
  6; W reaproveitado de SW; folha tecnicamente correta com passada ruim.
- **26–30/08/2026** (hora não consta) — seis revisões da `main` do 2d2,
  importação de trabalho prévio, não criação em minutos [05]. O CSV
  `09-historico-2d2.csv` registra 1.192 linhas de histórico por arquivo
  nessas revisões (1.025 adicionados, 167 alterados, dominado por PNG/JSON
  em `assets/`). Auditoria das animações: 136 PNGs, 17 manifestos
  `hero_01_*`, FPS e escalas conferidos na revisão `a2ad28e` [07].
- **30/08/2026, 16h56** — sessão "Separar Frames Sul" [origem-prompts §1;
  cap. 22]. **Pedido de Rodrigo:** instrução para o Codex construir
  ferramenta de animação que importasse PNGs 2D, usasse representação
  intermediária manipulável de profundidade/volume só para movimento e
  câmera, e voltasse a renderizar PNGs — sem reconstruir o Blender nem
  migrar o jogo para 3D. **Decisão:** nasce a abstração 2D → representação
  intermediária → 2D, requisito explícito de agosto, não implementação
  final do CH Blender naquela data [cap. 22]. É o marco que antecede a demo
  Astra/Blender da OpenAI de 04/09/2026 [caps. 17/19/22].
- **Antecedentes** [11-antes-de-agosto, origem-prompts §12]: G2d em
  24–25/08 (29 revisões, jogo de estratégia próprio, consistência gráfica);
  `12-revisoes-ate-julho.csv` lista 8 revisões de 22/11/2024 a 26/04/2026
  (StartPCGame, `dosbox_manager.py`) sem ligação provada com o Terranium.
- **Terranium Online** [10]: tentativa de navegador recuperada em conversa;
  repositório/commit inequívoco não localizado — lacuna declarada, não
  confundir com Terrania: Origins. PixelLab avaliado e rejeitado: direções
  sem transição entre si.
- **Decisões recorrentes** [01-pesquisas]: separar variáveis (telhado ×
  geometria; empacotar × desenhar; geometria exata × piloto), preservar
  fonte/receita, registrar o irrepresentável, estudo separado até revisão.

## 2. City Horizon, editores e oficinas — julgar arte na tela

- **Problema** [01, 15-oficinas]: montar mapa jogável e julgar arte em
  escala real de jogo, não em prancha isolada.
- **28/08/2026** (hora não consta) — editor do Terranium [cap. 21-
  titularidade, evidência E-01]: um dos dois únicos marcos Softdown que
  antecedem 04/09 junto do Terranium de 26/08 [caps. 17/19].
- **03–15/09** (horas em parte nas sessões [06]) — ferramentas externas
  avaliadas e virada urbana para o City Horizon; **15/09, 16h52** —
  trajetória Terranium → online → City Horizon registrada [cap. 22].
- **Editores/oficinas** [15]: Map Forge com `active_scenario.txt`, editor
  SDL3 em chunks, Tile Pipeline, Terrain Blend, contrato `CH_MASK_V1`, CH
  Math Worker, `phase_e_placement_engine`, estradas em três contratos
  (`CH_PROCEDURAL_ROAD_GRAPH_V1/MESH_V1/NAV_V1`). Para a maioria, o dossiê
  não registra data/hora/pedido originais — lacuna central declarada [15].
- **Dificuldades concretas** [01]: árvore com altura certa e silhueta
  errada (oiti → mangueira: altura mede escala, não silhueta); telhado com
  supersampling exigindo separar variáveis; caminhada do visitante primeiro
  só para o sul, depois quatro direções, com limites do recorte plano.
- **29/09, 12h46 e 12h59** — estradas procedurais [cap. 22]; **28/09**
  (hora não consta) — piloto de água; **26/09, 17h09–17h29** — recorte de
  PNG rejeitado, com o motivo registrado [cap. 22].
- **Transferência City Horizon → A7 Forge** [03-transferencia]: 14 arquivos
  idênticos por blob — transferência provada por hash, distinta de
  reaproveitamento seletivo declarado [08-migracao]. "Animar" se divide em
  dois problemas: empacotador de folhas × gerador na grade [01].

## 3. CH Blender — do fallback ao compilador de assets

- **Problema original** [13-ch-blender, cap. 22]: produzir sprites
  consistentes sem depender de ferramenta externa que não controlava rig,
  pesos, movimento e câmera no mesmo processo.
- **12–13/09/2026** (hora não consta) — piloto Unity: dificuldade de
  instalação (Unity 2021.3.45f1, erros EPIPE/SEC_E_NO_CREDENTIALS
  registrados [origem-prompts]), compatibilidade FBX/rig, orientação de
  ossos e T-pose do Ch22. **Decisão:** mudar a estratégia — gerar corpo,
  malha, rig, pesos, movimento e câmera no mesmo processo controlado,
  usando Blender (fallback 2.90 portátil; depois 4.2.3 como backend) e
  validando primeiro uma base [cap. 22; movimentacao-personagens].
- **18–19/09** — variação procedural controlada e bake genérico:
  `AssetRoot`, pivô (128,177), contrato JSON [origem-prompts §2].
- **19/09/2026** — orquestrador reproduzível: runner às **14:36:50 UTC**,
  aprovação registrada às **17h17 BRT** [cap. 22]; sessão das 08h56 citada
  em origem-prompts. Entrega: receita (`.recipe.json`) → folha/atlas PNG +
  manifesto + relatório de proveniência. Contraponto do próprio dossiê: a
  OpenAI já demonstrava Blender/bpy em 04/09, 15 dias antes do runner
  [caps. 17/19].
- **21–30/09** — CH Blender dentro do City Horizon: autoria procedural em
  atrações e trilhos (`CITY_HORIZON_FERRIS_WHEEL_V1`,
  `CH_COASTER_TRACK_V0`, `CH_PIRATE_SHIP_CLEAN_SHEET_V1`,
  `CITY_HORIZON_RAIL_TRACK_V1`, `CH_RAIL_VISUAL_PROOF_V1`), builders
  "guarded" (`build_coaster_track_guarded.py`), preflight, proxy, revisão
  localizada [origem-prompts §9/§10].
- **03/10/2026, 09h14** — Rodrigo aceita separar o CH Blender em
  repositório independente; merge `76172a8` às 12:39:17 UTC, com
  `MIGRATION_SCOPE.md` [cap. 22]. No jogo ficam só sprites aprovados.
- **03/10/2026, 22h48** — **prompt mestre** [origem-prompts §3; cap. 22]:
  fábrica/compilador de assets — intenção estruturada
  (`CH_ASSET_INTENT_V1`), receita (`CH_ASSET_RECIPE_V2`), linhagem
  (`CH_ASSET_LINEAGE_V1`), `freshBuild`, componentes, geometria/animação,
  preflight, proxy, revisão localizada, bake final e pacote. O dossiê
  ressalva: é arquitetura pretendida/especificação, não versão pronta nem
  homologação em outubro.
- **04/10** — proxies de carrossel, textura e depth guard; **10/10, 14h05**
  — decisão expressa: nos trilhos, a lógica procedural manda (curvas,
  rotas, engates) e o Blender só faz o acabamento visual; commit `12e80c0`
  às 18:15:10 UTC promove oito PNGs diagonais CH Blender V2 [cap. 22].
- **06/12/2026** — conversor orientado pela fonte real do jogo [cap. 22]:
  o código procedural original gera observações e referência; o CH Blender
  planeja; o Blender gera proxy. Estágios com hora UTC: planner `5589b87`
  16:36:50, README `935367e` 16:37:44, PR #11 integrado em `8e2ad04`
  17:28:31; correção de exportação 22h04 BRT (07/12 01:04:37 UTC), run
  `47726597078`. Contratos `CH_PROCEDURAL_TILES_V1`,
  `CH_PROCEDURAL_PLAN_V1`, `CH_PROCEDURAL_REFERENCE_V1`, estado
  `candidate-not-approved`, `completeWorld: false`, lote máximo de 16
  chunks 16×16 = 4.096 células, seed 842136, PNG 512×512 por chunk,
  chamando funções reais do jogo (`getTile`, `generateChunkCanvas`).
  Piloto, não reconstrução do mundo inteiro — alturas, materiais,
  entidades e composição pendentes, declarado.
- **12/12, 03:54:26 UTC** — guia do bake Terrania (`499f103`): receita, job
  versionado, worker isolado, cache, revisão visual, PNG e recibos.
- **Caso rastreável — Urso das Cavernas** [13; demonstracoes-visuais]:
  montaria 8 direções × (1 repouso + 12 fases) = 13 células × 8 linhas,
  célula 256 px, pé em (128,183), sombra raio 32, 2 px/unidade, kit com
  hash `fdcaca5b…`, proveniência em `provenance/cavern-bear.json`,
  integração em Terrania em 16/12 (hora não consta). Números conferidos
  entre arquivos, sem executar Blender/navegador na revisão.

## 4. CH Character Studio e personagem de referência

- **Problema** [15, cap. 22]: separar aparência de pose — camadas de
  aparência independentes do movimento, em escala real de jogo.
- **27/09/2026, 22h16 BRT** — sessão indica o CH Actor como referência de
  pedestre [15]. Character Forge, Visitor Forge e CH Actor Lab (45°/30°)
  são as oficinas vizinhas [15; movimentacao-personagens: inventário de
  8+9 arquivos na revisão `00d54ab`, 14/10].
- **29/09/2026** — CH Character Studio: contrato, CLI e interface no mesmo
  dia, PR #12 integrado; registros às 18:46:58Z, 18:47:37Z e 19:23:23Z
  [cap. 17]; camadas de aparência separadas da pose em 29–30/09, malha C++
  dos trilhos em 30/09 02:39:12 UTC (29/09 BRT) [cap. 22]. Especificação
  registrada em [15]: 48×64 px, apoio (24,60), oito quadros. 83 dias antes
  da divulgação pública da ferramenta homônima da OpenAI (21/12).
- **Contrapontos do dossiê** [caps. 17/19/21-cronologia]: o nome "Character
  Studio" já existia no 3ds Max da Autodesk (edição 2025); domínios
  diferentes (aparência 2D por partes/camadas/máscaras × expressão facial
  3D); início interno da ferramenta da OpenAI não localizado nas fontes
  públicas — precedência documental provada, ordem interna de
  desenvolvimento das duas não estabelecida.

## 5. A7 Asset Forge 2D / Visitor Forge — autoria procedural 2D

- **Problema original** [14-asset-forge]: frestas nas juntas ao mudar a
  passada no City Horizon; animação 2D que precisava continuar editável
  sem passar por 3D.
- **24/09** (hora não consta) — candidato direcional do Visitor Forge,
  commit `4a85051` [movimentacao-personagens]. **01/10, 21:00:08 UTC** —
  separar o Forge do City Horizon para estudo independente (`ecd77b1`)
  [cap. 22].
- **06/10/2026** (hora não consta) — sessão decide manter a animação 2D no
  Forge; commits `601ee80…`/`78bbe70…` (gerador de personagens em pixels)
  [14]. Árvores repetidas levam a operações reutilizáveis no
  `A7_DRAW_ENGINE_V2` — a dificuldade concreta virando motor.
- **Estudo reproduzível** [14]: pirata abissal 04
  (`volumetric_abyssal_pirate_04.form.json/.json/.masks.json/.clips.json`),
  clipes `idle/walk/run/attack/defend/get_hit/interact/death`, operações
  `inspect`/render (quatro PNGs + OBJ + MTL + manifesto), Lote 002/Lote 003
  nos verificadores, célula do herói 160 e âncora (80,123) no preflight
  Terrania.
- **Motor volumétrico** [14]: contrato `A7_VOLUMETRIC_V1`; anel/toro que
  virava disco e fechava o furo [01] — geometria exata × arco vazado no
  Lote 002, verificador sem tocar nos treinadores. Pirata de 06/12
  (`39c24a1`): reaproveitar volume nas direções, malha ligada a
  articulações.
- **Drawing 2D** [14]: autoria por partes, revisão e composição; 43
  caminhos, 38 arquivos de teste, 162 funções `def test_` — auditoria
  documental, sem execução na revisão de 23/12. Famílias
  `balanced/slender/sturdy`, estilos `traveler/guard/mage` no piloto V6.2.
- **Movimentação** [movimentacao-personagens, 22/12]: renderizador da
  caminhada canônica (amostras biomecânicas 25, 1, 9 e 17; rotação física
  em Z para SE/SW/NW/NE em vez de espelhar; RGBA 256×256; remove só a
  deriva progressiva do quadril), validador que mede translação do quadril
  e bounds sem certificar qualidade artística; em **22/12, 22h26 BRT**,
  revisão `59503a6` com núcleo de articulação (`volume_foot_contact.py`,
  `volume_foot_ik.py` — contato e IK como mecanismos separados, 21 módulos
  `motion_rig/`). Testes não reexecutados, declarado.
- **Diário Dot, 11–16/12** [diario-dot]: Mago (32 quadros, mesma pega do
  cajado), Golem Mineiro, Guardião de Madeira, monstros e montarias —
  padrão: referência → geometria/receita editável (não cópia de pixels) →
  GIF/prancha/PNG → revisão em escala de jogo → só depois integração.
  Resultados relatados em sessão, não reexecutados.

## 6. Dataset Forge e Drawing Lab — dados a partir da geometria

- **Problema** [15]: transformar autoria gráfica em dados supervisionados
  sem perder a geometria que originou a imagem.
- **09–11/12/2026, com hora** [15]: fundação em 09/12 às 19h07 (commit
  `5044e88` 22:07:55Z [cap. 17]); cronologia de decisões recuperadas até a
  ponte contorno→extrusão em 11/12 às 19h56. **Pedido explícito de
  Rodrigo em 10/12, 21h11:** lote de mil exemplos em dez famílias — o
  dossiê marca metas (ex.: Lote 006, 800/200) como metas, não prova de
  entrega.
- **Currículos/contratos** [15]: `GEOMETRY_FIRST`, `GEOMETRY_CURRICULUM`,
  `DIRECTIONAL_PROJECTION`, `GEOMETRY_VOLUME`, `PANEL`, `AUDIT`,
  `CHARACTER_ANIMATION_MIGRATION`, `GEOMETRY_ARTICULATION`; Drawing Lab
  V1/V2, Graphics Core com `A7_GRAPHICS_SCENE_V1` (18 caminhos, commits de
  13/12 sem hora), Volume Engine copiado (38 caminhos, migração 11/12
  12h30 — cópia independente, não invenção nova).
- **Pilotos de aprendizado** [15]: 4 pilotos ML datados com hora em
  09–10/12, contratos `NEURAL_PILOT`, `OBJECT_LEARNING`, `ANATOMY_PILOT`,
  `APPEARANCE_PILOT`, artefatos NPZ. Contraponto: Dataset Forge (09/12) é
  posterior à primeira avaliação datada do GPT-Ada (22/11) [cap.
  21-cronologia]; não comprova aprendizagem [cap. 17].

## 7. A7 Operator — modelo que opera ferramentas, com recibos

- **Problema original** [04-operador]: agente que propõe e revisa operações
  sobre as ferramentas sem confundir plano com autorização.
- **Marcos** [04]: 10/12 descrever e verificar; 11/12 escolher uma
  operação; **11/12, 01h37** definição original do modelo (`191cc3b`);
  12/12 operador gráfico via API; 13/12 `EVOLUTION.md`; 15/12 piloto de
  NPCs e proposta de mudança no CH Blender; 21/12 experimento independente
  com operador e Blender (hora não consta, sem commit citado — declaração).
  Pedido de setembro citado sem dia/hora/texto — lacuna.
- **Arquitetura/decisões** [04]: contrato `A7_TASK_PLAN_V1`, DAG de tarefas
  com operações conhecidas, "recibos", outbox supervisionado, quarentena de
  memória, abstenção como saída de primeira classe, separação
  identificador×frase, hash de PNG + manifesto + identidade do job,
  preflight/auditoria, português de gramática controlada → plano. Módulos:
  `protocol.py`, `snapshot.py`, `engine.py`, `journal.py`, `evidence.py`,
  `proposals.py`, `repair_workspace.py`, `repair_memory.py`,
  `supervised_patch.py`, `fault_lab.py`, `npc_operator.py`,
  `npc_learning.py`, `dataset_bridge.py` etc. Ciclos numerados 2.2–2.9
  (dia/hora de cada ciclo não constam).
- **Vocabulário de fronteira** [04]: "plano ≠ autorização", "sugerir ≠
  executar", "candidato criado ≠ correção verificada ≠ teste do projeto ≠
  autorização de publicação", "observação parcial ≠ causa raiz",
  "validação sintática ≠ validação de comportamento".
- **Inventário** [19; CSV 20]: 27 arquivos do Operator com histórico
  recuperado, committer BRT em 12/12 (11), 13/12 (5) e 15/12 (11); famílias
  analíticas O01–O06. Posterior à avaliação do Ada de 22/11 — contraponto
  registrado. Três evidências faltantes nomeadas pelo próprio cap. 04:
  qual amostra o verificador do Lote 002 consumiu; se a correção aprendida
  superou a regra; se a sugestão chegou ao jogo.

## 8. SoftVideo, Audio Lab e QA

- **SoftVideo Engine** [softvideo]: edição audiovisual para agentes;
  fundação em 04/12/2026 e marcos versionados de 05/12 hora a hora;
  cadeia intenção→receita→execução→resultado→revisão; homologado em
  contêiner separado em 05/12 com falha HTTP 502 na transferência e versão
  testada preservada (run `47555619489` [diario-dot]). Benchmarks são
  relato de sessão, não reexecução; versão inicial não renderizava —
  recibo negativo preservado [cap. 17].
- **Audio Lab** [15]: migração em **12/10/2026, 08h02min14s–23s**, em 4
  commits; contratos `CH_AUDIO_GENERATION_V1`, `CH_AUDIO_LAB_REPORT_V1`,
  `CH_AUDIO_ASSET_REPORT_V1`; OGG Vorbis 48 kHz; `smoke_ui_click.json`
  (0,45 s, seed 1234). Migração, não invenção [cap. 17].
- **QA** [15, mapa-cobertura, diario-dot]: o nome literal "QA-BOT" não
  aparece nos caps. 14/15/mapa; consta piloto isolado `qa-autonomous`
  (`cli/contract/navigation/runner.mjs`) e, no índice consolidado,
  `QA-BOT-001` [A7-PESQUISA-SOFTDOWN]; evidência E-05: Bot QA em 01/11 e PR
  executor em 07/12 [cap. 21-titularidade]. Diário Dot registra QA
  Terrania 1–3 em 09–10/12 (travado na seleção do herói; três cliques
  expirados; 384 casas de deslocamento) — relato, com decisão metodológica
  de não isolar variável quando duas mudaram.

## 9. Impressões digitais de expressão

Detalhes que nasceram das dificuldades específicas acima — o tipo de marca
que distingue cópia de convergência funcional, porque não decorre da função
em si:

- **Contratos versionados próprios**: `CH_ASSET_INTENT_V1`,
  `CH_ASSET_RECIPE_V2`, `CH_ASSET_LINEAGE_V1`, `freshBuild`,
  `CH_PROCEDURAL_TILES/PLAN/REFERENCE_V1`, `CH_MASK_V1`,
  `CH_COLOR_MASK_V1`, `CH_STUDIO_CANONICAL_VIEWPORT_V1`,
  `A7_VOLUMETRIC_V1`, `A7_DRAW_ENGINE_V2`, `A7_TASK_PLAN_V1`,
  `A7_GRAPHICS_SCENE_V1`, `CH_AUDIO_*_V1`, currículos `GEOMETRY_*`,
  `NEURAL_PILOT`/`OBJECT_LEARNING`/`ANATOMY_PILOT`/`APPEARANCE_PILOT`
  [origem-prompts, caps. 14/15/22, 04].
- **Nomes de ferramentas/projetos**: Terranium, City Horizon, Map Forge,
  Tycoon Photo Studio, `tycoon_baker`, CH Blender, CH Texture Forge, CH
  Character Studio, CH Actor Lab, Visitor Forge 2D, Asset Forge, Drawing
  Lab, Dataset Forge, SoftVideo, A7 Operator, SAC Terrania, Lan House
  Simulator [origem-prompts §6, README].
- **Estruturas e constantes idiossincráticas**: `AssetRoot` com pivô
  (128,177); pé do Urso em (128,183), sombra raio 32, 2 px/unidade;
  Character Studio 48×64 com apoio (24,60); âncora (80,123) e célula 160 no
  preflight Terrania; amostras biomecânicas 25/1/9/17 da caminhada
  canônica; seed 842136 dos chunks; lote de 16 chunks 16×16;
  `completeWorld: false`; estado `candidate-not-approved`; `active_scenario.txt`;
  `mapforgeFrameIndex: 0`; `prop.raspadinha_vendor.01`; GAP1–GAP7;
  `QA-BOT-001`; ADRs numerados (0034…0261) [caps. 13/14/15/22,
  movimentacao-personagens, A7-PESQUISA-SOFTDOWN].
- **Vocabulário de fronteira**: candidato ≠ aprovado, plano ≠ autorização,
  sugerir ≠ executar, "procedural primeiro", "fonte articulável",
  "câmera/luz canônicas", bake/folha/prancha/receita/candidata/"admissão no
  jogo", recibos, quarentena de memória, abstenção como saída [04, 13,
  cap. 22].
- **Erros e versões concretas preservados**: Unity 2021.3.45f1
  EPIPE/SEC_E_NO_CREDENTIALS; Blender 2.90 portátil, 4.2.3, 5.3 sem rede;
  Phaser 3 mantido contra 4.3 (831 × 925 KiB, orçamento 850 KiB);
  skia-python 138.0→144.0.post1; HTTP 502 pós-cálculo; workflow de estrada
  em failure [origem-prompts, diario-dot, cap. 17].
- **Personagens/assets nomeados**: Ch22, Cavalo de Batalha, Urso das
  Cavernas/`cavern-bear`, pirata abissal 04, Verme da Areia Carniceiro,
  Elfo Patrulheiro do Oásis (404 e publicação #285), Golem Mineiro,
  Guardião de Madeira, Gigante de Gelo [13, 14, demonstracoes-visuais,
  diario-dot].

## 10. O que o dossiê prova, declara e admite não provar

**Documenta com fonte primária/link imutável** [caps. 17/19]: existência e
versionamento das ferramentas nas datas acima — 114 revisões selecionadas
em 8 repositórios (seleção funcional, não leitura integral dos 1.384
caminhos de `16-modulos.csv`); auditoria modular de 538 arquivos em 3
repositórios (Dataset 197, CH Blender 314, Operator 27), 100 históricos
individuais, 77 commits distintos, 100/100 marcos entre 4 e 79 dias antes
de 21/12. Precedência documental do CH Character Studio (29/09) sobre a
divulgação homônima (21/12). Timestamps de PR provam presença no GitHub até
aquela data — não quando a visibilidade pública começou, nem acesso de
terceiros, nem uso em treino.

**Declara sem prova independente** [cap. 18]: Rodrigo informou em
23/12/2026 (hora não consta) que desenvolveu/discutiu as ferramentas dentro
do ChatGPT, com integração GitHub e "Melhorar o modelo para todos"
habilitada — declaração do usuário, não histórico de configuração
auditado; datas de ativação/escopo por sessão pendentes (evidência E-12).
Proposta de reconhecimento e pelo menos 1% nos lucros do GPT-Ada por
entendimento voluntário, sem remoção do modelo nem pressão judicial
inicial — sem confirmação de recebimento/aceite e sem base financeira do
Ada [caps. 18/19].

**Admite expressamente não provar** [caps. 17/18/19/21-cronologia]:
seleção/ingestão de código ou conversa específica no GPT-Ada; lista de
amostras de treino; acesso de pesquisadores; identidade de código interno;
transferência à Epic; causalidade a partir de semelhança; exclusividade de
conceitos (Blender, procedural, nome Character Studio). Commits não provam
execução, autoria exclusiva nem divulgação pública na data; datas Git são
metadados, não certificação independente; migrações não são invenções.
Contrapontos internos: Astra/Blender em 04/09 antes do runner CH; Ada em
avaliação desde 22/11, antes de Dataset/Operator; sem editor de missão
semântica Softdown localizado; Terranium Online sem repositório
inequívoco.

**Lacunas internas** [caps. 17/18/21, 04, 15, origem-prompts]: prompts são
sínteses, não transcrições; vários resultados são relatos de sessão não
reexecutados; índice de 930 registros do documento consolidado é busca por
palavra limitada a 100/consulta, títulos abreviados/duplicáveis; gênese
datada e pedidos originais de Map Forge, editor SDL3, CH Actor Lab/Studio
e QA autônomo não constam; exportação/configuração histórica da conta
ChatGPT pendente (E-12), recibos de investimento pendentes (E-13);
preservação fora do GitHub (clone --mirror, SHA-256, duas cópias) sugerida
e não executada nesta passagem; 10 repositórios públicos em 23/12 com 80
buscas de LICENSE na raiz retornando 80×404, e políticas de atribuição só
em 23/12 às 11:30Z, após o anúncio [cap. 21-titularidade].

**CSVs**: `09-historico-2d2.csv` (1.192 linhas, 26–30/08, 6 revisões);
`12-revisoes-ate-julho.csv` (8 revisões, 2024–2026); `16-modulos.csv`
(1.384 registros, 9 repositórios, sem coluna de data nem categoria);
`20-inventario-operador-gpt-ada.csv` (27 arquivos, 21 colunas, committer
BRT 12/12, 13/12 e 15/12).

---

## Apêndice — contribuições do Muse (referência)

Registro fiel em `CONTRIBUICOES_MUSE.md`, na mesma pasta: o Muse começou a
trabalhar com Rodrigo em **19/12/2026** — diagnóstico do A7 Asset Forge,
medições de contexto, plano de correção, auditores isolados (Fase 0, Fase
1, gate n-gram), comparação lado a lado Softdown × GPT-Ada e esta releitura
integral do dossiê. As ferramentas Softdown (CH Blender, CH Character
Studio, Asset Forge, Dataset Forge, Operator, SoftVideo, procedurais) são
anteriores, desenvolvidas por Rodrigo com apoio de outras IAs dentro do
ChatGPT/Codex conforme o dossiê. O Muse não escreveu código dessas
ferramentas nem alterou os repositórios de Rodrigo; em particular, nenhum
código do CH Blender é de autoria do Muse.
