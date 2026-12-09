# V3.3 — aprendizado de correções revisadas

Piloto de memória supervisionada por exemplos, em CPU. Não treina os
pesos V1/V2, não infere anatomia, não copia pixels nem aprova arte.
Reutiliza a V3.0 para validar a origem de cada exemplo e testar
sugestões em uma referência diferente.

## Corpus privado
Manifesto A7_CORRECTION_LEARNING_MANIFEST_V1, projectId e examples
(1..64). Cada entrada tem family, split (train/validation/test),
manifest (V2.9), corpus (S2), target (PNG L), targetSha256, budget
(2..25), decision (accept/reject), reviewedCritiqueSha256. Caminhos
relativos ao manifesto; componentes relativos ao manifesto V2.9.
O operador deve inspecionar baseline e candidato antes da decisão.
O build recompõe a crítica original e exige hash exato e melhora.
Hash não autentica a pessoa que revisou. Rejeições são registradas
mas não são exemplos positivos. Famílias e fontes dos alvos não podem
cruzar splits; máscaras alvo idênticas são rejeitadas. Catálogo de
componentes pode ser compartilhado. Variantes próximas precisam de
agrupamento manual; não deduz famílias de imagens.

```sh
python -m visitor_forge_2d.correction_learning build reviews.json --output corrections.json
python -m visitor_forge_2d.correction_learning fit --corrections corrections.json --corrections-sha HASH --output memory.json
python -m visitor_forge_2d.correction_learning evaluate --corrections corrections.json --corrections-sha HASH --output validation.json
```

Aprende somente translações puras de magnitude <=10% em coordenadas
normalizadas pelo canvas. Escalas permanecem fora deste domínio.
Agrupa por categoria/papel; exige pelo menos duas famílias de treino
aceitas. Contexto: centro e dimensões relativas do slot; seleciona
um exemplo mais próximo por família, distância máxima por dimensão
.15, mediana de deslocamento, abstenção quando divergência >.025.
Limiar experimental, não probabilidade. Modelo determinístico, sem
steps, NumPy ou dependência adicional. Avaliação compara erro médio
de distância de deslocamento previsto com baseline de deslocamento
zero, macro por família, cobertura e sugestões sobre casos rejeitados.
Não é avaliação artística; usar --split test somente após congelar
parâmetros. O modelo é recomposto do corpus exato em cada comando.

## Aplicação medida
```sh
python -m visitor_forge_2d.correction_learning apply --corrections corrections.json --corrections-sha HASH --manifest new.json --corpus parts.json --target mask.png --target-sha HASH_ALVO --family nova-familia --output application-dir
```
Rejeita famílias, fontes de alvo e máscaras usadas no treino.
Para cada slot, tenta no máximo uma sugestão, sem alterar primitivas,
paleta, escala (exceto arredondamento de 6 casas) ou pins.
Até 25 renderizações da composição, incluindo baseline; previews
do catálogo são adicionais. Só mantém tentativa se dominar métricas
da V3.0 (IoU +.01, contorno, regiões internas e erro de pixels).
Sem ganho, mantém baseline. Exporta receitas e PNGs antes/depois
com relatório e hashes. A etapa exige máscara-alvo conhecida;
não é desenho autônomo e não comprova generalização pela aplicação.
Encaixes V3.1 continuam uma verificação separada: revalidar antes de
usar o candidato. Nenhuma gravação em banco, Drive, R2 ou VPS.
Não publicar receitas automaticamente. Homologar com famílias reais
antes de aumentar orçamento ou introduzir aprendizado de materiais.

Continuação: [materiais e tonalidades V3.4](A7_MATERIAL_LEARNING.md).
