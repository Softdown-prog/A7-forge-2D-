# 43 — Materiais, texturas, iluminação e animação mecânica

**Registro:** 24/12/2026 (BRT) · Softdown · complemento aos capítulos [40](40-voyager-demonstracoes-ferramentas-softdown.md) e [42](42-fisica-colisoes-hierarquia-composicao.md).

## Método e fontes

Comparação com [Animating Worlds](https://openai.com/index/animating-worlds/), seções Animation studies, From code to screen e Making a scene your own; [Voyager](https://openai.com/pt-PT/index/voyager/); e [The next generation of game development](https://openai.com/index/next-generation-game-development/). Os trechos técnicos do site oficial permitem identificar as funções demonstradas mesmo quando o player não carrega. Nesta rodada não houve inspeção quadro a quadro nova: as descrições/excertos públicos foram consultados e a observação direta anterior de Nocturne permanece a do capítulo 40, sem novas posições de vídeo.

Busca GitHub em 14 termos de materiais/renderização e 10 termos de mecânica ferroviária/atrações, com corte anterior a 21/12/2026. Deduplicação dos prefixos de 8 caracteres dos SHAs em 55 arquivos indexados (incluindo inventários CSV e documentos externos). Foram selecionados 14 objetos Git com diff consultado e 14 fontes históricas lidas na revisão indicada. A ausência do SHA nesses documentos não significa que a ferramenta ou o assunto não tenha sido descrito em outro capítulo; por isso são adições de referências, não catorze invenções distintas. Datas de committer em UTC e sua conversão para BRT; dias até 21/12 representam diferença civil até anúncio de referência, não data de criação interna da OpenAI. Nenhum teste, render ou benchmark novo foi executado.

## Matriz cronológica

| Repositório / implementação | BRT (UTC−03) | UTC | Dias | Commit |
|---|---|---|---:|---|
| City-horizon- — Reflexo isolado nos componentes de vidro | 2026-09-20 08:25:15 | 2026-09-20T11:25:15Z | 92 | [`8d0edba9ed68e21e8f368e47a09aefed0412d303`](https://github.com/Softdown-prog/City-horizon-/commit/8d0edba9ed68e21e8f368e47a09aefed0412d303) |
| City-horizon- — Iluminação de folhagem com proteção alpha | 2026-09-27 22:13:48 | 2026-09-28T01:13:48Z | 85 | [`b491bfa0f3c50a5f243c5e89a30987110db6f758`](https://github.com/Softdown-prog/City-horizon-/commit/b491bfa0f3c50a5f243c5e89a30987110db6f758) |
| City-horizon- — Scene Composer V2: iluminação e materiais independentes | 2026-09-29 09:36:34 | 2026-09-29T12:36:34Z | 83 | [`46ec458186d19f59965137c86ee2bf455352fb94`](https://github.com/Softdown-prog/City-horizon-/commit/46ec458186d19f59965137c86ee2bf455352fb94) |
| City-horizon- — Madeira procedural dos dormentes ferroviários | 2026-10-01 15:21:49 | 2026-10-01T18:21:49Z | 81 | [`2dff6f72976041bec30f9555895fff0a5a92178b`](https://github.com/Softdown-prog/City-horizon-/commit/2dff6f72976041bec30f9555895fff0a5a92178b) |
| City-horizon- — Carrossel: rotação e máscara sincronizada | 2026-10-01 18:58:04 | 2026-10-01T21:58:04Z | 81 | [`87ce121a2b01d754c72352c8cda0e173e1a76b61`](https://github.com/Softdown-prog/City-horizon-/commit/87ce121a2b01d754c72352c8cda0e173e1a76b61) |
| City-horizon- — Animação pendular do barco pirata | 2026-10-03 16:11:13 | 2026-10-03T19:11:13Z | 79 | [`c69040994ed77aa51964eced295997b308dffa3c`](https://github.com/Softdown-prog/City-horizon-/commit/c69040994ed77aa51964eced295997b308dffa3c) |
| Ch_blender — CH Texture Forge: receitas de materiais | 2026-10-04 18:29:30 | 2026-10-04T21:29:30Z | 78 | [`16f8e77c96cd764f38442c363a46b5da9a8059dd`](https://github.com/Softdown-prog/Ch_blender/commit/16f8e77c96cd764f38442c363a46b5da9a8059dd) |
| City-horizon- — Acopladores metálicos articulados de trem | 2026-10-10 13:27:54 | 2026-10-10T16:27:54Z | 72 | [`686348e4bb5e0ee7960385c86633781379869788`](https://github.com/Softdown-prog/City-horizon-/commit/686348e4bb5e0ee7960385c86633781379869788) |
| A7-forge-2D- — Volume Engine: textura no espaço e mapa de sombras | 2026-12-06 17:57:13 | 2026-12-06T20:57:13Z | 15 | [`c0608fc94475d0ed45f193c19fc4a0d7065b5dd0`](https://github.com/Softdown-prog/A7-forge-2D-/commit/c0608fc94475d0ed45f193c19fc4a0d7065b5dd0) |
| A7-forge-2D- — Perfis de textura, rugosidade, metal e emissão | 2026-12-06 17:57:35 | 2026-12-06T20:57:35Z | 15 | [`d7487be8ae48f359d7771609d605f5f04a3e761c`](https://github.com/Softdown-prog/A7-forge-2D-/commit/d7487be8ae48f359d7771609d605f5f04a3e761c) |
| A7-dataset- — Sombras e reflexos especulares como camadas | 2026-12-12 02:09:44 | 2026-12-12T05:09:44Z | 9 | [`d332d3b83e503001fc925ef6cf88a221d431f028`](https://github.com/Softdown-prog/A7-dataset-/commit/d332d3b83e503001fc925ef6cf88a221d431f028) |
| A7-dataset- — Projeção de materiais em superfície curva | 2026-12-12 16:48:39 | 2026-12-12T19:48:39Z | 9 | [`8adff5f448d533cf8f5f7dd06950954639cbf81a`](https://github.com/Softdown-prog/A7-dataset-/commit/8adff5f448d533cf8f5f7dd06950954639cbf81a) |
| A7-dataset- — Drawing Lab: desgaste não destrutivo | 2026-12-12 16:56:34 | 2026-12-12T19:56:34Z | 9 | [`48885a726a4a07beafe5516ef047b1d8c7e63956`](https://github.com/Softdown-prog/A7-dataset-/commit/48885a726a4a07beafe5516ef047b1d8c7e63956) |
| A7-dataset- — Estúdio de mapas de superfície e iluminação | 2026-12-12 19:13:37 | 2026-12-12T22:13:37Z | 9 | [`02c148f2bc3294986d6becdc59824877229af2cc`](https://github.com/Softdown-prog/A7-dataset-/commit/02c148f2bc3294986d6becdc59824877229af2cc) |

## Código-fonte histórico e comparação por módulo

### Reflexo isolado nos componentes de vidro

- **Demonstração de referência:** Linea / Nocturne for Jointed Rail.
- **Implementação Softdown:** Máscara de candidatos por crominância e filtro de componentes conectados por dimensão/área para manter reflexos estilizados nas janelas e não nas paredes. Pós-processamento do bake Blender, sem alterar câmera/pivô/luz mundial.
- **Ponto de comparação:** Linea descreve reflexão e refração no vidro; Nocturne foi comparado visualmente no cap. 40.
- **Limites:** Reflexos desenhados por máscara 2D, não traçado óptico nas interfaces do vidro, não verificação visual nova de Nocturne.
- **Fonte:** [`tools/tycoon_photo_studio/stylize_building_2d.py`](https://github.com/Softdown-prog/City-horizon-/blob/8d0edba9ed68e21e8f368e47a09aefed0412d303/tools/tycoon_photo_studio/stylize_building_2d.py#L58-L65) · blob Git `3fc5e484bb98427a763de7605e5784941230fe1b`.

Excertos do código versionado (linhas 58–65):

```python
def build_glass_mask(image: Image.Image) -> Image.Image:
    """Return a binary mask containing only window-sized teal components.

    Earlier revisions applied the reflection convention directly from colour.
    Shadowed plaster can enter the same blue/teal range after the Blender bake,
    producing diagonal reflection stripes across masonry. Here colour is only a
    candidate test. Connected components that are too large to be a window are
    rejected, so reflection bands cannot escape into wall surfaces.
```

### Iluminação de folhagem com proteção alpha

- **Demonstração de referência:** Votive / The Carry.
- **Implementação Softdown:** Máscara vertical de luz na copa, recortada pela cobertura opaca; zonas de realce no topo e sombra na base e separação interna. Evita aplicar iluminação fora da forma.
- **Ponto de comparação:** Votive descreve folha e materiais; The Carry demonstra alterações de iluminação e vegetação.
- **Limites:** Tratamento de sprites 2D, sem simulação de gota, verniz físico ou deformação por vento.
- **Fonte:** [`tools/visitor_forge_2d/src/visitor_forge_2d/core/render_finish.py`](https://github.com/Softdown-prog/City-horizon-/blob/b491bfa0f3c50a5f243c5e89a30987110db6f758/tools/visitor_forge_2d/src/visitor_forge_2d/core/render_finish.py#L66-L79) · blob Git `a476b942168a80d76de204e24a3f55a4505e6c02`.

Excertos do código versionado (linhas 66–79):

```python
def _apply_vertical_lighting(work: Image.Image, alpha: Image.Image, cfg: dict) -> Image.Image:
    if not cfg:
        return work

    max_y_fraction = float(cfg.get("canopyMaxYFraction", 1.0))
    canopy = _cap_mask(work.size, max_y_fraction)
    opaque = alpha.point(lambda p: 255 if p > 0 else 0)
    canopy = ImageChops.multiply(canopy, opaque)

    top_strength = _clamp01(float(cfg.get("topWarmStrength", 0.0)))
    if top_strength > 0.0:
        top_end = float(cfg.get("topWarmEndFraction", 0.58))
        top_mask = _vertical_mask(work.size, 0.0, top_end, rising=False)
        top_mask = ImageChops.multiply(top_mask, canopy)
```

### Scene Composer V2: iluminação e materiais independentes

- **Demonstração de referência:** The Carry / Refuge.
- **Implementação Softdown:** Grafo de cena 2D determinístico e materiais reutilizáveis: madeira com grão orientado e seed, metal pintado, pedra, corda, gradientes. Efeitos de sombra, contorno, realce, chanfro e oclusão por máscaras; direção de luz configurável.
- **Ponto de comparação:** A demonstração The Carry varia luz e aparência de uma mesma cena; Refuge monta objetos e seus materiais via código.
- **Limites:** Pintura 2D e oclusão aproximada, não transporte físico de luz 3D. V4 já consta no cap. 40; V2 é revisão anterior adicional, não novo produto.
- **Fonte:** [`tools/visitor_forge_2d/src/visitor_forge_2d/core/scene_composer_v2.py`](https://github.com/Softdown-prog/City-horizon-/blob/46ec458186d19f59965137c86ee2bf455352fb94/tools/visitor_forge_2d/src/visitor_forge_2d/core/scene_composer_v2.py#L145-L151) · blob Git `0668f1dc5607b6702200c44cc3064fb7b5d12b3c`.

Excertos do código versionado (linhas 145–151):

```python
            for x in range(size[0]): pix[x,y]=_lerp(inner,outer,min(1.0,math.hypot(x-cx,y-cy)/radius))
    elif kind=="wood":
        image=_gradient(size,_color(spec.get("light","#C08A55"),label+".light"),_color(spec.get("dark","#5A311E"),label+".dark"),True); grain=Image.new("RGBA",size,(0,0,0,0)); gd=ImageDraw.Draw(grain); rng=random.Random(seed); axis=spec.get("grainAxis","x")
        for _ in range(int(_num(spec.get("grainLines",46),label+".grainLines"))):
            tone=_color(spec.get("grainColor","#2B160F45"),label+".grainColor")
            if axis=="x":
                y=rng.randrange(size[1]); x0=rng.randrange(max(1,size[0]//4)); x1=rng.randrange(max(x0+1,size[0]//2),size[0]+1); gd.line((x0,y,x1,y+rng.randint(-2,2)*SCALE),fill=tone,width=max(1,SCALE//2))
```

### Carrossel: rotação e máscara sincronizada

- **Demonstração de referência:** Fall / The Carry.
- **Implementação Softdown:** Contrato define 48 amostras em 360 graus, passo 7,5 graus, 8 fps, período 6 s; exclui frame duplicado de fechamento; máscara de recoloração acompanha frame/direção/pivô/canvas da beleza e preserva faixas fixas.
- **Ponto de comparação:** Fall organiza partes radiais e movimento; The Carry altera materiais e aparência sem descartar cena.
- **Limites:** Contrato de exportação de sprites e recoloração, não prova de simulação planetária nem render novo; distinta de roda-gigante já analisada.
- **Fonte:** [`tools/tycoon_photo_studio/assets/park_carousel_city_horizon_01.carousel.json`](https://github.com/Softdown-prog/City-horizon-/blob/87ce121a2b01d754c72352c8cda0e173e1a76b61/tools/tycoon_photo_studio/assets/park_carousel_city_horizon_01.carousel.json#L134-L149) · blob Git `04245df45d19d224c46755983105ebd6456f7766`.

Excertos do código versionado (linhas 134–149):

```json
  "animation": {
    "contract": "CH_CAROUSEL_ROTATION_V1",
    "frameStart": 1,
    "frameEnd": 48,
    "frameCount": 48,
    "fps": 8,
    "looping": true,
    "fullRotationDegrees": 360.0,
    "angularStepDegrees": 7.5,
    "loopClosureFrame": 49,
    "exportLoopClosureFrame": false,
    "rotationPeriodSeconds": 6.0,
    "samplingPolicy": "48_unique_samples_no_duplicate_360_frame",
    "motion": "one_full_carousel_rotation_with_gentle_horse_bob"
  },
  "colorMask": {
```

### Madeira procedural dos dormentes ferroviários

- **Demonstração de referência:** Nocturne for Jointed Rail / Bite Size Town.
- **Implementação Softdown:** Três cores/rugosidades de madeira para dormentes, seleção determinística por índice, pequenos acentos de veios/desgaste acima do topo para sobreviver à redução do sprite.
- **Ponto de comparação:** Nocturne envolve cenário ferroviário; Bite Size Town descreve veios de madeira coerentes entre peças.
- **Limites:** Acentos esparsos e variações discretas, não mapeamento contínuo de veios em peças fraturadas.
- **Fonte:** [`tools/tycoon_photo_studio/build_rail_track_guarded.py`](https://github.com/Softdown-prog/City-horizon-/blob/2dff6f72976041bec30f9555895fff0a5a92178b/tools/tycoon_photo_studio/build_rail_track_guarded.py#L119-L136) · blob Git `153859d86d79e5d74b1b93f65d35793958222942`.

Excertos do código versionado (linhas 119–136):

```python
        timber = timber_variants[index % len(timber_variants)]
        sleeper = _box(
            f"Sleeper_{index:02d}", (x, 0.0, ballast_h + sleeper_h * 0.5),
            (sleeper_w, sleeper_len, sleeper_h), timber, root,
            "rail.sleeper", ground_contact=False,
        )
        sleeper["paintVariant"] = index % len(timber_variants)

        # Sparse deterministic painted grain/wear accents. These sit just above
        # the sleeper top, remain broad enough to survive gameplay downsampling,
        # and avoid noisy photorealistic wood texture.
        if index % 3 != 1:
            grain_y = (-0.22 if index % 2 == 0 else 0.18) * sleeper_len
            _box(
                f"SleeperGrain_{index:02d}",
                (x, grain_y, ballast_h + sleeper_h + 0.004),
                (sleeper_w * 0.70, sleeper_len * 0.28, 0.008),
                timber_grain, root,
```

### Animação pendular do barco pirata

- **Demonstração de referência:** Fall / Refuge.
- **Implementação Softdown:** Builder Blender cria SwingPivot filho da raiz, reaplica parent preservando matriz mundial às partes móveis, define eixo Y, 12 frames a 8 fps, amplitude 35 graus, posições de passageiros e overlays por direção. Movimento senoidal em angles().
- **Ponto de comparação:** Fall organiza anel, rotor, raios e partes móveis da estação; Refuge ilustra montagem mecânica por componentes.
- **Limites:** Animação determinística de brinquedo mecânico, não cálculo de velocidade/rotação de vela solta ou simulação de forças atmosféricas. Não é a mesma geometria.
- **Fonte:** [`tools/tycoon_photo_studio/build_pirate_ship_swing_passengers.py`](https://github.com/Softdown-prog/City-horizon-/blob/c69040994ed77aa51964eced295997b308dffa3c/tools/tycoon_photo_studio/build_pirate_ship_swing_passengers.py#L74-L91) · blob Git `36c74507c85e8a19464f5845bca578263b9e9e41`.

Excertos do código versionado (linhas 74–91):

```python
def _make_swing_pivot(root, c):
    pz = float(c["dimensions"]["pivotZ"])
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, pz))
    pivot = bpy.context.object
    pivot.name = "SwingPivot"
    pivot.parent = root
    pivot["rotationAxis"] = "Y"
    pivot["motionProfile"] = "pendulum_sinusoidal"
    pivot["frameCount"] = FRAME_COUNT
    pivot["fps"] = FPS
    pivot["amplitudeDegrees"] = AMPLITUDE_DEGREES

    for obj in list(bpy.context.scene.objects):
        if obj == pivot or obj == root:
            continue
        if _moving_name(obj.name):
            _preserve_reparent(obj, pivot)
    return pivot
```

### CH Texture Forge: receitas de materiais

- **Demonstração de referência:** Refuge / Provenance / Linea.
- **Implementação Softdown:** Receitas com seed, tamanho, paleta e parâmetros de grão para madeira, pedra, concreto, asfalto, metal pintado e casca. O pacote tem seis famílias e registros individuais, inclusive madeira com grainScale e warp.
- **Ponto de comparação:** Receita e biblioteca de aparência procedural para diferentes materiais. O excerto público de Provenance identifica padrão têxtil e Refuge discrimina materiais de componentes.
- **Limites:** É configuração de texturas, não uma simulação de tecido, corrosão química ou modelo volumétrico de gelo. O pacote não é, sozinho, prova de render executado.
- **Fonte:** [`tools/ch_texture_forge/recipes/core_pack_v1.json`](https://github.com/Softdown-prog/Ch_blender/blob/16f8e77c96cd764f38442c363a46b5da9a8059dd/tools/ch_texture_forge/recipes/core_pack_v1.json#L4-L12) · blob Git `bcbad01dc500405346ae77a3680334e63b9370df`.

Excertos do código versionado (linhas 4–12):

```json
  "textures": [
    {
      "contract": "CH_TEXTURE_FORGE_V1",
      "id": "wood_warm_01",
      "family": "wood",
      "seed": 1201,
      "size": 256,
      "palette": {"dark": [0.18, 0.075, 0.035], "light": [0.53, 0.27, 0.105], "accent": [0.72, 0.43, 0.19]},
      "params": {"baseCells": 4, "fineCells": 20, "grainScale": 14.0, "warp": 1.25, "accentStrength": 0.16}
```

### Acopladores metálicos articulados de trem

- **Demonstração de referência:** Nocturne for Jointed Rail / Linea.
- **Implementação Softdown:** Calcula extremos físicos de chassi pela tangente de cada unidade, projeta no viewport e desenha acoplamento metálico abaixo dos sprites; evita usar pontos centrais.
- **Ponto de comparação:** O comparador ferroviário de Nocturne já registrado mostra geometria de trem em cena; Linea inclui corrimãos e plataformas.
- **Limites:** Render 2D de engates aderentes à pose, não prova de que o trem externo usa essa função ou a mesma cinemática.
- **Fonte:** [`src/rail_train_sprite_render_adapter.h`](https://github.com/Softdown-prog/City-horizon-/blob/686348e4bb5e0ee7960385c86633781379869788/src/rail_train_sprite_render_adapter.h#L121-L137) · blob Git `b1827a64317bbfe7c72781c5ebeeec6e4a36f19b`.

Excertos do código versionado (linhas 121–137):

```cpp
inline void render_coupler_between(
    SDL_Renderer* renderer, const rail_operation::ArticulatedUnitPose& leading,
    const rail_operation::ArticulatedUnitPose& following,
    const CameraState& camera, float viewport_width, float viewport_height) {
    const float front_length=leading.kind==rail_operation::ConsistUnitKind::locomotive
        ? 5.2F : 3.9F;
    constexpr float kHalfCoachLength=1.95F;
    constexpr float kCouplerElevation=0.22F;
    const ScreenPoint a=world_to_screen_point(
        static_cast<float>(leading.pose.x-leading.pose.tangent_x*front_length*0.5),
        static_cast<float>(leading.pose.y-leading.pose.tangent_y*front_length*0.5),
        static_cast<float>(leading.pose.z)+kCouplerElevation,
        camera,viewport_width,viewport_height);
    const ScreenPoint b=world_to_screen_point(
        static_cast<float>(following.pose.x+following.pose.tangent_x*kHalfCoachLength),
        static_cast<float>(following.pose.y+following.pose.tangent_y*kHalfCoachLength),
        static_cast<float>(following.pose.z)+kCouplerElevation,
```

### Volume Engine: textura no espaço e mapa de sombras

- **Demonstração de referência:** Provenance / Refuge / Fall / Bite Size Town.
- **Implementação Softdown:** Rasterizador CPU usa normal de triângulo, perfil por material e parâmetros ambiente, difuso e especular; amostras baricêntricas recuperam coordenada 3D e consultam visibilidade do shadow map antes de colorir pixels.
- **Ponto de comparação:** Materiais associados às peças, texturas e iluminação em objetos 3D apresentados nas demonstrações; Fall descreve iluminação atmosférica.
- **Limites:** Rasterização de malhas opacas e mapa de sombra, não path tracing volumétrico nem fratura; não demonstra a continuidade de veios em fragmentos quebrados.
- **Fonte:** [`tools/visitor_forge_2d/src/visitor_forge_2d/volumetric.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/c0608fc94475d0ed45f193c19fc4a0d7065b5dd0/tools/visitor_forge_2d/src/visitor_forge_2d/volumetric.py#L131-L140) · blob Git `f3e8d707c32a28e6ffdbb1e3e06ce2d6ee3b7b37`.

Excertos do código versionado (linhas 131–140):

```python
        constant=shade(rgb,profile,(0,0,0),n,light,toward,ambient,diffuse,specular,1)
        for x,y,u,v,w in samples(a,b,c,size):
            z=u*a[2]+v*b[2]+w*c[2]
            index=y*size+x
            if z>depth[index]:
                depth[index]=z
                if textured or shadows:
                    point=tuple(u*i+v*j+w*k for i,j,k in zip(*verts))
                    visibility=shadow_map.visibility(point,n) if shadows else 1
                    pixels[index]=shade(rgb,profile,point,n,light,toward,ambient,diffuse,specular,visibility)
```

### Perfis de textura, rugosidade, metal e emissão

- **Demonstração de referência:** Provenance / Refuge / The Carry.
- **Implementação Softdown:** Receita do pirata volumétrico registra materiais separados de osso, tecido, couro, aço, ouro e olhos emissivos, com grão/trama, frequência, contraste, rugosidade e metalicidade; luz configurada separadamente.
- **Ponto de comparação:** Provenance identifica padrão de tecido; Refuge identifica materiais de peças; The Carry explora alteração de aparência metálica.
- **Limites:** Perfis em receita do próprio personagem, não cópia visual ou material de personagens externos; não simula tecido físico.
- **Fonte:** [`tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json`](https://github.com/Softdown-prog/A7-forge-2D-/blob/d7487be8ae48f359d7771609d605f5f04a3e761c/tools/visitor_forge_2d/examples/volumetric_skeleton_pirate_01.json#L1183-L1200) · blob Git `0a6a1c5e0c37bacf76c5cc09de2dc773ed4354e8`.

Excertos do código versionado (linhas 1183–1200):

```json
  "materialProfiles": {
    "bone": {
      "roughness": 0.85,
      "texture": "grain",
      "frequency": 26,
      "contrast": 0.14
    },
    "navy": {
      "roughness": 0.92,
      "texture": "weave",
      "frequency": 55,
      "contrast": 0.12
    },
    "red": {
      "roughness": 0.85,
      "texture": "weave",
      "frequency": 42,
      "contrast": 0.1
```

### Projeção de materiais em superfície curva

- **Demonstração de referência:** Provenance / Bite Size Town.
- **Implementação Softdown:** Sistema de coordenadas local 2.5D sobre curva quadrática de Bézier, tangente normalizada, raio interpolado e projeção transversal senoidal; recorta polígonos UV no domínio válido.
- **Ponto de comparação:** A OpenAI mostra coordenadas UV no trecho do tecido e descreve continuidade visual entre peças de madeira.
- **Limites:** Mapeamento de superfícies curvas 2.5D, não UV de malha de tecido dinâmico ou continuidade em fratura tridimensional.
- **Fonte:** [`a7_dataset/drawing_material_surface.py`](https://github.com/Softdown-prog/A7-dataset-/blob/8adff5f448d533cf8f5f7dd06950954639cbf81a/a7_dataset/drawing_material_surface.py#L32-L42) · blob Git `703b6f4deb2478a9d9394f8ce2f17b141585ee98`.

Excertos do código versionado (linhas 32–42):

```python
def project(spec,u,t):
    a,b,c,ra,rb,vx,vy,ax,ay=spec
    q=1-t
    x=q*q*a[0]+2*q*t*b[0]+t*t*c[0]
    y=q*q*a[1]+2*q*t*b[1]+t*t*c[1]
    tx,ty=vx+t*ax,vy+t*ay
    length=math.hypot(tx,ty)
    blend=t*t*(3-2*t)
    radius=ra+(rb-ra)*blend
    across=radius*math.sin(math.pi*(u-.5))
    return [round(x-ty/length*across,6),round(y+tx/length*across,6)]
```

### Drawing Lab: desgaste não destrutivo

- **Demonstração de referência:** Refuge.
- **Implementação Softdown:** Módulo planejador de camadas de rachaduras, riscos, manchas e desgaste de borda; seed, quantidade, ângulo, tamanho e força. Acessórios de superfície são recortados à camada fonte e preservam seu conteúdo.
- **Ponto de comparação:** Refuge utiliza uma máquina envelhecida e partes identificáveis; comparação pela representação editável de desgaste visual.
- **Limites:** Desgaste vetorial decorativo, não corrosão física, ferrugem química ou evidência de que o asset apresentado tenha os mesmos padrões.
- **Fonte:** [`a7_dataset/drawing_wear.py`](https://github.com/Softdown-prog/A7-dataset-/blob/48885a726a4a07beafe5516ef047b1d8c7e63956/a7_dataset/drawing_wear.py#L111-L119) · blob Git `aac8796beaefbda4ac2d82e4801df2a86ee2d7e8`.

Excertos do código versionado (linhas 111–119):

```python
    generated=[]
    for n in range(count):
        center=[rng.uniform(x0,x1),rng.uniform(y0,y1)]
        size=recipe["size"]*rng.uniform(.65,1)
        angle=math.radians(recipe["angle_deg"]+rng.uniform(-20,20))
        color=tone(rgb,pattern in ("scratch","edge_wear"),.55 if pattern=="crack" else .35)
        layer={"id":f'{recipe["prefix"]}_{n:02d}',"kind":"polygon","fill":color,
               "opacity":round(recipe["strength"]*rng.uniform(.65,1),6),"visible":True,
               "clips":copy.deepcopy(clips)}
```

### Sombras e reflexos especulares como camadas

- **Demonstração de referência:** The Carry / Linea.
- **Implementação Softdown:** Planejador cria silhueta projetada com offset, receptor opcional recortado e destaques especulares elípticos com gradiente e clipping. Mantém camada fonte separada.
- **Ponto de comparação:** The Carry demonstra revisões de iluminação; Linea descreve vidro e interação com luz.
- **Limites:** Sombra projetada planar e spot pintado, não reflexão óptica, refração ou iluminação global.
- **Fonte:** [`a7_dataset/drawing_lighting.py`](https://github.com/Softdown-prog/A7-dataset-/blob/d332d3b83e503001fc925ef6cf88a221d431f028/a7_dataset/drawing_lighting.py#L57-L69) · blob Git `035423a76a96b520a0c8390ffae5d5bc3ebbf643`.

Excertos do código versionado (linhas 57–69):

```python
            raise ValueError("shadow caster must have opaque fill")
        # Copy only geometry; never copy stroke, gradient or source opacity.
        keys={"rect":("box",),"ellipse":("box",),"polygon":("points",),"bezier":("start","segments")}
        layer={**base,"kind":source["kind"],**{k:copy.deepcopy(source[k]) for k in keys[source["kind"]]}}
        single={**scene,"layers":[layer]}
        tr.apply(single,{"target":{"ids":[layer["id"]]},"pivot":[0,0],"translation":recipe["offset"],"rotation_deg":0,"scale":1})
        layer=single["layers"][0]
        receiver=recipe["receiver"]
        if receiver is not None:
            if receiver not in by_id or by_id[receiver]>=i or not layers[by_id[receiver]]["visible"]:
                raise ValueError("shadow receiver must be visible and below caster")
            if layers[by_id[receiver]].get("clips"):
                raise ValueError("clipped shadow receivers are not supported")
```

### Estúdio de mapas de superfície e iluminação

- **Demonstração de referência:** Provenance / Linea / Refuge / Fall.
- **Implementação Softdown:** Interface experimental permite editar JSON, renderizar mapas/previews por CPU, selecionar dois canais para comparação e baixar PNGs; indica que pintura não é modificada e prévia não é aprovada automaticamente.
- **Ponto de comparação:** A página apresenta visualizações separadas de cena, materiais e resultado cinematográfico.
- **Limites:** Inspeção de canais de dados versus comparador de filme/malha e material 3D. A interface documentada não demonstra igualdade de mapas ou pipeline.
- **Fonte:** [`a7_dataset/panel_templates/partials/graphics_maps.html`](https://github.com/Softdown-prog/A7-dataset-/blob/02c148f2bc3294986d6becdc59824877229af2cc/a7_dataset/panel_templates/partials/graphics_maps.html#L15-L28) · blob Git `ea25a251b13b4320fef6247b8a22234fd5f60119`.

Excertos do código versionado (linhas 15–28):

```html
    <details>
      <summary>Receita JSON editável</summary>
      <label>Receita completa <textarea id="gmRecipe" rows="12" spellcheck="false"></textarea></label>
      <button id="gmSync" type="button">Atualizar controles a partir do JSON</button>
    </details>
    <div id="gmControls"></div>
    <button id="gmRender" type="button" disabled>Renderizar mapas e iluminação</button>
  </fieldset>
  <div id="gmResult" hidden>
    <div class="gm-pair">
      <figure><label>Canal de referência <select id="gmLeft"></select></label><img id="gmLeftImage" alt="Canal de referência"><figcaption id="gmLeftInfo"></figcaption></figure>
      <figure><label>Canal de comparação <select id="gmRight"></select></label><img id="gmRightImage" alt="Canal de comparação"><figcaption id="gmRightInfo"></figcaption></figure>
    </div>
    <p id="gmUnavailable"></p>
```

## Índice por demonstração

| Estudo / seção oficial | Novas referências Softdown | Diferença importante |
|---|---|---|
| Provenance (tecido e padrão) | Texture Forge; perfis do pirata; projeção de material curva; render volumétrico | Aparência/mapeamento não equivalem à simulação contínua de tecido. |
| Linea (gelo, vidro, cenário) | máscara de reflexo; estúdio de mapas; sombras/specular; acopladores | Pós-processamento e desenho de sprites não equivalem à óptica e às correntes de água simuladas. |
| Votive (folha e gota) | acabamento e iluminação de folhagem | Não há nesta revisão simulação de tensão superficial da gota. |
| Refuge (máquina envelhecida, peças) | materiais do Composer e Texture Forge; desgaste; pirata pendular; perfil metálico | Não há prova de ferrugem química ou simulação de fibras. |
| Fall (anel, rotor, partes móveis, atmosfera) | carrossel, pendular, mapa de sombras e interface de inspeção | Rotação/amostragem e sombra raster não são a mesma coisa que dinâmica da vela em queda ou iluminação de nuvens. |
| The Carry (variações de aparência e luz) | Composer V2, máscara de carrossel, iluminação/desgaste, materiais de personagem | Edição localizada em receitas e máscaras de assets não prova equivalência de pipeline cinematográfico. |
| Nocturne for Jointed Rail | engates e veios nos dormentes, máscara de vidro | Revisão de código complementa quadro observado no capítulo 40; não foram medidos novos quadros. |
| Bite Size Town (madeira e materiais de fragmentos) | textura orientada, mapeamento local, shader por ponto, dormentes | Não foi encontrado nesta rodada algoritmo Softdown de textura coerente em fratura 3D. |

## Conclusão documental

Os 14 SHAs acrescentam rastreabilidade de código e configuração em quatro repositórios anteriores ao anúncio de referência. As correspondências mais precisas são o isolamento de aparência/material da geometria, cálculo de textura e sombra por ponto na malha, mapeamento local de superfícies, camadas de desgaste e animação mecânica por pivô com máscara sincronizada. As diferenças entre 2D, 2.5D, 3D raster e simulação tridimensional foram registradas junto a cada fonte. Semelhança e cronologia não identificam por si a origem do código externo, seus acessos ou eventual transferência; não se afirma igualdade de ativos ou algoritmos.

Próxima verificação: se os players/renderizações puderem ser examinados com precisão, registrar título, instante, quadro isolado e descrição visual, comparando com artefato Softdown histórico correspondente, sem reproduzir áudio ou atribuir detalhes que não estiverem visíveis.
