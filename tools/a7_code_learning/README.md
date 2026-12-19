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

## Code Dataset Forge — primeiro produtor procedural (13/12/2026)

Por decisão do proprietário, o produtor fica neste repositório e domínio,
sem alterar o Dataset Forge visual. [dataset_forge.py](dataset_forge.py)
gera programas sintéticos originais em Python e TypeScript, com três
famílias estruturais por linguagem: função afim (train), condição de piso
(validation) e soma por laço (test). Cada instância produz código correto,
erro de sintaxe e erro lógico, com alvo de reparo separado da entrada.
O oráculo deriva da fórmula matemática da família, não do candidato.
A ferramenta exige aprovação administrativa de licença e privacidade
do lote, usa Validator já existente e rejeita verificações inconclusivas,
diagnósticos de sintaxe inesperados ou resultados funcionais incompatíveis.
Não consome código externo. Não atribui uma licença automaticamente.

Crie um JSON privado de aprovação com exatamente reviewer (identificador
administrativo), license (SPDX revisado) e license_evidence (referência
real da autorização). Só fornecer após revisão explícita dos exemplos
sintéticos e de sua licença. O administrador seleciona uma imagem
imutável confiável contendo Python/Node/TS e os orçamentos do laboratório.
Exemplo de comando (valores de recursos são apenas para o piloto):

~~~sh
python3 -B -m tools.a7_code_learning.dataset_forge "$NEW_BATCH" \
  --variants 1 --revision "$(git rev-parse HEAD)" \
  --approval "$APPROVAL_JSON" --image "$IMAGE_ID" --docker "$DOCKER_CLIENT" \
  --memory-mib 768 --cpus 1 --pids 64 --tmpfs-mib 32 --timeout 60
~~~

Cada variante produz 18 registros no total, 9 por linguagem, com
6 em cada partição. Exporta samples.jsonl no contrato A7_CODE_SAMPLE_V1,
evidence.jsonl com oráculos e recibos, e manifest.json (envelope canônico
de campaign.save) somente após conclusão, com hashes, contagens e
licenças. O Corpus real valida cada linha e rejeita vazamentos entre
partições conforme sua heurística existente. A ingestão usa SQLite
temporário; não carrega o lote inteiro em RAM. A entrada não contém
oráculos ou patches de referência. Não consumir diretório sem manifesto
completo; guardar seu hash em armazenamento confiável, verificar hashes
dos dois JSONL e usar somente samples.jsonl na interface train, com as
licenças revisadas. Nunca entregar evidence.jsonl ao modelo. Não iniciar
treinamento nem promover pesos no produtor.

A versão inicial é um piloto, não um corpus diversificado. As variantes
mudam parâmetros, não famílias. Há apenas três formas por linguagem,
uma por partição (não 80/10/10). As famílias têm IDs estáveis, e variantes
não podem cruzar partições. Não aumentar quantidade para simular
generalização. Ainda faltam famílias independentes, mais diagnósticos,
deduplicação semântica, geração de projetos, importação externa,
retomada de produção e expansão às outras dez linguagens. Uma execução
interrompida deve ser considerada incompleta; não reabrir nem sobrescrever
o diretório de saída. O laboratório Docker mantém as limitações de
reconciliação e segurança descritas acima.

### Teste de CPU e primeira evidência

Teste independente: Linux x86_64, Python 3.13.5, NumPy 2.3.5,
OpenBLAS 0.3.30, Node 22.16.0 e TypeScript 5.8.3. Clone direto bloqueado
por DNS; network.py, languages.py, structure.cjs e corpus.py recuperados
com hashes Git idênticos aos da main 079fc63. Auxiliares canônicos de
workspace/protocol e campaign.save reproduzidos no harness parcial.

- 4/4 testes de produção (22,202 s). Um lote de 18 registros aprovado
  pelo Corpus real, usando compiladores Python/TS e Node reais no
  host exclusivamente para templates sintéticos confiáveis. Adaptador
  de teste local não é evidência de isolamento ou recibo Docker.
- 1/1 teste do backend neural real em CPU (1,077 s de teste; processo
  1,90 s, RSS máximo 98.572 KiB). 20 passos no fluxo contínuo e
  10 passos equivalentes após restauração de estado, pesos alterados
  e estado final idêntico; inferência em Python e TS. Não mede
  qualidade da predição ou retomada por arquivo de campanha.
- Mesmo teste com NPY_DISABLE_CPU_FEATURES configurado para AVX/F16C/
  FMA3/AVX2/AVX512 e OPENBLAS_CORETYPE=NEHALEM, uma thread BLAS:
  1/1 aprovado (0,803 s; processo 1,45 s, RSS 98.832 KiB).
  np.show_runtime confirmou SSE até SSE4.2 na lista encontrada,
  AVX/AVX2/AVX512 ausentes dessa lista e OpenBLAS Nehalem.

Para repetir com NODE_PATH apontando ao diretório TypeScript confiável:

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B -m unittest -v tools.a7_code_learning.tests.test_cpu_backend
NPY_DISABLE_CPU_FEATURES=AVX,F16C,FMA3,AVX2,AVX512F,AVX512CD,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL \
OPENBLAS_CORETYPE=NEHALEM OPENBLAS_NUM_THREADS=1 \
python3 -B -m unittest -v tools.a7_code_learning.tests.test_cpu_backend
python3 -B -m unittest -v tools.a7_code_learning.tests.test_dataset_forge
~~~

A segunda execução é uma restrição de despacho de bibliotecas, não
emulação integral de hardware sem AVX. Não confirma instruções de todos
os binários, instalação do NumPy/Node na VPS ou compatibilidade da
imagem oficial. CPU física sem AVX/AVX2, execução Docker do produtor,
suíte integral e treinamento de corpus aprovado continuam pendentes.
Nenhuma alteração da VPS, imagem oficial, modelos visuais, CI ou
pesos de produção. Nenhum dataset gerado foi publicado.

### Perfil expandido — famílias estruturais

O perfil original permanece padrão (`--profile pilot`), com os mesmos
IDs, programas, partições e formato do manifesto. Use `--profile expanded`
no comando de produção anterior para incluir
[dataset_families.py](dataset_families.py). O perfil ampliado inclui as
famílias originais e seis famílias novas por linguagem:

| Partição | Famílias |
| --- | --- |
| train | affine, accumulator (classe e estado), composition (composição de funções) |
| validation | floor, filter_count (coleções), mapping (dicionário/Record) |
| test | triangle, recursion (fatorial escalado), linear_search (busca e sentinela) |

São nove estruturas por linguagem, 18 grupos linguagem/família,
54 registros por variante (27 Python, 27 TypeScript, 18 em cada
partição). Cada instância mantém os três casos clean, syntax e logic.
Os resultados esperados derivam de especificações independentes,
com entradas vazias, fronteiras, negativos ou chaves ausentes conforme
a família. As mutações lógicas novas exigem substituição inequívoca.
O manifesto expandido contém o campo profile; o perfil pilot preserva
o manifesto anterior. A ampliação é opt-in para não modificar a
identidade e a quantidade esperada de campanhas existentes.

Validação independente em Linux x86_64 no harness parcial recuperado
da revisão anterior (Corpus e validador de contrato de amostras reais,
auxiliares workspace/protocol e campaign.save reproduzidos):
6/6 testes em 85,031 s (2 novos e 4 regressões), usando Python, tsc
e Node reais para templates sintéticos confiáveis. O lote expandido
de 54 registros e o original de 18 registros passaram na exportação
com hashes, grupos, resultados observados e manifesto conferidos.
Uma checagem estrutural exploratória com 108 registros e recibos
simulados passou pelo Corpus; ela não é prova de validação dos
compiladores para duas variantes. Não publicar lotes de teste como
corpus aprovado. As verificações locais não comprovam Docker real,
compatibilidade física da VPS, segurança contra código adversarial
ou generalização do modelo. Ainda faltam famílias adicionais,
projetos multifarquivo, retomada de produção, importadores e
homologação integrada. Sem alteração de modelos, pesos, VPS ou CI.

### Perfil advanced — herança, tipos e fluxo assíncrono

O perfil opt-in `--profile advanced` acrescenta seis novas estruturas
por linguagem, preservando integralmente a ordem, os IDs, os exemplos
e a distribuição dos perfis pilot e expanded:

| Partição | Famílias novas |
| --- | --- |
| train | inheritance, generic_box |
| validation | exception_fallback, record_shape |
| test | async_pipeline, type_narrowing |

As famílias em [dataset_advanced.py](dataset_advanced.py) exercitam
herança com sobrescrita e super, generics, exceções e fallback,
TypedDict/interface, async/await e estreitamento de tipos.
Python usa typing da biblioteca padrão; não é uma validação estática
dos tipos Python. TypeScript continua validado em modo strict.
Os oráculos incluem valores negativos, zero, divisão por zero,
registros, strings e operações assíncronas; não são inputs do modelo.
Cada família gera clean, syntax e logic. O perfil advanced prevê
90 registros por variante (45 Python, 45 TypeScript; 30 por partição).
Cada linguagem tem 15 famílias, ainda todas de arquivo único.
Nenhuma alteração do contrato A7_CODE_SAMPLE_V1, dos treinadores,
dos pesos ou das permissões. Não confundir 90 registros previstos
com 90 registros homologados.

Validação local independente em Linux x86_64, Python 3.13.5,
Node 22.16.0 e TypeScript 5.8.3: dois testes novos aprovados em
48,295 s, 60 verificações reais sobre as 12 instâncias novas
(36 registros potenciais), usando apenas templates sintéticos
originais. A bateria conferiu compilação e comportamento dos
originais, diagnóstico de sintaxe esperado, compilação dos
mutantes lógicos e falha de seus testes comportamentais.
O teste estrutural conferiu determinismo e separação por família
em três variantes. Os dois novos blobs conferem com os arquivos
locais testados. Clone direto bloqueado por DNS; o harness local
reproduziu a dataclass Program e o adaptador LocalFixture
(com SHA-256 equivalente), sem execução do Corpus ou do exportador.
O teste de integração de perfil/Corpus foi adicionado à suíte
com verificações simuladas, mas não executado neste ambiente.
Não há lote avançado aprovado para treinamento nem homologação
Docker/VPS. Reexecutar a integração e as regressões dos perfis
anteriores em checkout completo antes de produzir em escala.

### Perfil projects — primeiro produtor multifarquivo

`--profile projects --allow-project-behavior` seleciona um lote
independente de projetos Python/TypeScript com dois arquivos:
um ponto de entrada e um módulo local. Os perfis de arquivo único
continuam inalterados. O lote projects tem três famílias por linguagem
(invoice/train, eligibility/validation, series/test), seis instâncias
de projeto e 18 registros por variante. Categorias: clean, import,
logic. A mutação de import altera o ponto de entrada; a lógica altera
o módulo dependente. A avaliação executa o programa completo com
oráculos independentes. A compilação Python não resolve imports:
o erro ImportError é exigido na execução. Em TypeScript o diagnóstico
TS2305 é exigido na compilação. O alvo patch é a substituição de
um único arquivo com seu caminho no artefato de destino; os dois
arquivos são entradas. Os treinadores existentes agregam features
de múltiplos arquivos e geram texto, mas não aprendem ainda a localizar
o arquivo de reparo nem a produzir um patch estruturado multifarquivo.
O rótulo tool identifica a primeira ferramenta de compilação, não
o plano completo de verificação.

O validador recebe uma capacidade nova e separada
`python.project_behavior` / `typescript.project_behavior`.
A antiga autorização behavior não habilita imports de projetos.
O comando de projeto exige arquivos planos de extensão correta,
entrada explícita em primeiro lugar e nomes distintos. Python usa
runpy em modo isolado com diretório do projeto inserido no caminho
de módulos; TypeScript compila em modo strict/CommonJS para tmpfs
privado e carrega o JS do ponto de entrada. Não instala dependências,
não usa shell, não aceita tsconfig do projeto ou plugins. A execução
continua no laboratório Docker já existente (montagem somente leitura,
sem rede, limites selecionados pelo administrador). O teste é anexado
ao ponto de entrada, portanto não é um oráculo resistente a código
adversarial. Usar exclusivamente templates originais sintéticos
confiáveis neste piloto. Não ampliar a autorização para código externo.

Use o comando de produção anterior com `--profile projects
--allow-project-behavior` e uma aprovação administrativa válida.
O lote é independente: antes de combinar com qualquer outro perfil,
reingerir a união em Corpus e revisar famílias relacionadas, hashes
e similaridade. Não misturar automaticamente as partições. O produtor
continua sem retomada de lote interrompido.

Validação local independente: 3/3 testes em 45,005 s, Linux não-root,
Python 3.13.5, Node 22.16.0, tsc 5.8.3. Foram 33 verificações reais
(18 compilações e 15 comportamentais) para seis projetos/18 registros.
O Corpus original da main foi recuperado com blob SHA
78d9a4e8111750186a7ebc447970679c51fa0b8e; o módulo languages recebeu
somente a extensão do diagnóstico ImportError e seu hash foi
conferido. Auxiliares workspace/protocol reproduzidos em harness
parcial. Os três novos blobs correspondem aos testados. O transporte
local usa compiladores reais e adapta caminhos da instalação TS e
diretório de emissão para temporário; não comprova Docker real.
Testes adicionais de integração da autorização e exportação foram
escritos, mas ainda não executados. Clone direto bloqueado por DNS.
Não foi publicado dataset aprovado nem iniciado treinamento; VPS,
pesos, CI e modelos visuais permanecem intocados.

### Perfil chains — dependências encadeadas e reparos de dois arquivos

O novo perfil opt-in `--profile chains --allow-project-behavior`
seleciona projetos independentes de três módulos. O ponto de entrada
chama o intermediário, que importa o módulo final. O catálogo inicial
em [dataset_chains.py](dataset_chains.py) contém três famílias por
linguagem (charge/train, selection/validation, display/test). Cada
instância gera dois registros, clean e multi_logic, com 3 arquivos
de entrada. São 12 registros por variante (6 Python, 6 TS, quatro
por partição). Não alterar as partições ou misturar automaticamente
com outros perfis. Reingerir a união no Corpus antes de aprovar
um lote combinado.

Cada projeto tem dois defeitos lógicos introduzidos em arquivos
diferentes. São exigidas seis verificações: compilação e comportamento
do original, compilação e falha comportamental do mutante duplo,
e duas falhas comportamentais após reparar isoladamente cada arquivo.
Isso comprova que as duas substituições de referência são necessárias
dentro desse conjunto de testes, não que sejam as únicas soluções.
O relatório guarda hashes dos estados e um conjunto de duas
substituições A7_CODE_FORGE_MULTI_REPAIR_V1 em evidence.jsonl
(caminhos, hash anterior, texto e hash posterior). O conjunto não
autoriza aplicação em disco, nem representa um modelo treinado.
O oráculo e as respostas nunca são entradas do treinador. As linhas
A7_CODE_SAMPLE_V1 exportam somente alvos classification, diagnosis e
tool, pois o gerador neural atual não tem contrato de localização e
reparo multifarquivo; não codificar o bundle como um patch de arquivo
único. A capacidade de aprender essas substituições permanece pendente.
Preservada a autorização explícita project_behavior, sem novos
comandos de execução ou dependências externas.

Validação independente em Linux local não-root: 2/2 testes aprovados
em 42,455 s. Seis projetos, 36 verificações reais (12 compilações,
24 verificações comportamentais), 12/12 registros aceitos pelo
Corpus; os 12 estados parcialmente corrigidos falharam como previsto.
O harness reaproveitou corpus.py, dataset_projects.py, project_checks.py,
languages.py e test_dataset_projects.py com hashes idênticos aos
da main 125d69a; auxiliares workspace/protocol reproduzidos.
Os dois novos blobs do produtor e testes conferem com os testados.
Teste estrutural adicional de roteamento/exportação escrito, ainda
não executado em checkout integral. DNS do clone segue bloqueado.
Não é homologação Docker, VPS, segurança adversarial ou inteligência
neural. Não foram iniciados treinamentos, alterados pesos ou
publicados datasets aprovados.

### File Localizer — primeiro treinador neural de localização de reparos

[file_localizer.py](file_localizer.py) é um experimento separado dos
treinadores de geração. Consome um lote chains completo com manifesto
cujo hash foi aprovado independentemente pelo administrador. Reingere
o Corpus em SQLite temporário e confere hashes dos dois JSONL, partições,
revisão, evidências por amostra, substituições anteriores/posteriores,
falhas das duas correções parciais e correspondência do projeto reparado
com o original correto. O pin verifica integridade, não autentica
por si só a origem nem reexecuta os testes do lote. Só usar lotes
revisados e produzidos por validadores confiáveis.

As evidências servem exclusivamente para extrair rótulos clean/repair
por arquivo, nunca como features. Cada arquivo recebe 128 features
hash da própria fonte e 128 features do contexto restante. A arquitetura
é o Network existente com 256 entradas, 24 unidades Tanh e duas saídas
Softmax; SGD com momento, NumPy CPU. Não há feature explícita de
posição ou nome de arquivo (a extensão e os tokens estruturais do
código são utilizados). Não há análise de dependências resolvidas
pelo compilador nem geração de patch. O inferidor consultivo retorna
scores por arquivo, se abstém quando a confiança é insuficiente e
não autoriza execução/publicação. Scores não foram calibrados.

Treinamento sequencial em minibatches de oito exemplos por arquivo,
checkpoint imutável por época (schema A7_FILE_LOCALIZER_V1) com
pesos, otimizador, histórico e hashes de lote/configuração. Retomada
exige pin independente do checkpoint e configuração/lote idênticos.
Sem shuffle ou estado aleatório durante otimização; inicialização
por seed. Teste reservado não participa da otimização ou seleção.
A avaliação registra acerto exato do conjunto de arquivos por projeto,
acertos por arquivo, abstenções, verdadeiros/falsos positivos e falsos
negativos, comparando com duas regras simples: nenhum arquivo precisa
de reparo e todos os módulos não-entry precisam de reparo.

Comandos administrativos para lote privado validado:

~~~sh
python3 -B -m tools.a7_code_learning.file_localizer train "$BATCH" "$BATCH_PIN" "$CHECKPOINT_DIR" --epochs 4
python3 -B -m tools.a7_code_learning.file_localizer evaluate "$BATCH" "$BATCH_PIN" "$CHECKPOINT" "$CHECKPOINT_PIN"
~~~

Para retomar use train com --resume "$CHECKPOINT" --resume-pin
"$CHECKPOINT_PIN" e a quantidade adicional de épocas. API restore
e suggest disponível para consulta de uma lista explícita de arquivos
em memória. Nenhuma integração automática ao Operator ou promoção
de pesos. Não reutilizar a interface genérica campaign.predict para
este modelo.

**Evidência experimental negativa (13/12/2026):** suíte local 3/3
em 44,038 s, Linux não-root, Python 3.13.5, NumPy 2.3.5, Node
22.16.0 e TypeScript 5.8.3, BLAS uma thread. Regerados seis projetos
com 36 verificações reais no adaptador de teste local. Lote de 12
registros sintéticos, quatro projetos/12 arquivos por partição.
Treinamento contínuo de quatro épocas (8 passos), e execução
separada 2+2 épocas com pesos, otimizador e histórico idênticos.
Pesos mudaram nos dois trechos. No conjunto de teste: 2/4 acertos
exatos de projeto, 8/12 arquivos corretos, zero abstenções,
zero verdadeiros positivos, zero falsos positivos, quatro falsos
negativos. Ambas as regras simples obtiveram 2/4 acertos exatos.
O modelo classificou todos os arquivos como clean; não aprendeu
a identificar defeitos inéditos. A acurácia de 66,7% por arquivo
é a da classe majoritária, não evidência de capacidade de reparo.
Não ajustar hiperparâmetros em função desse teste reservado.
A próxima ampliação precisa de famílias independentes, mutações
em posições diversas, projetos parcialmente defeituosos e análise
de relações/diagnósticos. Também falta o treinador de substituições
coordenadas.

Clone direto indisponível por DNS; harness parcial usou os blobs
reais de network.py, structure.cjs, corpus.py, languages.py,
dataset_chains.py, dataset_projects.py, project_checks.py e
test_dataset_projects.py, conferidos por Git SHA. Helpers de
workspace/protocol reproduzidos, save/load do campaign reproduzidos
com o mesmo código. Novos arquivos correspondem aos blobs testados.
Não é execução da suíte completa, imagem Docker oficial ou hardware
da VPS. Não foi publicada campanha, corpus ou peso aprovado.


### Perfil javascript — gerador sintético isolado (sem treino)

O novo perfil opt-in `--profile javascript` usa Node.js para validação
de sintaxe (`node --check`) e para testes de comportamento de fontes
originais e mutantes sintéticos em Docker isolado, sem rede. O validador
recebe somente `javascript.compile` e `javascript.behavior`;
`javascript.project_behavior` não é concedido. Este perfil não modifica
o conjunto Python/TypeScript `advanced` nem seus números/hashes.

Seis famílias, com a família inteira numa única partição:
`train`: affine, accumulator; `validation`: clamp_low, mapping;
`test`: recursion, linear_search. Cada instância gera um registro
`clean`, `syntax` e `logic`: **18 registros por variante**,
seis por partição, e **30 verificações independentes por variante**.
Os oráculos executáveis ficam apenas em evidência e não entram
nas entradas do modelo. Falha inconclusiva impede o manifesto final;
hashes, revisão, aprovação e licença seguem o contrato do Corpus.

Requer a imagem privada de validação previamente revisada por digest
com Node.js no caminho `/usr/local/bin/node`. O diretório de saída
deve ser novo e privado. Usar os mesmos parâmetros de isolamento
da CLI documentada para `dataset_forge`, trocando somente
`--profile javascript` (não usar `--allow-project-behavior`).
Não misturar automaticamente lotes JavaScript e Advanced 112: uma
união exige reingestão em Corpus e verificação independente
de similaridade e partições.

O workflow `A7 JavaScript dataset smoke (no training)` exercita
os templates com Node.js real em runner hospedado GitHub, **não**
comprova homologação Docker na VPS. Não inicia treino, não promove
pesos e não publica dataset de produção.


### Perfil C17 — gerador sintético separado (sem treinamento)

`--profile c` produz seis famílias originais em C17 com partições fixas
por família: `train` (affine, accumulator), `validation` (clamp_low,
mapping) e `test` (recursion, linear_search). Cada variante gera 18
registros (6 por partição): `clean`, `syntax` e `logic`, e exige 30
verificações por variante, incluindo compilação GCC e execução dos
oráculos independentes. Os testes são evidência, nunca dados de entrada.

A capacidade `c.behavior` compila um programa C17 sintético confiável
com GCC e executa o binário em `/tmp` dentro do mesmo Docker isolado.
Permanece sujeito a bloqueio por imagem não revisada, limites de CPU,
memória, tempo e pids; sem rede e sem bind gravável do host. Não se
aplica a fontes externas ou não confiáveis. É um perfil opt-in, não
altera os lotes JavaScript, Python, TypeScript ou Advanced 112.

O workflow `A7 C17 dataset smoke (no training)` verifica com GCC real
em runner hospedado GitHub. Esta validação não substitui homologação
Docker na VPS. Exportação exige aprovação, imagem por digest e
diretório privado novo; erros inconclusivos impedem manifesto final.
Não ativa treino, não promove pesos nem publica lotes de produção.

## Gerador C++17

Use `--profile cpp` com os mesmos parâmetros de isolamento e aprovação do
perfil C e uma imagem com G++ e a biblioteca padrão C++17. Cada variante
produz 18 registros. Templates e vetores ficam em treino, classes e filtros
em validação, opcionais e pares em teste. As variantes alteram constantes
dentro das seis famílias. Com 560 variantes são 10.080 registros.

O perfil solicita `cpp.compile` e `cpp.behavior`. A versão correta precisa
compilar e passar nos testes. A mutação sintática precisa gerar diagnóstico
e a lógica deve compilar e retornar 42 no teste. A geração não inicia treino.
Para testar localmente com os exemplos internos, execute
`python -m unittest tools.a7_code_learning.tests.test_dataset_cpp`.

## Rust, Go e Java

Use um perfil por lote com `--profile rust`, `--profile go` ou
`--profile java`. Os parâmetros de aprovação, revisão e isolamento seguem
o perfil C++. A imagem precisa de rustc e linker, Go com biblioteca padrão
ou JDK com javac e java, respectivamente. O build Go usa cache temporário
e não baixa módulos. Reserve tempo e tmpfs para recompilar com cache frio.

As três linguagens compartilham os mesmos cálculos de referência em Python.
Treino cobre escala e soma, validação cobre limiar e contagem, teste cobre
consulta e diferença. Cada família gera código correto, erro sintático e
erro lógico. O validador exige código de saída 42 para divergência lógica.
Em Go o comando traduz a saída explícita do teste em código de saída.

Cada variante rende 18 registros por linguagem. Com 560 variantes são
10.080 registros por perfil, com variações numéricas em seis estruturas.
Os testes locais usam apenas os exemplos internos e não homologam Docker.
Execute `python -m unittest -v tools.a7_code_learning.tests.test_dataset_multilang`
e confira se algum compilador foi omitido por indisponibilidade.

## C#, PHP, Ruby e SQL

Use um perfil por diretório com os parâmetros de aprovação e isolamento
do gerador multilíngue. As imagens precisam dos seguintes executáveis.

- `--profile csharp` usa mcs e mono.
- `--profile php` usa PHP CLI 8 com configuração desativada.
- `--profile ruby` usa Ruby 3 sem gems.
- `--profile sql` usa Python 3 com sqlite3, EXPLAIN e um banco em memória
  em modo de consulta. A última linha do teste contém os resultados esperados
  em JSON. O validador compara todas as linhas em ordem, inclusive em casos
  com entrada vazia. O dialeto é SQLite.

Os quatro perfis seguem as partições de Rust, Go e Java. Cada variante gera
18 registros por linguagem, distribuídos entre seis famílias. As variantes
mudam constantes e não representam novas estruturas independentes.
Para executar os testes locais, use
`python -m unittest -v tools.a7_code_learning.tests.test_dataset_multilang`.
Verifique se houve testes omitidos por falta de ferramentas.

## Pascal e Object Pascal

O perfil `--profile pascal` gera programas independentes `.pas` nos modos
FPC e ObjFPC. A imagem aprovada para o validador deve incluir
`/usr/bin/fpc`, as unidades RTL e as ferramentas de ligação. A compilação
escreve apenas em /tmp no sandbox existente, sem executar a versão usada no
teste de sintaxe. A verificação de comportamento insere as instruções do
oráculo no bloco principal vazio, recompila e executa dentro do mesmo
container. Código de saída 42 indica uma divergência observada; falhas de
compilação, timeout ou falhas de infraestrutura não servem como evidência
de erro lógico. Os oráculos são armazenados separadamente das entradas.

| Partição | Famílias |
| --- | --- |
| Treino | Função aritmética e procedimento com parâmetro por referência |
| Validação | Array aberto e record |
| Teste | Classe com construtor e liberação de recursos, seleção case |

Cada variante produz 18 registros (6 famílias × 3 categorias). Com
`--variants 560` são 10.080 registros, 3.360 por partição. São variações
numéricas de seis estruturas, e não 10.080 algoritmos diferentes.
A exportação mantém os requisitos existentes: revisão/licença autorizadas,
evidências reais, deduplicação, hashes e manifesto somente ao concluir.
O perfil habilita exclusivamente pascal.compile e pascal.behavior para
aquela exportação. O cadastro no corpus e nos treinadores é compatível
com a seleção de `pascal` em uma campanha futura.

Use os mesmos parâmetros de aprovação, imagem, revisão, CPU, memória,
PIDs, tmpfs e timeout dos demais perfis. Por exemplo, acrescente
`--profile pascal --variants 560` ao comando de exportação.
Para testes locais com ferramentas instaladas:

```sh
python -m unittest -v tools.a7_code_learning.tests.test_dataset_pascal
```

O teste local usa Free Pascal e os exemplos internos; não substitui a
homologação da imagem Docker nem a geração validada do lote completo.
Confira se os testes reais de compilador não foram omitidos.

### Especializações futuras: Pascal Script e Inno Setup

Pascal Script e scripts completos de Inno Setup (.iss) terão perfis
independentes. O corpus poderá incluir seções Setup, Files, Registry e
Code, eventos do instalador e testes de instalação/desinstalação. A
compatibilidade do Free Pascal com Object Pascal não valida as APIs e
diretivas específicas do Inno Setup. A homologação futura deverá usar o
compilador oficial do Inno Setup e um ambiente Windows descartável,
sem executar instaladores no host compartilhado da VPS. Nenhum
instalador ou treinamento é iniciado por este gerador.


## Bash e PowerShell — geradores de automação

Os perfis `--profile bash` e `--profile powershell` são separados dos 13 perfis anteriores. Cada um inclui seis famílias: escala e soma (treino), limiar e contagem (validação), consulta e diferença (teste). Cada variante gera 18 registros: fonte correta, erro sintático e erro lógico. Com 560 variantes, cada perfil prevê 10.080 registros, mas apenas seis famílias estruturais. Os oráculos não entram nas entradas do modelo.

O Bash utiliza `bash --noprofile --norc -n` para validação de sintaxe. O PowerShell utiliza `pwsh` e a API `System.Management.Automation.Language.Parser.ParseFile` para análise sem execução; a prova de comportamento usa `pwsh -NoProfile -File`. Em produção, o Validator continua impondo imagem Docker aprovada por digest, sem rede, com limites de recursos, tempo e capacidades explícitas `bash.compile`, `bash.behavior`, `powershell.compile` e `powershell.behavior`. Executar somente templates sintéticos revisados, nunca scripts arbitrários de terceiros. Erro lógico precisa retornar 42; falhas de compilação, infraestrutura ou timeout não são consideradas prova comportamental.

Testes locais: `python -m unittest -v tools.a7_code_learning.tests.test_dataset_shell`. Se `pwsh` não estiver disponível, os testes reais de PowerShell são omitidos: isso **não** constitui homologação. Ainda faltam testes Docker na VPS, ampliação semântica e aprovação de lotes de produção. Lua, HTML, CSS, Swift e Assembly exigem perfis e validadores próprios. Este commit não inicia treinamento nem o desenvolvimento do motor Transformer.


## Lua 5.4 — scripts e extensão de jogos

Perfil `--profile lua`, independente dos 15 anteriores. Usa sintaxe Lua 5.4,
sem dependências externas, com seis famílias originais e separadas por
estrutura:

| Split | Famílias |
|---|---|
| train | closure com variável capturada; sequência com ipairs |
| validation | substring (índices de bytes ASCII); consulta de tabela com fallback |
| test | metatable com __index; laço numérico |

Cada variante produz seis programas, cada um com fonte correta, mutação
sintática e mutação lógica: 560 variantes planejam **10.080 registros**,
3.360 por split. São variações parametrizadas de seis famílias, não
10 mil algoritmos distintos. O limite do gerador é de 100.000 variantes.

O Validator requer uma imagem aprovada por digest contendo
`/usr/bin/luac5.4` e `/usr/bin/lua5.4`. A etapa sintática usa
`luac5.4 -p` (sem executar), a comportamental usa `lua5.4 -E`
(ignora configuração de ambiente Lua). O oráculo é construído separadamente,
exercita valores de fronteira e exige saída 42 para uma divergência
lógica; erro de execução comum, timeout, falha de infraestrutura ou
diagnóstico inesperado não aprovam uma mutação. Continuam vigentes
o isolamento Docker, limites de recursos e capacidades explícitas
`lua.compile` e `lua.behavior`.

Para criar um lote privado, use o comando Dataset Forge descrito nesta
documentação, com `--profile lua --variants 560`, imagem Lua 5.4 aprovada,
revisão fixa e arquivo de aprovação. Os oráculos e recibos ficam em
`evidence.jsonl`, não na entrada do modelo. A publicação do manifesto
depende das verificações e da deduplicação existentes.

Teste local: `python -m unittest -v tools.a7_code_learning.tests.test_dataset_lua`.
Os testes que usam as ferramentas reais requerem Lua 5.4 e luac 5.4;
skip não conta como validação. A homologação da imagem Docker e a geração
integral dos 10.080 registros permanecem etapas separadas. LuaJIT, Luau
e APIs específicas de motores de jogos não são cobertos por esse perfil.
HTML, CSS, Swift e Assembly serão perfis próprios. Não há início de
treinamento nem alterações de CI.

## HTML e CSS — documentos, semântica e layout

Os perfis independentes `--profile html` e `--profile css` ampliam os
16 perfis anteriores. Com 560 variantes, cada um planeja 10.080 registros
(3.360 em cada split), incluindo fontes corretas, erros de estrutura
e erros semânticos/comportamentais. São seis famílias por perfil, não
10 mil algoritmos diferentes. Limite: 10.000 variantes por perfil.

| Split | HTML | CSS |
|---|---|---|
| train | associação label/input; navegação por âncoras | box model; flexbox e gap |
| validation | estrutura de tabela; ordem de lista | grid; cascata e especificidade |
| test | figura e texto alternativo; landmark e título acessível | tipografia; posicionamento absoluto |

### Validação e escopo

- HTML: fragmentos originais de uma raiz, com tags balanceadas e
  atributos explícitos, dentro de um subconjunto XML-compatível
  deliberadamente restrito. O parser XML rejeita estrutura malformada;
  lxml.html constrói uma árvore HTML independente (sem rede) para
  verificar as relações e o conteúdo por oráculos XPath. Não é um
  validador completo HTML5, navegador, leitor de tela ou auditor de WCAG.
- CSS: gramática fechada de regras não aninhadas e declarações de
  propriedades/valores explícitos. Erros de sintaxe e construções fora
  do subconjunto são rejeitados; não confundir isso com validação
  completa da especificação CSS. At-rules, media queries, animações,
  custom properties e outras construções ficam para famílias futuras.
  O teste comportamental usa Chromium real, via Playwright, com DOM
  sintético independente, viewport 1024x900, CSSOM, CSS.supports,
  estilos computados e medidas geométricas. Não substitui comparação
  visual por imagem ou testes em múltiplos navegadores.
- Os testes são JSON separado da entrada do modelo; não há execução
  de código arbitrário do oráculo. Falha comportamental só é aceita
  com código 42 de uma comparação concluída. Falhas de infraestrutura,
  timeout ou diagnósticos inesperados continuam bloqueando o lote.

### Imagem e execução

Utilize imagem Docker aprovada por digest com `/usr/local/bin/python3`,
`lxml` (HTML), `playwright` Python e Chromium em `/usr/bin/chromium`
(CSS). Fixe e homologue as versões na imagem de validação antes de
gerar lotes de produção. O Validator mantém capacidades explícitas
`html.compile`, `html.behavior`, `css.compile`, `css.behavior`,
contenção de CPU, memória, tempo e PIDs, sistema de arquivos somente
leitura e rede desativada. A fase de estrutura não requer Chromium; a
fase de comportamento CSS requer um navegador funcional. O navegador
também bloqueia requisições de rede no contexto de teste. Execute apenas
fixtures sintéticas revisadas.

Use o comando Dataset Forge documentado anteriormente com
`--profile html --variants 560` ou `--profile css --variants 560`, uma
diretoria nova, revisão fixa e arquivo de aprovação. O manifesto somente
é publicado após observação e ingestão de todos os exemplos.

Teste local:
`python -m unittest -v tools.a7_code_learning.tests.test_dataset_web`.
Sem lxml ou Chromium funcional, os testes comportamentais correspondentes
são omitidos e **não** constituem homologação. A implementação não inicia
treinamento, CI, instalação de dependências na VPS ou promoção de datasets.


## Swift e Assembly — código nativo

Os perfis `--profile swift` e `--profile assembly` completam as vinte
linguagens/formatos previstos nesta fase. Cada perfil tem seis famílias
separadas por estrutura, e 560 variantes planejam 10.080 registros
(3.360 por split), com fontes corretas, erros sintáticos e erros lógicos.
São variantes parametrizadas, não 10 mil algoritmos independentes.
O limite é 100.000 variantes por perfil.

| Split | Swift | Assembly |
|---|---|---|
| train | closure com captura; Optional e fallback | multiplicação/afim; máscara de bits |
| validation | filtro de arrays; enum/switch | comparação assinada; acumulador com laço |
| test | struct mutável; dicionário | seleção por desvios; diferença de inteiros |

### Escopo e validação

- Swift: código em modo de linguagem Swift 5, em Linux, sem UIKit, SwiftUI
  ou dependências de terceiros. A checagem usa `/usr/bin/swiftc
  -swift-version 5 -module-cache-path /tmp/a7_swift_cache -typecheck`.
  O verificador comportamental compila o trecho com o oráculo independente,
  que importa Glibc para sinalizar divergência com saída 42.
  A compatibilidade do toolchain com a CPU real da VPS deve ser homologada.
- Assembly: GNU as (AT&T), **Linux x86-64/ELF, ABI System V AMD64**,
  argumentos inteiros em RDI/RSI e retorno em RAX. Os programas sintéticos
  trabalham somente com registradores caller-saved, operações inteiras
  e desvios locais; não incluem chamadas externas, acesso arbitrário à
  memória nem syscalls na entrada do modelo. O harness independente
  usa uma entrada _start, chama task, compara os resultados e encerra
  com código 0 ou 42. A checagem sintática executa
  `/usr/bin/as --64 --fatal-warnings`; comportamento monta, linka com
  `/usr/bin/ld -m elf_x86_64 -z noexecstack` e executa somente no
  ambiente isolado. NASM/Intel, ARM, Windows ABI, AVX e SIMD não fazem
  parte deste perfil.
- Oráculos calculados separadamente em Python, incluindo limites,
  casos vazios e valores negativos quando aplicáveis. Não são entradas
  de treinamento. Erros de ferramentas, crashes, timeouts ou compilação
  malsucedida não são evidência de erro lógico: exige-se código 42.

### Imagem e execução

Imagem Docker revisada e fixada por digest, com os binários acima
disponíveis nos caminhos indicados. Swift requer toolchain e runtime
Linux compatíveis; Assembly requer GNU binutils e execução nativa
x86-64. A imagem não é instalada automaticamente. Continuam vigentes
as capacidades explícitas `swift.compile`, `swift.behavior`,
`assembly.compile`, `assembly.behavior`, o sistema de arquivos somente
leitura, rede desativada, limites de CPU/memória/PIDs/tempo e a remoção
obrigatória do container. Os testes locais executam somente as fixtures
originais, nunca fontes externas.

Use o comando Dataset Forge documentado anteriormente com
`--profile swift --variants 560` ou `--profile assembly --variants 560`,
revisão fixa, pasta nova, aprovação e imagem apropriada. O manifesto
somente é publicado após verificações e ingestão bem-sucedidas.

Teste: `python -m unittest -v tools.a7_code_learning.tests.test_dataset_native`.
Os testes reais de Swift ou Assembly sem o toolchain/arquitetura
correspondente são omitidos, não aprovados. A validação Docker e a
geração integral dos lotes são etapas separadas. Este desenvolvimento
não inicia treinamento, CI ou implantação na VPS.

### Motor CPU experimental

`cpu_engine.CpuEngine` usa NumPy e a rede existente para executar um número
explícito de minibatches, com validação das entradas e relatório de perdas.
É opt-in: o treinador e o lote já em execução não mudam. A paridade inicial
compara perdas, pesos e estado do otimizador em um exemplo local fixo. Esse
teste não mede vantagem de qualidade nem homologa outra máquina.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest \
  tools.a7_code_learning.tests.test_cpu_engine
```


### Motor CPU — fase 2: tensores e diferenciação automática

Continuação do PR #238, sem nome comercial definitivo. O núcleo
`tensor.Tensor` é original e usa NumPy somente para operações numéricas.
A diferenciação reversa percorre um grafo de operações em ordem topológica,
acumula contribuições de nós compartilhados e valida os gradientes antes
de publicá-los. Cada backward substitui os gradientes dos nós alcançados
(os gradientes de grafos não alcançados permanecem intactos). Os valores
e gradientes expostos são cópias, evitando alteração acidental do grafo.

Escopo inicial (CPU, float64, valores reais e não vazios):

- adição, subtração, multiplicação, divisão e broadcasting;
- multiplicação matricial de rank 2, transpose de rank 2, reshape;
- tanh, ReLU (derivada zero no ponto zero), sum/mean com eixos;
- entropia cruzada multiclasses estável calculada sobre logits e MSE;
- retropropagação com seed explícita para saídas não escalares,
  sem tape global, com rejeição de NaN/Inf e formatos incompatíveis.

Exemplo mínimo, sem campanha nem arquivo de pesos:

```python
from tools.a7_code_learning.tensor import Tensor
from tools.a7_code_learning.tensor_losses import mean_squared_error

x = Tensor([[1.0, 2.0]])
w = Tensor([[0.2], [0.3]], requires_grad=True)
loss = mean_squared_error(x @ w, [[1.0]])
loss.backward()
print(loss.data, w.grad)
```

O `CpuEngine(config, labels, gradient_backend="autodiff")` permite
usar o novo motor de gradientes na rede hashed_tanh_v1 já existente.
A arquitetura e o SGD com momentum permanecem compartilhados com
`Network`; a opção padrão `"analytic"` preserva o caminho anterior.
O backend experimental prepara uma atualização em cópias e só confirma
pesos, velocidade e passo se todos forem finitos. O estado existente
é reutilizável; ao retomar o CpuEngine, o chamador deve selecionar o
mesmo backend explicitamente. A configuração de campanhas/CLI, os
treinadores e artefatos existentes continuam inalterados. A entropia
cruzada estável não limita a perda em probabilidades muito pequenas,
ao contrário da perda histórica que usa clipping; a paridade numérica
é esperada para entradas ordinárias, não identidade de perda em saturação.

Testes focados (fixtures pequenas; não avaliam acurácia de produção):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest -v \
  tools.a7_code_learning.tests.test_tensor \
  tools.a7_code_learning.tests.test_cpu_engine
```

Os testes incluem diferenças finitas independentes, comparação
numérica dos gradientes em exemplos, compartilhamento de grafo,
broadcasting, perdas com logits extremos, comparação com SGD analítico,
retomada e rejeição de atualizações não finitas. Nesta fase não há
compilador de grafo, GPU, autograd de ordem superior, convoluções,
Transformer, treinamento distribuído, precisão mista ou garantia de
limite de memória para grafos arbitrários. O NumPy instalado precisa
ser compatível com a máquina. O teste com dispatch AVX/AVX2/FMA3
desabilitado em máquina de teste não homologa o Xeon real nem o BLAS
instalado na VPS.

Próximas fases: parâmetros/camadas reutilizáveis e inicializadores;
otimizadores com estado e clipping; dataloader com orçamento explícito
de CPU/RAM e checkpoints versionados; integração opt-in com campanhas e
comparação controlada sobre splits retidos; posteriormente embeddings,
tokenização e atenção. Acurácia e capacidade de conversar em português
dependem também da arquitetura, dados, objetivos e avaliação — autograd
por si só não aumenta a acurácia do modelo atual.


### Motor CPU — fase 3: camadas, parâmetros e otimizadores

Continuação do núcleo NumPy experimental do PR #239. Os módulos
`tensor_layers` e `tensor_optimizers` são opt-in; não alteram a
arquitetura, os checkpoints ou a campanha do treinador hashed_tanh_v1.

- `Parameter`: identidade persistente, valor Tensor imutável por grafo;
  cada atualização substitui a folha, de modo que grafos antigos não
  atualizam os parâmetros atuais.
- `Dense`, `ReLU`, `Tanh`, `Sequential`: composição de camadas de
  rank 2, entrada (batch, features), parâmetros nomeados por posição.
  Inicialização Glorot ou He uniforme com seed explícita por camada.
  `training=False` retorna saída sem grafo de gradientes.
- `SGD` com momentum e `Adam` com correção de bias dos dois momentos:
  passos transacionais em CPU, validação de gradientes e estado,
  clipping opcional pela norma L2 global, cálculo escalado para evitar
  overflow na norma. `StepResult.gradient_norm` é None quando a norma
  não cabe em float64; clip_factor é a razão representável.
- Gradientes dos parâmetros precisam pertencer ao mesmo backward
  concluído. Não há acumulação de gradiente entre passes ou parâmetros
  compartilhados nesta fase. Cada step bem-sucedido invalida os
  gradientes anteriores. `zero_grad()` troca as folhas; deve ser
  invocado antes do forward, nunca entre forward e backward.

Exemplo sintético, sem corpus de produção:

```python
from tools.a7_code_learning.tensor_layers import Dense, Sequential, Tanh
from tools.a7_code_learning.tensor_optimizers import Adam
from tools.a7_code_learning.tensor_losses import mean_squared_error

model = Sequential(Dense(2, 8, seed=42), Tanh(), Dense(8, 1, seed=43))
optimizer = Adam(model.named_parameters(), lr=0.01, max_grad_norm=1.0)
loss = mean_squared_error(model([[1., 2.]]), [[0.5]])
loss.backward()
receipt = optimizer.step()
print(receipt.step, loss.data)
prediction = model([[1., 2.]], training=False)
```

A API `model.state_dict()` retorna pesos nomeados, e
`optimizer.state_dict()` inclui o esquema A7_NUMPY_OPTIMIZER_V1,
algoritmo, hiperparâmetros, passo e slots. Ambos têm valores serializáveis
em JSON e validação de chaves, formatos e finitude ao restaurar. Para
retomar, reconstrua a mesma arquitetura e otimizador, carregue o estado
do modelo e depois o do otimizador a partir do mesmo instantâneo. Esta
fase ainda não oferece checkpoint conjunto atômico em disco, vinculação
criptográfica ao corpus/arquitetura, estado do dataloader ou coordenação
concorrente; isso será tarefa própria. Não misture pesos e slots de
passos diferentes. Não chame step após backward que falhou.

Testes locais (incluem microfixture de regressão sintética independente,
não evidência de acurácia de produção):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest -v \
  tools.a7_code_learning.tests.test_tensor \
  tools.a7_code_learning.tests.test_cpu_engine \
  tools.a7_code_learning.tests.test_tensor_layers \
  tools.a7_code_learning.tests.test_tensor_optimizers
```

A próxima etapa é um executor de treino genérico com orçamento de
minibatches, dataloader determinístico, checkpoint conjunto versionado
e retomada exata, antes de ligar esse caminho a campanhas de produção.
A homologação física na VPS sem AVX, o consumo de memória e a comparação
de qualidade com o modelo atual ainda estão pendentes.

### Motor CPU — fase 4, execução e retomada por minibatch

A API experimental de `tensor_training` recebe somente a partição de
treino já vetorizada. Para classificação use índices inteiros de classe
e saída de logits. Para regressão use uma matriz de alvos com o mesmo
formato da saída. Cada época usa uma permutação PCG64 derivada da seed
e do número da época. O último lote pode ser menor.

```python
from pathlib import Path
from tools.a7_code_learning.tensor_layers import Dense, Sequential, Tanh
from tools.a7_code_learning.tensor_optimizers import Adam
from tools.a7_code_learning.tensor_training import ArrayLoader, Trainer

def build():
    data = ArrayLoader([[1., 0.], [0., 1.], [1., 1.]], [0, 1, 1],
                       task="classification", batch_size=2, seed=12, max_bytes=4096)
    model = Sequential(Dense(2, 4, seed=1), Tanh(), Dense(4, 2, seed=2))
    opt = Adam(model.named_parameters(), lr=.01, max_grad_norm=1.)
    return Trainer(model, opt, data)

run = build().run(steps=5, directory=Path("run-private"), checkpoint_every=2)
resumed = build().restore(run.checkpoint, run.sha256)
resumed.run(steps=3)
```

Use diretório privado novo por execução e um único escritor. O executor
salva um arquivo imutável por intervalo e no último passo, inclusive ao
atingir o limite opcional de tempo. O relógio é verificado entre lotes,
com pelo menos um passo. A perda média é ponderada por amostras na chamada.
Para recuperação após queda, forneça `on_checkpoint(path, pin)` e registre
cada recibo em armazenamento confiável separado. A função é chamada após
a publicação atômica via campaign.save. Uma falha interrompe a execução.
Retome do último recibo confirmado em outra pasta para evitar colisões.
O executor não reinicia processos automaticamente.

O contrato A7_NUMPY_TRAINING_V1 reúne pesos, estado do SGD/Adam, passo,
cursor, arquitetura, versão do NumPy e hash SHA-256 dos arrays normalizados.
restore exige o digest confiável e retorna outra instância. Recrie a mesma
arquitetura, configuração, ordem, semântica de classes e ambiente numérico.
A ordem das classes e a procedência do corpus ainda são responsabilidade
do chamador. O limite max_bytes cobre arrays internos, índices e um lote.
Conversões temporárias, arrays de origem, grafo, modelo, otimizador e
serialização JSON consomem memória adicional. Não há limite de RSS ou
retenção automática de arquivos. A fase seguinte integrará o Dataset Forge.

Teste focado com `python -m unittest tools.a7_code_learning.tests.test_tensor_training`.

### Motor CPU — fase 5, integração com Dataset Forge

O módulo `forge_training` consome lotes completos A7_CODE_FORGE_BATCH_V1
com manifesto fixado pelo digest emitido pelo Dataset Forge. Confere
hashes dos dois JSONL, vínculo de evidência, revisão, licença, revisão de
privacidade, aprovação e manifesto por split. Um índice SQLite privado
reaplica a política do Corpus no conjunto de lotes. A evidência é vinculada
ao recibo publicado, sem reexecutar o compilador. Use somente pins de
manifestos aprovados por fontes confiáveis.

Por padrão exige presença das 20 linguagens em train, validation e test.
Use `--languages` para um piloto explícito de subconjunto. Python e
TypeScript podem vir do perfil pilot, expanded ou advanced; as outras
18 linguagens possuem perfis próprios. Evite lotes sobrepostos. Se houver
semelhança entre partições de lotes diferentes, a carga falha. Em caso de
conflito revisado, `--exclude-family FAMILIA` permite excluir uma família
inteira da seleção de treino e avaliação, mantendo o lote de origem e
verificando seus hashes e manifesto completos. Exige-se que a família
exista e que a cobertura restante seja suficiente. A exclusão fica
registrada por nome e contagem no checkpoint. Exemplo observado nas
fixtures: java-lookup e c-mapping conflitam entre test e validation.
Revisar antes de aplicar exclusões a lotes reais.

Tarefas implementadas: classification (válido/inválido), diagnosis e
tool. Cada uma tem vocabulário de rótulos derivado exclusivamente de
train; validation e test são independentes e não participam da
otimização. O modo lexical-hash-v1 usa as features de origem do
extrator existente sem AST/subprocessos. Nenhum código de amostra,
alvo de reparo ou teste de evidência é executado. A rede Dense/Tanh
classifica os vetores. Geração de código/patch, tokenização sequencial
e Transformer serão etapas posteriores.

Exemplo de chamada explícita para dois lotes aprovados (piloto):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.forge_training \
  --batch "$PILOT_DIR" "$PILOT_PIN" \
  --batch "$LUA_DIR" "$LUA_PIN" \
  --languages python typescript lua --task classification \
  --output "$NEW_RUN" --max-array-mib 128 \
  --steps 100 --checkpoint-every 20 --batch-size 16
```

Repita --batch para os demais manifestos aprovados. A saída padrão
contém cobertura, perda e avaliação de validação por linguagem.
Use --evaluate-test somente para avaliação final deliberada. Cada
checkpoint inclui os pins dos lotes, hashes do corpus selecionado,
exclusões, tarefa, vocabulário e versão de features. A retomada usa
--resume PATH PIN e exige o mesmo corpus, hiperparâmetros, arquitetura
e ambiente NumPy, com diretório novo para saída. Guarde os recibos
escritos em stderr de modo durável.

O limite de arrays inclui a cópia de staging, a cópia do carregador,
permutação e um lote. SQLite, conversões temporárias, modelo,
serialização e grafo têm custo adicional. A checagem global de
similaridade pode ser demorada em lotes grandes; não existe neste
módulo fila persistente nem supervisão de processos. A integração
é opt-in, sem disparo automático de treinamento ou mudanças no
treinador legado. Testes com os geradores das 20 linguagens usam
recibos simulados exclusivamente como fixtures; não homologam os
compiladores, o corpus real ou a VPS.

Teste: `python -m unittest tools.a7_code_learning.tests.test_forge_training`.

### Motor CPU — fase 6, primitivas para sequências

O módulo `tokenizer` implementa A7_UTF8_BYTES_V1: vocabulário fixo de
259 IDs (PAD=0, BOS=1, EOS=2, bytes UTF-8 + 3). Preserva exatamente
Unicode válido, acentos, indentação e quebras de linha, sem normalização
ou dependência de tokenizadores externos. Ainda não é BPE; um caractere
pode ocupar vários tokens. A decodificação é estrita e pode rejeitar UTF-8
incompleto, inclusive uma janela isolada ou uma futura geração inválida.

`windows` produz pares input/target deslocados em um token, por documento,
sem cruzar arquivos, com contexto limitado. `padded_batch` valida IDs,
comprimento, deslocamento e limite de exemplos; retorna IDs, alvos e
comprimentos, com preenchimento PAD. A tokenização não executa amostras
nem altera a política de seleção e validação da fase 5.

`tensor_sequence` acrescenta gather diferenciável (inclusive índices
repetidos), permutação, multiplicação matricial em lotes, softmax
mascarado estável e cross-entropy por token com exclusão de PAD.
TokenPositionEmbedding tem tabelas treináveis de tokens e posições.
CausalAttention implementa projeções Q/K/V e saída, múltiplas cabeças,
máscara causal e de chaves preenchidas; consultas preenchidas têm saída
zero. Os parâmetros são compatíveis com o otimizador e state_dict
existentes. A inferência com training=False não constrói grafo.

Exemplo mínimo, sem treino:

```python
from tools.a7_code_learning import tokenizer as tok
from tools.a7_code_learning.tensor_sequence import TokenPositionEmbedding, CausalAttention

ids, targets, lengths = tok.padded_batch(
    tok.windows("Olá", context=8), context=8, max_examples=1)
embedding = TokenPositionEmbedding(tok.VOCAB_SIZE, 16, 8, seed=1)
attention = CausalAttention(16, 2, 8, seed=2)
hidden = attention(embedding(ids, training=False), lengths=lengths, training=False)
```

A atenção densa tem custo quadrático no contexto. max_score_elements
(default 1.048.576) rejeita antecipadamente lotes com B*H*T*T acima
do limite; este limite não representa a RAM total do processo, que
também inclui gradientes, parâmetros e temporários. Começar com
contexto e lote pequenos na VPS. O módulo usa somente NumPy; a
compatibilidade física sem AVX ainda precisa ser homologada na VPS.

Esta fase fornece componentes, não um Transformer completo ou um
modelo conversacional. Blocos residuais, normalização, feed-forward,
cabeça de linguagem, treinamento sequencial integrado ao Forge,
checkpoints e geração permanecem para as próximas fases. O treinador
lexical da fase 5 permanece intacto. Nenhuma tarefa é disparada
automaticamente.

Teste: `python -m unittest tools.a7_code_learning.tests.test_tensor_sequence`.

### Motor CPU — fase 7, Transformer causal decoder-only

O módulo `transformer` combina o motor de autograd e as operações de
sequência anteriores em um modelo de linguagem decoder-only
A7_CAUSAL_TRANSFORMER_V1. Não depende de PyTorch, TensorFlow ou da
biblioteca Transformers. Usa embeddings de bytes e posições aprendidas,
blocos pre-LayerNorm com duas conexões residuais, atenção causal
multi-head, MLP ReLU por posição, normalização final e projeção para os
259 logits do vocabulário A7_UTF8_BYTES_V1. Gain/offset de LayerNorm
são treináveis; a normalização é por token, sem estatísticas do lote.
Não há dropout, compartilhamento de pesos, cache KV ou BPE nesta versão.

```python
from tools.a7_code_learning import tokenizer as tok
from tools.a7_code_learning.transformer import CausalLanguageModel, TransformerConfig

cfg = TransformerConfig(context=32, width=16, heads=2, hidden=32, layers=2)
model = CausalLanguageModel(cfg, seed=42)
x, y, lengths = tok.padded_batch(tok.windows("Olá, mundo!", context=32),
                                  context=32, max_examples=1)
loss = model.loss(x, y, lengths=lengths, training=False)
scores = model.next_logits(x, lengths=lengths)  # (batch, 259), sem geração
print(cfg.parameter_count, float(loss.data), scores.shape)
```

O construtor verifica orçamento de parâmetros antes da alocação. A
execução valida contexto, orçamento B*H*T*T por camada e um proxy de
elementos de trabalho que considera todas as camadas, vocabulário e MLP.
São limites de forma/configuração, não limites exatos de RSS; autograd,
Adam, buffers BLAS e serialização também utilizam RAM. A configuração
padrão é pequena (contexto 64, largura 32, 4 cabeças, MLP 64, 2 blocos),
e o NumPy continua usando float64. Na VPS sem AVX, comece com lotes
pequenos e meça RAM e throughput antes de aumentar dimensões.

IDs e alvos usam PAD exclusivamente depois dos comprimentos informados.
Sem lengths, toda a sequência é válida e PAD é rejeitado; janelas
parciais não precisam começar com BOS. A perda exige pares deslocados
em um token e ignora PAD. Atenção e logits mascarados são zero nas
posições de preenchimento, e posições futuras não alteram logits
anteriores. A inferência não cria grafo diferenciável.
`next_logits` retorna os scores na última posição válida, não texto.

`named_parameters` é compatível com Adam/SGD; `state_dict` e
`load_state_dict` incluem todos os parâmetros. `architecture()` registra
o contrato de arquitetura, vocabulário e configuração para futuros
checkpoints. O state_dict sozinho não é um checkpoint autenticado nem
inclui estado do otimizador, posição no corpus ou proveniência.

Teste: `python -m unittest tools.a7_code_learning.tests.test_transformer`.
Os testes incluem comparação independente de gradientes, isolamento
causal, padding, orçamento, restauração e redução de perda em uma
fixture minúscula sintética. Isso não mede qualidade conversacional.

A fase 5 (classificação, diagnóstico e ferramenta em datasets Forge)
permanece intacta. A fase 8 deve conectar o objetivo next-token aos
lotes de produção aprovados, privilegiar registros/splits verificados,
streaming, checkpoints conjuntos e métricas; a fase 9 implementará
decodificação e conversação. Nenhum treinamento de produção ou
execução na VPS é disparado por este módulo.

### Motor CPU — fase 8, treino generativo com Dataset Forge

`forge_lm_training` é uma CLI opt-in que reutiliza `forge_training.load_batches`:
pins confiáveis dos manifestos, hashes dos JSONL, recibos/evidência,
licença, aprovação, privacidade, isolamento por família e deduplicação
entre splits. Não chama compiladores nem interpreta código. A política
`clean-input-files-deduplicated-per-language-v1` seleciona exclusivamente
arquivos de entrada de exemplos clean/classification=valid; descarta
variantes sintáticas/lógicas e alvos de classificação, diagnóstico e
reparo deste objetivo. Os treinadores supervisionados continuam
disponíveis. Arquivos repetidos na mesma linguagem/split entram uma vez.
Cada arquivo é uma sequência separada (BOS, bytes, EOS), sem misturar
projetos ou concatenar arquivos. Não é ainda instruction tuning, nem
treino de conversação em português.

O índice SQLite temporário e privado armazena as janelas e seu ordinal.
A ingestão limita tamanho por documento, total de janelas e páginas
do índice sequencial; o corpus gate original ainda possui seu próprio
índice e custos de disco/RAM não incluídos nesse orçamento. Só um
documento e um minibatch são materializados de cada vez no índice;
não há matriz global de tokens nem permutação global em RAM. É usada
uma permutação afim determinística por época (visita todos os ordinais
uma vez, não é um shuffle uniforme entre todas as permutações).
A retomada reconstrói e verifica o índice a partir dos mesmos lotes.
A ingestão e o gate de similaridade podem ser demorados; os limites
de documentos/janelas não são limites RSS, nem garantia de capacidade
para 100 mil registros reais na VPS.

Exemplo de piloto explícito (repita --batch para cada lote confiável):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.forge_lm_training \
  --batch "$LUA_DIR" "$LUA_PIN" --languages lua \
  --context 32 --width 16 --heads 2 --hidden 32 --layers 2 --batch-size 2 \
  --steps 100 --checkpoint-every 10 --max-index-mib 512 --output "$NEW_RUN"
```

Sem --languages é exigida cobertura clean das 20 linguagens em cada
split. --exclude-family só deve ser usado após revisão de conflito,
como na fase 5. O resultado informa cobertura em documentos únicos,
janelas e tokens, perda média e perplexidade ponderadas por token
(inclui EOS; exclui PAD); validação por linguagem e global. Teste é
independente, opcional via --evaluate-test; não participa de gradientes.
A perplexidade de bytes não é diretamente comparável à perplexidade
de um tokenizador subword. Não mede correção de código gerado.
--seconds limita apenas a fase de updates, verificado entre lotes;
a ingestão, checkpoints e avaliação completa são etapas adicionais.

O checkpoint A7_FORGE_LM_TRAINING_V1 contém arquitetura, modelo,
Adam, passo, cursor, hashes de janelas/splits/corpus, pins, exclusões,
seeds, NumPy e configuração de índice. Cada arquivo é imutável e
publicado atomicamente; recibos de SHA-256 são emitidos em stderr.
Preserve os pins confiáveis fora dos arquivos. Use --resume PATH PIN
com parâmetros/lotes idênticos e diretório de saída novo. A retomada
rejeita divergências e não altera o treinador original. A igualdade
bit a bit é testada no mesmo ambiente, não prometida entre builds BLAS.
Os checkpoints JSON podem ser maiores que os arrays; reserve disco
e RAM para a serialização. Nenhum modelo é promovido automaticamente.

Teste: `python -m unittest tools.a7_code_learning.tests.test_forge_lm_training`.
Os testes usam templates de 20 linguagens com recibos simulados, uma
atualização sintética, avaliação, cobertura, limites e retomada exata.
Não homologam compiladores, corpus de produção, qualidade generativa
ou hardware da VPS. A fase 9 poderá usar os checkpoints para geração
textual, respeitando o contrato de arquitetura e tokenizer.

### Motor CPU — fase 9, inferência generativa e diálogo experimental

`forge_lm_inference` carrega um checkpoint treinado
A7_FORGE_LM_TRAINING_V1 mediante o pin SHA-256 externo emitido na fase 8.
Valida envelope, schema, arquitetura, tokenizer, passo positivo e
consistência básica de metadados, nomes/formatos/valores dos pesos.
Não importa o corpus nem restaura Adam. Não é uma nova homologação do
dataset nem uma assinatura digital: o pin precisa ter origem confiável.
A CLI nunca aceita pickle nem executa texto gerado.

Os limites locais de arquivo JSON, parâmetros, scores e trabalho
restringem a configuração fornecida pelo checkpoint. O JSON inteiro
é analisado (incluindo slots do otimizador, mas sem instanciar Adam);
o limite de arquivo não é um limite de RSS. Use checkpoints pequenos
na VPS e meça memória/latência. Não há KV cache: cada token reexecuta
a atenção sobre o contexto ativo. Até 4.096 novos tokens por chamada,
com prompt de até 1 MiB UTF-8; contextos menores são os realmente
vistos pelo modelo.

Exemplo de continuação de código com um checkpoint aprovado:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.forge_lm_inference \
  --checkpoint "$CHECKPOINT" --pin "$CHECKPOINT_PIN" \
  --prompt 'def soma(a, b):' --temperature 0 --max-new-tokens 32
```

Temperature zero faz argmax determinístico; valores positivos aplicam
softmax estável, top-k (0 desabilita) e depois top-p (1 desabilita),
com seed explícita. PAD/BOS são proibidos na saída; EOS encerra
somente quando não há bytes UTF-8 pendentes. A máscara valida
continuações, overlong, surrogates e faixa Unicode e evita iniciar
um caractere que não caiba no orçamento restante. Isso garante
UTF-8 válido, não correção gramatical, segurança ou semântica do texto.
A resposta JSON inclui somente a continuação, IDs dos bytes,
contagem de tokens amostrados (inclui EOS, se amostrado), tamanho da
entrada (inclui BOS), descarte de contexto e motivo de término.
`sliding` (padrão) conserva apenas os últimos tokens na atenção, com
posições reiniciadas a cada janela; `stop` rejeita prompt maior que
o contexto e termina quando excederia o contexto. O último token pode
ser previsto a partir de uma janela já cheia. Não há truncamento
silencioso de caracteres na saída.

Modo de conversa experimental:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.forge_lm_inference \
  --checkpoint "$CHECKPOINT" --pin "$CHECKPOINT_PIN" --chat --max-new-tokens 64
```

Recebe uma linha por turno e emite JSON por resposta, sem imprimir
sequências de controle diretamente no terminal. /reset limpa o
histórico em RAM; /exit encerra. O histórico retém turnos inteiros
recentes sob limites de bytes e turnos; a máscara de contexto ainda
pode descartar partes da conversa, conforme o relatório. O seed é
reaplicado por chamada. O wrapper usa os rótulos em português
Usuário/A7; não cria conhecimento conversacional nem executa ferramentas.

**Preparação para instruction tuning**: reservar um corpus distinto de
diálogos e instruções em português, com proveniência/licença, revisão
de privacidade e splits por família/conversa antes do flattening.
Separar mensagens por papel, mascarar loss dos prompts do usuário
e treinar apenas os tokens de resposta; relatar avaliação independente
de português, aderência às instruções e correção de código. O esquema
e a máscara de loss por papel ainda precisam ser implementados e
homologados; não promover um modelo treinado apenas em código como
assistente. Nenhum dado externo foi incorporado nesta fase.

Teste: `python -m unittest tools.a7_code_learning.tests.test_forge_lm_inference`.
O teste de integração usa um único update sintético do treinador
da fase 8 e compara logits antes/depois de carregar o checkpoint.
A geração de português nos testes usa logits controlados, não prova
que pesos treinados aprenderam português. Nenhum treinamento de
produção nem execução de código gerado é disparado.

### Fase 10A — currículo didático pt-BR e preparação do instruction tuning

`curriculum` gera A7_PT_CURRICULUM_SAMPLE_V1, separado do corpus de código.
O conteúdo original sintético inclui oito matérias: português, matemática,
geometria, trigonometria, Git, GitHub, Windows e ferramentas. A prioridade
inicial é matemática: 18 habilidades parametrizadas (6 de aritmética e
frações/porcentagem, 6 geométricas, 6 trigonométricas/Pitágoras).
São acompanhadas por 26 lições curtas e 3 diálogos de dois turnos,
incluindo acentuação, concordância, interpretação, Git, GitHub,
Windows 98, Me, 2000, XP, Vista, 7, 8, 8.1, 10 e 11, e ferramentas.
As lições de Windows são introdutórias, não manuais completos ou
orientação para instalar sistemas antigos. Não se recomenda expor
sistemas sem suporte à internet; a homologação por versão/VM é futura.

Cada habilidade matemática possui famílias de treino, validação e teste com
faixas numéricas disjuntas e enunciados diferenciados, para que o treino
apresente todos os tipos de cálculo. Cada família fica em um único split; todas as oito matérias aparecem
em train/validation/test. O verificador rejeita duplicação exata de
perguntas e reconstitui o conteúdo/resultado a partir do catálogo
versionado. Frações e razões trigonométricas usam Fraction, e
triângulos retângulos têm catetos/hipotenusa inteiros. Os testes
conferem independentemente as fórmulas em várias variantes.
Isso não constitui avaliação semântica independente: muitas variantes
compartilham o mesmo raciocínio; o corpus não mede raciocínio geral.

Capacidade: 18 × (N + 2 × max(1, piso(N/8))) + 29 registros, N entre 1 e 1.000.
Com N=445 são 10.019 registros (9.990 matemáticos e 29 curados).
O balanceamento entre disciplinas ainda precisa ser planejado.
O corpus de conhecimentos não matemáticos é uma base pequena, não
milhares de exemplos artificialmente repetidos.

Exemplo para prévia local, **sem aprovação ou treino**:

```sh
python -m tools.a7_code_learning.curriculum --output "$NEW_CURRICULUM" \
  --variants 445 --license CC0-1.0 --reviewer curriculum-preview
```

O operador deve confirmar o direito de licenciar em CC0 e revisar
conteúdo/privacidade antes de emitir um novo lote com --approved
e --privacy-approved. As flags são atestações humanas, não revisão
automática nem validação de fontes externas. O manifesto pinado vincula
os hashes e a cobertura, sem disparar treinamento. `verified_rows`
exige aprovação por padrão e verifica o fluxo inteiro antes de entregar
um snapshot SQLite privado de leitura progressiva. O modo de prévia
pode desativar a exigência apenas para inspeção. O pin precisa ser
guardado por uma fonte confiável. Não misture versões de catálogo
ou combine os splits sem uma nova política de validação.

`instruction_data` produz janelas causais por resposta com stride de
meio contexto, preservando o máximo possível de prefixo. Cada byte
da resposta (incluindo espaço inicial e EOS) é alvo exatamente uma
vez por turno. Rótulos do usuário, cabeçalhos, contexto anterior e
PAD são mascarados na cross-entropy; o contexto ainda condiciona
a rede e pode receber gradientes indiretos. O formato Usuário/A7
combina com o wrapper da fase 9. O contexto de modelos pequenos
continua limitando a parte visível das instruções. A rotina
`response_loss` é compatível com o modelo e Adam existentes, mas
ainda falta um runner end-to-end que consuma exclusivamente
manifestos aprovados, faça checkpoints de fine-tuning e avalie
aprendizado independente por matéria. Não há treino automático.

Referências para revisão humana (lições escritas originalmente,
sem copiar documentação):
- Git: https://git-scm.com/docs/git e https://git-scm.com/docs/git-diff.html
- GitHub Issues: https://docs.github.com/en/issues/tracking-your-work-with-issues
- Comandos atuais do Windows: https://learn.microsoft.com/windows-server/administration/windows-commands/dir e https://learn.microsoft.com/windows-server/administration/windows-commands/cd
- Para versões legadas, validar cada procedimento em documentação
  histórica e ambiente isolado antes de incluir tutoriais detalhados.

Próximas expansões: álgebra, funções, vetores, matrizes, coordenadas,
radianos, identidades trigonométricas, probabilidade, estatística,
ortografia/gramática/compreensão, terminal Linux, PowerShell,
GitHub CLI/API, Docker, redes, bancos de dados, Canvas 2D e
administração Windows por versão. Acrescentar famílias e revisar
balanceamento e possíveis vazamentos semânticos antes de treinamento.

Teste: `python -m unittest tools.a7_code_learning.tests.test_curriculum`.

### Fase 10B — matemática avançada para computação e geometria 2D

O perfil `advanced` do gerador `curriculum` acrescenta 32 habilidades
paramétricas em cinco matérias:

- Álgebra (6): equação linear, sistema 2×2, raízes de quadrática
  fatorada, distributiva, inequação com coeficiente negativo e PA.
- Funções (6): avaliação afim, zero, inversa, composição, vértice
  quadrático e função por partes.
- Matrizes (6): soma, produto, determinante, inversa triangular 2×2,
  transposta e produto matriz-vetor.
- Vetores (6): soma, diferença, produto escalar, determinante
  orientado em 2D, norma euclidiana e projeção.
- Coordenadas (8): ponto médio, distância, translação, escala em
  torno de centro, rotação cartesiana, rotação visual em tela
  com y para baixo, reflexão vertical e composição escala/translação.

As respostas usam inteiros e Fraction, sem dependência de operações
em ponto flutuante no gerador. Os testes usam álgebra independente,
NumPy e verificações de identidade, ortogonalidade e matrizes
homogêneas. As convenções de coordenadas são explícitas no enunciado
(cartesiano y para cima versus tela y para baixo); isto ensina as
fórmulas, não substitui a homologação do renderizador Canvas.

Os perfis `basic` (padrão, fase 10A), `advanced` (somente as cinco
matérias novas) e `combined` (as 13 matérias num único lote) são
identificados pelo generator do manifesto. Os registros básicos e
seus manifestos anteriores continuam no contrato original. Registros
avançados têm generator e origin próprios, mas reaproveitam schema,
gate de revisão, pins, verificação integral e janelas assistant-only.
O perfil combined usa ambos os geradores de linhas com namespaces
de famílias distintos, sem duplicar o conteúdo básico. Não agregue
lotes sobrepostos: os perfis compartilham registros determinísticos.
O gate exige revisão humana; o seletor não aprova conteúdo.

Com N variantes para train por habilidade, cada habilidade tem
max(1, piso(N/8)) variantes para validation e test em intervalos
numéricos disjuntos. O perfil advanced com N=250 produz 9.984
registros (8.000/992/992) agrupados em 96 famílias por split.
O perfil combined com N=250 produz 15.629 registros em 13 matérias,
incluindo as 29 lições/diálogos originais. A faixa por perfil é
N=1..1000, assim o combined pode chegar a 62.529 registros.
São variações algorítmicas, não problemas humanos independentes;
partilham estruturas de cálculo entre splits, de modo que as métricas
não representam generalização semântica ampla.

```sh
python -m tools.a7_code_learning.curriculum --profile advanced \
  --output "$NEW_CURRICULUM" --variants 250 --license CC0-1.0 \
  --reviewer curriculum-preview
```

O exemplo não aprova, não treina e não promove. O runner de instruction
tuning ainda é uma etapa futura; a fase 8 continua sendo pretraining
next-token sobre código clean. Revisar o conteúdo, balancear matérias
e homologar desempenho/memória na VPS antes do fine-tuning. Matrizes
gerais de ordem maior, transformações afins arbitrárias, derivadas,
probabilidade e estatística ainda não estão incluídas.

Teste: `python -m unittest tools.a7_code_learning.tests.test_curriculum_advanced`.

### Fase 10C — STEM aplicado, física, curvas e animação procedural

O perfil `applied` acrescenta 32 habilidades paramétricas, divididas
em seis novas matérias:

- Probabilidade (5): evento simples, complemento, independência,
  retirada sem reposição e probabilidade condicional.
- Estatística (5): média, mediana, moda, variância populacional e
  média ponderada.
- Cálculo (6): limites contínuo/removível, derivadas de potência,
  produto e cadeia, e integral definida de função afim.
- Física (6): movimento uniforme, posição/velocidade com aceleração
  constante, aceleração média, força resultante e energia cinética.
- Geometria computacional (5): orientação 2D cartesiana, interseção
  AABB, inclusão em retângulo, área por fórmula do cadarço e
  interseção de segmentos horizontais/verticais. Os exemplos usam
  intervalos fechados: tocar a borda conta como interseção.
- Animação (5): interpolação linear de posições, Bézier quadrática
  e cúbica, smoothstep e algoritmo de De Casteljau.

O gerador usa inteiros e Fraction. Os testes independentes usam
combinações, statistics, polinômios NumPy, cinemática por velocidade
média, matrizes/determinantes e De Casteljau para conferir a avaliação
das curvas. As unidades de física e as convenções de eixos são
explícitas. Trata-se de exercícios didáticos; não implementa um
motor de física, colisões gerais, integrador numérico ou renderização.

O perfil `full` reúne os 19 assuntos, preservando a identidade e
ordem dos registros antigos dos perfis basic, advanced e combined.
Aplicado tem identificador de generator/origem próprio; full tem
gerador de manifesto próprio. A validação reconstrói cada registro
e exige pin e aprovação humana como antes. Os registros são
compatíveis com as janelas supervisionadas da fase 10A.
Com N=250, applied contém 9.984 exemplos (8.000 train, 992 validation,
992 test), enquanto full contém 25.613 (20.515/2.549/2.549).
No teto N=1.000, full comporta 102.529 registros, incluindo 29
lições/diálogos estáticos. A quantidade de variações algorítmicas
não equivale à diversidade de problemas independentes; é preciso
equilibrar as matérias e expandir conteúdo não matemático.
Não combine lotes sobrepostos de perfis sem deduplicação.

Prévia sem aprovação ou treino:

```sh
python -m tools.a7_code_learning.curriculum --profile applied \
  --output "$NEW_CURRICULUM" --variants 250 --license CC0-1.0 \
  --reviewer curriculum-preview
```

Teste: `python -m unittest tools.a7_code_learning.tests.test_curriculum_applied`.
Ainda faltam, entre outras habilidades: distribuições estatísticas
mais amplas, integrais gerais, física com vetores e colisões não
axiais, interseção geral de segmentos, Bézier com controles livres
e parâmetros de extremidade. O runner de instruction tuning está na
fase 11; revisão humana, avaliação semântica e homologação VPS continuam pendentes.
Nenhum treinamento ou renderização é acionado pelo gerador.

### Fase 10D — fundamentos de informática e ferramentas operacionais

O perfil `computing` acrescenta oito matérias, com 24 habilidades
paramétricas de cálculo/estado e 41 lições estáticas originais, além
de quatro diálogos de dois turnos. As lições de GitHub CLI e operação
de sistemas são curadas: não inflamos a quantidade trocando apenas
nomes de repositórios ou contêineres.

- Linux: caminhos de diretórios (sem links simbólicos), contagem de
  novas linhas, permissões, espaço em disco e consulta de processos.
- Windows: caminhos do CMD moderno, unidades de armazenamento,
  tasklist, ipconfig, PowerShell e cuidados com sistemas antigos.
- Git: histórico ahead/behind, árvore de trabalho versus índice,
  fetch, diff, remotos e resolução responsável de conflitos.
- GitHub: gh pr view/checks, gh issue list, gh run list e gh api GET
  com acesso autorizado; distinguir leitura de alterações.
- Docker: portas host/contêiner, MiB/bytes, inspeção de estado/logs,
  imagens/volumes e revisão de recursos antes de uma remoção.
- Redes: endereço de rede/broadcast, máscara, associação e intervalo
  de hosts IPv4 (/24 a /28 em endereços privados), DNS, TCP/UDP,
  HTTPS, loopback e diagnóstico não invasivo.
- Bancos de dados: cinco exercícios SQLite de resultado de consulta
  e rollback, chaves, índices, parâmetros, transações PostgreSQL e
  distinção entre Redis e bancos relacionais.
- Algoritmos: busca binária, ordenação estável, FIFO/LIFO, BFS,
  contagem de iterações, complexidade e casos de borda.

As variantes são estados hipotéticos, não comandos executados por
um agente. Os testes usam operações matemáticas e algoritmos
independentes, SQLite exclusivamente em memória e, se disponível,
Git em repositório temporário sem remotos, hooks ou credenciais.
Nenhum comando do material é executado automaticamente. A
compatibilidade exata do CMD/PowerShell por versão, Docker,
GitHub CLI/API e infraestrutura real ainda precisa de homologação
separada. A parte Windows histórica continua introdutória no
perfil basic; não se recomenda utilizar sistemas sem suporte
em rede pública. Não ensinar a remover indiscriminadamente
containers, volumes, arquivos ou reescrever histórico.

Perfil `complete`: agrega o perfil full anterior e computing, com
24 matérias únicas (Windows, Git e GitHub já existiam) e 106
habilidades parametrizadas no total, além de 74 registros curados
(29 anteriores e 45 novos). Todos os geradores/manifestos antigos
permanecem idênticos; os novos têm identificadores próprios e
usam o gate de revisão humana, SHA-256, deduplicação de prompts,
splits por família e janelas de resposta supervisionada existentes.
Com N=333, computing contém 10.005 registros (8.021/992/992) e
complete contém 44.064 (35.342/4.361/4.361). Capacidade configurável
máxima de complete: 132.574 registros (N=1000), não um corpus
de produção homologado. O perfil computing possui só sete
registros GitHub curados; assim como outros assuntos conceituais,
requer expansão genuína e balanceamento antes de fine-tuning.
Não agregue perfis sobrepostos sem uma política de deduplicação.

Prévia sem aprovação ou treinamento:

```sh
python -m tools.a7_code_learning.curriculum --profile computing \
  --output "$NEW_CURRICULUM" --variants 333 --license CC0-1.0 \
  --reviewer curriculum-preview
```

Referências oficiais para revisão das lições (redação original):
- Git: https://git-scm.com/docs/git-status e https://git-scm.com/docs/git-fetch/
- GitHub CLI: https://cli.github.com/manual/gh_pr e https://cli.github.com/manual/gh_api
- GitHub Actions: https://cli.github.com/manual/gh_run_list
- Docker: https://docs.docker.com/engine/network/port-publishing,
  https://docs.docker.com/engine/containers/resource_constraints,
  https://docs.docker.com/reference/cli/docker/container/ls/ e
  https://docs.docker.com/reference/cli/docker/container/logs/
- Coreutils: https://www.gnu.org/software/coreutils/manual/
- Windows: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/tasklist e
  https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ipconfig
- PowerShell: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-childitem
- SQLite: https://sqlite.org/lang_aggfunc.html
- PostgreSQL: https://www.postgresql.org/docs/current/tutorial.html

Teste: `python -m unittest tools.a7_code_learning.tests.test_curriculum_computing`.
O currículo não treina automaticamente nem executa ferramentas.
O runner explícito de instruction tuning está na fase 11, abaixo.
Expandir posteriormente
hardware, administração Windows por versão, Linux, GitHub CLI/API,
Docker Compose, SQL avançado e protocolos com revisão e validação
específicas.


### Fase 11 — treinador conversacional supervisionado (NumPy CPU)

`instruction_training` liga o currículo pt-BR ao Transformer próprio.
Não instala TensorFlow, PyTorch ou Transformers, não usa GPU e não
aciona treinamento, CI ou homologação automaticamente. A cadeia é
separada do pretraining dos exemplos das 20 linguagens:

1. Gerar o currículo (por exemplo, perfil complete com 24 matérias).
2. Revisar conteúdo, licença e privacidade; fixar independentemente o
   SHA-256 do manifesto aprovado. O runner recusa prévias não aprovadas.
3. Indexar documentos e janelas em SQLite temporário; verificar todas
   as amostras, inclusive as não selecionadas, antes de qualquer update.
   Não combinar perfis sobrepostos: IDs ou prompts normalizados
   repetidos entre lotes e famílias que cruzam splits são recusados.
4. Escolher explicitamente pesos iniciais: `--initialize-from PATH PIN`
   copia apenas os pesos do checkpoint de pretraining Forge (fase 8)
   com arquitetura idêntica, cria Adam novo; `--from-scratch` é para
   experimentos sem conhecimento anterior; `--resume PATH PIN`
   retoma pesos, Adam, passo e cursor do próprio instruction tuning.
5. Otimizar somente as respostas do A7 (bytes UTF-8 e EOS), mantendo
   o texto anterior como contexto causal. Prompts não são alvos da
   loss. Janelas truncadas podem perder parte da pergunta longa.

Cada update pega um minibatch da próxima matéria em ordem circular
determinística, com permutação afim dos seus ordinais por época e
sem matriz global de tokens. Equilibra número de updates, não número
de exemplos distintos ou tokens. Matérias pequenas repetem mais;
a exposição por matéria (updates, janelas, tokens) é registrada.
Não confundir balanceamento com diversidade; novos diálogos reais
ou originais revisados ainda são necessários.

Exemplo **opt-in**, depois de homologar pesos e dados (a arquitetura
deve ser exatamente a do checkpoint de origem; ajustar flags):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.instruction_training \
  --batch "$APPROVED_CURRICULUM" "$CURRICULUM_PIN" \
  --initialize-from "$FORGE_CHECKPOINT" "$FORGE_PIN" \
  --context 32 --width 16 --heads 2 --hidden 32 --layers 2 --batch-size 2 \
  --steps 100 --checkpoint-every 10 --eval-batches-per-subject 8 \
  --output "$NEW_RUN"
```

Sem `--subjects`, usa todas as matérias presentes nos lotes fornecidos
e exige cobertura em train/validation/test. Para um piloto menor:
`--subjects portugues matematica`. É possível combinar perfis
disjuntos com várias flags `--batch DIR PIN`. O checkpoint imutável
`A7_INSTRUCTION_TRAINING_V1` inclui origem, arquitetura, tokenizer,
versão NumPy, seeds, hashes dos lotes/janelas, cobertura, configuração,
cursor, pesos e Adam. Para retomada, manter as mesmas flags de dados,
arquitetura, seed e LR, trocar a inicialização por `--resume PATH PIN`
e utilizar outro diretório de saída. Os passos da CLI são adicionais.
O pin é emitido a cada salvamento; guardá-lo fora do artefato.

A avaliação usa validation por padrão, e test só mediante
`--evaluate-test`. Relata perda/perplexidade por token de resposta,
perda média por matéria, cobertura e se cada split foi inteiramente
percorrido. `--eval-batches-per-subject` limita os minibatches por
matéria, alternando famílias de forma determinística. A inferência da fase 9 agora entende
ambos os schemas, com `--checkpoint PATH --pin PIN --chat`; não
reconstrói Adam nem executa os comandos aprendidos.

Limites para CPU/VPS: `--max-doc-bytes`, `--max-index-mib`,
`--max-windows`, `--max-checkpoint-mib` (leitura de checkpoint),
tetos de parâmetros e de elementos de trabalho/atenção. O gate de
currículo mantém seu próprio snapshot SQLite em disco; o orçamento
do índice do treinador não cobre esse snapshot, journals, serialização
JSON ou RAM total. `--seconds` restringe updates entre passos, não
ingestão, gravação de checkpoint, avaliação ou tempo total.
A arquitetura e os limites precisam de aferição na máquina real,
especialmente em VPS de 4 GiB sem AVX.

Teste: `python -m unittest tools.a7_code_learning.tests.test_instruction_training`.
As fixtures cobrem as 24 matérias, integridade, separação, máscara,
balanceamento, retomada exata no mesmo ambiente NumPy, transferência
de pesos e leitura pela CLI de inferência. São atualizações pequenas
sintéticas, não um modelo conversacional homologado. Mesmo depois
de treino real, loss baixa não garante proficiência em português,
correção matemática ou retenção de código; medir isso com questões
independentes, oráculos e regressão das 20 linguagens antes de
promover qualquer checkpoint.

### Fase 12 — avaliação multidisciplinar comparativa (sem treinamento)

`multidisciplinary_eval` compara dois checkpoints pinados de mesma
arquitetura, sem criar Adam, alterar pesos, executar respostas ou promover
modelos. Mantém apenas um modelo em memória por vez. Há duas avaliações
complementares:

- **68 perguntas originais e públicas**, congeladas em
  `benchmark_questions.py`: 48 (duas por cada uma das 24 matérias pt-BR)
  e 20 (uma de raciocínio por linguagem ou tecnologia de programação).
  Não consome as perguntas de treino do currículo nem as exporta para
  treinamento. A inferência gulosa recebe só a pergunta, exige resposta
  curta finalizada por EOS e compara texto exato (NFC e espaços externos,
  sem ignorar maiúsculas); relata acertos, respostas, truncamento de
  contexto, respostas não finalizadas e perguntas ganhas/perdidas entre
  os dois checkpoints. Um resultado numericamente equivalente em outro
  formato pode ser marcado incorreto. Não é prova de fluência, produção
  de código executável ou generalização a toda uma matéria.
- **Retenção preditiva de código**: perda next-token (nats por token de
  byte/EOS) e perplexidade em janelas de arquivos clean de validação
  ou teste de lotes Forge verificados pelo gate existente. Os mesmos
  ordinais, contexto e cobertura são reutilizados para os dois modelos.
  Aumento de perda por linguagem acima da tolerância explícita vira
  alerta de regressão. Relata perda macro por linguagem e ponderada
  por tokens, cobertura e identidade do índice. Perda pode aumentar
  mesmo com melhoria de respostas conversacionais; não equivale a
  taxa de compilação, execução, qualidade ou causalidade do esquecimento.

Exemplo de comparação após treinamento autorizado e homologação dos
lotes (repetir --batch para o conjunto de linguagens desejado):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.multidisciplinary_eval \
  --baseline "$FORGE_CHECKPOINT" "$FORGE_PIN" \
  --candidate "$INSTRUCTION_CHECKPOINT" "$INSTRUCTION_PIN" \
  --batch "$LUA_DIR" "$LUA_PIN" --languages lua \
  --split validation --max-batches-per-language 8 --max-new-tokens 24 \
  --max-loss-increase 0.1 --output "$NEW_REPORT"
```

Por padrão, a avaliação de código exige as 20 linguagens; a seleção
`--languages` restringe somente essa avaliação e não as 68 perguntas.
A tolerância 0.1 é somente exemplo, não limiar de homologação.
`--full-code` percorre o split inteiro; sem ela, avalia até oito
minibatches por linguagem, alternando famílias de forma determinística. O split test exige seleção explícita. Reporta se a origem
de pretraining registrada no checkpoint candidato corresponde ao
baseline e se os pins dos lotes de código coincidem; isso não garante
que todas as famílias, seleção ou exclusões sejam idênticas. Sem
origem correspondente, é apenas uma comparação pareada.

O resultado imutável `A7_MULTIDISCIPLINARY_EVAL_V1` é gravado com
SHA-256 externo, arquitetura, pins, hash da suíte, resultados por
questão/linguagem, cobertura, parâmetros e alertas. Não inclui pesos.
Os limites de checkpoint, índice, janela, parâmetros e elementos de
trabalho são configuráveis; não são tetos de RAM total. O índice
reutiliza verificação e indexação dos splits da fase 8; o treino não
é chamado. A suíte pública deve permanecer fora dos futuros lotes de
treinamento; não é um conjunto secreto e ausência de contaminação
não pode ser garantida contra corpora externos. A geração de respostas
longas ou código com execução segura, oráculos adicionais, perguntas
retidas revisadas e avaliação na VPS continuam etapas futuras.

Teste local: `python -m unittest tools.a7_code_learning.tests.test_multidisciplinary_eval`.
Usa fixtures sintéticas, oráculos simples, logits controlados para
contrato de pontuação e checkpoints pequenos; não mede desempenho
do modelo de produção, não instala compiladores e não inicia CI.

### Fase 13A — auditoria de prontidão e ensaio de absorção

A primeira execução real não requer todas as 20 linguagens
nem o currículo completo. Ela precisa de **ao menos um lote Forge
real homologado, com manifesto e pin SHA-256 confiável, cobertura clean
em train/validation/test para a seleção, um runtime NumPy funcional e
um diretório privado novo**. Os compiladores pertencem ao contêiner
de validação de datasets, não ao contêiner de treino. O workflow
`a7-operator-vps.yml` existente chama outro treinador (decisões do
operador); não é um launcher do Transformer deste pacote.

Auditoria do estado no commit anterior (84a1d5f): os geradores,
treinadores, checkpoints, inferência e diagnóstico comparativo já
existiam. A main não contém lotes/checkpoints de produção do
Code Learning; os últimos workflows de smoke C17 e JavaScript
confirmam somente aquelas fixtures, não a cobertura das 20 linguagens
nem seu armazenamento na VPS. Dados privados da VPS não foram
inspecionados; não afirmar que estejam ausentes ou homologados.

**1. Preflight sem update nem publicação de pesos.** Executar no
mesmo contêiner/ambiente Python do futuro treino, apontando para
o lote e pin reais localizados pelo operador. Exemplo Lua (trocar
por qualquer linguagem já homologada):

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.training_readiness \
  --stage forge --batch "$REAL_BATCH_DIR" "$REAL_BATCH_PIN" --languages lua \
  --context 32 --width 16 --heads 2 --hidden 32 --layers 2 --batch-size 2 \
  --output "$NEW_RUN"
```

Relata versão do NumPy/Python, flag AVX visível (Linux), espaço
livre temporário e de saída, limites do modelo, ingestão e identidade
do índice, cobertura de splits, checkpoint quando fornecido e
forward numérico do primeiro minibatch. Se faltar lote, Pin,
espaço, configuração, aprovação, cobertura ou compatibilidade, emite
JSON com `status: blocked` e código de saída 2. Uma aprovação significa
`ready_for_bounded_pilot`, não homologação completa de desempenho.
O diretório de treino não é criado. O índice temporário pode exigir
disco/tempo, mas é descartado. O valor de arrays do modelo/Adam é
um piso teórico, não RSS; a checagem de disco usa permissões e
espaço livre, não reserva armazenamento. O relatório deve ser
coletado na revisão e no ambiente reais antes do piloto.

**2. Ensaio de absorção independente de datasets reais**:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.learning_probe \
  --steps 100 --lr 0.001 0.003 0.01 --seed 42
```

Treina em RAM um Transformer pequeno em regra artificial P/Q
com dígito irrelevante: 12 exemplos de treino, quatro de
desenvolvimento, quatro de teste, dígitos distintos por split.
Compara perda e acerto autoregressivo dos dois tokens (resposta e
EOS) antes/depois; elege taxa por loss de desenvolvimento e só
então avalia no teste. Nenhum dado real, checkpoint de produção
ou modelo do usuário é alterado. Não extrapolar essa taxa para
o treinamento real. Configuração local NumPy 2.3.5 com seed 42:
loss de desenvolvimento inicial 5.6381 nats, final 1.73265
(0.001), 0.04253 (0.003), 0.00165 (0.01). A configuração escolhida
acertou 4/4 no teste. Seeds 43 e 44 também 4/4 após seleção.
São exemplos mínimos públicos, não prova de raciocínio geral.

**3. Primeiro piloto, após preflight passar e autorização de execução**.
Usar as mesmas flags e pins do passo 1; apenas adicionar steps,
checkpoints e um limite de validação:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m tools.a7_code_learning.forge_lm_training \
  --batch "$REAL_BATCH_DIR" "$REAL_BATCH_PIN" --languages lua \
  --context 32 --width 16 --heads 2 --hidden 32 --layers 2 --batch-size 2 \
  --steps 100 --checkpoint-every 10 --eval-batches-per-language 8 \
  --output "$NEW_RUN"
```

A nova flag limita a **validação** e, se solicitado, o teste
nos splits reservados; não reduz os exemplos de treino e informa
explicitamente a cobertura. Sem flag mantém avaliação integral.
Ambos os treinadores agora reportam norma do gradiente, quantos
updates sofreram clipping, gradientes inteiramente nulos e normas
não representáveis, com memória constante. Isso permite detectar
taxas instáveis antes de aumentar a escala. A retomada Forge usa
leitura de checkpoint limitada por `--max-checkpoint-mib` (128
por padrão), mantendo o contrato anterior para snapshots válidos.
Nenhum LR de produção foi alterado automaticamente.

**4. Instruction tuning** apenas após revisão do currículo e
obtenção de checkpoint Forge válido. Usar `training_readiness
--stage instruction --batch DIR PIN --initialize-from PATH PIN`
com a arquitetura exata e a mesma seleção/flags do comando de
treino da fase 11. Também aceita explicitamente scratch ou resume.
Depois comparar o checkpoint-base e o candidato pela fase 12.
Retenção/curvas em corpora reais e combinação de replay com novas
matérias serão objeto da próxima medição.

**Limitação para a meta de agente persistente:** o Transformer
padrão tem cerca de 36 mil parâmetros e contexto de 64 tokens de
bytes, não 64 palavras. O piloto usa ainda menos contexto. O
pretraining next-token aprende apenas fontes clean, não toda a
lógica de diagnóstico, reparo, planejamento e uso de ferramentas.
Datasets efetivamente instrucionais de código, tarefas multi-arquivo,
contexto maior ou recuperação de contexto, avaliação de execução,
fila persistente, estado/histórico externo, oráculos e limites de
autorização continuam necessários para um sistema que trabalha por
horas/dias em projetos. Isso não é bloqueio do primeiro piloto.
Não aumentar contexto/capacidade sem medir tempo, RAM e
qualidade no Xeon sem AVX; não prometer um assistente geral com
os pesos atuais.

Teste: `python -m unittest tools.a7_code_learning.tests.test_learning_readiness`.
Inclui fixtures Forge com provas simuladas, transferência e recusa
de lote/checkpoint inválidos; não é a verificação física na VPS.

### Perfis de frameworks: Angular, Flask, REST, Node.js e Jinja2

Os cinco perfis Forge abaixo não adicionam linguagens ao vocabulário do
modelo. Os registros continuam classificados como TypeScript, Python ou
JavaScript, com o perfil salvo no manifesto e na evidência. Cada perfil
tem seis famílias originais (duas por partição), com fontes corretas,
erros de sintaxe e mutações de comportamento. São **18 exemplos por
variante por perfil**; variar parâmetros não cria novas famílias.

| `--profile` | Linguagem | Verificação de comportamento |
| --- | --- | --- |
| `angular` | TypeScript | Angular 22, compilação AOT com `strictTemplates` e teste de componentes/providers em Node.js; não é um teste visual de navegador. |
| `flask` | Python | Flask real com cliente de testes, sem porta ou servidor público. |
| `rest-api` | JavaScript | Contratos de método, status e JSON com Request/Response em memória, sem rede. |
| `nodejs` | JavaScript | APIs nativas do Node.js, incluindo buffers, streams e eventos. |
| `jinja2` | Python | Renderização real de templates Jinja2 incorporados à fonte Python. |

O perfil Angular exige as permissões separadas `angular.compile` e
`angular.behavior` (concedidas apenas pela CLI para esse perfil). As
outras quatro reutilizam o verificador da linguagem-base e só aceitam
código 42 para a mutação semântica; erro de importação, timeout e
dependência indisponível não são evidência de defeito no exemplo.
O processo do Angular usa configuração fixa do verificador, sem plugins
ou argumentos vindos do exemplo. Nenhum perfil inicia treino.

A imagem opcional `tools/a7_code_learning/framework_image` instala Node.js,
Angular e as bibliotecas Python em uma imagem separada para inspeção.
Construa-a fora das execuções ativas; revise e forneça ao Forge o
**ID imutável** da imagem, sem instalar ferramentas na VPS principal.
Exemplo de piloto explícito, com aprovação e revisão fornecidas:

```sh
python -m tools.a7_code_learning.dataset_forge ./lote-angular \
  --profile angular --variants 1 --revision "$REV" --approval "$APROVACAO" \
  --image "$IMAGEM_VALIDADA" --memory-mib 768 --cpus 1 --pids 64 \
  --tmpfs-mib 128 --timeout 60
```

O validador já monta apenas a cópia de trabalho em leitura, sem rede.
A aprovação da imagem e a homologação do lote na VPS são separadas dos
testes locais. Antes de unir perfis ou usar checkpoints, reaplique o
gate do Corpus à união; conteúdo repetido entre partições é rejeitado.

### Currículo pt-BR complementar: navegação web e criptografia

Perfis fixos de instruções e diálogos, independentes do Forge de código:

| Perfil | Treino | Validação | Teste |
| --- | ---: | ---: | ---: |
| `web-navigation` | 6 | 5 | 5 |
| `cryptography` | 4 | 4 | 4 |
| `operational` (união) | 10 | 9 | 9 |

A navegação usa observações fictícias: documentação e fontes oficiais,
versões, páginas dinâmicas, localizadores por papel/nome, verificação de estado
e limites de login e autorização. Não acessa sites nem executa ações. A
criptografia cobre integridade, autenticação e assinaturas com bibliotecas,
incluindo testes locais de vetores públicos [RFC 4231](https://www.rfc-editor.org/rfc/rfc4231.html).
Não há chaves reais nem algoritmos criptográficos novos.

```sh
python -m tools.a7_code_learning.curriculum \
  --profile operational --variants 1 --output ./curriculo-operacional \
  --license CC0-1.0 --reviewer "$REVISOR"
```

Os perfis são feitos de casos autorados. Não aceitam multiplicação por
variantes; `complete` mantém sua composição anterior. Use o perfil combinado
**ou** os dois separados, não ambos na mesma ingestão. Lotes precisam
de revisão humana e pin para o treinador aceitar. Os canários independentes
`python -m tools.a7_code_learning.operational_eval --checkpoint "$PESOS" --pin "$PIN"`
só medem decisões em texto; registram contexto insuficiente e não executam
respostas. Isso não valida navegação real nem inicia treino.

Veja o [plano de projetos completos](../../docs/A7_CURRICULO_PROJETOS_COMPLETOS.md)
para a sequência de 5 → 10 → 25 → 50 → 100 arquivos.

### `project5`: primeiro projeto de inventário com cinco arquivos

Novo perfil opt-in de projetos Python da biblioteca padrão. Cada caso
contém requisito em Markdown, adaptador, regras de domínio, persistência
local e testes visíveis. Três famílias são reservadas integralmente por
partição: reserva (treino), reposição com diário (validação) e transferência
(teste). Cada variante produz seis registros no total: três referências
corretas e três mutações funcionais. A mutação precisa compilar e produzir
a divergência prevista no teste independente; timeout, erro de importação
ou falha de infraestrutura bloqueia a exportação.

O oráculo não aparece nos cinco arquivos de entrada nem no patch; o
resultante `evidence.jsonl` fica separado para o verificador e não deve
ser usado como enunciado. A finalidade é diagnóstico e reparo supervisionado.
O pretraining de próximos tokens continua pegando apenas fontes válidas;
exportar este corpus não ensina automaticamente o modelo a corrigir projetos.

```sh
python -m tools.a7_code_learning.dataset_forge ./lote-inventario \
  --profile project5 --allow-project-behavior --variants 1 \
  --revision "$REV" --approval "$APROVACAO" --image "$IMAGEM_VALIDADA" \
  --memory-mib 256 --cpus 1 --pids 32 --tmpfs-mib 32 --timeout 45
```

`project5_rehearsal` ensaia a retomada sem modelo: `prepare` reproduz
a falha e para com um checkpoint fixado a requisito, código, oráculo,
revisão e imagem. `resume` recebe o pin e verifica o reparo **de referência**
na cópia isolada, sem reexecutar a etapa inicial. Uma tentativa que foi
interrompida deixa um recibo de reserva e exige inspeção, não nova execução
automática. Use Gerenciador Docker não-root e imagem Python já revisada.

```sh
python -m tools.a7_code_learning.project5_rehearsal --stage prepare \
  --directory ./ensaio-inventario --family reserve --revision "$REV" --image "$IMAGEM_VALIDADA"
python -m tools.a7_code_learning.project5_rehearsal --stage resume \
  --directory ./ensaio-inventario --family reserve --revision "$REV" --image "$IMAGEM_VALIDADA" \
  --checkpoint-pin "$PIN_DO_PREPARE"
```

É um teste do corpus, da validação e da retomada. Ainda falta comparar
propostas de um modelo com a referência em projetos inéditos; nada aqui
publica código gerado, inicia treino ou promove pesos.

### Expansão progressiva do Transformer

`model_growth` cria um novo checkpoint Forge LM ou instruction tuning
a partir de um checkpoint treinado e seu pin externo. Não executa updates.
O modelo padrão com 36.035 parâmetros (width 32, contexto 64, hidden 64,
duas camadas) passa a 57.059 com os valores abaixo. Os argumentos são
totais desejados, não incrementos. Omitir um deles conserva seu valor.

```sh
OPENBLAS_NUM_THREADS=1 python -m tools.a7_code_learning.model_growth \
  --checkpoint "$CHECKPOINT" --pin "$PIN" --layers 3 --hidden 128 \
  --output "$NEW_CHECKPOINT"
```

Guarde o JSON de saída com os pins de origem e destino. A migração
preserva pesos, momentos do Adam, passo global, cursor e contrato de
dados. Novas posições dos momentos começam em zero e usam o passo
global existente para correção de viés. As saídas residuais dos novos
blocos e os pesos de saída dos novos neurônios começam zerados.
Assim a expansão mantém inicialmente a função aprendida, com possíveis
diferenças de arredondamento. O comando compara logits em quatro entradas
antes de salvar. Isso não demonstra retenção depois de novos updates.

Para continuar, use o mesmo treinador, lotes e opções da origem com
`--resume "$NEW_CHECKPOINT" "$NEW_PIN"`, os novos valores de
`--layers` e `--hidden` e um diretório de treino novo. Reexecute
o preflight com essas opções para verificar dados e cursor. A comparação
da fase 12 exige arquitetura igual, portanto use o checkpoint expandido
antes e depois do treino nessa comparação. A migração não altera width,
heads, contexto ou tokenizador. Não aceita arquivos de pesos avulsos,
classificadores ou reduções. Os limites originais e locais se aplicam.
A leitura e a saída têm limite padrão de 128 MiB cada. A RAM de pico
pode ser várias vezes maior devido às cópias e à serialização JSON.

Teste com `python -m unittest tools.a7_code_learning.tests.test_model_growth`.

### Salto direto para 2 milhões de parâmetros e continuação na CPU

O comando abaixo valida o checkpoint e os lotes originais, expande o
Transformer, salva uma cópia imutável antes de qualquer update e treina
100 passos adicionais. Use o Python e a versão NumPy da campanha original.
Use o checkpoint e pin do piloto advanced-112 ou os de outro Transformer
Forge LM / instruction tuning. O pin do lote é o do manifesto. Repita
`--batch` para cada lote se a campanha original usou vários. Não use
arquivos avulsos de pesos nem um classificador. Escolha uma pasta nova
em armazenamento privado persistente e execute a partir da raiz do checkout.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u -m tools.a7_code_learning.million_training \
  --resume "$CHECKPOINT" "$CHECKPOINT_PIN" --batch "$BATCH_DIR" "$BATCH_PIN" \
  --output "$NEW_RUN" --steps 100 --checkpoint-every 50 --eval-batches 8
```

Sem `--steps`, só expande. Para continuar a partir de um checkpoint,
informe o arquivo e o pin do respectivo recibo `.receipt.json`, outra
pasta e os passos adicionais. Um modelo já expandido retoma diretamente.
Dados, ordem de treino, cursor, cabeças e contexto permanecem os da origem.

A campanha de 2 milhões mede a perda inicial e reavalia a cada salvamento
(padrão de 50 passos), inclusive no último intervalo parcial. A amostra é
fixa por campanha. Cada linguagem ou matéria recebe até oito minibatches
por padrão, alternando famílias com janelas ordenadas por hash e semente.
O relatório mostra janelas disponíveis e selecionadas, famílias ausentes e
a assinatura da seleção. Se faltar uma família presente na validação, a
campanha recusa a comparação antes de atualizar pesos. Aumente
`--eval-batches` ou use `--full-validation` para percorrer toda a validação.
Reavalie o checkpoint antigo com a nova amostra antes de comparar perdas
históricas. O conjunto de teste permanece reservado.

- A taxa inicial vem do checkpoint, salvo ajuste explícito com `--lr`.
  Se a perda agregada não cair mais de `--min-delta` (0,001) desde a
  última melhora significativa, a taxa é multiplicada por `--lr-factor`
  (0,5). Na terceira avaliação consecutiva sem essa melhora a campanha
  para (`--patience 3`, mínimo 2). A taxa fica salva no Adam. Uma nova
  execução reinicia a contagem e toma o checkpoint fornecido como base.
- `--weight-decay` aplica regularização desacoplada às matrizes. O padrão
  é zero e o valor deve ser informado novamente a cada execução.
- Cada novo checkpoint de treino recebe um arquivo `.validation.json`.
  Ao fim, `best.json` indica o caminho e o pin da menor perda observada,
  inclusive a inicial. Preserve o arquivo apontado. Em caso de empate vale
  o mais antigo. Não há promoção automática.
- `report.json` inclui passos pedidos e executados, histórico, taxas,
  contagem de gradientes limitados e normas por bloco após o corte.
  A menor perda ainda exige verificação funcional em projetos inéditos.

Teste sem atualizar pesos com
`python -m unittest tools.a7_code_learning.tests.test_validation_control`.

O perfil fixa largura 128, cinco blocos e hidden 1280. São 2.049.155
parâmetros com contexto 32 e 2.053.251 com contexto 64. Exige largura
original divisora de 128, até cinco blocos e hidden máximo de 1280.
Os canais residuais são repetidos, preservando médias e variâncias da
LayerNorm. Q e K são reescalados para manter os escores por cabeça.
Os pesos de entrada repetidos são divididos pelo fator de replicação.
Os dois momentos Adam são transformados pelas escalas dos gradientes
sob simetria inicial. Novas unidades e blocos têm projeções de saída
zeradas e entradas aleatórias. Verifica logits em quatro entradas e no
próximo minibatch antes de salvar. Os ganhos após continuar o treino
precisam ser avaliados em tarefas inéditas.

Este comando usa limites locais de 2.200.000 parâmetros, 16.777.216
elementos de trabalho e leitura de 256 MiB por checkpoint. Para o
chat use `forge_lm_inference --checkpoint PATH --pin PIN --chat
--max-parameters 2200000 --max-work-elements 16777216 --max-checkpoint-mib 256`.
Os outros comandos conservam seus limites padrão. Reserve 256 MiB
livres por checkpoint previsto, além do espaço dos índices, logs e
recibos. A serialização JSON pode dominar a duração de treinos curtos.
Não há promoção automática. Teste com
`python -m unittest tools.a7_code_learning.tests.test_million_training`.


## Fila permanente de pilotos CPU

[Supervisor systemd e runbook](automation/README.md): fila local pinada, readiness, segmentos de 25 steps, retomada, logs persistentes, avaliação numérica e limites. Independente do Painel e do Dot; sem produção/promoção automática.

## Lote diverso v1

[Gerador independente, auditoria dos 100 mil pares e avaliação por família](diversidade/README.md). Sem treino ou substituição dos lotes anteriores.

## Expansão opcional A7 1B

Perfil independente do modelo padrão. 1.000.012.291 parâmetros NumPy float64,
40 blocos, largura 1408, 4 cabeças, MLP 6048 e contexto de 64 bytes.
A partir de um A7_WEIGHTS_ONLY_V1 gzip compatível (piloto 128/4/1280/5),
repete canais com reescala e inicializa em zero as projeções de saída adicionais.
A simetria inicial preserva as previsões. Não aumenta conhecimento por si só.
Sem Adam antigo, atualização, promoção ou mudança no Colab.

```sh
python -m tools.a7_code_learning.billion
python -m tools.a7_code_learning.billion --source pesos.json.gz --output A7-1B-seeded.zip
python -m tools.a7_code_learning.billion --verify A7-1B-seeded.zip
python -m unittest tools.a7_code_learning.tests.test_billion
```

A7_1B_SEEDED_V1 inclui pesos privados originais, configuração, semente,
versão NumPy e hashes dos tensores expandidos. Tratar o ZIP como privado.
Verificação bloco a bloco compara logits de um prompt com o original e
recalcula hashes. Usar a mesma versão do código e NumPy (teste em 2.3.5).
Não é um checkpoint de treino. Não usar o leitor JSON legado neste ZIP.

Em máquina com memória suficiente, a função
`billion.materialize(path, weight_budget_bytes=8_000_098_328)`
reconstrói um CausalLanguageModel treinável e confere os hashes.
O orçamento é uma declaração do chamador apenas para pesos, não mede RAM livre.
Planejar folga para cópias temporárias. Só pesos, gradientes e dois momentos Adam
somam cerca de 32 GB, fora ativações, temporários e serialização.
Não materializar na VPS de 4 GB. Não há integração automática com o treinador 2M.

## A7 25M

Perfil independente de 24.993.539 parâmetros (512 canais, 4 cabeças, 8 blocos,
MLP 1984, contexto 64). Usa os pesos originais dentro do pacote 1B sem materializar
1B. Alternativamente use --source com o gzip A7_WEIGHTS_ONLY_V1 do piloto.
Não importa mudanças posteriores à expansão 1B. Nenhum treino ou promoção.

```sh
python -m tools.a7_code_learning.twenty_five_million --seeded A7-1B-seeded.zip --output A7-25M.npz
python -m unittest tools.a7_code_learning.tests.test_twenty_five_million
```

O NPZ privado contém os tensores completos em float64, sem otimizador.
Para inferência em Python, use `from tools.a7_code_learning import twenty_five_million`
e `model = twenty_five_million.load("A7-25M.npz")`. A carga requer um arquivo confiável.
O leitor de checkpoints JSON e o notebook 2M não carregam esse formato diretamente.
Os pesos ocupam 199.948.312 bytes. Com gradientes e dois momentos Adam o mínimo
teórico é de 0,80 GB antes de ativações, cópias e temporários.
O pico real de RAM durante o treinamento precisa ser medido.
