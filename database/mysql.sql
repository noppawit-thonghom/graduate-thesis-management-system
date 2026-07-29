-- =====================================================================
-- GAWMS Schema - MySQL 8 dialect
-- Derived from schema.sql (dialect-neutral reference).
-- Differences vs schema.sql:
--   - AUTO_INCREMENT instead of generic INTEGER PRIMARY KEY
--   - ENGINE=InnoDB, utf8mb4 charset for Thai text support
--   - BOOLEAN -> TINYINT(1), TEXT -> LONGTEXT where needed
-- =====================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- Example (apply same pattern to every table in schema.sql):

CREATE TABLE roles (
    role_id         INT AUTO_INCREMENT PRIMARY KEY,
    role_name       VARCHAR(50) NOT NULL UNIQUE,
    description     VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE users (
    user_id         INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50) NOT NULL UNIQUE,
    email           VARCHAR(100) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         INT NOT NULL,
    is_active       TINYINT(1) NOT NULL DEFAULT 1,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;

-- TODO: แปลงตารางที่เหลือทั้งหมดจาก schema.sql ตาม pattern ข้างต้น
