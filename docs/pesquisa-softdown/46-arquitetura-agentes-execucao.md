# 46 — Arquitetura de agentes e execução supervisionada: A7 Operator Engine e Voyager

**Registro:** 24/12/2026 (BRT) · [Índice](README.md) · complemento a [04 — Operador](04-operador.md), [17 — Cronologia](17-comparacao-openai-2026.md) e [45 — Matemática e física](45-matematica-fisica-gpt-ada.md).

## Método e escopo

Consultou-se o histórico por caminho `tools/a7_operator_engine` via API GitHub (26 revisões retornadas). Seis objetos Git selecionados foram conferidos por SHA e diff. Parte dos componentes já está descrita no capítulo 04; este texto individualiza as revisões históricas e faz uma comparação mais delimitada. Não se afirma que os seis SHAs estejam ausentes de todos os demais inventários. Não houve execução dos programas, dos testes, dos modelos, de serviços externos ou de CI.

Fontes externas: [Voyager](https://openai.com/index/voyager/) (seção Software engineering, anúncio de 21/12/2026); [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) (modo persistente, anúncio de 11/12/2026); [jillclimb](https://github.com/openai/jillclimb) (README público e testes selecionados na main, consulta em 24/12/2026). O anúncio de Astra antecede todos os seis commits abaixo. A data de Voyager não é data de início de desenvolvimento interno. A consulta API à árvore recursiva de jillclimb sofreu falha de transporte; a leitura externa ficou limitada às páginas públicas, sem fixação de SHA externo nesta rodada.

## 1. Cronologia da Softdown

| BRT | UTC | Alteração | Commit |
|---|---|---|---|
| 2026-12-12 18:26:22 | 2026-12-12T21:26:22Z | Plano autorizado e retomada | [`818c636ddf500cbd2e585a7983c2106e23bbe5d0`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) |
| 2026-12-13 18:05:40 | 2026-12-13T21:05:40Z | Recuperação de experiências auditadas | [`3bebf8efbef3c38be43523f7d868bbfaa42da41e`](https://github.com/Softdown-prog/A7-forge-2D-/commit/3bebf8efbef3c38be43523f7d868bbfaa42da41e) |
| 2026-12-15 21:33:49 | 2026-12-16T00:33:49Z | Sessão NPC persistente e revisão | [`2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc`](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc) |
| 2026-12-15 23:09:30 | 2026-12-16T02:09:30Z | Laboratório de falhas e recuperação | [`c222a0929ced1be39b5823d680ca4be82544ab6d`](https://github.com/Softdown-prog/A7-forge-2D-/commit/c222a0929ced1be39b5823d680ca4be82544ab6d) |
| 2026-12-15 23:21:36 | 2026-12-16T02:21:36Z | Correção supervisionada com regressão | [`f590846896cb56a08718e2da1bc5d0223b8fd6a7`](https://github.com/Softdown-prog/A7-forge-2D-/commit/f590846896cb56a08718e2da1bc5d0223b8fd6a7) |
| 2026-12-15 23:27:09 | 2026-12-16T02:27:09Z | Candidatos multiarquivo e memória de resultados | [`38eec6853c7d06af30dc8877055a0c46a318e964`](https://github.com/Softdown-prog/A7-forge-2D-/commit/38eec6853c7d06af30dc8877055a0c46a318e964) |

## 2. Fontes e trechos de implementação

### 1. Plano autorizado e retomada

Admissão de plano, checkpoints por etapa e separação de autorização de publicação.

Fonte: [`protocol.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py) — trecho recuperado no diff do commit.

```python
require(plan["schema"] == PLAN and plan["publication"] == "forbidden", "unsupported plan")
```

### 2. Recuperação de experiências auditadas

Recupera experiências por ferramenta/código de diagnóstico e regra, reavalia revisão. O retorno explicita que não houve validação de semelhança semântica nem autorização de correção ou treino.

Fonte: [`repair_recall.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/3bebf8efbef3c38be43523f7d868bbfaa42da41e/tools/a7_operator_engine/repair_recall.py) — trecho recuperado no diff do commit.

```python
            "method": "exact_tool_code_optional_rule_priority", "semantic_similarity_verified": False,
            "patch_authorized": False, "training_approved": False}
```

### 3. Sessão NPC persistente e revisão

SQLite privado por sessão, estado revisto por digest e transição de avanço/replanejamento. Guarda histórico por revisão.

Fonte: [`npc_session.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py) — trecho recuperado no diff do commit.

```python
            if expected != digest(state):
                raise ValueError("Review latest snapshot before proceeding")
            if command == "step" and state["status"] == "waiting":
                advance(state)
            elif command == "replan":
                revise(state, turns)
```

### 4. Laboratório de falhas e recuperação

Laboratório controlado: injeta falhas em cópias isoladas, restaura inputs fixados e compara recuperação com baseline. Não é teste de falhas arbitrárias em produção.

Fonte: [`npc_lab.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/c222a0929ced1be39b5823d680ca4be82544ab6d/tools/a7_operator_engine/npc_lab.py) — trecho recuperado no diff do commit.

```python
        check(state["status"] == "complete" and state["done"][0] == baseline,
              "Recovery incomplete")
```

### 5. Correção supervisionada com regressão

Executa verificações antes e depois de uma proposta restrita; registra teste previamente aprovado que passa a falhar e verifica integridade da origem.

Fonte: [`supervised_patch.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/f590846896cb56a08718e2da1bc5d0223b8fd6a7/tools/a7_operator_engine/supervised_patch.py) — trecho recuperado no diff do commit.

```python
            if result["exit"] and not report["baseline"][index]["exit"]:
                report["regressions"].append(index)
        require(manifest(snapshot(root)) == plan["snapshot"], "Original changed during checks")
```

### 6. Candidatos multiarquivo e memória de resultados

Memória SQLite de tentativas aceitas/rejeitadas; resultados exatos têm prioridade. Rede CPU pequena só ordena alternativas ainda não experimentadas. O diff também amplia avaliação de múltiplos arquivos.

Fonte: [`patch_batch.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/38eec6853c7d06af30dc8877055a0c46a318e964/tools/a7_operator_engine/patch_batch.py) — trecho recuperado no diff do commit.

```python
    # Exact outcomes take priority. The network only orders untried alternatives.
    model = None
    history = {k: v for k, v in history.items() if len(v[0]) == 10}
    if len(history) >= 4 and {y for _, y in history.values()} == {"passed", "rejected"}:
```

## 3. Evidência externa examinada

O anúncio Voyager relata agentes dividindo tarefas de um projeto de interpretador JavaScript e executando os testes. O engenheiro definiu design inicial, requisitos e seleção de testes. A publicação descreve cerca de 70 agentes simultâneos, em infraestrutura de grande escala. O exemplo é uma produção de software assistida por modelo, não uma descrição completa da arquitetura interna do agente GPT-Ada.

O README do projeto público jillclimb descreve interpretador Rust para JavaScript/WebAssembly com controle de recursos e persistência versionada de estado. Duas fontes externas concretas permitem diferenciar o significado dos mecanismos:

- [round_trip.rs](https://github.com/openai/jillclimb/blob/main/tests/suites/snapshot_examples/round_trip.rs): testes chamam `realm.snapshot` e `Realm::restore`, comparam a avaliação em instâncias original/restaurada, e verificam orçamento em exemplos de retomada. É estado de execução ECMAScript, não armazenamento de um plano de tarefas.
- [threads/test.rs](https://github.com/openai/jillclimb/blob/main/tests/suites/threads/test.rs): testes exercitam suspensão e nova concessão de execução por orçamento de fuel e verificam contadores de chamadas e consumo após conclusão. É controle de execução do interpretador, não journal SQLite de jobs.

Essas fontes são testes e documentação disponíveis publicamente, não o código interno do orquestrador GPT-Ada; a revisão não reproduz resultados de conformance declarados. O anúncio de Astra descreve trabalho de longa duração e uso de resultados intermediários para orientar novas tentativas.

## 4. Matriz de correspondências e diferenças

| Tema | Softdown: implementação verificada | OpenAI: comportamento descrito ou código público | Distinção |
|---|---|---|---|
| Decomposição de trabalho | Plano explícito e validado; operações autorizadas | Agentes dividem trabalho de engenharia segundo especificação | Um é protocolo explícito de tarefas, o outro é relato de coordenação por modelos. Não se conhece o esquema de planejamento interno do Ada. |
| Persistência e checkpoints | Journal e plano por etapa; sessão NPC em SQLite com digest | Astra trabalha por horas; jillclimb serializa estado do interpretador | Tempo de trabalho, retomar tarefas e restaurar memória ECMAScript são três mecanismos distintos. |
| Preservação de trabalho realizado | Histórico por revisão e retomada controlada | jillclimb suspende execução sem repetir chamadas completas | Correspondência de objetivo (evitar recomputação), com unidades de estado diferentes. |
| Limites e autorização | Recursos e permissões no plano; publicação proibida no contrato | jillclimb usa orçamento de fuel/memória e host controla I/O | Controle de processo e confiança em camada diferente; não se estabelece igualdade de sandbox. |
| Correção e validação | Baseline, candidato, regressões, proteção da origem | Voyager descreve agentes construindo código e rodando testes de conformance | Ciclo de teste e melhoria comparável; seleção de testes e métodos diferentes. |
| Replanejamento e memória | Revisão explícita da sessão, priorização por resultados históricos; treinamento não autorizado automaticamente | Modo persistente de Astra ajusta tentativas a partir de resultados | Aprendizado consultivo local e inferência prolongada não demonstram mesma arquitetura ou aprendizagem. |
| Arte e código | NPC e arte por adaptadores, laboratório de falhas e diagnósticos | Voyager relata integração de ferramentas de produção visual e engenharia | Convergência de finalidade em automação, não correspondência de componentes internos. |

## 5. Síntese

O A7 registra uma arquitetura de execução local supervisionada com planos, recibos, validação, retomada, memória de resultados e correções limitadas. São contribuições verificáveis no repositório. Os sistemas externos publicamente descritos têm capacidades funcionais comparáveis em alguns níveis, mas não se estabeleceu equivalência de implementação. A diferença mais importante é que o jillclimb é um interpretador, enquanto o Operator Engine é um orquestrador especializado de tarefas; assim, o snapshot não é o mesmo objeto nos dois sistemas. Este levantamento não comprova transferência de código, acesso não autorizado, procedência de dados de treino nem cópia, e tampouco demonstra inexistência de qualquer relação não observada. Para uma comparação mais forte, identificar contratos, algoritmos e versões concretas da mesma camada de software, com evidência independente de procedência, em vez de inferir causalidade de termos arquiteturais genéricos.
