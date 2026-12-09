# V3.1 — encaixes 2D com soquetes explícitos

Continua V2.9/V3.0 sem mudar seus contratos. Alinha posições de
componentes revisados, não inventa anatomia ou articulações. Não usa
malha 3D nem pixels originais no desenho.

## Contrato
Arquivo JSON separado, vinculado ao hash do manifesto V2.9:
```json
{"contract":"A7_SEMANTIC_ATTACHMENTS_V1","manifestSha256":"HASH_REAL",
 "attachments":[{"parent":{"slot":"body","revision":"REVISAO_REAL","point":[20,10]},
                 "child":{"slot":"lid","revision":"REVISAO_REAL","point":[20,30]},
                 "tolerance":1,"maxTranslation":24,"contactRadius":3}],
 "overlaps":[{"a":"body","b":"lid","minFraction":0,"maxFraction":0.3}],
 "visibility":[{"slot":"body","minFraction":0.7}]}
```
Pontos em coordenadas locais do canvas do componente (não da folha),
com revisão exata. Conferir manualmente cada soquete. A transformação
usa o mesmo posicionamento proporcional do motor 2D. Cada filho tem
um pai; grafo sem ciclos, raízes permanecem fixas. Até 23 encaixes,
48 pares de sobreposição e 24 slots. Tolerância 0..8px, raio 1..8px,
translação máxima por filho 0..256px. Canvas <=256 por eixo.

Verifica distância de pontos, presença de pixels nos dois raios,
interseção de máscaras dividida pela menor área, e fração visível
por slot após oclusão pelas máscaras dos slots posteriores. Máscaras
renderizadas separadamente com alfa >=128. Proximidade de pixels aos
soquetes não demonstra contato contínuo exato ou anatomia correta;
restrições de sobreposição mínimas podem exigir contato real.
Somente pares explicitamente listados são avaliados. Sem inferência
automática de sobreposição permitida, rotação, IK ou escala.

## Operação offline

```sh
python -m visitor_forge_2d.semantic_attachments manifest.json --corpus parts.json --constraints sockets.json --output attachment-dir
```

Se o baseline satisfaz todos os critérios, não muda. Caso contrário,
resolve em ordem topológica, por translação dos filhos, e mede novamente.
Não extrapola canvas ou orçamento. Somente se todas as restrições
passarem exporta candidate.png e candidate-recipe.json. Caso contrário
emite blocked e preserva baseline.png/recipe e relatório. O algoritmo
não faz busca global, portanto uma configuração válida pode existir
mesmo quando esta tentativa falha. Mantém IDs, revisões, escalas,
paleta e ordem das camadas (arredondamento até 6 casas). A fase V3.0
continua separada: encaixe aprovado por estas regras não implica melhora
de IoU com alvo, nem vice-versa. Para uso conjunto, conferir ambas as
métricas antes de aprovação visual. Sem gravação em banco, R2, Drive,
VPS ou promoção. Testes sintéticos não substituem referências reais.

Continuação: [autoria de primitivas V3.2](A7_PRIMITIVE_AUTHORING.md).
