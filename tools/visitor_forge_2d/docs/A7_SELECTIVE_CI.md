# CI seletivo da A7

O CI de desenvolvimento usa o diff do push ou o diff entre a base do PR
e o HEAD efetivamente testado (merge do PR). O seletor roda antes dos testes,
sem dependências novas. A primeira versão otimiza os módulos isolados:
projéteis, magias de área, rastros de espada e detalhamento Canvas 2D
quando presente. Mudanças em projéteis/área também verificam Canvas se
o módulo estiver instalado. Um lote com múltiplos módulos usa a união.

Somente arquivos explicitamente mapeados podem reduzir a suíte.
Qualquer alteração compartilhada, volumétrica, de pacote, infraestrutura,
arquivo desconhecido ou removido, teste ausente ou diff inválido roda
a suíte completa. O primeiro commit do próprio seletor também é completo.
Não desativa testes nem altera critérios de aceite.

Em modo focado, o workflow de motor executa contratos selecionados e
testes do seletor. O browser testa apenas prévias afetadas; não repete
contratos volumétricos. Smoke do wheel e compatibilidade LHS são
preservados em modo completo. A receita LHS aciona o workflow de motor.

Os dois workflows continuam disponíveis por workflow_dispatch (sempre
completo) e passam a ter regressão completa semanal aos domingos, 04:17
e 04:47 UTC respectivamente. Antes de entregas finais executar os dois
manualmente. Nenhuma alteração no Lan House Simulator ou Terrania.
O resumo do CI informa o modo, motivo e arquivos de teste efetivos.
Não há estimativa de economia até medir os próximos runs focados.
