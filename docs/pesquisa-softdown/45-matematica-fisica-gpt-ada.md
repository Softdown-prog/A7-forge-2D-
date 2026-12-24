# 45 — Matemática, física e cálculo computacional: Softdown e GPT-Ada Physics

**Registro:** 24/12/2026 (BRT) · [Índice](README.md) · Complemento aos capítulos [17](17-comparacao-openai-2026.md), [42](42-fisica-colisoes-hierarquia-composicao.md) e ao inventário A7.

## Escopo

Esta revisão confronta os módulos matemáticos, físicos e de validação da Softdown com a [publicação GPT-Ada Physics de 21/12/2026](https://openai.com/pt-BR/index/gpt-ada-physics/) e os dois preprints aos quais ela remete. A consulta abrangeu 57 documentos/inventários indexados e uma primeira rodada de 19 termos na busca de mensagens Git da organização. A segunda rodada de buscas foi interrompida pelo limite temporário de consultas da API GitHub; após o restabelecimento, foram recuperados os seis diffs selecionados. Não se afirma leitura exaustiva de todos os repositórios, reprodução dos experimentos ou acesso ao código privado dos modelos. Distinguem-se fonte original, referência já documentada e metadados de candidato ainda não inspecionado.

## 1. O conteúdo científico externo

- **Cosmologia:** [A Frontier de Sitter model in M theory](https://arxiv.org/pdf/2612.30255), De Luca, Silverstein e Torroba, v1 de 18/12/2026. Seção 4, eq. 4.28: Hessiana do potencial em variáveis de campo; seção 5: forças residuais, estabilidade e verificações numéricas, sob hipóteses da teoria efetiva. O suplemento [ds-frontier](https://github.com/gbdl/ds-frontier), indicado pelos autores, inclui pacotes Python Stability12, section5 e VolumeBarrier para reprodução dos cálculos; os resultados não foram executados nesta auditoria. É investigação de gravidade quântica e compactificação, não uma simulação newtoniana de órbitas ou jogos.
- **Física de partículas:** [Hamiltonian Formulation of Chiral Lattice Gauge Theories](https://cdn.openai.com/pdf/e30847dd-30ae-4b10-94c2-d0797c97be47/hamiltonian-formulation-of-chiral-lattice-gauge-theories.pdf), Nathaniel Craig. A proposta usa rede espacial com tempo contínuo e teoria de gauge quiral SU(5) em 3+1 dimensões; trata de afastar os férmions espelho indesejados das baixas energias preservando a simetria. Não é um motor de partículas visuais, nem demonstração de simulação integral do Modelo Padrão já executada.
- **Histórico externo:** [Hyperbolic compactification of M-theory and de Sitter quantum gravity](https://arxiv.org/abs/2104.13380), v1 de 27/04/2021; e [A step toward defining the Standard Model on a lattice](https://openai.com/index/step-toward-defining-the-standard-model/), 15/11/2026, que referencia preprint de outubro. Esses antecedentes devem ficar junto da cronologia Softdown; a data do anúncio de dezembro não é o início das pesquisas externas.

## 2. Currículo matemático e físico da Softdown

O commit [a5c38fd](https://github.com/Softdown-prog/A7-forge-2D-/commit/a5c38fd06ec99f48337ded20b89e9a72fb0edc76), de 16/12/2026 às 18:33:52 BRT (21:33:52 UTC), amplia o currículo STEM. Já aparece no inventário A7, mas aqui é comparado especificamente com a publicação científica. Fonte original fixada: [curriculum_math_applied.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/a5c38fd06ec99f48337ded20b89e9a72fb0edc76/tools/a7_code_learning/curriculum_math_applied.py); [test_curriculum_applied.py](https://github.com/Softdown-prog/A7-forge-2D-/blob/a5c38fd06ec99f48337ded20b89e9a72fb0edc76/tools/a7_code_learning/tests/test_curriculum_applied.py).

O gerador declara habilidades de probabilidade, estatística, cálculo, física clássica, geometria e animação. Emprega aritmética racional com Fraction; gera exercícios de limites, derivadas, integrais definidas, movimento uniforme e acelerado, força resultante, energia cinética, interseção AABB, área poligonal e funções de interpolação. Trata-se de geração curricular programática com respostas calculadas, não de descoberta científica ou demonstração de que um modelo treinado domina as habilidades.

A alteração imediatamente anterior [4aa103ac](https://github.com/Softdown-prog/A7-forge-2D-/commit/4aa103ac22eb424b7838a672839705146b06924b) registra a criação de currículo STEM e computação em português na mensagem Git. O diff foi posteriormente recuperado nesta rodada; detalhes e fonte na seção 5.

## 3. Comparação por implementação e nível de especificidade

| Implementação Softdown e fonte | Tema comparável na publicação | Conclusão delimitada |
|---|---|---|
| Cálculo diferencial e integral: currículo A7, 16/12, fonte acima. | Derivadas e Hessiana de um potencial para testar estabilidade. | Base matemática comum; o currículo não implementa Hessiana multivariada do modelo M-theory. |
| Física clássica: cinemática, força e energia no currículo A7; [núcleo C++ da montanha-russa](https://github.com/Softdown-prog/City-horizon-/blob/d0bfbd0a3075bdcdc4854fd9a92e89bea06e6420/src/coaster_physics.h#L140-L143), 01/10, já verificado no capítulo 42. | Energia, forças residuais e estabilidade cosmológica; evolução temporal da teoria de gauge. | Ambos usam matemática para descrever sistemas físicos, mas os graus de liberdade, equações e escalas são distintos. |
| CH Math Worker, [worker.py](https://github.com/Softdown-prog/City-horizon-/blob/32a405c3f180580af7b59de036c86867e6afb1fc/tools/ch_math_worker/worker.py), 29/09; capítulo 17 registra cálculo determinístico, constantes e estrada Bézier. | Apoio computacional a cálculos complexos e verificações. | Correspondência metodológica: usar programas de cálculo com IA/operador. Não é o mesmo algoritmo ou problema científico. |
| Regressão determinística de montanha-russa [d0bfbd0a](https://github.com/Softdown-prog/City-horizon-/commit/d0bfbd0a3075bdcdc4854fd9a92e89bea06e6420), capítulo 42. | Verificações numéricas e estabilidade do modelo cosmológico. | Similaridade de prática de validação; estabilidade de um sistema mecânico clássico não equivale à positividade da Hessiana de campos. |
| A7 Dataset Forge: [geometry_transforms.py](https://github.com/Softdown-prog/A7-dataset-/blob/46a4f2d20388be705703b5682261e9d78aedd88b/a7_dataset/geometry_transforms.py), 10/12 BRT; [geometry_relations.py](https://github.com/Softdown-prog/A7-dataset-/blob/735dea194a48774d7755d979b77a4f90652f207c/a7_dataset/geometry_relations.py), 10/12 BRT; inventário externo registra exercícios afins, Bézier, álgebra de regiões e interseções exatas. | Formalização matemática e verificabilidade. | Matemática geométrica computacional própria do domínio de desenho, não discretização de campos quânticos. |
| A7 Forge: [solver IK determinístico](https://github.com/Softdown-prog/A7-forge-2D-/commit/dc840dffe357e6243d948f2179b007884cfa6e6d), 07/12 BRT; Dataset Forge: [volume_foot_ik.py](https://github.com/Softdown-prog/A7-dataset-/blob/5422c33bc5661a5da8adee31a67c266286e3a36b/a7_dataset/volume_engine/volume_foot_ik.py), 11/12; capítulos 17 e 26. | Resolver restrições matemáticas em sistemas com múltiplas variáveis. | Analogia geral de método. Cinemática inversa não implementa teoria de gauge nem compactificação. |
| A7 Dataset Forge: [tokenizer.py](https://github.com/Softdown-prog/A7-dataset-/blob/7f8602d9628cd3658f7d877a720524393b11f8c0/a7_dataset/tokenizer.py), 09/12 BRT; exportação tipada e numérica com separação de splits, já inventariada. | Tratamento computacional de dados numéricos. | Registro de infraestrutura de dados; não constitui correspondência específica com os resultados dos preprints. |

## 4. Cronologia complementar Git

Seis SHAs não foram encontrados nos 57 arquivos consultados, nem por prefixo na inspeção atual. Seus objetos Git e diffs foram recuperados. Eles fornecem referências adicionais de histórico, mas não devem ser contados como seis novos algoritmos: parte documenta e testa o mesmo sistema. A revisão de 16/12 já indexada é incluída para contextualização. As datas BRT/UTC são do registro retornado pela busca; a diferença é em dias civis até 21/12, não tempo de desenvolvimento ou data de início/publicação de terceiros.

| BRT | UTC | Dias | Projeto / mensagem | SHA | Nível de verificação |
|---|---|---:|---|---|---|
| 2026-09-29 23:37:13 | 2026-09-30T02:37:13Z | 83 | City-horizon- — Fix math report validation in road proof | [`5cef63e5e6779e541d17d3e4d3f080b7d1f8fe59`](https://github.com/Softdown-prog/City-horizon-/commit/5cef63e5e6779e541d17d3e4d3f080b7d1f8fe59) | SHA não localizado no acervo anterior; diff conferido |
| 2026-10-01 16:46:24 | 2026-10-01T19:46:24Z | 81 | City-horizon- — coaster: add gravity and energy physics core | [`03712260dd82a862d9035aa15d7b784e84b325c8`](https://github.com/Softdown-prog/City-horizon-/commit/03712260dd82a862d9035aa15d7b784e84b325c8) | SHA não localizado no acervo anterior; diff conferido |
| 2026-10-01 16:47:22 | 2026-10-01T19:47:22Z | 81 | City-horizon- — coaster: define CH_COASTER_PHYSICS_V1 | [`489c8eddd2417e56cdf567f4ec4cd079283ecaf5`](https://github.com/Softdown-prog/City-horizon-/commit/489c8eddd2417e56cdf567f4ec4cd079283ecaf5) | SHA não localizado no acervo anterior; diff conferido |
| 2026-10-01 16:47:43 | 2026-10-01T19:47:43Z | 81 | City-horizon- — docs: document coaster gravity and energy model | [`799189a06e85610a58dfcdef2c4a1519fa2f8842`](https://github.com/Softdown-prog/City-horizon-/commit/799189a06e85610a58dfcdef2c4a1519fa2f8842) | SHA não localizado no acervo anterior; diff conferido |
| 2026-10-03 15:21:04 | 2026-10-03T18:21:04Z | 79 | City-horizon- — coaster: make promoted rail-anchor parity check numerically stable | [`639b1d2c57e10b0a4e2a9e7f5bf9ed04387b9251`](https://github.com/Softdown-prog/City-horizon-/commit/639b1d2c57e10b0a4e2a9e7f5bf9ed04387b9251) | SHA não localizado no acervo anterior; diff conferido |
| 2026-12-16 18:19:25 | 2026-12-16T21:19:25Z | 5 | A7-forge-2D- — feat(a7): add Portuguese STEM and computing curriculum with masked instruction data | [`4aa103ac22eb424b7838a672839705146b06924b`](https://github.com/Softdown-prog/A7-forge-2D-/commit/4aa103ac22eb424b7838a672839705146b06924b) | SHA não localizado no acervo anterior; diff conferido |
| 2026-12-16 18:33:52 | 2026-12-16T21:33:52Z | 5 | A7-forge-2D- — feat(a7): expand STEM curriculum with calculus, physics and procedural geometry | [`a5c38fd06ec99f48337ded20b89e9a72fb0edc76`](https://github.com/Softdown-prog/A7-forge-2D-/commit/a5c38fd06ec99f48337ded20b89e9a72fb0edc76) | já listado; código do currículo consultado |

## 5. Diffs e fontes originais dos seis registros adicionais

Após o restabelecimento do acesso GitHub, os seis objetos Git candidatos acima foram recuperados diretamente por SHA, com diffs. As datas UTC de cada objeto coincidem com a busca. Os trechos a seguir são do material Softdown versionado; nenhum dos testes históricos foi executado nesta rodada.

### 1. Validação de relatório matemático de estrada

A revisão troca a verificação genérica de status pela exigência do contrato CH_MATH_WORKER_V1 e de um resultado estruturado não vazio. É verificação de interface e não prova matemática formal.

Fonte: [`.github/workflows/ch-procedural-road-proof.yml`](https://github.com/Softdown-prog/City-horizon-/blob/5cef63e5e6779e541d17d3e4d3f080b7d1f8fe59/.github/workflows/ch-procedural-road-proof.yml) · objeto Git `5cef63e5e6779e541d17d3e4d3f080b7d1f8fe59`.

```python
assert data['workerContract'] == 'CH_MATH_WORKER_V1'
assert isinstance(data.get('result'), dict) and data['result']
```

### 2. Núcleo de energia e gravidade

Implementação original C++ adicionada em 221 linhas. Calcula energia mecânica específica, velocidade ideal após variação de altura, gravidade tangencial, resistências e arrasto. O trecho a seguir é das linhas 85–86; o cálculo de velocidade está nas linhas 92–94.

Fonte: [`src/coaster_physics.h`](https://github.com/Softdown-prog/City-horizon-/blob/03712260dd82a862d9035aa15d7b784e84b325c8/src/coaster_physics.h#L82-L95) · objeto Git `03712260dd82a862d9035aa15d7b784e84b325c8`.

```cpp
const double v = std::max(0.0, speed_mps);
return 0.5 * v * v + gravity_mps2 * height_m;
```

### 3. Contrato físico com unidades

Define estado longitudinal, unidades SI, modelos de energia específica, forças G, escalas e perdas. É formalização determinística de mecânica clássica, não Hamiltoniana quântica.

Fonte: [`tools/ch_blender/contracts/ch_coaster_physics_v1.json`](https://github.com/Softdown-prog/City-horizon-/blob/489c8eddd2417e56cdf567f4ec4cd079283ecaf5/tools/ch_blender/contracts/ch_coaster_physics_v1.json) · objeto Git `489c8eddd2417e56cdf567f4ec4cd079283ecaf5`.

```json
"gravityProjection": "a_g = -g * tangent.z",
"potentialEnergy": "g * height",
"kineticEnergy": "0.5 * speed^2",
```

### 4. Registro contemporâneo do modelo

A documentação versionada registra energia por massa, troca de energia com altura, perdas, controladores, curvatura e forças G. É documentação da mesma implementação, não um algoritmo adicional.

Fonte: [`docs/COASTER_PHYSICS_V1.md`](https://github.com/Softdown-prog/City-horizon-/blob/799189a06e85610a58dfcdef2c4a1519fa2f8842/docs/COASTER_PHYSICS_V1.md) · objeto Git `799189a06e85610a58dfcdef2c4a1519fa2f8842`.

```text
E/m = 0.5 * v^2 + g * h
```

### 5. Robustez de verificação numérica da projeção

O diff passa a comparar os dígitos significativos estáveis de literais gerados entre Python e C++, evitando falha por arredondamento final. É checagem textual de paridade, não análise de estabilidade de solução diferencial.

Fonte: [`tools/animation_preview/patch_coaster_camera_parity_v1.py`](https://github.com/Softdown-prog/City-horizon-/blob/639b1d2c57e10b0a4e2a9e7f5bf9ed04387b9251/tools/animation_preview/patch_coaster_camera_parity_v1.py) · objeto Git `639b1d2c57e10b0a4e2a9e7f5bf9ed04387b9251`.

```python
and "kRailAnchorSourceX = 128.0" in text
and "kRailAnchorSourceY = 154.212752736043" in text
```

### 6. Currículo matemático inicial e oráculos exatos

O diff introduz 18 habilidades (aritmética, geometria e trigonometria), famílias disjuntas, Fraction para razões exatas e testes que confrontam respostas com oráculos independentes. Também cria preparação de perda mascarada somente nas respostas; não comprova treinamento nem capacidade científica do modelo.

Fonte: [`tools/a7_code_learning/curriculum.py`](https://github.com/Softdown-prog/A7-forge-2D-/blob/4aa103ac22eb424b7838a672839705146b06924b/tools/a7_code_learning/curriculum.py#L19-L35) · objeto Git `4aa103ac22eb424b7838a672839705146b06924b`.

```python
def ratio(a,b):
    f=Fraction(a,b)
    return str(f.numerator) if f.denominator==1 else f"{f.numerator}/{f.denominator}"
```

## 6. Complemento: aritmética exata, polinômios e validação geométrica (24/12/2026)

Aprofundamento por histórico de arquivo, não apenas pela mensagem de commit. Os módulos abaixo já constavam como caminhos no inventário de arquivos do Dataset Forge, mas neste capítulo não estavam individualizados com sua revisão de origem. Os dois objetos Git, seus diffs, o código-fonte histórico e os nomes dos testes foram recuperados diretamente. Não se repetiu execução dos testes.

| Módulo | BRT | UTC | Dias até anúncio | Commit | Blob Git |
|---|---|---|---:|---|---|
| Curriculum 013 — contatos racionais de Bézier (v0.9.12) | 11/12/2026 01:12:32 | 2026-12-11T04:12:32Z | 10 | [`19161a9c4bb6901ca7e885a7724dcdbf63355b37`](https://github.com/Softdown-prog/A7-dataset-/commit/19161a9c4bb6901ca7e885a7724dcdbf63355b37) | `5b927f39f320cd51517f00516f8894db7816640f` |
| Curriculum 015 — arredondamento seletivo de contorno (v0.9.14) | 11/12/2026 01:22:29 | 2026-12-11T04:22:29Z | 10 | [`fdccc32c431d0db52fd42cfe180fcdbeec75daf9`](https://github.com/Softdown-prog/A7-dataset-/commit/fdccc32c431d0db52fd42cfe180fcdbeec75daf9) | `d57b195f63b1006a3b651a9388c14d09b0a4135c` |

### 6.1. Contagem de raízes por sequência de Sturm

Fonte original: [geometry_bezier_contacts.py, linhas 42–148](https://github.com/Softdown-prog/A7-dataset-/blob/19161a9c4bb6901ca7e885a7724dcdbf63355b37/a7_dataset/geometry_bezier_contacts.py#L42-L148).

O algoritmo converte a diferença das coordenadas verticais em polinômio, calcula derivação e divisão polinomial com Fraction, extrai multiplicidades de raízes racionais na grade de parâmetros e usa uma sequência de Sturm para detectar raízes interiores não representadas. O domínio é restrito a curvas quadráticas ou cúbicas de mesmo grau e coordenada x afim crescente compartilhada; o algoritmo rejeita interseções fora da grade suportada. Não é um solver universal de interseções de curvas.

Trecho original, linhas 66–79:

```python
def interior_root_count(p):
    """Sturm count for nonzero rational polynomial with non-root endpoints."""
    p=trim(p)
    require(bool(p) and value(p,Fraction(0)) and value(p,Fraction(1)),
            "residual endpoint root")
    if len(p)==1:
        return 0
    seq=[p,derivative(p)]
    while seq[-1]:
        _,rem=divide(seq[-2],seq[-1])
        if not rem:
            break
        seq.append([-v for v in rem])
    return variations(seq,Fraction(0))-variations(seq,Fraction(1))
```

O [arquivo de testes](https://github.com/Softdown-prog/A7-dataset-/blob/19161a9c4bb6901ca7e885a7724dcdbf63355b37/tests/test_geometry_bezier_contacts.py) acrescenta verificações de contatos conhecidos, domínio e Sturm, replay de famílias e splits de corpus. O [contrato de geometria](https://github.com/Softdown-prog/A7-dataset-/blob/19161a9c4bb6901ca7e885a7724dcdbf63355b37/docs/GEOMETRY_BEZIER_CONTACTS.md) registra o escopo.

**Comparação delimitada:** a seção 5 do [preprint de cosmologia](https://arxiv.org/pdf/2612.30255) emprega verificações de forças residuais, Hessiana e estabilidade. Enquanto ambos usam uma verificação matemática além do resultado visual ou nominal, o teorema de Sturm utilizado no A7 conta raízes de polinômios univariados; não estabelece estabilidade do potencial multivariado de M-theory. O termo residual tem referentes matemáticos diferentes.

### 6.2. Arredondamento seletivo com restrições exatas

Fonte original: [geometry_smoothing.py, linhas 74–110](https://github.com/Softdown-prog/A7-dataset-/blob/fdccc32c431d0db52fd42cfe180fcdbeec75daf9/a7_dataset/geometry_smoothing.py#L74-L110).

O algoritmo aceita polígonos simples, usa coordenadas inteiras e aritmética racional para recortar cantos seletivamente; verifica interseções de lados não adjacentes, interferências entre vizinhanças de cantos e área restante positiva. Preserva cantos em que o parâmetro de recorte é zero. A conversão de comandos para Canvas usa ponto flutuante, portanto não se atribui exatidão racional ao raster final.

Trechos originais, linhas 94–103 e 109–110:

```python
        delta=orient(a,p,b)/6
        if f:
            tri=[a,p,b]
            for j,(x,y) in enumerate(sides):
                if j not in ((i-1)%n,i):
                    require(not any(intersects(u,v,x,y) for u,v in edges(tri))
                            and not in_triangle(x,tri) and not in_triangle(y,tri),
                            "corner neighborhood touches nonincident edge")
            require(not any(triangle_overlap(tri,old) for old in triangles.values()),
                    "overlapping corner neighborhoods")
```

```python
    before=signed_area(points);after=before-removed
    require(after>0,"nonpositive smoothed area")
```

O [arquivo de testes](https://github.com/Softdown-prog/A7-dataset-/blob/fdccc32c431d0db52fd42cfe180fcdbeec75daf9/tests/test_geometry_smoothing.py) registra área exata de quadrado, canto côncavo, rejeições, geometria e tangência geradas e corpus. [Documentação original](https://github.com/Softdown-prog/A7-dataset-/blob/fdccc32c431d0db52fd42cfe180fcdbeec75daf9/docs/GEOMETRY_SMOOTHING.md).

**Comparação delimitada:** a verificação de validade sob restrições e quantificação de mudanças é uma prática matemática computacional compartilhada em sentido amplo. Arredondamento planar e área de polígonos não equivalem à compactificação de dimensões, à energia de Casimir ou à evolução de uma teoria de gauge. O código demonstra o método específico da Softdown, sem estabelecer compartilhamento de implementação com terceiros.

## 7. Resultados negativos e próximos testes

A busca por mensagens com os termos quantum, Casimir, Hamiltonian, lattice e Hessian não retornou commits correspondentes nesta primeira rodada. Isso não demonstra a inexistência de qualquer arquivo com esses conteúdos; a busca foi limitada a mensagens Git e ao acervo disponível. Não foi localizada implementação Softdown específica de uma construção de Sitter M-theory ou de uma teoria de gauge quiral SU(5). O passo seguinte é revisar arquivos de matemática avançada independentemente das mensagens dos commits e, se houver uma correspondência especializada, comparar fórmulas, parâmetros e testes lado a lado com as seções dos preprints.

**Conclusão:** o acervo Softdown documenta trabalho efetivo em cálculo aplicado, geometria, física clássica, validação de simulações e automação matemática por ferramentas; sua cronologia merece preservação. As correspondências desta rodada são de fundamentos matemáticos e metodologia computacional, não identidade demonstrada de código, prova ou resultado científico. A anterioridade ao anúncio não estabelece acesso, uso ou transferência de código. Não se executou treinamento, simulação ou verificação de resultados dos preprints nesta rodada.
