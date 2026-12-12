# A7 Operator V1 — execução de planos gráficos

Primeira etapa incremental de integração, exclusivamente no Asset Forge.
O operador **não é ainda uma política aprendida**: recebe plano explícito
com parâmetros, não interpreta texto livre. Preserva Neural Core, modelos,
treinadores, pesos e planejador semântico existente. O Dataset Forge não é
alterado. A implementação consome a API Flask v1 já presente na revisão
`52b0f3974c47e408974298bfb69b6f5978c92b28`; capacidades são verificadas
em tempo de execução, sem exigir um checkout ou duplicar o renderer.

## Fluxo

1. Validar plano e congelar SHA-256; exigir o hash na execução.
2. Consultar capabilities; rejeitar incompatibilidade e famílias ausentes.
3. Chamar geometry-operation com kernel foundation por camada.
4. Montar composição editável com os programas retornados, preservando ordem.
5. Chamar foundation-composition-preview e verificar recibos, hashes e PNG RGBA.
6. Exportar plan.json, recipe.json, receipt.json e candidate.png apenas após sucesso.

O servidor é responsável pela validação geométrica e rasterização. O operador
não substitui uma operação rejeitada, não consulta alvos, não usa datasets
de teste, não treina, não agenda jobs e não promove assets. Hashes verificam
integridade, não autoria do servidor ou equivalência matemática da saída.
O recibo registra endpoints e hashes de entradas/saídas, não é ainda corpus
de trajetórias completo; falhas não exportam candidato nem recibo persistente.
O piloto tem 1–16 camadas, canvas 32–256 px, sem transformação/region e
sem materiais procedurais aprendidos, por escopo explícito, não por limite
fundamental do motor. Não alterar parâmetros do plano para obter aprovação.

## Exemplo de plano explícito

```json
{
  "schema": "A7_DATASET_OPERATOR_PLAN_V1",
  "intent": "estudo de medalhão",
  "size": 96,
  "supersample": 4,
  "layers": [
    {
      "id": "metal",
      "family": "circle",
      "parameters": {"center": [0.5, 0.5], "radius": 0.32},
      "style": {"fill": [160, 116, 45, 255], "stroke": null, "stroke_width": 0},
      "offset": [0, 0], "opacity": 1, "visible": true
    },
    {
      "id": "gem",
      "family": "ellipse",
      "parameters": {"center": [0.5, 0.5], "radii": [0.14, 0.21], "angle": 0},
      "style": {"fill": [38, 144, 178, 255], "stroke": null, "stroke_width": 0},
      "offset": [0, 0], "opacity": 1, "visible": true
    }
  ]
}
```

Salve como plan.json fora do repositório. Com Forge instalado e um painel
Dataset já autorizado em execução:

```sh
SHA=$(python -m visitor_forge_2d.dataset_operator check --plan plan.json)
# A7_PANEL_TOKEN deve estar no ambiente protegido, não na linha de comando.
python -m visitor_forge_2d.dataset_operator execute --plan plan.json \
  --plan-sha "$SHA" --origin http://127.0.0.1:8765 --output candidate-out
python -m unittest discover -s tools/visitor_forge_2d/tests -p test_dataset_operator.py -v
```

Origem explícita: HTTP apenas loopback, HTTPS remoto; sem redirects, proxy,
endpoints arbitrários, retries ou alteração de configuração. Timeout por
requisição 20 s, máximo 4 MiB JSON por resposta. Saída exclusiva;
interrupções de escrita exigem novo diretório, sem retomar automaticamente.
Não usar uma API remota sem autorização. Nenhum token é persistido no recibo.

## Incremento V1.1 — ligação com fundamentos aprendidos

O comando prepare-foundation consome o modelo estatístico existente
A7_FOUNDATION_DISTRIBUTION_V1, identificado por SHA-256 e validado pelo
próprio treinador (incluindo hash do código). Não modifica o treinador.
Use o mesmo formato do plano acima, troque schema por
A7_OPERATOR_FOUNDATION_JOB_V1, acrescente seed inteiro de 0 a 2^64-1
e coloque parameters: null nas camadas cuja geometria deseja amostrar.
Ao menos uma camada deve ser aprendida. Apenas circle, ellipse, rectangle
e cubic são suportadas pelo modelo V1; as outras camadas podem ser explícitas.
Para curvas abertas, utilize stroke e fill null conforme o contrato upstream.

```sh
SHA=$(python -m visitor_forge_2d.dataset_operator prepare-foundation \
  --job job.json --model model.json --model-sha HASH_REAL_DO_MODELO \
  --output prepared)
python -m visitor_forge_2d.dataset_operator execute --plan prepared/plan.json \
  --plan-sha "$SHA" --origin http://127.0.0.1:8765 --output candidate-out
```

A preparação produz job.json, plan.json e preparation.json com identidade
do modelo, treinador, seed por camada aprendida, hashes dos programas e
plano. Preserve esse diretório junto ao recibo da execução; o hash do plano
liga os dois, mas não autentica a origem. A execução mantém modo explicit_plan:
aprendeu parâmetros na preparação, não seleção de ferramentas, topologia,
materiais ou linguagem. Não reutiliza o planejador de relevo V4.2 porque
converter silenciosamente seu relevo/material em pintura plana perderia
informação. Nenhuma referência-alvo nem corpus é lido. Uma amostra inválida
falha, sem fallback para regras. O teste adicional usa modelo sintético,
não checkpoint real; homologação visual e comparação direta ainda pendentes.

## Incremento V1.2 — política determinística de seleção

A meta estruturada A7_OPERATOR_GEOMETRIC_GOAL_V1 tem os mesmos campos
do job V1.1, mas cada camada substitui family por shape. O operador
seleciona uma família e uma fonte de parâmetros por requisitos completos,
sem ler texto livre, sem adivinhar restrições omitidas e sem acesso a alvo.
Política base congelada: topology_rules_v1, não treinada.

| shape (campos exatos) | Família selecionada |
|---|---|
| topology=point | point |
| topology=open, boundary=linear, segments=1 | segment |
| topology=open, boundary=linear, segments=multiple | polyline |
| topology=open, boundary=bezier, degree=2 | quadratic |
| topology=open, boundary=bezier, degree=3 | cubic |
| topology=closed, boundary=elliptic, axes=equal | circle |
| topology=closed, boundary=elliptic, axes=independent | ellipse |
| topology=closed, boundary=linear, corners=4, right_angles=true | rectangle |
| topology=closed, boundary=linear, corners=3 | triangle |
| topology=closed, boundary=linear, regular=true, corners=5-10 (string) | regular_polygon |

Campos numéricos da tabela são números JSON; right_angles e regular são
booleanos. Exemplo: substitua family: circle por
shape: {"topology":"closed","boundary":"elliptic","axes":"equal"}.
O campo parameters contém todos os argumentos geométricos explícitos ou null.
Neste último caso somente quatro famílias têm amostrador existente e
o modelo identificado é obrigatório. Parâmetros parciais, requisitos
extras, ambiguidade e pintura incompatível bloqueiam a preparação.
O renderer upstream continua responsável pela validade dos valores
geométricos, incluindo cardinalidade e limites. A política não certifica
que uma imagem satisfaz a intenção artística.

```sh
SHA=$(python -m visitor_forge_2d.dataset_operator prepare-goal \
  --goal goal.json --output prepared)
# Para uma camada com parameters:null, acrescente --model e --model-sha.
python -m visitor_forge_2d.dataset_operator execute --plan prepared/plan.json \
  --plan-sha "$SHA" --origin http://127.0.0.1:8765 --output candidate-out
```

routing.json vincula a meta, seleção de família, fonte explícita/estatística,
endpoint, plano e eventual preparação do modelo. Não contém promoção nem
marca os dados como treino. Use como baseline de futura política aprendida;
não como prova de inteligência adquirida. A execução usa os mesmos gates
do V1 e confirma a disponibilidade da família no painel. Nenhum endpoint
novo, serviço, peso ou código Dataset Forge alterado.

## Incremento V1.3 — memória de execução (trajetórias)

O execute aceita --journal CAMINHO.jsonl opcional. Cada tentativa válida
cria um arquivo exclusivo com permissão 0600 em sistemas POSIX.
O journal fica fora do diretório do candidato para sobreviver a falhas.
Exemplo:

```sh
python -m visitor_forge_2d.dataset_operator execute --plan prepared/plan.json \
  --plan-sha "$SHA" --origin http://127.0.0.1:8765 \
  --output candidate-out --journal attempt-001.jsonl
```

Contrato A7_OPERATOR_TRAJECTORY_EVENT_V1: sequência crescente a partir
de zero, hash do evento anterior, SHA-256 do evento sem event_sha256,
tempo monotônico decorrido, tipo e dados. Cada linha é escrita e
sincronizada antes de prosseguir. Eventos: attempt_started (plano
congelado), phase, tool_started (endpoint e hash da entrada),
tool_returned (hash da resposta, ainda não verificada),
capabilities_verified, layer_verified (identidade e hash do programa),
preview_verified, attempt_finished ou attempt_failed. O evento terminal
de sucesso significa execução validada, não gravação dos arquivos finais
nem aprovação artística. Falha preserva fase e categoria, sem texto
arbitrário de exceções, token, headers, URL ou PNG base64. O plano
contém intenção e parâmetros do usuário: use somente conteúdo destinado
ao projeto, sem segredos. Não enviar o journal automaticamente a terceiros.

Interrupção ou falha de disco pode deixar arquivo parcial/sem terminal:
não retomar, não considerar sucesso; iniciar nova tentativa em novo arquivo.
Validação de plano/hash e inicialização do cliente precedem attempt_started;
falhas anteriores não produzem trajetória completa. Encadeamento detecta
alterações acidentais, não prova autoria nem impede reescrita deliberada.
Esta opção não muda a API execute antiga nem os recibos V1.

Preservar goal.json/routing.json ou job.json/preparation.json junto do
journal e recibo final para contexto das decisões. O journal registra
hashes de estados intermediários, não armazena todas as respostas brutas.
Nenhum evento é aprovado como treino. Não há correções automáticas,
recompensa, política treinada, exportador de corpus ou verificador de
trajetórias nesta etapa; são próximos incrementos. Os testes adicionais
usam transporte injetado e disco temporário.

## Incremento V1.4 — auditoria offline de experiências

O comando audit-trajectory verifica a cadeia, ordem de eventos, tempo
monotônico, plano congelado, argumentos de autoria reconstruídos do plano,
identidade das camadas e vínculos de hashes de renderização. Classifica
prefixo válido sem terminal como incomplete, falha registrada como failed,
sucesso estrutural como review_required. Corrupção, sequência impossível,
eventos após terminal e campos extras são rejeitados. Um trecho final
sem newline é marcado como torn_tail; não promove tentativa incompleta.

```sh
python -m visitor_forge_2d.dataset_operator audit-trajectory \
  --journal attempt-001.jsonl --artifacts candidate-out --output audit.json
```

--artifacts é opcional e só aceito para tentativa com terminal de sucesso:
confere plano, receita, programas por camada, recibo, trace e PNG RGBA
não vazio contra a trajetória. Sem essa opção, artifacts_verified=false.
A auditoria não consulta a rede, não restaura estado, não corrige o
journal e não altera arquivos existentes. Saída exclusiva. Exit 0 para
review_required, 3 para failed/incomplete, 2 para rejeição. Limites:
2 MiB de journal, 100 eventos (V1 tem no máximo 16 camadas); leitura
de cada artefato até 4 MiB. As trajetórias legítimas do executor atual
cabem nesses limites. A checagem verifica consistência e integridade,
não autenticidade de origem, validade artística ou equivalência com
uma referência. Todos os relatórios permanecem training_eligible=false.
Não há corpus aprovado nem treino nesta fase. Três testes de contrato
adicionados (sucesso/artefatos, falha/truncamento e corrupção/reencadeamento).

## Incremento V1.5 — feedback explícito e pares de correção

O comando record-feedback reaudita a trajetória original. Para revisão
visual exige os artefatos conferidos; tentativas falhas admitem apenas
observações técnicas e não podem receber accept. Incompletas não entram.
Exemplo de feedback.json (substitua o hash pelo SHA-256 dos bytes do journal):

```json
{
  "schema": "A7_OPERATOR_FEEDBACK_V1",
  "journal_sha256": "HASH_REAL_DO_JOURNAL",
  "verdict": "revise",
  "observations": [
    {"layer_id": "gem", "category": "placement", "note": "Mover a gema para a direita"}
  ],
  "changes": [
    {"layer_id": "gem", "replace": {"offset": [0.1, 0]}}
  ]
}
```

Verdict: accept, revise, reject; observações explícitas com categoria
geometry, placement, paint, visibility, composition, technical ou other.
layer_id null indica observação global. Apenas revise aceita mudanças.
Cada camada pode substituir campos completos parameters, style, offset,
opacity ou visible, mantendo família, identidade, ordem, intenção e
canvas. Não há alteração silenciosa de campos nem correção automática.
Revisões sem mudança, campos desconhecidos e parâmetros incompatíveis
são rejeitados. O servidor permanece responsável pela validade geométrica.

```sh
python -m visitor_forge_2d.dataset_operator record-feedback \
  --journal attempt-001.jsonl --artifacts candidate-out \
  --feedback feedback.json --output feedback-out
SHA=$(python -m visitor_forge_2d.dataset_operator check --plan feedback-out/revision-plan.json)
python -m visitor_forge_2d.dataset_operator execute \
  --plan feedback-out/revision-plan.json --plan-sha "$SHA" \
  --origin http://127.0.0.1:8765 --output retry-out --journal attempt-002.jsonl
python -m visitor_forge_2d.dataset_operator link-correction \
  --journal attempt-001.jsonl --artifacts candidate-out --feedback feedback.json \
  --retry-journal attempt-002.jsonl --retry-artifacts retry-out --output pair.json
```

Para tentativas failed omita os artefatos correspondentes. O registro
A7_OPERATOR_FEEDBACK_RECORD_V1 vincula plano original, auditoria,
feedback e plano proposto. A7_OPERATOR_CORRECTION_PAIR_V1 exige nova
trajetória concluída do hash exato do plano proposto, com artefatos
verificados se houver sucesso. Uma correção também pode falhar.
O par não prova melhora estética: improvement_verified=false.
A declaração accept é observação do revisor, não art_approved nem
autorização de treinamento. Nenhum registro vira rótulo automaticamente;
identidade do revisor não é autenticada. Saídas exclusivas, sem reescrita
de histórico, sem chamadas de rede nos dois comandos de feedback.
Três novos testes com transporte sintético, sem homologação VPS.

## Incremento V1.6 — avaliação comparativa

O comando evaluate-correction revalida o par V1.5 e compara duas
tentativas vinculadas. Distingue recuperação/regressão técnica de
mudança visual. Se ambas concluírem com artefatos verificados, mede
cobertura de alpha não zero, alpha médio, centro e dimensões da caixa
visível (normalizados de 0 a 1), fração de pixels alterados e MAE RGBA
premultiplicado normalizado. RGB invisível não conta como mudança.
As métricas descrevem a imagem inteira, não camadas individuais.

Critérios explícitos, separados do feedback, em criteria.json:

```json
{
  "schema": "A7_OPERATOR_CORRECTION_CRITERIA_V1",
  "source_journal_sha256": "HASH_REAL_DO_JOURNAL",
  "feedback_sha256": "HASH_CANONICO_DO_FEEDBACK",
  "metrics": [{"metric": "alpha_coverage", "desired": 0.25, "tolerance": 0.02}]
}
```

Hash canônico usa digest(feedback), JSON ordenado e compacto conforme
contrato Python do operador, não o hash dos bytes do arquivo.
Métricas permitidas: alpha_coverage, alpha_mean, bbox_center_x,
bbox_center_y, bbox_width, bbox_height. Sem duplicatas; desired e
tolerance em [0,1]. Erro = max(0, abs(medida - desired) - tolerance).
Uma redução superior a 1e-9 é melhoria desse critério; aumento é
regressão. Resultado mixed se há ganhos e perdas, improved se
há ganho sem regressões, unchanged se não mudou o erro, regressed se
há perda sem ganhos. metrics=[] produz apenas descrição. Se uma
tentativa falhou, metric_outcome=unavailable, sem inventar imagem.

```sh
python -m visitor_forge_2d.dataset_operator evaluate-correction \
  --journal attempt-001.jsonl --artifacts candidate-out --feedback feedback.json \
  --retry-journal attempt-002.jsonl --retry-artifacts retry-out \
  --criteria criteria.json --output comparison.json
```

Recomenda-se congelar os critérios antes da nova execução. O hash
vincula critérios ao par mas não prova a ordem cronológica:
criteria_precommitted_verified=false. Não confundir meta escalar com
imagem-alvo; nenhum alvo visual é usado. Não há comprovação de
causalidade, identidade de renderer, qualidade artística, aprovação ou
recompensa de treino. O relatório A7_OPERATOR_CORRECTION_EVALUATION_V1
conserva artistic_improvement_verified=false e training_eligible=false.
Sem alteração do histórico, rede ou pesos. Dois novos testes sintéticos
cobrem métricas, trade-off, vínculos e recuperação técnica.

## Incremento V1.7 — inventário e curadoria de experiências

Módulo learning/operator_experience_corpus.py, import público
visitor_forge_2d.operator_experience_corpus. Recebe somente evidências
existentes no disco e um manifesto explícito A7_OPERATOR_EXPERIENCE_MANIFEST_V1.
Cada entrada requer group_id (minúsculas, dígitos, hífen ou underscore),
source_kind (synthetic, live_claimed ou unknown), journal, retry_journal,
feedback, criteria (cada um objeto path relativo à raiz e sha256 dos bytes),
artifacts e retry_artifacts (diretórios relativos ou null se falhou).
Não confia em relatórios de avaliação pré-calculados: reexecuta auditoria
e comparação offline. Caminhos absolutos, traversal, symlinks e hashes
incorretos são rejeitados. Limite operacional do primeiro lote: 256 pares
por manifesto; nenhum lote de dados é gerado automaticamente.

```sh
python -m visitor_forge_2d.operator_experience_corpus \
  --root evidence --manifest manifest.json --output inventory.json
```

A partição é estável por group_id com SHA-256, buckets 80/10/10.
São proporções esperadas, não garantidas em pequenos lotes. Não força
partições não vazias. Todas as tentativas relacionadas devem compartilhar
grupo semântico definido pelo curador (mesmo asset, variações, família de
origem e linhagem). Rejeita transição geométrica duplicada e identidade
exata de journal, plano, geometria (sem intenção e IDs) ou PNG cruzando
grupos. Essa proteção vale dentro do manifesto; não substitui auditoria
global de múltiplos lotes, similaridade perceptual, revisão de agrupamento
ou controle de vazamento semântico. Não misturar acervos sem reauditoria.

O inventário separa context (plano antes da decisão, observações e
critérios) de proposed_action (mudanças) e observed_outcome (comparação
posterior). Resultados posteriores nunca devem ser entradas da política.
Registra hashes de evidências, transições e amostras, contagens por
partição e resultado técnico/métrico. Todos os registros ficam em
quarantine, inclusive os que melhoraram uma métrica. source_kind é
declaração não autenticada; não há prova de execução real. Critérios
podem ter sido escolhidos depois da execução. Nenhum rótulo de preferência
é aprovado e training_ready=false. Não confundir inventário com corpus
homologado ou seleção de ferramentas aprendida.

Saída exclusiva com permissão 0600 em POSIX. Conteúdo pode incluir
intenções e notas privadas; guardar fora do Git. Quatro testes sintéticos
cobrem partição, quarentena, duplicação, vínculos e caminhos. Não treina
nem altera pesos ou Dataset Forge.

## Incremento V1.8 — treinador experimental de decisão CPU

Módulo operator_decision_training.py. Aprende somente a escolher um
campo de correção (offset, opacity, parameters, style, visible), para
uma camada já indicada pela observação. Não aprende coordenadas,
seleção de família, linguagem natural nem desenho completo. Naive Bayes
categórico com suavização de Laplace; sem dependência adicional de GPU.
Entradas: família, categoria única da observação, nomes das métricas,
visibilidade atual e composição simples/múltipla. Não recebe a nova
receita, resultado posterior, identificadores ou texto da observação.
Saída é uma proposta de ação, nunca uma alteração automática do plano.
Abstém-se para atributo inédito ou margem inferior a 0,10; pontuação
não calibrada como probabilidade de sucesso artístico.

Reaudita manifesto e inventário V1.7 e exige os hashes canônicos
de inventário e revisão. A revisão separada A7_OPERATOR_DECISION_REVIEW_V1
contém inventory_sha256, reviewer e entries: cada entrada com
sample_sha256, decision (approve/reject), note e quatro booleanos
source_checked, criteria_predeclared, groups_reviewed, comparison_reviewed.
Aprovação exige os quatro verdadeiros, source_kind live_claimed,
duas execuções concluídas, melhoria métrica sem regressão e exatamente
uma camada/campo alterado. A revisão humana deve verificar origem real,
critério anterior ao retry, agrupamento semântico e comparação; o
software não autentica o revisor nem prova essas declarações. Sintéticos,
desconhecidos e itens sem revisão ficam excluídos. Inventário não é
modificado ou promovido. Não fabricar aprovações para liberar o piloto.

Mínimos experimentais: 16/6/6 exemplos e 8/3/3 grupos independentes
em treino/validação/teste; duas classes de ação no treino e dois grupos
por classe. Ajuste apenas no treino, comparação da validação contra
maioria e regras fixas; contabiliza cobertura, acerto total e acerto
condicional à decisão. Teste reservado, sem avaliação nesta etapa.
Mínimos são gates do piloto, não garantias de generalização.
A comparação avalia imitação de ações revisadas, não melhora visual
causada pelo modelo. Não há integração automática à execução.

```sh
python -m visitor_forge_2d.operator_decision_training \
  --root evidence --manifest manifest.json --review review.json \
  --inventory-sha HASH_CANONICO_INVENTARIO --review-sha HASH_CANONICO_REVISAO \
  --output decision-pilot
```

Saída exclusiva model.json e report.json, com hashes, classes,
contagens e métricas. Não alterar checkpoints anteriores ou publicar
pesos automaticamente. Três testes sintéticos de unidade; acerto do
algoritmo em exemplos de teste unitário não comprova generalização.
Nenhum corpus real, treino ou homologação é fornecido neste incremento.

## Incremento V1.9 — inferência de decisão e campanha inicial

O comando propose-correction consome contexto V1.8 (plan, observations,
criteria), camada explícita e checkpoint identificado por hash canônico.
Valida contrato, código exato do treinador, contagens de classes,
vocabulário, identidade das amostras e flags. A proposta contém ação
ou abstenção, pontuações, regra de referência e hashes. Nunca gera
valores de parâmetros, modifica o plano ou chama a API. O checkpoint
não é autenticado só pelo hash; usar apenas artefato de treino confiável.

```sh
python -m visitor_forge_2d.dataset_operator propose-correction \
  --context context.json --layer-id shape --model decision-pilot/model.json \
  --model-sha HASH_CANONICO_MODELO --output proposal.json
python -m visitor_forge_2d.dataset_operator prepare-decision-campaign \
  --output campaign.json
```

A campanha é um roteiro executável por etapas manuais, não evidência.
20 grupos fixados antes de ver resultados, 40 pares planejados (24 treino,
8 validação, 8 teste). Cada grupo tem dois estudos de um círculo ou elipse
com aparência e tamanho próprios: deslocamento para alinhar centro da
caixa visível e ajuste de raio para corrigir largura. Metas escalares
e tolerância de 0,025 predefinidas. Alocação deliberada de grupos
12/4/4 usando split_for, não amostragem proporcional 80/10/10.
Nenhuma API é chamada na preparação. São casos controlados de autoria
procedural para execução real no painel, não referências naturais nem
prova de diversidade artística.

Procedimento por caso: guardar campanha e hash antes da execução; salvar
plan em arquivo e execute com plan_sha256 e journal exclusivos. Inspecionar
PNG, conferir observação (não presumir erro), construir feedback revise
vinculado ao hash de bytes do journal e com proposed_change; construir
criteria V1.6 com a lista predefinida e hash do feedback. Congelar ambos
antes do retry; record-feedback gera plano de revisão; execute, link-correction
e evaluate-correction geram evidências. Manter arquivos em raiz privada,
montar manifesto V1.7 com grupos intactos e hashes de bytes. Revisar
resultados e origem de modo independente; não inventar aprovações.
Se os mínimos de exemplos ou grupos não forem atingidos, ampliar
campanha após análise, sem alterar gates ou mover grupos entre splits.
A campanha usa apenas duas ações; regra fixa pode acertar todas.
O piloto mede funcionamento e imitação; superioridade exige casos
ambíguos independentes e avaliação em desenhos reais. Não liberar
teste para ajuste de hiperparâmetros.

Dois testes unitários adicionais (checkpoint/proposta e campanha).
Sem coleta real ou treinamento nesta revisão. Próxima etapa:
executar a campanha na VPS e produzir relatório de evidência.

## Incremento V1.10 — execução na VPS existente

Workflow manual a7-operator-vps.yml, sem push, cron ou gatilho por issue.
Reutiliza runner self-hosted autorizado; não altera os workflows de CI,
Dataset Forge, Painel, MCP, Docker, serviços ou credenciais. Configuração
necessária no ambiente GitHub a7-operator-vps (proteger e limitar à main
antes de usar): variável A7_OPERATOR_ROOT com diretório absoluto privado
já existente e gravável pelo runner; A7_OPERATOR_PYTHON opcional com
Python >=3.11 e Pillow já instalados (default python3); A7_OPERATOR_ORIGIN
com origem autorizada do painel (HTTPS ou HTTP loopback); secret
A7_PANEL_TOKEN existente/autorizado. Não colocar segredos em inputs,
issues ou arquivos Git. Não criar nova porta para viabilizar o acesso.
Confirmar label do runner, armazenamento persistente e disponibilidade
do painel antes de dispatch. A concorrência do workflow só serializa
este fluxo, não substitui admissão compartilhada dos outros jobs VPS.

Actions > A7 Operator VPS campaign > Run workflow, main, operation=collect,
runner_label existente, run_id novo. Coleta 40 pares (80 renderizações),
sequencialmente, com planos e critérios congelados, journals, PNGs e
comparações. Gera manifest.json, inventory.json e collection-result.json
na pasta privada run_id. Guarda falha e histórico; interrompe na primeira
falha técnica, sem repetir automaticamente e sem reutilizar run_id.
Não cria revisão humana; live_claimed indica origem declarada, não
autenticada. Correções predefinidas são controladas e não rótulos
aprovados. Nenhum dado, imagem ou peso é enviado como artifact Actions.
Somente contagens/hashes/resumo são registrados no log.

Após inspeção independente, gravar review.json privado pelo operador,
com as declarações V1.8 verificadas. Executar operation=train, mesmo
run_id, inventory_sha e review_sha canônicos. Reaudita evidências e
executa o treinador existente; decision-pilot/model.json e report.json
ficam no mesmo diretório privado, sem promoção. A coleta não chama fit.
Não executar treino antes dos mínimos e revisão; não inventar hashes.

Alternativa no terminal autorizado: python -m visitor_forge_2d.operator_vps_campaign
collect --root DIRETORIO_PRIVADO --run-id pilot-01, com origem e token no
ambiente. Para train, usar os mesmos parâmetros e os dois hashes.
Dois testes de contrato sintéticos adicionados; CI não acionado.
Workflow candidato, sem confirmação de disponibilidade da configuração
ou execução nesta sessão.

## Incremento V1.11 — pré-verificação operacional

A inspeção da main Dataset Forge 18fd125 confirmou estaticamente os
contratos das rotas capabilities, geometry-operation e
foundation-composition-preview (payload direto), sem testar a origem VPS.
O workflow agora oferece preflight como opção padrão. Usa run_id novo,
duas correções controladas (círculo/deslocamento, elipse/largura),
quatro renderizações ao todo, auditadas com o mesmo executor da campanha.
Grava preflight-result.json e artefatos privados, sem manifest/inventory
e sem gerar amostras para treino. Passa se ambas as correções reduzem
erro, terminam dentro da tolerância e anunciam a mesma versão não vazia
do Dataset; relatório registra os critérios e hashes. Status review_required
(exit 3) se os critérios falharem; falha técnica exit 2 com tentativa
preservada. Transportes sintéticos não qualificam preflight. Não prova
identidade do renderer, nem aprova coleta automaticamente.

Antes de coletar: abrir Actions > A7 Operator VPS campaign > Run workflow,
branch main, operation=preflight, label do runner autorizado e run_id
novo (ex.: operator-probe-01). Não reutilizar o ID para collect.
Configurar ambiente protegido conforme V1.10, sem inserir segredos
nos inputs. Se o preflight passar e o responsável confirmar admissão
e recursos compartilhados, disparar collect com outro ID. O workflow
não chama collect nem train por conta própria; o status passed não
substitui revisão humana. Nenhum preflight disparado nesta alteração.
Dois testes sintéticos adicionados; CI não acionado.

## Incremento V1.12 — avaliação retida de decisão

Módulo independente operator_decision_evaluation.py; não modifica bytes
do treinador V1.8, checkpoints, workflow ou integração VPS. Requer
manifesto, revisão humana, inventário, modelo e relatório com identidades
canônicas congeladas. Reaudita as evidências, reconstrói deterministicamente
as contagens de treino e exige igualdade integral dos dois artefatos
antes de medir validação/teste. Não atualiza modelo, não ajusta margem
ou outros hiperparâmetros e não usa rótulos de teste para ajuste.
A reserva é lógica por grupo, não armazenamento de teste selado: cabe ao
responsável impedir consultas repetidas para escolher modelos.

Compara os três métodos nos mesmos casos: Naive Bayes, maioria do treino,
regras fixas. Mede cobertura, acerto incluindo abstenções, acerto entre
decisões emitidas, recall por classe, média de recall e matriz de confusão.
Relata vitórias/empates/derrotas por grupo contra cada baseline, sem
tratar casos relacionados como observações independentes. Sem inferência
estatística: primeiro lote é pequeno.

Protocolo fixo inicial: cobertura >=80%, ganho absoluto de acerto >=5
pontos percentuais sobre ambos baselines, nenhuma regressão no recall
macro e nenhuma classe inédita, em validação e teste. Se faltar qualquer
condição, not_demonstrated. review_candidate indica só que os gates
descritivos passaram; jamais aprovação artística ou de implantação.
Empate com regras fixas não demonstra vantagem do aprendizado.
O piloto de círculos/elipses pode facilmente empatar; não relaxar gates
nem mover exemplos após ver resultados.

```sh
python -m visitor_forge_2d.operator_decision_evaluation \
  --root evidence --manifest manifest.json --review review.json \
  --model decision-pilot/model.json --report decision-pilot/report.json \
  --inventory-sha HASH_INVENTARIO --review-sha HASH_REVISAO \
  --model-sha HASH_MODELO --report-sha HASH_RELATORIO --output holdout.json
```

Hashes são os canônicos de op.digest. Saída exclusiva, não sobrescreve
modelo/relatório; guarda identidade das partições e protocolo. Nenhuma
chamada à API Dataset ou execução de campanha. Três testes sintéticos
adicionados. Nenhum treinamento ou avaliação real efetuado; aguardando
evidências revisadas. A configuração VPS fica pendente por decisão do
proprietário. Não usar relatórios sintéticos como resultados reais.

## Incremento V1.13 — revisão de contratos e campanha sintética

Corrige o transporte sintético que não anunciava elipses, embora
preflight V1.11 exija uma. O double específico da campanha desenha
círculos e elipses sem rotação via Pillow e respeita deslocamento e
raios; o transporte original de PNG fixo continua para testes de
integridade. Novo teste percorre os 40 pares em quarentena, verifica
grupos/partições e resultados métricos; preflight sintético deve atingir
critérios sem ser aprovado. Não usar esse double como substituto do
Dataset Forge ou como evidência de treino. Nenhum gate foi reduzido.

prepare_goal passa a exigir cardinalidade coerente com o descritor
e foundation_authoring: polígono regular 5..10 lados, polilinha 3..6
vértices, triângulo/quadrática 3 pontos e cúbica 4. Recusa inconsistência
antes de gerar plano; a validação completa da geometria continua no
motor upstream. Contratos anteriores de plano/journal preservados.

Revisão estática e dois novos testes; não executados nesta sessão.
Checkout local indisponível por DNS. Nenhum workflow, infraestrutura
VPS, modelo, checkpoint ou Dataset Forge alterado. A primeira campanha
real permanece pendente.

## Incremento V1.14 — propostas de parâmetros geométricos

propose-parameters usa journal e artefatos auditados da execução
original, com pedido A7_OPERATOR_PARAMETER_REQUEST_V1: schema,
source_journal_sha256 (hash de bytes do journal), layer_id, action,
metric, desired e tolerance. A ação é explícita, podendo vir de uma
decisão anterior; não é selecionada por este solver. A partir da
medida do PNG calcula o resíduo até a meta escalar. Para offset
(bbox_center_x/y), soma o resíduo ao eixo; para parameters
(bbox_width/height), soma metade do resíduo ao raio correspondente.
No círculo o ajuste de raio altera ambos os eixos.

Limita piloto a uma camada opaca, preenchida, sem traço, círculo ou
elipse sem rotação; verifica coerência da geometria e PNG, margens
da autoria e da área renderizada, raio mínimo de dois pixels,
passo máximo 0,25 para deslocamento e 0,125 para raio. Recusa
clipping e casos fora do domínio sem clamp, sem alterar a meta.
Dentro da tolerância, retorna already_within_tolerance. Fora dela,
retorna proposal_requires_render, mudança compatível com feedback V1.5,
plano candidato e hashes, medidas anteriores e previsão geométrica
contínua. Não confundir previsão com medida de rasterização.

```sh
python -m visitor_forge_2d.dataset_operator propose-parameters \
  --journal attempt.jsonl --artifacts candidate-out \
  --request parameter-request.json --output parameter-proposal.json
```

O responsável deve revisar a proposta, congelar critérios e feedback,
executar novo candidato e comparar com evaluate-correction. Não
autoriza execução automática, não cria aprovação nem aprende valores;
a fórmula é baseline determinístico para futuros métodos aprendidos.
Nenhuma imagem-alvo, resultado posterior ou referência privada entra
no cálculo. Dois testes sintéticos novos cobrem propostas de
deslocamento/raio (círculo/elipse), comparação, no-op e rejeições.
Não executados nesta revisão; sem homologação do painel real,
sem treino, sem alteração da VPS ou dos modelos anteriores.

## Incremento V1.15 — relações geométricas entre partes

propose-relations recebe journal/artefatos auditados e
A7_OPERATOR_RELATION_REQUEST_V1 (schema, source_journal_sha256,
moving_layer, relations). Uma camada móvel, 1..12 restrições,
referências fixas. Cada restrição: anchor_layer, axis x/y, kind
center_delta (centro móvel menos centro fixo), gap_after (borda
inicial móvel menos borda final fixa) ou gap_before (borda inicial
fixa menos borda final móvel), desired e tolerance. Gap não negativo
é espaçamento projetado no eixo; gap zero não prova contato real
entre contornos. Coordenadas normalizadas.

Suporta retângulos, círculos e elipses sem rotação, preenchidos
opacos, sem traço, sem clipping. Compara comandos do programa
auditado com a geometria declarada. Calcula a interseção de
intervalos de deslocamento de cada eixo com domínio, margem
e passo máximo 0,25. Escolhe a menor translação absoluta que
satisfaz todos os intervalos. Preserva demais camadas, topologia,
parâmetros e aparência. Retorna infeasible_constraints se
incompatíveis; already_within_tolerance quando não precisa mudar;
proposal_requires_render se há mudança. Não altera o plano original,
não move âncoras, não resolve interpenetração global ou relações
de contorno. Nenhuma imagem alvo ou aprendizado.

```sh
python -m visitor_forge_2d.dataset_operator propose-relations \
  --journal attempt.jsonl --artifacts before --request relation-request.json \
  --output relation-proposal.json
python -m visitor_forge_2d.dataset_operator evaluate-relations \
  --journal attempt.jsonl --artifacts before --request relation-request.json \
  --retry-journal retry.jsonl --retry-artifacts after --output relation-evaluation.json
```

Após revisão e execução explícita do candidato, evaluate-relations
recalcula proposta, verifica hash e journal/PNG/receita do retry
e mede restrições na geometria contínua dos comandos. PNG auditado
não equivale a máscara de cada camada; pixel_relations_verified=false.
Não confundir espaçamento de caixas com qualidade de composição,
contato entre contornos ou visibilidade. Resultado não entra
automaticamente no corpus V1.7 de métricas de imagem. Dois testes
sintéticos cobrem alinhamento, espaçamento, retry e conflitos.
Não executados nesta sessão. Sem alteração de infraestrutura,
modelos, treinador ou Dataset Forge.

## Incremento V1.16 — contenção, sobreposição e encaixe de borda

A7_OPERATOR_RELATION_REQUEST_V2 usa os mesmos campos e comandos CLI
da V1; V1 conserva os tipos e as metas de igualdade anteriores.
V2 acrescenta quatro tipos, com metas de mínimo:
desired - tolerance (limitado inferiormente a zero). As restrições
novas compartilham os intervalos de translação com as anteriores.

- inside_rectangle, axis xy: toda a forma móvel (retângulo,
  círculo ou elipse sem rotação) deve permanecer dentro de uma
  âncora retangular, com a folga mínima em cada borda.
- rectangle_overlap, axis xy: dois retângulos devem compartilhar
  uma extensão mínima positiva em ambos os eixos. Não se trata
  de área-alvo de interseção.
- rectangle_contact_after / rectangle_contact_before, axis x/y:
  dois retângulos devem encostar as bordas no eixo indicado
  (distância zero), com extensão compartilhada mínima positiva
  no eixo perpendicular; contato apenas por um vértice não basta.

Sobreposição e contato exigem desired > tolerance. Não aceita
círculo/elipse nessas duas relações: caixas sobrepostas não provam
contato curvo. As relações são exatas no modelo contínuo suportado,
com tolerância numérica de 1e-9 na avaliação; não representam
máscaras rasterizadas ou visibilidade após sobreposição. A métrica
de contato registra também a distância assinada entre bordas.
Não redimensiona, não recorta, não cria operação booleana nem
disfarça impossibilidade: interseção vazia de intervalos significa
infeasible_constraints. Mantém âncoras e demais partes intocadas.

O Dataset Forge já oferece region_geometry (álgebra retangular
em grade e relações de círculos) e foundation_shape_boolean
(pertinência amostrada em grade supersampled). Não replicar
esses motores no operador. V1.16 resolve restrições de translação,
não uma operação de união/interseção vetorial; integração de
contornos curvos e máscaras por camada permanece futura.
Três testes adicionados, abrangendo contenção, encaixe, sobreposição,
impossibilidade e rejeição de extrapolação para curvas. Nenhum
teste completo ou CI executado nesta revisão: checkout local
bloqueado por DNS. Sem treinamento, mudança de VPS ou Dataset Forge.

## Incremento V1.17 — inspeção rasterizada de partes isoladas

Módulo operator_mask_inspection.py. Reutiliza exclusivamente o
endpoint foundation-composition-preview existente do Dataset Forge
(revisão consultada 397a2af), sem novo renderer ou alteração upstream.
Audita o journal e candidato original. Pedido
A7_OPERATOR_MASK_REQUEST_V1: schema, source_journal_sha256, threshold
(inteiro 1..255, fixado antes da inspeção), pairs (lista de objetos
a,b com IDs de camadas distintas). Máximo oito camadas, doze pares
não repetidos. Renderiza uma receita isolada por camada selecionada,
mantendo tamanho, supersampling, programa, posição e aparência.
Não força opacidade, não muda geometria; recusa máscara vazia.
Exige digest de capabilities idêntico ao journal antes e depois,
versão anunciada estável e recibos de programa, receita, PNG e bbox.

Mede interseção/união de pixels ocupados (alpha >= threshold), IoU,
fração de A dentro de B e vice-versa, vizinhança de quatro direções
entre pixels e toque da máscara no limite do canvas. Resultado
distingue overlap, adjacent_4 e separate_4. Vizinhança não prova
tangência contínua, e máscara isolada não prova visibilidade após
oclusão. Sem inferência de qualidade artística ou aprovação.
Salva RGBA isolado, PNG L de alpha, pedido e relatório privado
com hashes e recibos; nenhum peso ou dado enviado ao GitHub.
Digest estável não autentica o renderer. Não há comparação automática
antes/depois nem autorização de correção nesta versão.

```sh
python -m visitor_forge_2d.operator_mask_inspection \
  --journal attempt.jsonl --artifacts before --request mask-request.json \
  --origin ORIGEM_AUTORIZADA --output mask-inspection
```

Usar token A7_PANEL_TOKEN no ambiente. Diretório novo, pai existente.
Até oito chamadas de render e duas de capabilities. Três testes
sintéticos adicionados (métricas, recibos e mudança de capabilities).
Checkout local testado e bloqueado por DNS; testes não executados.
Nenhum CI acionado, integração VPS não homologada, nenhum treino.
Dataset Forge, infraestrutura e treinadores preservados.

## Incremento V1.18 — autocrítica baseada em máscaras

O módulo V1.17 passa a oferecer --operation critique (inspect
continua padrão). Pedido A7_OPERATOR_MASK_CRITIQUE_REQUEST_V1:
schema, source_journal_sha256, threshold, moving_layer,
step_pixels (1..8), radius_steps (1..4) e criteria (1..12).
Cada critério a,b,metric,minimum,maximum usa intervalo [0,1]
e envolve a camada móvel. Métricas: iou, a_inside_b_fraction,
b_inside_a_fraction, adjacency_fraction (fração dos pixels de A
não sobrepostos com vizinho em B). Orientação do par consistente.
Intervalos explícitos: sobreposição excessiva pode ter máximo,
contenção ou encaixe amostrado pode ter mínimo. Não interpreta
intenção artística nem inventa objetivos.

Reusa inspeção V1.17, busca até 80 translações inteiras de máscara
em grade, com passo e raio declarados, máximo 0,25 do canvas,
sem recortar suporte alfa e com margem de um pixel. Não faz
render para cada tentativa, não altera âncoras ou aparência.
Ordena propostas pelo menor erro total e menor deslocamento,
exige redução de algum erro sem regressão em qualquer critério.
Sem solução na grade: no_improving_translation_found (não prova
impossibilidade geométrica global). Dentro dos intervalos:
already_within_criteria. Caso contrário salva proposal.json com
plano candidato, hash, previsão, deslocamento e inspeção original.
Previsão raster deslocada não é uma nova renderização.

Após revisão e execução explícita do plano candidato, --operation
evaluate --proposal-sha HASH --retry-journal retry.jsonl
--retry-artifacts after reconstrói proposta, exige hash original,
audita execução e reinspeciona máscaras reais da nova receita
no mesmo contrato de capabilities. Salva evaluation.json com
medidas anteriores/posteriores e status improved_without_regression
ou improvement_not_demonstrated. all_criteria_met é separado do
ganho parcial. Nenhum status autoriza implantação ou treino.
Verifica apenas métricas amostradas de ocupação, não tangência,
oclusão ou qualidade artística. Não usa alvo nem aprendizado novo.

Dois testes sintéticos adicionados (busca, retry, proteção de
critérios e rejeições). Não executados nesta sessão. Não altera
VPS, workflow, Dataset Forge ou treinadores. Homologação real
continua pendente.

## Incremento V1.19 — ciclo de refinamento limitado e auditável

--operation refine exige A7_OPERATOR_REFINEMENT_REQUEST_V1,
contendo schema, critique (pedido V1.18 completo congelado),
max_rounds (1..4) e max_tool_calls (1..256). O chamador fornece
--request-sha com digest canônico do pedido, autorização explícita
para executar o ciclo experimental. Não é autorização de promoção.

Cada rodada preserva o pedido, proposta, relatório e máscaras
originais antes de executar a nova receita. Usa attempt existente
(journal, receita, recibo e PNG) e evaluate_critique V1.18 para
verificar ganho sem regressão. Só seleciona o retry se o resultado
medido melhorar. Mantém todos os critérios, limiar alfa, camada
móvel e busca congelados; só atualiza o hash do journal de origem.
Não sobrescreve fontes nem descarta tentativas rejeitadas.
O orçamento inclui capabilities, autoria e renderização, inclusive
repetições de inspeção para reproduzir a proposta. Não altera
limites da VPS nem usa GPU.

```sh
python -m visitor_forge_2d.operator_mask_inspection \
  --operation refine --journal attempt.jsonl --artifacts before \
  --request refinement-request.json --request-sha HASH_CANONICO \
  --origin ORIGEM_AUTORIZADA --output refinement-run
```

Interrompe em criteria_met, no_improving_translation_found,
rejected_retry, repeated_plan ou round_limit_reached. Falha de
transporte, auditoria ou orçamento gera blocked com etapa e tipo
de erro e propaga a exceção; diretório parcial permanece para
diagnóstico. refinement.json referencia apenas o último candidato
verificado (null indica origem externa), hash e journal, rodadas
aceitas e histórico. Não há retomada automática nem garantia de
ótimo global. Uma nova execução exige diretório novo e pedido
explícito. Não mede qualidade artística, não treina, não publica
asset. Dois testes adicionados para ganho, persistência, orçamento
e binding, não executados nesta sessão. Integração real pendente.

## Incremento V1.20 — memória de experiências de refinamento

operator_refinement_memory.archive recebe diretório V1.19, candidato
original auditado, hash canônico do relatório final, grupo e origem
declarada. Reconstroi recibos do contrato de preview existente,
máscaras alfa a partir dos PNG RGBA isolados, ocupação, IoU e
demais métricas. Reutiliza as funções puras extraídas de critique e
evaluate_critique, sem nova implementação da busca. Verifica proposta,
retry, critérios congelados, sequência de rodadas e seleção final.
Não chama API nem reexecuta o renderer. Exige formato de recibo atual
e bytes alfa reproduzíveis; divergência bloqueia replay, não relaxa
validação. Não autentica renderer nem prova que o hash fornecido
foi congelado em data anterior por um terceiro.

A7_OPERATOR_REFINEMENT_MEMORY_V1 contém amostras de ganho medido,
rejeição medida, ausência de ação e diagnóstico técnico. Contexto
anterior, ação proposta e desfecho posterior permanecem separados.
Falhas de orçamento/transporte não são recompensa negativa.
Relatório bloqueado preserva prefixo verificável e diagnóstico;
rodada sem proposta completa não vira amostra. Grupo usa partição
estável V1.7; não é ainda um inventário multi-execução, nem prova
ausência de duplicatas entre grupos. Todo material fica em
quarentena, com origem declarada não autenticada. Nenhuma alteração
nos treinadores ou no corpus V1.7.

```sh
python -m visitor_forge_2d.operator_refinement_memory \
  --run refinement-run --source before --report-sha HASH_CANONICO \
  --group-id grupo-de-composicoes --source-kind live_claimed \
  --output refinement-memory.json
```

Dois testes de contrato adicionados: replay e adulteração de máscara,
bloqueio sem recompensa. Checkout local tentado e impedido por DNS;
não executados nesta sessão. Sem CI, treino, mudança de VPS ou Dataset
Forge. Próximo passo: índice multi-execução e recuperação de
experiências relacionadas, com controle de vazamento e comparação
contra baseline.

## Próximos incrementos

- Homologar com painel real e comparar receita/PNG com chamada direta.
- Reutilizar o planejador atual onde o contrato for compatível, sem
  converter atributos de relevo em geometria arbitrária.
- Vincular preparação e estados intermediários auditados; registrar critérios congelados e revisão comparativa independente; revisar o inventário em lote real, com critérios pré-declarados e aprovação independente antes de liberar corpus.
- Homologar piloto de decisão com experiências reais revisadas; avaliar teste retido e comparar propostas executadas contra regras. Depois ampliar para seleção de ferramentas.
- Integrar modelos existentes via adaptadores com identidade de checkpoint.

Testes usam transporte e PNG sintéticos, não pesos reais. Não declaram
qualidade artística, integração real nem homologação VPS.

## Studio 2D e encaixes editáveis

O comando `check-graphics --request montagem.json` verifica o envelope local
e devolve o hash canônico do pedido. O Dataset valida os caminhos e as pinturas.
Para executar, use `execute-graphics` com `--request`, `--request-sha`,
`--origin` e `--output` em diretório novo. A autenticação segue o mesmo
contrato de `execute`. Os comandos aceitam `A7_GRAPHICS_SCENE_V1` e
`A7_GRAPHICS_ATTACHMENT_V1` sem converter a cena em primitivas Foundation.
O encaixe exige que o painel anuncie `editableAttachment`.

O diretório contém o pedido original em `request.json`, a cena resultante em
`recipe.json`, o recibo em `receipt.json` e a prévia em `candidate.png`.
Para trocar a pose, parta do pedido original. A operação não alimenta
o corpus de decisões. A revisão da arte permanece manual.

A campanha de 40 pares é de regressão e integração. As categorias antecipam
a resposta da regra fixa. A avaliação indica `insufficient_headroom_vs_*`
quando o ganho exigido supera a margem possível sobre um comparador.
Preserve os limiares e use casos independentes para avaliar generalização.
