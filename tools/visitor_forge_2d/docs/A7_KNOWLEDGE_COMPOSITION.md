# Composição procedural guiada por conhecimento — fase 5A

Este módulo acrescenta uma capacidade genérica de composição 2D ao
renderizador de formas preservado (core/shape_recipe). Não recupera todos
os recursos do antigo motor, não usa malhas volumétricas ou Blender e não
promove arte. Usa formas editáveis, com posição, escala e paleta explícitas.

## Contratos

Uma entrada A7_VISUAL_KNOWLEDGE_V1 reutilizável deve ser revisada pelo
operador, ter reviewStatus=reviewed e evidence.reviewScope="reusable-2d-component".
O campo geometry usa este contrato:

    {
      "contract": "A7_REUSABLE_COMPONENT_2D_V1",
      "role": "lid",
      "canvas": [20, 10],
      "layers": [
        {
          "name": "surface",
          "paletteSlot": "wood",
          "shapes": [
            {"type": "polygon", "points": [[1,9],[10,1],[19,9]]}
          ]
        }
      ]
    }

Exemplo ilustrativo, não é uma aprovação de produção nem extração de um
asset real. O registro deve ter o hash da fonte, rótulo e tags explícitos.
São aceitos ellipse, rounded_rect, polygon, line, quadratic, paint/erase,
com coordenadas locais, larguras e raios limitados. Não importar uma
silhueta inteira como se fosse uma parte. O contrato A7_MASK_PATHS_V1,
os relatórios observados e os embeddings da fase 4 não são componentes
revisados. A aprovação é responsabilidade do operador autorizado, não
uma inferência do algoritmo.

Solicitação:

    {
      "contract": "A7_COMPOSITION_REQUEST_V1",
      "id": "new_chest",
      "projectId": "terrania",
      "canvas": [96,96],
      "anchor": [48,90],
      "palette": {"wood":{"top":"#cba174","bottom":"#795334"}},
      "slots": [
        {"id":"lid","role":"lid","query":"wood lid",
         "category":"objects","box":[16,18,80,50]}
      ]
    }

Slots são ordenados de trás para frente. O usuário fornece caixas,
paleta, papel e consulta; não é um parser de linguagem natural livre.
O plano procura registros revisados via search_local/search_db e exige
projeto, categoria, role e escopo compatíveis. Recalcula hash da revisão
e pontuação lexical. A similaridade mínima .15 e margem .04 são políticas
iniciais, não probabilidades calibradas. Empate próximo bloqueia o slot.
Para fixar uma escolha, acrescente knowledgeId e revision (SHA256 exata)
ao slot. Não gera parte faltante, não troca modelo por receita hardcoded.
O plano local aceita uma lista de registros; a consulta DB usa o índice
lexical existente e limita cada busca não fixada a 100 resultados. Não
afirma recuperar todos os componentes possíveis desse índice.

Componentes são redimensionados uniformemente e centralizados na caixa,
preservando proporções; camada recebe cores da paleta solicitada. Não
adivinha cor/material real ou orientação não observada. Limites: canvas
512, 24 slots, 48 camadas e 512 primitivas na receita final.
Nenhum render é produzido quando existe slot bloqueado.

## Execução

    python -m visitor_forge_2d.knowledge_composition plan pedido.json --records biblioteca.json
    python -m visitor_forge_2d.knowledge_composition plan pedido.json --db
    python -m visitor_forge_2d.knowledge_composition render pedido.json --db --output out/chest_candidate

A biblioteca local é um array de registros A7_VISUAL_KNOWLEDGE_V1 completos.
Não há credenciais ou rede no modo local. --db utiliza A7_KNOWLEDGE_DSN e
somente SELECT; prefira a credencial restrita de leitura, nunca a de migração.
O comando não escreve no R2 nem PostgreSQL. O diretório de saída deve ser
novo; recebe candidate.png RGBA, recipe.json editável, plan.json e
receipt.json com fontes, revisões, transformações e hash da solicitação.
Sem promoção ou substituição de originais. O runtime permanente ainda
não expõe esse comando como preset remoto; a homologação e autorização
de um preset são trabalho separado.

## Acervo e avaliação

O acervo importado atualmente contém evidências observadas e silhuetas
candidatas, não uma biblioteca de componentes aprovados. O teste real
com o catálogo legado deve bloquear (sem inventar conhecimento). Testes
sintéticos, marcados fixtureOnly, exercitam composição de tampa/corpo
sem aprovação de produção, PNG RGBA, repetibilidade, integridade, isolamento
entre projetos, empate, ausência de revisão e recuperação pelo índice.

    python -m pytest -q tools/visitor_forge_2d/tests/test_knowledge_composition.py

Próxima ampliação: rotular e revisar partes reais (fase 4B), publicar os
componentes com proveniência, medir generalização em família desconhecida,
e então ampliar planejamento de layout e correção visual. Nesta versão
não há garantia de desenho completo a partir de descrição nem seleção
automática de anatomia, quatro direções ou animação.

A fase 6A adiciona [autocorreção por máscara-alvo e feedback revisado](A7_KNOWLEDGE_CORRECTION.md) sem alterar o contrato de componentes.

O piloto 4B de [revisão de componentes 2D](A7_KNOWLEDGE_COMPONENT_REVIEW.md) permite cadastrar geometria explicitamente desenhada com proveniência e confirmação do recibo; não identifica partes automaticamente.
