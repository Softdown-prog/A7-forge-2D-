# Encerramento estrutural da reorganização A7 — fase 08

Revisão auditada: `ca6e17fb73ebc64ecec1098250eb687076beec4a` (11/12/2026). As sete fases anteriores estão integradas na main; nenhum PR aberto no início da auditoria. Esta fase consolida navegação e corrige índices. **Organização estrutural concluída; homologação integral pendente.**

## Evidências

| Verificação | Resultado |
|---|---|
| Árvore Git auditada | 1071 arquivos, 126 subdiretórios, não truncada |
| Módulos movidos em learning/inference/neural_core | 23/23 blobs idênticos à baseline 72d9fab; nenhum nome repetido nas nove raízes físicas de módulos |
| Catálogo de assets | 332/332 caminhos rastreados, sem duplicidade, ausência ou sobra |
| Links relativos dos 12 documentos de entrada consultados | 1435 destinos conferidos; nenhum caminho ausente (não inclui âncoras, links externos ou todos os Markdown) |
| MCP scope-policy | 3/3 testes Node v22.16.0, exit 0 |
| Catálogo test_inventory | 2/2 testes unittest Python 3.13.5, exit 0 |
| CI na revisão auditada | consulta Actions por head_sha retornou zero execuções |

Os cinco testes foram executados em cópias isoladas dos quatro arquivos, não no checkout completo. SHA de blob conferido antes de executar:
- scope-policy.mjs: 67134eddcfa50c12d09fe0a64bf8322644ba4225
- scope-policy.test.mjs: 0edc6096ada72c749eb1007dcbe9b5d2cf0cf146
- check_inventory.py: d5bc85cd4e2c2d7e4620603de5b20c8ba93121a0
- test_inventory.py: 3708a90c02ce6a0101c50b30fa8cd10976fa6147

## Duplicatas e caminhos

Dois grupos de blobs idênticos, seis caminhos: wizard_v02.clips.json e wizard_v03.clips.json; reference.layout.json dos quatro estudos wizard_fire_area, wizard_fire_reference, wizard_gold e wizard_green. Mantidos como arquivos de revisão/identidade distintos; igualdade dos bytes não autoriza apagar caminhos consumidos. O Git já compartilha o blob idêntico. Sem movimentação de assets, alteração de contratos, pesos, serviços ou receitas.

O [inventário](../FILE_INDEX.md) é agora exclusivamente físico (um link por arquivo), regenerado sobre a árvore auditada mais este relatório. Os atalhos temáticos continuam no [índice por ferramenta](../INDEX.md) e [catálogo técnico](../../tools/visitor_forge_2d/docs/README.md). Âncoras antigas de seções temáticas do inventário foram consolidadas; consumidores externos dessas âncoras não foram auditados. Os caminhos de arquivo e links para o inventário permanecem.

## Pendências de homologação (não aprovadas)

- Suíte integral Forge e seletor, wheel instalado fora do checkout, compatibilidade LHS.
- Playwright e browser; runtime unittest, build e smoke Docker.
- Smoke MCP completo no checkout real e Dev Pool; validação dos catálogos de referência com fontes externas, quando autorizada.
- Candidato de CI VPS com extra neural, sem atualizar imagem ativa por esta tarefa.
- Auditoria integral de âncoras, exemplos de terminal e consumidores externos.
- Restaurar gatilhos automáticos somente conforme a [política temporária](../A7_CI_MANUAL_TEMPORARY.md) e decisão do mantenedor, antes de homologação/publicação.

Bloqueios da sessão: git ls-remote falhou por DNS (Could not resolve host: github.com); Docker não disponível; o conector GitHub não expõe disparo de workflow_dispatch. Não simular CI nem reexecutar revisão antiga como se validasse a atual. Nenhum deploy, treinamento, acesso ao acervo privado ou promoção artística.

Para homologação usar a [matriz de validação](../../tools/visitor_forge_2d/ci/VALIDATION.md), registrar SHA exato, resultados, contagens e logs. A organização não significa que todo modelo ou geração 2D está pronto para produção.

## Homologação incremental do runtime — 11/12/2026

Revisão de código testada: `be66db85d685a51ed6b7815332abb5798010cfb9`. A suíte manual original executava unittest antes de instalar o Forge, mas dois testes de recuperação orgânica importam `visitor_forge_2d.organic_training_campaign`. O workflow agora constrói a imagem candidata primeiro, executa toda a suíte unittest nela (sem rede, raiz somente leitura, /tmp efêmero e testes montados somente para leitura) e usa a mesma imagem no smoke existente. Sem alteração de gatilho manual, permissões, compose de produção ou pesos.

Verificação local adicional: cinco testes de diagnóstico escritos para esta sessão, sobre cópias exatas verificadas por SHA de blob de `a7_runtime/__init__.py` (5312e27a4bbf66263c627ac7b903e9dd8f335284) e `neural_core/neural_engine.py` (236ea10c0c0536fceab43659d42f2f46eec50429). Python 3.13.5, NumPy 2.3.5 (diferentes dos pins da imagem). Com oito vetores sintéticos de 36 dimensões, foram aprovados: resolução do import público, probe real NumPy em subprocesso, paridade de backends em dez passos, serialização JSON dos pesos e retomada de dois mais dois passos equivalente a quatro diretos, rejeição de NaN. MSE do lote sintético 0.247543951698 → 0.246442251869; diferença máxima entre pesos 8.67e-19. Exit 0, 5/5. Isso não valida o banco de checkpoints, a campanha real ou generalização visual.

Docker, Podman e gh indisponíveis nesta sessão; git ls-remote falhou por DNS. Nenhum workflow manual registrado para o SHA auditado. A execução da nova revisão continua necessária: [A7 runtime validation](https://github.com/Softdown-prog/A7-forge-2D-/actions/workflows/a7-runtime-validation.yml). Nenhuma publicação de imagem ou atualização de serviços; integração com Painel/MCP e checkpoints reais ainda pendentes.
