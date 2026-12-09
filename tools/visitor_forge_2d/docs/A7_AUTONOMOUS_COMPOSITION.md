# V3.5 — executor integrado de composição procedural 2D

Piloto de orquestração local em CPU. Executa V2.9, V3.1, V3.0,
V3.3 e V3.4 sobre uma mesma composição, usando componentes V3.2
somente depois de revisão explícita. Não é um gerador a partir de
texto livre nem aprende anatomia ou produz partes inéditas sem
referências revisadas. Não altera os pesos V1/V2, a VPS ou o jogo.

## Entrada
Manifesto semântico V2.9 (slots, categorias, caixas, referências,
paleta e componentes revisados) e corpus S2. Job separado:
```json
{"contract":"A7_AUTONOMOUS_COMPOSITION_JOB_V1",
 "manifestSha256":"HASH_REAL","constraintsSha256":"HASH_REAL",
 "materialCorpusSha256":null,"correctionCorpusSha256":null,
 "targetSha256":null,"family":"novo-asset","materialSlots":{},"budget":12}
```
Hashes obrigatórios correspondem aos artefatos fornecidos; campos
opcionais nulos exigem ausência do arquivo. Com mais de um slot,
restrições V3.1 são obrigatórias (soquetes vinculados a revisões).
MaterialSlots associa cada slot de paleta a um rótulo revisado,
ex.: {"wood":"wood"}; exige corpus V3.4. Memória V3.3 exige alvo
binário PNG L e família/fontes do alvo fora do treino de correções.
Hash não autentica revisões. A família é informada pelo operador.

```sh
python -m visitor_forge_2d.autonomous_composition --job job.json --manifest composition.json --corpus parts.json --constraints sockets.json --output candidate-dir
```
Opcionais: --materials materials.json --corrections corrections.json
--target target.png, com hashes correspondentes no job.

## Ordem e garantias
1. Revalida seleção semântica, pins, recibos e paletas; bloqueia
   lacunas ou ambiguidades, sem fabricar partes.
2. Renderiza baseline, verifica encaixes/oclusão/sobreposição e
   resolve por translação topológica V3.1 quando necessário.
3. Se existe alvo, tenta sugestões V3.3 e ajustes locais V3.0.
   Cada tentativa deve manter todas as restrições declaradas e
   dominar métricas geométricas do estado atual. Resultado final
   não pode regredir contra baseline, IoU e F1 >= .90, diferença
   de regiões fechadas zero. Se alinhar conflitar com alvo, bloqueia.
4. Aplica somente paletas explícitas V3.4 com perfil disponível;
   alfa deve permanecer idêntico byte a byte, revalida encaixes.
5. Exporta candidato apenas se todos os gates aplicáveis passam.
   Sem alvo, targetValidated=false: não inventa aprovação visual.

Canvas <=256 por eixo, até 8 slots e 3..12 renderizações completas
(inclui baseline, alinhamento e recoloração; previews de catálogo
e máscaras individuais V3.1 são adicionais). Busca local limitada,
não garante solução global. Um orçamento esgotado pode bloquear
mesmo com solução possível; não relaxar gates para gerar resultado.
As máscaras de encaixe verificam apenas restrições declaradas.
Gradiente do renderer é vertical no canvas global, não material
físico ou iluminação inferida. Não mede fidelidade cromática do
asset composto.

## Saída e homologação
result.json, semantic-plan.json e baseline quando resolvido.
Apenas status candidate inclui candidate.png e candidate-recipe.json.
Saídas locais exclusivas, hashes, trilha de tentativas, nenhuma
aprovação de arte ou promoção runtime. Testes sintéticos integram
encaixe/material, alvo/memória, retenção, bloqueios e hashes.
Próximo marco: homologação ponta a ponta em famílias reais do
acervo privado (com revisão de candidatos), medir cobertura,
qualidade, duração e memória; não confundir CI com treinamento.

Continuação: [homologação privada V3.6](A7_COMPOSITION_BENCHMARK.md).
