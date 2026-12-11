# P0 — massas orgânicas 2D

Módulo público visitor_forge_2d.organic_mass_2d. Depende do #215,
#214 e #213. Reutiliza FK planar, fechamento G1 e amostragem de
cúbicas do diagnóstico. Não substitui semantic_attachments,
primitive_authoring, treinadores orgânicos ou renderizadores.
Contrato A7_ORGANIC_MASS_LAYOUT_V1: rig opcional, 1..48 partes,
IDs únicos, pai anterior ao filho, joint opcional (obrigatório quando
rig presente), offset normalizado relativo à articulação em repouso
ou centro do canvas, radii, oito lobes, angle, layer, color.
Oito segmentos cúbicos editáveis com tangentes contínuas e controles
dentro dos setores. Cada massa mantém sua forma e gira com a
articulação (transformação rígida, sem skinning). Camada independente
da ordem hierárquica. A7_ORGANIC_MASS_RESULT_V1 contém caminhos de
repouso e pose. Raster 64..256, máscaras binárias, labels visíveis,
sobreposição mínima de dois pixels por aresta de contato. Labels
enumeradas pela ordem de layer (1..n), zero fundo. Oclusão por ordem
autoral, sem inferência de profundidade. Partes ocultas reportadas.
Não há união vetorial de contornos, simulação de fluido ou materiais.

## Piloto

Referências: toco, lodos marrom e azul, humanoide verde; demais
referências (crocodilo e construto) ficam para expansão. Presets
autorais, não extraídos das imagens nem gerados por modelo treinado.
crystal_slime é apenas massa azul com pés; ainda não tem cristais.
5 casos (4 layouts, 1 pose adicional) x 2 resoluções: 96 e 256 px.
Composição em cores planas, não arte final. Em 96 px, pixels ocupados
e número de contatos:
- stump: 2548 / 6
- mud_slime: 3101 / 6
- crystal_slime: 3170 / 7
- heavy_rig: 1106 / 13
- heavy_rig_pose: 1126 / 13

Todos os contatos declarados passam também em 256 px e repouso.
Duas massas proximais de pernas estão totalmente ocultas pelo torso
em heavy_rig e sua pose. O primeiro teste esperava zero oclusões;
foi corrigido para verificar explicitamente essas duas, sem modificar
a geometria. Não equivale a comprovação de anatomia visual correta.
As prévias mostram raízes simplificadas, membros arredondados e
uma massa de rosto sem traços; faltam detalhes, materiais e melhor
contorno contínuo. Próxima prioridade: encaixes orientados à massa
e raízes afuniladas, pedras/cristais, escorrimentos e faces.

6/6 testes locais em 0,100 s; execução repetida com bytes idênticos
para receitas, imagens e relatório. Cópia isolada com inicializador
vazio e módulos #215/#214/#213 de blobs conferidos. Suíte integral e
smoke do pacote instalado pendentes. Sem aprovação artística,
treinamento, promoção, merge, deploy ou mudanças no Dataset/VPS.

~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
python -m unittest discover -s tools/visitor_forge_2d/tests -p test_organic_mass_2d.py -v
python -m visitor_forge_2d.organic_mass_2d --output /data/review/mass-pilot-001
~~~
Diretório novo. 5 JSON de receita/resultado, 30 PNG (RGBA, máscara,
labels) e report.json. SHA256 locais:
- código 8a1c965bf90db7697988269d2c202f33ec6bc892ac54c7203aca128b0661646a
- teste e1982007b0a00179d7e755a2230ed982398c3164d1b049aba618b8df7a5412a1
- report 5c31f986bb81cb75880e731315a541a0e94a9ebc8b62410ca32ce5290f503141
