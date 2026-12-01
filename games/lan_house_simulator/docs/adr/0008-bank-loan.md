# 0008 Banco do Tony e fluxo de caixa

O banco abre em março de 1998 nas campanhas histórica e clássica. O Tony
pode contratar entre R$ 1,00 e R$ 30.000,00 em dinheiro do jogo, com um
contrato ativo por vez. A simulação mostra as ofertas em 6, 12 e 24
meses, o custo, o primeiro vencimento e o valor da última parcela quando
houver ajuste de centavos. Perto do fim de 2030, são oferecidos somente
prazos que cabem no calendário de fechamentos.

## Vencimento e atraso

A taxa inicial de balanceamento é de 1% ao mês em juros simples sobre
o valor contratado. A partir do fechamento do mês da contratação, as
parcelas vencem depois das contas do salão. Se o caixa não cobrir tudo
que já venceu, o saldo vencido permanece pendente. A partir do próximo
fechamento, o saldo que já estava em atraso acumula 1% ao mês. O Tony pode
pagar o saldo vencido pelo painel do banco quando tiver caixa suficiente.

A R$ 1.740,00 em 12 meses, são 12 parcelas de R$ 162,40 e total de
R$ 1.948,80. A R$ 30.000,00 em 24 meses, são 24 parcelas de R$ 1.550,00 e
total de R$ 37.200,00. Essas taxas são regras de jogo.

## Contabilidade e fronteiras

O módulo `sim/bankLoan.ts` guarda o contrato e o histórico acumulado de
principal em centavos. O crédito aumenta o caixa. A devolução do
principal reduz o caixa. Os juros entram nas despesas quando pagos. A
conciliação de caixa inclui o principal ainda a devolver. O aviso do
próximo fechamento soma as contas do salão e a previsão de cobrança do
banco. O comprovante das contas do salão continua com suas cinco rubricas.

O empréstimo é um campo opcional na partida. Saves anteriores seguem
carregando sem conversão. O motor vence e cobra parcelas no fechamento
mensal. O Angular exibe as ofertas e solicita comandos por meio de um
contrato tipado. A porta da aplicação consulta a partida ativa e a
gravação usa o fluxo de save existente após contratar ou pagar.

Os testes exercitam desbloqueio, limite, parcelas, juros de atraso,
quitação e exportação/importação. O cenário de navegador usa a tela
Angular em desktop e toque emulado e confirma as alterações após recarga.
