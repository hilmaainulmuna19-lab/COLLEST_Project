-- Active: 1797315731332@@shortline.proxy.rlwy.net@10601@railway
-- ============================================================================
--  COLLEST  -  database/schema.sql
--  Database : db_collest
--  Engine   : MySQL 8 / MariaDB 10.4+ (XAMPP), InnoDB, utf8mb4
--  Cara pakai (phpMyAdmin tab SQL, atau terminal XAMPP):
--      mysql -u root < schema.sql
--      mysql -u root db_collest < seed.sql
--  PERINGATAN: file ini menghapus lalu membuat ulang SEMUA tabel db_collest.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS db_collest
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE db_collest;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;


-- Hapus dari anak ke induk agar skrip bisa dijalankan ulang
DROP VIEW  IF EXISTS v_application_details;
DROP VIEW  IF EXISTS v_event_overview;
DROP TABLE IF EXISTS activity_logs;
DROP TABLE IF EXISTS vendor_order_items;
DROP TABLE IF EXISTS vendor_orders;
DROP TABLE IF EXISTS rundown_sessions;
DROP TABLE IF EXISTS rundowns;
DROP TABLE IF EXISTS vendor_service_areas;
DROP TABLE IF EXISTS vendor_specs;
DROP TABLE IF EXISTS vendor_packages;
DROP TABLE IF EXISTS vendors;
DROP TABLE IF EXISTS service_areas;
DROP TABLE IF EXISTS vendor_categories;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS role_benefits;
DROP TABLE IF EXISTS committee_roles;
DROP TABLE IF EXISTS committee_divisions;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS event_categories;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 1. PENGGUNA
-- ============================================================================
CREATE TABLE users (
  id             INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  username       VARCHAR(30)   NOT NULL,
  email          VARCHAR(120)  NOT NULL,
  nim            VARCHAR(20)   NOT NULL,
  full_name      VARCHAR(100)  NOT NULL,
  password_hash  VARCHAR(255)  NOT NULL,
  role           ENUM('user','organizer') NOT NULL DEFAULT 'user',
  is_active      TINYINT(1)    NOT NULL DEFAULT 1,
  created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_username (username),
  UNIQUE KEY uq_users_email    (email),
  UNIQUE KEY uq_users_nim      (nim),
  CONSTRAINT ck_users_username CHECK (username REGEXP '^[a-z0-9_.]{3,30}$'),
  CONSTRAINT ck_users_nim      CHECK (nim REGEXP '^[0-9]{5,20}$')
) ENGINE=InnoDB;

-- ============================================================================
-- 2. EVENT & KEPANITIAAN
-- ============================================================================
CREATE TABLE event_categories (
  id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name          VARCHAR(40)  NOT NULL,
  display_name  VARCHAR(60)  NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_event_categories_name (name)
) ENGINE=InnoDB;

CREATE TABLE events (
  id                     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  category_id            INT UNSIGNED NOT NULL,
  created_by             INT UNSIGNED NULL,
  title                  VARCHAR(150) NOT NULL,
  organizer_name         VARCHAR(100) NOT NULL,
  location               VARCHAR(200) NOT NULL,
  starts_on              DATE         NOT NULL,
  start_time             TIME         NULL,
  end_time               TIME         NULL,
  registration_deadline  DATE         NOT NULL,
  status                 ENUM('published','closed') NOT NULL DEFAULT 'published',
  description            TEXT         NULL,
  created_at             TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at             TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_events_status_deadline (status, registration_deadline),
  KEY ix_events_starts_on       (starts_on),
  KEY ix_events_category        (category_id),
  KEY ix_events_created_by      (created_by),
  FULLTEXT KEY ft_events_search (title, location, organizer_name),
  CONSTRAINT fk_events_category   FOREIGN KEY (category_id) REFERENCES event_categories (id)
      ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_events_created_by FOREIGN KEY (created_by)  REFERENCES users (id)
      ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT ck_events_deadline CHECK (registration_deadline <= starts_on),
  CONSTRAINT ck_events_time     CHECK (start_time IS NULL OR end_time IS NULL OR end_time > start_time)
) ENGINE=InnoDB;

CREATE TABLE committee_divisions (
  id           INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  event_id     INT UNSIGNED      NOT NULL,
  name         VARCHAR(100)      NOT NULL,
  description  VARCHAR(300)      NULL,
  slots        SMALLINT UNSIGNED NULL,
  sort_order   SMALLINT          NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  UNIQUE KEY uq_division_event_name (event_id, name),
  CONSTRAINT fk_divisions_event FOREIGN KEY (event_id) REFERENCES events (id)
      ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT ck_divisions_slots CHECK (slots IS NULL OR slots > 0)
) ENGINE=InnoDB;

CREATE TABLE committee_roles (
  id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  division_id  INT UNSIGNED NOT NULL,
  name         VARCHAR(80)  NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_role_division_name (division_id, name),
  CONSTRAINT fk_roles_division FOREIGN KEY (division_id) REFERENCES committee_divisions (id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE role_benefits (
  id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
  role_id       INT UNSIGNED NOT NULL,
  benefit_text  VARCHAR(120) NOT NULL,
  sort_order    SMALLINT     NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY ix_benefits_role (role_id),
  CONSTRAINT fk_benefits_role FOREIGN KEY (role_id) REFERENCES committee_roles (id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Satu akun hanya boleh punya satu pendaftaran (aturan yang sudah ada di website).
-- Untuk melonggarkan: ganti uq_applications_user menjadi UNIQUE (user_id, role_id).
CREATE TABLE applications (
  id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  code         VARCHAR(12)  NOT NULL,
  user_id      INT UNSIGNED NOT NULL,
  role_id      INT UNSIGNED NOT NULL,
  reason       TEXT         NOT NULL,
  status       ENUM('pending','accepted','rejected') NOT NULL DEFAULT 'pending',
  reviewed_by  INT UNSIGNED NULL,
  reviewed_at  DATETIME     NULL,
  created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_applications_code (code),
  UNIQUE KEY uq_applications_user (user_id),
  KEY ix_applications_role_status (role_id, status),
  KEY ix_applications_reviewed_by (reviewed_by),
  CONSTRAINT fk_applications_user     FOREIGN KEY (user_id)     REFERENCES users (id)
      ON DELETE CASCADE  ON UPDATE CASCADE,
  CONSTRAINT fk_applications_role     FOREIGN KEY (role_id)     REFERENCES committee_roles (id)
      ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_applications_reviewer FOREIGN KEY (reviewed_by) REFERENCES users (id)
      ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT ck_applications_review CHECK (
      (status = 'pending' AND reviewed_at IS NULL) OR (status <> 'pending' AND reviewed_at IS NOT NULL))
) ENGINE=InnoDB;

-- ============================================================================
-- 3. VENDOR
-- ============================================================================
CREATE TABLE vendor_categories (
  id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name  VARCHAR(60)  NOT NULL,
  hint  VARCHAR(80)  NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_vendor_categories_name (name)
) ENGINE=InnoDB;

CREATE TABLE service_areas (
  id    INT UNSIGNED NOT NULL AUTO_INCREMENT,
  name  VARCHAR(40)  NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_service_areas_name (name)
) ENGINE=InnoDB;

CREATE TABLE vendors (
  id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
  slug           VARCHAR(40)  NOT NULL,
  category_id    INT UNSIGNED NOT NULL,
  name           VARCHAR(120) NOT NULL,
  owner_name     VARCHAR(80)  NOT NULL,
  address        VARCHAR(255) NOT NULL,
  ready_hours    VARCHAR(150) NOT NULL,
  pricing_model  VARCHAR(100) NOT NULL,
  terms          TEXT         NOT NULL,
  default_specs  TEXT         NULL,
  is_active      TINYINT(1)   NOT NULL DEFAULT 1,
  created_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_vendors_slug (slug),
  KEY ix_vendors_category_active (category_id, is_active),
  CONSTRAINT fk_vendors_category FOREIGN KEY (category_id) REFERENCES vendor_categories (id)
      ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE vendor_service_areas (
  vendor_id  INT UNSIGNED NOT NULL,
  area_id    INT UNSIGNED NOT NULL,
  PRIMARY KEY (vendor_id, area_id),
  KEY ix_vsa_area (area_id),
  CONSTRAINT fk_vsa_vendor FOREIGN KEY (vendor_id) REFERENCES vendors (id)
      ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_vsa_area   FOREIGN KEY (area_id)   REFERENCES service_areas (id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE vendor_specs (
  id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
  vendor_id   INT UNSIGNED NOT NULL,
  spec_text   VARCHAR(255) NOT NULL,
  sort_order  SMALLINT     NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY ix_vendor_specs_vendor (vendor_id, sort_order),
  CONSTRAINT fk_vendor_specs_vendor FOREIGN KEY (vendor_id) REFERENCES vendors (id)
      ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE vendor_packages (
  id            INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  vendor_id     INT UNSIGNED  NOT NULL,
  label         VARCHAR(150)  NOT NULL,
  price         DECIMAL(12,0) NOT NULL,
  unit          VARCHAR(30)   NOT NULL,
  note          VARCHAR(300)  NULL,
  is_overtime   TINYINT(1)    NOT NULL DEFAULT 0,
  is_available  TINYINT(1)    NOT NULL DEFAULT 1,
  sort_order    SMALLINT      NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY ix_vendor_packages_vendor (vendor_id, sort_order),
  KEY ix_vendor_packages_price  (price),
  CONSTRAINT fk_vendor_packages_vendor FOREIGN KEY (vendor_id) REFERENCES vendors (id)
      ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT ck_vendor_packages_price CHECK (price >= 0)
) ENGINE=InnoDB;

-- ============================================================================
-- 4. RUNDOWN
-- ============================================================================
CREATE TABLE rundowns (
  id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id     INT UNSIGNED NOT NULL,
  event_id    INT UNSIGNED NULL,
  title       VARCHAR(150) NOT NULL DEFAULT 'Rundown Acara',
  start_time  TIME         NOT NULL DEFAULT '09:00:00',
  created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_rundowns_user_updated (user_id, updated_at),
  KEY ix_rundowns_event        (event_id),
  CONSTRAINT fk_rundowns_user  FOREIGN KEY (user_id)  REFERENCES users (id)
      ON DELETE CASCADE  ON UPDATE CASCADE,
  CONSTRAINT fk_rundowns_event FOREIGN KEY (event_id) REFERENCES events (id)
      ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE rundown_sessions (
  id                INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  rundown_id        INT UNSIGNED      NOT NULL,
  title             VARCHAR(150)      NOT NULL,
  start_time        TIME              NOT NULL,
  duration_minutes  SMALLINT UNSIGNED NOT NULL,
  pic               VARCHAR(100)      NULL,
  PRIMARY KEY (id),
  KEY ix_rundown_sessions_order (rundown_id, start_time),
  CONSTRAINT fk_rundown_sessions_rundown FOREIGN KEY (rundown_id) REFERENCES rundowns (id)
      ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT ck_rundown_sessions_duration CHECK (duration_minutes > 0)
) ENGINE=InnoDB;

-- ============================================================================
-- 5. PESANAN VENDOR (Vendor Inquiries)
-- ============================================================================
CREATE TABLE vendor_orders (
  id              INT UNSIGNED NOT NULL AUTO_INCREMENT,
  code            VARCHAR(20)  NOT NULL,
  user_id         INT UNSIGNED NOT NULL,
  rundown_id      INT UNSIGNED NULL,
  event_name      VARCHAR(150) NULL,
  event_location  VARCHAR(200) NULL,
  event_date      DATE         NOT NULL,
  start_time      TIME         NOT NULL,
  end_time        TIME         NOT NULL,
  participants    INT UNSIGNED NOT NULL,
  punctuality     ENUM('strict','tolerant','flexible') NOT NULL DEFAULT 'strict',
  status          ENUM('sent','contacted','confirmed','cancelled') NOT NULL DEFAULT 'sent',
  admin_notes     TEXT         NULL,
  sent_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_vendor_orders_code (code),
  KEY ix_vendor_orders_user   (user_id, sent_at),
  KEY ix_vendor_orders_status (status, sent_at),
  KEY ix_vendor_orders_rundown (rundown_id),
  CONSTRAINT fk_vendor_orders_user    FOREIGN KEY (user_id)    REFERENCES users (id)
      ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_vendor_orders_rundown FOREIGN KEY (rundown_id) REFERENCES rundowns (id)
      ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT ck_vendor_orders_time         CHECK (end_time > start_time),
  CONSTRAINT ck_vendor_orders_participants CHECK (participants >= 1)
) ENGINE=InnoDB;

-- price_snapshot = harga paket saat dipesan (riwayat; bukan redundansi).
-- Aturan "satu vendor per kategori per pesanan" divalidasi di API.
CREATE TABLE vendor_order_items (
  id              INT UNSIGNED  NOT NULL AUTO_INCREMENT,
  order_id        INT UNSIGNED  NOT NULL,
  vendor_id       INT UNSIGNED  NOT NULL,
  package_id      INT UNSIGNED  NOT NULL,
  price_snapshot  DECIMAL(12,0) NOT NULL,
  specs           TEXT          NOT NULL,
  notes           TEXT          NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_order_items_order_vendor (order_id, vendor_id),
  KEY ix_order_items_vendor  (vendor_id),
  KEY ix_order_items_package (package_id),
  CONSTRAINT fk_order_items_order   FOREIGN KEY (order_id)   REFERENCES vendor_orders (id)
      ON DELETE CASCADE  ON UPDATE CASCADE,
  CONSTRAINT fk_order_items_vendor  FOREIGN KEY (vendor_id)  REFERENCES vendors (id)
      ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_order_items_package FOREIGN KEY (package_id) REFERENCES vendor_packages (id)
      ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT ck_order_items_price CHECK (price_snapshot >= 0)
) ENGINE=InnoDB;

-- ============================================================================
-- 6. LOG AKTIVITAS ADMIN
-- ============================================================================
CREATE TABLE activity_logs (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id      INT UNSIGNED    NULL,
  action       VARCHAR(40)     NOT NULL,
  entity_type  VARCHAR(30)     NOT NULL,
  entity_id    INT UNSIGNED    NULL,
  description  VARCHAR(255)    NULL,
  created_at   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_activity_user    (user_id),
  KEY ix_activity_created (created_at),
  KEY ix_activity_entity  (entity_type, entity_id),
  CONSTRAINT fk_activity_user FOREIGN KEY (user_id) REFERENCES users (id)
      ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ============================================================================
-- 7. VIEW (membantu dashboard admin dan daftar event; tidak menyimpan data)
-- ============================================================================

-- Setara isEventOpen() di events-store.js: published DAN deadline belum lewat.
CREATE VIEW v_event_overview AS
SELECT e.id, e.title, c.name AS category, e.organizer_name, e.location,
       e.starts_on, e.start_time, e.end_time, e.registration_deadline, e.status,
       (e.status = 'published' AND e.registration_deadline >= CURDATE()) AS is_open,
       (SELECT COUNT(*)
          FROM applications a
          JOIN committee_roles r     ON r.id = a.role_id
          JOIN committee_divisions d ON d.id = r.division_id
         WHERE d.event_id = e.id) AS total_applications
FROM events e
JOIN event_categories c ON c.id = e.category_id;

CREATE VIEW v_application_details AS
SELECT a.id, a.code, a.status, a.reason, a.created_at, a.reviewed_at,
       u.id AS user_id, u.full_name, u.nim, u.username,
       e.id AS event_id, e.title AS event_title,
       d.name AS division_name, r.name AS role_name,
       rv.full_name AS reviewed_by_name
FROM applications a
JOIN users u               ON u.id = a.user_id
JOIN committee_roles r     ON r.id = a.role_id
JOIN committee_divisions d ON d.id = r.division_id
JOIN events e              ON e.id = d.event_id
LEFT JOIN users rv         ON rv.id = a.reviewed_by;
