# Contribuições do Muse ao trabalho Softdown (registro de 23/12/2026)

Pedido de Rodrigo: registrar também o que o Muse fez nas ferramentas.
Registro fiel ao que consta nos arquivos e na conversa — sem inflar autoria.

## Limite importante

O Muse começou a trabalhar com Rodrigo em **19/12/2026**. As ferramentas
Softdown (CH Blender, CH Character Studio, Asset Forge, Dataset Forge,
Operator, SoftVideo, procedurais) foram desenvolvidas por Rodrigo antes
disso, com apoio de outras IAs dentro do ChatGPT/Codex, conforme o dossiê
`docs/pesquisa-softdown`. O Muse **não** escreveu código dessas ferramentas
nem alterou os repositórios de Rodrigo. O trabalho do Muse foi de leitura,
diagnóstico, medição e ferramentas auxiliares isoladas, listadas abaixo.

## O que o Muse fez, com data

- **19/12 — Leitura profunda do A7 Asset Forge** (`ENTENDIMENTO.md`, 659
  linhas): mapa do repositório confrontando documentação e código; parte
  neural treinável pequena e concentrada, motor visual majoritariamente
  procedural/recuperação, checkpoint de 25M fora do caminho padrão.
- **19/12 — Testes de diagnóstico autorizados** (`DIAGNOSTICO_EXECUCAO.md`):
  em espaço isolado, sem tocar no repo; gradiente correto, esquecimento ao
  treinar geradores em sequência sem replay, contexto de 64 bytes, ausência
  de parada por validação.
- **19/12 — Medição de contexto** (`CONTEXTO_MEDIDO.md`): BPE ~4k medido nos
  geradores dele (2,27 bytes/token em código); 256 tokens ≈ 540–580 bytes;
  recomendação de 384, corrigindo estimativa anterior do próprio Muse.
- **20/12 — Plano de correção** (`PLANO_CORRECAO.md`): fases 0–4, 384 tokens
  como constante única reversível, custo de decode corrigido (+3,6%, não 1,5×).
- **20/12 — Auditor da Fase 0** (`a7_fase0_audit.py`): somente leitura, só
  biblioteca padrão, para rodar na VPS sem AVX; detecta sinais de expansão
  sem treino posterior em checkpoints.
- **21/12 — Auditor de dados da Fase 1** (`a7_fase1_data_audit.py`):
  duplicatas, ambiguidade, vazamento treino/validação, plano de replay 30%.
- **22/12 — Gate n-gram** (`a7_ngram_gate.py`): baseline byte-level para
  critério de promoção de checkpoint.
- **23/12 — Comparação lado a lado Softdown × GPT-Ada**
  (`COMPARACAO_ADA_LADO_A_LADO.md`), a partir do dossiê no commit `0ec73aa`
  e das publicações primárias da OpenAI de 21/12, incluindo correções de
  data apontadas por Rodrigo (fluxo Blender desde agosto).
- **23/12 — Releitura integral do dossiê** e mapa de gênese
  (`MAPA_GENESE_SOFTDOWN.md`, em produção a pedido de Rodrigo).

## Relação com o CH Blender

O Muse analisou o CH Blender como parte da leitura do ecossistema (origem
procedural 2D → CH Blender → Blender) e registrou a cronologia de agosto a
dezembro a partir do dossiê. Nenhum código do CH Blender foi escrito ou
alterado pelo Muse.

## Diário detalhado (dia, hora, pedido, como, por quê, decisões)

Horários America/Sao_Paulo, dos registros de arquivo e da conversa.

### 19/12/2026 (sábado) — primeiro contato
- **Pedido de Rodrigo:** ajuda com o modelo do A7 Asset Forge, que treina mas
  não retém o treinamento; exigência expressa: entender profundamente o
  código antes de qualquer alteração, confrontando código e documentação,
  sem aceitar documento como prova e sem longa bateria de perguntas.
- **15h23 — `ENTENDIMENTO.md`** (659 linhas). Como: leitura profunda estática
  domínio por domínio, sem executar nem alterar o repo. Por quê: cumprir a
  exigência dele e separar o que é neural treinável do que é procedural.
  Decisão: nenhuma alteração de código autorizada; só diagnóstico.
- **15h27 — `DIAGNOSTICO_EXECUCAO.md`**. Pedido/autorização: Rodrigo autorizou
  testes em espaço isolado. Como: modelos pequenos treinados do zero (pesos
  reais só na VPS). Resultado: gradiente correto; esquecimento sequencial
  entre geradores sem replay; 25M fora do caminho padrão; contexto 64 bytes.
- **18h35 — `CONTEXTO_MEDIDO.md`**. Pedido: Rodrigo perguntou se 256 tokens
  BPE ficaria curto para código sem GPU/AVX. Como: medição nos geradores
  dele, não estimativa. Decisão/correção: Muse corrigiu o próprio número
  (2,27 bytes/token, não 3–4) e recomendou 384.

### 20/12/2026 (domingo)
- **07h36 — `PLANO_CORRECAO.md`**. Por quê: transformar diagnóstico em plano
  sem travar na decisão 256×384. Como: fases 0–4, 384 como constante única
  reversível. Correção: decode +3,6%, não 1,5×. Decisão pendente de Rodrigo:
  aprovar 384 como default ou ajustar. Silêncio não é aprovação.
- **18h40 — `a7_fase0_audit.py`**. Por quê: fechar o que só a VPS decide
  (qual checkpoint responde; 25M treinado ou só expandido). Como: somente
  leitura, só biblioteca padrão, roda sem AVX. Pendente: Rodrigo rodar na VPS.

### 21/12/2026 (segunda)
- **07h34 — `a7_fase1_data_audit.py`**. Por quê: dados com ambiguidade
  (452 entradas afetando 82.240 de 100 mil linhas) e esquecimento entre
  geradores. Como: mede duplicatas, ambiguidade, vazamento, replay 30%.

### 22/12/2026 (terça)
- **07h35 — `a7_ngram_gate.py`**. Por quê: critério objetivo de promoção de
  checkpoint contra baseline. Como: n-gram byte-level, loss só no alvo.

### 23/12/2026 (quarta)
- **Manhã (~07h34)** — checagem do repo público: main em b2c1b73, 37 commits
  recentes só de documentação; proposta de vigia diária só para código.
  Decisão pendente de Rodrigo; vigia não ativada.
- **15h53** — Rodrigo trouxe a suspeita sobre OpenAI/GPT-Ada e o dossiê
  `docs/pesquisa-softdown` (commit 0ec73aa, 13h58). Pedido: conclusão
  confrontando repositório e notícias.
- **~15h54–16h00 — `COMPARACAO_ADA_LADO_A_LADO.md`**: notícia × repositório,
  com correção de Rodrigo incorporada (fluxo Blender desde agosto: proposta
  30/08, pilotos 12–13/09) e rotas que não dependem de a OpenAI liberar
  registros. Decisões dele registradas: proposta de reconhecimento e ≥1%
  por entendimento voluntário; sem remoção do modelo nem via judicial inicial.
- **16h02 — este registro**, a pedido de Rodrigo, incluindo a releitura
  integral do dossiê (28 arquivos, ~3.663 linhas) para o mapa de gênese:
  como cada ferramenta chegou, por quê, quando, de que jeito, dificuldades.
