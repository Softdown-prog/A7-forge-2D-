# V5.5 — pré-homologação de locomoção do Terrania

Referência congelada: [Terrania e203f27](https://github.com/Softdown-prog/Terrania/tree/e203f2700075f1686ee5f3e3a37659b94cccb364).
Fontes: src/render/hero/sprites/heroFrame.ts, paintHero.ts,
tests/hero/hero-sprites.test.ts, scripts/sprites3d/atlas_policy.json e ADR 0261.
O leitor de heróis atual exige célula 160, pivô (80,123), linhas
sul/norte/leste/oeste e locomoção 2 repousos + 6 fases de caminhada.
A escala atual depende de alturas sul em repouso: knight 86, mage 105,
druid 78, archer 72 px. O alvo de 96 px do Asset Forge não é o
contrato desse leitor; não alterar o jogo nem ampliar PNG automaticamente.
O limite de 1 MiB/8 MiB decodificado é do ADR de criaturas/NPCs;
adotado aqui como orçamento conservador de ensaio de herói, não como
mudança no contrato do jogo.

## Execução

A7_TERRANIA_LOCOMOTION_PREFLIGHT_JOB_V1 contém hero (knight, mage,
druid, archer), profile (experimental96 ou hero160), idle e walk.
Cada entrada é {"job": job completo V5.3, "sha256": digest semântico}.
Ambos os jobs devem compartilhar exatamente viewsJobSha256, loop=true,
idle.frameCount=2 e walk.frameCount=6. A semântica repouso/caminhada
é autoria explícita, não reconhecida por IA. Não reutilizar ciclo
arbitrário como se fosse locomoção aprovada.
```sh
python -m visitor_forge_2d.terrania_character_preflight --job preflight-job.json --job-sha HASH_SEMANTICO --dataset-checkout /caminho/dataset-v062 --output terrania-preflight-out
```

Executa os clipes com gates V5.3 intactos, reorganiza linhas e junta
colunas sem alterar qualquer pixel, confere 32 células, clipping,
RGBA e orçamento. Para hero160 exige pivô e altura de repouso exatos
do leitor atual; para experimental96 não declara compatibilidade de
dimensões. Não aplica paleta reduzida nem redimensionamento.
Saídas privadas: diagnósticos completos e experimental-locomotion.png
quando passar, preflight.json e hashes. Código 0 = review_required;
3 bloqueado; 2 erro de contrato. Sem cadastro em public/hero-sprites,
sem alteração de SHA256SUMS, máscara, equipamento do jogo, deploy
ou promoção. Nenhuma equivalência a arte 3D publicada.

## Estado de homologação

Testes sintéticos exercitam ambos os tamanhos e ordem do consumidor,
não substituem os testes de render real ou no navegador. Ainda falta
um personagem com quatro projeções autoradas coerentes, pesos reais
se usados, revisão visual, poses de combate e reações específicas,
máscaras, equipamento, captura no jogo e Playwright desktop/Android.
O contrato do jogo também exige revisão antes de mudar assets.
Não declarar V5.5 homologada integralmente até essas evidências.
Dataset Forge avançou para V0.7.0 com aparência portátil; migrar
backends fixados somente com testes de paridade próprios.

Continuação: [modelos V6.0](A7_DATASET_CHARACTER_MODELS.md).
