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
