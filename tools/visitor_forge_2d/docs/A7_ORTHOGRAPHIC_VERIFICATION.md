# Lote 004 — sólidos convexos e projeção ortográfica

Consumidor opcional de A7_VOLUME_CORPUS_V1, A7_VOLUME_SAMPLE_V1 e
A7_CONVEX_SOLID_PROJECTION_V1, revisão Dataset
6f94c533807ecf83c727e70a793a1dcdf5b828eb. Módulo público
visitor_forge_2d.orthographic_geometry, reutilizando cross/subtract
de volume_geometry. Não modifica os renderizadores existentes.
O solver recebe família, dimensões e câmera; calcula malha convexa,
orientação, normais, profundidade, faces visíveis, caminhos Canvas
e silhueta; não recebe alvo, medidas ou seed. Verifica volume
fechado, planicidade, convexidade, incidência de arestas, Euler,
volume analítico (ou limite da aproximação elipsoidal), área de
cada face projetada e cobertura da silhueta. Coordenadas Y para
baixo; yaw/elevação em radianos; profundidade maior = mais próxima.

Dez famílias: box, triangular_prism, hexagonal_prism, roof_wedge,
pyramid, frustum, cylinder_polygonal, cone_polygonal, octahedron,
ellipsoid_polygonal. Cilindro/cone com 24 lados; elipsoide com
16 meridianos e 8 intervalos de latitude. Não é superfície curva
contínua nem motor CSG, oclusão entre objetos, perspectiva, iluminação
ou rasterizador. Volume é auxiliar, não requisito de desenho 2D.
Sem novos pesos, dependências externas ou GPU.

## Validação oficial

[Run 48687743629](https://github.com/Softdown-prog/A7-dataset-/actions/runs/48687743629),
artifact 16474808852. ZIP fixado, verificação de SHA256, revisão,
recibo, manifestos, contratos, famílias, agenda de seeds e deduplicação
de entradas e amostras. O verificador não importa o gerador Dataset.
Validação padrão 200; --audit-train calcula 800 adicionais, sem ajuste.
Tolerância 1e-9 em valores contínuos; topologia e inteiros exatos.
200/200 validation e 800/800 train audit aprovados localmente;
20/20 e 80/80 em cada família. Maior erro absoluto 6.661338147750939e-16.
Seis testes locais aprovados (4.083 s), incluindo ZIP oficial,
vista superior de caixa com área e volume conhecidos, malha aberta,
alvo alterado e parâmetros inválidos. Ambiente isolado, inicializador
vazio e somente as duas funções cross/subtract copiadas literalmente
do módulo existente. Suíte integral e instalação do pacote pendentes.

SHA256:
- ZIP: 5e7723aa13c47afeafd71f734f308abc80c7609be2014166e950957affea5b5f
- corpus: 06f7af397b36f7a909f9f42a52facbdece06c9d975f8139be311d4bb031a0790
- train: 33ec6e7207d5572d3f33416d2eab4e3ac9bb46e7fa3c6bf9ac3285a15ba21fd1
- validation: 4200235dabfe118ca7ea38daeb37f5ffc1fd2b34393cb21762bbe8d1756b0820
- orthographic_geometry.py: e257b5b6fb2b9d81eb586e45ea12c4c5b163f085bda298549ecfb5329e424e59
- orthographic_verifier.py: aca68d2bba3f7caeae8d50cc4490f87d1431444d7692e877ec76b1768afefc29
- testes: ad04fa5ff104eea2448fd4b6e836097726069285c5bba479378f51503aac0cca
- relatório: 4ee37782a5356d8c3fee5c044f8910a9926659e6f71a25b50b2a7560392b1537

## Homologação manual

No checkout do PR com ambiente Python preparado e ZIP oficial intacto:
~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
export A7_VOLUME_ARTIFACT=/data/review/lote004.zip
python3 -m unittest discover -s tools/visitor_forge_2d/tests -p test_orthographic_verifier.py -v
python3 -m visitor_forge_2d.orthographic_verifier --artifact "$A7_VOLUME_ARTIFACT" --report /data/review/lote004-validation.json
python3 -m visitor_forge_2d.orthographic_verifier --artifact "$A7_VOLUME_ARTIFACT" --audit-train --report /data/review/lote004-full.json
~~~
Exit 0 passou; 1 divergência com relatório; 2 entrada recusada.
Não sobrescreve relatório. Sem treino, deploy, VPS, Dataset ou promoção.
Próximo lote: composição semântica. Resultados numéricos não são
aprovação de arte nem aprendizado.
