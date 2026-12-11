# P1 — encaixes locais em massas orgânicas 2D

Depende do P0 (#216) e de seus PRs pais. API pública
visitor_forge_2d.organic_mass_attachments. Complementa, não substitui,
semantic_attachments (composição de máscaras revisadas): aqui o ponto
de contato deriva de um segmento cúbico da massa paramétrica original,
sem procurar uma posição em pixels ou exigir máscara de referência.

Contrato A7_ORGANIC_MASS_ATTACHMENTS_V1: mass (layout P0) e
attachments (1..24, máximo 64 partes totais). Cada item possui id,
parent (massa original, não outro adorno), kind, segment (0..7),
t (0..1), width/length relativos ao raio local (.12..1.5),
tilt (-.8..+.8 rad), layer (0..63, única) e color RGB.
O ponto, tangente e normal externa vêm da cúbica; largura e comprimento
são reescalados conforme a distância ao centro da massa. Recalcula
repouso e pose. A saída conserva o esqueleto e caminhos originais,
adiciona caminhos Canvas fechados e âncoras verificáveis.
P0 raster valida sobreposição de pelo menos dois pixels por contato,
inclui máscaras e labels e informa oclusões; compose sozinho não
certifica contatos raster. Rejeita controles fora do canvas, sem clamp.
Cinco formas declaradas: crystal, stone, root, drip, leaf.
As gotas seguem o referencial local, não a gravidade simulada.
Não há hierarquia entre adornos, colisão entre adornos, união de
contornos, inferência de iluminação, facetas ou treino. Camadas e
distribuição são autorais. Redimensionamento uniforme e rotação
testados; deformações anisotrópicas arbitrárias não homologadas.

## Piloto e evidência

| Caso | Adornos | Contatos totais | Pixels ocupados 96 px |
|---|---:|---:|---:|
| Toco | 4 | 10 | 2609 |
| Lodo mineral | 5 | 11 | 3171 |
| Lodo cristalino | 5 | 12 | 3433 |
| Humanoide | 2 | 15 | 1131 |
| Humanoide em pose | 2 | 15 | 1152 |

Todos os contatos passaram em 96/256, repouso e pose; nenhum adorno
totalmente oculto nos cinco casos. As duas massas proximais das pernas
continuam ocultas no humanoide (limitação P0). O primeiro cristal
central ultrapassou o canvas; receita alterada de length .68 para .48,
sem afrouxar a validação. Caso original mantido como regressão.
6 testes novos + 6 regressões P0 passaram em 0.237 s. Duas execuções
com bytes idênticos. Cópia local isolada, inicializador vazio,
Pillow 12.3.0; blobs P0 e dependências conferidos. Não é smoke de
instalação ou suíte integral. As prévias não são arte final.

SHA-256 código af4e2f62afd5a7e410190e12d63910a60d050e9b9eb2c7b802547abc9237d778
testes e5c139960c170f8d3f8afa140b9bd7d7abea832064d6817862096fb61d607bc6
relatório 4c61f7eccc7ae088bd05172cb17abbeb4a74538149db83eba6e5c62a92de1098.

~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
python -m unittest discover -s tools/visitor_forge_2d/tests -p 'test_organic_mass*.py' -v
python -m visitor_forge_2d.organic_mass_attachments --output /data/review/mass-attachments-001
~~~
Diretório novo: 5 receitas e resultados JSON, 30 PNG, report.json.
Próxima etapa: superfícies e acabamento (cristal facetado, lodo,
casca e pedra), respeitando máscaras e comparando procedural com
modelos existentes quando compatíveis. Sem VPS, Dataset, promoção,
merge ou alteração dos geradores canônicos.
