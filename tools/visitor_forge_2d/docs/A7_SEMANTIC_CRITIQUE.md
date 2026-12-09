# V3.0 — autocrítica geométrica e correção de composição 2D

Continua V2.9 e reutiliza knowledge_correction.proposals, os
componentes fixados e o motor shape_recipe. Não altera as primitivas
revisadas, rótulos, paletas, âncora, ordem ou número de camadas.
Não usa rede neural para inventar desenhos; é busca local determinística.
Não copia pixels da referência.

## Execução

Fornecer manifesto V2.9, corpus S2 e uma máscara-alvo explicitamente
revisada em PNG L, binária 0/255 e com dimensões idênticas ao canvas.
A máscara deve conter fundo e primeiro plano. SHA-256 exato obrigatório.

```sh
python -m visitor_forge_2d.semantic_critique manifest.json --corpus parts.json --target target.png --target-sha HASH_REAL --budget 25 --output critique-dir
```

Canvas até 256 por eixo; orçamento de 2..25 renderizações da
composição (inclui baseline; previews de catálogo da V2.9 são
adicionais). Avaliar com CPU, sem serviços externos. Propostas:
translação por 3% do menor lado (mínimo 1px) e escala uniforme
0.9/1.1 de um slot por vez. Uma passagem em ordem dos slots;
limite pode impedir avaliar todos. Mantém pins exatos.
Se uma composição tiver slot bloqueado, só emite diagnóstico.

## Critérios

Calcula IoU, F1 de contorno (2 px nativos de tolerância), pixels
faltantes/excedentes e diferença de regiões internas fechadas.
Aceita cada tentativa apenas se IoU subir >= .01 absoluto, F1 não
cair, diferença de regiões fechadas não aumentar, e soma de erros
de pixels não aumentar. Compara novamente contra baseline ao final.
Não garante ausência de novos defeitos locais: métricas agregadas
não identificam anatomia, conexões corretas, sombras, cor ou qualidade
estética. Não preencher buracos ou modificar a referência.

Exporta baseline.png, candidate.png, as duas receitas JSON, plano
semântico e critique.json com métricas, tentativas e hashes.
Sem melhora, candidato fica idêntico ao baseline. Não sobrescreve
arquivos e não promove para jogo. Nenhum acesso a PostgreSQL, R2,
Drive ou checkpoints. Máscara-alvo é fornecida externamente; não
confundir ajuste ao alvo com avaliação independente.

## Homologação

Testes sintéticos: alvo exato sem mudança, translação corrigida,
conservação de pins/paleta, bloqueio por métricas e hash inválido.
Antes de ampliar, medir tempo/RSS e revisar casos reais com partes
anotadas. Para generalização, usar famílias inéditas sem alterar os
limiares com base no teste. Próxima etapa: restrições explícitas de
encaixes e visibilidade por componente e autoria de novas primitivas.

Continuação: [encaixes V3.1](A7_SEMANTIC_ATTACHMENTS.md).
