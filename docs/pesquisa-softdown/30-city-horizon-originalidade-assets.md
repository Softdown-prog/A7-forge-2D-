# 30 — City Horizon: originalidade, roda-gigante, barca, estação e cidade litorânea

**Complemento de 23/12/2026 · autoria e direção do projeto: Softdown.** Datas dos marcos abaixo são as datas de commit consultadas, convertidas para Brasília (UTC−03). Esta nota preserva referências originais e separa o que foi efetivamente verificado do relato do desenvolvedor. Não constitui laudo pericial nem afirmação de incorporação de assets por terceiros.

[Índice](README.md) · [CH Blender](13-ch-blender.md) · [Comparação Voyager](25-voyager-motion-lab-claude.md) · [Titularidade e preservação](21-titularidade-licencas-preservacao.md)

## 1. Roda-gigante: regra expressa de originalidade

A receita original de 21/09/2026, às 20h39 de Brasília (23h39 UTC), identifica o contrato `CITY_HORIZON_FERRIS_WHEEL_V1`, asset `attraction.park_ferris_wheel.01`. O campo `prototypeNotes.referencePolicy` registra literalmente:

> Use classic Tycoon readability only; do not copy a specific proprietary Ferris wheel design.

Em português: utilizar apenas a legibilidade visual típica de jogos tycoon clássicos, sem copiar o desenho proprietário específico de uma roda-gigante. O campo `designIntent` descreve uma atração compacta original, suportes em A, doze gôndolas coloridas e plataforma de embarque.

- [Receita JSON histórica — 929243e](https://github.com/Softdown-prog/City-horizon-/blob/929243ed5661c1ffdbc42d63a6df91981309f64d/tools/tycoon_photo_studio/assets/park_ferris_wheel_3x2.ferris.json).
- [Script Python original — 2d91f0b, 21/09 às 20h40](https://github.com/Softdown-prog/City-horizon-/blob/2d91f0b25b3c025c84e26b262eb250ada534c7db/tools/tycoon_photo_studio/build_ferris_wheel.py). A descrição do script explicita uma silhueta própria, geração geométrica no Blender, rotações e contrarrotação das gôndolas.
- [Primeira promoção do runtime — b2e1277, 22/09 às 11h15](https://github.com/Softdown-prog/City-horizon-/commit/b2e12770c46a7206add4cace8946169f1042d66e).
- [Promoção de landmark em 1024 px — 6941945, 24/09 às 12h27](https://github.com/Softdown-prog/City-horizon-/commit/6941945242a3886478ff1fc42d538872200fb5f4).

### Características comparáveis da receita e da animação

| Característica | Valor no protótipo de 21/09 |
|---|---|
| Ocupação | 3 × 2 tiles |
| Estrutura | Dois pares de suportes em A; aros, raios e eixo |
| Gôndolas | 12, distribuídas radialmente |
| Raio da roda / altura do eixo | 2,65 / 3,55 unidades |
| Raio dos tubos do aro e raios radiais | 0,075 / 0,035 unidade |
| Lógica de movimento | Rotação no eixo Y; contrarrotação para manter gôndolas na vertical |
| Produção | Câmera e luz canônicas, fundo transparente, quatro vistas |
| Animação prevista | 12 quadros por direção a 8 fps |

O [manifesto original de 22/09](https://github.com/Softdown-prog/City-horizon-/blob/b2e12770c46a7206add4cace8946169f1042d66e/assets/city_park/ferris_wheel/attraction.park_ferris_wheel.01_runtime_manifest.json) registra 12 quadros em cada uma das quatro direções (48 células de animação), resolução de 256 × 256 e pivô (128, 146). Em [24/09](https://github.com/Softdown-prog/City-horizon-/blob/6941945242a3886478ff1fc42d538872200fb5f4/assets/city_park/ferris_wheel/attraction.park_ferris_wheel.01_runtime_manifest.json), a resolução sobe para 1024 × 1024 e pivô (512, 554), preservando 48 células e o atlas combinado 4 × 12. O manifesto fixado tem blob Git `ad74c8e3c17a7c69a5fda675d55dac25fc6ec774`. O SHA-256 do proxy aprovado registrado nele é `5c57e70a352d50776733b7fba7520256868018abf55fadc470f809c1e400637a`.

A quantidade de quadros no manifesto final não é o número total de PNGs de todas as iterações. O desenvolvedor relata mais de cem PNGs durante o processo; essa contagem histórica de intermediários ainda precisa ser conferida nos artefatos de render e nas sessões locais. Não confundir folhas finais, células e PNGs individuais.

## 2. Outros assets e cenário: fontes anteriores a 21/12

| Data BRT | Artefato e evidência original | Característica verificável |
|---|---|---|
| 19/09/2026, 11h36 | [Cenário litorâneo — a161103](https://github.com/Softdown-prog/City-horizon-/blob/a161103a9f948afb78166ac84e887c7759c0714f/assets/scenarios/recreated_beach_water_v2.json) | JSON com 530 entradas de terreno, 34 entradas de edifícios e 55 entradas de vias; areia seca e molhada, oceano raso e profundo. |
| 19/09/2026, 17h26 | [Bake de superfície de água no Blender — 1b624ec](https://github.com/Softdown-prog/City-horizon-/commit/1b624ecbcdc89fe0ac4345872363daaa215a4a61) | Registro da produção de tile de água por Blender, separado do cenário composto. |
| 21/09/2026, 20h39–20h40 | [Roda-gigante: receita](https://github.com/Softdown-prog/City-horizon-/commit/929243ed5661c1ffdbc42d63a6df91981309f64d) e [builder](https://github.com/Softdown-prog/City-horizon-/commit/2d91f0b25b3c025c84e26b262eb250ada534c7db) | Contrato, parâmetros e geração procedural próprios documentados; sem copiar um desenho proprietário específico. |
| 26/09/2026, 22h28–22h30 | [Barca viking: receita](https://github.com/Softdown-prog/City-horizon-/blob/c7831b3a5d278d60b264d6b75024810e94f752ef/tools/tycoon_photo_studio/assets/park_viking_ship_5x4.viking.json) e [builder protegido](https://github.com/Softdown-prog/City-horizon-/commit/53d4cf8a585af3badd1800abeeb294916a254b2f) | Atração de parque 5 × 4, casco amadeirado, estrutura metálica, sete fileiras de assentos, pivô de balanço `SwingPivot`; referência estrutural/composicional, sem copiar a bilheteria, letreiros ou cenário da referência. |
| 27/09/2026, 17h33 | [Promoção inicial das quatro rotações da barca](https://github.com/Softdown-prog/City-horizon-/commit/d5512e72fe2847aa1b4f8b5e6e5581775ce3b530) | PNGs estáticos direcionais versionados; não implica animação final aprovada. |
| 11/10/2026, 17h45 | [Receita da estação ferroviária — 9bdd46b](https://github.com/Softdown-prog/City-horizon-/blob/9bdd46b07fcbf9c0a604031998a6efb4d4a19e1b/tools/tycoon_photo_studio/assets/rail_terminal_station_b_v1.station.json) | Contrato `CH_RAIL_STATION_SOURCE_V1`, 5 × 3, alvenaria histórica e ferrovia industrial, porta de trilho e ponto de parada, sprites RGBA em quatro rotações. |
| 13/10/2026, 14h37 | [Integração de estação no catálogo — 61b468a](https://github.com/Softdown-prog/City-horizon-/commit/61b468a478641cd6324ddb83d88537627511a360) | Definição reutilizável da estação, sprites direcionais e script de validação. |

A barca viking é o candidato localizado no City Horizon para examinar a referência do desenvolvedor à “barca”; ainda não está identificado o objeto correspondente no vídeo externo.

## 3. Política de criação própria em outros registros

Os registros de conversas recuperados também indicam instruções recorrentes de originalidade, sintetizadas sem publicar transcrições privadas: em 04/09, distinguir inspiração de jogabilidade de replicação de outros jogos; em 01/10, exigir maior originalidade no carrossel do City Horizon; em 03/10, rejeitar uma proposta de carrossel por semelhança e solicitar reconstrução própria; em 05/11, preservar uma identidade própria no Terrania e evitar cópia; em 05/12, solicitar produção de imagens próprias em vez da coleta de imagens da internet. O carrossel é uma atração diferente da roda-gigante. Esses registros corroboram uma diretriz de design, não demonstram por si só a proveniência de todos os assets ou exclusividade de técnicas comuns. A regra de referência mais relevante para a roda-gigante encontra-se no próprio JSON versionado em setembro, citado acima.

## 4. Comparação externa e reconhecimento

O responsável pelo projeto relata reconhecer a roda-gigante, a barca, a estação e uma cidade litorânea nas demonstrações associadas ao GPT-Ada, e solicita apuração de eventual uso sem crédito. A consulta textual em 23/12/2026 às páginas oficiais [Apresentamos o OpenAI Voyager](https://openai.com/pt-PT/index/voyager/) e [The next generation of game development](https://openai.com/index/next-generation-game-development/) não encontrou a expressão “Softdown”; a busca pela expressão “City Horizon” na segunda página também não encontrou ocorrência. Essa observação limita-se ao texto indexado das páginas consultadas, não significa que exista dever de atribuição nem que houve uso dos assets.

Não foram cotejados, nesta rodada, os quadros exatos do vídeo externo e os assets correspondentes. Não foi localizada evidência de transferência de seus arquivos, código ou geometria para a demonstração. A autoria e cronologia dos arquivos do City Horizon são distintas da apuração de eventual uso externo. A [comparação anterior de Motion Lab/Voyager](25-voyager-motion-lab-claude.md) examinou outras cenas e documentou diferenças; não é a identificação dos quatro objetos aqui relatados.

Para uma comparação visual independente, conservar a versão pública exata do vídeo, o intervalo temporal, quadros e hashes, e confrontar com a revisão histórica e suas fontes (geometria e proporções, contagem de gôndolas, arranjo de raios e barras, mecanismos de embarque, cores, dimensões relativas e detalhes incomuns). Registrar também diferenças e outras referências plausíveis. Se a utilização de alguma contribuição própria for confirmada, encaminhar o pedido de esclarecimento e crédito pelos canais apropriados.

**Escopo:** leitura de receitas, scripts, manifestos, histórico de commits e cenário; sem novo render, sem alteração dos originais e sem publicação de arquivos privados. A nota documenta a política original e a anterioridade das criações da Softdown, além de delimitar o que falta para examinar a hipótese de uso externo.
