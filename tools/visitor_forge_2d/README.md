# Compatibilidade do A7 e Lan House Simulator

Consulte o [mapa de módulos](src/visitor_forge_2d/README.md) e o [índice de ferramentas](../../docs/INDEX.md). A autoria procedural 2D antes do Blender é a direção solicitada pelo proprietário; este README registra o estado técnico atual, não uma mudança dessa direção.

O motor principal é volumétrico; consulte o [README principal](../../README.md).
O nome de pacote Python e os aliases `a7-forge-2d` e `ch-visitor-forge-2d`
continuam para os comandos preservados. A autoria 2D genérica, pincéis,
grafos, rig 2D, galeria, cercas e pixel-character foram retirados do pacote
ativo. O alias ch-fence-2d e comandos correspondentes não existem mais.

```sh
python -m visitor_forge_2d draw-recipe --recipe tools/visitor_forge_2d/examples/legacy_vending_machine_study.json --output out/lhs-forge/vending
python -m visitor_forge_2d pack-animation --recipe caminho/animation.json --output out/animation
```

O primeiro mantém exatamente a receita e o render de formas do LHS.
O segundo empacota frames já renderizados, independentemente de sua origem.
A antiga versão completa, inclusive seus testes, receitas e documentação, está
na [revisão histórica 770d692](https://github.com/Softdown-prog/A7-forge-2D-/tree/770d692498606cfeae6c708d6248893ec2505e3b/tools/visitor_forge_2d/).
A consulta a referências de arte antigas não exige reativar o motor vetorial.

O [runbook do runtime permanente](runtime/README.md) cobre a fila de tarefas,
a atualização por release e a homologação da VPS.

A fase 5A acrescenta [composição 2D guiada por conhecimento](docs/A7_KNOWLEDGE_COMPOSITION.md), sem reativar os módulos históricos retirados. A composição usa partes 2D explicitamente revisadas, não silhuetas completas ou receitas volumétricas.

O [treino experimental de decisões de cajado](docs/learning/A7_STAFF_EDIT_TRAINING.md) lê o corpus geométrico auditado do Dataset Forge sem abrir o teste reservado.
