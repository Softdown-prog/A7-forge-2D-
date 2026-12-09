# V3.6 — homologação privada da composição 2D

Não é uma nova rede neural. É um executor de comparação experimental
da V3.5, com casos inéditos por família, resultados por tentativa,
tempo e pico de RSS por processo em Linux/macOS.

## Preparação pelo DOT
Congelar o commit do A7 e os corpora revisados antes de testar.
Escolher primeiro validation; reservar test sem ajustar parâmetros.
Para cada caso: manifesto V2.9, corpus S2, job V3.5, máscara global
PNG L revisada externamente, soquetes/visibilidade quando exigidos,
e corpora opcionais V3.3/V3.4. Todos os alvos semânticos devem estar
na família e split declarados; componentes de catálogo permanecem
no treino. Não gerar a máscara de teste a partir do candidato A7.
Agrupar variantes próximas manualmente. Hashes vinculam artefatos,
não comprovam independência real nem autoria da revisão.

Exemplo de manifesto de lote (substituir hashes e caminhos):
```json
{"contract":"A7_COMPOSITION_BENCHMARK_V1","projectId":"terrania",
 "split":"validation","semanticCorpusSha256":"HASH_S2","timeoutSeconds":60,
 "cases":[{"id":"case-01","family":"heldout-chest","job":"job.json",
 "jobSha256":"HASH_JOB_CANONICO","manifest":"composition.json",
 "corpus":"parts.json","constraints":"sockets.json","materials":null,
 "corrections":null,"target":"mask.png"}]}
```
Hashes JSON canônicos: visitor_forge_2d.semantic_knowledge.digest.
SHA-256 bruto para PNG. Caminhos relativos ao manifesto do lote,
componentes relativos ao manifesto V2.9. Mesmo corpus S2, hashes dos
corpora aprendidos e orçamento V3.5 entre casos. 1..8 casos;
5..90 segundos por modo, sequencial. Testar primeiro 1 caso e depois
ampliar para ao menos 3 famílias diferentes. Sem rede, Drive, R2,
PostgreSQL ou promoção; manter fontes, máscaras e artefatos privados.

```sh
python -m visitor_forge_2d.composition_benchmark run benchmark-input.json --output benchmark-out
```
Executa dois subprocessos por caso. Modo without_global_target
não recebe máscara global nem memória de correções (mas recebe
descritores semânticos de partes do alvo, layout e restrições).
Avalia a imagem emitida somente depois da geração. Modo
with_global_target usa o job completo, podendo ajustar à máscara.
Não confundir o primeiro com geração sem referência nem o segundo
com generalização cega. Ambos usam o mesmo limite máximo do job;
as renderizações efetivas podem diferir. Não mede fidelidade de cor.
Pré-validação rejeita vazamento de família/fonte de alvo nos corpora
de treino de materiais/correções e alvos S2 fora do split declarado.
A validação de componentes e hashes continua na V3.5.

## Evidência
benchmark.json resume cobertura, taxa de gate (IoU/F1 >= .90,
diferença de regiões fechadas zero e restrições declaradas), macro
por família, médias somente entre candidatos emitidos, ganho IoU
pareado somente quando ambos emitem candidato, erros e timeouts no
denominador. Não mascarar bloqueios. Cada subprocesso exporta
relatório V3.5 e imagens/receitas, medição de pico de RSS do próprio
processo (MiB, Linux/macOS; indisponível em outras plataformas).
Tempo de parede do supervisor inclui inicialização do subprocesso.
Timeout não fornece pico de RSS confiável. Diretório incompleto
de erro/timeout não é resultado válido. Sem limitação de memória
interna: usar container isolado com limites autorizados e espaço
suficiente; nenhuma alteração de infraestrutura. O lote é sequencial
e não possui retomada automática. Saída exclusiva evita sobrescrita.
Código de saída 1 se houve erro/timeout, 2 em entrada inválida.

Relatar também revisão visual humana de cada candidato (aceite,
rejeição e defeitos) separadamente dos gates. Não publicar imagens
privadas no GitHub. Este piloto prepara o teste real; CI sintético
não prova desempenho no acervo. Próximo passo é executar o lote
com o DOT e trazer benchmark.json e as decisões de revisão.

Diagnóstico de lacunas: [recuperação isolada V3.7](A7_COMPONENT_RECOVERY.md).
