# Contrato compartilhado de intenção e grafo de partes — V1 experimental

API pública visitor_forge_2d.asset_graph. Complementa o acervo #218.
O modelo recebe A7_ASSET_INTENT_V1: category (13 famílias de categoria),
family, view (front/back/left/right/three_quarter/top/icon), canvas
[largura,altura] 16..512 px, requiredMaterials e concepts (até 16 tokens
cada). Vocabulário semântico extensível em tokens ASCII; deverá ser
congelado por revisão antes de treino. Não aceita seed de origem,
máscara, imagem, coordenadas ou receita alvo como campos de entrada.
A intenção é um contrato estruturado, não interpretação de prompt livre.

A saída A7_ASSET_PART_GRAPH_V1 associa SHA-256 da intenção, flags falsas
e 1..64 partes em ordem topológica (pais anteriores, múltiplas raízes
permitidas). Cada parte tem id, parent, relation, anchor normalizada
ou null, joint opcional, role, material, pattern, color RGB, layer única,
fillRule evenodd, e program A7_CANVAS_GEOMETRY_V1. Reutiliza
core.canvas_geometry.validate_program. Subpaths fechados, controles
em [0,1], 1024 comandos/parte e 8192 totais. Não confundir fechamento
sintático com área positiva, não autointerseção ou contato certificado.
Relações são declaradas, não inferidas; part_of sem âncora permitido,
contact/overlay/hinge/wrap/pendant/suspended requerem âncora.
Um pai por parte; relações cruzadas e referências de rig ainda não
validadas geometricamente. Evenodd expressa recortes, mas não garante
que estejam contidos. paint_plan devolve caminhos em ordem de camada,
não renderiza materiais nem garante fidelidade. Um grafo por vista;
não certifica correspondência entre vistas. geometryCertified sempre false.

from_mass adapta resultados P0/P1 dos PRs #216/#217 sem importar seus
módulos, de modo que este contrato pode ser integrado independentemente.
Escolhe repouso ou pose, preserva caminhos, camadas, cores e joint
quando fornecido, copia âncoras dos sockets; exige anotação explícita
role/material/pattern para cada parte. Não infere estilos ou materiais
por nome, nem inventa contatos nas massas sem sockets. O adaptador
não retém todos os parâmetros do gerador original; preservar a receita
original como evidência. Sem promoção ou treino.

## Validação local

7/7 testes em 0,004s, incluindo cinco categorias sintáticas, rejeição
de campos-alvo, hierarquia, limites, flags, recortes, JSON e adaptador.
Fixtures de cajado, túnica e construção são apenas formas de teste,
não desenhos desses assets. Cópia isolada; blob canvas_geometry
edbc1fdc9d9ff45e2666c56e4091f712ddc2d990 idêntico à main consultada.
Teste adicional manual com resultados reais P1 em cópia local:
toco 11 partes/89 comandos, lodo mineral 12/100, lodo cristalino
13/110, humanoide 16/150. Caminhos, cores e ordem de pintura idênticos.
Rótulos de material/role/pattern fornecidos manualmente. Sem instalação
integral, teste de wheel, treinamento, homologação de arte ou runtime.

~~~sh
export PYTHONPATH=tools/visitor_forge_2d/src
python -m unittest discover -s tools/visitor_forge_2d/tests -p test_asset_graph.py -v
python -m visitor_forge_2d.asset_graph --intent intent.json --graph graph.json
~~~

SHA256 código 3c71d9c3b752e85e993c41403f2ff57831b3d676f9b6634a808c7122ee2658c9
e testes 0555667fdbafd4e355330144dfea7d35b666ab165b31229066894d6a4abc896b.

## Próximo passo

Adaptar contratos de composição, contornos, vegetação e materiais
existentes com proveniência e sem perda silenciosa; definir representação
de parâmetros reutilizáveis e vocabulário congelado para treinamento.
Coordenar corpus de composição cruzada com Dataset Forge. Na consulta,
Dataset 830dadb9f2249a58dafeb3ebea6443ab0fcd4e8a contém planos até 016;
não é evidência de execução ou homologação. Reservar combinações inteiras
de categoria/material/estrutura; comparar modelo compartilhado com
baseline analítico, reamostragem e modelos isolados. As 23 referências
continuam exclusivamente para avaliação visual. Não misturar corpora,
não alterar Dataset, VPS, runtime ou promover pesos.
