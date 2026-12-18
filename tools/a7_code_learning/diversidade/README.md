# A7 diverso v1 — candidato bruto

Gerar em um arquivo novo a partir da raiz do Forge. Nenhuma etapa exige compilador.

```sh
python -m tools.a7_code_learning.diversidade.gerar A7-diverso-v1.zip
python -m tools.a7_code_learning.diversidade.auditar A7-diverso-v1.zip
python -m unittest tools.a7_code_learning.diversidade.test_lote
```

O ZIP inclui três JSONL gzip com input/target, stage, track, language, family, split e id.
Selecionar stage na ordem portugues, matematica, programacao. Para o modelo, usar só input
e target de treino. Não incluir gabaritos, validação ou teste no treino. O notebook antigo
fixa contagens, hashes e perfis do lote anterior. Este arquivo não é intercambiável com ele.
Não há promoção, integração ao treinador ou execução no Colab.

## Medição anterior à curadoria

Aplicar auditar ao A7-lote-misto-100k-bruto.zip (SHA-256
cdf427fced1251d94e9e9b02327523297d75b55df9266a81bca1cc53f5609068).
O manifesto indica 594966f0db3ca58c0f8b371bd60065e33315999a. Os hashes dos três arquivos conferem.
Padrão = input e target concatenados com NUL, substituindo cada sequência de dígitos ASCII por #.
Não se normalizaram nomes, espaços ou operadores. Isso mede variação textual e pode colapsar
constantes significativas. Não prova equivalência semântica nem explica sozinho o desempenho.

Há 99.794 ocorrências além da primeira por padrão, zero pares idênticos e zero famílias
declaradas compartilhadas entre divisões. As 452 entradas com múltiplos alvos afetam
82.240 linhas. Por exemplo, as 4.000 entradas de Go dão só package main após o pedido
de completar o trecho. Entre as saídas há multiplicação por 584 e contagem acima de 197.
Em português, pacotes com 574 e 473 folhas ilustram o mesmo pedido de duplicação.
As outras duas famílias são subtrair caixas e dividir lápis.

```text
perfil linhas famílias pares padrões entradas ambíguas afetadas famílias_cruzadas padrões_cruzados
total 100000 174 100000 206 18212 452 82240 0 0
advanced 4000 30 4000 30 388 28 3640 0 0
angular 4000 6 4000 6 5 5 4000 0 0
assembly 4000 6 4000 6 1 1 4000 0 0
bash 4000 6 4000 6 2003 3 2000 0 0
c 4000 6 4000 11 11 11 4000 0 0
cpp 4000 6 4000 7 7 7 4000 0 0
csharp 4000 6 4000 12 11 11 4000 0 0
css 4000 6 4000 10 2119 319 2200 0 0
flask 4000 6 4000 6 5 5 4000 0 0
go 4000 6 4000 6 1 1 4000 0 0
html 4000 6 4000 11 4000 0 0 0 0
java 4000 6 4000 6 1 1 4000 0 0
javascript 4000 6 4000 6 6 6 4000 0 0
jinja2 4000 6 4000 6 5 5 4000 0 0
lua 4000 6 4000 6 5 5 4000 0 0
nodejs 4000 6 4000 6 6 6 4000 0 0
pascal 4000 6 4000 6 1 1 4000 0 0
php 4000 6 4000 6 1 1 4000 0 0
portugues 2000 3 2000 3 2000 0 0 0 0
powershell 4000 6 4000 12 1610 10 2400 0 0
rest-api 4000 6 4000 6 6 6 4000 0 0
ruby 4000 6 4000 6 3 3 4000 0 0
rust 4000 6 4000 11 11 11 4000 0 0
sql 4000 6 4000 6 4000 0 0 0 0
swift 4000 6 4000 6 6 6 4000 0 0
windows 2000 3 2000 3 2000 0 0 0 0
```

## Candidato

O original fica intacto. O novo gerador descarta a expansão numérica em massa e os
prefixos ambíguos. Para cada uma das 183 famílias de origem do Forge, usa um caso de
reparo, exigência explícita e o oráculo original. Os perfis cumulativos são lidos do mais
restrito ao mais amplo sem duplicar fontes. A primeira chave de cada linha de requisitos
após a divisão agrupa tarefas equivalentes entre linguagens. Há mais 30 pedidos de
autoria ou comandos, incluindo Windows em PowerShell. Conversas e matemática são
escritas separadamente. Exemplo de autoria em Go: pico deve detectar um máximo local
estrito com dois vizinhos ou devolver -1. Em português, a conversa sobre carteira
e mala exige recuperar o local correto.

As famílias novas são grupos editoriais globais, diferentes dos rótulos antigos por linguagem.
Não somar famílias por linguagem. Foram verificados 271 pares, 271 entradas, 271 padrões,
nenhuma colisão de família ou padrão entre divisões. A verificação automática não detecta
toda paráfrase. 135/57/79 linhas e 73/32/43 famílias em treino/validação/teste.

```text
grupo exemplos famílias treino validação teste
matematica 23 20 15 4 4
matematica/pt-BR 23 20 15 4 4
perfil/advanced 17 11 12 1 4
perfil/angular 6 6 3 1 2
perfil/assembly 7 7 3 1 3
perfil/bash 7 7 3 2 2
perfil/c 7 7 3 2 2
perfil/chains 6 3 2 2 2
perfil/cpp 7 7 4 1 2
perfil/csharp 7 7 4 1 2
perfil/css 7 7 3 2 2
perfil/expanded 12 6 4 4 4
perfil/flask 6 6 2 2 2
perfil/go 8 8 4 1 3
perfil/html 7 7 3 2 2
perfil/java 7 7 4 1 2
perfil/javascript 8 8 3 2 3
perfil/jinja2 6 6 2 1 3
perfil/lua 7 7 3 2 2
perfil/matematica 23 20 15 4 4
perfil/nodejs 6 6 1 2 3
perfil/pascal 7 7 4 1 2
perfil/php 7 7 4 1 2
perfil/pilot 6 3 2 2 2
perfil/portugues 35 16 23 6 6
perfil/powershell 7 7 3 2 2
perfil/project5 3 3 1 1 1
perfil/projects 6 3 2 2 2
perfil/rest-api 6 6 2 2 2
perfil/ruby 7 7 4 1 2
perfil/rust 8 8 4 1 3
perfil/sql 8 8 4 1 3
perfil/swift 7 7 3 2 2
perfil/windows 3 3 1 1 1
portugues 35 16 23 6 6
portugues/pt-BR 35 16 23 6 6
programacao 213 112 97 47 69
programacao/assembly 7 7 3 1 3
programacao/bash 7 7 3 2 2
programacao/c 7 7 3 2 2
programacao/cpp 7 7 4 1 2
programacao/csharp 7 7 4 1 2
programacao/css 7 7 3 2 2
programacao/go 8 8 4 1 3
programacao/html 7 7 3 2 2
programacao/java 7 7 4 1 2
programacao/javascript 20 20 6 6 8
programacao/lua 7 7 3 2 2
programacao/pascal 7 7 4 1 2
programacao/php 7 7 4 1 2
programacao/powershell 10 10 4 3 3
programacao/python 39 38 16 10 13
programacao/ruby 7 7 4 1 2
programacao/rust 8 8 4 1 3
programacao/sql 8 8 4 1 3
programacao/swift 7 7 3 2 2
programacao/typescript 29 28 14 6 9
```

## Avaliação após congelar o modelo

Usar perguntas-teste.jsonl como entrada cega e juntar por id aos critérios só depois
da geração. A divisão de validação serve para escolhas de configuração. Não selecionar
checkpoints pelo teste. Comparar os mesmos prompts sob as mesmas condições, relatando
acertos/total e média das taxas por família por etapa. Um teste pequeno é exploratório.

* Diálogo: exigir o critério semântico da linha, resposta natural e coerente com o contexto,
  sem inventar fatos. Aceitar paráfrases. Registrar a decisão humana por resposta.
* Matemática: comparar o resultado final por equivalência numérica, exigindo unidade
  quando aplicável e justificativa coerente. Procurar o número em qualquer trecho não basta.
* Código: aprovar só quando todos os casos passam, inclusive os limites. Para kind=cases,
  cada par contém entrada (argumentos em JS, argumento único em Python) e saída.
  Para behavior, os critérios descrevem cenários para uma bancada futura. Para forge,
  usar o adaptador de origem e oracle, inclusive nos projetos JSON. Executar respostas
  apenas em sandbox isolada. Relatar casos sem ambiente como não avaliados.
* Separar reparo de autoria. As famílias de reparo derivam de geradores já disponíveis
  ao modelo antigo. Para sondar novidade priorizar parenteses, intercalar,
  intervalos-adjacentes, pico, ranking e soma-segura. A retenção é relativa ao novo
  treino. Não há garantia sobre toda exposição anterior do checkpoint do Colab.

Verificação local parcial das referências: 15 Python básicos, 6 JavaScript, 6 Node.js,
6 REST, 6 SQL e 3 conjuntos novos de casos (blocos, valido e alternar). Sem homologação
das outras soluções, sem execução de respostas do A7. O teste de contrato é estrutural.

## Diagnóstico da janela e de uma operação

O treinador nativo de instruções e a checagem de prontidão informam
`context_coverage` por divisão e assunto.
Se uma janela corta bytes da mensagem atual do usuário, o CLI também emite
`instruction_user_text_truncated` em stderr. Use `--reject-truncated-prompts`
para bloquear o treino antes de criar a saída. O modo padrão preserva as janelas,
a compatibilidade com checkpoints e a configuração do modelo. Como cada token
representa um byte UTF-8, 64 tokens não equivalem a 64 caracteres.

Para um controle sintético em CPU, sem usar nem exportar pesos de produção:

```sh
python -m tools.a7_code_learning.learning_probe --operation double --steps 100 --lr 0.003
```

O controle usa somente a operação de dobrar uma variável e mantém nomes separados
no treino, desenvolvimento e teste. Ele mede a geração, não executa código gerado,
e usa um modelo pequeno iniciado do zero; não é uma avaliação dos pesos do A7 de
dois milhões.
