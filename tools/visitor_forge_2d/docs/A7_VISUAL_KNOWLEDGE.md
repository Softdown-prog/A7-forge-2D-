# Banco de conhecimento visual — fase 1

Índice auxiliar de evidências do A7, antes da composição procedural 2D e
do CH Blender. Não é um segundo catálogo de receitas. Não modifica
referências, arte, rig, workflows ou infraestrutura. O índice lê o catálogo
legado existente (16 fontes/481 regiões), mantendo hashes e referências.
Importa um registro por fonte, não 481 rótulos semânticos inventados.
Os originais externos continuam exigindo verificação pelo reference_catalog.

## Instalação opt-in

Use um banco exclusivo, por exemplo a7_forge, em PostgreSQL. O proprietário
deve criar o banco/roles e habilitar a extensão vector no banco escolhido
(com credenciais administrativas, não as da aplicação):

    SELECT name, default_version, installed_version
    FROM pg_available_extensions WHERE name='vector';
    CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;

Instale o extra Python no ambiente do A7, não no host de outros serviços:

    python -m pip install -e 'tools/visitor_forge_2d[knowledge]'

Configure A7_KNOWLEDGE_DSN por variável de ambiente ou secret, nunca no Git.
Com uma role de migração restrita ao banco dedicado:

    python -m visitor_forge_2d.semantic_knowledge init

Depois use uma role de aplicação com CONNECT, USAGE no schema a7_knowledge
e SELECT/INSERT na tabela visual_evidence (sem DDL, UPDATE ou DELETE).
O comando init não instala extensões nem cria bancos.

    python -m visitor_forge_2d.semantic_knowledge ingest-legacy tools/visitor_forge_2d/projects/terrania/references/legacy
    python -m visitor_forge_2d.semantic_knowledge search 'chapéu dourado' --project terrania
    python -m visitor_forge_2d.semantic_knowledge search 'cavalo montaria' --project terrania --category mounts

Sem banco, execute o mesmo comparador lexical local:

    python -m visitor_forge_2d.semantic_knowledge search 'cavalo montaria' --project terrania --local-catalog tools/visitor_forge_2d/projects/terrania/references/legacy

## Contrato e limitações

A7_VISUAL_KNOWLEDGE_V1: projeto, ID, categoria, rótulo, tags, SHA256 da
fonte, evidência JSONB, geometria opcional JSONB e estado observed/reviewed.
As revisões são hashes canônicos do conteúdo; inserção repetida não cria
duplicatas. Consultas isoladas por projeto/modelo, parâmetros SQL vinculados,
busca por categoria e --reviewed-only. Reviewed significa revisão explícita
do registro, não aprovação artística nem promoção. A aplicação não muda
um estado automaticamente. O comando ingest aceita um registro JSON desse
contrato produzido por um processo de revisão confiável. Não é API pública.

Modelo a7-lexical-hash-v1: 256 dimensões, hashing determinístico de palavras,
normalização de acentos, pequena lista explícita de sinônimos PT/EN e
cosseno exato. A busca exige também uma palavra normalizada em comum para
reduzir falsos positivos de colisão. Não é embedding visual treinado,
não reconhece anatomia automaticamente, não entende sinônimos arbitrários.
Sem GPU, chamadas externas ou download de modelos. Busca local tem
mesma regra, com pequenas diferenças de precisão float no PostgreSQL.
Todas as revisões ficam consultáveis; não elege a versão artística atual.
O modelo/dimensão são versionados; futuro embedding deve ter migração e
reindexação explícitas. Sem HNSW nesta escala inicial; medir antes de adicionar.

Próximas fases: extrair curvas e formas 2D a partir de máscaras validadas,
revisar rótulos por região, aprender regras reutilizáveis com evidências e
integrar um compositor 2D. PostgreSQL não desenha nem converte imagens
sozinho. Não confundir vetores de recuperação com geometria vetorial.

Testes offline: pytest tools/visitor_forge_2d/tests/test_semantic_knowledge.py.
Teste real opcional: A7_KNOWLEDGE_TEST_DSN deve apontar para banco descartável
com vector instalado; executar o mesmo pytest. A transação é revertida.
Não usar banco de produção. A VPS não foi modificada por este lote.

## Evidência geométrica complementar

O módulo [`reference_knowledge`](A7_REFERENCE_KNOWLEDGE.md) extrai caminhos exatos de máscaras 24×24 e possui tabelas próprias no mesmo schema. A busca lexical por fonte não certifica rótulos por região nem substitui a revisão de evidência geométrica. Inicialize cada módulo explicitamente com a role de migração; sem segundo banco. A integração com armazenamento R2 permanece futura.
