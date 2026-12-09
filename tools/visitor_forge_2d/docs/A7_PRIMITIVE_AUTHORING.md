# V3.2 — autoria procedural de primitivas 2D a partir de máscara

Piloto offline, determinístico e independente dos pesos V1/V2.
Recebe uma máscara de parte original explicitamente anotada (S2),
recalcula o recibo contra a fonte e exige o hash previamente aceito.
Não infere rótulos, não recupera a autoria original e não copia
pixels da imagem para o novo desenho. A cor vem de paleta explícita.

## Execução
```sh
python -m visitor_forge_2d.primitive_authoring --form part.json --source source.png --annotation mask.png --receipt-sha HASH_REAL --style style.json --output fit-dir
```
Exemplo de style.json:
```json
{"knowledgeId":"pilot/wood-piece","label":"wood piece","tags":["wood"],
 "paletteSlot":"wood","palette":{"wood":{"top":"#AABBCC","bottom":"#667788"}}}
```
A máscara nativa deve ter até 256 pixels por eixo. Não reduzir
silenciosamente máscaras maiores. O piloto usa uma superfície/paleta;
não infere material, iluminação, pose ou textura.

## Algoritmo
Testa retângulo, elipse, três raios de canto, envoltória convexa
(limitada a 64 vértices), variações com recortes internos e união
de retângulos de regiões contíguas (até 24; sem fallback por pixel).
No máximo 13 alternativas e 32 primitivas em uma camada. A envoltória
convexa não representa concavidades complexas; regiões pequenas e
formas irregulares podem bloquear. Nenhuma malha volumétrica.
Reutiliza o renderer 2D e mede a máscara resultante na resolução nativa.

Gate experimental: IoU >= .90, F1 de contorno >= .90 e diferença de
pixels internos fechados igual a zero. Entre alternativas aprovadas
prefere maior IoU, depois F1, depois menor número de primitivas.
Revalida via knowledge_component_review.prepare. Quando nenhum
candidato passar, emite apenas diagnóstico blocked, não receita ruim.

## Artefatos e revisão
authoring.json registra todas as tentativas e hashes; candidato
válido inclui component-form.json, component-receipt.json,
recipe.json e candidate.png RGBA. O formulário pode ser usado
diretamente no fluxo V2.9 **depois** da revisão explícita do recibo
pelo operador; o resultado automático não aprova geometria nem arte.
A proveniência da geração automática está no recibo authoring.json;
preservá-lo junto aos artefatos. Não sobrescreve nem grava em banco,
Drive, R2 ou VPS. A avaliação ajusta ao alvo conhecido; não demonstra
generalização nem capacidade de desenhar sem referência. Homologar
com máscaras reais diversas antes de ampliar. Próxima etapa:
aprendizado supervisionado a partir de correções e novas famílias.

Continuação: [aprendizado de correções V3.3](A7_CORRECTION_LEARNING.md).
