-- Only metadata; content bytes live in the private R2 bucket.
CREATE TABLE IF NOT EXISTS a7_knowledge.object_refs (
    project_id text NOT NULL CHECK (project_id ~ '^[a-z][a-z0-9_-]{0,79}$'),
    source_sha256 text NOT NULL CHECK (source_sha256 ~ '^[0-9a-f]{64}$'),
    kind text NOT NULL CHECK (kind IN ('original','spritesheet','mask','crop','texture','svg','geometry','report')),
    object_sha256 text NOT NULL CHECK (object_sha256 ~ '^[0-9a-f]{64}$'),
    byte_size bigint NOT NULL CHECK (byte_size BETWEEN 1 AND 33554432),
    bucket text NOT NULL,
    object_key text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (kind <> 'original' OR source_sha256 = object_sha256),
    CHECK (object_key = 'v1/' || project_id || '/sha256/' || left(object_sha256,2) || '/' || object_sha256),
    PRIMARY KEY (project_id,source_sha256,kind,object_sha256)
);
