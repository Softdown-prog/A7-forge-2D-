# Extração visual V2.1–V2.3 — piloto offline

Motivação: relatório DOT de 20 referências reais (12 acima de 1 MP;
4 descritores em 8 originais aceitos; 8 candidatos adicionais em cópias
reduzidas; 12 fontes, abaixo do mínimo de 15). NumPy/Python passaram
teste sintético; não há treino real aprovado. Este piloto não altera a
ingestão permanente V1, o schema, os checkpoints, o Drive, PostgreSQL ou R2.

## Uso

```sh
python -m visitor_forge_2d.visual_observation_v2 referencia.png --output revisao-v2
```

Orçamento experimental: 8 MiB comprimidos, 4 MP por folha, 4096 por eixo,
1 MP por quadro, 16 regiões e 32 MiB de artefatos derivados. Não é
medição de RAM. Folhas animadas/múltiplas páginas permanecem no fluxo V1.
Os quadros são recortados antes de qualquer redução; máscara e crop PNG
preservam pixels e coordenadas originais. Somente a assinatura de forma
é normalizada para 24×24. SVG é aproximação da grade, não contorno exato.

A grade é uma hipótese espacial por projeções nativas e gutters vazios.
Uma célula ausente em grade coerente recebe motivo; uma grade ambígua não
vira automaticamente um sprite inteiro. Uma região única também não
prova a categoria da referência. Não infere ordem ou semântica da animação.
Para fichas/cenários com regiões conhecidas, fornecer --layout com JSON
privado e hash SHA256 da fonte:

```json
{"contract":"A7_NATIVE_LAYOUT_V1","sourceSha256":"HASH_REAL",
 "size":[1400,1000],"boxes":[[0,0,350,500],[350,0,700,500]]}
```

Caixas são nativas, exclusivas e não sobrepostas. Quando o fundo geral é
indeterminado, tenta avaliar cada caixa explícita. Um fundo local também
indeterminado fica sem máscara, sem eliminar as demais regiões.
O alfa binário usa limiar 128 e conserva buracos reais. Para opacos com
borda quase uniforme, contraste RGB máximo >=30 fornece uma máscara
candidata. Pixels semelhantes ao fundo isolados do exterior por uma
barreira de contraste são exportados separadamente em uncertain-N.png;
não são preenchidos automaticamente. Não é solução geral para texto,
ornamentos, sombras, fundos complexos ou buracos conectados ao exterior.
Caixas e máscaras requerem revisão humana.

## Aceite antes de integrar à produção

1. Repetir as 20 fontes reais, incluindo as cinco iniciais, sem gravar
   originais nem usar a fila permanente. Registrar pico RSS, tempo, bytes,
   motivos de rejeição e regiões úteis por fonte.
2. Comparar alfa nativo com referência no limiar; para opacos comparar com
   máscaras manualmente anotadas (IoU, contorno e buracos). Não tratar
   a máscara V1 como verdade de referência.
3. Obter pelo menos 15 fontes distintas **revisadas** e descritores válidos.
   Definir famílias e separar folhas inteiras, inclusive variantes de
   uma família, antes do treino. Nunca dividir quadros da mesma folha.
4. Homologar RAM/CPU no ambiente autorizado e comparar baseline em
   referências inéditas. Só então decidir expansão de limites e integração.

Todos os registros têm trainingEligible=false. A assinatura V2 preserva
proporções e muda a origem do descritor; não misturar silenciosamente com
a campanha V1, mesmo usando o mesmo cálculo de vetor de 36 dimensões.
A integração ao banco/treinador e o gate por revisão/família são fases
posteriores. Sem aprovação automática, nem garantia de qualidade artística.

Próxima etapa: [revisão nativa e corpus por famílias](A7_NATIVE_VISUAL_REVIEW.md).
