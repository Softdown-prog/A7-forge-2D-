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
