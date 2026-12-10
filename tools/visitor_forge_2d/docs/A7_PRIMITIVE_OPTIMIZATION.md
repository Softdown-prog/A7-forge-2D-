# V3.8 — alternativas compactas e fidelidade multiescala

O experimento privado V3.7 mostrou a necessidade de distinguir fidelidade
raster de simplicidade de uma receita. Esta etapa não muda a seleção
V3.2/V3.7, os checkpoints, o corpus ou o resultado V3.6.

## Entrada e comando

Usar exatamente o job de recuperação original, o manifesto V2.9,
o corpus S2 e o campo resultSha256 de recovery.json da V3.7.
O executor recompõe a recuperação e rejeita diferenças de hash.
Preservar versão de Python/Pillow para reproduzir o resultado.

```sh
python -m visitor_forge_2d.primitive_optimization --job input/recovery-job.json --manifest input/composition.json --corpus input/parts.json --recovery-sha HASH_RESULTADO_V37 --output optimization-out
```

Não usar o hash do arquivo JSON ou o hash do job como recovery-sha.
O resultado não precisa de treinamento por steps.

## Critérios

- Preservar integralmente a receita V3.7 como baseline.
- Reavaliar propostas existentes e até dez alternativas de contorno
  convexo simplificado/arredondado por remoção de vértices de menor
  área e uma passagem de Chaikin. São polígonos 2D editáveis, não
  curvas Bezier nativas nem reconstrução volumétrica.
- Até 24 alternativas únicas por parte, 32 primitivas e 64 vértices
  por polígono (limites V3.2). Canvas nativo <=256; ampliar até 512.
- Medir complexidade: quantidade de primitivas, parâmetros numéricos
  e custo = parâmetros + 4 * primitivas. Exigir redução tanto do custo
  como da quantidade de primitivas. Proxy heurístico, não tamanho
  binário, qualidade artística ou custo real de edição.
- Renderizar em 1x e 2x; também 0,5x se ambos eixos forem pares e
  >=16, desde que o alvo continue não vazio. Usar a máscara anotada
  redimensionada por vizinho mais próximo como referência diagnóstica.
- Em todas as escalas exigidas, IoU e F1 >=.90, diferença de regiões
  fechadas zero, perda máxima vs baseline de .02 IoU e .01 F1.
  Mantém os gates V3.2 e acrescenta retenção multiescala; não substitui
  o candidato de fidelidade máxima. O limiar F1 permanece de 2 pixels
  no raster de cada escala. As máscaras redimensionadas não são
  referências independentes de alta resolução.
- Selecionar alternativa de menor custo; desempatar por número de
  primitivas, IoU e F1 nativos e método. Se nenhuma passar, unchanged,
  sem emitir candidato compacto. Não desenhar manualmente para passar.

## Saída e limites

optimization.json, original-recovery.json, baseline PNG e receita por
slot; compact.png, compact-recipe.json, formulário e recibo observado
apenas quando todos os gates passam, com previews nas demais escalas.
Exportação exclusiva, não publica dados privados nem promove treino.
O baú completo permanece bloqueado na avaliação congelada. A futura
composição experimental precisa de contrato isolado que não marque
a recuperação condicionada como componente de treino revisado.
O teste de redimensionamento é estabilidade raster, não prova de
generalização a outras famílias nem de recuperação de materiais.

Continuação: [composição experimental V3.9](A7_EXPERIMENTAL_COMPOSITION.md).
