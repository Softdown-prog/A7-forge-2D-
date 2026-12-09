-- Additive schema. Run with the existing migration role, in a7_forge only.
CREATE TABLE IF NOT EXISTS a7_knowledge.drive_observations (
    source_sha256 text NOT NULL CHECK (source_sha256 ~ '^[0-9a-f]{64}$'),
    extractor_version text NOT NULL,
    state text NOT NULL DEFAULT 'observed' CHECK (state = 'observed'),
    metadata jsonb NOT NULL,
    geometry jsonb NOT NULL,
    manifest jsonb NOT NULL,
    observed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (source_sha256, extractor_version)
);

CREATE TABLE IF NOT EXISTS a7_knowledge.drive_descriptors (
    source_sha256 text NOT NULL,
    extractor_version text NOT NULL,
    region integer NOT NULL CHECK (region >= 0),
    model text NOT NULL,
    embedding public.vector(36) NOT NULL,
    state text NOT NULL DEFAULT 'candidate' CHECK (state = 'candidate'),
    PRIMARY KEY (source_sha256, extractor_version, region, model),
    FOREIGN KEY (source_sha256, extractor_version)
        REFERENCES a7_knowledge.drive_observations (source_sha256, extractor_version)
);

CREATE TABLE IF NOT EXISTS a7_knowledge.drive_provenance (
    scope text NOT NULL,
    file_id text NOT NULL,
    drive_version text NOT NULL,
    extractor_version text NOT NULL,
    source_sha256 text NOT NULL,
    metadata jsonb NOT NULL,
    duplicate_content boolean NOT NULL,
    lexical_model text NOT NULL,
    lexical_embedding public.vector(256) NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (scope, file_id, drive_version, extractor_version),
    FOREIGN KEY (source_sha256, extractor_version)
        REFERENCES a7_knowledge.drive_observations (source_sha256, extractor_version)
);
CREATE INDEX IF NOT EXISTS drive_provenance_source
    ON a7_knowledge.drive_provenance (source_sha256, extractor_version);

-- Reserved for explicit review by a distinct role. The ingestion role needs no grant.
CREATE TABLE IF NOT EXISTS a7_knowledge.drive_reviews (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_sha256 text NOT NULL,
    extractor_version text NOT NULL,
    state text NOT NULL CHECK (state IN ('candidate', 'approved', 'rejected')),
    reviewer text NOT NULL CHECK (length(trim(reviewer)) > 0),
    reason text NOT NULL CHECK (length(trim(reason)) > 0),
    reviewed_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (source_sha256, extractor_version)
        REFERENCES a7_knowledge.drive_observations (source_sha256, extractor_version)
);
