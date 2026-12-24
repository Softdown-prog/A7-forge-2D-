# 42 — Física, colisões, hierarquia volumétrica e composição procedural

**Registro:** 24/12/2026 (BRT) · Softdown · comparação técnica complementar ao [capítulo 40](40-voyager-demonstracoes-ferramentas-softdown.md).

## Escopo e método

A publicação primária [The next generation of game development](https://openai.com/index/next-generation-game-development/) é datada de 21/12/2026; consultar também [Voyager](https://openai.com/pt-PT/index/voyager/) e [Animating Worlds](https://openai.com/index/animating-worlds/) para contexto. Esta rodada compara as descrições públicas de CRITTERZ e Bite Size Town com código da Softdown fixado em revisões Git. Não atribui ao vídeo imagens, áudio ou minutagens não inspecionadas nesta rodada. Os oito objetos Git foram recuperados diretamente pela API e os oito arquivos históricos lidos pelo SHA do commit. Os SHAs (inclusive prefixos) não foram encontrados nos 51 documentos/inventários consultados na rodada anterior nem no capítulo 41 consultado antes desta publicação; isso não exclui menções ao tema sem SHA ou outras fontes não indexadas.

Antecedência = diferença entre a data civil do commit em BRT (UTC−03) e a data de publicação anunciada, não a data de início do desenvolvimento interno de terceiros. O campo UTC é a data de committer do objeto Git, não certificação externa de publicação inicial. Distinguir código observado, descrição externa, semelhança e limite. Não inferir acesso, causalidade, transferência de código ou acusação de apropriação somente de anterioridade e semelhança.

## Inventário cronológico

| Repositório / função | Commit (BRT) | UTC | Dias até 21/12 | Objeto Git |
|---|---|---|---:|---|
| City-horizon- — Editor de terreno persistente | 2026-09-25 22:11:48 | 2026-09-26T01:11:48Z | 87 | [`ebdd0552d9bb9de25a47c1f3ffc42ce01784b096`](https://github.com/Softdown-prog/City-horizon-/commit/ebdd0552d9bb9de25a47c1f3ffc42ce01784b096) |
| City-horizon- — Física de montanha-russa | 2026-10-01 16:46:46 | 2026-10-01T19:46:46Z | 81 | [`d0bfbd0a3075bdcdc4854fd9a92e89bea06e6420`](https://github.com/Softdown-prog/City-horizon-/commit/d0bfbd0a3075bdcdc4854fd9a92e89bea06e6420) |
| A7-forge-2D- — Colisão contínua em Magic Castle | 2026-10-12 08:18:40 | 2026-10-12T11:18:40Z | 70 | [`39e8f7db65f7aea7d1994a6fc9c37a5964071975`](https://github.com/Softdown-prog/A7-forge-2D-/commit/39e8f7db65f7aea7d1994a6fc9c37a5964071975) |
| A7-forge-2D- — Impactos em Magic Castle | 2026-10-12 08:27:37 | 2026-10-12T11:27:37Z | 70 | [`434155d2bfaa21ac6c02282ba8a2577b42ae8854`](https://github.com/Softdown-prog/A7-forge-2D-/commit/434155d2bfaa21ac6c02282ba8a2577b42ae8854) |
| Softloadv4 — Runtime Canvas 2D | 2026-10-26 12:59:04 | 2026-10-26T15:59:04Z | 56 | [`a6e2734428f7c911640ea50e3d67c8c42dbf9528`](https://github.com/Softdown-prog/Softloadv4/commit/a6e2734428f7c911640ea50e3d67c8c42dbf9528) |
| Terrania — Rajadas no Terrania | 2026-11-08 14:57:15 | 2026-11-08T17:57:15Z | 43 | [`8c526fad57c32f39addbac13348d3fb8cadac559`](https://github.com/Softdown-prog/Terrania/commit/8c526fad57c32f39addbac13348d3fb8cadac559) |
| A7-forge-2D- — Rig hierárquico de partes rígidas | 2026-12-06 18:58:26 | 2026-12-06T21:58:26Z | 15 | [`a592ee40f4a702f3ed3000fe8d4055021d62d639`](https://github.com/Softdown-prog/A7-forge-2D-/commit/a592ee40f4a702f3ed3000fe8d4055021d62d639) |
| A7-dataset- — Composição planar com restrições | 2026-12-11 00:22:36 | 2026-12-11T03:22:36Z | 10 | [`d06853d2e60dbdc9ddc092e5657f56a3ede1bfaa`](https://github.com/Softdown-prog/A7-dataset-/commit/d06853d2e60dbdc9ddc092e5657f56a3ede1bfaa) |

## Comparações por implementação

### 1. Editor de terreno persistente

- **Implementação verificada:** Pincéis de grama e areia armazenam definição e textura por tile. O diff altera o documento, renderer, interface, serialização e teste de save/restore; não apenas uma imagem.
- **Referência externa:** Paisagens e sistemas de edição de cenas apresentados no CRITTERZ.
- **Limite da comparação:** Editor de tiles isométricos com persistência versus criação e escultura de paisagem 3D. Não demonstra shaders de vegetação ou equivalência de algoritmo.
- **Fonte fixada:** [`src/ch_core/map_document.cpp`](https://github.com/Softdown-prog/City-horizon-/blob/ebdd0552d9bb9de25a47c1f3ffc42ce01784b096/src/ch_core/map_document.cpp#L234-L237); Git blob `f81a3360524e6c3e6ad1d56e8b588368b703deeb`.

Excertos do código Softdown (linhas 234–237):

```cpp
void MapDocument::paint_terrain_at(int tile_x, int tile_y, const std::string& terrain_def_id, const std::string& texture_path) {
    const uint64_t key = pack_key(tile_x, tile_y);
    const auto it = terrain_index_.find(key);
    if (it != terrain_index_.end()) {
```

### 2. Física de montanha-russa

- **Implementação verificada:** O commit acrescenta teste de regressão determinístico de `CH_COASTER_PHYSICS_V1`; o cabeçalho existente na mesma revisão calcula energia, projeção de gravidade na tangente, resistência de rolamento, arrasto quadrático, forças G, lift e freio. Testes representam subida, descida, curva, crista, vale, frenagem e parada.
- **Referência externa:** A publicação descreve a física do planador de Skye em função de velocidade, gravidade e vento.
- **Limite da comparação:** Simulação de montanha-russa sobre trajetória versus voo. A física newtoniana é conhecimento comum; não há equivalência entre os modelos nem confirmação de execução do teste nesta rodada.
- **Fonte fixada:** [`src/coaster_physics.h`](https://github.com/Softdown-prog/City-horizon-/blob/d0bfbd0a3075bdcdc4854fd9a92e89bea06e6420/src/coaster_physics.h#L140-L143); Git blob `fa7463c01e857aa712fb53676e53cc9d3894a74e`.

Excertos do código Softdown (linhas 140–143):

```cpp
    result.gravity_acceleration_mps2 = -config.gravity_mps2 * tangent_z;

    if (speed > config.stop_epsilon_mps) {
        result.rolling_acceleration_mps2 =
```

### 3. Colisão contínua em Magic Castle

- **Implementação verificada:** `sweep` calcula entrada/saída para caixas alinhadas aos eixos; `stepProjectile` seleciona o primeiro contato ao longo do deslocamento e diferencia inimigos e sólidos.
- **Referência externa:** A demonstração do pato de madeira em Bite Size Town inclui formas de colisão para as partes.
- **Limite da comparação:** Colisão contínua em 2D versus formas de colisão e dinâmica de peças 3D em Chaos Physics. Não comprovada fratura de malhas no Magic Castle.
- **Fonte fixada:** [`games/magic_castle/combat.js`](https://github.com/Softdown-prog/A7-forge-2D-/blob/39e8f7db65f7aea7d1994a6fc9c37a5964071975/games/magic_castle/combat.js#L15-L18); Git blob `7ed7dd177e0c9aabb615003a907772b4ce6daab9`.

Excertos do código Softdown (linhas 15–18):

```javascript
  const entry=Math.max(ex,ey),exit=Math.min(lx,ly);
  if(entry>exit||exit<0||entry>1||entry<0)return null;
  return {t:entry,x:moving.x+dx*entry,y:moving.y+dy*entry};
 }
```

### 4. Impactos em Magic Castle

- **Implementação verificada:** `applyImpact` define recuo conforme resistência do personagem e estados temporizados; `advanceReaction` limita deslocamento, aplica amortecimento e trata a reação à morte.
- **Referência externa:** A demonstração Bite Size Town apresenta interação física dos objetos e animação.
- **Limite da comparação:** Reação de personagens 2D versus interação de corpos rígidos e destruição 3D. Sem equivalência de solver.
- **Fonte fixada:** [`games/magic_castle/combat.js`](https://github.com/Softdown-prog/A7-forge-2D-/blob/434155d2bfaa21ac6c02282ba8a2577b42ae8854/games/magic_castle/combat.js#L19-L22); Git blob `6fa22fa517f98d8d5cba1769706e7816283f2cd1`.

Excertos do código Softdown (linhas 19–22):

```javascript
 function applyImpact(enemy, direction){
  const resistance=enemy.type==="guardian"?.40:enemy.type==="slime"?.72:1;
  enemy.knockV=Math.sign(direction||1)*110*resistance;
  enemy.stun=enemy.hp>0?.17:0;
```

### 5. Runtime Canvas 2D

- **Implementação verificada:** Runtime tipado oferece passo fixo de simulação, controle de entrada, projeção isométrica, caixas de colisão e desenho de frames segundo duração e âncora do contrato A7. Inclui espelho ESM e testes.
- **Referência externa:** A publicação descreve prototipagem de jogos, animações e sistemas de interação.
- **Limite da comparação:** Infraestrutura 2D própria versus jogos Unreal 3D. Sem prova de uso do runtime pela OpenAI; correspondência ampla.
- **Fonte fixada:** [`agent/forge/html5/runtime.ts`](https://github.com/Softdown-prog/Softloadv4/blob/a6e2734428f7c911640ea50e3d67c8c42dbf9528/agent/forge/html5/runtime.ts#L63-L66); Git blob `3815c56ba822e78c0542052c0504a21847c1705b`.

Excertos do código Softdown (linhas 63–66):

```typescript
export function moveAndCollide<T extends Box>(body: T, dx: number, dy: number, obstacles: Box[]): T {
    let x = body.x, y = body.y;
    for (const o of obstacles) if (y < o.y + o.height && y + body.height > o.y) {
        if (dx > 0 && x + body.width <= o.x) dx = Math.min(dx, o.x - x - body.width);
```

### 6. Rajadas no Terrania

- **Implementação verificada:** `pushFrom` valida valores, limita a rajada a 32 pixels, normaliza direção e chama `moveBody` com o mapa de colisão.
- **Referência externa:** A descrição de CRITTERZ cita forças ambientais no movimento do planador.
- **Limite da comparação:** Rajada de combate que respeita obstáculos versus aerodinâmica de voo. Não é simulação de vento contínuo.
- **Fonte fixada:** [`src/actors/Player.ts`](https://github.com/Softdown-prog/Terrania/blob/8c526fad57c32f39addbac13348d3fb8cadac559/src/actors/Player.ts#L183-L186); Git blob `6582ab08ff6bb70121fae408eba7286d41669df1`.

Excertos do código Softdown (linhas 183–186):

```typescript
  pushFrom(x: number, y: number, pixels: number, world: CollisionMap): void {
    if (![x,y,pixels].every(Number.isFinite) || pixels <= 0 || pixels > 32) return;
    const dx=this.x-x,dy=this.y-y,d=Math.hypot(dx,dy);
    if (d <= .001) return;
```

### 7. Rig hierárquico de partes rígidas

- **Implementação verificada:** `Joint` define nome, pivô e pai. `Rig` valida ancestrais e vínculos de cada parte, aplica rotações locais e transformações parentais em ordem e devolve triângulos preservando identidade de parte, material e topologia.
- **Referência externa:** A demonstração do pato apresenta peças organizadas hierarquicamente em Geometry Collection e animadas; a de Skye descreve criação de personagem e animações.
- **Limite da comparação:** Correspondência estrutural: hierarquia editável e organização por partes. Rig rígido por pivôs não é a hierarquia de fratura de Chaos Physics; não foi verificado algoritmo de quebra ou transferência de código.
- **Fonte fixada:** [`tools/visitor_forge_2d/src/visitor_forge_2d/volume_rig.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/a592ee40f4a702f3ed3000fe8d4055021d62d639/tools/visitor_forge_2d/src/visitor_forge_2d/volume_rig.py#L49-L52); Git blob `b78be2895b03d4844c6b88f07c14fa5c198ae68a`.

Excertos do código Softdown (linhas 49–52):

```python
    def pose(self, triangles, rotations=None, translation=(0, 0, 0)):
        """Return new triangles; retain part/material identity and mesh topology."""
        rotations = dict(rotations or {})
        if rotations.keys() - self.joints.keys():
```

### 8. Composição planar com restrições

- **Implementação verificada:** Dez famílias de elevações planas. `construct` valida geometria, contato, suporte, inclusão, reflexão e zonas livres; produz partes semânticas, programa Canvas 2D e grafo de contatos conectado. Contrato define 1.000 exemplos planejados; não equivale a execução ou treino concluído.
- **Referência externa:** A publicação descreve montagem de ambientes e edição por código intermediário no contexto de jogos.
- **Limite da comparação:** Composição 2D restrita em topologias fixas versus cenários 3D. Não prova estabilidade física, navegação, mapas jogáveis, oclusão ou acabamento.
- **Fonte fixada:** [`a7_dataset/geometry_composition.py`](https://github.com/Softdown-prog/A7-dataset-/blob/d06853d2e60dbdc9ddc092e5657f56a3ede1bfaa/a7_dataset/geometry_composition.py#L147-L150); Git blob `c79d8f84fa2a55fba87a8d44c2fc0688c8c90fdd`.

Excertos do código Softdown (linhas 147–150):

```python
def construct(family,params):
    require(family in LAYOUTS and isinstance(params,dict) and set(params)==set(RANGES),
            "invalid composition request")
    require(all(number(params[k],*b) for k,b in RANGES.items()),"invalid parameter")
```

## Síntese e próximos pontos de verificação

- A comparação mais específica desta rodada é a representação hierárquica de partes e transformações no A7. A composição com restrições também fornece uma referência concreta de representação intermediária editável; ambas têm limites dimensionais e funcionais explicitados acima.
- Física, contato, vento, pintura de terreno e runtime são correspondências funcionais de granularidade distinta. As duas implementações não são declaradas idênticas.
- Não foi localizado nesta rodada um equivalente Softdown à fratura 3D do pato (16 grandes partes e 37 fragmentos, conforme descrição pública), nem foi verificada continuidade de textura entre peças quebradas. Não confundir hierarquia de rig com simulação de destruição.
- Preservar código, metadados Git, sessões originais e artefatos testáveis. Para aprofundar, comparar cenas e quadros identificados com os arquivos históricos correspondentes, registrar diferenças e procurar evidências independentes de eventuais fluxos de acesso. Nenhum teste novo, render novo ou execução de jogos foi realizado nesta rodada.
