# Revisão técnica de IK e contatos

Os pilotos foram renderizados a 96 px nas quatro direções do motor CPU. O Pirata Abissal V4 usa a mesma geometria e as mesmas chaves FK dos dois lados da comparação. A versão com IK declara o apoio simultâneo na caminhada e preserva os horários de apoio e fase aérea da corrida. A métrica de caminhada aplica o horário do candidato às duas versões para medir a mesma janela de apoio.

| Medida | Antes | Com IK |
| --- | ---: | ---: |
| Deslizamento máximo de apoio na caminhada | 0,368460 | < 0,000001 |
| Maior deslocamento de vértice entre quadros na caminhada | 0,374576 | 0,320435 |
| Maior deslocamento de vértice entre quadros na corrida | 0,526311 | 0,443084 |
| Distância da mão secundária à empunhadura no ataque sintético | 0,535886 | < 0,000001 |
| Distância do punho ao alvo no movimento sintético de escudo | 0,655079 | < 0,000001 |

As distâncias estão em unidades da malha. A corrida manteve a altura aérea de 0,18 unidades nos quadros 4 e 8. O erro de fechamento dos loops de caminhada e corrida foi zero nos pivôs e vértices. As poses FK da corrida ainda podem exceder em até 4° o intervalo de flexão declarado para o IK.

- Caminhada e corrida do Pirata Abissal V4. [Prancha da caminhada](walk.png) · [Prancha da corrida](run.png) · [Métricas](gait-metrics.json)
- Empunhadura dupla e movimento com escudo em geometria sintética. [Prancha do ataque](attack.png) · [Prancha do escudo](shield.png) · [Métricas](equipment-metrics.json) · [Playwright desktop e mobile](equipment-playwright.json)

A referência antes do ajuste do escudo registra a distância ao mesmo alvo de punho em todos os quadros. A correia e o acessório articulado mantêm suas dimensões durante o movimento. Os pilotos fornecem evidência técnica para revisão humana.

Em uma execução na CPU do ambiente de testes, a amostragem de caminhada caiu de 8,80 para 5,70 s e a de corrida de 10,52 para 6,59 s. A exportação das quatro direções levou 120,39 → 115,70 s na caminhada e 119,77 → 114,78 s na corrida. Os dois atlas RGB565 do piloto somam 102.089 bytes com IK. Esses tempos correspondem ao Pirata V4 com oito quadros por direção.
