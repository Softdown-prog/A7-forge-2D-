# Compatibilidade do A7 e Lan House Simulator

O motor principal é volumétrico; consulte o [README principal](../../README.md).
O nome de pacote Python e os aliases `a7-forge-2d` e `ch-visitor-forge-2d`
continuam para os comandos preservados. A autoria 2D genérica, pincéis,
grafos, rig 2D, galeria, cercas e pixel-character foram retirados do pacote
ativo. O alias ch-fence-2d e comandos correspondentes não existem mais.

```sh
python -m visitor_forge_2d draw-recipe --recipe games/lan_house_simulator/authoring/recipes/vending_machine_study.json --output out/lhs-forge/vending
python -m visitor_forge_2d pack-animation --recipe caminho/animation.json --output out/animation
```

O primeiro mantém exatamente a receita e o render de formas do LHS.
O segundo empacota frames já renderizados, independentemente de sua origem.
A antiga versão completa, inclusive seus testes, receitas e documentação, está
na [revisão histórica 770d692](https://github.com/Softdown-prog/A7-forge-2D-/tree/770d692498606cfeae6c708d6248893ec2505e3b/tools/visitor_forge_2d/).
A consulta a referências de arte antigas não exige reativar o motor vetorial.
