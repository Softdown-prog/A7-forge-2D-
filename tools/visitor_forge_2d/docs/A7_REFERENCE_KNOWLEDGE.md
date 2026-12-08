# Banco de conhecimento 2D — fase 1

Camada de evidência, não gerador de arte. Mantém a autoria procedural 2D antes
do CH Blender. O motor 2D genérico precisa ser recuperado separadamente.

- Extrai caminhos vetoriais exatos da máscara 24x24 já existente (runs de
  pixels; não curvas suaves, peças semânticas ou geometria autoral).
- Guarda fonte SHA-256, região, revisão, categoria e tags explícitas, JSONB
  de geometria e status de revisão. Importar não aprova arte nem promove assets.
- Aceita embeddings externos com identificação de modelo/versão; nenhum
  modelo é escolhido ou executado nesta fase. Busca cosseno exata, apenas
  conhecimento aprovado, filtrado por modelo e dimensão. Sem índice ANN
  até medir escala e fixar o modelo. Não mistura vetores semânticos e SVG.
- Revisões são imutáveis via ingestão; conflitos exigem nova revisão.

## Uso local, sem banco

```sh
python -m visitor_forge_2d.reference_knowledge extract report.json --category hat --tag cloth
python -m pytest -q tools/visitor_forge_2d/tests/test_reference_knowledge.py
```

## PostgreSQL dedicado (operador)

Use uma base exclusiva para A7 e uma credencial limitada a ela. Não altere
serviços existentes nem exponha a porta do PostgreSQL à internet.

```sql
SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';
-- Executar na base A7, por um operador autorizado:
CREATE EXTENSION IF NOT EXISTS vector;
```

A extensão precisa estar disponível no servidor e habilitada na base A7.
O operador configura A7_KNOWLEDGE_DSN via ambiente/secret (não commit).
Instale o driver opcional e execute:

```sh
python -m pip install 'psycopg[binary]>=3.2,<4'
python -m visitor_forge_2d.reference_knowledge init
python -m visitor_forge_2d.reference_knowledge ingest report.json --category hat --tag cloth
```

A inicialização não instala a extensão, não cria a base e não acessa outras
bases. O chamador deve usar transações (contexto da conexão psycopg). A API
Python oferece put_embedding e search. A revisão de evidências permanece
manual nesta fase; não há CLI de aprovação nem gerador de embeddings.
Próximos passos: teste real com PostgreSQL/pgvector, importação de relatórios
reais, revisão rastreável de partes, extração geométrica em resolução nativa,
modelo local de embeddings e composição procedural 2D. Nenhuma aprovação
artística ou ganho de generalização é alegado.
