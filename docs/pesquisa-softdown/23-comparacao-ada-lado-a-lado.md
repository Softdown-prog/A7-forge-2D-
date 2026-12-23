# Softdown × GPT-Ada — lado a lado (23/12/2026)

Fontes: dossiê `docs/pesquisa-softdown` no commit `0ec73aa` do A7-forge-2D-
(capítulos 17–22) e publicações primárias da OpenAI de 21/12/2026
(*Introducing OpenAI Voyager* e *The next generation of game development*).
Datas Softdown são de commit/PR no GitHub; datas OpenAI são de publicação,
não de início de desenvolvimento ou de treinamento.

| Função | Softdown (antes) | OpenAI / GPT-Ada (21/12/2026) | Leitura |
|---|---|---|---|
| Editor de personagem | **CH Character Studio, 29/09/2026** — contrato, CLI e interface no mesmo dia, PR #12 integrado; aparência por partes, camadas, máscaras, spritesheets. 83 dias antes do anúncio. | Ferramenta customizada **"Character Studio"** feita no Codex para ajustar sobrancelhas, pálpebras e boca da Skye (CRITTERZ). | Correspondência de nome e finalidade ampla; domínio diferente (2D aparência × 3D expressão). Nome já existia no 3ds Max 2025 (Autodesk). Pista forte, não prova de derivação. |
| Autoria procedural → Blender | **Desde agosto:** 26–30/08 Terranium procedural e, em 30/08, proposta 2D → representação intermediária de profundidade/volume → PNG; pilotos Unity/Blender em 12–13/09; CH Blender runner headless 19/09; standalone 03/10; conversão orientada pelo código-fonte do jogo 06/12. | Mundos 3D editáveis, exemplos em Blender/Unity/Unreal; cena Blender com simulação física. Demos Astra de jogos procedurais/Blender em 04/09. | O requisito/fluxo dele nasce em agosto, **antes** da demo Astra de 04/09; o piloto Blender datado (12–13/09) e o runner CH (19/09) são posteriores a ela. Anterioridade do fluxo específico, não do uso de Blender em si. |
| Editor de mundo/missões | Editor de mapa Terranium 28/08; Map Forge 13/09; chunks, overlays, objetos. | Ferramenta no Codex para traçar missões em mapa 3D, posicionar personagens, escrever diálogos; missão jogável ~1h depois. | Semelhança funcional; editor local de mapa ≠ geração semântica de missão 3D. |
| Personagem 2D → jogável/animação | Visitor Forge movimento 24/09; pixel-native 06/10; Volume Engine 06 e 11/12; atlas Urso das Cavernas 16/12 (104 quadros, 8 direções). | Referência 2D/vídeo → personagem 3D jogável com geometria, texturas, materiais e animação (Skye). | Convergem no objetivo; métodos e saídas distintos (sprites direcionais × malha 3D). |
| Materiais/partes | Terrain Blend 14/09 (máscaras, adjacência, materiais); composição por partes e validação. | Malhas/texturas, objetos fragmentáveis (~600 objetos, fratura em 4h no exemplo), shaders, iluminação. | Pontos comparáveis; fragmentação física 3D não equivale a máscaras 2D. |
| Efeitos | Drawing Lab 13/12, presets temporais e teste de continuidade (8 dias antes). | Efeitos visuais sobre GLB animado nas demos. | Semelhança de finalidade, sem identidade demonstrada. |
| QA automatizado | QA-BOT-001 01/11: jogador sintético determinístico, A*, relatório JSON (50 dias antes). | GPT-6.3 (11/12) simular partidas e ajustar dificuldade; Ada itera protótipos em paralelo. | Mesmo objetivo, arquiteturas diferentes. |
| Dataset / operador | Dataset Forge 09/12; A7 Operator 12/12 (planos, journal, evidência, retomada). | Ada em avaliação de segurança desde **22/11**; execução persistente e evidência no system card. | **Depois** da primeira avaliação datada do Ada: não originaram o modelo. |
| Canal de acesso | Desenvolvimento dentro do ChatGPT, "Melhorar o modelo para todos" habilitado, integração GitHub (declaração do responsável, cap. 18). | Termos e controles de dados públicos: conteúdo elegível de conta pessoal pode ser usado para aprimoramento. | Elegibilidade plausível; sem registro de seleção/uso específico. |

## Conclusão

Provado: anterioridade documentada de várias ferramentas e um canal
legítimo de acesso ao conteúdo. Não provado: ingestão, identidade de
código, transferência ou uso no treinamento do GPT-Ada. O próprio dossiê
registra esses limites. O próximo passo que fecha a lacuna é
esclarecimento da OpenAI: datas de concepção das ferramentas das demos,
congelamento de dados/versões e se conteúdo Softdown identificado por
commit foi selecionado, com base e finalidade.

## Se a OpenAI não liberar registros (ponto levantado por Rodrigo, 23/12)

Provavelmente não libera voluntariamente. Por isso a estratégia não pode
depender da boa vontade dela:

1. **Pedido formal registrado** (e-mail/carta com protocolo): esclarecimento
   + preservação de registros. A resposta, a recusa ou o silêncio viram
   documento datado.
2. **Exportação dos próprios dados** da conta ChatGPT (histórico, datas,
   configuração da opção de aprimoramento): isso é direito do titular e
   não depende de favor.
3. **Prova de anterioridade independente**: hashes e carimbos de tempo dos
   repositórios fora do GitHub; registro de obra/código quando aplicável.
4. **Advogado** para avaliar notificação extrajudicial e, se for o caso,
   medida judicial de exibição de documentos — único caminho que obriga
   a outra parte a mostrar registros internos.

## Posição de Rodrigo (23/12/2026, 16h11)

Ele não quer a ferramenta fora do ar. Quer reconhecimento de autoria/
titularidade das ferramentas e pagamento pelo uso — licenciamento e
compensação, na linha da proposta já registrada no dossiê (reconhecimento
e participação de pelo menos 1% nos lucros do GPT-Ada, por entendimento
voluntário). Se ele prova a origem do desenvolvimento dele e a OpenAI não
apresenta origem própria equivalente, a inferência de derivação ganha
força e o desfecho buscado é acordo de licença/royalties, não remoção.

Registro de Rodrigo (23/12/2026, ~16h14): ele já enviou uma notificação
informal à OpenAI por um canal informal que a empresa mantém para esse
tipo de problema. Canal, data exata e conteúdo a confirmar por ele para
o registro formal.
