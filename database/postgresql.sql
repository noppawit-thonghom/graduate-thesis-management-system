-- =====================================================================
-- GAWMS Schema - PostgreSQL dialect
-- Derived from schema.sql (dialect-neutral reference).
-- Differences vs schema.sql:
--   - SERIAL / GENERATED ALWAYS AS IDENTITY instead of generic INTEGER PK
--   - BOOLEAN native type, TIMESTAMPTZ for timezone-aware timestamps
-- =====================================================================

-- Example (apply same pattern to every table in schema.sql):

CREATE TABLE roles (
    role_id         SERIAL PRIMARY KEY,
    role_name       VARCHAR(50) NOT NULL UNIQUE,
    description     VARCHAR(255)
);

CREATE TABLE users (
    user_id         SERIAL PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    email           VARCHAR(100) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         INTEGER NOT NULL REFERENCES roles(role_id),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- TODO: แปลงตารางที่เหลือทั้งหมดจาก schema.sql ตาม pattern ข้างต้น
