# Integração PostgreSQL + R2 — fase 2

O PostgreSQL guarda vetores, metadados e referências de objetos. O R2 privado
guarda bytes de imagens, máscaras, SVG e demais evidências. O GitHub guarda
código e contratos. Não há novo servidor, modelo de IA, exposição de porta
ou promoção de assets. Não são necessárias credenciais no CI público.

## Operador (Dot): ambiente da VPS

Use o banco dedicado a7_forge, pgvector habilitado no schema public,
e o bucket privado a7-forge-knowledge já provisionado. Em ambiente Python
isolado da aplicação, instale o extra:

    python -m pip install -e 'tools/visitor_forge_2d[knowledge]'

Configure os valores reais em arquivo protegido fora do checkout (0600) ou
secret manager, sem imprimir valores em logs:

    A7_KNOWLEDGE_DSN
    A7_KNOWLEDGE_MIGRATION_DSN  (opcional; role de migração)
    A7_R2_ENDPOINT             (https://<account-id>.r2.cloudflarestorage.com)
    A7_R2_BUCKET               (default: a7-forge-knowledge)
    A7_R2_ACCESS_KEY_ID
    A7_R2_SECRET_ACCESS_KEY

Não reutilize a credencial administrativa na aplicação. O token R2 deve
permitir leitura/escrita apenas no bucket. Não habilite acesso público.
O SDK usa TLS, SigV4, região auto, timeout e tentativas limitadas. O endpoint
aceita somente o domínio oficial R2, incluindo jurisdições eu/fedramp.

## Inicialização e validação

Com a role de migração, após backup conforme a política do operador:

    python -m visitor_forge_2d.knowledge_services init

Cria somente o schema/tabelas A7, reutilizando a inicialização semântica
existente e a geométrica se reference_knowledge (PR #194) estiver instalado.
O resultado referenceGeometrySchema=false significa que esse módulo ainda
não está presente; execute init novamente após sua integração. Não instala
extensões, não cria banco nem concede privilégios. A conexão rejeita bancos
diferentes de a7_forge. Conceda à role de aplicação CONNECT, USAGE no schema
a7_knowledge e SELECT/INSERT nas tabelas visual_evidence e object_refs.
Se usar as tabelas evidence/embeddings do #194, conceda apenas os privilégios
necessários também nelas; revisão requer role separada. Não conceda DDL.
Mantenha a credencial de migração fora do processo de aplicação.

Com a role de aplicação:

    python -m visitor_forge_2d.knowledge_services check
    python -m visitor_forge_2d.knowledge_services smoke

check é leitura: valida pgvector, vetor 256, permissões e HeadBucket.
smoke é opt-in: grava e lê um pequeno objeto em v1/probes/, testa
insert/search vetorial e registro SQL, faz rollback no banco e solicita
exclusão do próprio objeto de teste e verifica ausência com HeadObject (404).
Nunca usa credenciais de produção em PR.
Não retorna DSN, tokens ou detalhes de exceções de drivers. Se houver
falha de rede durante PUT/DELETE, pode restar um objeto de diagnóstico;
o operador pode inspecionar exclusivamente v1/probes/ e removê-lo.
O teste não certifica que a política do bucket é privada: conferir no painel.

## API de objetos

    python -m visitor_forge_2d.knowledge_services put --project terrania --kind original --file original.png
    python -m visitor_forge_2d.knowledge_services put --project terrania --kind mask --source SHA256_ORIGINAL --file mask.png
    python -m visitor_forge_2d.knowledge_services get --project terrania --kind mask --source SHA256_ORIGINAL --sha256 SHA256_MASCARA --file recuperada.png

Os tipos são original, spritesheet, mask, crop, texture, svg, geometry, report.
Cada objeto usa chave determinística v1/<projeto>/sha256/<prefixo>/<sha256>.
O original exige hash correspondente; derivados exigem a identidade da fonte.
O objeto é escrito com If-None-Match: *; se existir, verifica bytes e hash
sem sobrescrever. O download confere tamanho e SHA-256 antes de criar arquivo
local e nunca substitui arquivo existente. Não usar ETag como SHA-256.
O banco registra projeto, fonte, tipo, hash, tamanho, bucket e chave; não
contém os bytes. A mesma carga é idempotente dentro do projeto. Não há
FK obrigatória para a referência semântica: a fase 3 pode registrar bytes antes
de indexar evidência, sem inventar rótulos. IDs e hashes unem os dois catálogos.

R2 e PostgreSQL não têm transação distribuída. O upload verificado precede
o commit SQL; falha SQL pode deixar um objeto sem referência. Reexecutar
o put é seguro; não há garbage collector automático nem exclusão de dados
reais. Limite conservador de 32 MiB por objeto nesta fase, uma operação
sequencial por CLI, memória proporcional ao tamanho do arquivo. Não há
cache persistente, processamento em lote nem importação automática de
acervo. São etapas posteriores.

Referência oficial do PUT condicional:
https://developers.cloudflare.com/r2/api/s3/conditional-operations/

## Validação

    python -m pytest -q tools/visitor_forge_2d/tests/test_knowledge_services.py

Testes offline simulam R2 e registro SQL; não precisam de boto3/psycopg.
O smoke na VPS é o teste real obrigatório antes de importar acervo.

## Importação em lote

A fase 3 adiciona o importador explícito [A7_KNOWLEDGE_IMPORT.md](A7_KNOWLEDGE_IMPORT.md), reutilizando estes serviços sem mudar a infraestrutura. O plano offline é obrigatório antes da carga.
