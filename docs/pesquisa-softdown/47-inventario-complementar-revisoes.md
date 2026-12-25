# 47 — Inventário complementar de revisões históricas da Softdown

**25/12/2026 — revisão documental.**

## Método e escopo

A triagem de referências de revisões no histórico de desenvolvimento, no intervalo de 26/08 a 20/12/2026, foi seguida de cruzamento literal dos SHAs completos com 41 capítulos Markdown do índice do acervo. Neste lote foram selecionadas 20 referências para consulta individual; 17 foram confirmadas diretamente pelos objetos Git retornados pelo GitHub e três referências antigas permaneceram indisponíveis. As datas abaixo são dos commits conforme os metadados recuperados, em UTC e BRT (UTC−03:00), não datas presumidas de criação material, nem de primeira publicação.

Este capítulo cataloga somente os 17 commits confirmados, em 9 repositórios, com mensagens, arquivos e links fixos. Não publica conversas privadas, não transforma referências pendentes em registros confirmados, nem afirma que todos os commits são mecanismos novos. Nenhum teste foi executado nesta rodada; os metadados e listas de arquivos foram conferidos. Não é uma conclusão sobre uso por terceiros.

## 1. Tabela cronológica

| Data BRT | Data UTC | Repositório | SHA completo | Natureza da alteração | Arquivos |
|---|---|---|---|---|---:|
| 2026-09-24 22:16:38 | 2026-09-25T01:16:38Z | City-horizon- | [`71d46e562595dd3578c4bac13f924eab70a3309c`](https://github.com/Softdown-prog/City-horizon-/commit/71d46e562595dd3578c4bac13f924eab70a3309c) | Refinamento da profundidade da fachada de bilheteria e conceito visual de acabamento. | 4 |
| 2026-09-26 18:05:24 | 2026-09-26T21:05:24Z | City-horizon- | [`416e24e961d7adee72baf2b0cc8e6823347563ee`](https://github.com/Softdown-prog/City-horizon-/commit/416e24e961d7adee72baf2b0cc8e6823347563ee) | Restauração de controles interativos de preços do serviço. | 1 |
| 2026-09-27 19:06:39 | 2026-09-27T22:06:39Z | City-horizon- | [`ace64409e0327c0ef4349232be95385ffe841612`](https://github.com/Softdown-prog/City-horizon-/commit/ace64409e0327c0ef4349232be95385ffe841612) | Ajuste da coroa do guarda-chuva do personagem e comparação em escala de jogo. | 4 |
| 2026-10-12 10:45:38 | 2026-10-12T13:45:38Z | A7-forge-2D- | [`86d964930b74b0902dc008d940985e724041aba3`](https://github.com/Softdown-prog/A7-forge-2D-/commit/86d964930b74b0902dc008d940985e724041aba3) | Base do simulador Lan House em TypeScript/Canvas e configuração de três workers de CI. | 24 |
| 2026-10-12 11:26:37 | 2026-10-12T14:26:37Z | A7-forge-2D- | [`4ed3ed4a3d0b7b781f0330bcbf5b1dcc1cba8f73`](https://github.com/Softdown-prog/A7-forge-2D-/commit/4ed3ed4a3d0b7b781f0330bcbf5b1dcc1cba8f73) | Renderização de cômodo isométrico sem teto e documentação do progresso. | 5 |
| 2026-10-24 19:03:59 | 2026-10-24T22:03:59Z | Softloadv4 | [`8c22ef57f24477e0525ecfd3c6d1090f8632c4b8`](https://github.com/Softdown-prog/Softloadv4/commit/8c22ef57f24477e0525ecfd3c6d1090f8632c4b8) | Ajuste de dependências de tipagem React para o corpus Solaris TSX. | 2 |
| 2026-10-24 19:18:01 | 2026-10-24T22:18:01Z | Softloadv4 | [`4d58623800789a794e7f454888dca139c6563db1`](https://github.com/Softdown-prog/Softloadv4/commit/4d58623800789a794e7f454888dca139c6563db1) | Migração de CLIs de diagnóstico e limpeza Solaris para TypeScript. | 10 |
| 2026-10-29 15:18:42 | 2026-10-29T18:18:42Z | Terrania | [`bf0f83ac619bcab6cceaf9ed1a2786cee26a0678`](https://github.com/Softdown-prog/Terrania/commit/bf0f83ac619bcab6cceaf9ed1a2786cee26a0678) | Separação do motor RPG, HUD e renderização, com documentação de custos/deploy. | 11 |
| 2026-10-30 22:43:12 | 2026-10-31T01:43:12Z | Painel | [`fc155ef8a7679e96ee5616cbced8191cedcb7907`](https://github.com/Softdown-prog/Painel/commit/fc155ef8a7679e96ee5616cbced8191cedcb7907) | Visualização em tempo real das revisões GitHub e VPS. | 8 |
| 2026-10-30 23:10:18 | 2026-10-31T02:10:18Z | Painel | [`ad126fd5af61cef71d749291a53134d253db37ec`](https://github.com/Softdown-prog/Painel/commit/ad126fd5af61cef71d749291a53134d253db37ec) | Correção da apresentação e preservação de estados de revisões nas linhas. | 10 |
| 2026-11-01 01:48:19 | 2026-11-01T04:48:19Z | Data_libray | [`a7d33c8db9ba94faab2e57db6174f6dc6c38a0cb`](https://github.com/Softdown-prog/Data_libray/commit/a7d33c8db9ba94faab2e57db6174f6dc6c38a0cb) | Ajuste de estilo e tipos Python no catálogo; manutenção, não novo mecanismo. | 1 |
| 2026-11-01 01:55:52 | 2026-11-01T04:55:52Z | Data_libray | [`5089a366a24d5a5a274f53d12bf3f71262d10cf3`](https://github.com/Softdown-prog/Data_libray/commit/5089a366a24d5a5a274f53d12bf3f71262d10cf3) | Formatação Rust de uma asserção de capacidade; manutenção, não novo mecanismo. | 1 |
| 2026-12-05 10:51:34 | 2026-12-05T13:51:34Z | Ch_blender | [`82a7e06b910ca8a242e419c0f3c8747158f7ef4e`](https://github.com/Softdown-prog/Ch_blender/commit/82a7e06b910ca8a242e419c0f3c8747158f7ef4e) | Isolamento de perfil de sprites e contrato de exportação de atlas. | 4 |
| 2026-12-05 11:22:49 | 2026-12-05T14:22:49Z | SoftVideo-Engine | [`003bd85527cf1aee5f3ead8ab62ec0ff01b49b30`](https://github.com/Softdown-prog/SoftVideo-Engine/commit/003bd85527cf1aee5f3ead8ab62ec0ff01b49b30) | Configuração de quadros e legendas literais de clipes. | 12 |
| 2026-12-05 11:26:12 | 2026-12-05T14:26:12Z | SoftVideo-Engine | [`d581e54134f6db1d1f41c925c2f060726f5d022f`](https://github.com/Softdown-prog/SoftVideo-Engine/commit/d581e54134f6db1d1f41c925c2f060726f5d022f) | Mixagem opcional de áudio original e trilha. | 12 |
| 2026-12-09 20:06:34 | 2026-12-09T23:06:34Z | A7-dataset- | [`361802896a34b00c22cf228dd9324c6893c0be5f`](https://github.com/Softdown-prog/A7-dataset-/commit/361802896a34b00c22cf228dd9324c6893c0be5f) | Perfil estendido com cinco fórmulas procedurais de relevo. | 9 |
| 2026-12-09 20:20:50 | 2026-12-09T23:20:50Z | A7-dataset- | [`bd0d30c3b8176f7f04f022fc0793449a13951dcc`](https://github.com/Softdown-prog/A7-dataset-/commit/bd0d30c3b8176f7f04f022fc0793449a13951dcc) | Cinco modelos procedurais de aparência de materiais. | 12 |

## 2. Inventário de arquivos por revisão

### City-horizon- — `71d46e562`

- Mensagem original do commit: Refine ticket booth facade depth and add finish review concept
- Arquivos identificados no retorno do GitHub: `C++/MapForge2/concepts/ticket_booth_finish_v1/README.md`, `C++/MapForge2/concepts/ticket_booth_finish_v1/finish_study.png`, `C++/MapForge2/concepts/ticket_booth_finish_v1/finish_study_192px.png`, `C++/MapForge2/src/building_facade_renderer.cpp`.

### City-horizon- — `416e24e96`

- Mensagem original do commit: fix: restore interactive service price controls
- Arquivos identificados no retorno do GitHub: `src/main.cpp`.

### City-horizon- — `ace64409e`

- Mensagem original do commit: art: raise CH Blender umbrella crown and compare at gameplay scale
- Arquivos identificados no retorno do GitHub: `tools/ch_actor_lab/README.md`, `tools/ch_actor_lab/compose_blender_umbrella_study.py`, `tools/ch_blender/jobs/character.actor_umbrella.proxy.004.job.json`, `tools/tycoon_photo_studio/build_actor_umbrella_guarded.py`.

### A7-forge-2D- — `86d964930`

- Mensagem original do commit: feat(lan-house): bootstrap TypeScript Canvas tycoon, game design and 3-worker CI pool
- Arquivos identificados no retorno do GitHub: `.github/workflows/lan-house-simulator.yml`, `games/lan_house_simulator/README.md`, `games/lan_house_simulator/assets/README.md`, `games/lan_house_simulator/assets/audio/README.md`, `games/lan_house_simulator/authoring/recipes/vending_machine_study.json`, `games/lan_house_simulator/docs/ARCHITECTURE.md`, `games/lan_house_simulator/docs/BACKLOG.md`, `games/lan_house_simulator/docs/GAME_DESIGN.md`, `games/lan_house_simulator/docs/WORKER_POOL.md`, `games/lan_house_simulator/index.html`, `games/lan_house_simulator/package.json`, `games/lan_house_simulator/scripts/audit.mjs`, `games/lan_house_simulator/scripts/build.mjs`, `games/lan_house_simulator/scripts/serve.mjs`, `games/lan_house_simulator/src/main.ts`, `games/lan_house_simulator/src/render/isometric.ts`, `games/lan_house_simulator/src/render/scene.ts`, `games/lan_house_simulator/src/sim/economy.ts`, `games/lan_house_simulator/src/sim/engine.ts`, `games/lan_house_simulator/src/sim/types.ts`, `games/lan_house_simulator/src/ui/nineSlice.ts`, `games/lan_house_simulator/style.css`, `games/lan_house_simulator/tests/simulation.test.mjs`, `games/lan_house_simulator/tsconfig.json`.

### A7-forge-2D- — `4ed3ed4a3`

- Mensagem original do commit: feat(lhs): render floating roofless isometric room and record tech progression
- Arquivos identificados no retorno do GitHub: `games/lan_house_simulator/docs/ARCHITECTURE.md`, `games/lan_house_simulator/docs/BACKLOG.md`, `games/lan_house_simulator/docs/GAME_DESIGN.md`, `games/lan_house_simulator/src/main.ts`, `games/lan_house_simulator/src/render/scene.ts`.

### Softloadv4 — `8c22ef57f`

- Mensagem original do commit: fix(ci): install React typings for Solaris TSX code corpus
- Arquivos identificados no retorno do GitHub: `package-lock.json`, `package.json`.

### Softloadv4 — `4d5862380`

- Mensagem original do commit: refactor(ts): migrate untouched Solaris cleanup and diagnostic CLIs with typed CommonJS mirrors
- Arquivos identificados no retorno do GitHub: `.github/workflows/softload-typescript-gate.yml`, `docs/typescript-migration-v4.md`, `package.json`, `scripts/diagnostico-sweep.js`, `scripts/diagnostico-sweep.ts`, `scripts/limparProjetosSolarisExpirados.js`, `scripts/limparProjetosSolarisExpirados.ts`, `scripts/typescript-mirror-sources.json`, `scripts/typescriptCliSmoke.test.js`, `tsconfig.json`.

### Terrania — `bf0f83ac6`

- Mensagem original do commit: refactor: separar motor de RPG, HUD e renderização; documentar deploy e custos
- Arquivos identificados no retorno do GitHub: `.dockerignore`, `README.md`, `docs/ARQUITETURA.md`, `docs/ESTRUTURA_E_CUSTOS.md`, `src/engine/OfflineSimulation.ts`, `src/game/Game.ts`, `src/render/WorldRenderer.ts`, `src/storage/localSave.ts`, `src/ui/CanvasScene.ts`, `src/ui/Hud.ts`, `tests/simulation.test.ts`.

### Painel — `fc155ef8a`

- Mensagem original do commit: feat: visual live revision statuses GitHub → VPS
- Arquivos identificados no retorno do GitHub: `docs/TAREFAS-CODEX.md`, `index.html`, `package.json`, `revision-activity-ui.js`, `revision-activity-ui.ts`, `revisions.css`, `script.js`, `server/revision-activity-ui.test.mjs`.

### Painel — `ad126fd5a`

- Mensagem original do commit: fix: status indicators in revision rows instead of separate cards
- Arquivos identificados no retorno do GitHub: `docs/TAREFAS-CODEX.md`, `index.html`, `package.json`, `revision-activity-ui.js`, `revision-activity-ui.ts`, `revisions-ui.js`, `revisions-ui.ts`, `revisions.css`, `server/revision-activity-ui.test.mjs`, `server/revisions-ui.test.mjs`.

### Data_libray — `a7d33c8db`

- Mensagem original do commit: fix(lint): comply with Python type and conditional style rules
- Arquivos identificados no retorno do GitHub: `scripts/catalog.py`.

### Data_libray — `5089a366a`

- Mensagem original do commit: style(rust): apply rustfmt to second capacity assertion
- Arquivos identificados no retorno do GitHub: `rust/concurrency/bounded-dispatcher/src/lib.rs`.

### Ch_blender — `82a7e06b9`

- Mensagem original do commit: feat(terrania): isolate sprite profile and atlas export contract
- Arquivos identificados no retorno do GitHub: `docs/TERRANIA_PROFILE_V1.md`, `tools/terrania/pack.py`, `tools/terrania/profile.json`, `tools/terrania/test_pack.py`.

### SoftVideo-Engine — `003bd8552`

- Mensagem original do commit: feat: configurable video frames and literal clip captions
- Arquivos identificados no retorno do GitHub: `.github/workflows/ci.yml`, `AGENTS.md`, `README.md`, `docs/STYLE.md`, `internal/render/arguments.go`, `internal/render/engine.go`, `internal/render/style.go`, `internal/render/style_test.go`, `internal/timeline/project.go`, `internal/timeline/style.go`, `internal/timeline/style_test.go`, `internal/timeline/validate.go`.

### SoftVideo-Engine — `d581e5413`

- Mensagem original do commit: feat: optional original audio and soundtrack mixing
- Arquivos identificados no retorno do GitHub: `README.md`, `docs/AUDIO.md`, `docs/JOBS.md`, `docs/RENDER.md`, `internal/render/arguments.go`, `internal/render/audio.go`, `internal/render/audio_test.go`, `internal/render/engine.go`, `internal/timeline/audio.go`, `internal/timeline/audio_test.go`, `internal/timeline/project.go`, `internal/timeline/validate.go`.

### A7-dataset- — `361802896`

- Mensagem original do commit: feat(dataset): add extended profile with five original relief formulas
- Arquivos identificados no retorno do GitHub: `.github/workflows/ci.yml`, `README.md`, `a7_dataset/__init__.py`, `a7_dataset/__main__.py`, `a7_dataset/batch.py`, `a7_dataset/geometry.py`, `docs/CONTRACT.md`, `docs/ROADMAP.md`, `tests/test_profiles.py`.

### A7-dataset- — `bd0d30c3b`

- Mensagem original do commit: feat(dataset): add five original procedural material appearance models
- Arquivos identificados no retorno do GitHub: `.github/workflows/ci.yml`, `README.md`, `a7_dataset/__init__.py`, `a7_dataset/__main__.py`, `a7_dataset/audit.py`, `a7_dataset/batch.py`, `a7_dataset/materials.py`, `a7_dataset/render.py`, `docs/CONTRACT.md`, `docs/MATERIALS.md`, `docs/ROADMAP.md`, `tests/test_materials.py`.

## 3. Delimitação

As referências documentam atividades de desenvolvimento em interfaces e renderização de jogos, ferramentas de diagnóstico, acompanhamento de publicação, preparação de assets e vídeo, geração procedural de datasets e manutenção. Os dois commits do Data Library são ajustes de estilo, não novos mecanismos de recuperação. O commit de tipagem do Solaris é ajuste de dependência, não introdução do agente. A referência de revisão anterior à apresentação pública de outro produto, isoladamente, não estabelece identidade de implementação ou transferência de material.

As três referências indisponíveis não entram na contagem verificada. O restante do inventário aguarda conferência individual, inclusive deduplicação contra anexos, inventários e versões que possam conter SHAs abreviados. Não se afere autoria, licença ou dano econômico a partir de uma simples contagem de commits.
