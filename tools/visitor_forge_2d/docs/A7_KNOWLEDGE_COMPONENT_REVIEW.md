# Revisão de componentes 2D com proveniência — piloto 4B

`knowledge_component_review` conecta uma região explicitamente anotada
da imagem original a uma receita 2D editável, usando o renderizador de formas
ativo. Não extrai automaticamente papéis semânticos nem transforma um
sprite inteiro em parte reutilizável. A entrada `A7_COMPONENT_REVIEW_FORM_V1`
declara projeto, ID, categoria, rótulo, tags, SHA-256 da fonte, dimensões,
região, caixa de recorte (limites exclusivos) e geometria do contrato
`A7_REUSABLE_COMPONENT_2D_V1`, com paleta de prévia.

    python -m visitor_forge_2d.knowledge_component_review \
      projects/terrania/shipwreck/plank-short.component-form.json original.jpg \
      --output out/plank-candidate

A fonte deve ser PNG/JPEG/WebP de um quadro, até 4096 por eixo e 16 milhões
de pixels; recorte de até 512 por eixo. O componente tem até 256 por eixo
e 128 primitivas. A execução valida o hash dos bytes originais, gera
source-crop.png, candidate.png RGBA, recipe.json, record.json observado e
receipt.json com hashes do formulário, recorte, candidato, receita e revisão.
Nenhum pixel da fonte é copiado para o desenho procedural. JPEG com fundo
incorporado não é segmentação, e não se calcula IoU de uma máscara inventada.

Depois de comparar as imagens, somente um operador autorizado pode executar
novamente com os mesmos insumos, outro diretório de saída e
`--accept-hash HASH` (receiptSha256 do recibo). O comando recalcula o candidato
e exige hash exato, produzindo nova revisão imutável com escopo
reusable-2d-component e vínculo ao candidato observado. O registro revisado
pode ser fornecido à composição local ou ingerido explicitamente pelo
comando existente semantic_knowledge ingest. A CLI não autentica o operador,
não grava no banco/R2, não aprova arte final e não promove ao jogo.
Um candidato observado não é recuperável como componente revisado.

## Piloto costeiro

`projects/terrania/shipwreck/plank-short.component-form.json` é uma tábua
avulsa da referência de naufrágio, recorte [1134,701,1223,737] da imagem
1536×838. O desenho de 89×36 usa quatro polígonos em três camadas: borda,
face e veios. Pontos e cores são aproximações autorais baseadas no recorte,
não medidas precisas nem inferência automática. O JPEG original foi
conferido na sessão de autoria (SHA-256 no formulário), mas não está
versionado; para gerar o recibo real é necessário o original idêntico.
A receita está pendente de revisão; nenhum registro reviewed foi criado.
Os testes de CI exercitam os limites, a revisão, o bloqueio do candidato
e a integração com composição usando referência sintética, além de validar
o vínculo e a geometria do piloto real. A identificação automática de partes
e a avaliação de generalização continuam pendentes.
