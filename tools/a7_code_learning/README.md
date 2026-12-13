# A7 Code Learning

Pacote independente do motor visual. Na raiz do checkout Linux use Python
3.11+, NumPy (ensaio em 2.3.5), Node 24 e TypeScript 5.8.3 instalado em
diretório de ferramentas confiável no NODE_PATH. Não use o node_modules
do projeto analisado. Execute com uma pasta privada nova por campanha.

```sh
python3 -B -m tools.a7_code_learning capabilities
python3 -B -m tools.a7_code_learning pilot "$RUN"
python3 -B -m tools.a7_code_learning catalog "$RUN/classification/python/continuous"
python3 -B -m unittest discover -s tools/a7_code_learning/tests
```

O piloto usa fontes sintéticas originais em pilot.py, dedicadas sob CC0-1.0
apenas para essas fixtures. Não constituem um dataset externo. Cada linguagem
tem três famílias, com duas variantes cada. O defeito sintético acrescenta um
parêntese solto. As etiquetas vêm do construtor, sem declaração de compilação.
A função pilot exige duas épocas contínuas idênticas a uma mais outra retomada
em parâmetros, momento, estado pseudoaleatório e histórico. A avaliação de
patch mede reprodução exata do arquivo por decodificação livre.

## Ingestão e campanhas

A7_CODE_SAMPLE_V1 segue [EVOLUTION](../a7_operator_engine/EVOLUTION.md).
Veja sample em pilot.py para uma linha JSONL completa. Use artifact e seal de
corpus.py também para projetos com múltiplos caminhos, bibliotecas, diagnósticos,
testes e pares antes/depois. Informe apenas entradas públicas em inputs.
Os papéis de targets possíveis são classification, tool, diagnosis, code e patch.
O campo category indica a classe de material. A revisão de privacidade e a
aprovação são declarações externas obrigatórias. A lista de licenças aprovada
é um objeto de identificador SPDX para lista de referências revisadas.
O detector de segredos é parcial. Forneça somente fontes previamente revisadas.

A partição é atribuída pelo curador. O índice temporário SQLite rejeita
famílias, origens e grupos cruzados, igualdade por bytes e Jaccard de pelo
menos 0,8 sobre sequências de cinco tokens normalizados. A heurística pode
rejeitar idiomas semelhantes ou deixar passar reescritas. Identifique forks
na origem. Congele o manifesto antes do treino. Retomada verifica todo o corpus.

```sh
python3 -B -m tools.a7_code_learning manifest samples.jsonl --licenses reviewed.json
python3 -B -m tools.a7_code_learning train "$RUN" samples.jsonl --licenses reviewed.json --config config.json --epochs 1
python3 -B -m tools.a7_code_learning train "$RUN" samples.jsonl --licenses reviewed.json --config config.json --epochs 1 --resume "$FILE" --pin "$SHA"
python3 -B -m tools.a7_code_learning evaluate samples.jsonl "$FILE" "$SHA" --licenses reviewed.json
python3 -B -m tools.a7_code_learning history "$FILE" "$SHA"
python3 -B -m tools.a7_code_learning predict "$FILE" "$SHA" python sample.py
```

campaign.config produz a configuração de A7_OPERATOR_CAMPAIGN_V1 com revisão,
linguagens, tarefa e hiperparâmetros. Os artefatos contêm configuração, manifesto,
parâmetros e histórico. Guarde o digest retornado em armazenamento confiável.
Checkpoint por época, sem pickle, publicado sem sobrescrita. O catálogo e
compare comparam validação. Uma queda de acurácia com queda da loss sinaliza
possível sobreajuste. Teste reservado somente para avaliação final.
export separa inferência do otimizador. Nenhuma promoção automática.

network.py treina uma camada oculta tanh com softmax e SGD com momento.
Entradas incluem tokens, pares e estruturas específicas. Python usa tokenize
e AST. TypeScript usa a API do compilador em memória sem resolução externa.
Os demais perfis usam tokens e palavras reservadas. Geração condicional
caractere a caractere usa prefixo anterior e posição. Não há acesso ao alvo na
inferência. A saída pode ser inválida. O limiar de confiança não é calibrado.
O backend padrão é NumPy CPU. CuPy opcional exige instalação separada e
hardware compatível. GPU e CPU sem AVX não foram validadas. A leitura é
incremental por registro, com embaralhamento local de quatro lotes. Vocabulário,
parâmetros e cada exemplo devem caber em memória. O custo do JSON cresce com
o modelo. Métricas de processo não incluem filhos e não medem uso de GPU.

## Avaliação isolada

O administrador seleciona explicitamente o cliente Docker local, ID imutável
de imagem sem volumes, política de recursos e conjunto de capacidades em
validation.Validator. Cada permissão tem forma linguagem.compile,
linguagem.project ou linguagem.behavior. O domínio project permite apenas TS
com alvo ES2020 ou ES2022, arquivos explícitos, strict e noEmit. Outros
tsconfig, instalação e resolução de pacotes externos não são admitidos.
As ferramentas extras exigem imagens que contenham os binários indicados
em validation.py. O registro nunca concede execução. Somente o supervisor
do operador mantém um histórico durável. O validador de laboratório é
síncrono, com uma cópia privada descartável somente leitura por verificação.
Após queda abrupta inspecione contêineres a7-eval antes de repetir.

O benchmark A7_OPERATOR_BENCHMARK_V1 exige Python 3 em /usr/local/bin/python3,
Node e tsc em /usr/local/bin e typescript.js em /usr/local/typescript/lib.
Use somente com as fontes sintéticas fixas. Os testes são anexados às funções
da fixture dentro do sandbox. Não são um oráculo seguro contra código
adversarial capaz de encerrar o próprio processo.

```sh
python3 -B -m tools.a7_code_learning.benchmark "$RUN" --image "$IMAGE_ID" --docker "$DOCKER_CLIENT" --revision "$(git rev-parse HEAD)"
```

Seis exemplos de treino, dois de validação e seis retidos. A regra lê o
diagnóstico do compilador e o resultado comportamental. A recuperação compara
multiconjuntos de tokens de experiências sintéticas rotuladas de treino.
O modelo usa fonte e linguagem. O acesso desigual a observações faz desta
uma comparação dos fluxos de trabalho. Nenhuma conclusão causal sobre a
arquitetura. Todos os braços usam o mesmo gerador de hipóteses determinístico
e as mesmas verificações independentes por conteúdo, com cache por caso.
O tempo de decisão exclui os testes. A RAM e CPU relatadas são do processo
Python coordenador. needs_review conta falhas sem solução única.

[alternatives.py](../a7_operator_engine/alternatives.py) trabalha em memória.
O chamador fornece arquivos editáveis, localização e nomes candidatos
confiáveis. Substituições léxicas podem atingir comentários e homônimos.
Revisar sempre. Nada é escrito ou autorizado automaticamente. Não resolve
dependências ausentes por instalação. A avaliação de comportamento cobre
uma unidade Python ou TypeScript por chamada.

O comando compiler_gate verifica as seis variantes de cada linguagem
escolhida em Docker. Cada caso deve coincidir com o rótulo sintético. Sempre
confira também os positivos e a disponibilidade das ferramentas antes de
interpretar um código de saída diferente de zero.

```sh
python3 -B -m tools.a7_code_learning.compiler_gate --docker "$DOCKER_CLIENT" --image "$IMAGE_ID" python typescript
```

## Memória e autoridade

experience.Index recebe um banco SQLite privado e confiável do administrador.
record reabre os pares autorizados de repair_recall e exige análise aprovada
sem veto. Não salva grants ou textos. search recebe mapa explícito de hashes
para fontes e chaves externas de revisores. Revalida os pares e filtra por
linguagem, código, regra e estrutura. Deduplica por semelhança sem apagar
históricos e mantém resultados negativos separados.

sign cria uma declaração HMAC-SHA256 numerada por experiência com chave
individual de pelo menos 32 bytes, guardada fora do banco e do modelo.
review aceita a próxima versão autenticada. analysis libera consulta.
export exige também o hash do registro integral, origem auditada e política
de licença e privacidade do corpus. Só improved_checks permite um alvo
patch. A classificação de resultados negativos é permitida separadamente.
revoked, quarantine ou remoção da chave bloqueiam usos novos. Não há
remoção retroativa de amostras ou pesos. Descarte ou revise manifestos
anteriores quando revogar. O administrador deve proteger o banco de
restauração indevida de versões antigas. Ver tests/test_experience.py.

## Origem TypeScript investigada

Uma [árvore de testes](https://github.com/microsoft/TypeScript/tree/v5.8.3/tests/cases)
na revisão 68cead182cc24afdc3f1ce7c8ff5853aba14b65a tem 19.358 arquivos,
18.649 com sufixo .ts, conforme metadados recursivos completos da árvore
efa6361c66ece25de3ba71eca8c576dfdb0b6630. O repositório indica
[Apache-2.0](https://github.com/microsoft/TypeScript/blob/v5.8.3/LICENSE.txt).
Arquivos de teste não equivalem automaticamente a amostras licenciadas
para uma campanha. O suposto conjunto de 40 mil exemplos continua
sem identificação confirmada. Nenhuma fonte desse projeto foi ingerida.

## Consulta do operador

advice.suggest exige digest fornecido por autoridade externa e devolve
A7_OPERATOR_ADVICE_V1. Sugestões de ferramenta precisam coincidir com a
linguagem e com a lista autorizada. Chaves de revisão e ferramentas de
execução ficam fora da inferência. O motor continua exigindo o próprio grant.
advice.python_findings usa AST, tabela de símbolos e compile sem executar
código. Indica possíveis nomes globais desconhecidos, chamadas diretas
incompatíveis, literais em conflito com anotações e imports fora da lista
informada. Resolução dinâmica, herança e sombreamento exigem validação.

[Resultados reproduzíveis](RESULTS.md) incluem limitações e casos negativos.
