# 44 — Comparador visual: A Summer in One Turn e The dragon in the wind

**Registro:** 24/12/2026 · Softdown · complemento aos capítulos [40](40-voyager-demonstracoes-ferramentas-softdown.md), [42](42-fisica-colisoes-hierarquia-composicao.md) e [43](43-materiais-texturas-iluminacao-mecanica.md).

## Método e limites

Fonte primária: [Animating Worlds — Animation studies](https://openai.com/index/animating-worlds/#animation-studies), galeria associada ao [Voyager](https://openai.com/pt-PT/index/voyager/). Selecionados dois filmes por título no comparador de render e malha. Ambos indicam 30 s no player. Inspeção direta de 11 posições, cinco no primeiro filme e seis no segundo. Foram registrados os tempos do controle de reprodução (arredondados a centésimos) e os elementos efetivamente visíveis; nos quadros buscados, o vídeo estava pausado e o comparador aproximadamente 50/50. O player inicia automaticamente ao abrir a seleção; foi pausado e o áudio desativado. Não se fez transcrição, gravação ou distribuição de áudio, nem cópia de vídeos ou screenshots para o repositório. Não é extração de cada frame nativo: FPS e índices originais não estão disponíveis no controle examinado. Nenhuma leitura exaustiva dos demais títulos da galeria é alegada.

A busca GitHub usou 16 termos de água, articulação, objetos, câmera e poses, com corte antes de 21/12/2026; conferência dos prefixos de SHA nos 56 arquivos documentais/inventários indexados (inclusive fontes externas). Nove objetos sem prefixo localizado nessa busca foram recuperados por API e dez arquivos foram lidos em suas revisões históricas. Menções a conceitos sem SHA podem existir. Datas de committer em UTC e BRT; diferença em dias civis até anúncio público de referência de 21/12/2026, não data de desenvolvimento interno de terceiros. A observação de malha não fornece acesso ao código ou algoritmo do filme.

## Inspeção dos quadros

### A Summer in One Turn

| Tempo (s) | Render (lado esquerdo) | Malha (lado direito) |
|---:|---|---|
| 2,05 | Menino de camiseta listrada, braço estendido, terraço e telhados. | Estrutura de recipiente inclinado com fluxo de pontos/estrutura alongada visível; cenário arquitetônico triangulado com cúpula. |
| 5,89 | Tronco/ramo grande desfocado em primeiro plano, edifícios ao fundo. | Ramos, copa e folhas, telhados, paredes e parte dos personagens em malha. |
| 10,04 | Porta vermelha, piso, vegetação e mesa; tronco bloqueia parte da vista. | Personagens em pé e sentados perto de mesas com objetos e vasos. |
| 19,99 | Mulher com roupa azul estampada, mesa/bandeja com objetos. | Personagem masculino com recipiente na mão e bandeja próxima da outra mão, cabelo e roupa em malha. |
| 25,00 | Movimento aparente e desfoque, bandeja com objetos e pessoas parcialmente visíveis. | Cabeça, torso, braços e bandeja segurada pelo personagem; malha detalhada. |

Candidatos de comparação: representação de personagens por segmentos, movimento/pose sentado e de pé, encaixe de objetos nas mãos, preservando partes e materiais ao variar poses. A vegetação, câmera e arquitetura são elementos visuais já abrangidos em outros capítulos; não foram tratados como evidência adicional de identidade de asset.

### The dragon in the wind

| Tempo (s) | Render (lado esquerdo) | Malha (lado direito) |
|---:|---|---|
| 2,57 | Tecido colorido e pessoas junto à agua na praia, personagem em movimento com bastão/haste. | Silhueta humana, haste e malha densa da superfície. |
| 6,98 | Aproximação de estrutura colorida com partes pontiagudas e oceano ao fundo. | Elemento curvo e denso e malha da superfície oceânica. |
| 10,04 | Estrutura longa segmentada em cores quentes, chifres/abas, pessoas com bastões abaixo, sombras e reflexos no piso molhado. | Partes curvas e abas brancas da estrutura; malha da água. |
| 14,99 | Segmentos e abas repetidas, pessoas correndo e levantando hastes junto à praia. | Corpos e partes suspensas em malha, superfície detalhada. |
| 19,99 | Ondas e espuma visíveis, ponta de fita colorida acima da água. | Partes suspensas, linhas e terreno com ondulações próximas da costa. |
| 25,00 | Vista distante da praia, pessoas e grande sombra; estrutura parcialmente cortada no topo. | Malha do terreno e silhuetas menores, elementos suspensos na margem superior. |

Candidatos: geometria segmentada e juntas; ligação entre componentes/objetos manipulados; aparência da superfície de água. Os quadros não revelam o número de juntas, a hierarquia de rig interna, solver de tecido, algoritmo de água ou o código usado. O dragão externo não deve ser identificado com um asset Softdown apenas por possuir partes repetidas.

## Referências cronológicas adicionais

| Projeto / módulo | BRT | UTC | Dias | Commit Git |
|---|---|---|---:|---|
| City-horizon- — Retarget de caminhada e skinning por segmentos | 2026-09-29 18:52:25 | 2026-09-29T21:52:25Z | 83 | [`44f2b60f3b4c01a613fd122b171541b102671b88`](https://github.com/Softdown-prog/City-horizon-/commit/44f2b60f3b4c01a613fd122b171541b102671b88) |
| City-horizon- — Renderer de água rasa/profunda por catálogo | 2026-10-04 11:28:40 | 2026-10-04T14:28:40Z | 78 | [`9267376d0319d065805e0e5e471d106cbbe8d37e`](https://github.com/Softdown-prog/City-horizon-/commit/9267376d0319d065805e0e5e471d106cbbe8d37e) |
| A7-forge-2D- — Transição sentar/levantar e gestos da mão | 2026-10-17 20:31:21 | 2026-10-17T23:31:21Z | 65 | [`0acdc80544e80a0ff6e1ca5faa4d9e4b611a4b5b`](https://github.com/Softdown-prog/A7-forge-2D-/commit/0acdc80544e80a0ff6e1ca5faa4d9e4b611a4b5b) |
| A7-forge-2D- — Vínculo do gesto ao render real do cliente | 2026-10-17 20:32:17 | 2026-10-17T23:32:17Z | 65 | [`19d3b5abb4d425af6632e9421efcdf5783bd450a`](https://github.com/Softdown-prog/A7-forge-2D-/commit/19d3b5abb4d425af6632e9421efcdf5783bd450a) |
| A7-forge-2D- — Teste de rig, vínculo de objeto e ciclo de poses | 2026-12-06 19:02:18 | 2026-12-06T22:02:18Z | 15 | [`bc940a6d1e600313c27fcb87e9b2255ad3608d35`](https://github.com/Softdown-prog/A7-forge-2D-/commit/bc940a6d1e600313c27fcb87e9b2255ad3608d35) |
| A7-forge-2D- — Cadeias flexíveis de seis tentáculos do pirata | 2026-12-07 13:31:09 | 2026-12-07T16:31:09Z | 14 | [`27e75aed07dfe5f4ab870ca136d9242f109f3356`](https://github.com/Softdown-prog/A7-forge-2D-/commit/27e75aed07dfe5f4ab870ca136d9242f109f3356) |
| A7-forge-2D- — Sockets de componentes com validação de contato | 2026-12-09 12:36:36 | 2026-12-09T15:36:36Z | 12 | [`56d9b6e744d90e27feee4b16622d7ad193b293d9`](https://github.com/Softdown-prog/A7-forge-2D-/commit/56d9b6e744d90e27feee4b16622d7ad193b293d9) |
| A7-dataset- — Cadeias tubulares articuláveis e editáveis | 2026-12-11 23:30:15 | 2026-12-12T02:30:15Z | 10 | [`75542abea577fa44c96e4bbcb4b1e80bc33c6a6c`](https://github.com/Softdown-prog/A7-dataset-/commit/75542abea577fa44c96e4bbcb4b1e80bc33c6a6c) |
| A7-dataset- — Ondulações direcionais procedurais | 2026-12-12 20:05:41 | 2026-12-12T23:05:41Z | 9 | [`d52e67fa4453f832157194a02615e44c2101d07f`](https://github.com/Softdown-prog/A7-dataset-/commit/d52e67fa4453f832157194a02615e44c2101d07f) |

## Fontes originais e comparação delimitada

### Retarget de caminhada e skinning por segmentos

- **Quadros relevantes:** A Summer 02.05, 19.99, 25.00; Dragon 10.04, 14.99.
- **Código verificado:** Transfere deltas articulares da caminhada CH Actor a landmarks calibrados do personagem pintado. Partes semânticas são subdivididas em segmentos rígidos, em vez de distorcer toda a roupa.
- **Diferença/limite:** A movimentação de personagens e roupas é visível, mas o filme tem personagens de malha 3D; não se conhece seu algoritmo de skinning. O código Softdown é retarget 2D.
- **Fonte fixada:** [`tools/ch_character_studio/build_clown_treadmill.py`](https://github.com/Softdown-prog/City-horizon-/blob/44f2b60f3b4c01a613fd122b171541b102671b88/tools/ch_character_studio/build_clown_treadmill.py#L128-L141) · blob `aa4d7d8a73abb8f3b109f190be34cc714bfd3c90`.

Trecho Softdown, linhas 128–141:

```python
def retarget_points(authoring: dict, actor_idle: dict, actor_target: dict) -> dict[str, list[float]]:
    """Apply only approved actor motion DELTAS to the calibrated painted rig."""
    result: dict[str, list[float]] = {}
    for name, art_point in authoring.items():
        source = actor_idle.get(name)
        target = actor_target.get(name)
        if not isinstance(source, list) or not isinstance(target, list):
            result[name] = list(art_point)
            continue
        result[name] = [
            float(art_point[0]) + float(target[0]) - float(source[0]),
            float(art_point[1]) + float(target[1]) - float(source[1]),
        ]
    return result
```

### Renderer de água rasa/profunda por catálogo

- **Quadros relevantes:** Dragon 02.57, 10.04, 19.99, 25.00.
- **Código verificado:** Implementa carregamento do catálogo de água por raiz, IDs de camada rasa/profunda, textura base e atlas RGBA de reflexos/brilhos, além de cor de cobertura.
- **Diferença/limite:** A praia possui água e ondulação detalhadas. O render City Horizon é tile/sprite SDL; não é um simulador de ondas ou superfície 3D continua.
- **Fonte fixada:** [`src/ch_render/map_renderer.cpp`](https://github.com/Softdown-prog/City-horizon-/blob/9267376d0319d065805e0e5e471d106cbbe8d37e/src/ch_render/map_renderer.cpp#L567-L574) · blob `6e41278b393c4b0639e09b8ede331142a41fc150`.

Trecho Softdown, linhas 567–574:

```cpp
    const TextureAsset* shallow_surface = (water_tiles.empty() || shallow_definition == nullptr) ? nullptr :
        water_runtime_texture(water_runtime, shallow_definition->base_asset_id, find_texture);
    const TextureAsset* deep_surface = (water_tiles.empty() || deep_definition == nullptr) ? nullptr :
        water_runtime_texture(water_runtime, deep_definition->base_asset_id, find_texture);
    const TextureAsset* shallow_glint = (water_tiles.empty() || shallow_definition == nullptr) ? nullptr :
        water_runtime_texture(water_runtime, shallow_definition->rgba_atlas_asset_id, find_texture);
    const TextureAsset* deep_glint = (water_tiles.empty() || deep_definition == nullptr) ? nullptr :
        water_runtime_texture(water_runtime, deep_definition->rgba_atlas_asset_id, find_texture);
```

### Transição sentar/levantar e gestos da mão

- **Quadros relevantes:** A Summer 10.04, 19.99, 25.00.
- **Código verificado:** Peso de transição smoothstep, variação de cabeça, braços e mãos/controle com animações distintas de teclado e gamepad; mantém aparência do ator. O movimento depende da pose.
- **Diferença/limite:** O filme mostra personagens sentados e de pé e segurando copos/bandejas; não é jogador PS1, não há evidência de uso da mesma função. Não se deduz contato a partir de um frame.
- **Fonte fixada:** [`games/lan_house_simulator/src/render/actorArt.ts`](https://github.com/Softdown-prog/A7-forge-2D-/blob/0acdc80544e80a0ff6e1ca5faa4d9e4b611a4b5b/games/lan_house_simulator/src/render/actorArt.ts#L188-L197) · blob `a1b45e7a3ff46fec8510136e005caff78fb53046`.

Trecho Softdown, linhas 188–197:

```typescript
    const ax=side*(sideways?10:15), ay=-47+headShift;
    const wave=step*5*-side*(1-seated);
    const elbowX=work?(side===1?21:-17)+work.pulse*1.7:
      side*(copying?23:printing?21:serving?19:18-seated*2)+wave;
    const elbowY=work?(side===1?-38:-34):((serving?-39:-36)+headShift+seated*3);
    const movingHand=work?(side===1?work.nearHand:work.farHand):null;
    const handX=movingHand?movingHand.x:copying?side*(14+Math.sin(a.time*7)*2):printing?side*(4+Math.sin(a.time*9)*3):serving?side*8:side*(19-seated*15)+wave*.5+seated*12;
    const handY=movingHand?movingHand.y:copying?-33+headShift+gesture:printing?-29+headShift+gesture:serving?-38+headShift+gesture:-24+headShift-seated*6+(gamepadActive?Math.sin(a.time*8+side)*.8:typing*side);
    limb(ctx,ax,ay,elbowX,elbowY,9.2,style.dark);
    limb(ctx,elbowX,elbowY,handX,handY,8.2,style.shirt);
```

### Vínculo do gesto ao render real do cliente

- **Quadros relevantes:** A Summer 10.04, 19.99, 25.00.
- **Código verificado:** Conecta a flag gamepad ao ator quando sentado em estação PS1 em uso e desenha controle no mesmo contexto do personagem. Complementa o commit imediatamente anterior de animação da mão.
- **Diferença/limite:** O contraste é específico: estado -> pose -> prop no renderer, versus composição cinematográfica de atores e objetos manipulados. O filme não expõe seu vínculo interno.
- **Fonte fixada:** [`games/lan_house_simulator/src/render/scene.ts`](https://github.com/Softdown-prog/A7-forge-2D-/blob/19d3b5abb4d425af6632e9421efcdf5783bd450a/games/lan_house_simulator/src/render/scene.ts#L650-L657) · blob `c200e3aa17857b943693e2934bc2d893a6c327c5`.

Trecho Softdown, linhas 650–657:

```typescript
      (c.facing??"south");
    drawActor(this.ctx,camera,{
      x,y,kind:c.costume,id:c.id,time:t+0.29*c.id,
      pose,direction,transition,
      gamepad:seated&&c.ps1StationIndex!==undefined&&c.stage==="using"
    });
    if(seated&&c.ps1StationIndex!==undefined&&c.stage==="using")
      drawPs1Controller(this.ctx,camera,{x,y},t);
```

### Teste de rig, vínculo de objeto e ciclo de poses

- **Quadros relevantes:** A Summer 02.05, 19.99, 25.00; Dragon 10.04, 14.99.
- **Código verificado:** Teste histórico verifica vínculo da lâmina com a mão direita no rig, oito poses determinísticas, topologia/identidade de parte e material preservadas, e dois renders não idênticos com câmera/material fixos.
- **Diferença/limite:** O contato visual com bandeja/copo ou bastão não prova que o filme tenha a mesma ligação de rig. É arquivo de teste do acervo e não comprovação de uma execução nesta rodada.
- **Fonte fixada:** [`tools/visitor_forge_2d/tests/test_volume_rig.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/bc940a6d1e600313c27fcb87e9b2255ad3608d35/tools/visitor_forge_2d/tests/test_volume_rig.py#L27-L46) · blob `6c2a27a45e4d88ade6fd6904b6f14fb655837f75`.

Trecho Softdown, linhas 27–46:

```python
def test_walk():
    recipe = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    original = mesh(recipe)
    rig = pirate_rig(original)
    assert rig.bindings["blade"] == rig.bindings["hand_r"] == rig.bindings["sabre_edge"]
    assert walk_pose(0) == walk_pose(1)
    frames = list(walk_frames(recipe))
    assert len(frames) == 8
    for a, b in zip(frames[0], original):
        assert a[:2] == b[:2]
        for p, q in zip(a[2], b[2]):
            assert p == pytest.approx(q)
    assert frames[2] != frames[6]
    assert frames == list(walk_frames(recipe))
    identity = [(name, material) for name, material, _ in original]
    assert all([(name, material) for name, material, _ in frame] == identity for frame in frames)
    # Render two actual poses with unchanged camera and material settings.
    a = render(recipe, frames[0], "east", 96)
    b = render(recipe, frames[2], "east", 96)
    assert a.getbbox() and b.getbbox()
```

### Cadeias flexíveis de seis tentáculos do pirata

- **Quadros relevantes:** Dragon 06.98, 10.04, 14.99, 19.99.
- **Código verificado:** Receita volumétrica cria juntas intermediárias e de ponta com vínculos parentais em seis cadeias; arquivo de clipes contém rotações distintas nas juntas, com clipes em loop e não loop. O corpo alongado e segmentado externo é visível em diferentes poses.
- **Diferença/limite:** O dragão externo parece um objeto/estrutura de tecido carregado por pessoas, não o pirata ou uma criatura biológica; o rig é outro tipo de asset, e não se verifica como a produção anima as partes ou simula tecido/vento.
- **Fonte fixada:** [`tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.form.json`](https://github.com/Softdown-prog/A7-forge-2D-/blob/27e75aed07dfe5f4ab870ca136d9242f109f3356/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.form.json#L620-L638) · blob `c5d6b0166d11078b264d8936257c8a801478fcb3`.

Trecho Softdown, linhas 620–638:

```json
        {
          "name": "tentacle_0_mid",
          "pivot": [
            -0.3267,
            -0.49,
            2.27
          ],
          "parent": "tentacle_0"
        },
        {
          "name": "tentacle_0_tip",
          "pivot": [
            -0.44145,
            -0.39,
            2.16
          ],
          "parent": "tentacle_0_mid"
        },
        {
```

Fonte adicional: [receita dos clipes de animação](https://github.com/Softdown-prog/A7-forge-2D-/blob/27e75aed07dfe5f4ab870ca136d9242f109f3356/tools/visitor_forge_2d/examples/volumetric_abyssal_pirate_04.clips.json#L48-L57) · blob `81dfb56f54cdb250a0e7690368e4f373b5309f0c`; trecho de uma junta intermediária e de ponta:

```json
          "tentacle_0_mid": [
            0,
            0,
            0
          ],
          "tentacle_0_tip": [
            0,
            0,
            0
          ],
```

### Sockets de componentes com validação de contato

- **Quadros relevantes:** A Summer 02.05, 19.99, 25.00; Dragon 10.04, 14.99.
- **Código verificado:** Contrato alinha pontos de encaixe parentais e filhos, calcula coordenada transformada e mede distância e cobertura raster ao redor dos sockets com limites e tolerâncias. Detecta vínculos inválidos e ciclos.
- **Diferença/limite:** O contato mão–prop e bastão–estrutura são candidatos visuais a comparação com encaixes; não se comprova ligação interna ou física de mãos/cordas. Validação é planar.
- **Fonte fixada:** [`tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_attachments.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/56d9b6e744d90e27feee4b16622d7ad193b293d9/tools/visitor_forge_2d/src/visitor_forge_2d/drawing_2d/semantic_attachments.py#L128-L140) · blob `1427a1af6e9a776e86408bf9ed137e55a40cf0b9`.

Trecho Softdown, linhas 128–140:

```python
    slots={s["id"]:s for s in request["slots"]}
    raster=masks(request,selected)
    checks=[]
    for edge in edges:
        a,b=edge["parent"],edge["child"]
        p,q=(point_world(s,slots,selected,request["palette"]) for s in (a,b))
        distance=math.dist(p,q)
        contact=(occupied_near(raster[a["slot"]],p,edge["contactRadius"])
                 and occupied_near(raster[b["slot"]],q,edge["contactRadius"]))
        checks.append({"kind":"socket","parent":a["slot"],"child":b["slot"],
                       "parentPoint":p,"childPoint":q,"distance":distance,
                       "socketPixelsPresent":contact,
                       "passed":contact and distance<=edge["tolerance"]+EPS})
```

### Cadeias tubulares articuláveis e editáveis

- **Quadros relevantes:** Dragon 06.98, 10.04, 14.99, 19.99.
- **Código verificado:** Receita A7_ARTICULATED_CHAIN_V1 valida 3 a 9 juntas e raios, gera segmentos afunilados distintos com centros e raios comuns e camadas editáveis.
- **Diferença/limite:** É geração geométrica planar por segmentos, não rig temporal, união booleana, animação de tecido ou o modelo exato do dragão.
- **Fonte fixada:** [`a7_dataset/drawing_chain.py`](https://github.com/Softdown-prog/A7-dataset-/blob/75542abea577fa44c96e4bbcb4b1e80bc33c6a6c/a7_dataset/drawing_chain.py#L14-L30) · blob `cd77ee4a1a75a734eb56a8225ae4b9eb957396cb`.

Trecho Softdown, linhas 14–30:

```python
        raise ValueError("expected 3 to 9 joint positions and matching radii")
    joints=[dl.pair(j) for j in joints]
    result=[]
    for i,(a,b) in enumerate(zip(joints,joints[1:])):
        segment={"schema":organic.SCHEMA,"layer_id":ds.checked_id(f"{prefix}_segment_{i}"),
                 "start":a,"end":b,"radii":radii[i:i+2],"fill":recipe["fill"],
                 "light":recipe["light"],"ambient":recipe["ambient"]}
        organic.parameters(segment)
        result.append(segment)
    return result

def plan(scene,recipe):
    dl.validate(scene)
    layers=[organic.make_layer(r) for r in recipes(recipe)]
    # Distinct editable parts share a joint center and radius. Later segments
    # paint above earlier ones; this is not a boolean union or skeletal rig.
    dl.validate({**scene,"layers":[*scene["layers"],*layers]})
```

### Ondulações direcionais procedurais

- **Quadros relevantes:** Dragon 02.57, 10.04, 19.99, 25.00.
- **Código verificado:** Cria silhueta elíptica de água por camadas editáveis, com direção, amplitude, reflexão/translucidez e seed; faixas de onda são polígonos senoidais recortados à forma.
- **Diferença/limite:** A água vista no filme é extensa e dinâmica; o módulo Softdown é estudo estático de aparência 2D. Não prova simulação de mar, espuma, refração ou dinâmica fluida.
- **Fonte fixada:** [`a7_dataset/drawing_water.py`](https://github.com/Softdown-prog/A7-dataset-/blob/d52e67fa4453f832157194a02615e44c2101d07f/a7_dataset/drawing_water.py#L66-L89) · blob `4b8e34754419deebe7b8d9e92050d6c523069ea2`.

Trecho Softdown, linhas 66–89:

```python
    count=recipe["ripples"]
    if not count:
        return layers
    spacing=1.56/(count+1)
    for i in range(count):
        u=-.78+spacing*(i+1)
        phase=rng.uniform(0,math.tau)
        half_span=.79*math.sqrt(1-u*u)*rng.uniform(.82,1)
        bend=min(.13,spacing*.28)*recipe["amplitude"]
        thickness=min(.045,spacing*.13)
        # Bands cross the flow; sinusoidal displacement is bounded by spacing.
        # A tapered pair of edges shares a single polygon rather than strokes.
        upper=[]
        lower=[]
        for j in range(17):
            t=j/16
            v=half_span*(2*t-1)
            wave=u+bend*math.sin(math.tau*t+phase)
            half=thickness*(.15+.85*math.sin(math.pi*t))
            upper.append(point(wave-half,v))
            lower.append(point(wave+half,v))
        ink=tone(rgb,True,.10+.75*reflect)
        layers.append({"id":f"{prefix}_wave_{i:02d}","kind":"polygon","group":prefix,
                       "points":upper+list(reversed(lower)),"fill":ink,"visible":True,
```

## Resultado e próximos passos

- 2 estudos visuais novos; 11 posições observadas; 9 revisões históricas adicionais em 3 repositórios; 10 fontes fixadas por commit e blob.
- Correspondências funcionais de maior granularidade: retarget de articulações, associação de objeto à mão no rig e verificação de sockets; geração de segmentos articuláveis e clipes com cadeias de juntas; aparência procedural de água. Entre elas há protótipos estáticos, testes, contratos e código de render, não nove ferramentas de produção independentes.
- O aspecto do comparador não demonstra correspondência de vértices, código ou origem. Não foi identificada identidade entre os personagens, o dragão, os cenários ou os algoritmos dos filmes e os da Softdown. Datas e artefatos documentam o desenvolvimento da Softdown, mas não estabelecem acesso ou transferência por terceiros.
- Sem novos renders, execuções de teste, análise dos FPS nativos ou reconstrução de vídeos nesta rodada. Para auditoria de todos os frames nativos, é necessário um arquivo de vídeo utilizável para inspeção visual de frames (sem copiar a faixa de áudio); os demais filmes continuarão pendentes de amostragem.
