# Autocorreção e aprendizado incremental — fase 6A

A correção compara uma composição 2D candidata com uma máscara-alvo explícita
(PNG L/1 ou alfa RGBA, mesma dimensão, até 256 px). Não interpreta pixels
opacos RGB como segmentação. A meta é IoU da silhueta binária (alfa >=128),
não qualidade estética, materiais, cor ou anatomia. Alvo vazio/cheio é rejeitado.

    python -m visitor_forge_2d.knowledge_correction pedido.json alvo.png --records biblioteca.json --output out/correction

Ou use --db para recuperar componentes revisados pelo PostgreSQL. A composição
original é avaliada primeiro. A busca testa deslocamentos de ~3% do canvas e
escala uniforme de 90%/110% em torno da caixa, uma passagem pelos slots,
até 25 renders totais (inclui baseline e eventual memória reutilizada).
Preserva paleta, ordem de camadas, âncora e revisões dos componentes.
Só retorna improved_candidate se IoU melhorar pelo menos .01 absoluto.
Caso contrário preserva a composição original. Resultado contém métricas,
hashes da solicitação, alvo e receita, fontes/revisões, orçamento consumido
e parâmetros candidatos. Nunca aprova/promove a imagem.

## Revisão e memória

Após conferir candidate.png e correction.json, o operador pode repetir a
execução com --review accept ou --review reject e --expected-result HASH
(resultSha256 do recibo, mesmos inputs, orçamento e memória).
O comando recalcula a correção e exige hash idêntico; não aceita um relatório
externo como comprovação. Um aceite gera registro reviewed de feedback; uma
rejeição gera observed. Ambos têm geometria null e escopo composition-feedback,
incompatíveis com componentes reutilizáveis. Sem --store-review, a saída
é apenas local. Para gravar, use --db --store-review com a role autorizada
(SELECT/INSERT, sem UPDATE/DDL). Mantém revisões imutáveis na tabela
visual_evidence existente. A identidade é o hash do pedido + alvo; não
há substituição de registros nem aprovação automática. O operador é
responsável pela autorização e revisão; a CLI não é sistema de autenticação.

O recibo pode fornecer feedback local (salve apenas o objeto feedback em
feedback.json e use --feedback feedback.json). No banco, use
--feedback-revision REVISAO_EXATA retornada por --store-review. A memória
só é aplicável ao mesmo pedido, alvo e revisões de componentes; o algoritmo
renderiza novamente e exige melhoria antes de reaproveitar. Não generaliza
automaticamente para personagens diferentes. O histórico de rejeições é
auditável, não é convertido em regras negativas automaticamente. Revogação
de feedback e escolha automática da revisão vigente são trabalho posterior;
o operador deve selecionar apenas revisão válida. Não armazena bytes de
imagens no banco, não cria tabela ou bucket. O alvo/candidato pode ser
guardado pelo serviço R2 existente em tarefa explícita; esta CLI não envia
arquivos ao R2. Não utiliza credenciais no CI. Não é preset remoto do runtime.

## Validação

    python -m pytest -q tools/visitor_forge_2d/tests/test_knowledge_correction.py

Fixtures sintéticas demonstram melhora, determinismo, preservação do original,
orçamento e reuso restrito de feedback. Ainda não há avaliação artística
com componentes reais revisados. A fase 4B de identificação de partes e
a biblioteca 5B continuam pré-requisitos do teste cego de generalização.
