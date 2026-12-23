# Antes de agosto de 2026

[Índice](README.md) · [Registro de revisões](12-revisoes-ate-julho.csv) · [Terranium em agosto](05-terranium.md)

A fonte mais antiga localizada sobre jogos é uma configuração gráfica de novembro de 2024. Em abril de 2026 há código de gerenciamento de jogos DOS. Esses registros ampliam a história técnica da Softdown. A ligação direta dessas ferramentas com o desenvolvimento do Terranium permanece em aberto.

## 22 de novembro de 2024 · StartPCGame

Às 22h52 de Brasília, o [commit 411c087](https://github.com/Softdown-prog/StartPCGame-Scripts/commit/411c08733500f130f01def6c872c0c784e0bc988) registra um perfil de qualidade para Cities: Skylines 2. O arquivo declara resolução dinâmica com escala mínima 0,5 e filtro EdgeAdaptiveScaling. Também desliga o antialiasing e as nuvens volumétricas.

O registro permite identificar quais parâmetros foram ajustados. Faltam comparações de taxa de quadros, hardware e consumo para quantificar um eventual ganho. A data UTC aparece como 23/11, pois a gravação ocorreu às 01h52 UTC.

## 7 de junho de 2025 e 26 de abril de 2026 · DOSBox

O histórico do repositório Softdown-prog começa com [envios de junho](https://github.com/Softdown-prog/Softdown-prog/commit/41b81c2de8158102ce566f2f5372f8def2bbba43). Entre as sete revisões consultadas, a primeira árvore com [dosbox_manager.py](https://github.com/Softdown-prog/Softdown-prog/blob/7c35a9b4f19c9a32103bbfb7ea58e80bda570f7b/dosbox_manager.py) é a de 26/04 às 04h52. O módulo organiza perfis em JSON, inclui operações para cadastrar, alterar e remover jogos e contém uma função de execução por perfil.

Às 04h54, a [revisão seguinte](https://github.com/Softdown-prog/Softdown-prog/commit/f40691e9c4a6eabf73e2b77875fe6508d8b4fa52) removeu o ZIP do launcher. O módulo Python permaneceu com o mesmo identificador de conteúdo. Esse exemplo mostra por que é preciso consultar a árvore, além de ler o título do commit. Os horários registram envios, sem indicar quanto durou a sessão.

## Junho e julho de 2026 · Ferramentas adjacentes

Os registros de [saas-landing](https://github.com/Softdown-prog/saas-landing/commit/3d569443a736699b3ddc413c4addccba357c407a) e [landing_page](https://github.com/Softdown-prog/landing_page/commit/596d509aedd827eb75ffa7d1abe3caa970f07ea9) documentam trabalho em páginas web. Em 24/07, [Ollama-Solaris_code](https://github.com/Softdown-prog/Ollama-Solaris_code/commit/020b9d629a4902b1d4d844ecd0aba2558533f38f) continha apenas um README com o nome do projeto. Não há nessa revisão código para demonstrar treinamento ou integração de IA a jogos.

## Cobertura do levantamento

A consulta usou o limite inclusivo de 31/07/2026 às 23h59min59s de Brasília. Foram consultados 32 repositórios acessíveis. IA-studio retornou repositório vazio. Nove branches padrão apresentaram histórico até o corte. O CSV usa a data do committer, que pode diferir da autoria. Cada entrada aponta à revisão integral.

| Repositório | Branch padrão | Adicionais em outras branches |
|---|---:|---:|
| Softdown-prog | 7 | 0 |
| StartPCGame-Scripts | 1 | 0 |
| skills-github-pages | 3 | 5 |
| Analisadorpro-saas | 11 | 0 |
| Cpy | 6 | 0 |
| Shop-template- | 3 | 2 |
| saas-landing | 7 | 1 |
| landing_page | 4 | 0 |
| Ollama-Solaris_code | 1 | 0 |
| **Total** | **43** | **8** |

A segunda passagem percorreu as branches adicionais dos nove repositórios com resultados. Cada revisão adicional ficou fora da lista da branch padrão. A cobertura não inclui todas as branches dos demais projetos. Os 51 registros incluem sites, exercícios e manutenção para permitir auditoria do recorte. Eles não representam 51 experimentos de jogos.

## Conversas ainda sem data verificável

As buscas por jogos antes de agosto, pelas ferramentas de 2024 e 2025 e pelos nomes dos projetos de junho e julho não recuperaram sessões contemporâneas datadas. A lembrança posterior do trabalho durante os meses de chuva permanece como relato do autor. Não se pode atribuir uma madrugada específica, um teste de GPU ou uma falha do celular a esses commits com os dados disponíveis.
