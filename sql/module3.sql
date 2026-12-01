-- =====================================================================
-- Доработка схемы (Модуль 3). Выполняется ОДИН раз ПОСЛЕ первого этапа,
-- когда в базе уже есть данные и основная роль Мастер.
-- Добавляет: роль Менеджер, срок заявки, привлечение дополнительного
-- мастера (M:N requests <-> users) и историю продлений (deadline_changes).
-- =====================================================================

USE repair_db;

-- Роль добавляется только если её ещё нет (идемпотентно).
INSERT INTO roles (code, name)
SELECT 'manager', 'Менеджер'
WHERE NOT EXISTS (SELECT 1 FROM roles WHERE code='manager');

-- Колонка due_at добавляется только если её ещё нет.
SET @col_exists := (SELECT COUNT(*) FROM information_schema.columns
                    WHERE table_schema='repair_db' AND table_name='requests'
                      AND column_name='due_at');
SET @ddl := IF(@col_exists = 0,
               'ALTER TABLE requests ADD COLUMN due_at DATETIME NULL',
               'SELECT 1');
PREPARE stmt FROM @ddl; EXECUTE stmt; DEALLOCATE PREPARE stmt;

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
    id            INT AUTO_INCREMENT PRIMARY KEY,
    request_id    INT NOT NULL,
    manager_id    INT NOT NULL,
    old_due_at    DATETIME NOT NULL,
    new_due_at    DATETIME NOT NULL,
    agreement_note TEXT NOT NULL,
    agreed_on     DATE NULL,
    changed_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_due_increase CHECK (new_due_at > old_due_at),
    CONSTRAINT fk_dc_request FOREIGN KEY (request_id) REFERENCES requests(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_dc_manager FOREIGN KEY (manager_id) REFERENCES users(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;