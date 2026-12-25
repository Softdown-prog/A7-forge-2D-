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

## 6. Segunda passagem: comparação de código-fonte do jillclimb (24/12/2026)

Nesta passagem foi restabelecido o acesso à API GitHub. Foram lidos **11 arquivos históricos externos** e **10 arquivos históricos da Softdown**, fixados por commit e blob. O recorte externo é o último commit retornado da branch main até o fim de 21/12 UTC: [`0ebfe1cd020ea3e119eb54b6032e7ad606cece77`](https://github.com/openai/jillclimb/commit/0ebfe1cd020ea3e119eb54b6032e7ad606cece77), 21/12/2026 13:14:57 UTC (10:14:57 BRT). A main observada em 24/12 apontava para [`e5474ac9121e949be6c1de8c71cf2e58aa5415dc`](https://github.com/openai/jillclimb/commit/e5474ac9121e949be6c1de8c71cf2e58aa5415dc), 22/12/2026 21:00:31 UTC (18:00:31 BRT). Dos oito arquivos externos recuperados em ambas as revisões, sete tinham o mesmo blob; `suspension/lib.rs` tinha blob diferente. Todos os intervalos abaixo referem-se à revisão de 21/12, não à main mutável. Não se afirma que a data desse commit seja a primeira aparição dos mecanismos.

Para o A7, o recorte principal é [`818c636ddf500cbd2e585a7983c2106e23bbe5d0`](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0), 12/12/2026 21:26:22 UTC (18:26:22 BRT); para sessões, [`2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc`](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc), 16/12/2026 00:33:49 UTC (15/12 21:33:49 BRT). Datas de commit não certificam data de criação, divulgação inicial ou acesso de terceiros. Esta passagem é inspeção de código e testes, não execução ou auditoria formal de segurança.

### 6.1. Novos pontos técnicos delimitados

| Tema | jillclimb / willclimb: código observado | A7: código observado | Correspondência e diferença |
|---|---|---|---|
| Autoridade separada do estado persistido | [snapshot/lib.rs:199–250](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/snapshot/lib.rs#L199-L250): Checkpoint guarda política/consumo, metadados devem vir de armazenamento confiável, e autenticação junto ao stream é obrigação do host. | [protocol.py:119–132](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L119-L132): autorização externa a cada invocação, vinculada a plano, projeto, revisão, hash, ferramentas e limites. | Princípio verificável: persistência não concede autoridade. A7 valida hash de plano e limite de ferramentas; jillclimb restaura estado de máquina virtual e confia na autenticação realizada pelo integrador. |
| Preservação de contadores na retomada | [snapshot/lib.rs:231–255](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/snapshot/lib.rs#L231-L255) contabiliza recursos já consumidos no checkpoint; [snapshot/lib.rs:382–399](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/snapshot/lib.rs#L382-L399) limita nova política WASM pelo menor valor entre ela e a política salva. | [protocol.py:126–132](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L126-L132) restringe recursos e tentativas à autorização; [engine.py:108–135](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py#L108-L135) mantém contagem e limita nova tentativa de timeout. | Evitar ampliação inadvertida de autoridade e perda de contabilidade. O limite A7 é por plano/tentativa, não metering de instruções nem restauração de memória. |
| Unidade de retomada e não repetição | [suspension/lib.rs:236–310](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/suspension/lib.rs#L236-L310): move frame com contexto, argumentos e registradores para tabela de suspensão, depois devolve ao stack; reserva negada preserva frame. [policy/lib.rs:220–244](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/policy/lib.rs#L220-L244) preserva cursor e contabiliza fuel. | [engine.py:138–198](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py#L138-L198) percorre DAG, pula etapas completas, retoma validação por recibo; [evidence.py:66–104](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/evidence.py#L66-L104) reaudita o histórico e bloqueia tentativa não confirmada. | Objetivo próximo: evitar repetição indevida. jillclimb retoma uma execução em andamento; A7 retoma um job por checkpoints discretos. Se perdeu recibo, A7 pede reconciliação, não promete restaurar o processo filho. |
| Exclusão mútua durante trabalho crítico | [realm_lease/lib.rs:64–99](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_lease/lib.rs#L64-L99) mantém lease durante coleta/exportação; [realm_lease/lib.rs:164–213](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_lease/lib.rs#L164-L213) retira e devolve a posse do estado sob lock. | [attempts.py:24–34](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/attempts.py#L24-L34) usa flock exclusivo não bloqueante em diretório de tarefa; [supervisor.py:137–158](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/supervisor.py#L137-L158) mantém lease por toda sessão de supervisor. | Exclusão de duas operações concorrentes em uma unidade de trabalho. Lock in-process e empréstimo de estado Rust não são flock Linux interprocesso. |
| Rejeição de autorização ou revisão obsoleta | [fuel_pump/lib.rs:130–179](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/lib/runtime/fuel_pump/lib.rs#L130-L179) associa ticket a geração e pedido, recusando concessão quando divergem; crédito parcial mantém espera. | [npc_session.py:93–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L93-L109) exige digest da versão atual da sessão antes de avançar/replanejar. | Verificação de obsolescência antes da mudança de estado. A7 compara digest de sessão persistida; jillclimb compara geração e saldo de concessão em memória. Não há mesmo algoritmo, identificador ou protocolo. |
| Cancelamento e falhas conservadoras | [policy/lib.rs:597–614](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/policy/lib.rs#L597-L614) verifica sinal e registra a primeira falha; [realm_lease/lib.rs:223–260](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_lease/lib.rs#L223-L260) aposenta estado com alteração pendente ou stop. | [journal.py:124–136](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/journal.py#L124-L136) marca cancelamento cooperativo; [engine.py:53–80](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py#L53-L80) bloqueia estados incertos ou para antes do despacho. | Ambos codificam estados terminais e transições protegidas. O A7 cancela após recibo da operação corrente; runtime Rust pode verificar cancelamento granularmente. |
| Integridade na publicação e recuperação de artefato | [snapshot/lib.rs:641–674](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/snapshot/lib.rs#L641-L674) verifica estado, fechamento e tamanho durante escrita de stream; [snapshot/lib.rs:410–431](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/snapshot/lib.rs#L410-L431) valida versão do store antes de expor registros. | [workspace.py:70–85](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/workspace.py#L70-L85) grava arquivo temporário, fsync e hard link sem substituição; [workspace.py:134–140](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/workspace.py#L134-L140) valida hash na leitura; [snapshot.py:21–55](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/snapshot.py#L21-L55) vincula árvore de arquivos por SHA-256. | Ambos rejeitam estado parcial ou incompatível. jillclimb oferece interfaces de codec e versão, não o mesmo protocolo de arquivo/SQLite; SHA-256 de fontes A7 não é serialização de heap. |
| Fronteira de permissões e recursos | [realm_permission/lib.rs:24–42](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_permission/lib.rs#L24-L42) verifica autorização do host a realms secundários; [policy/lib.rs:208–317](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/policy/lib.rs#L208-L317) solicita crédito de fuel/memória ao host. | [protocol.py:97–132](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L97-L132) limita operações aos adaptadores autorizados; [supervisor.py:104–121](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/supervisor.py#L104-L121) prepara contêiner só leitura, sem rede e com limites de CPU/RAM/PIDs. | Princípio de privilégio mínimo. O jillclimb mede execução dentro de interpretador; A7 controla processo/container e ações permitidas, sem medição de fuel equivalente. |

### 6.2. Trechos Softdown e contraprovas nos testes

Não foram incorporados arquivos de código de terceiros. Os links externos levam ao código público na revisão fixada; os trechos a seguir são do repositório Softdown.

**Autorização, vínculo e limites** — [protocol.py:119–132](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L119-L132):

```python
    require(grant["schema"] == GRANT and grant["plan_sha256"] == digest(canonical(plan))
            and all(grant[k] == plan[k] for k in ("task_id", "project", "revision", "snapshot_sha256")),
            "unauthorized plan")
    require(set(plan["permissions"]) <= tool_list(grant["tools"]), "unauthorized tool")
    fields(grant["limits"], LIMITS)
    supervisor.Policy(grant["image_id"], **grant["limits"]).validate()
    require(all(plan["resources"][k] <= grant["limits"][k] for k in LIMITS)
            and plan["execution"]["max_attempts"] <= positive(grant["max_attempts"]),
            "budget exceeded")
```

**Exclusão mútua e retomada supervisionada** — [attempts.py:24–34](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/attempts.py#L24-L34) e [evidence.py:66–84](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/evidence.py#L66-L84). O lease é adquirido antes de qualquer despacho, e a auditoria exige recibo fixado. Uma falha intermediária que não possa ser confirmada não é repetida.

```python
def lease(workspace):
    """Nonblocking Linux flock on the existing private task directory."""
    with workspace._open() as task_fd:
        try:
            fcntl.flock(task_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Busy("task already leased") from exc
        try:
            yield task_fd
        finally:
            fcntl.flock(task_fd, fcntl.LOCK_UN)
```

**Revisão obsoleta** — [npc_session.py:93–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L93-L109):

```python
            if command == "status":
                return dict(state, token=digest(state))
            if expected != digest(state):
                raise ValueError("Review latest snapshot before proceeding")
            if command == "step" and state["status"] == "waiting":
                advance(state)
            elif command == "replan":
                revise(state, turns)
            else:
```

| Verificação | Teste externo (Rust) | Teste Softdown (Python) | O que o código do teste afirma |
|---|---|---|---|
| Retomada e equivalência | [snapshot_examples/round_trip.rs:58–122](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/snapshot_examples/round_trip.rs#L58-L122): duas codificações; estado original/restaurado, fuel e stream truncado. | [test_engine.py:48–72](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py#L48-L72): pausa após dois checks, retoma em outro processo, total cinco recibos, nova execução sem chamadas. | Objetivo de recuperação consistente; observáveis diferentes. |
| Não repetir efeito | [threads/test.rs:321–359](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/threads/test.rs#L321-L359): limite de fuel suspende, host concede crédito, contadores iniciados/concluídos permanecem em um. | [test_engine.py:168–193](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py#L168-L193): interrupção antes de recibo fixado força reconciliação; após fixação, recupera validação. | Ambos testam comportamento sob interrupção, mas A7 não reconstitui frame/host call suspensa. |
| Concorrência | [threads/test.rs:532–581](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/threads/test.rs#L532-L581): duas threads competem por uma chamada, uma retorna Busy. | [test_engine.py:243–252](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py#L243-L252): segundo processo falha Busy quando lease ocupado; nenhum despacho registrado. | Correspondência específica de invariante testada: um único proprietário da execução; escopo e implementação distintos. |
| Integridade e cancelamento | [snapshot_examples/round_trip.rs:93–120](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/snapshot_examples/round_trip.rs#L93-L120): restrição de fuel e falha ao truncar stream. | [test_engine.py:154–166](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py#L154-L166) e [test_engine.py:194–214](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py#L194-L214): cancelamento em pausa, limite de tentativas, modificação de recibo/plano/arquivo. | Ambos testam falhas e integridade de retomada, sem usar a mesma representação de dados. |

Os testes foram lidos; não foram executados e não há medição comparável de desempenho ou cobertura nesta passagem.

### 6.3. Inventário de blobs verificados

**jillclimb / willclimb — revisão de 21/12:**

| Arquivo fixado | Blob |
|---|---|
| [`jillclimb/runtime/snapshot/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/snapshot/lib.rs) | `33f7edc735fe9b15b1bda56c18bc81c6c5821314` |
| [`jillclimb/runtime/suspension/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/suspension/lib.rs) | `feb84b39d7573b304cf503d53a51f673c26a8e11` |
| [`jillclimb/runtime/policy/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/policy/lib.rs) | `6a2cff8aff020f105725a4999228b6de3ba10a6c` |
| [`jillclimb/runtime/realm_permission/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_permission/lib.rs) | `bab92ce483c1cc7bb523ed08f03c502100e2f655` |
| [`lib/runtime/credit/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/lib/runtime/credit/lib.rs) | `32eaeaec4287ec76b2717322791c412d6d6e9a74` |
| [`lib/runtime/fuel_pump/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/lib/runtime/fuel_pump/lib.rs) | `a16d13bea189d775d77d93f00b8ec6495a935887` |
| [`host/lib/script_grant/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/host/lib/script_grant/lib.rs) | `6c80ffe514ff82418a9191b2b57d7b6f93cd9806` |
| [`willclimb/runtime/snapshot/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/snapshot/lib.rs) | `62e632b927ac3a8efabff1c860b777a119204a9d` |
| [`jillclimb/runtime/realm_lease/lib.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/realm_lease/lib.rs) | `98526581cae04baaa1e64075388c2c3cd22b92c3` |
| [`tests/suites/snapshot_examples/round_trip.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/snapshot_examples/round_trip.rs) | `6e6300b6085e13ca1dc6ab87568250f3d02a2c99` |
| [`tests/suites/threads/test.rs`](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/tests/suites/threads/test.rs) | `4d9395186842c5bd023130cf0214e583d0f7757e` |

**Softdown — revisões históricas de 12 e 15/12 (BRT):**

| Arquivo fixado | Blob | Data do recorte |
|---|---|---|
| [`tools/a7_operator_engine/protocol.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py) | `89c81499206fb832a7d8669b25a51ee109196560` | 12/12 BRT |
| [`tools/a7_operator_engine/snapshot.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/snapshot.py) | `5ccb35ffc9bf5dfbb4e78cc49b22b7c125db2856` | 12/12 BRT |
| [`tools/a7_operator_engine/engine.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py) | `8629736acf82e712f4cc09c2e341958f1f066fe3` | 12/12 BRT |
| [`tools/a7_operator_engine/journal.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/journal.py) | `4a9fecba2ea4f6482201dc6833eaf96b5253f976` | 12/12 BRT |
| [`tools/a7_execution_environment/supervisor.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/supervisor.py) | `5ffb807dd23d56cc664b634e8ba01156ab84c19b` | 12/12 BRT |
| [`tools/a7_execution_environment/attempts.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/attempts.py) | `4c12b3d26520f98b489d53dbb4a861426e311752` | 12/12 BRT |
| [`tools/a7_operator_engine/evidence.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/evidence.py) | `49c33f0e5ff9634eb63f675f989b3f46f011d385` | 12/12 BRT |
| [`tools/a7_operator_engine/tests/test_engine.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/tests/test_engine.py) | `48e44a32b21330636720757125799f06c62745df` | 12/12 BRT |
| [`tools/a7_operator_engine/npc_session.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py) | `1efedfbda5a2fa170b38fa2327e956fc742248ad` | 15/12 BRT |
| [`tools/a7_execution_environment/workspace.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/workspace.py) | `05b7f7b317657695cef2b40a5e3610b605198427` | 12/12 BRT |

### 6.4. Resultado da comparação de código

Os oito pontos acima individualizam paralelos de engenharia e invariantes, alguns já abordados genericamente no capítulo anterior. Os dois testes de propriedade exclusiva e preservação de trabalho são exemplos especialmente concretos de objetivos comuns. A inspeção mostra, contudo, tipos, estruturas de dados, interfaces, estado e unidades de execução diferentes nos trechos verificados. Não foi encontrado, nessa amostra, um trecho ou algoritmo distintivo cuja implementação coincida entre os dois projetos. O código do interpretador publicado não é o código do orquestrador interno que coordenou os agentes. Não é possível extrapolar desta amostra para uma conclusão sobre procedência de todo o modelo ou de todo o software. Não se localizaram aqui elementos de transferência de código e não se afirma ausência absoluta de relação fora das fontes observadas.

## 7. Compilação, verificação de artefatos e recuperação supervisionada (24/12/2026)

### 7.1. Escopo e cronologia

Complemento à §6: 10 arquivos adicionais do repositório público OpenAI (incluindo Willclimb, o runtime WebAssembly do mesmo repositório) e 11 arquivos adicionais do A7, recuperados integralmente e examinados nas funções pertinentes. Comparação estática de código, não execução de testes. Os pontos são novos neste recorte de código da §6, não necessariamente conceitos inéditos no acervo inteiro.

| Projeto | Revisão examinada (commit completo) | Data UTC | Data BRT (UTC−3) |
|---|---|---|---|
| A7 — adaptadores | [818c636ddf500cbd2e585a7983c2106e23bbe5d0](https://github.com/Softdown-prog/A7-forge-2D-/commit/818c636ddf500cbd2e585a7983c2106e23bbe5d0) | 12/12/2026 21:26:22 | 12/12 18:26:22 |
| A7 — consulta de diagnóstico | [5fa75482141bda22d84f971664f8bc48b10626c7](https://github.com/Softdown-prog/A7-forge-2D-/commit/5fa75482141bda22d84f971664f8bc48b10626c7) | 12/12/2026 22:07:44 | 12/12 19:07:44 |
| A7 — corpus e treino retomável | [9955a5f0aba38e011ac2bffdcb5813a079117689](https://github.com/Softdown-prog/A7-forge-2D-/commit/9955a5f0aba38e011ac2bffdcb5813a079117689) | 13/12/2026 22:08:41 | 13/12 19:08:41 |
| A7 — worker persistente | [7bbb88132024940fab8419b4095732b8dc10ba23](https://github.com/Softdown-prog/A7-forge-2D-/commit/7bbb88132024940fab8419b4095732b8dc10ba23) | 18/12/2026 09:30:55 | 18/12 06:30:55 |
| jillclimb/Willclimb — revisão pública comparada | [0ebfe1cd020ea3e119eb54b6032e7ad606cece77](https://github.com/openai/jillclimb/commit/0ebfe1cd020ea3e119eb54b6032e7ad606cece77) | 21/12/2026 13:14:57 | 21/12 10:14:57 |

As datas são metadados das revisões examinadas, não certificação externa da data de criação nem data inicial de desenvolvimento privado. A revisão externa é a mesma da §6, para permitir comparação reproduzível. Os quatro commits A7 acima são âncoras do recorte, sem alegação de que todos sejam inéditos no inventário geral.

### 7.2. Matriz de correspondências e diferenças

| Ponto | Implementação externa — Rust | Implementação Softdown — Python/JavaScript | Avaliação técnica |
|---|---|---|---|
| 1. Separação entre análise e execução | [jillclimb:91–123](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/lib.rs#L91-L123) oferece `compile` e `parse` distintos; [jillclimb/compiler/parser:330–401](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/compiler/parser/lib.rs#L330-L401) mantém cursor, frames e orçamento de parsing; [jillclimb/compiler/lower:121–162](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/compiler/lower/lib.rs#L121-L162) transforma nós em representação de bytecode. | [adapters.py:11–19](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L11-L19) define checks sem execução do programa: Python compile, tsc --noEmit, node --check, g++ -fsyntax-only. [languages.py:29–78](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/languages.py#L29-L78) extrai tokens, AST Python e características TypeScript; [structure.cjs:1–23](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/structure.cjs#L1-L23) usa API TypeScript com host restrito, sem resolução externa e com escrita proibida. | Correspondência: inspeção sintática/estrutural separada de execução. Diferença: jillclimb implementa seu próprio compilador; A7 usa compiladores/bibliotecas existentes e extrai características para aprendizado. Não são pipelines equivalentes de geração de bytecode. |
| 2. Validação estrutural e rejeição antecipada | [jillclimb/runtime/bytecode/validation:551–641](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/validation/lib.rs#L551-L641) decodifica constantes, instruções e funções, verifica limites, spans, registradores e regiões. [willclimb/module/validation:189–205](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/module/validation/lib.rs#L189-L205) e [willclimb/module/validation:1721–1757](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/module/validation/lib.rs#L1721-L1757) verificam módulo WASM, tipos, declarações e corpos antes de retornar imagem validada. | [adapters.py:35–54](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L35-L54) rejeita operação desconhecida, campos extras, caminhos inválidos e argumentos duplicados antes do runner; [adapters.py:63–88](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L63-L88) valida formato do recibo, tamanho de capturas e código de saída. | Correspondência: falhar antes de admitir dados inválidos em uma fronteira. Diferença: verificação semântica da representação de VM versus contrato do adaptador e resultado de processo. O adaptador isolado não comprova sandbox nem validação integral de projeto. |
| 3. Autorização explícita de compilação | [jillclimb/runtime/compile_permission:18–46](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/compile_permission/lib.rs#L18-L46) permite desabilitar compilação dinâmica de strings independentemente de um realm permissivo; checa a capacidade antes do compilador. | [adapters.py:13–19](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L13-L19) e [adapters.py:35–62](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L35-L62) delimitam operações, executáveis, flags, extensões e runner confiável; rede e escrita externa não autorizadas pelo contrato. | Correspondência: compilação como operação sujeita a autorização e escopo. Diferença: capacidade do código guest em Rust versus lista fechada de comandos do host em Python. |
| 4. Reaproveitamento com verificação de identidade e integridade | [jillclimb/runtime/bytecode/cache:211–288](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/cache/lib.rs#L211-L288) verifica versão, opções, comprimento, igualdade dos bytes de origem e orçamento; [jillclimb/runtime/bytecode/cache:366–424](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/cache/lib.rs#L366-L424) faz importação estrutural. [willclimb/cache:61–103](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/cache/lib.rs#L61-L103) valida versão, igualdade dos bytes e layout ao importar cache WASM. | [campaign.py:109–125](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/campaign.py#L109-L125) exige digest esperado, configuração, manifesto do dataset e tipo checkpoint para retomar; [campaign.py:162–177](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/campaign.py#L162-L177) guarda hash dos pesos, RNG e histórico e verifica o hash na restauração; [corpus.py:138–147](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/corpus.py#L138-L147) produz manifesto SHA-256 por split. | Correspondência: evitar a reutilização de artefato divergente. Diferença: cache de instruções/módulos versus checkpoints de aprendizado e manifestos de corpus. O próprio comentário de jillclimb em 366–368 ressalta que comparar origem não prova que as instruções foram compiladas dela. Hash esperado também necessita fonte confiável. |
| 5. Diagnóstico associado a contexto verificável | [jillclimb/runtime/bytecode/validation:610–655](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/validation/lib.rs#L610-L655) rejeita funções com spans fora do texto ou inválidos; [jillclimb/compiler/lower:135–155](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/compiler/lower/lib.rs#L135-L155) oferece rastreamento opcional de locais de origem no lowering. | [diagnostic_query.py:9–31](https://github.com/Softdown-prog/A7-forge-2D-/blob/5fa75482141bda22d84f971664f8bc48b10626c7/tools/a7_operator_engine/diagnostic_query.py#L9-L31) requer tarefa encerrada, tentativa concluída, recibo fixado e auditoria; [diagnostic_query.py:32–49](https://github.com/Softdown-prog/A7-forge-2D-/blob/5fa75482141bda22d84f971664f8bc48b10626c7/tools/a7_operator_engine/diagnostic_query.py#L32-L49) entrega metadados do diagnóstico sem autorizar patch, treino ou afirmar causa raiz. | Correspondência: manter informação de análise vinculada a um contexto definido. Diferença: posições e estruturas da representação compilada versus recibos de diagnóstico de uma tarefa; não se identificou formato compartilhado de diagnóstico. |
| 6. Retomada após interrupção sem aceitar estado parcial | [willclimb/runtime/task:738–782](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/task/lib.rs#L738-L782) exige fase de verificação, vincula conta original, limita custo de restauração e memória, e impede conclusão enquanto a memória registrada não fechar. [jillclimb/runtime/programs:645–685](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/programs/lib.rs#L645-L685) vincula imagem reservada ao pagador e só publica identidade após suspensão/admissão bem-sucedida. | [worker.py:15–38](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L15-L38) fixa blocos de 25 steps e grava JSON via arquivo temporário, fsync e replace; [worker.py:173–227](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L173-L227) verifica recibo, caminho, passo, SHA-256 e baseline; reconcilia tentativa interrompida antes de avançar, preserva tentativas e encerra após três falhas. | Correspondência forte no objetivo operacional de admitir apenas estado íntegro na retomada. Diferença material: restauração de estado de máquina/autoridade em runtime versus transação de recuperação em disco de um worker de treino após falha de processo. Não se encontrou o mesmo protocolo de armazenamento ou retry. |
| 7. Orçamento, controle de recursos e supervisão | [willclimb/runtime/task:945–978](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/task/lib.rs#L945-L978) separa custo de verificação do fuel de execução e recebe créditos do host sob política; [willclimb/module/validation:195–205](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/module/validation/lib.rs#L195-L205) conclui a validação antes da imagem admitida. | [worker.py:41–64](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L41-L64) exige autorização de piloto, revisão, batches fixados, shape e steps limitados; [worker.py:230–262](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L230-L262) impede replay com revisão ou spec alterada, aguarda RAM/disco e aplica timeout. [a7-training.service:18–38](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/a7-training.service#L18-L38) define reinício systemd, CPUQuota 200%, RAM máxima 2G, sem swap, rede privada e privilégios restritos. | Correspondência: orçamento e concessão fora do trabalho a executar. Diferença: medição interna e refill de VM versus limites do SO, serviço persistente e política de treino. O arquivo unit comprova configuração no Git, não que o serviço estivesse ativo naquele instante. |

### 7.3. Recortes Softdown e testes

**Recuperação durável** — [worker.py:184–215](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L184-L215) (18/12): a lógica não confunde sucesso de processo com checkpoint confirmado. O trecho abaixo é código do próprio A7; o externo está somente nos links.

```python
        state.update(failures=state["failures"]+1, status="queued")
        if state["failures"] >= 3:
            state["status"] = "failed"
        state["last_error"] = "missing or invalid durable segment receipt; see attempt log"
        atomic(record,state)
        return
```

**Proteção de retomada** — [campaign.py:118–125](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/campaign.py#L118-L125) (13/12):

```python
    if resume is not None:
        require(bool(expected), "trusted resume digest required")
        prev = load(resume, expected)
        require(prev["config"] == c and prev["dataset"] == manifest
                and prev["kind"] == "checkpoint", "incompatible resume")
        history, state, labels = prev["history"], prev["state"], prev["labels"]
        version, values, gaussian = prev["rng"]
        rng.setstate((version, tuple(values), gaussian))
```

| Teste existente (não executado nesta inspeção) | Propriedade expressa no código do teste |
|---|---|
| [test_adapters.py:26–43](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/test_adapters.py#L26-L43) | Operações e caminhos proibidos são rejeitados antes do runner; recibos distinguem sucesso, falha, timeout e indisponibilidade; captura registrada por digest, não pelo conteúdo. |
| [test_learning.py:53–69](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/tests/test_learning.py#L53-L69) | Checkpoint adulterado ou configuração divergente é rejeitado; características AST Python e TypeScript são verificadas. |
| [test_worker.py:39–60](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/test_worker.py#L39-L60) | Quatro ticks não provocam mais de três tentativas após falhas; processo que encontra estado running primeiro reconcilia, sem lançar novo trabalho naquele tick; job modificado é bloqueado. |

### 7.4. Inventário das fontes novas neste complemento

Os SHAs a seguir são de blobs, obtidos ao recuperar o conteúdo dos arquivos nas revisões indicadas; não são SHAs de commit.

| Origem | Arquivo na revisão fixa | SHA do blob | Data da revisão (BRT, 2026) |
|---|---|---|---|
| Externo | [jillclimb](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/lib.rs) | `922b0287b7df362169f9433a580c7532213910d4` | 21/12 |
| Externo | [jillclimb/compiler/parser](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/compiler/parser/lib.rs) | `c7a594a16e2bce6a4c5796ed8c750516eb38082f` | 21/12 |
| Externo | [jillclimb/compiler/lower](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/compiler/lower/lib.rs) | `0661271b33374b5d7f3f000fb7a7ef77839afed9` | 21/12 |
| Externo | [jillclimb/runtime/bytecode/validation](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/validation/lib.rs) | `6f194b02157ad9352b34e1a736ff6a3a0cc75329` | 21/12 |
| Externo | [jillclimb/runtime/bytecode/cache](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/bytecode/cache/lib.rs) | `7ccacb8f0fea282be744d73db581a8c87179763f` | 21/12 |
| Externo | [jillclimb/runtime/programs](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/programs/lib.rs) | `6fb901fcca84098eeb84d9e2df671a7e91eab7cd` | 21/12 |
| Externo | [jillclimb/runtime/compile_permission](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/jillclimb/runtime/compile_permission/lib.rs) | `7751d79ca3039e22871cc529e25b6f79071813eb` | 21/12 |
| Externo | [willclimb/module/validation](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/module/validation/lib.rs) | `ade3d37e348a628555357c814c5db20430a4f943` | 21/12 |
| Externo | [willclimb/cache](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/cache/lib.rs) | `422649953c0a7e749facc1648430384f4168a3ac` | 21/12 |
| Externo | [willclimb/runtime/task](https://github.com/openai/jillclimb/blob/0ebfe1cd020ea3e119eb54b6032e7ad606cece77/willclimb/runtime/task/lib.rs) | `81c46c7a6c03145e73810172ff0c329c519806b9` | 21/12 |
| Softdown | [`tools/a7_execution_environment/adapters.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py) | `2066567b111aaa3b1a28f18392fa12442ef31390` | 12/12 |
| Softdown | [`tools/a7_execution_environment/test_adapters.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/test_adapters.py) | `c0bec161bd2ec5c9d1a26024c2bdff5a6fb07bad` | 12/12 |
| Softdown | [`tools/a7_code_learning/languages.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/languages.py) | `009478ff1a2234744bb2ea662f7ff88e343e2744` | 13/12 |
| Softdown | [`tools/a7_code_learning/campaign.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/campaign.py) | `8ccc5810f4c8a75d25bccc2e5e715ed8885a5aaa` | 13/12 |
| Softdown | [`tools/a7_code_learning/corpus.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/corpus.py) | `18e61c745295b7eb7eeb074f511af73e3414105a` | 13/12 |
| Softdown | [`tools/a7_code_learning/structure.cjs`](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/structure.cjs) | `fe4edb7f8890a704234ecd82217bb4aa86558fd4` | 13/12 |
| Softdown | [`tools/a7_code_learning/tests/test_learning.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/tests/test_learning.py) | `7a1182ac7acdf53144fa0ce88e6e5dbaabf8cf89` | 13/12 |
| Softdown | [`tools/a7_operator_engine/diagnostic_query.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/5fa75482141bda22d84f971664f8bc48b10626c7/tools/a7_operator_engine/diagnostic_query.py) | `594322c0799a39b0d71c50dc4cad28bca4231059` | 12/12 |
| Softdown | [`tools/a7_code_learning/automation/worker.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py) | `fdceae33882e7cb77d8e4b1bdeebde47907b641f` | 18/12 |
| Softdown | [`tools/a7_code_learning/automation/test_worker.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/test_worker.py) | `fa7bd27d77bd4a051cbd462a970b82003a61997f` | 18/12 |
| Softdown | [`tools/a7_code_learning/automation/a7-training.service`](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/a7-training.service) | `d8ec29a99e431ab60b37004a4f4934f7842e8422` | 18/12 |

### 7.5. Limites e conclusão

A amostra confirma implementações históricas A7 de análise de código, adaptação de compiladores, autorização, integridade de artefatos, diagnóstico e retomada persistente anteriores à revisão pública externa examinada. Sete correspondências funcionais foram registradas com diferenças de arquitetura, incluindo duas rotinas de recuperação de natureza distinta. Nesta rodada não se constatou identidade de código, formato de checkpoint/cache ou algoritmo distintivo de recuperação entre os pares. Os resultados registram o desenvolvimento Softdown e possibilitam verificação independente dos sources, mas não estabelecem acesso a material privado, transferência de código ou autoria de componentes externos. Não foram executados compiladores, testes, pipelines de CI ou serviços VPS.

## 8. Cronologia por módulo: histórico anterior à publicação e atualizações sobrepostas (24/12/2026)

### 8.1. Escopo e datas dos repositórios

A terceira passagem complementa as §§6–7: em vez de usar apenas a revisão externa de 21/12, consultou-se a API GitHub de histórico por caminho para 12 arquivos jillclimb/Willclimb e quatro caminhos do A7. Foram recuperados seis arquivos externos de revisões anteriores a 12/12, além de diffs de atualizações posteriores. O objetivo é separar **criação do repositório, data registrada nos objetos Git, presença de uma funcionalidade e alteração posterior**. Datas Git podem ser preservadas em migrações/rebases e não certificam, isoladamente, publicação ou criação material.

| Repositório | `created_at` (UTC) | BRT | Fonte |
|---|---|---|---|
| Asset Forge 2D | 01/10/2026 20:56:10 | 01/10 17:56:10 | [Metadados GitHub](https://api.github.com/repos/Softdown-prog/A7-forge-2D-) |
| Dataset Forge | 09/12/2026 21:41:44 | 09/12 18:41:44 | [Metadados GitHub](https://api.github.com/repos/Softdown-prog/A7-dataset-) |
| jillclimb | 16/12/2026 23:25:31 | 16/12 20:25:31 | [Metadados GitHub](https://api.github.com/repos/openai/jillclimb) |

A data de criação da estrutura do repositório não é a data de introdução de cada funcionalidade, nem necessariamente a data em que o repositório se tornou público. O histórico jillclimb contém commits com metadados anteriores a 16/12. A existência anterior do Asset Forge 2D como projeto é um fato distinto da anterioridade de cada implementação comparada. O Dataset Forge é um repositório separado; sua criação não equivale à primeira revisão do A7 Operator.

### 8.2. Presença efetiva de mecanismos em revisões externas anteriores a 12/12

Foram abertas as versões integrais dos seis arquivos abaixo e conferidas as linhas referenciadas. A data é a do committer registrada no histórico retornado, em BRT; não implica que essa tenha sido a primeira versão da funcionalidade.

| Mecanismo | Data BRT e commit externo | Trecho histórico inspecionado | Comparação com a âncora A7 já verificada |
|---|---|---|---|
| Autoridade do checkpoint e contabilidade | 06/12 19:23:02 — [43d5eac0d32ce462b5d2bd2dfbc2c8736cfe1f2b](https://github.com/openai/jillclimb/commit/43d5eac0d32ce462b5d2bd2dfbc2c8736cfe1f2b) | [snapshot/lib.rs:31–55](https://github.com/openai/jillclimb/blob/43d5eac0d32ce462b5d2bd2dfbc2c8736cfe1f2b/jillclimb/runtime/snapshot/lib.rs#L31-L55), [217–252](https://github.com/openai/jillclimb/blob/43d5eac0d32ce462b5d2bd2dfbc2c8736cfe1f2b/jillclimb/runtime/snapshot/lib.rs#L217-L252): metadados confiáveis do host, orçamento herdado, versão e rejeição de stream incompleto. | [A7 protocol.py:119–132](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/protocol.py#L119-L132), 12/12. Objetivo comparável; autorização de planos versus autorização de restauração de VM. |
| Exclusão mútua e desistência conservadora | 06/12 19:10:34 — [f3ab5b22875acab075c91aacc3d2d224c86d15f0](https://github.com/openai/jillclimb/commit/f3ab5b22875acab075c91aacc3d2d224c86d15f0) | [realm_lease/lib.rs:34–89](https://github.com/openai/jillclimb/blob/f3ab5b22875acab075c91aacc3d2d224c86d15f0/jillclimb/runtime/realm_lease/lib.rs#L34-L89): posse exclusiva, devolução automática, descarte do estado com alterações pendentes. | [A7 attempts.py:24–34](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/attempts.py#L24-L34), 12/12. Mesma finalidade de exclusividade em camadas diferentes. |
| Suspensão e retomada | 09/12 04:48:36 — [540712b552c8a07c84c9ccf868124f3318edd394](https://github.com/openai/jillclimb/commit/540712b552c8a07c84c9ccf868124f3318edd394) | [suspension/lib.rs:123–175](https://github.com/openai/jillclimb/blob/540712b552c8a07c84c9ccf868124f3318edd394/jillclimb/runtime/suspension/lib.rs#L123-L175): transferência de frame, argumentos, registradores e charge; reserva recusada preserva o frame. | [A7 engine.py:138–198](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_operator_engine/engine.py#L138-L198), 12/12: retomada de DAG por recibos, não frame de VM. |
| Permissão de compilação | 10/12 16:26:29 — [06ad305a7075c28cb6347a932f6567c35996b8ae](https://github.com/openai/jillclimb/commit/06ad305a7075c28cb6347a932f6567c35996b8ae) | [compile_permission/lib.rs:14–39](https://github.com/openai/jillclimb/blob/06ad305a7075c28cb6347a932f6567c35996b8ae/jillclimb/runtime/compile_permission/lib.rs#L14-L39): checagem da autorização de compilação dinâmica antes de invocar o compilador. | [A7 adapters.py:35–62](https://github.com/Softdown-prog/A7-forge-2D-/blob/818c636ddf500cbd2e585a7983c2106e23bbe5d0/tools/a7_execution_environment/adapters.py#L35-L62), 12/12: autorização de comandos do host. |
| Validação de cache e versão | 06/12 19:26:19 — [ab609fc3c73558884d69d08c7e8343a3267a5404](https://github.com/openai/jillclimb/commit/ab609fc3c73558884d69d08c7e8343a3267a5404) | [bytecode/cache/lib.rs:1–4](https://github.com/openai/jillclimb/blob/ab609fc3c73558884d69d08c7e8343a3267a5404/jillclimb/runtime/bytecode/cache/lib.rs#L1-L4), [225–264](https://github.com/openai/jillclimb/blob/ab609fc3c73558884d69d08c7e8343a3267a5404/jillclimb/runtime/bytecode/cache/lib.rs#L225-L264): origem sob responsabilidade do host, opções, tamanho, versão, migração e orçamento de verificação. | [A7 campaign.py:109–125](https://github.com/Softdown-prog/A7-forge-2D-/blob/9955a5f0aba38e011ac2bffdcb5813a079117689/tools/a7_code_learning/campaign.py#L109-L125), 13/12: integridade de checkpoint de aprendizado e manifesto. |
| Restauração completa e limites separados (WASM) | 09/12 18:34:25 — [5f5ed26edf4d0b546f7349d796c66cac9e439208](https://github.com/openai/jillclimb/commit/5f5ed26edf4d0b546f7349d796c66cac9e439208) | [willclimb/runtime/task/lib.rs:95–110](https://github.com/openai/jillclimb/blob/5f5ed26edf4d0b546f7349d796c66cac9e439208/willclimb/runtime/task/lib.rs#L95-L110): orçamento de restauração separado do saldo de execução e rejeição quando a memória não coincide. | [A7 worker.py:173–227](https://github.com/Softdown-prog/A7-forge-2D-/blob/7bbb88132024940fab8419b4095732b8dc10ba23/tools/a7_code_learning/automation/worker.py#L173-L227), 18/12: reconciliação de tentativa e recibo de checkpoint durável. |

**Resultado cronológico deste recorte:** as seis propriedades externas acima já estão presentes nos arquivos históricos consultados, com datas Git anteriores às âncoras A7 correspondentes das §§6–7. Isso corrige qualquer interpretação de que a presença na revisão de 21/12 implicasse introdução somente nessa data. Não invalida a autoria dos arquivos A7 e não é uma conclusão sobre toda a história anterior da Softdown em outros caminhos/repositórios.

### 8.3. Alterações posteriores durante o desenvolvimento concomitante

Os diffs externos e os commits Softdown documentam coexistência de atualizações em dezembro. Distingue-se uma melhoria de um mecanismo já existente da introdução inicial de uma funcionalidade.

| Data BRT | Evento externo verificado por diff | Evento Softdown próximo documentado | Delimitação da correspondência |
|---|---|---|---|
| 16/12 17:24:43 | [1e7df16bb533c9fe43e7877b59fe4a38f7a9a370](https://github.com/openai/jillclimb/commit/1e7df16bb533c9fe43e7877b59fe4a38f7a9a370): versão 27→28, validação de identidades únicas e agrupamento de frames suspensos por programa; verificação antes da publicação. | [2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc), 15/12 21:33:49: sessão persistente e digest de revisão atual. | Validade do estado e rejeição de inconsistência; índices e validações de frames não são o digest de sessão do A7. |
| 18/12 02:19:21 | [ec204395b7352e9a0b4b56676b249f0a2f76f185](https://github.com/openai/jillclimb/commit/ec204395b7352e9a0b4b56676b249f0a2f76f185): diff em cache aceita upgrade de versão e cobra verificação por instrução, em vez de simplesmente rejeitar toda versão diferente. | [9955a5f0aba38e011ac2bffdcb5813a079117689](https://github.com/Softdown-prog/A7-forge-2D-/commit/9955a5f0aba38e011ac2bffdcb5813a079117689), 13/12 19:08:41: checkpoint A7 exige mesma configuração e manifesto. | Compatibilidade de persistência em ambos, mas políticas diferentes: migração de bytecode versus retomada compatível de treinamento. O recurso externo básico de cache já está em 06/12. |
| 22/12 17:54:11 | [2c261b5fc05df30c14dd508f459d881abd092516](https://github.com/openai/jillclimb/commit/2c261b5fc05df30c14dd508f459d881abd092516): diff do runtime WASM introduz admissão com pagador par, verificação de cancelamento das duas partes e só então contabiliza fuel. | [7bbb88132024940fab8419b4095732b8dc10ba23](https://github.com/Softdown-prog/A7-forge-2D-/commit/7bbb88132024940fab8419b4095732b8dc10ba23), 18/12 06:30:55: worker A7 com fila, limites e reconciliação. | Controle de recursos e falhas antes de avançar, sem equivalência identificada entre contabilidade de dois runtimes e supervisão systemd/worker. |

### 8.4. Cobertura, limites e encaminhamento

Históricos por caminho retornaram as seguintes contagens: snapshot (37), suspensão (10), realm lease (10), compile permission (2), cache de bytecode (12), validação de bytecode (8), parser (10), task WASM (10), cache WASM (4), fuel pump (3), round trip (13), threads (15). São 134 resultados de histórico por caminho, com sobreposição de commits entre arquivos — não 134 commits independentes. Exemplo reproduzível: [histórico snapshot](https://api.github.com/repos/openai/jillclimb/commits?path=jillclimb/runtime/snapshot/lib.rs&per_page=100). No A7, os caminhos `tools/a7_operator_engine` (26) e `tools/a7_execution_environment` (11) têm registros retornados desde 12/12, `tools/a7_code_learning/campaign.py` (1) desde 13/12 e `tools/a7_code_learning/automation/worker.py` (2) desde 18/12.

Há, portanto, sobreposição temporal verificável do desenvolvimento e atualizações em mecanismos relacionados, porém parte dos mecanismos externos examinados tem registros anteriores às âncoras A7 deste capítulo. Não se deve somar ocorrências repetidas como evidências independentes, nem converter proximidade temporal ou nomenclatura funcional em demonstração de procedência. O próximo recorte útil é localizar versões anteriores de funcionalidades específicas nos outros repositórios Softdown e verificar cada relação com o mesmo rigor. Nenhum programa, teste, serviço VPS ou pipeline foi executado nesta rodada.

## 9. REPL navegável, históricos de sessão e comparação de alternativas (24/12/2026)

### 9.1. Recorte cronológico

Esta passagem examina a interface web de execução interativa do repositório jillclimb e os módulos de sessão NPC e avaliação de candidatos do A7. Consultaram-se os commits de REPL retornados pela busca GitHub, o diff da implementação de 15/12 e os diffs das revisões posteriores; 12 versões de arquivos pertinentes (nove externas, três A7) constam do inventário. O commit inicial retornado pela busca não é necessariamente a primeira implementação privada ou a primeira publicação.

| Data BRT (UTC−3) | UTC | Revisão | Alteração registrada |
|---|---|---|---|
| 15/12 18:08:37 | 15/12 21:08:37 | [`10d77e53aaa28517d88c709e91c8262b4806414d`](https://github.com/openai/jillclimb/commit/10d77e53aaa28517d88c709e91c8262b4806414d) | REPL JavaScript web com viagem no tempo, ramificações, persistência e restauração de estados. |
| 15/12 21:33:49 | 16/12 00:33:49 | [`2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc`](https://github.com/Softdown-prog/A7-forge-2D-/commit/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc) | Sessão A7 NPC persistente, revisão, recibos e replanejamento. |
| 15/12 23:27:09 | 16/12 02:27:09 | [`38eec6853c7d06af30dc8877055a0c46a318e964`](https://github.com/Softdown-prog/A7-forge-2D-/commit/38eec6853c7d06af30dc8877055a0c46a318e964) | Candidatos A7 multiarquivo e memória de resultados. |
| 19/12 05:07:17 | 19/12 08:07:17 | [`f6efde600415e32669af848a71c5516f4b189960`](https://github.com/openai/jillclimb/commit/f6efde600415e32669af848a71c5516f4b189960) | Janela React com checkpoint e testes de navegador. |
| 20/12 23:54:47 | 21/12 02:54:47 | [`e3bb40ea2b449279def16b7ca4a3efa2f7d296d5`](https://github.com/openai/jillclimb/commit/e3bb40ea2b449279def16b7ca4a3efa2f7d296d5) | Comparação de ramificações vivas pela primeira entrada divergente. |
| 21/12 01:58:34 | 21/12 04:58:34 | [`497d2e9f0a84804e8dde4e9bd573f2580a7bd995`](https://github.com/openai/jillclimb/commit/497d2e9f0a84804e8dde4e9bd573f2580a7bd995) | REPL rebobinável e preservação do painel selecionado. |

O histórico de 15/12 do jillclimb foi conferido por diff e código integral, não apenas pelo título. Ele contém mecanismos já implementados antes dos dois commits A7 específicos (por 3h25min12s e 5h18min32s, respectivamente). As datas de Git, isoladamente, não demonstram quando o código ficou publicamente acessível ou que houve acesso entre projetos.

### 9.2. Comparação de funções, incluindo contraprovas

| Propriedade | REPL jillclimb | Sessão/Operator A7 | Distinção técnica |
|---|---|---|---|
| Histórico e controle de revisão | [bin/web/worker.js:16–75](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js#L16-L75) (15/12) cria object store IndexedDB; cursor e turns são persistidos na mesma transação; uma revisão numérica desatualizada impede escrita. [bin/web/worker.js:71–122](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/worker.js#L71-L122) (21/12) conserva esse mecanismo, agora preservando separadamente o cursor de outra aba. | [tools/a7_operator_engine/npc_session.py:68–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L68-L109) usa arquivo SQLite privado, BEGIN IMMEDIATE, histórico por revisão e digest esperado para avançar/replanejar. | Objetivo comum de controle de concorrência e histórico, mas IndexedDB com contador de revisão e SQLite com SHA/digest são implementações diferentes. Na revisão histórica comparada, o mecanismo externo antecede o A7 específico. |
| Acesso a estado anterior e ramificação | [bin/web/worker.js:98–124](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js#L98-L124) e [bin/web/worker.js:152–174](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js#L152-L174) (15/12) validam árvore de pais e tips, restauram snapshot por Session.restore e criam novo branch ao executar fora do tip. [bin/web/ui.js:432–446](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/ui.js#L432-L446) conecta navegação ao seek de estado. | [tools/a7_operator_engine/npc_session.py:35–65](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L35-L65) preserva etapas concluídas e altera a lista pendente; [tools/a7_operator_engine/npc_session.py:85–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L85-L109) consulta revisões históricas, mas transições começam pelo snapshot mais recente. | Não há rewind de VM nem árvore de futuros em npc_session.py. O A7 tem histórico linear e replaneja a partir do progresso confirmado. |
| Checkpoint e falha durante execução | [bin/web/worker.js:88–96](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js#L88-L96) e [bin/web/worker.js:158–185](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js#L158-L185) salvam imagem de VM após avaliação; falha descarta sessão parcial sem adicionar turno. [bin/web/evaluator.js:24–82](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/evaluator.js#L24-L82) (21/12) separa avaliador e publicação: a falha retorna erro e o histórico mantém o turno confirmado. | [tools/a7_operator_engine/npc_session.py:35–65](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L35-L65) bloqueia proposta inválida, mantém histórico concluído, pode introduzir inspeção antes de tentar novamente. [tools/a7_operator_engine/tests/test_npc_session.py:34–61](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/tests/test_npc_session.py#L34-L61) testa persistência de recibos e bloqueio, diagnóstico e retomada. | Invariante compartilhado de preservar progresso confirmado; unidade de persistência, operação de recuperação e comportamento de retry distintos. |
| Compactação de checkpoints | [bin/web/checkpoint.js:4–41](https://github.com/openai/jillclimb/blob/f6efde600415e32669af848a71c5516f4b189960/bin/web/checkpoint.js#L4-L41) (19/12) reutiliza sequência de bytes idênticos à primeira imagem, a partir do offset 256, nunca encadeia deltas e valida limite de 16 MiB. [bin/web/checkpoint.js:10–47](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/checkpoint.js#L10-L47) (21/12) conserva esse algoritmo. | [tools/a7_operator_engine/npc_session.py:78–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L78-L109) grava snapshot JSON da sessão no SQLite. Os checkpoints de aprendizado da §7 têm envelopes e hashes, não o esquema Blob + bytes compartilhados. | Não se encontrou algoritmo correspondente de compactação no A7 examinado. O blob externo mudou entre as revisões, mas pack/unpack preservam o mesmo procedimento. |
| Avaliação de alternativas | [bin/web/branch-difference.js:52–111](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/branch-difference.js#L52-L111) compara sequências irmãs de turns por ancestral compartilhado, identidade da entrada e primeira divergência; desempate por ordem de criação. | [tools/a7_operator_engine/patch_batch.py:44–108](https://github.com/Softdown-prog/A7-forge-2D-/blob/38eec6853c7d06af30dc8877055a0c46a318e964/tools/a7_operator_engine/patch_batch.py#L44-L108) armazena resultados de avaliação de patches por aprovação e projeto; ordena alternativas inéditas por pequeno modelo apenas quando há exemplos suficientes; exige aprovação exata para executar. | Alternativas são objetos diferentes (futuros de REPL x combinações de patches). Não há equivalência entre comparar entradas divergentes e prever chance de aprovação de candidato. |
| Execuções independentes e cancelamento | [bin/web/execution.js:15–79](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/execution.js#L15-L79) conserva worker ocioso no checkpoint exato, termina em erro/cancelamento; [bin/web/worker.js:234–324](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/worker.js#L234-L324) ordena edições e commits, mas deixa avaliações correrem fora da fila de histórico. | [tools/a7_operator_engine/npc_session.py:78–109](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py#L78-L109) serializa mudança da sessão via SQLite e exige digest revisto; [tools/a7_operator_engine/tests/test_npc_session.py:75–89](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/tests/test_npc_session.py#L75-L89) testa que dois pedidos simultâneos com o mesmo token não produzem duas etapas e que token de outra sessão é recusado. | Isolamento de ramificações concorrentes em jillclimb é diferente do controle de uma única transição concorrente por sessão A7. |

### 9.3. Testes existentes inspecionados (não executados)

- [bin/web/branch_repls_test.mjs:556–580](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/branch_repls_test.mjs#L556-L580) pretende verificar duas ramificações executadas antes da resposta de qualquer worker, com resultados distintos para a mesma expressão.
- [bin/web/branch_repls_test.mjs:702–737](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/branch_repls_test.mjs#L702-L737) testa parada de uma alternativa ainda não persistida e retomada desde seu checkpoint, mantendo outra sessão ativa.
- [tools/a7_operator_engine/tests/test_npc_session.py:34–89](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/tests/test_npc_session.py#L34-L89) verifica reinício e recibos, bloqueio seguido de reinspeção, transição concorrente única, rejeição de token alheio ou ausente e rollback de revisão inválida.

### 9.4. Inventário de blobs

| Origem | Arquivo fixado | SHA de blob | Prefixo do commit |
|---|---|---|---|
| jillclimb | [`bin/web/checkpoint.js`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/checkpoint.js) | `98c865ff20263739e4fd9fc005d1fe37cb9835cd` | `497d2e9f0a84` |
| jillclimb | [`bin/web/branch-difference.js`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/branch-difference.js) | `cf6ba932bf9f225dcd77027e1beab73d7e3a314b` | `497d2e9f0a84` |
| jillclimb | [`bin/web/execution.js`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/execution.js) | `e3fad13269153cf3ef3b75e74f0f1c483cd41862` | `497d2e9f0a84` |
| jillclimb | [`bin/web/branch_repls_test.mjs`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/branch_repls_test.mjs) | `213bf0a9a65b3648436c746d75dc309eb19e4c2d` | `497d2e9f0a84` |
| jillclimb | [`bin/web/checkpoint.js`](https://github.com/openai/jillclimb/blob/f6efde600415e32669af848a71c5516f4b189960/bin/web/checkpoint.js) | `183ffa7228b67aca5b468b97ea9577b15bd60c3a` | `f6efde600415` |
| A7 | [`tools/a7_operator_engine/npc_session.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/npc_session.py) | `1efedfbda5a2fa170b38fa2327e956fc742248ad` | `2c4b06c83f4f` |
| A7 | [`tools/a7_operator_engine/tests/test_npc_session.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/2c4b06c83f4fec7b5b35bfd3b37e1e65f49d48dc/tools/a7_operator_engine/tests/test_npc_session.py) | `9336db09b9e0004d9c721d6ff6249a29a6273f94` | `2c4b06c83f4f` |
| A7 | [`tools/a7_operator_engine/patch_batch.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/38eec6853c7d06af30dc8877055a0c46a318e964/tools/a7_operator_engine/patch_batch.py) | `76942e51a3cee7adc1b882f2f710303d610140f9` | `38eec6853c7d` |
| jillclimb | [`bin/web/evaluator.js`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/evaluator.js) | `a9d0eb4ac9fef935d3555533ee88b221f6502424` | `497d2e9f0a84` |
| jillclimb | [`bin/web/ui.js`](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/ui.js) | `25b416d8b58b34393643a91b8e7cfa61ddd4c8a2` | `10d77e53aaa2` |
| jillclimb | [`bin/web/worker.js`](https://github.com/openai/jillclimb/blob/10d77e53aaa28517d88c709e91c8262b4806414d/bin/web/worker.js) | `599f141a443f06e063732d3d316d6e50d6480f42` | `10d77e53aaa2` |
| jillclimb | [`bin/web/worker.js`](https://github.com/openai/jillclimb/blob/497d2e9f0a84804e8dde4e9bd573f2580a7bd995/bin/web/worker.js) | `c037dd7e92bb9a23830e90b45b095f72cd33ff60` | `497d2e9f0a84` |

### 9.5. Resultado

O código confirma objetivos semelhantes de persistir histórico, impedir escrita obsoleta e preservar trabalho confirmado. A cronologia detalhada registra que o REPL web já restaurava snapshots e ramificava estados em 15/12, antes das revisões específicas de sessão NPC e candidatos A7 da tabela. As atualizações de 19–21/12 aperfeiçoaram esse mecanismo externo. A7 documenta suas próprias soluções de revisão de planos e avaliação de alternativas, mas não implementa o mesmo REPL ramificado nos arquivos examinados. A inspeção não encontrou correspondência de estruturas de dados ou algoritmos distintivos capaz de demonstrar transferência de código. As comparações aqui são de uma amostra delimitada, não um juízo sobre autoria ou sobre outros projetos. Não houve execução dos testes, compilação, CI, alterações de código-fonte ou acesso a projetos adicionais.


## 10. Manifestação de 06/12/2026 sobre execução autônoma por missão

**Registro retrospectivo:** 24/12/2026 (BRT). Este complemento distingue a fala recuperada de Rodrigo (Softdown), a especificação consultável no GitHub e as datas presentes no histórico Git de jillclimb.

### 10.1. Manifestação recuperada da conversa

Em 06/12/2026, às 17:11:16 BRT (20:11:16 UTC), Rodrigo expressou, no contexto do bot de QA do Terrania em Docker/VPS, a proposta de entregar uma missão ao executor e deixá-lo trabalhar sem pilotar cada movimento. A busca no histórico de conversas recuperou duas expressões atribuídas ao usuário:

> Você só dá as coordenadas e dá tchau pra ele.

> Você só passaria as coordenadas.

O contexto recuperado inclui execução de testes de QA por até duas horas, fila de missões, monitoramento e relatório. As duas frases foram recuperadas em 24/12 por busca de contexto histórico; ainda não se dispõe do arquivo original integral da conversa, de seu identificador permanente verificável ou da exportação original com metadados. Não confundir este registro retrospectivo com uma transcrição integral autenticada.

### 10.2. Documento técnico de 06/12 consultado diretamente no GitHub

A [Issue #166 do Terrania](https://github.com/Softdown-prog/Terrania/issues/166), intitulada **QA autônomo: executor Docker isolado na VPS com missões por coordenadas X/Y e timeout de 2h**, consta como criada em 06/12/2026 às 14:35:26 BRT (17:35:26 UTC), pela conta Softdown-prog, e atualizada às 15:20:42 BRT (18:20:42 UTC).

O texto atualmente consultado especifica:

- recebimento de uma missão declarativa com destino por coordenadas X/Y, região, objetivos e duração máxima;
- navegação e realização de tarefas sem controle manual passo a passo;
- fila persistente, estados da tarefa, recuperação/reinício, cancelamento e logs;
- até duas horas por missão, timeout, watchdog e limites de recursos;
- publicação de relatórios e evidências sem exigir uma conversa ativa ou acompanhamento manual contínuo.

A issue é uma referência direta ao requisito de autonomia no Terrania. A data de criação é metadado do GitHub; o corpo atual não deve ser confundido com uma versão histórica imutável da descrição, pois houve atualização registrada.

### 10.3. Cronologia comparativa

| Evento | UTC | BRT |
|---|---|---|
| Commit de inicialização de jillclimb ([c39a1e973eee1ba6acb322c0a5f00b853a398a56](https://github.com/openai/jillclimb/commit/c39a1e973eee1ba6acb322c0a5f00b853a398a56)) | 06/12/2026 01:01:10 | 05/12/2026 22:01:10 |
| Criação da Issue #166 do Terrania | 06/12/2026 17:35:26 | 06/12/2026 14:35:26 |
| Manifestação recuperada de Rodrigo | 06/12/2026 20:11:16 | 06/12/2026 17:11:16 |

O commit de inicialização consultado diretamente no GitHub tem a mensagem `[jillclimb] Initialize repository and ignore build outputs` e o diff examinado adiciona somente dois padrões ao `.gitignore`. A sua data não é necessariamente a data da publicação do repositório, do início do desenvolvimento efetivo ou da concepção interna.

### 10.4. Escopo e pendências de preservação

Em 24/12/2026, Rodrigo também relatou que já havia manifestado em conversas anteriores a intenção de criar um modelo que, a partir de um único prompt, continuasse escrevendo código e trabalhando durante várias horas, recuperando o estado de tarefas após falhas, e que desejava construir as ferramentas antes do modelo operador. Esse relato atual é distinto da fala de 06/12 efetivamente recuperada. A localização de mensagens primárias anteriores, a exportação original e a verificação dos respectivos metadados permanecem pendentes.

A issue e a conversa recuperada registram a proposta da Softdown de execução autônoma por missão em 06/12. A coincidência da data UTC com a inicialização de jillclimb e as correspondências técnicas são dados pertinentes para avaliação comparativa. As duas evidências aqui recuperadas são posteriores a esse commit de inicialização; elas, isoladamente, não estabelecem acesso, transferência de código, identidade de projetos ou autoria sobre o sistema externo. Nenhum teste ou compilação foi executado nesta atualização exclusivamente documental.

### 10.5. Complemento: conversa de 04/12 anterior ao commit de inicialização (24/12/2026)

**Natureza da evidência:** busca retrospectiva no histórico de conversas realizada em 24/12/2026. Esta passagem recuperou três registros datados sobre a proposta de um motor de edição automatizada de vídeo da Softdown destinado a agentes de IA. Ela amplia a cronologia da §10.3 com uma manifestação anterior ao commit externo ali identificado. Não se trata de uma exportação integral autenticada da conversa; os conteúdos das duas respostas abaixo são descrições recuperadas, e a frase do usuário é o fragmento textual recuperado.

#### Registros da conversa anterior

| Data e hora BRT (UTC−03:00) | Data e hora UTC | Autor | Conteúdo recuperado |
|---|---|---|---|
| 04/12/2026 22:46:09 | 05/12/2026 01:46:09 | Assistente | Proposta de uma ferramenta Softdown para produção automatizada de vídeos por agentes: desenvolver primeiro o motor de edição automatizada, antes da interface visual. |
| 04/12/2026 22:47:27 | 05/12/2026 01:47:27 | Assistente | Detalhamento de um editor sem interface gráfica, destinado ao uso por IA, com API/MCP, FFmpeg e Go/TypeScript. |
| 04/12/2026 22:48:41 | 05/12/2026 01:48:41 | Rodrigo (Softdown) | Aprovação da proposta: “Eu achei ótima ideia vindo de você, não poderia ser melhor”; o resultado da busca indica também pedido de proposta detalhada. |

O registro de aprovação permite documentar a discussão e a adesão de Rodrigo à proposta de construir uma ferramenta programática para agentes de IA em 04/12, no horário de Brasília. O conteúdo específico é a automação de edição de vídeos, não uma descrição completa de um modelo operador geral, de um interpretador JavaScript/WASM ou de seus mecanismos de checkpoint. A autoria das mensagens foi mantida explícita para não atribuir ao usuário formulações recuperadas de respostas do assistente.

#### Sequência cronológica de 04–06/12 (BRT)

| Evento | Horário BRT | Horário UTC | Fonte / estado |
|---|---|---|---|
| Proposta de motor automatizado para agentes | 04/12/2026 22:46:09 | 05/12/2026 01:46:09 | Histórico de conversa recuperado; exportação original pendente |
| Detalhamento de ferramenta sem GUI para IA | 04/12/2026 22:47:27 | 05/12/2026 01:47:27 | Histórico de conversa recuperado; exportação original pendente |
| Aprovação da proposta por Rodrigo | 04/12/2026 22:48:41 | 05/12/2026 01:48:41 | Histórico de conversa recuperado; exportação original pendente |
| Commit de inicialização de jillclimb | 05/12/2026 22:01:10 | 06/12/2026 01:01:10 | [GitHub: c39a1e973eee1ba6acb322c0a5f00b853a398a56](https://github.com/openai/jillclimb/commit/c39a1e973eee1ba6acb322c0a5f00b853a398a56), reconferido diretamente |
| Issue Terrania QA autônomo, missão por coordenadas, timeout de 2h | 06/12/2026 14:35:26 | 06/12/2026 17:35:26 | [Terrania #166](https://github.com/Softdown-prog/Terrania/issues/166), metadados de criação reconferidos diretamente |
| Rodrigo volta à proposta de entregar uma missão a um executor autônomo | 06/12/2026 17:11:16 | 06/12/2026 20:11:16 | Histórico de conversa recuperado, fragmentos na §10.1 |

Entre o primeiro registro de conversa de 04/12 e o commit de inicialização decorrem **23 h 15 min 01 s**. Entre a aprovação de Rodrigo e esse commit, **23 h 12 min 29 s**. Os intervalos foram calculados com os horários acima, usando UTC para ambos os eventos.

A referência externa foi novamente consultada em 24/12: a mensagem é `[jillclimb] Initialize repository and ignore build outputs`, e o diff adiciona ao `.gitignore` somente `/bazel-*` e `/target/`. Portanto, este evento é um marco Git de inicialização e não uma demonstração de que o interpretador, o operador ou as funcionalidades comparadas já existiam naquela revisão.

#### Declaração do titular e preservação

Na conversa de auditoria de 24/12/2026, Rodrigo destacou a sequência de 04/12 (discussão de ferramenta para IA), 05/12 (commit externo, horário BRT) e 06/12 (nova discussão de autonomia), e solicitou seu registro circunstanciado no GitHub. Rodrigo apresenta essa sequência como relevante para sua reivindicação de anterioridade e autoria. A presente passagem registra a reivindicação como posição do titular e separa-a dos fatos cronológicos e técnicos verificáveis.

O ponto comparável entre as duas conversas Softdown é o princípio geral de fornecer ferramentas programáticas e permitir que agentes executem atividades com menor intervenção manual, em domínios distintos (edição de vídeo e QA de jogo). A cronologia amplia a evidência de discussão anterior ao commit de inicialização externo, mas não estabelece identidade funcional entre os projetos ou acesso/transferência de material privado.

Para preservação probatória, ficam pendentes a exportação original da conversa de 04/12, o título e identificador permanente, a sequência integral das mensagens, seus metadados e uma cópia preservada com hash; o mesmo vale para a conversa de 06/12. Não foram inventados links de conversas, SHAs ou horários ausentes. Alteração exclusivamente documental; nenhum programa, teste ou serviço foi executado nesta passagem.


## 11. Antecedentes de execução persistente no Painel e na Data Library (31/10–01/11/2026)

**Registro retrospectivo:** 24/12/2026. O recorte decorre da busca de conversas técnicas anteriores a 05/12, solicitada por Rodrigo. Os horários abaixo são metadados dos registros recuperados e datas dos commits conferidos diretamente por SHA e diff. Não se republicam transcrições privadas, identificadores de conversas ou informações de acesso.

### 11.1. Requisitos e cronologia

| Horário BRT | UTC | Registro | Evidência técnica |
|---|---|---|---|
| 31/10/2026 23:00:25 | 01/11 02:00:25 | [Painel: a028068b6591c5d9bd000a2f4c97982aafc8c9ab](https://github.com/Softdown-prog/Painel/commit/a028068b6591c5d9bd000a2f4c97982aafc8c9ab) | Tarefas SSH em unidades systemd do host, independentes do processo da API, consulta posterior ao estado e à saída. |
| 31/10/2026 23:18:37 | 01/11 02:18:37 | [Painel: e7b2ac95dad19877396fc34d42de593a4e87a96b](https://github.com/Softdown-prog/Painel/commit/e7b2ac95dad19877396fc34d42de593a4e87a96b) | Identificação de reinício do host, distinção de falha transitória do systemd e proteção contra execução duplicada. |
| 01/11/2026 02:31:17 | 01/11 05:31:17 | Solicitação de Rodrigo recuperada do histórico | Worker na VPS que recebe tarefas JSON, executa, valida, registra resultado e passa à próxima automaticamente, sem pedidos manuais repetidos. |
| 01/11/2026 02:35:50 | 01/11 05:35:50 | [Data_libray: 1587a54d8c1db508de8204af64279f0cd66bdcd7](https://github.com/Softdown-prog/Data_libray/commit/1587a54d8c1db508de8204af64279f0cd66bdcd7) | Fila JSON sequencial de validação, resultados JSONL e retomada de lote; workflow opcional na VPS. |
| 01/11/2026 02:53:33 | 01/11 05:53:33 | Solicitação de Rodrigo recuperada do histórico | VPS como centro de execução contínua, independente da disponibilidade do GitHub Actions; trabalho durante ausência do usuário. |
| 01/11/2026 03:00:02 | 01/11 06:00:02 | [Data_libray: 1f610238ac6ffa923b58b40e8edabc7697017f03](https://github.com/Softdown-prog/Data_libray/commit/1f610238ac6ffa923b58b40e8edabc7697017f03) | Daemon autônomo local com fila persistente, checkpoints, retomada após interrupções, revalidação periódica e limites de recursos. |

### 11.2. Código original e correspondências delimitadas

- **Independência da interface/API:** [operations/terminal_host_jobs.py](https://github.com/Softdown-prog/Painel/blob/a028068b6591c5d9bd000a2f4c97982aafc8c9ab/operations/terminal_host_jobs.py) e [server/terminal-persistent.ts](https://github.com/Softdown-prog/Painel/blob/a028068b6591c5d9bd000a2f4c97982aafc8c9ab/server/terminal-persistent.ts). A unidade systemd pertence ao host; o processo da API pode reiniciar sem encerrar a tarefa SSH. A ativação era opt-in e dependia de instalação no host.
- **Reconciliação de falhas:** [operations/terminal_host_jobs.py](https://github.com/Softdown-prog/Painel/blob/e7b2ac95dad19877396fc34d42de593a4e87a96b/operations/terminal_host_jobs.py) e testes históricos distinguem interrupção efetiva, indisponibilidade temporária e reinício do Ubuntu, sem relançar trabalho incerto automaticamente.
- **Fila e recuperação:** [scripts/batch_worker.py](https://github.com/Softdown-prog/Data_libray/blob/1587a54d8c1db508de8204af64279f0cd66bdcd7/scripts/batch_worker.py), [tests/test_batch_worker.py](https://github.com/Softdown-prog/Data_libray/blob/1587a54d8c1db508de8204af64279f0cd66bdcd7/tests/test_batch_worker.py) — validação sequencial a partir de catálogo, armazenamento de resultados e reaproveitamento de itens concluídos. O worker não escreve correções arbitrárias.
- **Supervisor contínuo:** [scripts/vps_daemon.py](https://github.com/Softdown-prog/Data_libray/blob/1f610238ac6ffa923b58b40e8edabc7697017f03/scripts/vps_daemon.py), [deploy/systemd/data-library-worker.service](https://github.com/Softdown-prog/Data_libray/blob/1f610238ac6ffa923b58b40e8edabc7697017f03/deploy/systemd/data-library-worker.service) e [tests/test_vps_daemon.py](https://github.com/Softdown-prog/Data_libray/blob/1f610238ac6ffa923b58b40e8edabc7697017f03/tests/test_vps_daemon.py). Serviço reiniciável com limites de CPU, RAM e processos; gravação persistente e retomada sem depender de uma conversa ativa.

O marco inicial do jillclimb identificado na §10.3 é de 05/12 às 22:01:10 BRT. As quatro revisões Softdown acima antecedem esse marco por 34 dias completos. A correspondência é de objetivos de persistência, retomada, independência do controlador e preservação de trabalho confirmado. O Painel possui supervisão de processos SSH, e a Data Library valida exemplos de código; jillclimb é um interpretador de JavaScript/WASM com snapshots de estado da máquina virtual. A natureza das unidades recuperadas é diferente. O registro não demonstra que houve transferência de código, nem comprova que se tratava de um gerador autônomo de código nessa data. Nenhum teste, compilação, operação na VPS ou CI foi executado nesta passagem.

## 12. Histórico técnico de execução e recuperação — CH Blender e Painel (setembro–outubro de 2026)

**Revisão documental de 24/12/2026.** Foram pesquisadas mensagens de commits de setembro e outubro nos repositórios Painel e Ch_blender; para a origem do CH Blender, a busca foi estendida exclusivamente aos arquivos dessa ferramenta no City Horizon, de onde houve a migração em 03/10. As revisões abaixo foram consultadas por SHA e diff; os recortes vinculam o conteúdo de arquivos nas respectivas versões. São 18 referências adicionais neste capítulo, complementando a §11 sem repetir seus quatro commits. Os marcos gerais do CH Blender já aparecem em material anterior; aqui se detalham as rotinas específicas. A busca por SHA em todo o acervo não foi exaustiva (limites de indexação e taxa da busca). Datas são os metadados de commit retornados pelo GitHub, convertidos para BRT (UTC−03:00); não representam necessariamente a primeira concepção, implantação ou execução em produção.

### 12.1. Inventário cronológico das revisões inspecionadas

| Data/hora BRT | Data/hora UTC | Repositório e SHA completo | Implementação ou verificação histórica |
|---|---|---|---|
| 21/09/2026 20:01:15 | 21/09/2026 23:01:15 | [City-horizon-: b801068a7f50519ce7692e365a8d1ff779f30ad5](https://github.com/Softdown-prog/City-horizon-/commit/b801068a7f50519ce7692e365a8d1ff779f30ad5) | Worker determinístico para jobs de agentes; valida contrato, executa Blender headless e emite relatório de entradas e saídas com hashes. |
| 21/09/2026 20:01:43 | 21/09/2026 23:01:43 | [City-horizon-: 45d3c8257c0339c5ce22540319fe933f42994e8d](https://github.com/Softdown-prog/City-horizon-/commit/45d3c8257c0339c5ce22540319fe933f42994e8d) | CLI programática `run-job`, `doctor` e contrato de máquina; serializa relatório ou erro estruturado. |
| 27/09/2026 00:55:21 | 27/09/2026 03:55:21 | [City-horizon-: b852484ee37d1a678c0900bec76cc4f71f7d2a7a](https://github.com/Softdown-prog/City-horizon-/commit/b852484ee37d1a678c0900bec76cc4f71f7d2a7a) | Validação antes de iniciar Blender e restauração de estado de cena durante proxy; relatórios individuais mesmo quando outra renderização falha. |
| 03/10/2026 09:39:17 | 03/10/2026 12:39:17 | [Ch_blender: 76172a8c6afb9c39fc21e9961a5f9763e188507f](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | Migração da ferramenta, CLI, worker, contratos e jobs para repositório independente (não é a origem do worker). |
| 03/10/2026 12:44:43 | 03/10/2026 15:44:43 | [City-horizon-: 08f22d4aed919a322df249f7424c0b7ddb52e8cd](https://github.com/Softdown-prog/City-horizon-/commit/08f22d4aed919a322df249f7424c0b7ddb52e8cd) | Pool limitado e determinístico, validação de todos os jobs e isolamento de falhas e saídas. |
| 03/10/2026 21:05:03 | 04/10/2026 00:05:03 | [Ch_blender: b07159fe52388a23339ee7ba82d9031bbb89089a](https://github.com/Softdown-prog/Ch_blender/commit/b07159fe52388a23339ee7ba82d9031bbb89089a) | Sincronização do pool com o CH Blender independente, CLI, documentação, testes e execução no runner Windows. |
| 25/10/2026 20:39:04 | 25/10/2026 23:39:04 | [Painel: cc1b3c7bbb2f2c664ffb5749238a8124930e454a](https://github.com/Softdown-prog/Painel/commit/cc1b3c7bbb2f2c664ffb5749238a8124930e454a) | Máquina de estados de publicação durável em JSON e reconciliação após reinicialização da API. |
| 25/10/2026 20:39:41 | 25/10/2026 23:39:41 | [Painel: 5d6dec0d8b20952cef1e6c357333b6ce64297090](https://github.com/Softdown-prog/Painel/commit/5d6dec0d8b20952cef1e6c357333b6ce64297090) | Mantém a fase de staging até conclusão da operação e inspeciona a candidata para retomar com segurança. |
| 25/10/2026 20:39:45 | 25/10/2026 23:39:45 | [Painel: 49bc70c1723b3b6c82128b1c715acebe1060c9af](https://github.com/Softdown-prog/Painel/commit/49bc70c1723b3b6c82128b1c715acebe1060c9af) | Integração do worker e rotas autenticadas na API. |
| 25/10/2026 20:39:52 | 25/10/2026 23:39:52 | [Painel: 5b6a718339f66d7bbfa7d4daf9a6c0de74957cc9](https://github.com/Softdown-prog/Painel/commit/5b6a718339f66d7bbfa7d4daf9a6c0de74957cc9) | Overlay de implantação opt-in; recurso não habilitado por padrão. |
| 25/10/2026 20:40:34 | 25/10/2026 23:40:34 | [Painel: f9ca363bae01fb50238629ecfa44d6085a2d7358](https://github.com/Softdown-prog/Painel/commit/f9ca363bae01fb50238629ecfa44d6085a2d7358) | Interface enfileira operação no servidor; polling apenas para apresentação, sem depender de aba aberta. |
| 25/10/2026 20:41:53 | 25/10/2026 23:41:53 | [Painel: 1c2da892c47d661eaa54b7904642f16941d98838](https://github.com/Softdown-prog/Painel/commit/1c2da892c47d661eaa54b7904642f16941d98838) | Testes de transições, retomada após reinício, preservação de backup, deadline e armazenamento corrompido. |
| 30/10/2026 06:08:40 | 30/10/2026 09:08:40 | [Painel: 4283d3e78fa3acf458934d3d889ea8b4056c6bf9](https://github.com/Softdown-prog/Painel/commit/4283d3e78fa3acf458934d3d889ea8b4056c6bf9) | Tratamento de HTTP 5xx, timeouts e transporte; operações mutáveis incertas exigem conferência. |
| 31/10/2026 22:33:56 | 01/11/2026 01:33:56 | [Painel: 0c880ea1f7fbbafd9ab0d5e884e26e1a49333e08](https://github.com/Softdown-prog/Painel/commit/0c880ea1f7fbbafd9ab0d5e884e26e1a49333e08) | Jobs SSH assíncronos em memória, polling, timeout, cancelamento e saída limitada. |
| 31/10/2026 22:39:08 | 01/11/2026 01:39:08 | [Painel: 3daf35ec0c88e5b573a20e915eff2ff8463e9c91](https://github.com/Softdown-prog/Painel/commit/3daf35ec0c88e5b573a20e915eff2ff8463e9c91) | Estado remoto incerto após perda de job da API em reinício; não presume conclusão. |
| 31/10/2026 23:15:36 | 01/11/2026 02:15:36 | [Painel: 4ceb3d92c06c04b951f2ffdc1f60c0d2c5028672](https://github.com/Softdown-prog/Painel/commit/4ceb3d92c06c04b951f2ffdc1f60c0d2c5028672) | Retenção privada de metadados e timer de limpeza no host, com requisito de instalação. |
| 31/10/2026 23:26:30 | 01/11/2026 02:26:30 | [Painel: 270d6cd9468576b1e8ba55d09c0a4ab7d0fb944a](https://github.com/Softdown-prog/Painel/commit/270d6cd9468576b1e8ba55d09c0a4ab7d0fb944a) | Rejeição de metadados corrompidos e limpeza segura de arquivos órfãos. |
| 31/10/2026 23:42:56 | 01/11/2026 02:42:56 | [Painel: 3fc823cac3ddb23e5d3b877825235201e196b748](https://github.com/Softdown-prog/Painel/commit/3fc823cac3ddb23e5d3b877825235201e196b748) | Serialização de polling e bloqueio de submissões duplicadas quando a execução é incerta. |

### 12.2. CH Blender: execução por contrato, validação e isolamento de falhas

- **21/09 — worker original no City Horizon:** [agent_worker.py, linhas 129–164](https://github.com/Softdown-prog/City-horizon-/blob/b801068a7f50519ce7692e365a8d1ff779f30ad5/tools/ch_blender/agent_worker.py#L129-L164) executa subprocessos, valida os tipos de operação permitidos e calcula os hashes dos artefatos. [run_job, linhas 254–284](https://github.com/Softdown-prog/City-horizon-/blob/b801068a7f50519ce7692e365a8d1ff779f30ad5/tools/ch_blender/agent_worker.py#L254-L284) retorna relatório estruturado, identidade do Blender e hashes de job, entradas e saídas. Blob: `e85efb14254faf32cd085117bb90d3e293d91538`.
- **21/09 — interface para agentes:** [ch_blender_cli.py, linhas 33–74](https://github.com/Softdown-prog/City-horizon-/blob/45d3c8257c0339c5ce22540319fe933f42994e8d/tools/ch_blender/ch_blender_cli.py#L33-L74) invoca `run_job` com JSON e grava relatório tanto de sucesso quanto de erro. Blob: `1b03f3b6df6760e72ee26a3efbcc8cb72bf896a0`. O executor opera sobre contratos e scripts fornecidos; não é, por si, um modelo gerador de código.
- **27/09 — pré-validação e estado local:** [agent_worker.py, linhas 203–259](https://github.com/Softdown-prog/City-horizon-/blob/b852484ee37d1a678c0900bec76cc4f71f7d2a7a/tools/ch_blender/agent_worker.py#L203-L259) valida caminho, formato, fase, parâmetros e correspondência de saída antes de renderizar; [scene_gate.py, linhas 225–298](https://github.com/Softdown-prog/City-horizon-/blob/b852484ee37d1a678c0900bec76cc4f71f7d2a7a/tools/ch_blender/scene_gate.py#L225-L298) restaura parâmetros e visibilidade da cena em bloco `finally` após o proxy. Blobs: `ea3aa9795db2a206603e9cecf72713e3f369f0e1`, `a29f699376966fcde0a1bfb3a4eaeb60f284c353`. É recuperação de estado local dentro do processo, não checkpoint persistente de uma máquina virtual.
- **03/10 — migração e pool:** [worker_pool.py original no City Horizon](https://github.com/Softdown-prog/City-horizon-/blob/08f22d4aed919a322df249f7424c0b7ddb52e8cd/tools/ch_blender/worker_pool.py) (blob `63a23cf722635d5d0258618b1ff8bd31e3bd4c96`) e [versão sincronizada no Ch_blender](https://github.com/Softdown-prog/Ch_blender/blob/b07159fe52388a23339ee7ba82d9031bbb89089a/tools/ch_blender/worker_pool.py) (blob `7b57b7ac56aba202434024d132302dc6d5d0a18d`). A [versão sincronizada, linhas 95–133](https://github.com/Softdown-prog/Ch_blender/blob/b07159fe52388a23339ee7ba82d9031bbb89089a/tools/ch_blender/worker_pool.py#L95-L133) rejeita IDs e diretórios de saída duplicados; [linhas 141–201](https://github.com/Softdown-prog/Ch_blender/blob/b07159fe52388a23339ee7ba82d9031bbb89089a/tools/ch_blender/worker_pool.py#L141-L201) transformam falhas em relatórios JSON individuais; [linhas 204–244](https://github.com/Softdown-prog/Ch_blender/blob/b07159fe52388a23339ee7ba82d9031bbb89089a/tools/ch_blender/worker_pool.py#L204-L244) usam `ThreadPoolExecutor`, capturam resultados na ordem definida e consolidam sucesso/falha. A documentação [WORKER_POOL.md](https://github.com/Softdown-prog/Ch_blender/blob/b07159fe52388a23339ee7ba82d9031bbb89089a/tools/ch_blender/WORKER_POOL.md) confirma que a falha de uma renderização não cancela as demais. Não se constatou fila durável que reconstitua automaticamente futures após a morte do processo nessa revisão; os relatórios são arquivos, não snapshots do interpretador.

### 12.3. Painel: publicação no servidor, persistência e retomada em 25/10

O registro mais diretamente relacionado à continuidade de tarefas após indisponibilidade da interface, nesta rodada, é o mecanismo de publicação GitHub→VPS. O arquivo histórico [server/publications.ts](https://github.com/Softdown-prog/Painel/blob/5d6dec0d8b20952cef1e6c357333b6ce64297090/server/publications.ts) (blob `a3ee601962e105867792ca01e2d4174f5478e507`) contém:

1. [Linhas 29–57](https://github.com/Softdown-prog/Painel/blob/5d6dec0d8b20952cef1e6c357333b6ce64297090/server/publications.ts#L29-L57): leitura validada, JSON com limite de histórico, gravação em arquivo temporário e substituição atômica por rename; transição de fases registrada em disco.
2. [Linhas 79–120](https://github.com/Softdown-prog/Painel/blob/5d6dec0d8b20952cef1e6c357333b6ce64297090/server/publications.ts#L79-L120): recuperação de importações pelo registro existente e tentativa única com a mesma revisão aprovada após perda do progresso em memória; deadline conduz a revisão humana.
3. [Linhas 122–162](https://github.com/Softdown-prog/Painel/blob/5d6dec0d8b20952cef1e6c357333b6ce64297090/server/publications.ts#L122-L162): reconciliação de candidata, verificação de SHA e saúde do container, promoção condicionada ao estado efetivo; preservação da versão anterior e estado de atenção em caso de divergência. A correção de staging evita avançar a fase prematuramente.
4. [Linhas 164–180](https://github.com/Softdown-prog/Painel/blob/5d6dec0d8b20952cef1e6c357333b6ce64297090/server/publications.ts#L164-L180): ciclo do worker de 3 segundos, bloqueio de ciclos simultâneos no processo, recuperação da primeira tarefa não terminal a partir do estado armazenado. O worker depende do recurso habilitado e da API voltar a funcionar; não continua executando seu próprio código enquanto o processo da API está morto.
5. [projects-ui.ts](https://github.com/Softdown-prog/Painel/blob/f9ca363bae01fb50238629ecfa44d6085a2d7358/projects-ui.ts): a interface solicita o job e consulta o estado; fechar a aba não cancela a publicação no servidor. [server/publications.test.mjs](https://github.com/Softdown-prog/Painel/blob/1c2da892c47d661eaa54b7904642f16941d98838/server/publications.test.mjs) inclui regressões de fila persistida, retomada de staging, backup, timeout e corrupção do store. [Integração](https://github.com/Softdown-prog/Painel/blob/49bc70c1723b3b6c82128b1c715acebe1060c9af/server/api.mjs) invoca o worker habilitado; [overlay](https://github.com/Softdown-prog/Painel/blob/5b6a718339f66d7bbfa7d4daf9a6c0de74957cc9/server/compose.publications.yaml) documenta ativação opcional. Sem prova nesta revisão de ativação real na VPS naquela data.

### 12.4. Painel: evolução do terminal e incerteza após interrupção (30–31/10)

- [api-client.ts, linhas 6–53](https://github.com/Softdown-prog/Painel/blob/4283d3e78fa3acf458934d3d889ea8b4056c6bf9/api-client.ts#L6-L53) trata falhas HTTP 5xx (incluindo 502), problemas de transporte, resposta inválida e timeout, advertindo sobre resultado incerto de operações mutáveis. Blob `dffa89a0cb17310f396acf6655edb295b340b268`. É diagnóstico e proteção contra repetição, não prova de um incidente específico de HTTP 502.
- [terminal-jobs.ts](https://github.com/Softdown-prog/Painel/blob/0c880ea1f7fbbafd9ab0d5e884e26e1a49333e08/server/terminal-jobs.ts) (blob `c622418a17b3c78262fa342c172811059d0f632d`) usa jobs SSH assíncronos, cancelamento, limite de duração e saída, estado em memória e consulta de progresso. O cabeçalho do próprio código explicita a limitação: reiniciar a API pode interromper ou descartar os jobs; não é ainda o mecanismo persistente da §11. A [correção subsequente](https://github.com/Softdown-prog/Painel/blob/3daf35ec0c88e5b573a20e915eff2ff8463e9c91/angular/src/terminal.component.ts) trata o desaparecimento de job em execução como incerteza em vez de presumir conclusão.
- Após a introdução dos jobs próprios do host já documentada na §11, [terminal_host_jobs.py](https://github.com/Softdown-prog/Painel/blob/4ceb3d92c06c04b951f2ffdc1f60c0d2c5028672/operations/terminal_host_jobs.py) (blob `de7b3e07ff7bc9c9a9ed4ff01ac8aad689793839`) e o [timer de limpeza](https://github.com/Softdown-prog/Painel/blob/4ceb3d92c06c04b951f2ffdc1f60c0d2c5028672/operations/systemd/vps-panel-terminal-gc.timer) mantêm metadados privados e exigem limpeza periódica no host. Retenção após reboot não significa continuidade ininterrupta do processo SSH durante reboot.
- [terminal_host_jobs.py, linhas 72–85 e 140–188](https://github.com/Softdown-prog/Painel/blob/270d6cd9468576b1e8ba55d09c0a4ab7d0fb944a/operations/terminal_host_jobs.py#L72-L188) (blob `0305604afe90a0b69397da442c375a0b4c9fe27e`) valida metadados e aplica limpeza conservadora; no modo estrito, estado desconhecido impede início de novo job. [Testes](https://github.com/Softdown-prog/Painel/blob/270d6cd9468576b1e8ba55d09c0a4ab7d0fb944a/operations/test_terminal_host_jobs.py) cobrem as regressões.
- [terminal.component.ts, linhas 87–155 e 170–189](https://github.com/Softdown-prog/Painel/blob/3fc823cac3ddb23e5d3b877825235201e196b748/angular/src/terminal.component.ts#L87-L189) (blob `45af999b19ed9be7c13ed8c96d9b7aba296d5875`) protege a confirmação do comando, serializa consultas, usa época de job para rejeitar respostas obsoletas e bloqueia envios quando a execução anterior é incerta. [Testes E2E históricos](https://github.com/Softdown-prog/Painel/blob/3fc823cac3ddb23e5d3b877825235201e196b748/angular/e2e/terminal-jobs.spec.mjs) foram localizados pelo diff.

### 12.5. Síntese técnica e limites

O histórico registra três mecanismos distintos: (i) execução de scripts e lotes de renderização por contratos, com validação e isolamento de falhas em setembro/outubro; (ii) publicação de serviços com estado persistente e reconciliação em 25/10; (iii) terminal assíncrono e posterior execução SSH desvinculada do processo da API em 31/10, evoluindo a proteção contra duplicidade e falhas transitórias. São fatos sobre arquiteturas dos próprios projetos Softdown. O material não demonstra treinamento de um modelo autônomo de código nessas datas nem acesso por terceiros a conversas privadas. Não foram recuperadas novas transcrições originais anteriores a novembro nesta rodada. A interpretação comparativa deve preservar as distinções entre relatório, estado de workflow, processo de host e snapshot de VM. Nenhum teste, compilação, render, alteração de execução, operação na VPS ou CI foi solicitado nesta atualização exclusivamente documental.

## 13. Antecedentes de arquitetura do Solaris Code — outubro de 2026 (25/12/2026)

### 13.1. Revisões públicas e escopo

Esta complementação examina fontes públicas do repositório Softloadv4. As datas abaixo são metadados Git/GitHub convertidos para BRT; cada registro é separado de qualquer inferência sobre origem de implementações de terceiros. Não se reproduzem conversas privadas nem seu conteúdo neste documento.

| Data BRT | Registro público | Conteúdo verificável |
|---|---|---|
| 25/10 04:12:41 | [259faefdb5cba61a002c131c8ace788945197e0f](https://github.com/Softdown-prog/Softloadv4/commit/259faefdb5cba61a002c131c8ace788945197e0f) | Migração do rastreador de planos e extração de arquivos para TypeScript. |
| 28/10 19:21:44 | [Issue #65](https://github.com/Softdown-prog/Softloadv4/issues/65) | Especificação da arquitetura do Worker Agent: execução HTTP, roteamento e autorização de operações, capacidades de arquivos, compilação, testes, diagnóstico, MCP e Asset Forge; critérios de aceite e limites de recursos. |
| 28/10 19:48:08 | [PR #68](https://github.com/Softdown-prog/Softloadv4/pull/68) | Teste integrado do Worker HTTP real em workspace temporário, cobrindo criação, detecção de erro, edição, validação e relatório. |
| 28/10 20:35:19 | [1f192a6523a40dd184a6f880ae7a52884802686a](https://github.com/Softdown-prog/Softloadv4/commit/1f192a6523a40dd184a6f880ae7a52884802686a) | Merge do PR #68. |

### 13.2. Código e critérios de comparação

- [plan-tracker.ts](https://github.com/Softdown-prog/Softloadv4/blob/259faefdb5cba61a002c131c8ace788945197e0f/agent/src/capabilities/plan-tracker.ts), blob `017a3bf639b1801c65ee51f20fbacacc30798cda`: rastreador de planos e estados `pending`, `in_progress`, `completed`, com autorização por operação. Usa `Map` em memória e explicita a perda do estado após reinício do container. Trata-se de antecedente de acompanhamento de tarefas, não checkpoint durável.
- [Diff do PR #68](https://github.com/Softdown-prog/Softloadv4/pull/68/files): teste de 175 linhas que aciona o servidor HTTP do Worker em diretório temporário; verifica autenticação, criação de arquivos, detecção de build/teste, falha real em `node --check`, falha de teste, edição pontual, revalidação e relatório de etapas. Exercita também negação de exclusão, escape do workspace e render sem permissão, além de documentar capacidade placeholder de storage. O roteiro é determinístico: não comprova correção autônoma pelo modelo, integração do chat, deploy ou execução de longo prazo na VPS.

| Função | Solaris (25–28/10) | Comparação com §§6–12 |
|---|---|---|
| Planejamento e acompanhamento | Plano e itens com status em memória | Registro de progresso por tarefa; distinto da fila durável do Painel/Data Library e da restauração de frames de uma VM. |
| Autorização | Permissões por capacidade e restrição de comandos | Controle de operações do Worker; distinto da permissão de compilação dinâmica de um interpretador. |
| Verificação e correção | Teste HTTP executa verificação sintática, teste, edição e revalidação | Ciclo de verificação de artefatos em nível de projeto, distinto da validação de bytecode ou de snapshots. |
| Diagnóstico e relatório | Etapas registradas e resultado estruturado | Registro auditável de execução, sem equivalência automática com recibos/checkpoints do A7 Operator. |

### 13.3. Síntese e limites

Os registros ampliam a documentação cronológica de arquitetura de agentes da Softdown com fontes de outubro, anteriores às revisões de dezembro já examinadas. A §12 permanece a referência para continuidade de tarefas diante de falhas do Painel. As fontes não demonstram que um modelo continuava programando após uma falha HTTP 502, nem transferência de código ou acesso a dados privados por terceiros. O teste foi inspecionado em seu diff histórico; não foi executado nesta revisão. A alteração é exclusivamente documental.

## 14. Antecedente histórico do Solaris no Softload-engine-v4 (10/08/2026)

A revisão anterior do §13 é de outubro, mas não representa o início do desenvolvimento. A busca em um segundo repositório da organização, `Softdown-prog/Softload-engine-v4`, localizou registros de 10/08/2026 anteriores ao intervalo da exportação das conversas consultada. Na passagem inicial do §14, junho ou julho ainda não tinham sido corroborados; ver a nova localização de julho no §15; não se confunde ausência de registro localizado com ausência de desenvolvimento.

| Data BRT | Revisão | Conteúdo verificado |
|---|---|---|
| 10/08 11:24:40 | [053c4aae2959bae1ea4951aed77253435c83313c](https://github.com/Softdown-prog/Softload-engine-v4/commit/053c4aae2959bae1ea4951aed77253435c83313c) | Commit inicial do repositório, limitado ao README. |
| 10/08 11:29:32 | [6da3dd7a46415849435d7cc731a499e364d50e93](https://github.com/Softdown-prog/Softload-engine-v4/commit/6da3dd7a46415849435d7cc731a499e364d50e93) | Estrutura do Worker Agent do Solaris, roteamento de tarefas, ferramentas, políticas de segurança, orquestração Programador–Validador e documentação. |
| 10/08 12:20:51 | [9d05876e61d9af4069ade19f7b880914f751b713](https://github.com/Softdown-prog/Softload-engine-v4/commit/9d05876e61d9af4069ade19f7b880914f751b713) | Migração de rotas de chat, histórico e workspace; frontend `Solaris.jsx` e rota Solaris registrados no diff. |

### 14.1. Fontes do Worker verificadas na revisão histórica

- [agent.js:15–82](https://github.com/Softdown-prog/Softload-engine-v4/blob/6da3dd7a46415849435d7cc731a499e364d50e93/agent/src/agent.js#L15-L82), blob `7115b479734566939ca3081637cd64dd2384a058`: identifica explicitamente o worker como Solaris; organiza workspace compartilhável, permissões por papel, política de comandos e ferramentas.
- [coder-validator-loop.js:24–182](https://github.com/Softdown-prog/Softload-engine-v4/blob/6da3dd7a46415849435d7cc731a499e364d50e93/agent/src/orchestration/coder-validator-loop.js#L24-L182), blob `b8f313b2f93371b9495deb718c8e48cdc38005be`: executa uma etapa do Programador por callback, invoca o Validador com comando real, usa código de saída e feedback stdout/stderr na tentativa seguinte, limita tentativas (três por padrão) e admite tratamento de falha e rollback por callback. A decisão de edição do modelo é externa ao módulo.
- [build.js:20–110](https://github.com/Softdown-prog/Softload-engine-v4/blob/6da3dd7a46415849435d7cc731a499e364d50e93/agent/src/capabilities/build.js#L20-L110), blob `8985e587561319941e84a045609a5732915e7053`: detecta ambientes Node/npm, PHP/Composer, Laravel e Python; exige autorização e validação da política de comandos antes de build.
- [task-runner.js:1–70](https://github.com/Softdown-prog/Softload-engine-v4/blob/6da3dd7a46415849435d7cc731a499e364d50e93/agent/src/core/task-runner.js#L1-L70), blob `6f7f5defbe074ebc8a250cdf7734f8e6a92bcb50`: roteia a execução, mede duração e retorna resultado estruturado ou erro.
- [agent/README.md](https://github.com/Softdown-prog/Softload-engine-v4/blob/6da3dd7a46415849435d7cc731a499e364d50e93/agent/README.md), blob `a603333bb6776e2efa615a0d682117bb2c3e5f4b`: descreve investigadora, arquitetura, programação, validação, empacotamento e orquestração como papéis com permissões distintas; explicita capacidades ainda em stub.

### 14.2. Resultado

O histórico recuperado documenta o nome Solaris e código de execução supervisionada, validação iterativa e gerenciamento de falhas já em 10/08/2026, 111 dias corridos antes de 29/11 e 117 dias corridos antes de 05/12. O antecedente é anterior ao teste integrado de outubro. O código histórico não foi executado nesta revisão; não se afirma integração operacional de todas as capacidades, persistência após reinício, nem uso por terceiros. A busca por data anterior permanece limitada aos registros acessíveis; os commits das fontes examinadas são preservados por SHA.

## 15. Registros mais antigos do Solaris — julho e agosto de 2026

A busca retroativa em outros repositórios da organização localizou um marco anterior ao §14 e uma revisão de código imediatamente anterior à importação no Softload-engine-v4. Distingue-se a presença do nome do projeto da presença efetiva de código.

| Data BRT | Registro | Natureza |
|---|---|---|
| 24/07/2026 14:03:15 | [Ollama-Solaris_code — 020b9d629a4902b1d4d844ecd0aba2558533f38f](https://github.com/Softdown-prog/Ollama-Solaris_code/commit/020b9d629a4902b1d4d844ecd0aba2558533f38f) | Commit inicial, com README de uma linha contendo o nome Ollama-Solaris_code. O registro confirma o nome e a existência do repositório em julho; não contém uma implementação executável. |
| 09/08/2026 19:12:16 | [agent — edae338eb63e1138bd35502dcb3fc86728c717a8](https://github.com/Softdown-prog/agent/commit/edae338eb63e1138bd35502dcb3fc86728c717a8) | Upload da árvore do Worker: Dockerfile, README, roteador, executor de tarefas, capabilities de código e ferramentas, protocolo, políticas de segurança e ciclo Programador–Validador. |
| 10/08/2026 11:29:32 | [Softload-engine-v4 — 6da3dd7a46415849435d7cc731a499e364d50e93](https://github.com/Softdown-prog/Softload-engine-v4/commit/6da3dd7a46415849435d7cc731a499e364d50e93) | Nova publicação examinada no §14, com os quatro blobs abaixo idênticos aos do dia anterior. |

### 15.1. Continuidade verificável por identidade de conteúdo

| Arquivo em 09/08 (repositório agent) | Blob idêntico em 09/08 e 10/08 |
|---|---|
| [agent.js](https://github.com/Softdown-prog/agent/blob/edae338eb63e1138bd35502dcb3fc86728c717a8/agent/src/agent.js) | `7115b479734566939ca3081637cd64dd2384a058` |
| [coder-validator-loop.js](https://github.com/Softdown-prog/agent/blob/edae338eb63e1138bd35502dcb3fc86728c717a8/agent/src/orchestration/coder-validator-loop.js) | `b8f313b2f93371b9495deb718c8e48cdc38005be` |
| [build.js](https://github.com/Softdown-prog/agent/blob/edae338eb63e1138bd35502dcb3fc86728c717a8/agent/src/capabilities/build.js) | `8985e587561319941e84a045609a5732915e7053` |
| [task-runner.js](https://github.com/Softdown-prog/agent/blob/edae338eb63e1138bd35502dcb3fc86728c717a8/agent/src/core/task-runner.js) | `6f7f5defbe074ebc8a250cdf7734f8e6a92bcb50` |

A igualdade dos blobs comprova identidade dos quatro conteúdos entre as duas revisões da Softdown. O primeiro registro do nome recuperado nesta rodada é de 24/07; o código efetivamente inspecionado está registrado em 09/08. A pesquisa não localizou ainda uma revisão de junho contendo o Solaris nem código executável no primeiro commit do repositório de julho. Não foram executados testes ou alterados os fontes históricos; este complemento é documental.
