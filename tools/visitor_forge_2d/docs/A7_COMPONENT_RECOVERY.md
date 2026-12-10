# V3.7 — recuperação de lacunas geométricas (pré-V4)

O piloto Baú da Maré revelou bloqueio de seleção semântica antes
da renderização: a tampa não tinha geometria revisada compatível
no catálogo sintético de duas partes. A V3.2 já consegue testar
primitivas de uma máscara original. Esta etapa liga as duas
capacidades sem alterar a seleção nem o benchmark.

## Execução privada

O executor recompõe a seleção V2.9 e exige o hash do plano
bloqueado. Só tenta slots sem componente compatível e sem pin;
ambiguidade e pins não são resolvidos por substituição. Para cada
slot desejado, fornecer bytes da fonte e da máscara S2 exata,
paleta explicitamente presente no manifesto e ID novo de proposta.
O formulário S2 é reconstruído do recibo e seu hash conferido.
Autoria V3.2 recalcula o recibo e exige os mesmos gates de IoU,
contorno e regiões internas. Máximo 8 tentativas por job.

Exemplo para o lote privado do DOT, dentro de input/:
```json
{
 "contract":"A7_COMPONENT_RECOVERY_JOB_V1",
 "manifestSha256":"HASH_DO_MANIFESTO_V29",
 "blockedPlanSha256":"HASH_DO_PLANO_SEMANTICO_BLOQUEADO",
 "evidence":{"lid":{"source":"reference.png","annotation":"annotation-lid.png",
 "style":{"knowledgeId":"proposal/bau-lid","label":"lid wood",
 "tags":["lid","wood"],"paletteSlot":"wood",
 "palette":{"wood":{"top":"#ad7248","bottom":"#654035"}}}}}
}
```
Os hashes vêm de input/job.json e output/.../semantic-plan.json.
Caminhos de evidência relativos ao job de recuperação.

```sh
python -m visitor_forge_2d.component_recovery --job input/recovery-job.json --manifest input/composition.json --corpus input/parts.json --output recovery-out
```

Saída exclusiva: recovery.json, blocked-semantic-plan.json e
subdiretórios por slot com authoring.json; se os gates passarem,
candidate.png, recipe.json, component-form.json e recibo observado.
Status review_required não aprova nem cria composição completa.
O plano original continua bloqueado. Se não passar, guardar as
tentativas e não exportar geometria abaixo dos gates.

## Separação de avaliação e aprendizado

Propostas usam a própria máscara-alvo; são ajuste condicionado,
não generalização. Mesmo quando o alvo é treino, este executor
não promove propostas. Se veio de validation/test, não inserir
em nenhum catálogo de treino da avaliação congelada. Manter
o benchmark original, revisar visualmente e obter outra família
independente de treino; uma nova avaliação exige alvos inéditos.
Soquetes vinculados a revisões antigas não podem ser reaproveitados
automaticamente. A V3.5 continua exigindo componentes revisados
e restrições coerentes. Não alterar banco, Drive, VPS ou publicar
imagens privadas. A recuperação não substitui a auditoria Astra
nem define a arquitetura V4.0.

Continuação: [otimização de receitas V3.8](A7_PRIMITIVE_OPTIMIZATION.md).
