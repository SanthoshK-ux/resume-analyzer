-- ============================================================
-- AI Resume Analyzer — MySQL Schema
-- Database: resume  (already exists in your XAMPP)
-- 
-- HOW TO IMPORT:
--   1. phpMyAdmin → click "resume" database (left panel)
--   2. Click "SQL" tab (top menu)
--   3. Paste this entire script → Click "Go"
-- ============================================================

USE `resume`;

-- ── 1. Users Table ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS `users` (
  `id`         INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  `name`       VARCHAR(120)  NOT NULL,
  `email`      VARCHAR(200)  NOT NULL,
  `password`   VARCHAR(255)  NOT NULL,
  `created_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── 2. Resumes Table ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS `resumes` (
  `id`          INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  `user_id`     INT UNSIGNED  NOT NULL,
  `file_name`   VARCHAR(255)  NOT NULL,
  `file_path`   VARCHAR(500)  NOT NULL,
  `raw_text`    LONGTEXT,
  `uploaded_at` DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_resume_user` (`user_id`),
  CONSTRAINT `fk_resume_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── 3. Results Table ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS `results` (
  `id`                   INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  `resume_id`            INT UNSIGNED  NOT NULL,
  `user_id`              INT UNSIGNED  NOT NULL,
  `ats_score`            FLOAT         NOT NULL DEFAULT 0,
  `job_match`            FLOAT                  DEFAULT NULL,
  `job_description`      TEXT,
  `matched_skills`       JSON,
  `missing_skills`       JSON,
  `recommendations`      JSON,
  `interview_questions`  JSON,
  `ats_breakdown`        TEXT                   DEFAULT NULL,
  `ai_feedback`          LONGTEXT,
  `report_path`          VARCHAR(500)           DEFAULT NULL,
  `created_at`           DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_result_user`   (`user_id`),
  KEY `idx_result_resume` (`resume_id`),
  CONSTRAINT `fk_result_resume`
    FOREIGN KEY (`resume_id`) REFERENCES `resumes` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_result_user`
    FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Verify tables created ────────────────────────────────────
SELECT 'users table'   AS created FROM information_schema.tables WHERE table_schema='resume' AND table_name='users'
UNION
SELECT 'resumes table' AS created FROM information_schema.tables WHERE table_schema='resume' AND table_name='resumes'
UNION
SELECT 'results table' AS created FROM information_schema.tables WHERE table_schema='resume' AND table_name='results';
