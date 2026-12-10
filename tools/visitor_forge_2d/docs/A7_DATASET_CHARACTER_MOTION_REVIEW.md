# V5.4 — revisão anatômica declarada e correção temporal

Reutiliza a V5.3 integralmente. Não muda rig, roupa, material,
equipamento, rotação autorada, âncora, duração ou limiar temporal.
Primeiro registra o resultado original. Se todos os frames forem
válidos e houver somente falha de deslocamento entre pivôs, tenta
subdivisão inteira do ciclo, até o máximo explicitamente autorizado
(16 frames por direção). Não corrige por redução da amplitude ou
clamp. A duração de cada quadro precisa ser divisível pelo fator e
permanecer >=20 ms. Preserva exatamente os tempos dos keyframes;
não é permitido retimar clipes não cíclicos nesta versão.

## Contrato

A7_CHARACTER_MOTION_REVIEW_JOB_V1: animationJob (V5.3 completo),
animationJobSha256 (digest semântico), maxFrameCount (autorização
explícita, entre a contagem original e 16) e jointLimits (mapa das
quatro direções para mapas de ID de osso: [min,max] em radianos
de delta local). Mapas vazios significam nenhum limite anatômico
declarado naquela vista, não uma validação médica ou física.
Limites não são aprendidos nem universais; autor deve informá-los.

```sh
python -m visitor_forge_2d.dataset_character_motion_review --job motion-review-job.json --job-sha HASH_SEMANTICO --dataset-checkout /caminho/dataset-v062 --output motion-review-out
```

Rejeita violação de limites declarados. Não modifica poses que
falham contato, oclusão, clipping ou equipamentos. Renderiza novas
poses no mesmo backend; exige aprovação dos gates originais e
comparação pixel a pixel de todas as amostras originais nos índices
correspondentes. O pico de deslocamento deve cair. Não reduz
quantidade de imagens distintas, duração ou identidade. Primeiro
fator que passa é selecionado; sem sucesso, conserva diagnóstico
e bloqueia atlas. Sem interpolação de imagens, fallback ou alvo.

Saídas: motion-review.json, resultados completos por tentativa,
selected-animation.json e spritesheet.png somente se selecionado.
Atlas por tentativa é diagnóstico, não candidato aprovado. Código
0 review_required, 3 blocked, 2 erro de contrato. Métricas antes/
depois são de deslocamento por quadro, não velocidade física,
equilíbrio, apoio dos pés, IK, colisões de membros ou qualidade
artística. Correção geométrica anatômica e aprendizado de movimento
continuam pendentes; o limite aqui detecta, não corrige anatomia.
Testes sintéticos validam a lógica, não comprovam qualidade real.
Sem promoção, deploy ou modificação de pesos. V5.5: homologação
real, contrato do Terrania e revisão visual antes de integração.

Continuação: [pré-homologação V5.5](A7_TERRANIA_CHARACTER_PREFLIGHT.md).
