# V6.3 — diagnóstico visual sem alvo

Avalia resultados congelados do lote V6.2. Revalida hashes de job,
relatório, recibos, predições e PNGs com a auditoria V6.1.
Não usa referência-alvo nem reexecuta modelos. Preserva rejeições
e erros no denominador. Mede cobertura de silhueta, bbox/margem,
componentes 8-conexos, fração do maior componente, diversidade RGB
opaca, concentração de cor, intervalo P90-P10 de luminância e
IoU de silhueta com seu próprio espelho (diagnóstico, não qualidade).
Não confundir este IoU com IoU de validação contra alvo.

Avalia conformidade de materiais previstos e classe de equipamento
com estilos oficiais do Dataset Forge V0.7.0: traveler tecido/sem
item, guard metal/buckler, mage tecido/staff. Não equivale a
reconhecimento visual, pois usa a receita prevista. Reporta cópias
RGBA exatas entre condições diferentes; sem penalizar simetria ou
variações legítimas automaticamente. Sinaliza clipping na borda,
componentes separados, cor única e divergências de estilo. Não
atribui nota estética, não aprova nem modifica imagem.

```sh
python -m visitor_forge_2d.dataset_character_visual_review --pilot-dir pilot-out --pilot-sha HASH_DO_RESULTADO --output visual-review.json
```

O smoke público executa o diagnóstico após treinamento e geração.
Pillow 13.0.0 é o pin compartilhado com Dataset Forge, com NumPy
2.2.6 do extra neural. O smoke e a paridade instalam os requisitos
upstream juntos e executam pip check. A alteração do pin também
se aplica às próximas builds do runtime e do worker de CI; não
reconstrói nem implanta containers ativos na VPS. Os pesos continuam fora dos
artefatos. A avaliação de qualidade com pesos da VPS e alvos
independentes segue pendente. Não usar o piloto de primitivas
como prova de anatomia. Próxima etapa: refinamento geométrico
orientado por diagnósticos, sem relaxar gates.

Continuação: [refinamento V6.4](A7_CHARACTER_REFINEMENT.md).
