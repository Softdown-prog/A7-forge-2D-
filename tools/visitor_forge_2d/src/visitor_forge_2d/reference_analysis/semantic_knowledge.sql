-- Explicit operator-run migration, scoped to the A7 database.
-- Requires pgvector already installed in public. No CREATE EXTENSION here.
CREATE SCHEMA IF NOT EXISTS a7_knowledge;
CREATE TABLE IF NOT EXISTS a7_knowledge.visual_evidence (
    project_id text NOT NULL,
    knowledge_id text NOT NULL,
    revision text NOT NULL CHECK (revision ~ '^[0-9a-f]{64}$'),
    category text NOT NULL,
    review_status text NOT NULL CHECK (review_status IN ('observed','reviewed')),
    source_sha256 text NOT NULL CHECK (source_sha256 ~ '^[0-9a-f]{64}$'),
    vector_model text NOT NULL CHECK (vector_model = 'a7-lexical-hash-v1'),
    lexical_tokens text[] NOT NULL,
    embedding public.vector(256) NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id,knowledge_id,revision,vector_model)
);
CREATE INDEX IF NOT EXISTS visual_evidence_filter_idx
    ON a7_knowledge.visual_evidence (project_id,category,review_status,vector_model);
CREATE INDEX IF NOT EXISTS visual_evidence_tokens_idx
    ON a7_knowledge.visual_evidence USING gin (lexical_tokens);
-- Exact cosine ranking initially. Add ANN only after measuring scale/recall.
