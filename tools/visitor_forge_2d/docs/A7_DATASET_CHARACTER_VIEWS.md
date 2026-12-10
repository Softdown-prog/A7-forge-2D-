# V5.2 — quatro projeções 2D independentes

A anatomia neural upstream permanece frontal. Não se pode recuperar
profundidade oculta, costas ou perfis reais de uma única projeção sem
informação adicional. Este marco entrega o contrato de autoria
multidirecional e o executor, **não** um modelo treinado para quatro
vistas. Não usa malhas, Blender, espelhamento ou rotação de PNG.
Cada direção fornece seu próprio rig projetado, pose, aparência e
equipamento. O mesmo backend analítico V0.6.2 renderiza cada uma
independentemente; o rótulo front do rig upstream é uma exigência
do contrato 2D, não uma afirmação de inferência lateral.
A autoria explícita deve representar frente (south), perfil direito
(east), costas (north) e perfil esquerdo (west).

## Contrato

A7_CHARACTER_VIEWS_JOB_V1 contém characterId, canvas (64..256),
anchor [x,y] comum em pixels, views (mapa com exatamente south,
east, north, west). Cada entrada contém rig, rigSha256 (SHA-256
canônico da ponte), pose, appearance e outfit conforme V4.5/V5.1.
Os rigs mantêm 16 IDs e pais, família e canvas; cada item mantém
ID e osso de ligação entre vistas. A projeção local de cada vista
pode alterar offsets, dimensões projetadas, material, posição e
camada de equipamentos. Não é uma prova de coerência 3D; o autor
precisa fornecer projeções geometricamente consistentes.
O anchor é metadado declarado, não uma estimativa automática
de apoio dos pés. Não recorta ou realinha frames.

```sh
python -m visitor_forge_2d.dataset_character_views --job views-job.json --job-sha HASH_SEMANTICO --dataset-checkout /caminho/dataset-v062 --output views-out
```

O hash do job é semantic_knowledge.digest(job), não o SHA dos
bytes indentados. Revalida todos os contratos antes de renderizar.
Preserva recibos V5.1 e imagens por direção como diagnósticos.
Rejeita clipping, falhas de contato ou visibilidade, cópias exatas
e espelhamentos exatos inclusive com translação (comparação de
conteúdo recortado). O espelhamento é usado somente na comparação
de diagnóstico, nunca na geração. Isso não comprova autenticidade
artística de uma projeção diferente; simetrias legítimas idênticas
também ficam bloqueadas para revisão. O backend ainda exige que
as 16 partes estejam visíveis; perfis com membros totalmente
ocultos podem ser rejeitados. Não relaxa essa regra silenciosamente.

Quando as quatro vistas passam, emite spritesheet.png de
canvas × 4*canvas, uma coluna e quatro linhas na ordem south,
east, north, west, com frames e anchor em views.json.
Não assume que esta ordem seja a ordem de consumo do Terrania;
a homologação V5.5 deve verificar o contrato do jogo. Não emite
spritesheet se uma vista falhar. Código 3 bloqueio, 2 erro de job,
0 resultado experimental. Nenhuma promoção ou deploy.
Testes usam fixtures de render, não sprites reais nem pesos.
Próximo passo V5.3: sequência procedural de poses com identidade
de rig preservada e validação temporal por vista.

Continuação: [animações V5.3](A7_DATASET_CHARACTER_ANIMATION.md).
