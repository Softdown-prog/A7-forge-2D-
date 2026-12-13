# Ensaios de programação · 13/12/2026

Linux x86_64, Python 3.12.14, NumPy 2.3.5, Node 24.22.3, TypeScript 5.8.3,
Git 2.56.1 e GCC 14.2.0. Os comandos estão no [README](README.md).
Os resultados não autorizam promoção. Somente dados sintéticos originais.

## Otimização e retomada

[15 campanhas mínimas](evidence/pilots.json), executadas em 8a2ca075e75d98e31952f067244028c442c7e5e7.
MLP com 128 entradas, 24 unidades ocultas, semente 42, lote 8, taxa 0,12 e
momento 0,8. Dois passos de otimização por classificador, 20 no gerador.
Cada execução contínua foi comparada a duas etapas com restauração de
checkpoint. Os 15 casos mudaram os pesos e reproduziram parâmetros,
velocidade do otimizador, RNG e histórico de qualidade. Inferência por
artefato exportado, sem estado de otimização. Recursos das linhas do
piloto cobrem somente a última época retomada.

| Especialidade | Acertos retidos |
|---|---|
| Classificação Python | 2/2 |
| Classificação TypeScript, JS, C, C++, Rust, Go, Java, C#, SQL, PHP e Ruby | 1/2 cada |
| Seleção conjunta Python e TS | 2/4 |
| Diagnóstico conjunto Python e TS | 2/4 |
| Geração de arquivo corrigido por caracteres | 0/2 com duas abstenções |

O rótulo sintético de erro usa uma mutação simples. Os grupos retidos
diferem dos grupos de treino, mas são minúsculos. Não há evidência para
escolher entre modelo compartilhado e especialistas em projetos reais.

## Benchmark v1

[Relatório com evidências](evidence/benchmark.json) sobre a mesma revisão.
Docker rootless 29.9.2 com imagem descartável local de Python 3.13, Node
e TS. Foram 17 entradas únicas, 34 verificações em contêineres, seis casos
de avaliação, quatro falhas e dois controles válidos. O classificador
deste ensaio recebeu 12 épocas, lote 3 e limiar de decisão 0,35.

| Método | Ferramenta | Presença de erro | Diagnóstico | Candidatos que compilaram | Comportamento aprovado | Falhas resolvidas | Pendências |
|---|---|---|---|---|---|---|---|
| Regras | 6/6 | 6/6 | 6/6 | 8/8 | 4/8 | 4/4 | 0 |
| Recuperação | 6/6 | 4/6 | 2/6 | 4/7 | 2/7 | 2/4 | 2 |
| Modelo | 6/6 | 5/6 | 3/6 | 7/10 | 3/10 | 3/4 | 1 |

Todas as abordagens deixaram os dois controles intactos. Não houve regressão
observada ou intervenção humana durante a bateria. A recuperação também se
absteve em um caso com defeito. A coluna de pendências representa falhas sem
solução única. Um reparo é contado quando há um candidato com todas as
verificações aprovadas. A mesma hipótese pode servir a mais de um método.

Para Python foram duas falhas corrigidas pelas regras, zero pela recuperação
e uma pelo modelo. Para TS todos corrigiram as duas falhas. O modelo se
absteve na classificação do controle TS. As propostas são determinísticas.
A recuperação usa o histórico sintético rotulado, sem consultar a memória
de projetos privados. A regra observa o diagnóstico e o desfecho dos testes.
O teste de comportamento cobre somente os exemplos especificados.

Tempo total de 35,393 s, CPU de 0,629 s e RSS máximo de 27.008 KiB do
coordenador. A medição não inclui CPU e RSS internos dos contêineres.
O tempo de decisão depende do cache e inclui preparação de recursos.
A primeira execução exploratória teve os mesmos totais de qualidade.

## Compiladores

[Verificações por caso](evidence/compiler-gate.json) com o código do
compiler_gate publicado em 36af2d1. Python, TS, JS e SQL passaram nos
24 casos na imagem 6339aeda. C e C++ tiveram seis falsos negativos na
primeira imagem por falta de stdc-predef.h. Na segunda, 53670ab8,
faltou liblto_plugin.so e os seis positivos voltaram a falhar. Após incluir
ambos os arquivos locais, os 12 casos C e C++ passaram em b00bd185.
As imagens foram montadas com binários e bibliotecas locais e os IDs
completos constam dos registros. Não são a imagem oficial do projeto.

Rust, Go, Java, C#, PHP e Ruby ainda requerem imagens com os compiladores
indicados. O executável chamado go neste host não é o compilador Go.
Houve 157 testes locais aprovados na verificação conjunta (57 ambiente,
82 operador, 3 Solaris e 15 aprendizado), zero falhas e zero ignorados.
A suíte integrada usa transporte simulado nas fixtures. As verificações
Docker mencionadas acima foram executadas separadamente.

## Limites de uso

O índice de experiências exige administração local confiável e revogação
não retroativa. O agendamento de planos existente opera com os adaptadores
originais. As hipóteses novas e os modelos oferecem APIs de análise sem
permissão de alteração. Refatorações são lexicais e a escolha de dependência
ou instalação continua exigindo decisão externa. Ainda faltam ensaios
de comportamento de projetos completos, isolamento contra código hostil
nos testes de laboratório, recuperação de órfãos desses ensaios, validação
em outras arquiteturas, avaliação de geração além da reprodução exata
e campanhas com corpus independente aprovado.
