# Terranium Online e a transição para City Horizon

[Índice](README.md) · [Sessões de agosto](06-sessoes.md) · [Terrania de outubro](08-migracao.md)

**O nome Terranium Online aparece na retrospectiva do autor de 15/09/2026, às 16h52 de Brasília.** O relato identifica uma tentativa de levar o RPG ao navegador antes de City Horizon. Os personagens já existiam, mas a caminhada continuava insatisfatória. A busca não identificou um repositório, uma versão publicada ou um commit inequívoco dessa tentativa.

## O que os registros permitem reconstruir

Datas e horas de Brasília. As conversas abaixo foram resumidas por função. As avaliações de ferramentas registram a discussão da época.

| Quando | Fonte | Decisão ou resultado |
|---|---|---|
| 03/09 21h43 | Autor | Relatou ter interrompido o Terranium. O [histórico nativo](05-terranium.md) continuou disponível. |
| 04/09 12h23 | Análise no chat | O teste atribuído ao PixelLab entregou oito vistas de 56 × 56 px em PNG RGBA, em repouso. Ter todas as direções ainda deixava em aberto a passagem de uma pose à seguinte. |
| 04/09 17h04 | Proposta no chat | Avaliar o Ludo para arte pintada e exportação de quadros com metadados. Permaneciam pendentes a transparência nas bordas, o pivô e a proporção. |
| 04/09 17h08 | Autor | Relatou dificuldades persistentes no projeto. O encerramento da tentativa anterior e a continuidade dos estudos de arte são registros compatíveis. |
| 04/09 21h36 | Proposta no chat | Bairro Vivo foi o título provisório de um simulador urbano offline. Edificações estáticas permitiriam testar o jogo com menor dependência de animação de personagens. |
| 05/09 10h32 | Autor | Considerou montar o personagem no Blender, articulá-lo e exportar a caminhada em uma folha de sprites. |
| 05/09 14h01 | Autor | Priorizou Windows nativo, C++20, SDL3 e jogo local para um jogador. |
| 06/09 10h35 | Relatório no chat | O protótipo urbano local registrou quatro testes aprovados e uma cafeteria com saldo mensal de 140. Os testes originais não foram reexecutados. |
| 11/09 19h37 | Autor | Pediu leitura do City Horizon sem modificações. A análise descreveu câmera isométrica, construção, estradas e economia. |
| 13/09 22h16 | Sessão técnica | A proposta de máscaras passou a usar identificadores de regiões com receita de variante, preservando pixels fora da seleção. |
| 15/09 16h52 | Retrospectiva do autor | Situou Terranium Online entre o RPG e City Horizon. Descreveu também uma ideia inicial de City Horizon online antes da prioridade offline. |

Esses horários datam as conversas. O relato de 15/09 situa a tentativa em relação aos demais projetos, mas não fixa a data de início ou fim do desenvolvimento online. Não atribuímos à versão web os seis quadros norte encontrados no executável nativo. Faltam a folha e o código usados pelo navegador para fazer essa comparação.

## Duas conferências independentes no GitHub

**A cafeteria.** O [teste de economia de City Horizon](https://github.com/Softdown-prog/City-horizon-/blob/2e422f27dba7f64632b2ce0b79b3b1e16b8393eb/src/economy_simulation_test.cpp) exige custo de construção de 2.500, manutenção mensal de 80, receita cheia de 220 e população de 20 para a receita integral. A diferença entre 220 e 80 reproduz os 140 do relato de 06/09 sob receita plena. Essa correspondência verifica o cálculo. O código de setembro não identifica sozinho a compilação local que produziu o resultado.

**Máscaras.** Em 14/09, o [contrato de tools_python](https://github.com/Softdown-prog/tools_python/blob/01604c5da353ec6606271a5e60e0046fd6ac268b/asset_masks/mask_contract.py) já define CH_MASK_V1, máscaras indexadas de oito bits e receitas de região para recoloração ou textura. A [pasta de ferramentas](https://github.com/Softdown-prog/tools_python/tree/01604c5da353ec6606271a5e60e0046fd6ac268b/asset_masks) inclui geração, aplicação, validação e testes. A discussão de paletas do herói em agosto e essa implementação compartilham a pergunta sobre como alterar apenas parte de uma imagem. Não foi demonstrada uma transferência direta do código do RPG.

## Como evitar confundir as versões

- [2d2 / worldgame](05-terranium.md) é o protótipo C++ e SDL3 de agosto.
- Terranium Online é o experimento para navegador referido em setembro. A implementação ainda está sem localização confirmada.
- [Terrania: Origins](08-migracao.md) tem uma abertura documentada em 29/10. A existência de código multiplayer nesse projeto posterior não identifica a tentativa anterior.
- O [catálogo Worldgame no A7](https://github.com/Softdown-prog/A7-forge-2D-/blob/9d000ec773f6f2b893f3da124d7407578b57bbc2/tools/visitor_forge_2d/projects/terrania/references/worldgame_2026/README.md), de 10/12, fixa a fonte em [2d2 na revisão a2ad28e](https://github.com/Softdown-prog/2d2/tree/a2ad28e6acec3e905d36a331c7b7a47dde54464c). A recontagem da árvore confirmou 535 caminhos PNG e 521 conteúdos Git distintos. São 14 caminhos excedentes no acervo completo. A [auditoria das animações](07-animacoes.md) mede somente os arquivos referenciados pelos ciclos.

## Limites da busca

Foram pesquisadas as variantes Terranium, Terraniam, Terraniun e worldgame em nomes de repositórios, buscas de código, issues, commits e nomes de branches. Entre os 846 nomes de branches consultados nos 32 repositórios acessíveis, nenhum continha essas quatro grafias. A pesquisa por worldgame em mensagens de commit recuperou três alterações em 2d2 e o catálogo do A7. A indexação de código pode ser parcial, como mostra o documento de migração encontrado por leitura direta.

Na janela complementar de 03 a 15/09, as branches padrão devolveram 50 commits em City-horizon- e quatro em tools_python. Esse intervalo serve para localizar a transição. Um projeto local, renomeado, apagado ou guardado fora dessas contas pode não aparecer. O próximo vínculo decisivo seria um endereço de publicação, pacote web ou histórico de alterações que ligue explicitamente a versão de navegador ao nome usado em setembro.
