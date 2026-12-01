# -*- coding: utf-8 -*-
"""
Генерация документа «Руководство системного программиста» (ГОСТ 19.503 / ЕСПД)
для учебного решения по демоэкзамену 09.02.07 (вариант В1).
Создаёт docs/Руководство_системного_программиста.docx
"""

from datetime import date

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Базовые стили
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)


def h1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(14)


def h2(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)


def para(text, count=1):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.add_run(text)


# ---------------- Титульный лист ----------------
for _ in range(4):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('РУКОВОДСТВО СИСТЕМНОГО ПРОГРАММИСТА') 
r.bold = True
r.font.size = Pt(20)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('на программное средство «Учёт заявок на ремонт бытовой техники»').font.size = Pt(14)
doc.add_paragraph()
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
p.add_run('Разработчик: Сервисный центр «IT-Com»\n'
          'Заказчик: ООО «БытСервис»\n'
          'Дата: ' + date.today().strftime('%d.%m.%Y'))
doc.add_page_break()

# ---------------- 1. Общие сведения ----------------
h1('1. ОБЩИЕ СВЕДЕНИЯ О ПРОГРАММЕ')
h2('1.1. Наименование программы')
para('Полное наименование: «Учёт заявок на ремонт бытовой техники» (решение '
     'демонстрационного экзамена 09.02.07, вариант В1_КОД 09.02.07-2-2024-ПУ).')
para('Условное обозначение: repair-service.')
h2('1.2. Назначение программы')
para('Программа автоматизирует приём, учёт и сопровождение заявок на ремонт '
     'бытовой техники в сервисном центре. Система позволяет создавать заявки, '
     'отслеживать их статусы, назначать мастеров, вести комментарии и учёт '
     'запчастей, рассчитывать статистику (количество выполненных заявок, '
     'среднее время ремонта, распределение по типам неисправностей) и '
     'формировать уведомления о смене статусов.')
h2('1.3. Программное обеспечение, необходимое для функционирования')
doc.add_paragraph('— ОС: Windows 10/11 (требование кроссплатформенности — '
                  'семейство Windows);', style='List Bullet')
doc.add_paragraph('— Python 3.11/3.12;', style='List Bullet')
doc.add_paragraph('— Docker Desktop (для MySQL 8.0 в контейнере);', style='List Bullet')
doc.add_paragraph('— MySQL Workbench 8.x (администрирование БД);', style='List Bullet')
doc.add_paragraph('— Git.', style='List Bullet')
h2('1.4. Технические средства')
doc.add_paragraph('— ПЭВМ с доступом к сети;', style='List Bullet')
doc.add_paragraph('— не менее 2 ГБ ОЗУ свободных под контейнер MySQL;', style='List Bullet')
doc.add_paragraph('— свободное место на диске для хранилища MySQL.', style='List Bullet')

# ---------------- 2. Структура программы ----------------
doc.add_page_break()
h1('2. СТРУКТУРА ПРОГРАММЫ')
doc.add_paragraph('app.py — Flask-приложение (маршруты, авторизация, роли, '
                  'обработка ошибок).', style='List Number')
doc.add_paragraph('db.py — подключение к MySQL через MySQL Connector/Python '
                  '(чтение параметров из .env).', style='List Number')
doc.add_paragraph('import/import_data.py — скрипт импорта данных заказчика из '
                  'CSV-файлов в базу.', style='List Number')
doc.add_paragraph('generate_qr.py — генерация QR-кода для опроса качества '
                  '(Модуль 3).', style='List Number')
doc.add_paragraph('templates/ — HTML-шаблоны (Jinja2).', style='List Number')
doc.add_paragraph('static/style.css — единый стиль интерфейса.', style='List Number')
doc.add_paragraph('sql/schema.sql — DDL базы (3НФ, модуль 3); '
                  'sql/module3.sql — доработка; sql/reports.sql — отчёты.', style='List Number')
doc.add_paragraph('compose.yaml — описание контейнера MySQL 8.0.', style='List Number')
doc.add_paragraph('.env.example — шаблон конфигурации (без секретов); '
                  '.env — фактическая конфигурация (в Git не публикуется).', style='List Number')
h2('2.1. Структура базы данных')
para('База данных repair_db. Ключевые таблицы: roles, users, equipment_types, '
     'equipment_models, statuses, fault_types, requests, comments, request_parts, '
     'notifications, request_assistants, deadline_changes. Схема приведена к '
     '3-й нормальной форме с обеспечением ссылочной целостности внешних ключей.')
doc.add_paragraph('Роли пользователей:', style='List Bullet')
doc.add_paragraph('client (Заказчик) — создаёт и просматривает свои заявки;', style='List Bullet')
doc.add_paragraph('operator (Оператор) — регистрирует заявки, назначает мастеров;', style='List Bullet')
doc.add_paragraph('master (Мастер) — ведёт ремонт, меняет статусы, комментарии, запчасти;', style='List Bullet')
doc.add_paragraph('manager (Менеджер) — модуль 3: привлекает мастеров, продлевает сроки.', style='List Bullet')

# ---------------- 3. Настройка программы ----------------
doc.add_page_break()
h1('3. НАСТРОЙКА ПРОГРАММЫ')
h2('3.1. Предварительные требования')
para('Установить Python 3.11/3.12, Git, Docker Desktop, MySQL Workbench.')
h2('3.2. Клонирование репозитория')
p = doc.add_paragraph()
p.add_run('git clone <URL-репозитория>\ncd repair-service').font.name = 'Consolas'
p = doc.add_paragraph()
p.add_run('python -m venv .venv\n.venv\\Scripts\\activate').font.name = 'Consolas'
h2('3.3. Установка зависимостей')
p = doc.add_paragraph()
p.add_run('python -m pip install -r requirements.txt').font.name = 'Consolas'
h2('3.4. Настройка окружения')
para('Скопировать .env.example в .env и заполнить значениями. Пароли в Git не '
     'публикуются; файл .env.example публикуется с условными значениями.')
p = doc.add_paragraph()
p.add_run('MYSQL_ROOT_PASSWORD=change_root_password\n'
          'MYSQL_DATABASE=repair_db\nMYSQL_USER=repair_app\n'
          'MYSQL_PASSWORD=change_app_password\nDB_HOST=127.0.0.1\nDB_PORT=3307\n'
          'SECRET_KEY=replace_with_random_secret').font.name = 'Consolas'
para('SECRET_KEY сгенерировать: python -c "import secrets; print(secrets.token_hex(32))".')
h2('3.5. Запуск MySQL в Docker')
p = doc.add_paragraph()
p.add_run('docker compose config --quiet\ndocker compose up -d\n'
          'docker compose ps\ndocker compose logs --tail=50 mysql').font.name = 'Consolas'
para('Дождаться сообщения "ready for connections". Порт 3307 снаружи '
     'пробрасывается на 3306 внутри контейнера.')
h2('3.6. Создание схемы и импорт данных')
p = doc.add_paragraph()
p.add_run('# в MySQL Workbench (подключение 127.0.0.1:3307, root) выполнить\n'
          '# sql/schema.sql, затем sql/module3.sql, затем sql/reports.sql\n'
          'python import/import_data.py').font.name = 'Consolas'
h2('3.7. Запуск приложения')
p = doc.add_paragraph()
p.add_run('python -m flask --app app run --debug\n'
          '# адрес: http://127.0.0.1:5000/login').font.name = 'Consolas'

# ---------------- 4. Проверка программы ----------------
h1('4. ПРОВЕРКА ПРОГРАММЫ')
para('Выполнить вход под каждой ролью (client, operator, master, manager), '
     'создать и найти заявку, назначить мастера, провести заявку по статусам '
     'до «Готова к выдаче», проверить уведомления и отчёты. Запуск '
     'автоматических тестов:')
p = doc.add_paragraph()
p.add_run('python -m pytest -v').font.name = 'Consolas'

# ---------------- 5. Сообщения системному программисту ----------------
doc.add_page_break()
h1('5. СООБЩЕНИЯ СИСТЕМНОМУ ПРОГРАММИСТУ')
h2('5.1. Возможные ошибки и их устранение')
doc.add_paragraph('Access denied for user — неверный логин/пароль MySQL; '
                  'проверить .env и учётную запись repair_app.', style='List Bullet')
doc.add_paragraph('Can\'t connect to MySQL server — контейнер MySQL не запущен '
                  'или порт занят; проверить docker compose ps.', style='List Bullet')
doc.add_paragraph('Duplicate entry ... for key — нарушена уникальность (например, '
                  'номер заявки); приложение показывает сообщение об ошибке.', style='List Bullet')
doc.add_paragraph('Cannot add foreign key — неправильный порядок создания таблиц '
                  'или типов полей; удалить схему и повторить schema.sql.', style='List Bullet')
doc.add_paragraph('403 Forbidden — у текущей роли нет доступа к действию.', style='List Bullet')
h2('5.2. Резервное копирование и восстановление')
p = doc.add_paragraph()
p.add_run('# Экспорт дампа в MySQL Workbench:\n'
          '# Server -> Data Export -> repair_db -> Dump Structure and Data\n'
          '# Восстановление: Server -> Data Import -> выбрать дамп').font.name = 'Consolas'
para('Дампы сохраняются в папку backups/, которая не публикуется в Git.')
h2('5.3. Восстановление после сбоя оборудования')
para('Данные хранятся в Docker-томе mysql_data, поэтому сохраняются между '
     'перезапусками контейнера. Восстановление производится из резервной копии '
     'дампа. Приложение использует отдельной подключение к БД на каждый запрос, '
     'поэтому восстанавливается автоматически после перезапуска MySQL.')

doc.save('docs/Руководство_системного_программиста.docx')
print('Создан: docs/Руководство_системного_программиста.docx')