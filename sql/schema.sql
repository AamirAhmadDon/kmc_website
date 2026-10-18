CREATE SCHEMA IF NOT EXISTS kmc;

CREATE TABLE IF NOT EXISTS kmc.content (
    content_id BIGSERIAL PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    title_np TEXT,
    title_en TEXT,
    content_np TEXT,
    content_en TEXT,
    status TEXT,
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS kmc.media (
    media_id BIGSERIAL PRIMARY KEY,
    content_id BIGINT NOT NULL REFERENCES kmc.content(content_id) ON DELETE CASCADE,
    media_path TEXT NOT NULL,
    is_url BOOLEAN GENERATED ALWAYS AS (media_path ~* '^https?://') STORED,
    UNIQUE (content_id, media_path)
);

CREATE TABLE IF NOT EXISTS kmc.content_category (
    content_id BIGINT NOT NULL REFERENCES kmc.content(content_id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    subcategory TEXT NOT NULL,
    PRIMARY KEY (content_id, category, subcategory)
);

CREATE TABLE IF NOT EXISTS kmc.content_department (
    content_id BIGINT NOT NULL REFERENCES kmc.content(content_id) ON DELETE CASCADE,
    department TEXT NOT NULL,
    PRIMARY KEY (content_id, department)
);

CREATE TABLE IF NOT EXISTS kmc.content_ward (
    content_id BIGINT NOT NULL REFERENCES kmc.content(content_id) ON DELETE CASCADE,
    ward TEXT NOT NULL,
    PRIMARY KEY (content_id, ward)
);