-- =====================================================================
-- Схема базы данных «Учёт заявок на ремонт бытовой техники» (MySQL 8.4)
-- Модуль 2. Разработка, администрирование и защита баз данных
-- 3-я нормальная форма, ссылочная целостность (внешние ключи),
-- ограничения NOT NULL / UNIQUE / CHECK, единый стиль имён (snake_case).
-- =====================================================================

DROP DATABASE IF EXISTS repair_tracker;
CREATE DATABASE repair_tracker
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE repair_tracker;

-- ------------------------- Справочники --------------------------------
CREATE TABLE role (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE request_status (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    cache_code VARCHAR(16)  NOT NULL UNIQUE,
    name       VARCHAR(64)  NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE appliance_type (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE service (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(128) NOT NULL UNIQUE,
    price DECIMAL(10,2) NOT NULL,
    CONSTRAINT chk_service_price CHECK (price >= 0)
) ENGINE=InnoDB;

-- ------------------------- Основные сущности --------------------------
CREATE TABLE user (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    login         VARCHAR(64)  NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL,
    full_name     VARCHAR(128) NOT NULL,
    role_id       INT NOT NULL,
    CONSTRAINT fk_user_role FOREIGN KEY (role_id) REFERENCES role(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE client (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    last_name   VARCHAR(64) NOT NULL,
    first_name  VARCHAR(64) NOT NULL,
    middle_name VARCHAR(64),
    phone       VARCHAR(32) NOT NULL,
    email       VARCHAR(128),
    address     VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE appliance (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    client_id         INT NOT NULL,
    appliance_type_id INT NOT NULL,
    brand             VARCHAR(64) NOT NULL,
    model             VARCHAR(64),
    serial_number     VARCHAR(64) UNIQUE,
    warranty_end      DATE,
    CONSTRAINT fk_appliance_client FOREIGN KEY (client_id) REFERENCES client(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_appliance_type FOREIGN KEY (appliance_type_id) REFERENCES appliance_type(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE master (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL UNIQUE,
    specialization VARCHAR(255),
    CONSTRAINT fk_master_user FOREIGN KEY (user_id) REFERENCES user(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE request (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    client_id     INT NOT NULL,
    appliance_id  INT NOT NULL,
    status_id     INT NOT NULL,
    master_id     INT,
    created_at    DATETIME NOT NULL,
    planned_start DATETIME,
    start_repair  DATETIME,
    finish_repair DATETIME,
    description   TEXT,
    CONSTRAINT fk_request_client FOREIGN KEY (client_id) REFERENCES client(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_request_appliance FOREIGN KEY (appliance_id) REFERENCES appliance(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_request_status FOREIGN KEY (status_id) REFERENCES request_status(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_request_master FOREIGN KEY (master_id) REFERENCES master(id)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE request_service (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    service_id INT NOT NULL,
    quantity   INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    CONSTRAINT chk_rs_quantity CHECK (quantity > 0),
    CONSTRAINT fk_rs_request FOREIGN KEY (request_id) REFERENCES request(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_rs_service FOREIGN KEY (service_id) REFERENCES service(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Индексы для поиска и отчётов
CREATE INDEX idx_request_dates  ON request (created_at, status_id);
CREATE INDEX idx_request_master ON request (master_id);
CREATE INDEX idx_appliance_client ON appliance (client_id);