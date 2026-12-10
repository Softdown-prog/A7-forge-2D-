# V5.3 — clipes procedurais 2D

Executa poses locais interpoladas sobre as quatro projeções
explicitamente autoradas da V5.2. Nenhum treinamento novo, Blender,
interpolação de PNG, espelhamento, deformação de malha ou alteração
de comprimento dos ossos. Reutiliza o pipeline de validação V5.2,
FK, vestuário e equipamentos V5.1 a cada quadro.

## Job

A7_CHARACTER_ANIMATION_JOB_V1:
- clipId, viewsJob (job V5.2 completo), viewsJobSha256 (digest semântico);
- frameCount (2..16 quadros por direção; orçamento de formato experimental),
  frameDurationMs (20..2000), loop (booleano), maxJointStepPx (0.1..canvas);
- tracks: quatro listas de keyframes, uma por direção south/east/north/west.

Cada keyframe tem frame (índice inteiro) e rotations (mapa de osso
para delta angular local em radianos, -pi..pi). Campos omitidos usam
a pose original da respectiva vista, ou zero. Interpolação linear
dos deltas, não do arco mais curto. Todos os tracks começam no
índice 0. Clip não cíclico termina em frameCount-1, incluindo
esse quadro. Clip cíclico termina em frameCount, com pose igual
à inicial; esse último keyframe é virtual, evitando quadro duplicado
na emenda. Por exemplo, frameCount=4, loop=true, track:
```json
[{"frame":0,"rotations":{}},{"frame":2,"rotations":{"right_upper_arm":0.4}},{"frame":4,"rotations":{}}]
```
Cada direção exige autoria própria; o exemplo não é um ciclo de
caminhada homologado. Durações iguais por quadro e âncora declarada
comum. O job inteiro é congelado com semantic_knowledge.digest.

```sh
python -m visitor_forge_2d.dataset_character_animation --job animation-job.json --job-sha HASH_SEMANTICO --dataset-checkout /caminho/dataset-v062 --output animation-out
```

Prevalida todos os quadros. Executa renderização independente de
cada direção em cada pose. Verifica identidade dos rigs, ângulos,
pivôs, centros, radii e profundidade, bem como os contatos e
equipamentos validados no pipeline anterior. Reporta deslocamento
máximo de pivô em pixels por transição e direção, inclusive
emenda de loop, compara com limiar explícito. Não corrige pisada
nem soluciona IK ou colisões entre membros. Requer dois rasters
distintos por direção; quadros repetidos dentro de um clip são
permitidos, mas uma direção totalmente estática bloqueia exportação.

Se todos os quadros e transições passarem, exporta spritesheet.png
com frameCount colunas e quatro linhas (south/east/north/west),
sem recorte, além de animation.json (layout, âncora, tempos, hashes,
recibos e métricas). Preserva diagnósticos de todas as tentativas
por quadro e direção. Qualquer falha bloqueia atlas completo;
não pula quadros nem usa fallback. Código 0 review_required,
3 blocked, 2 erro de contrato. Sem promoção artística/runtime.
A ordem e o limite de bytes do Terrania ainda exigem V5.5.

Testes de contrato usam fixtures de raster e cinemática; não
comprovam qualidade de movimento real, estabilidade de apoio
ou integração com pesos treinados. Próximo V5.4: correção
anatômica/visual, sem apagar falhas originais.

Continuação: [revisão e correção V5.4](A7_DATASET_CHARACTER_MOTION_REVIEW.md).
