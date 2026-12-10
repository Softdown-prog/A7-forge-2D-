# V6.4 — refinamento geométrico limitado e auditável

O piloto público com Pillow 13 gerou 9/9 candidatos e nenhum
alerta V6.3 (run 48587053480); não há evidência para alterar
esses personagens. Este executor opcional mantém o original
quando passa. Não altera modelos nem atribui melhorias à rede.

A7_CHARACTER_REFINEMENT_JOB_V1: rig, rigSha256 (hash canônico),
appearance e outfit explícitos V5.1, maxTranslationPx (0..3),
maxRadiusGrowthPx (0..2), radiusRoles (até quatro IDs autorizados)
e maxTrials (0..24 tentativas adicionais). Congelar com
semantic_knowledge.digest(job). Sem alvo, pose frontal de repouso.

- Clipping de corpo/equipamento ou contato de borda: tentar
  translação inteira da raiz em oito direções, menor passo primeiro.
  Preserva todos os offsets locais, dimensões e equipamentos.
- Rejeição explícita de contato anatômico: testar aumento dos
  dois raios de uma única parte autorizada, até dois pixels.
  Preserva pivôs, comprimentos, ângulos, profundidade e materiais.
  Não descobre qual articulação falhou; o autor indica papéis.
- Outros motivos, erros de execução, oclusão e divergências de
  estilo não acionam correções. Nenhum gate é relaxado.

Cada tentativa renderiza novamente via V5.1/V0.6.2, exige contatos,
visibilidade e PNG válidos, silhueta 8-conexa e margem positiva.
Se a origem já tinha imagem válida tocando a borda, exige translação
RGBA exata sem perda de pixels. Guarda recibos e diagnósticos;
primeira tentativa válida selecionada, sem nota artística.
Não reescreve rig de inferência, pesos ou evidência original.

```sh
python -m visitor_forge_2d.dataset_character_refinement --job refinement-job.json --job-sha HASH_SEMANTICO --dataset-checkout /checkout/v062 --output refinement-out
```

Código 0 review_required, 3 blocked, 2 erro de contrato.
Testes sintéticos verificam política, não comprovam recuperação
real. Não executar automaticamente em produção ou promover arte.
Integração com resultados do piloto e pesos reais continua
dependente de evidências disponíveis. Próxima V6.5: homologação
integrada com evidência real e avaliação visual.

Continuação: [homologação V6.5](A7_CHARACTER_QUALIFICATION.md).
