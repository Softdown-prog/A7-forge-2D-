# A7 Operator V1 — execução de planos gráficos

Primeira etapa incremental de integração, exclusivamente no Asset Forge.
O operador **não é ainda uma política aprendida**: recebe plano explícito
com parâmetros, não interpreta texto livre. Preserva Neural Core, modelos,
treinadores, pesos e planejador semântico existente. O Dataset Forge não é
alterado. A implementação consome a API Flask v1 já presente na revisão
`52b0f3974c47e408974298bfb69b6f5978c92b28`; capacidades são verificadas
em tempo de execução, sem exigir um checkout ou duplicar o renderer.

## Fluxo

1. Validar plano e congelar SHA-256; exigir o hash na execução.
2. Consultar capabilities; rejeitar incompatibilidade e famílias ausentes.
3. Chamar geometry-operation com kernel foundation por camada.
4. Montar composição editável com os programas retornados, preservando ordem.
5. Chamar foundation-composition-preview e verificar recibos, hashes e PNG RGBA.
6. Exportar plan.json, recipe.json, receipt.json e candidate.png apenas após sucesso.

O servidor é responsável pela validação geométrica e rasterização. O operador
não substitui uma operação rejeitada, não consulta alvos, não usa datasets
de teste, não treina, não agenda jobs e não promove assets. Hashes verificam
integridade, não autoria do servidor ou equivalência matemática da saída.
O recibo registra endpoints e hashes de entradas/saídas, não é ainda corpus
de trajetórias completo; falhas não exportam candidato nem recibo persistente.
O piloto tem 1–16 camadas, canvas 32–256 px, sem transformação/region e
sem materiais procedurais aprendidos, por escopo explícito, não por limite
fundamental do motor. Não alterar parâmetros do plano para obter aprovação.

## Exemplo de plano explícito

```json
{
  "schema": "A7_DATASET_OPERATOR_PLAN_V1",
  "intent": "estudo de medalhão",
  "size": 96,
  "supersample": 4,
  "layers": [
    {
      "id": "metal",
      "family": "circle",
      "parameters": {"center": [0.5, 0.5], "radius": 0.32},
      "style": {"fill": [160, 116, 45, 255], "stroke": null, "stroke_width": 0},
      "offset": [0, 0], "opacity": 1, "visible": true
    },
    {
      "id": "gem",
      "family": "ellipse",
      "parameters": {"center": [0.5, 0.5], "radii": [0.14, 0.21], "angle": 0},
      "style": {"fill": [38, 144, 178, 255], "stroke": null, "stroke_width": 0},
      "offset": [0, 0], "opacity": 1, "visible": true
    }
  ]
}
```

Salve como plan.json fora do repositório. Com Forge instalado e um painel
Dataset já autorizado em execução:

```sh
SHA=$(python -m visitor_forge_2d.dataset_operator check --plan plan.json)
# A7_PANEL_TOKEN deve estar no ambiente protegido, não na linha de comando.
python -m visitor_forge_2d.dataset_operator execute --plan plan.json \
  --plan-sha "$SHA" --origin http://127.0.0.1:8765 --output candidate-out
python -m unittest discover -s tools/visitor_forge_2d/tests -p test_dataset_operator.py -v
```

Origem explícita: HTTP apenas loopback, HTTPS remoto; sem redirects, proxy,
endpoints arbitrários, retries ou alteração de configuração. Timeout por
requisição 20 s, máximo 4 MiB JSON por resposta. Saída exclusiva;
interrupções de escrita exigem novo diretório, sem retomar automaticamente.
Não usar uma API remota sem autorização. Nenhum token é persistido no recibo.

## Próximos incrementos

- Homologar com painel real e comparar receita/PNG com chamada direta.
- Reutilizar o planejador atual onde o contrato for compatível, sem
  converter atributos de relevo em geometria arbitrária.
- Registrar estados intermediários, falhas e correções em contrato separado.
- Adicionar seleção aprendida de ferramentas e avaliação independente
  contra planos determinísticos, antes de treinar ou promover.
- Integrar modelos existentes via adaptadores com identidade de checkpoint.

Testes usam transporte e PNG sintéticos, não pesos reais. Não declaram
qualidade artística, integração real nem homologação VPS.
