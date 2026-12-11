# Reorganização do A7 — plano incremental

Baseline `72d9fab9b746425457bcf55b31cbf4ac8dac6d5a`. Na consulta inicial havia nove PRs abertos (#210–#218), vários em desenho e geração. Não rebasear, fechar ou mesclar esses PRs como parte desta etapa. Não mudar comportamento para conseguir organizar pastas.

| Fase | Entrega | Critério de saída |
|---|---|---|
| 01 | Inventário e navegação por domínio | Links válidos, nenhuma mudança de implementação |
| 02 | Separar treino/inferência do desenho no pacote | Mapa de imports, aliases e wheel smoke; manter CLI e imports públicos |
| 03 | Separar módulos de aprendizado do runtime operacional | Testes de runtime, Docker, checkpoints e fila; preservar paths/formatos externos |
| 04 | Organizar documentação canônica e histórico | Links internos e externos auditados; sem versões concorrentes de contratos |
| 05 | MCP e Dev Pool | Escopo A7 validado, revisar referências LHS e testes; manter compatibilidade |
| 06 | Receitas, catálogos, exemplos e projetos | Manifestos, fixtures e consumidores válidos; manter dados privados fora do Git |
| 07 | Testes, diagnóstico e CI | Seletores e caminhos atualizados; preservar gates e política CI vigente |
| 08 | Consolidação e homologação | Inventário atualizado, suíte integral, smoke de wheel/runtime e documentação final |

Proposta física (a confirmar após mapa de dependências): novos grupos de código `learning/` e/ou `inference/` dentro do pacote existente; nomes de módulos públicos intactos. O runtime pode ganhar grupos internos próprios, sem substituir o pacote de autoria. Documentação organizada por domínio, contratos com fonte única. MCP e Dev Pool já têm raízes distintas; não mover só para trocar nomes.

Em cada fase: criar branch sobre main atual, checar PRs concorrentes e referências, mover por responsabilidade sem refatorar comportamento no mesmo diff, atualizar mapa/índice, executar testes relevantes ou registrar explicitamente o bloqueio, abrir PR e não declarar homologação sem evidência. Para mudança de layout Python, checar `__path__`, package-data, wheel, imports relativos, execução `python -m`, scripts, CI e consumidores externos. Não alterar a política de CI manual sem autorização.

Status: fase 01 no PR #219; fase 02 separa 15 módulos (8 em learning, 7 em inference) com blobs idênticos. Fase 03 separa 8 módulos do runtime em neural_core, com blobs idênticos e allowlist Docker atualizada. A fila, o worker, os volumes e os serviços permanecem no mesmo runtime. As fases 02 e 03 dependem das anteriores e requerem validação integral de layout, wheel, runtime e Docker antes de promoção. Fase 04: catálogo técnico em oito áreas, 113 documentos classificados, 11 movidos fisicamente com encaminhamento nos caminhos anteriores. Demais documentos permanecem onde estão até auditoria de consumidores. Fases 01–04 integradas na main (#219–222); fase 05 publicada em f40ec3b (MCP e Dev Pool). Fase 06: catálogo de 332 caminhos, fronteiras de uso, índices por responsabilidade e verificador de cobertura; não houve realocação de dados com consumidores de caminhos. Validação de execução pendente; ver fases 07–08 abaixo. Não alterar checkpoints.

Fase 07: matriz de validação por responsabilidade, READMEs completos, extra neural nas suítes completas GitHub e na imagem candidata VPS, remoção do pin Pillow conflitante no workflow paralelo, testes de seleção conservadora e validação explícita do catálogo. Gatilhos e infraestrutura ativa preservados. Execução e homologação integral pendentes.

Fase 08: [consolidação estrutural e evidências](FINAL_REVIEW.md). Inventário físico atualizado; mapas de módulos e documentos concorrentes conciliados; 23 módulos deslocados preservados por hash; 332 caminhos de dados conferidos; cinco testes isolados aprovados. Suítes integrais, wheel, browser, Docker e candidato VPS pendentes. Organização estrutural concluída, homologação não concluída. Gatilhos manuais mantidos.
