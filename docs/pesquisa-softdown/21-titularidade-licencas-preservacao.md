# 21 — Matriz de titularidade, licenças e preservação de evidências

**Softdown · 23/12/2026** · roteiro técnico de documentação para revisão independente. Complementa [17 — cronologia](17-comparacao-openai-2026.md), [18 — contexto de acesso e proposta](18-acesso-dados-treinamento-reconhecimento.md) e [19 — auditoria por módulo](19-auditoria-modular-gpt-ada.md).

**Objetivo:** separar evidências de autoria e desenvolvimento, disponibilidade, condições de uso, cadeia de custódia, alegações e proposta de entendimento. Este registro não é um parecer jurídico, denúncia formal, perícia de treinamento ou determinação de direitos sobre um produto externo.

## 1. Conferência de licenças e visibilidade

Em 23/12/2026, o conector autorizado do GitHub retornou visibilidade pública e branch padrão main para **dez repositórios**. Para cada um, foram solicitados na raiz os nomes `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `COPYING`, tanto numa revisão histórica já citada no caderno quanto na main atual: **80 solicitações; 80 respostas 404** nesses caminhos. Foram consultados os README de ambas as revisões quando recuperáveis. A ausência nesses caminhos não prova ausência de toda licença, autorização contratual, licença de dependência, aviso em subdiretório ou licença anterior/posterior. A visibilidade pública atual também não atesta quando ela começou.

| Repositório | Visibilidade em 23/12 | Revisão histórica consultada | Arquivos-raiz de licença pesquisados | Informação adicional |
|---|---|---|---|---|
| [2d2](https://github.com/Softdown-prog/2d2) | public | [098ab91](https://github.com/Softdown-prog/2d2/tree/098ab91a53ee551137ce9e7dedca5463ff93fcb7) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/2d2/blob/098ab91a53ee551137ce9e7dedca5463ff93fcb7/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |
| [City-horizon-](https://github.com/Softdown-prog/City-horizon-) | public | [bf30058](https://github.com/Softdown-prog/City-horizon-/tree/bf30058b0c807174d24910b812f263930cb8f2f3) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/City-horizon-/blob/bf30058b0c807174d24910b812f263930cb8f2f3/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |
| [tools_python](https://github.com/Softdown-prog/tools_python) | public | [01604c5](https://github.com/Softdown-prog/tools_python/tree/01604c5da353ec6606271a5e60e0046fd6ac268b) | 404 nos quatro nomes pesquisados, em ambas as revisões | README raiz não recuperado nesta revisão. README raiz não recuperado. |
| [Ch_blender](https://github.com/Softdown-prog/Ch_blender) | public | [76172a8](https://github.com/Softdown-prog/Ch_blender/tree/76172a8c6afb9c39fc21e9961a5f9763e188507f) | 404 nos quatro nomes pesquisados, em ambas as revisões | README raiz não recuperado nesta revisão. Política de 23/12 registrada no README atual. |
| [A7-forge-2D-](https://github.com/Softdown-prog/A7-forge-2D-) | public | [ecd77b1](https://github.com/Softdown-prog/A7-forge-2D-/tree/ecd77b12945c9490695c13a7b3c915a3c44f5836) | 404 nos quatro nomes pesquisados, em ambas as revisões | README raiz não recuperado nesta revisão. Política de 23/12 registrada no README atual. |
| [A7-dataset-](https://github.com/Softdown-prog/A7-dataset-) | public | [5044e88](https://github.com/Softdown-prog/A7-dataset-/tree/5044e8827dbe9de52a8a2e87367fb5bb2357cb64) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/A7-dataset-/blob/5044e8827dbe9de52a8a2e87367fb5bb2357cb64/README.md). README histórico declara ausência de licença de redistribuição no piloto. Política de 23/12 registrada no README atual. |
| [Terrania](https://github.com/Softdown-prog/Terrania) | public | [7aedc09](https://github.com/Softdown-prog/Terrania/tree/7aedc099cb1debadb0d730bf8b1c0998bfa80924) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/Terrania/blob/7aedc099cb1debadb0d730bf8b1c0998bfa80924/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |
| [SoftVideo-Engine](https://github.com/Softdown-prog/SoftVideo-Engine) | public | [e4dcf50](https://github.com/Softdown-prog/SoftVideo-Engine/tree/e4dcf500071253dc960114e36b156e33152f355b) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/SoftVideo-Engine/blob/e4dcf500071253dc960114e36b156e33152f355b/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |
| [Lan-House-Simulator](https://github.com/Softdown-prog/Lan-House-Simulator) | public | [0612907](https://github.com/Softdown-prog/Lan-House-Simulator/tree/06129074dfeac10b560b5714438fc3f793212f4d) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |
| [Data_libray](https://github.com/Softdown-prog/Data_libray) | public | [98ca698](https://github.com/Softdown-prog/Data_libray/tree/98ca6986b79fa81f6a1595fb8a6d4950c757fe86) | 404 nos quatro nomes pesquisados, em ambas as revisões | [README histórico](https://github.com/Softdown-prog/Data_libray/blob/98ca6986b79fa81f6a1595fb8a6d4950c757fe86/README.md). README histórico recuperado, sem declaração de licença geral localizada. README atual sem declaração geral encontrada. |

A prova positiva mais concreta nesta amostragem é a declaração do [README original do Dataset Forge](https://github.com/Softdown-prog/A7-dataset-/blob/5044e8827dbe9de52a8a2e87367fb5bb2357cb64/README.md) sobre ausência de licença de redistribuição no piloto. Ela não determina automaticamente condições de todos os arquivos, dados, períodos ou usos de terceiros.

### Políticas de atribuição de 23/12

Foram recuperadas as políticas seguintes, com commits datados de **23/12 após o anúncio público do GPT-Ada de 21/12**:

| Projeto | Revisão da inclusão da política | Timestamp UTC | Documento fixado |
|---|---|---|---|
| CH Blender | [0c80d63](https://github.com/Softdown-prog/Ch_blender/commit/0c80d63059896463f3c5f62969023969cc5a8bc6) | 23/12 11:30:25Z | [Política](https://github.com/Softdown-prog/Ch_blender/blob/0c80d63059896463f3c5f62969023969cc5a8bc6/docs/ATTRIBUTION_AND_COMMERCIAL_USE.md) |
| Asset Forge | [dd977b8](https://github.com/Softdown-prog/A7-forge-2D-/commit/dd977b8826ce27a3d39d44c42db473eb8433646a) | 23/12 11:30:25Z | [Política](https://github.com/Softdown-prog/A7-forge-2D-/blob/dd977b8826ce27a3d39d44c42db473eb8433646a/docs/ATTRIBUTION_AND_COMMERCIAL_USE.md) |
| Dataset Forge | [a3bae2a](https://github.com/Softdown-prog/A7-dataset-/commit/a3bae2a0e5924c982a28fc2f8f325c79a91e9777) | 23/12 11:30:23Z | [Política](https://github.com/Softdown-prog/A7-dataset-/blob/a3bae2a0e5924c982a28fc2f8f325c79a91e9777/docs/ATTRIBUTION_AND_COMMERCIAL_USE.md) |

As políticas registram a posição atual da Softdown sobre autorização, crédito e negociação comercial. Não são evidência de condições impostas ao usuário de terceiros antes de sua publicação e não mudam licenças válidas já concedidas. Este levantamento não altera licenças nem instruções de uso.

A documentação [Licensing a repository (GitHub)](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) distingue visibilidade pública, direitos de visualização/fork e permissões concedidas por licença. Conferir os [Termos do GitHub](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) vigentes **na data pertinente**, não somente a versão hoje publicada.

### Origem, contribuições e dependências

- O [escopo da migração CH Blender](https://github.com/Softdown-prog/Ch_blender/blob/76172a8c6afb9c39fc21e9961a5f9763e188507f/MIGRATION_SCOPE.md) documenta expressamente a origem City Horizon e os componentes incluídos/excluídos; o [PR #1](https://github.com/Softdown-prog/Ch_blender/pull/1) corrobora a integração.
- A [definição de pacote Visitor Forge](https://github.com/Softdown-prog/A7-forge-2D-/blob/ecd77b12945c9490695c13a7b3c915a3c44f5836/tools/visitor_forge_2d/pyproject.toml) declara Pillow como dependência. [Terrania](https://github.com/Softdown-prog/Terrania/blob/7aedc099cb1debadb0d730bf8b1c0998bfa80924/package.json) e [Lan House Simulator](https://github.com/Softdown-prog/Lan-House-Simulator/blob/06129074dfeac10b560b5714438fc3f793212f4d/package.json) indicam pacotes de desenvolvimento; o atributo npm private não é prova de visibilidade privada no GitHub.
- Preservar, por componente, autor humano, decisões próprias, contribuições de terceiros, participação de assistentes, origem de referências/assets, dependências e suas licenças. Registrar documentação/contratos quando disponíveis. Não confundir autoria de um pipeline original com titularidade sobre Blender, Pillow, motores de jogo ou assets de terceiros.
- A [Lei brasileira 9.609/1998, artigos 2 e 3](https://www.planalto.gov.br/ccivil_03/leis/l9609.htm) dispõe sobre proteção e registro de software; a proteção legal não depende do registro. A aplicação ao caso específico e à legislação estrangeira deve ser avaliada por profissional habilitado.

## 2. Índice de evidências prioritárias

Cada registro deve identificar a fonte, data de criação atribuída pelo Git, data de integração pelo GitHub quando disponível, revisão integral, artefato, método de obtenção, local de guarda privada e limite de interpretação.

| ID | Evidência | Data / identificador | Para que serve |
|---|---|---|---|
| E-01 | [Editor SDL3 Terranium](https://github.com/Softdown-prog/2d2/commit/098ab91a53ee551137ce9e7dedca5463ff93fcb7) | 28/08 | Marco original de autoria de mapas. |
| E-02 | [CH Blender no City Horizon](https://github.com/Softdown-prog/City-horizon-/commit/d1c3c8aec37ba4cef3e55ed8fa759a40430e4997) | 19/09 | Runner e contrato de autoria pré-renderizada. |
| E-03 | [CH Character Studio PR #12 e commits](https://github.com/Softdown-prog/City-horizon-/pull/12/commits) | 29/09 BRT | Contrato, CLI e interface; referência externa de 21/12 com denominação correlata. |
| E-04 | [CH Blender PR #1](https://github.com/Softdown-prog/Ch_blender/pull/1) | 03/10 | Migração standalone e escopo declarado. |
| E-05 | [Bot QA Terrania](https://github.com/Softdown-prog/Terrania/commit/30fd4278ff45f763b75448849eb5706121c893a6), [PR executor isolado](https://github.com/Softdown-prog/Terrania/pull/169) | 01/11 e 07/12 | Testes sintéticos e evolução verificável do executor. |
| E-06 | [Fonte, receita e atlas do Urso das Cavernas](demonstracoes-visuais.md#3-asset-composto--urso-das-cavernas), [deploy histórico](https://github.com/Softdown-prog/Terrania/actions/runs/49956768251) | 16/12 BRT, d636463 | Exemplo de receita até publicação efetiva no jogo. |
| E-07 | [OpenAI Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra) | 04/09 | Marco externo anterior a parte da cronologia. |
| E-08 | [GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/) | 11/12 | Fonte publicada sobre vídeo e modo persistente. |
| E-09 | [OpenAI Voyager](https://openai.com/index/voyager/), [The next generation of game development](https://openai.com/index/next-generation-game-development/) | 21/12 | Anúncios oficiais; arquivar página, demonstrações, seção Character Studio e créditos tal como aparecem, sem editar capturas. |
| E-10 | [Capítulo 17](17-comparacao-openai-2026.md) · [Capítulo 19](19-auditoria-modular-gpt-ada.md) | 114 revisões e auditoria modular de 538 caminhos | Índices de fontes primárias com links, timestamps, comparações e lacunas. Não somar os 77 commits do capítulo 19 ao 114 sem deduplicar. |
| E-11 | [Capítulo 18](18-acesso-dados-treinamento-reconhecimento.md) | 23/12 | Declaração do responsável, regras públicas de tratamento de dados e proposta de entendimento voluntário. |
| E-12 | Exportação privada da conta ChatGPT, registros de configuração e permissões de aplicativos | **Pendente de obtenção/checagem** | Correlacionar prompts e arquivos realmente compartilhados; nunca publicar conversas privadas no Git. |
| E-13 | Recibos e demonstrativo de investimento próprio | **Pendente de obtenção/checagem** | Demonstrar custos documentados, não presumir receita ou dano. |

As evidências E-01 a E-11 são referências já recuperadas; as duas últimas são pendências, não registros coletados. Não anexar documentos privados neste repositório.

## 3. Preservação fora do GitHub

Procedimento sugerido para o computador ou armazenamento privado do titular, sem alterar o histórico original:

1. Fazer cópia dos dez repositórios com `git clone --mirror`, verificar com `git fsck --full` e registrar `git show-ref`. Se houver LFS, fazer `git lfs fetch --all`; não presumir que um clone inclui LFS, releases, artefatos, wiki, PRs e logs externos. Ver [guia oficial de backup](https://docs.github.com/en/repositories/archiving-a-github-repository/backing-up-a-repository).
2. Compactar o espelho, calcular SHA-256 do arquivo final e guardar manifesto separado, com data UTC/BRT, fonte, revisão, tamanho e ferramenta de coleta. Não recompactar antes da conferência de hash. Manter cópias em dois meios controlados pelo titular. O hash produzido agora verifica integridade da cópia atual; não retrodata sua existência.
3. Preservar os PRs, eventuais recibos de CI e artefatos relevantes como arquivos separados, com URL, ID e SHA. Priorizar logs sujeitos a retenção. Verificar se o titular possui acesso ao [audit log da organização](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization), exportar eventos de criação, mudança de visibilidade e autorizações GitHub Apps quando disponíveis; não presumir que log de acesso público individual existe ou está retido.
4. Solicitar [exportação de dados do ChatGPT](https://help.openai.com/en/articles/7260999-exporting-your-chatgpt-history-and-data) pelo titular da conta. Guardar ZIP original e hash sem editar; criar cópia de trabalho para selecionar conversas técnicas do período, datas, prompts e arquivos relevantes. Separar credenciais, dados pessoais e conversas não relacionadas. A exportação não promete registros internos de treinamento.
5. Guardar as páginas de anúncio oficiais como arquivos datados, incluindo imagens/legendas/créditos publicamente disponíveis e URL. Registrar data da captura separada da data publicada. Não usar uma captura atual como prova de conteúdo de versão anterior não recuperada.

**Estado da etapa:** este capítulo contém os links e o inventário. Nenhum espelho integral, exportação de conta, log privado, registro no INPI ou cópia em cartório foi realizado nesta passagem. Antes de compartilhar, o advogado pode orientar o meio de preservação e eventual [registro de software no INPI](https://www.gov.br/inpi/pt-br/servicos/programas-de-computador/guia-basico), que usa resumo criptográfico e documentação sob guarda do titular; não iniciar pagamento ou registro sem autorização.

### Modelo de manifesto de custódia (privado)

| Identificador | Data/hora UTC | Fonte/revisão | Arquivo | SHA-256 | Tamanho bytes | Responsável pela coleta | Observação/limitação |
|---|---|---|---|---|---:|---|---|
| Exemplo a preencher | — | — | — | — | — | — | — |

## 4. Investimento e proposta: demonstrativo privado

Preencher somente quando houver comprovantes do titular. Separar faturamento de gastos; horas de trabalho estimadas de horas registradas; licenças, serviços e infraestrutura de custos atribuíveis ao projeto; não atribuir lucros ou danos de terceiros sem elementos financeiros. Nenhuma cifra privada deve entrar em commit público.

| Data/período | Categoria | Projeto | Valor e moeda | Recibo/documento | Natureza (comprovado / estimativa) |
|---|---|---|---|---|---|
| A preencher | Infraestrutura, serviços, ferramentas, domínio, desenvolvimento | — | — | — | — |

A proposta de reconhecimento e participação mínima apresentada pelo responsável está preservada no [capítulo 18](18-acesso-dados-treinamento-reconhecimento.md). Para uma negociação, definir por escrito a base de cálculo do lucro atribuível à ferramenta, período, eventual auditoria/relatórios, licenciamento, atribuição e cláusulas acordadas. Não há acordo firmado documentado.

## 5. Questões para análise e eventual pedido de esclarecimento

- Que componentes originais podem ser individualizados por arquivos, contratos, receitas, referências e evolução técnica? Quais condições de utilização vigoravam nas datas examinadas?
- Que elementos estabelecem disponibilização ou acesso específico, distinguindo acesso autorizado para assistência, elegibilidade de dados, seleção/modelo de destino e eventual incorporação em implementação?
- Quais recursos são tecnicamente comparáveis e quais são distintos? O que seria necessário para investigar correspondência de implementação, sem exigir que o titular obtenha sozinho código proprietário externo?
- Quais documentos adicionais o titular pode solicitar formalmente para preservar registros pertinentes e obter esclarecimento sobre uso de contribuições e atribuição?
- Quais seriam as bases, condições e alternativas para um entendimento voluntário, inclusive a proposta registrada no capítulo 18?

Nenhuma comunicação externa foi enviada por esta etapa. O objetivo é permitir que o responsável e seu advogado decidam o que apresentar, com as evidências e limitações transparentes, sem divulgar os dados privados ou alterar o histórico original.
