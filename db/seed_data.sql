-- =====================================================================
-- Посев демо-данных «Учёт заявок на ремонт бытовой техники» (MySQL 8.4)
-- Разделы соответствуют файлам import заказчика:
--   справочники → пользователи и роли → клиенты и техника → заявки.
-- =====================================================================

USE repair_tracker;

-- Роли
INSERT INTO role(name) VALUES
    ('Администратор'), ('Диспетчер'), ('Мастер'), ('Менеджер');

-- Статусы заявок
INSERT INTO request_status(cache_code, name) VALUES
    ('NEW', 'Новая'), ('WORK', 'В работе'), ('DONE', 'Выполнена'), ('CANCELLED', 'Отменена');

-- Типы техники
INSERT INTO appliance_type(name) VALUES
    ('Холодильник'), ('Стиральная машина'), ('Плита'),
    ('Телевизор'), ('Посудомоечная машина');

-- Пользователи (пароли — хэши-заглушки, на экзамене PBKDF2)
INSERT INTO user(login, password_hash, full_name, role_id) VALUES
    ('admin',      '$2b$12$demo_admin',      'Админов Админ Админович',       1),
    ('dispatcher', '$2b$12$demo_dispatcher',  'Диспетчерова Дарья Диспетчеровна', 2),
    ('master1',    '$2b$12$demo_master',      'Мастеров Максим Мастерович',     3),
    ('manager',    '$2b$12$demo_manager',     'Менеджерова Мария Менеджеровна', 4);

-- Мастер (связка 1:1 с пользователем)
INSERT INTO master(user_id, specialization)
SELECT id, 'Холодильная техника, стиральные машины' FROM user WHERE login='master1';

-- Клиенты
INSERT INTO client(last_name, first_name, middle_name, phone, email, address) VALUES
    ('Иванов',  'Иван',  'Иванович',  '+7 (900) 111-22-33', 'ivanov@example.ru',  'г. Москва, ул. Ленина, д. 1, кв. 5'),
    ('Петрова', 'Ольга', 'Сергеевна', '+7 (901) 222-33-44', 'petrova@example.ru', 'г. Москва, ул. Гагарина, д. 10, кв. 2'),
    ('Сидоров', 'Павел', 'Андреевич', '+7 (902) 333-44-55', 'sidorov@example.ru', 'г. Москва, ул. Центральная, д. 3, кв. 18');

-- Техника (привязка по клиенту и типу)
INSERT INTO appliance(client_id, appliance_type_id, brand, model, serial_number, warranty_end)
SELECT c.id, at.id, 'LG',      'GC-B509', 'LX1111', '2025-05-01'
FROM client c, appliance_type at
WHERE c.last_name='Иванов' AND at.name='Холодильник';

INSERT INTO appliance(client_id, appliance_type_id, brand, model, serial_number, warranty_end)
SELECT c.id, at.id, 'Bosch',   'WHA200',  'BX2222', '2024-10-01'
FROM client c, appliance_type at
WHERE c.last_name='Петрова' AND at.name='Стиральная машина';

INSERT INTO appliance(client_id, appliance_type_id, brand, model, serial_number, warranty_end)
SELECT c.id, at.id, 'Samsung', 'UE-50',   'SH3333', NULL
FROM client c, appliance_type at
WHERE c.last_name='Сидоров' AND at.name='Телевизор';

INSERT INTO appliance(client_id, appliance_type_id, brand, model, serial_number, warranty_end)
SELECT c.id, at.id, 'Gorenje', 'EC51',    'GR4444', '2026-01-01'
FROM client c, appliance_type at
WHERE c.last_name='Иванов' AND at.name='Плита';

-- Услуги (работы)
INSERT INTO service(name, price) VALUES
    ('Замена компрессора', 4500), ('Заправка фреона', 2500),
    ('Ремонт электронного модуля', 3200), ('Замена подшипника', 3800),
    ('Диагностика', 500), ('Замена подсветки', 2000);

-- Заявки (привязка по серийному номеру техники и статусу)
INSERT INTO request(client_id, appliance_id, status_id, master_id,
                    created_at, start_repair, finish_repair, description)
SELECT c.id, a.id, st.id,
       (SELECT id FROM master LIMIT 1),
       NOW() - INTERVAL 12 DAY, NOW() - INTERVAL 11 DAY, NOW() - INTERVAL 10 DAY,
       'Холодильник не морозит.'
FROM client c, appliance a, request_status st
WHERE c.last_name='Иванов'  AND a.serial_number='LX1111' AND st.cache_code='DONE';

INSERT INTO request(client_id, appliance_id, status_id, master_id,
                    created_at, start_repair, finish_repair, description)
SELECT c.id, a.id, st.id,
       (SELECT id FROM master LIMIT 1),
       NOW() - INTERVAL 8 DAY, NOW() - INTERVAL 7 DAY, NOW() - INTERVAL 6 DAY,
       'Шум при отжиме.'
FROM client c, appliance a, request_status st
WHERE c.last_name='Петрова' AND a.serial_number='BX2222' AND st.cache_code='DONE';

INSERT INTO request(client_id, appliance_id, status_id, master_id,
                    created_at, start_repair, finish_repair, description)
SELECT c.id, a.id, st.id,
       (SELECT id FROM master LIMIT 1),
       NOW() - INTERVAL 3 DAY, NOW() - INTERVAL 2 DAY, NULL,
       'Не горит экран.'
FROM client c, appliance a, request_status st
WHERE c.last_name='Сидоров' AND a.serial_number='SH3333' AND st.cache_code='WORK';

INSERT INTO request(client_id, appliance_id, status_id, master_id,
                    created_at, start_repair, finish_repair, description)
SELECT c.id, a.id, st.id, NULL,
       NOW() - INTERVAL 5 HOUR, NULL, NULL,
       'Плита не включается.'
FROM client c, appliance a, request_status st
WHERE c.last_name='Иванов'  AND a.serial_number='GR4444' AND st.cache_code='NEW';

INSERT INTO request(client_id, appliance_id, status_id, master_id,
                    created_at, start_repair, finish_repair, description)
SELECT c.id, a.id, st.id, NULL,
       NOW() - INTERVAL 20 DAY, NULL, NULL,
       'Передумал ремонтировать.'
FROM client c, appliance a, request_status st
WHERE c.last_name='Сидоров' AND a.serial_number='SH3333' AND st.cache_code='CANCELLED';

-- Работы по заявкам (связка request_service)
INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 4500
FROM request r, service s
WHERE r.description='Холодильник не морозит.' AND s.name='Замена компрессора';

INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 2500
FROM request r, service s
WHERE r.description='Холодильник не морозит.' AND s.name='Заправка фреона';

INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 500
FROM request r, service s
WHERE r.description='Холодильник не морозит.' AND s.name='Диагностика';

INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 3800
FROM request r, service s
WHERE r.description='Шум при отжиме.' AND s.name='Замена подшипника';

INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 500
FROM request r, service s
WHERE r.description='Шум при отжиме.' AND s.name='Диагностика';

INSERT INTO request_service(request_id, service_id, quantity, unit_price)
SELECT r.id, s.id, 1, 500
FROM request r, service s
WHERE r.description='Не горит экран.' AND s.name='Диагностика';