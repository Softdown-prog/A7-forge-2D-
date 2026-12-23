# Da pose ao jogo em sete repositórios

[Voltar ao caderno](README.md)

## A caminhada passou por vários critérios de sucesso

| Data de 2026 | Revisão | Pergunta que a alteração permite investigar |
|---|---|---|
| 23/09 | City Horizon [8148420](https://github.com/Softdown-prog/City-horizon-/commit/8148420600b93af464e318ca5d85995e118822e7) | Como alternar repouso e caminhada na vista sul? O script trabalha com um único sentido. |
| 24/09 | City Horizon [4a85051](https://github.com/Softdown-prog/City-horizon-/commit/4a850511043015d8f85f634c89f4cc656a4eb284) | O visitante mantém a identidade em quatro direções? A revisão registra limites do recorte plano nas articulações. |
| 01/10 | A7 Forge [ecd77b1](https://github.com/Softdown-prog/A7-forge-2D-/commit/ecd77b12945c9490695c13a7b3c915a3c44f5836) | Como continuar fora do jogo? A [comparação por conteúdo](03-transferencia.md) identifica poses e testes preservados. |
| 03/10 | CH Blender [76172a8](https://github.com/Softdown-prog/Ch_blender/commit/76172a8c6afb9c39fc21e9961a5f9763e188507f) | Como executar a produção 3D de modo independente? O escopo de migração inclui receitas, contratos e ferramentas de execução. |
| 06/10 | A7 Forge [601ee809](https://github.com/Softdown-prog/A7-forge-2D-/commit/601ee809288c8389de10b6821f126237a7275799) e [78bbe703](https://github.com/Softdown-prog/A7-forge-2D-/commit/78bbe703174ae010447761f0965ea5da2428eebb) | O primeiro módulo empacota os quadros. O segundo desenha quatro direções e quatro fases de caminhada na resolução final. |
| 06/12 | A7 Forge [39c24a1](https://github.com/Softdown-prog/A7-forge-2D-/commit/39c24a19599c048a53f6191d063b0aaf27ca9209) | É possível mover partes da mesma malha? O piloto do pirata liga a raiz, o tronco e a cabeça e usa uma função senoidal para o balanço. |
| 12/12 | CH Blender [499f103](https://github.com/Softdown-prog/Ch_blender/commit/499f1031f34482027db1c598c24830302a766dc1) | Como revisar a passada sem renderizar tudo outra vez? O GIF pode ser derivado da folha existente com a coordenada vertical do pé. |
| 16/12 | Terrania [d636463](https://github.com/Softdown-prog/Terrania/commit/d636463d9eb0e6dcdafa7ded9c71debb70dc27c6) | Como o jogo posiciona uma montaria? A documentação registra 104 quadros em oito direções, células de 256 px, pivô (128, 183) e cavaleiro separado. |

A passagem de quatro para oito direções aqui envolve personagens e destinos diferentes. O pirata é um piloto de articulação. O urso é um caso de integração no jogo. Para provar que um arquivo passou de uma etapa a outra, seria necessário ligar o manifesto de saída à entrada do consumidor.

## Uma comparação de escala

Uma âncora dentro da célula é um requisito que o empacotador pode verificar. Para avaliar deslizamento, é preciso observar o pé durante o apoio em relação ao chão, descontando o deslocamento previsto do personagem. Na montaria, outro ponto precisa ser acompanhado ao mesmo tempo, o encaixe do cavaleiro na sela. Essas são verificações propostas para uma próxima revisão visual.

## Três funções que podem se confundir ao ler o histórico

- **Lan House Simulator** [b973f4c](https://github.com/Softdown-prog/Lan-House-Simulator/commit/b973f4c7aef1ee2deb1503e47b3a796f231f413d) implementa microcenas de monitor em TypeScript. O jogo escolhe a atividade por sessão e desenha em tempo de execução. A animação pode existir sem uma folha de quadros pré-renderizada.
- **a7-forge-2d** [c0bcc15](https://github.com/Softdown-prog/a7-forge-2d/commit/c0bcc15aa96ccd770d061388aaf84b503f383c94) registra sincronização do site para Pages. Uma cópia publicada não deve ser contada como uma segunda implementação da ferramenta. O repositório de desenvolvimento deste caderno termina em hífen.
- **A7 Dataset** [8730711](https://github.com/Softdown-prog/A7-dataset-/commit/873071134de8c925ec022cccc8878f48a9fba522) exporta mapas de supervisão para geometria. O consumidor de uma amostra precisa de informações que permitam conferir a forma. Já o jogo precisa saber onde posicionar a imagem. O [estudo do operador](04-operador.md) acompanha essa diferença.
