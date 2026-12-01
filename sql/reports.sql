-- =====================================================================
-- Отчёты «Учёт заявок на ремонт бытовой техники»
-- Модуль 2. Запросы для раздела отчётности:
--   а) количество выполненных заявок;
--   б) среднее время выполнения заявки (часы);
--   в) статистика по типам неисправностей.
-- Также: просроченные заявки для менеджера (Модуль 3).
-- Выполняются в MySQL Workbench либо приложением (маршрут /reports).
-- =====================================================================

USE repair_db;

-- а) Количество выполненных заявок
SELECT COUNT(*) AS completed_count
FROM requests r
JOIN statuses s ON s.id = r.status_id
WHERE s.code = 'ready';

-- б) Среднее время выполнения заявки (в часах, округлено до 2 знаков)
SELECT ROUND(AVG(TIMESTAMPDIFF(MINUTE, r.created_at, r.completed_at)) / 60.0, 2) AS avg_hours
FROM requests r
JOIN statuses s ON s.id = r.status_id
WHERE s.code = 'ready' AND r.completed_at IS NOT NULL;

-- в) Статистика по типам неисправностей
SELECT f.name AS fault_type, COUNT(r.id) AS request_count
FROM fault_types f
LEFT JOIN requests r ON r.fault_type_id = f.id
GROUP BY f.id, f.name
ORDER BY request_count DESC;

-- Модуль 3. Просроченные незавершённые заявки (для менеджера)
SELECT r.id, r.request_number, r.due_at
FROM requests r
JOIN statuses s ON s.id = r.status_id
WHERE r.due_at IS NOT NULL AND r.due_at < NOW() AND s.code != 'ready'
ORDER BY r.due_at;