-- =====================================================================
-- Схема базы данных «Учёт заявок на ремонт бытовой техники»
-- Демонстрационный экзамен 09.02.07, вариант В1_КОД 09.02.07-2-2024-ПУ
-- Модуль 2. Разработка, администрирование и защита баз данных
-- MySQL 8.0, 3-я нормальная форма, ссылочная целостность.
-- Имена таблиц и полей — snake_case, единый стиль.
--
-- Скрипт ИДЕМПОТЕНТЕН: его можно безопасно запускать повторно
-- (CREATE TABLE IF NOT EXISTS + INSERT IGNORE). Поэтому он подходит
-- и для автоматической инициализации контейнера MySQL, и для ручного
-- выполнения в MySQL Workbench.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS repair_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE repair_db;

-- Гарантируем корректную кириллицу при запуске из клиента/контейнера.
SET NAMES utf8mb4;

-- ------------------------- Справочники --------------------------------

CREATE TABLE IF NOT EXISTS roles (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    role_id       INT NOT NULL,
    full_name     VARCHAR(150) NOT NULL,
    phone         VARCHAR(25),
    login         VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    CONSTRAINT fk_users_role FOREIGN KEY (role_id) REFERENCES roles(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS equipment_types (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS equipment_models (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    type_id INT NOT NULL,
    name    VARCHAR(150) NOT NULL,
    UNIQUE (type_id, name),
    CONSTRAINT fk_models_type FOREIGN KEY (type_id) REFERENCES equipment_types(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS statuses (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fault_types (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- ------------------------- Заявки и связанные -------------------------

CREATE TABLE IF NOT EXISTS requests (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    request_number  VARCHAR(40) NOT NULL UNIQUE,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    model_id        INT NOT NULL,
    client_id       INT NOT NULL,
    master_id       INT NULL,
    status_id       INT NOT NULL,
    fault_type_id   INT NOT NULL,
    description     TEXT NOT NULL,
    priority        ENUM('low','normal','high') NOT NULL DEFAULT 'normal',
    repair_started_at DATETIME NULL,
    completed_at    DATETIME NULL,
    work_report     TEXT NULL,
    due_at          DATETIME NULL,
    CONSTRAINT fk_requests_model FOREIGN KEY (model_id) REFERENCES equipment_models(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_requests_client FOREIGN KEY (client_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_requests_master FOREIGN KEY (master_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_requests_status FOREIGN KEY (status_id) REFERENCES statuses(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_requests_fault FOREIGN KEY (fault_type_id) REFERENCES fault_types(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_requests_dates CHECK (completed_at IS NULL OR completed_at >= created_at),
    INDEX idx_requests_status (status_id),
    INDEX idx_requests_client (client_id),
    INDEX idx_requests_master (master_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS comments (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    author_id  INT NOT NULL,
    body       TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_comments_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_comments_author FOREIGN KEY (author_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS request_parts (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    name       VARCHAR(150) NOT NULL,
    quantity   INT NOT NULL,
    ordered_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_parts_quantity CHECK (quantity > 0),
    CONSTRAINT fk_parts_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    request_id   INT NOT NULL,
    recipient_id INT NOT NULL,
    message      VARCHAR(255) NOT NULL,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_read      BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_notif_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_notif_recipient FOREIGN KEY (recipient_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_notif_recipient (recipient_id, is_read)
) ENGINE=InnoDB;

-- ------------------------- Модуль 3 (доработка) ------------------------
-- Менеджер по качеству, привлечение дополнительного мастера (M:N),
-- продление срока с согласованием клиента. Структуры включены в основную
-- схему, чтобы приложение работало единым набором. Вариант пошаговой
-- загрузки отдельным скриптом — sql/module3.sql.

CREATE TABLE IF NOT EXISTS request_assistants (
    request_id  INT NOT NULL,
    master_id   INT NOT NULL,
    assigned_by INT NOT NULL,
    PRIMARY KEY (request_id, master_id),
    CONSTRAINT fk_ra_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_ra_master FOREIGN KEY (master_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_ra_assigned_by FOREIGN KEY (assigned_by) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS deadline_changes (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    request_id     INT NOT NULL,
    manager_id     INT NOT NULL,
    old_due_at     DATETIME NOT NULL,
    new_due_at     DATETIME NOT NULL,
    agreement_note TEXT NOT NULL,
    agreed_on      DATE NULL,
    changed_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_due_increase CHECK (new_due_at > old_due_at),
    CONSTRAINT fk_dc_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_dc_manager FOREIGN KEY (manager_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ------------------------- Начальные справочники ----------------------
-- INSERT IGNORE: повторный запуск не создаёт дубликатов.

INSERT IGNORE INTO roles (code, name) VALUES
    ('client',   'Заказчик'),
    ('operator', 'Оператор'),
    ('master',   'Мастер'),
    ('manager',  'Менеджер');

INSERT IGNORE INTO statuses (code, name) VALUES
    ('new',           'Новая заявка'),
    ('in_progress',   'В процессе ремонта'),
    ('waiting_parts', 'Ожидание запчастей'),
    ('ready',         'Готова к выдаче');

INSERT IGNORE INTO equipment_types (name) VALUES
    ('Фен'),
    ('Тостер'),
    ('Холодильник'),
    ('Стиральная машина'),
    ('Мультиварка');

INSERT IGNORE INTO equipment_models (type_id, name)
SELECT t.id, 'Ладомир ТА112 белый' FROM equipment_types t WHERE t.name='Фен';

INSERT IGNORE INTO fault_types (name) VALUES
    ('Не включается'),
    ('Механическая неисправность'),
    ('Электрика'),
    ('Протечка'),
    ('Другое');
