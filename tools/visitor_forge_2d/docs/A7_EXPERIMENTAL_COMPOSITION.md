# V3.9 — composição experimental após recuperação

Integra a geometria observada V3.7 com componentes selecionados do
catálogo, sem fingir que a recuperação foi revisada. Não usa V3.8
automaticamente: preserva o candidato de máxima fidelidade. Não é
generalização nem geração sem máscara; usa a referência de validação.

## Baú da Maré

Usar o mesmo input privado do benchmark V3.6, recovery-job.json e
resultSha256 da V3.7. O sockets.json original vincula a tampa antiga,
não a recuperada. Não alterar esse arquivo. Executar:

```sh
python -m visitor_forge_2d.experimental_composition --job input/recovery-job.json --manifest input/composition.json --corpus input/parts.json --recovery-sha HASH_RESULTADO_V37 --target-job input/job.json --target input/mask.png --original-constraints input/sockets.json --output experiment-out
```

Reexecuta seleção e recuperação com identidade exata. Usa o renderer
original e comp.transform, sem converter candidato observado em registro
revisado. Reutiliza caixas originais, tenta caixas nativas das anotações
quando todas pertencem à mesma imagem/canvas e tenta ajustes locais
limitados V3.0, até o orçamento do job V3.5. Usa máscara global para
medir IoU, contorno, pixels e regiões fechadas. Revalida sobreposição
e visibilidade originais. Canvas <=256, até oito slots, 3..12 avaliações
completas, além das verificações individuais e recuperação.

Saídas baseline.png/recipe, diagnostic.png/recipe, experiment.json,
plano bloqueado e recuperação original. Sem novos soquetes o status
é diagnostic_only (exit 2), mesmo se IoU/F1 forem excelentes. Não
confundir PNG diagnóstico com aprovação. Se faltar parte recuperada,
bloqueia sem preview completo. Não modifica benchmark ou catálogo.
O experimento não mede cor, textura ou qualidade artística.

## Nova revisão de soquetes

Ler revisions e origens em experiment.json. Para cada soquete de
componente recuperado, operador fornece coordenadas locais coerentes
com a geometria nova e candidateRevision. Não copiar automaticamente
os pontos da revisão antiga. Manter topologia, tolerância, orçamento
de translação, raio, sobreposição e visibilidade originais; manter
soquetes de componentes não alterados. Salvar spec separado no
contrato V3.1 vinculado ao manifesto original e executar novamente
com --revised-constraints novo.json --revised-sha HASH_CANONICO.

Exige encaixes válidos, IoU e F1 >= .90, regiões fechadas idênticas e
retenção contra baseline. Se passar, exporta candidate.png/recipe com
status review_required (exit 0); nunca aprova automaticamente. Se não
passar, diagnóstico apenas. A proposta continua inelegível para treino.
Guardar resultados privados, não inserir em catálogo e não alterar
checkpoints. Não publicar arquivos do usuário no GitHub. Próximo passo:
V4.0, contrato de interoperabilidade com A7 Dataset Forge, separado
do experimento condicionado.
