# Ficha procedural de autoria — A7_HUMANOID_FORM_V1

O formulário é preenchido pelo agente, não pelo jogador. Ele organiza a própria
geometria procedural existente em regiões sem adicionar biblioteca de componentes.
Cada peça é definida uma vez, com os parâmetros nativos (material, forma, posição,
dimensões, rotação ou pontos e raios). A paleta, câmera, texturas e luz são globais.

```sh
python -m visitor_forge_2d.volume_design_form template > ficha.json
python -m visitor_forge_2d.volume_design_form check --form ficha.json
python -m visitor_forge_2d.volume_design_form compile --form ficha.json > receita.json
```

O agente preenche as 12 regiões: cabeça, rosto, pescoço, torso, braços, mãos,
pernas, pés, adereços da cabeça, roupa, acessórios e equipamento. Cada região
tem uma descrição de intenção, estado (pending/present/absent) e peças reais.
Ausências intencionais exigem justificativa. Pending ou omissões bloqueiam
a compilação; presentes exigem geometria. O relatório não aprova arte, nem
mede automaticamente a qualidade ou a completude anatômica de uma descrição.
O agente deve revisar cada região em quatro vistas e em escala de jogo; registrar
pendências em reviewGoals. Não confundir completude formal com qualidade visual.
Quando uma região é coberta pela roupa, descreva isso; a peça permanece somente
em clothing, sem duplicação. partOrder opcional preserva a ordem nativa; se usado,
atualize-o ao adicionar/remover peças.

O exemplo volumetric_skeleton_pirate_01.form.json é derivado da receita real
do pirata; o teste exige a igualdade da receita compilada, inclusive a ordem
das peças. Não muda a arte aprovada pelo usuário. A caminhada atual ainda usa
um rig separado em Python; reviewGoals não é um contrato de animação executável.
O arquivo compilado pode ser enviado ao worker e guardado no catálogo existente.
Versione também a ficha de autoria no Git; a integração automática de fichas
com o histórico do catálogo, a interface gráfica e fichas para outras famílias
ficam para demandas reais. Nunca enviar ao CH Blender antes da validação procedural.

## Tipagem e validação de entrada

`volume_types.py` define TypedDicts para receitas, materiais, câmera, luz, formas,
regiões e fichas completas. A ficha vazia é um rascunho, não uma receita válida.
`volume_validation.py` verifica JSON em tempo de execução, sem converter strings
em números nem aceitar booleanos como números. Campos desconhecidos, tipos,
vetores, cores RGB, faixas, materiais e formas incompatíveis são rejeitados.
Erros identificam o caminho, por exemplo `regions.head.parts[0].radii[2]`.
A inspeção do motor e a geração da malha continuam responsáveis por topologia e
geometria; a tipagem não aprova arte. As anotações são uma base estática, não há
checador estático global obrigatório nesta etapa. A autoria volumétrica independe da compatibilidade 2D do LHS.


## Fichas de regiões genéricas — A7_REGION_FORM_V1

A autoria de criaturas não humanoides, veículos e outros assets não precisa
simular braços, roupas ou equipamento. Declare as regiões semânticas antes de
preencher a ficha:

```sh
python -m visitor_forge_2d.volume_design_form template --regions body head_left head_center head_right tail > ficha.json
```

O novo contrato registra os nomes em `regionSchema` (lista ordenada, de 1 a
256 identificadores únicos). `regions` precisa conter exatamente esses nomes.
O mesmo check/compile, validação de geometria, ordem de peças, rig e requisitos
de descrição são aplicados. A receita produzida continua A7_VOLUMETRIC_V1.
O contrato humanoide e o template sem argumentos permanecem inalterados.
A ficha genérica verifica as regiões declaradas, não garante que a anatomia
escolhida seja completa ou visualmente correta.
